// quick DOM probe on a query: hudfix bar visibility, hudfix flag, audio state (no gesture)
import fs from 'node:fs';
import path from 'node:path';
import { snapshotDir, makeReport, createHarness, sleep, GATE } from './r30_lib.mjs';
const arg = (n, d) => { const i = process.argv.indexOf('--' + n); return i >= 0 ? process.argv[i + 1] : d; };
const snap = snapshotDir(arg('snap')); const query = arg('query', ''); const label = arg('label', 'probe-dom');
const report = makeReport('aoe-r33-probe-dom/1', snap);
const H = createHarness(report, { snap, minFree: Number(process.env.R30_MIN_FREE || 300) });
try {
  await H.start(); await H.goto(H.origin + '/' + query, 'load');
  const dom = await H.ev(`(() => { const f=(id)=>{const e=document.getElementById(id); if(!e) return null; const r=e.getBoundingClientRect(); const cs=getComputedStyle(e); return {x:r.x,y:r.y,w:r.width,h:r.height,display:cs.display,hidden:!!e.hidden, bg: cs.backgroundImage.slice(0,80)};}; return { q: location.search, hudfix: window.__HUD_FIX__, top: f('hudfix-top'), bottom: f('hudfix-bottom'), music: window.__R33_MUSIC__ ? window.__R33_MUSIC__.state() : null, colorlight: !!window.R33_LIGHT, lightCalls: window.__GAME_UI__.state.r33LightCalls||0, postCalls: window.__GAME_UI__.state.r33PostCalls||0 }; })()`);
  console.log(JSON.stringify(dom, null, 1).slice(0, 3000));
  fs.writeFileSync(path.join(GATE, 'results', label + '.json'), JSON.stringify({ dom, exceptions: report.exceptions, consoleErrors: report.consoleErrors, httpErrors: report.httpErrors }, null, 2));
} catch (e) { console.error('FATAL', e && e.stack || e); process.exitCode = 1; }
try { await H.close(); } catch (_) {}
process.exit(process.exitCode || 0);
