#!/usr/bin/env node
// R38-PROMOTE: quantify the CPU cost side of the R38 sprite path on the live 54420 server.
// Plays ~4 s at 1x with the default (R38 exact sprite path ON) and with ?r38=0 (old approximate path),
// reading the app's own ST.r38Calls / ST.r38Pixels counters, render time and frames advanced.
import fs from 'node:fs';
import path from 'node:path';
import { createHarness, makeReport, makeCheck, sleep } from './r30_lib.mjs';
const GATE = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const snap = path.resolve(GATE, '..', '..', '..', 'public');
const report = makeReport('aoe-r38-promote-cost/1', snap);
const check = makeCheck(report);
const H = createHarness(report, { snap, minFree: Number(process.env.R38_MIN_FREE || 150), liveOrigin: process.env.R38_LIVE_ORIGIN || 'http://127.0.0.1:54420' });
const EXPR = `(() => { const S = window.__GAME_UI__.state; const s = window.__GAME_UI__.api.getState();
  return { frame: s.frame, playing: s.playing, renders: s.renders, renderTotalMs: s.renderTotalMs, renderMs: s.renderMs,
    r38Exact: S.r38Exact, r38Calls: S.r38Calls || 0, r38Pixels: S.r38Pixels || 0,
    scratch: S.apScratch ? { w: S.apScratch.width, h: S.apScratch.height } : null,
    ctxWillRead: (() => { try { return S.apScratch ? S.apScratch.getContext('2d').getContextAttributes().willReadFrequently : null; } catch (e) { return String(e); } })(),
    scratchPeakMB: s.ap.scratchPeakMB, scratchMB: s.ap.scratchMB, peakTotalMB: s.ap.peakTotalMB }; })()`;

async function run(q, label) {
  await H.goto(H.origin + '/' + q, label);
  await H.api('setSpeed', 1);
  await H.api('seekFrame', 1200);
  await H.waitFor(async () => { const s = await H.api('getState'); return s.playing === false && s.frame === 1200 && s.rows > 0; }, 90000, label + ' ready');
  await H.api('waitAssets', 15000); await sleep(800);
  // one warm-up play second to let the page cache settle
  await H.api('play'); await sleep(1000); await H.api('pause'); await sleep(500);
  const a = await H.ev(EXPR);
  await H.api('play'); await sleep(4000); await H.api('pause'); await sleep(600);
  const b = await H.ev(EXPR);
  const frames = b.frame - a.frame, renders = b.renders - a.renders;
  const rec = { query: q, label, a, b, frames, renders,
    callsPerFrame: renders ? Math.round((b.r38Calls - a.r38Calls) / renders * 10) / 10 : 0,
    pixelsPerFrameMpx: renders ? Math.round((b.r38Pixels - a.r38Pixels) / renders / 1e6 * 100) / 100 : 0,
    renderTotalMsPerRender: renders ? Math.round((b.renderTotalMs - a.renderTotalMs) / renders * 100) / 100 : null,
    wallRenderMsPerRender: renders ? Math.round((b.renderMs - a.renderMs) / renders * 100) / 100 : null,
    playedFps: Math.round(frames / 4.0 * 100) / 100 };
  console.log('COST', JSON.stringify(rec));
  return rec;
}
async function main() {
  await H.start();
  const on = await run('?r38=1', 'cost-r38-on');
  const off = await run('', 'cost-default-old');
  report.measurements.first = on; report.measurements.second = off;
  check('?r38=1: exact path active and CPU composite runs (calls>0)', on.r38Exact === true && on.callsPerFrame > 0, JSON.stringify({ callsPerFrame: on.callsPerFrame, mpx: on.pixelsPerFrameMpx, ms: on.renderTotalMsPerRender, fps: on.playedFps }));
  check('default (old path) has no R38 composites', off.r38Exact === false && off.callsPerFrame === 0, JSON.stringify({ callsPerFrame: off.callsPerFrame, ms: off.renderTotalMsPerRender, fps: off.playedFps }));
  report.ok = report.checks.every((c) => c.ok === true);
  fs.writeFileSync(path.join(GATE, 'results', 'r38-promote-cost.json'), JSON.stringify(report, null, 2));
  console.log('RESULT ok=', report.ok);
}
main().catch((e) => { console.error('FATAL', e && e.stack || e); report.fatal = String(e && e.stack || e).slice(0, 2000); try { fs.writeFileSync(path.join(GATE, 'results', 'r38-promote-cost.json'), JSON.stringify(report, null, 2)); } catch (_) {} process.exitCode = 1; }).finally(async () => { try { await H.close(); } catch (_) {} });
