#!/usr/bin/env node
// r36-menus independent review: default boot (no query) must stay mainmenu-OFF; F10 must not open menu by default.
// Uses menus candidate snapshot + candidate transport (serves /mainmenu from snap).
import fs from 'node:fs';
import path from 'node:path';
import { createHarness, makeReport, makeCheck, sleep } from '../menus-review/tools/r30_lib.mjs';
const GATE = path.resolve('/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r36/gate/menus-review');
const snap = path.join(GATE, 'snap');
const report = makeReport('aoe-r36-menus-default-probe/1', snap);
const check = makeCheck(report);
const H = createHarness(report, { snap, minFree: Number(process.env.R30_MIN_FREE || 80) });
try {
  await H.start();
  await H.goto(H.origin + '/', 'default');
  await sleep(500);
  let s = JSON.parse(await H.ev(`JSON.stringify(window.__GAME_UI__.api.getMainMenuState())`));
  report.measurements.initial = { open: s.open, enabled: s.enabled ?? null, items: (s.items || []).map((i) => ({ act: i.act, visible: i.visible })) };
  check('default boot: mainmenu closed', s.open === false, JSON.stringify(report.measurements.initial));
  await H.keyPress('F10');
  await sleep(400);
  s = JSON.parse(await H.ev(`JSON.stringify(window.__GAME_UI__.api.getMainMenuState())`));
  report.measurements.afterF10 = { open: s.open };
  check('default boot: F10 does not open mainmenu', s.open === false, JSON.stringify(report.measurements.afterF10));
  await H.keyPress('Escape');
  await sleep(400);
  s = JSON.parse(await H.ev(`JSON.stringify(window.__GAME_UI__.api.getMainMenuState())`));
  report.measurements.afterEsc = { open: s.open };
  check('default boot: Esc does not open mainmenu', s.open === false, JSON.stringify(report.measurements.afterEsc));
  const st = await H.api('getState');
  report.measurements.state = { frame: st.frame, frameCount: st.frameCount, ready: st.ready, errors: st.errors || null };
  check('no exceptions/console/http', report.exceptions.length === 0 && report.consoleErrors.length === 0 && report.httpErrors.length === 0, JSON.stringify({ ex: report.exceptions, ce: report.consoleErrors, he: report.httpErrors }));
  report.ok = report.checks.every((c) => c.ok === true);
  await H.shot('menus-default-boot.png');
} catch (e) { console.error('FATAL', e && e.stack || e); report.fatal = String(e && e.message || e); report.ok = false; }
try { await H.close(); } catch (_) {}
fs.writeFileSync(path.join(GATE, 'results', 'r36-menus-default.json'), JSON.stringify(report, null, 2));
console.log('RESULT ok=', report.ok);
process.exit(report.ok ? 0 : 1);
