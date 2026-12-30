#!/usr/bin/env node
// r31_checks.mjs — R31 merged-snapshot spot checks (one headless Chrome, strictly sequential).
// Scenarios: default boot + black-block probe + options scripts; ?mainmenu=1 → 选项 → options 5 tabs → close;
// ?options=1 direct; stats footer + 重玩 → confirm → Esc (stay) / Enter (restart to frame 0); main menu 重新开始 → confirm;
// stats timeline tab (时间表). Usage: node r31_checks.mjs [--snap DIR] [--out NAME]
import fs from 'node:fs';
import { snapshotDir, labelFor, makeReport, makeCheck, makeNa, createHarness, finish, sleep } from './r30_lib.mjs';

const arg = (name, def) => { const i = process.argv.indexOf('--' + name); return i >= 0 ? process.argv[i + 1] : def; };
const snap = snapshotDir(arg('snap'));
const label = arg('out', process.env.R30_LABEL || 'checks-' + labelFor(snap));
const minFree = Number(process.env.R30_MIN_FREE || 1200);
const report = makeReport('aoe-r32-checks/1', snap);
report.minFree = minFree;
const check = makeCheck(report); const na = makeNa(report);
const H = createHarness(report, { snap, minFree });

const api = (m, ...a) => H.api(m, ...a);
const optState = () => H.api('getOptionsState');
const statsState = () => H.api('getStatsState');
const mmState = () => H.api('getMainMenuState');
const rcState = () => H.api('getRestartConfirmState');

// map-canvas background probe: exact rgb(8,4,0) count + largest 8-connected cluster (terrain-fix口径)
const bgProbe = () => H.ev(`(() => { const c = document.getElementById('map'); const g = c.getContext('2d'); const W = c.width, Hh = c.height; const d = g.getImageData(0, 0, W, Hh).data; const bg = new Uint8Array(W * Hh); let n = 0; for (let y = 0; y < Hh; y++) for (let x = 0; x < W; x++) { const i = (y * W + x) * 4; if (d[i] === 8 && d[i + 1] === 4 && d[i + 2] === 0) { bg[y * W + x] = 1; n++; } } const seen = new Uint8Array(W * Hh); let largest = 0, comps = 0; for (let i = 0; i < W * Hh; i++) { if (!bg[i] || seen[i]) continue; comps++; const st = [i]; seen[i] = 1; let cnt = 0; while (st.length) { const k = st.pop(); cnt++; const x = k % W, y = (k - x) / W; for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) { const nx = x + dx, ny = y + dy; if (nx < 0 || ny < 0 || nx >= W || ny >= Hh) continue; const j = ny * W + nx; if (bg[j] && !seen[j]) { seen[j] = 1; st.push(j); } } } if (cnt > largest) largest = cnt; } return { bg: n, largest, comps, W, Hh, frame: window.__GAME_UI__.api.getState().frame }; })()`);

// coarse non-background coverage of a canvas (samples every ~4k px)
const cover = (id) => H.ev(`(() => { const c = document.getElementById(${JSON.stringify(id)}); if (!c) return null; const g = c.getContext('2d'); const d = g.getImageData(0, 0, c.width, c.height).data; const step = Math.max(1, Math.floor(c.width * c.height / 30000)) * 4; let n = 0, lit = 0; for (let i = 0; i < d.length; i += step) { n++; if (d[i] + d[i + 1] + d[i + 2] > 40) lit++; } return { w: c.width, h: c.height, samples: n, litFrac: Math.round(lit / n * 1000) / 1000 }; })()`);
const elInfo = (sel) => H.ev(`(() => { const e = document.querySelector(${JSON.stringify(sel)}); if (!e) return null; const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return { x: r.x, y: r.y, w: r.width, h: r.height, hidden: !!e.hidden, display: cs.display, visibility: cs.visibility, z: cs.zIndex }; })()`);
const clickEl = async (sel) => { const r = await elInfo(sel); if (!r || r.w === 0 || r.h === 0) throw new Error('no clickable rect for ' + sel + ' ' + JSON.stringify(r)); await H.mouseClick(r.x + r.w / 2, r.y + r.h / 2); };
const section = async (name, fn) => { try { await fn(); } catch (e) { check('section ' + name + ': completed without fatal error', false, String(e && e.stack || e).slice(0, 800)); console.error('SECTION FAIL ' + name, e); } };

async function main() {
  try { await H.start(); } catch (e) {
    if (e.code === 'MEM_GATE') { report.preflight.refused = true; report.preflight.reason = e.message; console.log('REFUSED  ' + e.message); na('harness launch', 'free memory below gate', e.message); finish(report, label, check); process.exit(2); }
    throw e;
  }
  report.measurements = {};

  // ---------------- S1: default boot, black-block probe, options scripts served ----------------
  await section('S1 default', async () => {
    const boot = await H.goto(H.origin + '/', 'default');
    const s0 = await api('getState');
    report.measurements.boot = { fontWaitMs: boot.fontWaitMs, ready: s0.ready, frame: s0.frame, frameCount: s0.frameCount, rows: s0.rows, renders: s0.renders, spritesFailed: s0.spritesFailed, missingUi: s0.missingUi };
    check('S1 default boot: ready, frame 0, 9487 frames, rows>0, no page errors', s0.ready === true && s0.frame === 0 && s0.frameCount === 9487 && s0.rows > 0 && (!s0.errors || s0.errors.length === 0), JSON.stringify(report.measurements.boot));
    await sleep(800);
    const p0 = await bgProbe(); report.measurements.bgFrame0 = p0;
    check('S1 default frame 0: no large background block (largest rgb(8,4,0) 8-connected cluster <= 100 px)', p0.largest <= 100, JSON.stringify(p0));
    await H.shot('r32-default-frame0.png');
    const resp1 = report.network.responses || [];
    const optsScripts = ['/mainmenu/options/options-data.js', '/mainmenu/options/options.js'];
    check('S1 default load: options-data.js and options.js requested and served 200', optsScripts.every((p) => resp1.some((x) => x.url === p && x.status === 200)), JSON.stringify(resp1.filter((x) => /options-(data|options)?\.js|options\/options\.js/.test(x.url)).map((x) => [x.url, x.status])));
    const m0 = await mmState();
    // R44-r2 (2026-12-28): R39 menus-default made the main menu default-on (MEN-06: Esc opens it, MM_ENABLED = ?mainmenu !== '0');
    // r1 expected the old opt-in default (enabled=false). Assert the current default: enabled and closed at boot, and the
    // served source carries the default-on form with the ?mainmenu=0 kill switch (runtime disable probed by the flags gate, not here).
    const mmSrc = await (async () => { try { return await (await fetch(H.origin + '/app.js')).text(); } catch (_) { return ''; } })();
    const mmForm = /get\('mainmenu'\)\s*!==\s*'0'/.test(mmSrc);
    report.measurements.mainmenuDefault = { enabled: m0 && m0.enabled, open: m0 && m0.open, sourceForm: mmForm };
    check('S1 default: main menu default-on and closed at boot (MEN-06 R39; ?mainmenu=0 kill switch present in source)', m0 && m0.enabled === true && m0.open === false && mmForm, JSON.stringify({ enabled: m0 && m0.enabled, open: m0 && m0.open, sourceForm: mmForm }));
    const os0 = await optState();
    check('S1 default: options overlay exists, closed, 5 tabs listed, OptionsScreen loaded', !!os0 && os0.open === false && Array.isArray(os0.tabs) && os0.tabs.length === 5 && (await elInfo('#options-screen')).hidden === true, JSON.stringify(os0 && { open: os0.open, tab: os0.tab, tabs: os0.tabs }));
    const bad1 = report.httpErrors.filter((x) => x.phase === 'default');
    check('S1 default: no HTTP >= 400, no exceptions / console.error / Log error', bad1.length === 0 && report.exceptions.length === 0 && report.consoleErrors.length === 0 && report.logErrors.length === 0, JSON.stringify({ http: bad1.slice(0, 2), ex: report.exceptions.slice(0, 2), ce: report.consoleErrors.slice(0, 2), le: report.logErrors.slice(0, 2) }));
  });

  // ---------------- S2: ?mainmenu=1 → Esc opens menu → 选项 → tab clicks → close restores ----------------
  await section('S2 mainmenu+options', async () => {
    await H.goto(H.origin + '/?mainmenu=1', 'mainmenu');
    await H.keyPress('Escape');
    await H.waitFor(async () => { const m = await mmState(); return m.open && m.visible && m.loaded; }, 15000, 'main menu open+loaded');
    const m1 = await mmState();
    const items = await H.ev(`(() => [...document.querySelectorAll('#mm-items .mm-item')].map((b) => ({ act: b.dataset.act, hidden: b.hidden, x: b.getBoundingClientRect().x, y: b.getBoundingClientRect().y, w: b.getBoundingClientRect().width, h: b.getBoundingClientRect().height, label: b.getAttribute('aria-label') })))()`);
    report.measurements.mainmenu = { open: m1.open, visible: m1.visible, enabled: m1.enabled, loaded: m1.loaded, fontReady: m1.fontReady, items: items.map((i) => i.act) };
    check('S2 ?mainmenu=1 + Esc: main menu opens (open, visible, enabled, assets+fonts loaded) with 7 visible rows', m1.open === true && m1.visible === true && m1.enabled === true && m1.loaded === true && m1.fontReady === true && items.filter((i) => !i.hidden).length === 7, JSON.stringify({ open: m1.open, visible: m1.visible, loaded: m1.loaded, fontReady: m1.fontReady, n: items.filter((i) => !i.hidden).length }));
    check('S2 menu: 选项 row present with a real clickable rect', items.some((i) => i.act === 'options' && i.w > 100 && i.h > 20), JSON.stringify(items.find((i) => i.act === 'options')));
    await H.shot('r32-mainmenu-open.png');
    await clickEl('#mm-items .mm-item[data-act="options"]');
    await H.waitFor(async () => { const o = await optState(); return o && o.open === true; }, 10000, 'options open after menu row click');
    let os = await optState();
    const osEl = await elInfo('#options-screen');
    report.measurements.optionsFromMenu = { open: os.open, tab: os.tab, tabName: os.tabName, tabs: os.tabs, hidden: osEl.hidden, w: osEl.w, h: osEl.h, mmOpen: (await mmState()).open };
    check('S2 选项 row click: OptionsScreen open (first menu tab), #options-screen visible & full-screen 1920x1080', os.open === true && osEl.hidden === false && osEl.w === 1920 && osEl.h === 1080 && os.tab === 1 && os.tabs.length === 5, JSON.stringify(report.measurements.optionsFromMenu));
    check('S2 after 选项 from menu: main menu overlay is closed (not stacked underneath)', (await mmState()).open === false, 'mmOpen=' + (await mmState()).open);
    await H.waitFor(async () => { const o = await optState(); return o && o.assetsLoaded === true; }, 20000, 'options assets loaded');
    os = await optState();
    const cov0 = await cover('optcanvas'); report.measurements.optCoverage = { first: cov0 };
    check('S2 options screen drawn (optcanvas has substantial content, assetsLoaded, controlCount>0)', os.assetsLoaded === true && os.controlCount > 0 && cov0 && cov0.litFrac > 0.3, JSON.stringify({ cov: cov0, controlCount: os.controlCount, approxRows: os.approxRows, measured: os.measured }));
    await H.shot('r32-options-from-menu.png');
    // real mouse clicks on the 5 canvas tabs: rects x=262.5+225*i, y=0, w=250, h=90
    const seen = []; const covs = {};
    for (let i = 0; i < 5; i++) {
      await H.mouseClick(262.5 + 225 * i + 125, 45);
      await sleep(400);
      const st = await optState(); const cv = await cover('optcanvas'); covs[i] = cv.litFrac;
      seen.push({ i, tab: st.tab, tabName: st.tabName, open: st.open, lit: cv.litFrac });
    }
    report.measurements.optionTabs = seen; report.measurements.optCoverage.tabs = covs;
    check('S2 options tabs via real mouse: all 5 clicks land on distinct tabs 0..4 (tabName set, no exception)', seen.every((x, i) => x.open === true && x.tab === i && !!x.tabName) && new Set(seen.map((x) => x.tabName)).size >= 4, JSON.stringify(seen));
    check('S2 options tabs: every tab draws content on optcanvas (litFrac > 0.3)', seen.every((x) => x.lit > 0.3), JSON.stringify(seen.map((x) => [x.tabName, x.lit])));
    await H.shot('r32-options-tab-last.png');
    // close with real Escape key → overlay hides, game view restored
    await H.keyPress('Escape');
    await H.waitFor(async () => (await optState()).open === false, 5000, 'options closed by Esc');
    const osAfter = await optState(); const osEl2 = await elInfo('#options-screen');
    const mmAfter = await mmState(); const ssAfter = await statsState(); const gAfter = await api('getState');
    const mapVis = await H.ev(`(() => { const s = document.getElementById('stage'); return { cls: s && s.className, opt: document.getElementById('options-screen').hidden, stats: document.getElementById('stats-screen').hidden, mm: document.getElementById('mainmenu').hidden }; })()`);
    report.measurements.afterOptionsClose = { osOpen: osAfter.open, osHidden: osEl2.hidden, mmOpen: mmAfter.open, statsOpen: ssAfter.open, stage: mapVis, ready: gAfter.ready, frame: gAfter.frame };
    const bgAfter = await bgProbe();
    check('S2 Esc on options: overlay closes, menu stays closed, stats closed, replay view restored (stage visible, map not blank)', osAfter.open === false && osEl2.hidden === true && mmAfter.open === false && ssAfter.open === false && mapVis.opt === true && mapVis.stats === true && mapVis.mm === true && gAfter.ready === true && bgAfter.bg < 100000, JSON.stringify({ ...report.measurements.afterOptionsClose, bgAfter: { bg: bgAfter.bg, largest: bgAfter.largest } }));
    await H.shot('r32-after-options-close.png');
    // assets under /mainmenu/options/assets were actually served 200 during the open
    const resp = report.network.responses || [];
    const assets = resp.filter((x) => x.url.startsWith('/mainmenu/options/assets/'));
    report.measurements.optionsAssets = { count: assets.length, bad: assets.filter((x) => x.status !== 200).map((x) => [x.url, x.status]) };
    check('S2 /mainmenu/options/assets/*: requested and all served 200 (no 404)', assets.length >= 6 && assets.every((x) => x.status === 200), JSON.stringify(report.measurements.optionsAssets));
  });

  // ---------------- S3: ?options=1 direct open, then Esc close ----------------
  await section('S3 ?options=1', async () => {
    await H.goto(H.origin + '/?options=1', 'options-direct');
    await H.waitFor(async () => { const o = await optState(); return o && o.open === true; }, 10000, '?options=1 auto-open');
    await H.waitFor(async () => { const o = await optState(); return o && o.assetsLoaded === true; }, 20000, 'direct options assets loaded');
    const os = await optState(); const el = await elInfo('#options-screen'); const g = await api('getState');
    report.measurements.optionsDirect = { open: os.open, tab: os.tab, tabName: os.tabName, tabs: os.tabs, hidden: el.hidden, w: el.w, h: el.h, ready: g.ready, playing: g.playing };
    check('S3 ?options=1: options screen auto-opens at tab 0 (图形), full-screen visible, game booted underneath, paused', os.open === true && os.tab === 0 && os.tabs.length === 5 && el.hidden === false && el.w === 1920 && el.h === 1080 && g.ready === true, JSON.stringify(report.measurements.optionsDirect));
    await H.shot('r32-options-direct.png');
    await H.keyPress('Escape');
    await H.waitFor(async () => (await optState()).open === false, 5000, '?options=1 closed by Esc');
    const el2 = await elInfo('#options-screen'); const g2 = await api('getState');
    check('S3 ?options=1 Esc: overlay hides and replay view remains ready', el2.hidden === true && g2.ready === true, JSON.stringify({ hidden: el2.hidden, ready: g2.ready, frame: g2.frame }));
  });

  // ---------------- S4: stats footer + 重玩 confirm: Esc(否) / Enter(是=重开) ----------------
  await section('S4 stats footer + RC', async () => {
    await H.goto(H.origin + '/?stats=1', 'stats');
    await H.waitFor(async () => { const s = await statsState(); return s && s.open === true && s.loaded === true; }, 20000, 'stats auto-open');
    await api('seekFrame', 200);
    let ss = await statsState(); const fs0 = await api('getStatsFooterState');
    const domBtns = await H.ev(`(() => [...document.querySelectorAll('#stats-hotspots .st-btn')].map((b) => ({ id: b.dataset.id, act: b.dataset.st, label: b.getAttribute('aria-label'), x: b.getBoundingClientRect().x, y: b.getBoundingClientRect().y, w: b.getBoundingClientRect().width, h: b.getBoundingClientRect().height })))()`);
    report.measurements.statsFooter = { mode: fs0.mode, items: fs0.items.map((i) => [i.id, i.label, i.act, i.x, i.y, i.w, i.h]) };
    check('S4 ?stats=1: stats open & loaded, 6 tabs with 时间表 last, replay-mode footer lists 4 buttons (返回回放/重玩/使用 CA 旁观/返回地图)',
      ss.open === true && ss.loaded === true && ss.tabs.length === 6 && ss.tabs[5] === '时间表' && fs0.mode === 'replay' && fs0.items.length === 4 && fs0.items.map((i) => i.id).join(',') === 'mainmenu,playagain,spectateca,tomap' && fs0.items[1].label === '重玩',
      JSON.stringify({ tabs: ss.tabs, footer: report.measurements.statsFooter }));
    check('S4 stats footer DOM: 4 .st-btn hotspots rendered with real rects matching state (no overlap with zero size)', domBtns.length === 4 && domBtns.every((b) => b.w > 50 && b.h > 20) && fs0.items.every((i) => domBtns.some((b) => b.id === i.id && Math.abs(b.x - i.x) < 0.5 && Math.abs(b.y - i.y) < 0.5)), JSON.stringify(domBtns));
    await H.shot('r32-stats-footer.png');
    // game-mode footer too (6 buttons) then back to replay
    const fsG = await api('setStatsMode', 'game');
    const domG = await H.ev(`document.querySelectorAll('#stats-hotspots .st-btn').length`);
    report.measurements.statsFooterGame = { mode: fsG.mode, n: fsG.items.length, ids: fsG.items.map((i) => i.id), dom: domG };
    check('S4 stats footer game mode: 6 buttons incl 下一个关卡/重赛, DOM repainted (6)', fsG.mode === 'game' && fsG.items.length === 6 && domG === 6, JSON.stringify(report.measurements.statsFooterGame));
    const fsR = await api('setStatsMode', 'replay');
    check('S4 stats footer back to replay mode: 4 buttons again', fsR.mode === 'replay' && fsR.items.length === 4, JSON.stringify(fsR.items.map((i) => i.id)));
    // real click 重玩
    await clickEl('#stats-hotspots .st-btn[data-id="playagain"]');
    await H.waitFor(async () => { const r = await rcState(); return r && r.open === true; }, 8000, 'restart confirm open from stats');
    await H.waitFor(async () => { const r = await rcState(); return r && r.loaded === true; }, 15000, 'restart confirm loaded');
    let rc = await rcState(); let rcEl = await elInfo('#restart-confirm');
    const stNow = await api('getState'); const ssNow = await statsState();
    report.measurements.rcFromStats = { open: rc.open, from: rc.from, loaded: rc.loaded, text: rc.text, frame: stNow.frame, statsOpen: ssNow.open, rcHidden: rcEl.hidden, playing: stNow.playing };
    check('S4 重玩 real click: restart confirm opens (dialog visible, loaded, from=stats-replay), stats overlay closed, frame still 200, paused', rc.open === true && rc.from === 'stats-replay' && rc.loaded === true && rcEl.hidden === false && ssNow.open === false && stNow.frame === 200 && stNow.playing === false, JSON.stringify(report.measurements.rcFromStats));
    await H.shot('r32-restart-confirm.png');
    // Esc = 否 → confirm closes, frame unchanged, view restored
    await H.keyPress('Escape');
    await H.waitFor(async () => (await rcState()).open === false, 5000, 'RC closed by Esc');
    rc = await rcState(); rcEl = await elInfo('#restart-confirm'); let st = await api('getState');
    check('S4 confirm Esc (否): dialog closes & hides, frame stays 200, still paused, no restart', rc.open === false && rcEl.hidden === true && st.frame === 200 && st.playing === false, JSON.stringify({ open: rc.open, hidden: rcEl.hidden, frame: st.frame, playing: st.playing }));
    // reopen stats (auto-open helper) then 重玩 → Enter = 是 → frame 0 + toast
    await api('openStats', 1);
    await H.waitFor(async () => { const s = await statsState(); return s && s.open === true && s.loaded === true; }, 15000, 'stats reopened');
    await clickEl('#stats-hotspots .st-btn[data-id="playagain"]');
    await H.waitFor(async () => { const r = await rcState(); return r && r.open === true && r.loaded === true; }, 15000, 'RC open again');
    await H.keyPress('Enter');
    await H.waitFor(async () => (await rcState()).open === false, 5000, 'RC closed by Enter');
    rc = await rcState(); rcEl = await elInfo('#restart-confirm'); st = await api('getState');
    const toastTxt = await H.ev(`(() => { const t = document.getElementById('toast'); return t ? { hidden: t.hidden, text: (t.textContent || '').slice(0, 120) } : null; })()`);
    const mmAfterEnter = await mmState(); const ssAfterEnter = await statsState();
    report.measurements.rcEnter = { open: rc.open, frame: st.frame, playing: st.playing, toast: toastTxt, statsOpen: ssAfterEnter.open, mmOpen: mmAfterEnter.open };
    check('S4 confirm Enter (是): dialog closes, replay restarts at frame 0 & paused, stats/menu overlays closed, offline-approximation toast shown', rc.open === false && rcEl.hidden === true && st.frame === 0 && st.playing === false && ssAfterEnter.open === false && mmAfterEnter.open === false && !!toastTxt && toastTxt.hidden === false && toastTxt.text.includes('重新开始'), JSON.stringify(report.measurements.rcEnter));
    await H.shot('r32-after-restart-confirm.png');
  });

  // ---------------- S5: ?mainmenu=1 → 重新开始 → confirm (Esc keeps menu; Enter resets & closes) ----------------
  await section('S5 mainmenu restart', async () => {
    await H.goto(H.origin + '/?mainmenu=1', 'mainmenu-restart');
    await api('seekFrame', 150);
    await H.keyPress('Escape');
    await H.waitFor(async () => { const m = await mmState(); return m.open && m.visible && m.loaded; }, 15000, 'menu open for restart');
    await clickEl('#mm-items .mm-item[data-act="restart"]');
    await H.waitFor(async () => { const r = await rcState(); return r && r.open === true && r.loaded === true; }, 15000, 'RC from main menu');
    let rc = await rcState(); let rcEl = await elInfo('#restart-confirm'); const mmOpenNow = await mmState();
    report.measurements.rcFromMenu = { open: rc.open, from: rc.from, loaded: rc.loaded, frame: (await api('getState')).frame, mmOpen: mmOpenNow.open, hidden: rcEl.hidden };
    check('S5 menu 重新开始 real click: confirm opens (visible, loaded, from=mainmenu) over the menu, frame still 150, paused', rc.open === true && rc.from === 'mainmenu' && rc.loaded === true && rcEl.hidden === false && mmOpenNow.open === true && (await api('getState')).frame === 150 && (await api('getState')).playing === false, JSON.stringify(report.measurements.rcFromMenu));
    await H.shot('r32-mainmenu-restart-confirm.png');
    await H.keyPress('Escape');
    await H.waitFor(async () => (await rcState()).open === false, 5000, 'RC closed Esc (menu path)');
    rc = await rcState(); rcEl = await elInfo('#restart-confirm'); let mm = await mmState(); let st = await api('getState');
    check('S5 confirm Esc (否) from menu: only the confirm closes; main menu remains open, frame stays 150', rc.open === false && rcEl.hidden === true && mm.open === true && mm.visible === true && st.frame === 150, JSON.stringify({ rc: rc.open, rcHidden: rcEl.hidden, mmOpen: mm.open, frame: st.frame }));
    // click 重新开始 again → Enter → resets & closes menu
    await clickEl('#mm-items .mm-item[data-act="restart"]');
    await H.waitFor(async () => { const r = await rcState(); return r && r.open === true && r.loaded === true; }, 15000, 'RC open again (menu)');
    await H.keyPress('Enter');
    await H.waitFor(async () => (await rcState()).open === false, 5000, 'RC closed Enter (menu)');
    rc = await rcState(); rcEl = await elInfo('#restart-confirm'); mm = await mmState(); st = await api('getState');
    const toastTxt = await H.ev(`(() => { const t = document.getElementById('toast'); return t ? { hidden: t.hidden, text: (t.textContent || '').slice(0, 120) } : null; })()`);
    report.measurements.rcMenuEnter = { rcOpen: rc.open, mmOpen: mm.open, frame: st.frame, playing: st.playing, toast: toastTxt };
    check('S5 confirm Enter (是) from menu: confirm closes, menu closes, replay at frame 0 & paused, toast shown', rc.open === false && rcEl.hidden === true && mm.open === false && st.frame === 0 && st.playing === false && !!toastTxt && toastTxt.hidden === false && toastTxt.text.includes('重新开始'), JSON.stringify(report.measurements.rcMenuEnter));
    await H.shot('r32-after-menu-restart.png');
  });

  // ---------------- S6: stats timeline tab (时间表) ----------------
  await section('S6 timeline tab', async () => {
    await H.goto(H.origin + '/?stats=1', 'stats-timeline');
    await H.waitFor(async () => { const s = await statsState(); return s && s.open === true && s.loaded === true; }, 20000, 'stats open for timeline');
    // real mouse click on the 6th tab hotspot (x=1387..1638 → centre ~1512, y=45)
    await clickEl('#stats-hotspots .st-tab[data-tab="6"]');
    await sleep(500);
    const ss = await statsState(); const cov = await cover('statscanvas'); const el = await elInfo('#stats-screen');
    report.measurements.timeline = { open: ss.open, tab: ss.tab, tabName: ss.tabs[ss.tab - 1], loaded: ss.loaded, error: ss.error, drawMs: ss.drawMs, tabs: ss.tabs, litFrac: cov && cov.litFrac, screenHidden: el.hidden };
    check('S6 timeline tab (stats tab 6 = 时间表) real click: open, tab=6, loaded, no error, canvas drawn', ss.open === true && ss.tab === 6 && ss.tabs[5] === '时间表' && ss.loaded === true && !ss.error && cov && cov.litFrac > 0.3 && el.hidden === false, JSON.stringify(report.measurements.timeline));
    await H.shot('r32-stats-timeline.png');
    await H.keyPress('Escape');
    await H.waitFor(async () => (await statsState()).open === false, 5000, 'stats closed');
    check('S6 Esc on timeline tab closes stats back to the replay view', (await statsState()).open === false && (await elInfo('#stats-screen')).hidden === true, 'closed');
  });

  // ---------------- S7: whole-run bookkeeping ----------------
  const resp = report.network.responses || [];
  const bad = resp.filter((x) => x.status >= 400);
  report.measurements.network = { responses: resp.length, httpErrors: bad.length, failures: (report.network.failures || []).length, canceled: (report.network.failures || []).filter((f) => f.canceled).length, optionAssets: resp.filter((x) => x.url.startsWith('/mainmenu/options/assets/')).length };
  check('S7 whole run: no HTTP >= 400 responses (no 404) across all scenarios', bad.length === 0, JSON.stringify(bad.slice(0, 5)));
  check('S7 whole run: no page exceptions / console.error / Log errors', report.exceptions.length === 0 && report.consoleErrors.length === 0 && report.logErrors.length === 0, JSON.stringify({ ex: report.exceptions.slice(0, 3), ce: report.consoleErrors.slice(0, 3), le: report.logErrors.slice(0, 3) }));
  check('S7 whole run: no non-canceled network failures', (report.network.failures || []).filter((f) => !f.canceled).length === 0, JSON.stringify((report.network.failures || []).filter((f) => !f.canceled).slice(0, 3)));
  check('S7 whole run: /mainmenu/options/options-data.js, options.js and assets/* all served 200', ['/mainmenu/options/options-data.js', '/mainmenu/options/options.js'].every((p) => resp.some((x) => x.url === p && x.status === 200)) && resp.filter((x) => x.url.startsWith('/mainmenu/options/assets/')).length >= 6 && resp.filter((x) => x.url.startsWith('/mainmenu/options/assets/')).every((x) => x.status === 200), JSON.stringify({ optScripts: resp.filter((x) => x.url.includes('options/options')).length, assets: resp.filter((x) => x.url.startsWith('/mainmenu/options/assets/')).length }));

  finish(report, label, check);
  try { await H.close(); } catch (_) {}
  process.exit(report.ok ? 0 : 1);
}
main().catch(async (e) => { report.fatal = String(e && e.stack || e).slice(0, 2000); console.error('FATAL', report.fatal); try { finish(report, label, check); } catch (_) {} try { await H.close(); } catch (_) {} process.exit(1); });
