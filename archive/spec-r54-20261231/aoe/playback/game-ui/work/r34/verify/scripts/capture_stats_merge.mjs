#!/usr/bin/env node
// capture_stats_merge.mjs — R33 merge gate: open /?stats=1 on the merged snapshot, capture the 5
// statistics tabs into merge/shots/stats-merge-tabN.png and record state/errors. Adapted from
// work/r33/stats/scripts/capture_r33_stats.mjs (tab loop only).
import fs from 'node:fs';
import path from 'node:path';
import { snapshotDir, makeReport, createHarness, finish, sleep, GATE } from './r30_lib.mjs';
const arg = (n, d) => { const i = process.argv.indexOf('--' + n); return i >= 0 ? process.argv[i + 1] : d; };
const snap = snapshotDir(arg('snap'));
const label = arg('label', 'stats-merge');
const report = makeReport('aoe-r33-merge-stats/1', snap);
const H = createHarness(report, { snap, minFree: Number(process.env.R30_MIN_FREE || 200) });
const tabs = [];
try {
  await H.start();
  await H.goto(H.origin + '/?stats=1', 'stats');
  await H.waitFor(async () => { const s = await H.ev('JSON.stringify({open:window.__GAME_UI__.state.statsOpen, loaded:window.__GAME_UI__.state.statsLoaded})'); const j = JSON.parse(s); return j.open && j.loaded; }, 60000, 'stats open+loaded');
  await sleep(600);
  for (const tab of [1, 2, 3, 4, 5]) {
    const click = await H.ev(`(() => { const b = document.querySelector('#stats-hotspots button.st-tab[data-tab="${tab}"]'); if (!b) return 'nobtn'; b.click(); return 'ok'; })()`);
    await sleep(320);
    const g = await H.ev(`JSON.stringify((() => { const s = window.__GAME_UI__.state; const g = window.__GAME_UI__.api.getStatsState(); return { tab: s.statsTab, open: s.statsOpen, loaded: s.statsLoaded, drawMs: s.statsDrawMs ?? null, rows: g && g.rows ? g.rows.length : null, screen: (() => { const e = document.querySelector('#stats-screen'); return e ? e.hidden : null; })() }; })())`);
    const name = `stats-merge-tab${tab}.png`;
    const f = await H.shot(name);
    tabs.push({ tab, click, state: JSON.parse(g), file: path.relative(GATE, f) });
    console.log('STATS tab', tab, 'click', click, g);
  }
  const st = await H.api('getState');
  report.measurements = { frame: st.frame, statsTab: st.statsTab, tabs };
  report.ok = report.exceptions.length === 0 && report.consoleErrors.length === 0 && report.logErrors.length === 0 && tabs.every((t) => t.click === 'ok');
  fs.writeFileSync(path.join(GATE, 'results', label + '.json'), JSON.stringify(report, null, 2));
  console.log('STATS-SUMMARY', label, 'ok', report.ok, 'ex', report.exceptions.length, 'ce', report.consoleErrors.length, 'le', report.logErrors.length);
} catch (e) { console.error('FATAL', e && e.stack || e); report.fatal = String(e && e.message || e); try { fs.writeFileSync(path.join(GATE, 'results', label + '-FAILED.json'), JSON.stringify(report, null, 2)); } catch (_) {} process.exitCode = 1; }
try { await H.close(); } catch (_) {}
process.exit(process.exitCode || 0);
