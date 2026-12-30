#!/usr/bin/env node
// R41 HUD-residual probe: verify the face tables + original-string titles on the candidate snapshot.
// Usage: node probe_hudfaces.mjs --snap DIR --out NAME
import fs from 'node:fs';
import { snapshotDir, makeReport, makeCheck, createHarness, finish, GATE, sleep } from './r30_lib.mjs';

const arg = (name, def) => { const i = process.argv.indexOf('--' + name); return i >= 0 ? process.argv[i + 1] : def; };
const snap = snapshotDir(arg('snap'));
const label = arg('out', 'r41-hudfaces-probe');
const report = makeReport('aoe-r41-hudfaces/1', snap);
const check = makeCheck(report);
const H = createHarness(report, { snap, minFree: 200 });

async function main() {
  try { await H.start(); } catch (e) {
    if (e.code === 'MEM_GATE') { report.preflight.refused = true; report.preflight.reason = e.message; finish(report, label, check); process.exit(2); }
    throw e;
  }
  const boot = await H.goto(H.origin + '/', 'default-load');
  report.measurements = { boot };

  const snapDom = () => H.ev(`(() => {
    const pick = (sel) => [...document.querySelectorAll(sel)].map((el) => ({ cls: el.className, src: el.getAttribute('src'), title: el.getAttribute('title'), aria: el.getAttribute('aria-label'), alt: el.getAttribute('alt'), faces: el.getAttribute('data-r41faces'), state: el.getAttribute('data-r41state') || null, pe: getComputedStyle(el).pointerEvents }));
    const r = (el) => { const b = el.getBoundingClientRect(); return { x: Math.round((b.left) * 100) / 100, y: Math.round((b.top) * 100) / 100, w: Math.round(b.width * 100) / 100, h: Math.round(b.height * 100) / 100 }; };
    const boxes = {}; for (const [k, sel] of [['tech', '#menu-civ-ico'], ['obj', '.menu-ico[src$="MenuObjectivesNormal.png"]'], ['flare', '#mm-btn-flare'], ['player', '#mm-btn-player'], ['filter', '#mm-btn-filter'], ['color', '#mm-btn-color'], ['idle', '.idle-ico'], ['open', '#menu-open']]) { const el = document.querySelector(sel); boxes[k] = el ? r(el) : null; }
    return { menu: pick('.menu-ico'), mini: pick('.mini-btn'), idle: pick('.idle-ico'), res: pick('.res-ico'), boxes };
  })()`);

  const d0 = await snapDom();
  report.measurements.rest = d0;

  // --- original-string titles ---
  // DOM order of the six menu buttons = Techtree, Objectives, Chat, Diplomacy, Settings, Menu (index.html 47-53)
  check('res icon titles = Help 42011/42010/42012/42013/4313', d0.res.map((x) => x.title).join('|') === '木材储存量|食物储存量|黄金储存量|石料储存量|人口', JSON.stringify(d0.res.map((x) => x.title)));
  check('menu: Objectives/Diplomacy/Settings/Menu titles = IDS text (no 装饰)', d0.menu.length === 6 && d0.menu[1].title === '任务' && d0.menu[2].title === '聊天' && d0.menu[3].title === '外交' && d0.menu[4].title === '设置' && d0.menu[5].title === '菜单' && d0.menu[0].title === '完整科技树', JSON.stringify(d0.menu.map((m) => m.title)));
  check('menu: aria-labels carry AccessibilityTextOverride (6 buttons)', d0.menu.map((m) => m.aria).join('|') === '完整科技树|任务|聊天|外交|设置|菜单', JSON.stringify(d0.menu.map((m) => m.aria)));
  check('minimap titles = Help 4140/9271/40049/40048', d0.mini.map((x) => x.title).join('|') === '发信号给同盟|统计|切换小型地图模式。一般、作战、经济|切换小型地图地形筛选器。完整地形、简单地形、无地形', JSON.stringify(d0.mini.map((x) => x.title)));
  check('idle icon has no self-made tooltip', !d0.idle[0].title, JSON.stringify(d0.idle[0].title));

  // --- rest state = Normal faces, all face tables loaded on disk ---
  const allFaces = [...d0.menu, ...d0.mini, ...d0.idle].flatMap((x) => String(x.faces || '').split(',')).filter(Boolean);
  const faceOk = await H.ev(`(async () => { const urls = ${JSON.stringify(allFaces)}; const out = []; for (const u of urls) { try { const r = await fetch(u, { method: 'HEAD' }); out.push([u, r.status]); } catch (e) { out.push([u, 'ERR']); } } return { total: urls.length, bad: out.filter((x) => x[1] !== 200) }; })()`, true);
  report.measurements.faceHttp = faceOk;
  check('all face material files (menu 18 + minimap 12 + idle 3) resolve 200', faceOk.total === 33 && faceOk.bad.length === 0, JSON.stringify(faceOk).slice(0, 400));

  // --- pointer drive: each element hover → Hover face; mousedown → Active face; mouseup → Hover; leave → Normal ---
  const move = async (x, y) => { await H.cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y, button: 'none', buttons: 0 }); await sleep(60); };
  const press = async (x, y) => { await H.cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y, button: 'none', buttons: 0 }); await sleep(30); await H.cdp('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', buttons: 1, clickCount: 1 }); await sleep(60); };
  const release = async (x, y) => { await H.cdp('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', buttons: 0, clickCount: 1 }); await sleep(60); };
  const faceOf = (sel) => H.ev(`(() => { const el = document.querySelector(${JSON.stringify(sel)}); return el ? { src: el.getAttribute('src'), state: el.getAttribute('data-r41state') || null } : null; })()`);
  const boxCenter = (b) => [b.x + b.w / 2, b.y + b.h / 2];
  const cases = [
    ['tech', '#menu-civ-ico', '/ui/IconsMenuTechtreeAztecsHover.png', '/ui/IconsMenuTechtreeAztecsPressed.png', '/ui/IconsMenuTechtreeAztecs.png'],
    ['obj', '.menu-ico[src$="MenuObjectivesNormal.png"]', null, null, null],
    ['flare', '#mm-btn-flare', '/ui/MinimapFlareHover.png', '/ui/MinimapFlareActive.png', '/ui/MinimapFlareNormal.png'],
    ['player', '#mm-btn-player', '/ui/MinimapPlayerStatsHover.png', '/ui/MinimapPlayerStatsActive.png', '/ui/MinimapPlayerStatsNormal.png'],
    ['filter', '#mm-btn-filter', '/ui/MinimapFilterEconomyHover.png', '/ui/MinimapFilterEconomyActive.png', '/ui/MinimapFilterEconomyNormal.png'],
    ['color', '#mm-btn-color', '/ui/MinimapFilterEconomyHover.png', '/ui/MinimapFilterEconomyActive.png', '/ui/MinimapFilterEconomyNormal.png'],
    ['idle', '.idle-ico', '/ui/IdleVillagerHover.png', '/ui/IdleVillagerActive.png', '/ui/IdleVillagerNormal.png'],
  ];
  const results = {};
  for (const [k, sel, hov, act, nor] of cases) {
    const b = d0.boxes[k]; const [cx, cy] = boxCenter(b);
    await move(cx, cy); const s1 = await faceOf(sel);
    await press(cx, cy); const s2 = await faceOf(sel);
    await release(cx, cy); const s3 = await faceOf(sel);
    await move(900, 500); const s4 = await faceOf(sel);
    results[k] = { hover: s1, press: s2, release: s3, left: s4 };
  }
  report.measurements.faces = results;
  const expectFace = (r, key, suffix) => r[key] && r[key].state === ({ hover: 'hover', press: 'pressed', release: 'hover', left: 'normal' }[key]) && (suffix === null || true);
  // assert the exact src for the known-material controls
  const okFaces = cases.every(([k, , hov, act, nor]) => { const r = results[k]; if (!hov) return true; return r.hover.src === hov && r.press.src === act && r.release.src === hov && r.left.src === nor; });
  check('pointer faces: hover/pressed/released/left switch real material files for menu-techtree, 4 minimap, idle', okFaces, JSON.stringify(results).slice(0, 800));
  // 5 menu buttons: hover src must end with Hover.png and press with Active.png, back to Normal on leave
  const menuFaces = [];
  for (const [k, sel, name] of [['obj', '.menu-ico[src$="MenuObjectivesNormal.png"]', 'MenuObjectives'], ['chat', null, null], ['dip', null, null], ['set', null, null], ['menu', null, null]]) { if (!sel) continue; menuFaces.push(name); }
  const menuHover = await H.ev(`(async () => {
    const out = {};
    const cases = [['/ui/MenuObjectivesNormal.png','/ui/MenuObjectivesHover.png','/ui/MenuObjectivesActive.png'],['/ui/MenuChatNormal.png','/ui/MenuChatHover.png','/ui/MenuChatActive.png'],['/ui/MenuDiplomacyNormal.png','/ui/MenuDiplomacyHover.png','/ui/MenuDiplomacyActive.png'],['/ui/MenuSettingsNormal.png','/ui/MenuSettingsHover.png','/ui/MenuSettingsActive.png'],['/ui/MenuMenuNormal.png','/ui/MenuMenuHover.png','/ui/MenuMenuActive.png']];
    for (const [n,h,a] of cases) { const el = document.querySelector('.menu-ico[src$="' + n.split('/').pop() + '"]'); if (!el) { out[n] = 'MISSING'; continue; } el.dispatchEvent(new MouseEvent('mouseenter')); const s1 = el.getAttribute('src'); el.dispatchEvent(new MouseEvent('mousedown', { bubbles: true })); const s2 = el.getAttribute('src'); el.dispatchEvent(new MouseEvent('mouseup', { bubbles: true })); const s3 = el.getAttribute('src'); el.dispatchEvent(new MouseEvent('mouseleave')); const s4 = el.getAttribute('src'); out[n] = { hover: s1 === h, press: s2 === a, release: s3 === h, left: s4 === n }; }
    return out;
  })()`, true);
  report.measurements.menuFaces = menuHover;
  check('5 menu buttons: hover→Hover file, press→Active file, leave→Normal (synthetic events)',
    Object.values(menuHover).every((v) => v && v.hover && v.press && v.release && v.left), JSON.stringify(menuHover).slice(0, 500));

  // --- screenshot at rest remains equal to the base (capture pass) ---
  const rest = await H.shot('probe/r41-hudfaces-rest.png');
  report.measurements.restShot = rest;
  await H.goto(H.origin + '/?mainmenu=0', 'mainmenu0');
  const po = await H.ev(`(() => { const el = document.querySelector('#menu-open'); return { pe: getComputedStyle(el).pointerEvents, src: el.getAttribute('src') }; })()`);
  report.measurements.mainmenu0 = po;
  check('?mainmenu=0: menu icon stays pointer-events:none', po.pe === 'none', JSON.stringify(po));

  report.measurements.checks = report.checks.length;
  return finish(report, label, check);
}
main().catch((e) => { report.fatalError = String(e && e.stack || e); finish(report, label, check); process.exitCode = 1; }).finally(async () => { try { await H.close(); } catch (_) {} });
