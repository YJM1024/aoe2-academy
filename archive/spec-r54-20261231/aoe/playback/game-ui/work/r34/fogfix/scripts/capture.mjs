#!/usr/bin/env node
// r34-fogfix capture: one headless Chrome on a snapshot dir, goto with a query, seek listed frames,
// take screenshots + record state/console/network. Output: results/<label>.json, shots/<label>-f<frame>.png
import fs from 'node:fs';
import path from 'node:path';
import { snapshotDir, makeReport, createHarness, sleep, GATE } from './r30_lib.mjs';
const arg = (n, d) => { const i = process.argv.indexOf('--' + n); return i >= 0 ? process.argv[i + 1] : d; };
const snap = snapshotDir(arg('snap'));
const label = arg('label', 'cap');
const query = arg('query', '');
const frames = String(arg('frames', '1441')).split(',').map(Number);
const report = makeReport('aoe-r34-fogfix-capture/1', snap);
const H = createHarness(report, { snap, minFree: Number(process.env.R30_MIN_FREE || 200) });
const out = { frames: [] };
try {
  await H.start();
  await H.goto(H.origin + '/' + query, 'load');
  for (const f of frames) {
    await H.api('seekFrame', f);
    await sleep(Number(arg('settle', '900')));
    const st = await H.api('getState');
    const fog = await H.api('getFogState');
    const mm = await H.api('getMinimapState');
    const name = `${label}-f${f}.png`;
    await H.shot(name);
    let extra = {};
    try {
      extra = JSON.parse(await H.ev(`JSON.stringify((() => { const s = window.__GAME_UI__.state; return { rows: s.rows ? s.rows.length : null, dataFrame: s.dataFrame, renders: s.renders, fogDiag: s.fogDiag || null }; })())`));
    } catch (e) { extra = { err: String(e.message || e) }; }
    out.frames.push({ frame: st.frame, timeMs: st.timeMs, renders: st.renders, shot: name, fog, mm, extra });
    console.log('CAP', label, 'f', st.frame, 'mode', fog.mode, 'live', fog.live, 'fetched', fog.stats && fog.stats.fetched, 'hidden', fog.stats && fog.stats.entityHidden, 'error', fog.stats && fog.stats.lastError, 'mm', mm.mmFog);
  }
  const urls = (report.network.responses || []).map((r) => r.url);
  out.visibilityRequests = urls.filter((u) => u.includes('/api/visibility'));
  out.visibilityRequestCount = out.visibilityRequests.length;
  out.visibilityReqSamples = out.visibilityRequests.slice(0, 8).map((u) => decodeURIComponent(u.split('&policy=')[0] + (u.includes('policy=') ? '&policy=' + u.split('&policy=')[1] : '')));
  const fogReqs = urls.filter((u) => /fog|FOG/.test(u));
  out.fogNamedRequests = fogReqs;
  out.consoleErrors = report.consoleErrors;
  out.exceptions = report.exceptions;
  out.logErrors = report.logErrors;
  out.httpErrors = report.httpErrors;
  out.networkFailures = report.network.failures || [];
  out.hashes = report.hashes;
  out.origin = H.origin;
  fs.writeFileSync(path.join(GATE, 'results', label + '.json'), JSON.stringify({ report, out }, null, 2));
  console.log('CAP-SUMMARY', label, 'ok', !report.exceptions.length && !report.consoleErrors.length && !report.logErrors.length, 'ex', report.exceptions.length, 'ce', report.consoleErrors.length, 'le', report.logErrors.length, 'visReq', out.visibilityRequestCount);
} catch (e) { console.error('FATAL', e && e.stack || e); report.fatal = String(e && e.message || e); try { fs.writeFileSync(path.join(GATE, 'results', label + '-FAILED.json'), JSON.stringify(report, null, 2)); } catch (_) {} process.exitCode = 1; }
try { await H.close(); } catch (_) {}
process.exit(process.exitCode || 0);
