#!/usr/bin/env node
// W5-R19 APMB64 GATE — 30s steady-state perf + memory benchmark, headless=new + GPU, isolated snapshot origin.
// Adapted from W5-R19 FPS bench-gpu.mjs (same play window / trueDraw / rAF definitions) with gate additions:
//  - page-load timing (readyObservedMs, loadMs, paint/navigation entries)
//  - full app state at memory checkpoints (all AP atomics: peakPixelsMB, peakCommittedMB, peakTotalMB, scheduler snapshot)
//  - 500ms whole-tree RSS polling (phase max) in addition to checkpoints
//  - arm budget verification (ap.limitsDefault / budgetMB)
// Usage: node scripts/gate-bench.mjs --label bench-r1-base --app variants/app-baseline.js --expect-budget 48
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import crypto from 'node:crypto';
import { startOrigin, startChrome, readGpu, arg, flag, sleep, sha256, stage, cpuTimes, hostCpuPercent, sampleChromeTree, swapInfo, ROOT, GUI, SNAP } from './common.mjs';

const LABEL = arg('label', 'run');
const APP = path.resolve(ROOT, arg('app', 'variants/app-baseline.js'));
const EXPECT_BUDGET = Number(arg('expect-budget', '0'));
const QUERY = arg('query', '');
const FRAME = Number(arg('frame', 1200));
const TRACE_ID = Number(arg('traceId', 2959));
const PLAY_MS = Number(arg('play-ms', 30000));
const STEADY_SKIP_MS = Number(arg('steady-skip-ms', 5000));
const SAMPLE_MS = Number(arg('sample-ms', 10000));
const RSS_POLL_MS = Number(arg('rss-poll-ms', 500));
const VIEW_W = 1920, VIEW_H = 1080;
const RESULTS = path.join(ROOT, 'results'); fs.mkdirSync(RESULTS, { recursive: true });
const TMP = path.join(ROOT, 'tmp', 'bench'); fs.mkdirSync(TMP, { recursive: true });

const report = {
  schema: 'aoe-w5-r19-apmb64-gate-bench/1', kind: 'bench', generated_at: new Date().toISOString(), label: LABEL,
  loadavgAtStart: os.loadavg(),
  env: { platform: process.platform, arch: process.arch, node: process.version, cpus: os.cpus().length, totalMemBytes: os.totalmem(), hostname: os.hostname() },
  inputs: {
    mode: 'headless=new', gpu: 'on', app: APP, appSha256: sha256(fs.readFileSync(APP)), expectBudgetMB: EXPECT_BUDGET, query: QUERY,
    indexHtmlSha256: sha256(fs.readFileSync(path.join(SNAP, 'index.html'))), appCssSha256: sha256(fs.readFileSync(path.join(SNAP, 'app.css'))), uiFontsJsSha256: sha256(fs.readFileSync(path.join(SNAP, 'ui-fonts.js'))),
    serverMjs: path.join(GUI, 'server.mjs'), serverMjsSha256: sha256(fs.readFileSync(path.join(GUI, 'server.mjs'))),
    frame: FRAME, traceId: TRACE_ID, playMs: PLAY_MS, steadySkipMs: STEADY_SKIP_MS, sampleMs: SAMPLE_MS, rssPollMs: RSS_POLL_MS, viewport: { width: VIEW_W, height: VIEW_H, deviceScaleFactor: 1 },
  },
  consoleErrors: [],
};

const checkpoints = [];
const host0 = cpuTimes(); const tAppStart = Date.now();
let origin = null, ctx = null, rssPoll = null, poller = null;
const rssPhases = {};
function summarizePoll() {
  if (!rssPoll) return null;
  const ph = {};
  for (const s of rssPoll.samples) { const g = ph[s.phase] || (ph[s.phase] = { n: 0, maxMB: 0, minMB: 1e9, firstMB: null, lastMB: null }); g.n++; g.maxMB = Math.max(g.maxMB, s.rssMB); g.minMB = Math.min(g.minMB, s.rssMB); if (g.firstMB === null) g.firstMB = s.rssMB; g.lastMB = s.rssMB; }
  return { intervalMs: RSS_POLL_MS, intervalNote: 'intervalMs is the requested poll interval; phase windows as labelled in samples[].phase (t is ms since process start)', totalSamples: rssPoll.samples.length, phases: ph, samples: rssPoll.samples };
}

try {
  // 1s host CPU sample at start (before any Chrome)
  { const a = cpuTimes(); await sleep(1000); const b = cpuTimes(); report.hostCpuPercentStart1s = hostCpuPercent(a, b); }
  report.loadavgAfter1s = os.loadavg();
  report.quiet = { load1AtStart: report.loadavgAtStart[0], load5AtStart: report.loadavgAtStart[1], load15AtStart: report.loadavgAtStart[2], hostCpuPercentStart1s: report.hostCpuPercentStart1s, exploratoryStart: report.loadavgAtStart[0] > 10 };

  origin = await startOrigin(APP, TMP);
  report.origin = origin.info;
  report.upstream = { port: origin.info.upstreamPort, pid: origin.info.upstreamPid };
  if (origin.info.servedAppSha256 !== origin.info.requestedAppSha256) throw new Error('served /app.js sha mismatch');
  stage('origin ' + origin.origin + ' app=' + origin.info.servedAppSha256.slice(0, 12));

  ctx = await startChrome({ label: LABEL, tmpBase: TMP });
  report.chromePid = ctx.chrome.pid; report.chromeVersion = ctx.chromeVersion; report.inputs.chromeArgs = ctx.args; report.inputs.profileDir = ctx.profileDir;
  report.gpuInfo = await readGpu(ctx);
  stage('gpu ' + JSON.stringify(report.gpuInfo?.webgl?.unmaskedRenderer || report.gpuInfo?.gpuError || null));
  const gpuRenderer = report.gpuInfo?.webgl?.unmaskedRenderer || null;
  report.quiet.gpuRenderer = gpuRenderer;

  // RSS poller (whole Chrome tree; light enough at 500ms; identical for both arms)
  rssPoll = { on: true, phase: 'boot', samples: [] };
  poller = setInterval(() => { if (!rssPoll.on) return; try { const tr = sampleChromeTree(ctx.chrome.pid, ctx.profileDir); rssPoll.samples.push({ t: Date.now() - tAppStart, phase: rssPoll.phase, rssMB: tr.totalRssMB, byType: tr.byType }); } catch (e) {} }, RSS_POLL_MS);

  async function sampleMemory(name, extra = {}) {
    const t = Date.now();
    let tree = null; try { tree = sampleChromeTree(ctx.chrome.pid, ctx.profileDir); } catch (e) { tree = { error: String(e) }; }
    const cp = { name, at: new Date().toISOString(), wall: t, tFromStartMs: t - tAppStart, rss: tree, cdp: {}, app: null, host: { loadavg: os.loadavg(), swap: swapInfo() }, ...extra };
    try { const hu = await ctx.cdp('Runtime.getHeapUsage'); cp.cdp.heapUsage = { usedMB: +(hu.usedSize / 1048576).toFixed(2), totalMB: +(hu.totalSize / 1048576).toFixed(2), embedderUsedMB: +(hu.embedderHeapUsedSize / 1048576).toFixed(2), backingStorageMB: +(hu.backingStorageSize / 1048576).toFixed(2) }; } catch (e) { cp.cdp.heapUsageError = String(e).slice(0, 200); }
    try { cp.cdp.dom = await ctx.cdp('Memory.getDOMCounters'); } catch (e) { cp.cdp.domError = String(e).slice(0, 200); }
    try {
      const m = await ctx.cdp('Performance.getMetrics'); const pick = {}; for (const x of m.metrics || []) if (['JSHeapUsedSize', 'JSHeapTotalSize', 'Nodes', 'Documents', 'JSEventListeners', 'Frames', 'LayoutCount', 'RecalcStyleCount', 'ScriptDuration', 'TaskDuration', 'Timestamp', 'ProcessTime', 'ThreadTime'].includes(x.name)) pick[x.name] = x.value;
      if (pick.JSHeapUsedSize !== undefined) { pick.JSHeapUsedMB = +(pick.JSHeapUsedSize / 1048576).toFixed(2); pick.JSHeapTotalMB = +(pick.JSHeapTotalSize / 1048576).toFixed(2); }
      cp.cdp.perf = pick;
    } catch (e) { cp.cdp.perfError = String(e).slice(0, 200); }
    try { cp.app = await ctx.api('getState'); } catch (e) { cp.appError = String(e).slice(0, 200); }
    checkpoints.push(cp);
    return cp;
  }

  // navigate
  const navStartWall = Date.now();
  await ctx.cdp('Page.navigate', { url: origin.origin + '/' + QUERY });
  rssPoll.phase = 'load';
  const ready = await ctx.waitFor(async () => { const s = await ctx.js('window.__GAME_UI__ && window.__GAME_UI__.api.getState ? window.__GAME_UI__.api.getState() : null'); if (s && s.ready) return s; if (s && s.errors) throw new Error('page error ' + s.errors); return null; }, 120000, 'ready');
  const readySeenWall = Date.now();
  report.loadTiming = { navStartWall, readySeenWall, readyObservedMs: readySeenWall - navStartWall, appLoadMsAtReady: ready.loadMs ?? null, appRendersAtReady: ready.renders ?? null, appFrameAtReady: ready.frame ?? null, appRenderTotalMsAtReady: ready.renderTotalMs ?? null };
  stage('ready observedMs=' + report.loadTiming.readyObservedMs + ' appLoadMs=' + ready.loadMs);
  report.windowMetrics = await ctx.js(`({ inner: [innerWidth, innerHeight], dpr: devicePixelRatio, screen: [screen.width, screen.height, screen.availWidth, screen.availHeight], outer: [outerWidth, outerHeight], visibility: document.visibilityState, hasFocus: document.hasFocus(), ua: navigator.userAgent })`);
  report.loadTiming.paintNavigation = await ctx.js(`(() => ({ paint: performance.getEntriesByType('paint').map((e) => ({ name: e.name, startTime: Math.round(e.startTime * 10) / 10 })), nav: (() => { const n = performance.getEntriesByType('navigation')[0]; return n ? { domInteractive: Math.round(n.domInteractive), domContentLoadedEventEnd: Math.round(n.domContentLoadedEventEnd), loadEventEnd: Math.round(n.loadEventEnd), responseEnd: Math.round(n.responseEnd), duration: Math.round(n.duration) } : null; })() }))()`);
  await sleep(700); await ctx.api('waitAssets', 20000); await sleep(250);
  // arm check: budget must match the expected default of this variant
  { const s = await ctx.api('getState'); report.armCheck = { expectBudgetMB: EXPECT_BUDGET, budgetMB: s.ap?.budgetMB ?? null, limitsDefault: s.ap?.limitsDefault ?? null, limitsQuery: s.ap?.limitsQuery ?? null, schedEnabled: s.ap?.schedEnabled ?? null, ok: (EXPECT_BUDGET ? s.ap?.budgetMB === EXPECT_BUDGET : true) }; if (!report.armCheck.ok) throw new Error('arm budget check failed: ' + JSON.stringify(report.armCheck)); }
  await sampleMemory('afterLoad', { note: 'ready + sleep700 + waitAssets(20000) + sleep250, before seekFrame(1200)' });
  rssPoll.phase = 'idle';

  // gotoFrame(1200) sequence identical to W5-R16/R18/R19 bench
  rssPoll.phase = 'seek';
  const tSeek0 = Date.now();
  await ctx.api('seekFrame', FRAME); await sleep(120); await ctx.api('apReset'); await sleep(300); await ctx.api('cameraReset'); await sleep(300); await ctx.api('waitAssets', 20000); await sleep(350);
  report.gotoFrameMs = Date.now() - tSeek0; stage('gotoFrame ' + report.gotoFrameMs + 'ms');
  await sampleMemory('afterSeek', { note: 'gotoFrame(1200)+apReset+cameraReset+waitAssets' });
  rssPoll.phase = 'idle';

  const snapshotRaw = () => ctx.api('getState');
  const sBefore = await snapshotRaw(); report.before = sBefore; stage('before renders=' + sBefore.renders + ' frame=' + sBefore.frame + ' peakPixelsMB=' + sBefore.ap?.peakPixelsMB + ' loadedImgs=' + sBefore.ap?.loadedImgs);

  // probe + play window
  await ctx.js(`(() => { const P = window.__W5R19PROBE__ = { on: true, frames: [] }; const loop = (t) => { if (!P.on) return; const S = window.__GAME_UI__.state; P.frames.push({ t, playing: !!S.playing, frame: S.frame, tt: S.interpT || 0, active: !!(S.interpEnabled && S.playing && S.interpT > 0 && S.interpLook && S.interpLook.frame === S.frame + 1 && S.dataFrame === S.frame) }); requestAnimationFrame(loop); }; requestAnimationFrame(loop); return true; })()`);
  await ctx.api('startInterpTrace', TRACE_ID, 20000);
  await sampleMemory('prePlay', { note: 'probe installed, trace started, immediately before play' });
  let procBefore = null; try { procBefore = await ctx.bcdp('SystemInfo.getProcessInfo'); } catch (e) {}
  const hostPlay0 = cpuTimes(); const wall0 = Date.now(); const loadBeforePlay = os.loadavg();
  rssPoll.phase = 'play';
  const playInfo = await ctx.js(`(() => { const t = performance.now(); window.__GAME_UI__.api.play(); return { playCallPageMs: performance.now(), tBefore: t }; })()`);
  stage('playing');
  const samplesDuring = [];
  const tPlayStart = Date.now();
  if (SAMPLE_MS > 0) {
    let nextSampleAt = SAMPLE_MS;
    while (Date.now() - tPlayStart < PLAY_MS) {
      const remaining = PLAY_MS - (Date.now() - tPlayStart);
      const wait = Math.min(remaining, Math.max(0, nextSampleAt - (Date.now() - tPlayStart)));
      if (wait > 0) await sleep(Math.min(wait, 500)); else { const cp = await sampleMemory('play_' + (nextSampleAt / 1000) + 's', { playElapsedMs: Date.now() - tPlayStart }); samplesDuring.push(cp); nextSampleAt += SAMPLE_MS; }
      if (Date.now() - tPlayStart >= nextSampleAt && Date.now() - tPlayStart >= PLAY_MS) break;
      if (nextSampleAt > PLAY_MS) { await sleep(PLAY_MS - (Date.now() - tPlayStart)); break; }
    }
  } else await sleep(PLAY_MS);
  while (Date.now() - tPlayStart < PLAY_MS) await sleep(Math.min(200, PLAY_MS - (Date.now() - tPlayStart)));
  const pauseInfo = await ctx.js(`(() => { const ms = performance.now(); window.__GAME_UI__.api.pause(); const s = window.__GAME_UI__.api.getState(); return { pauseMs: ms, atPause: s }; })()`);
  report.windowMs = Date.now() - wall0; report.hostCpuPercentWindow = hostCpuPercent(hostPlay0, cpuTimes()); report.loadavgBeforePlay = loadBeforePlay;
  report.quiet.load1BeforePlay = loadBeforePlay[0];
  report.quiet.exploratoryPlay = (loadBeforePlay[0] > 10) || ((report.hostCpuPercentWindow ?? 0) >= 90);
  rssPoll.phase = 'idle';
  stage('paused windowMs=' + report.windowMs);
  let procAfter = null; try { procAfter = await ctx.bcdp('SystemInfo.getProcessInfo'); } catch (e) {}
  report.processCpuPlayWindow = (() => {
    const map = new Map((procBefore?.processInfo || []).map((p) => [p.id, p])); const deltas = (procAfter?.processInfo || []).map((p) => { const b = map.get(p.id); return { id: p.id, type: p.type, cpuSec: Math.round((p.cpuTime - (b ? b.cpuTime : 0)) * 1000) / 1000 }; }).filter((d) => d.cpuSec > 0.02).sort((a, b) => b.cpuSec - a.cpuSec); const byType = {}; for (const d of deltas) byType[d.type] = Math.round(((byType[d.type] || 0) + d.cpuSec) * 1000) / 1000; const windowSec = Math.round(report.windowMs / 10) / 100; const cores = {}; if (windowSec > 0) for (const [k, v] of Object.entries(byType)) cores[k] = Math.round(v / windowSec * 100) / 100; return { deltas, byType, windowSec, coresByType: cores };
  })();
  await sleep(500);
  const sAfter = await snapshotRaw(); report.after = sAfter;
  const trace = await ctx.api('getInterpTrace');
  const probe = await ctx.js(`(() => { const P = window.__W5R19PROBE__; P.on = false; return { frames: P.frames }; })()`);
  let fstats = null; try { fstats = await ctx.js(`(() => { const f = window.__GAME_UI__.api.getFrameStats && window.__GAME_UI__.api.getFrameStats(); return f ? JSON.parse(JSON.stringify(f)) : null; })()`); } catch (e) {}
  report.frameStats = fstats;
  try { report.cameraState = await ctx.api('getCameraState'); report.fogState = await ctx.api('getFogState'); } catch (e) { report.cameraState = { error: String(e).slice(0, 200) }; }
  stage('collected');

  // ---- derive perf metrics (same definitions as W5-R19) -------------------------------------------
  const pStart = playInfo.playCallPageMs, pEnd = pauseInfo.pauseMs;
  const inWin = probe.frames.filter((f) => f.t >= pStart && f.t <= pEnd);
  const allIntervals = []; for (let i = 1; i < inWin.length; i++) allIntervals.push(inWin[i].t - inWin[i - 1].t);
  const steadyFrames = inWin.filter((f) => f.t >= pStart + STEADY_SKIP_MS);
  const steadyIntervals = []; for (let i = 1; i < steadyFrames.length; i++) steadyIntervals.push(steadyFrames[i].t - steadyFrames[i - 1].t);
  const pageWinMs = pEnd - pStart;
  const buckets = []; const bucketS = 5;
  for (let b = 0; b * bucketS * 1000 < pageWinMs; b++) { const lo = pStart + b * bucketS * 1000, hi = Math.min(pEnd, lo + bucketS * 1000); const fr = inWin.filter((f) => f.t >= lo && f.t < hi); const iv = []; for (let i = 1; i < fr.length; i++) iv.push(fr[i].t - fr[i - 1].t); buckets.push({ fromS: b * bucketS, toS: Math.round((hi - pStart) / 100) / 10, frames: fr.length, active: fr.filter((f) => f.active).length, fps: Math.round((fr.length / Math.max(1, hi - lo) * 1000) * 100) / 100, intervals: stats(iv) }); }
  const playingTrace = trace.filter((s) => s.ms <= pEnd);
  const activeTrace = playingTrace.filter((s) => s.active === true && s.x !== null && s.x !== undefined && s.t > 0 && s.t < 1);
  const playingProbe = inWin.filter((f) => f.playing);
  report.perf = {
    pageWindowMs: Math.round(pageWinMs * 10) / 10, wallWindowMs: report.windowMs, steadySkipMs: STEADY_SKIP_MS,
    raf: {
      callbacksInWindow: inWin.length, playingCallbacks: playingProbe.length,
      intervals: stats(allIntervals), steadyIntervals: stats(steadyIntervals),
      observedFpsOverall: pageWinMs > 0 ? Math.round((inWin.length / (pageWinMs / 1000)) * 100) / 100 : null,
      observedFpsSteady: steadyFrames.length > 1 ? Math.round(((steadyFrames.length - 1) / ((steadyFrames[steadyFrames.length - 1].t - steadyFrames[0].t) / 1000)) * 100) / 100 : null,
      steadyFpsFromP50: stats(steadyIntervals) ? Math.round(100000 / stats(steadyIntervals).p50) / 100 : null,
      activeRafCallbacks: inWin.filter((f) => f.active).length, activeRafRate: inWin.length ? Math.round(inWin.filter((f) => f.active).length / inWin.length * 1e4) / 1e4 : null,
      buckets,
    },
    interp: { traceN: trace.length, playingDraws: playingTrace.length, activeDraws: activeTrace.length, activePaintRate: playingTrace.length ? Math.round(activeTrace.length / playingTrace.length * 1e4) / 1e4 : null, activeFrames: [...new Set(activeTrace.map((s) => s.frame))] },
    frames: { before: sBefore.frame, atPause: pauseInfo.atPause.frame, advance: pauseInfo.atPause.frame - sBefore.frame, timeMsBefore: sBefore.timeMs, timeMsAtPause: pauseInfo.atPause.timeMs, contentAdvanceMs: pauseInfo.atPause.timeMs - sBefore.timeMs },
  };
  const dRenders = pauseInfo.atPause.renders - sBefore.renders;
  const rawDT = pauseInfo.atPause.renderTotalMs - sBefore.renderTotalMs;
  const rawLegacy = pauseInfo.atPause.renderMsTotal - sBefore.renderMsTotal;
  const rawMinimap = pauseInfo.atPause.minimapMs - sBefore.minimapMs;
  const rr = (v) => Math.round(v * 1000) / 1000;
  report.render = {
    rendersBefore: sBefore.renders, rendersAtPause: pauseInfo.atPause.renders, drawsInWindow: dRenders, rendersAfterPauseRepaint: sAfter.renders - pauseInfo.atPause.renders,
    drawsPerSec: pageWinMs > 0 ? Math.round((dRenders / (pageWinMs / 1000)) * 100) / 100 : null,
    trueDrawMsInWindow: rr(rawDT), trueDrawMsPerDraw: dRenders > 0 ? rr(rawDT / dRenders) : null,
    legacyPreMinimapMsInWindow: rr(rawLegacy), legacyPreMinimapMsPerDraw: dRenders > 0 ? rr(rawLegacy / dRenders) : null,
    minimapMsInWindow: rr(rawMinimap), minimapMsPerDraw: dRenders > 0 ? rr(rawMinimap / dRenders) : null,
    renderTotalMsAvgAtPause: pauseInfo.atPause.renderTotalMsAvg, renderMsAvgAtPause: pauseInfo.atPause.renderMsAvg,
    note: 'trueDraw = renderTotalMs delta at pause (full draw incl. minimap); legacyPreMinimap = renderMsTotal delta; reads in one eval immediately after pause() so the pause repaint is excluded.',
  };
  report.afterPause = { renders: sAfter.renders };

  // memory: afterPause, afterGc
  await sampleMemory('afterPause', { note: '500ms after pause (incl. 1 pause repaint)' });
  try { const gcSession = await ctx.cdp('HeapProfiler.enable').then(() => true).catch(() => false); if (gcSession) await ctx.cdp('HeapProfiler.collectGarbage'); await sleep(600); rssPoll.phase = 'gc'; await sampleMemory('afterGc', { note: 'after HeapProfiler.collectGarbage + 600ms' }); rssPoll.phase = 'end'; } catch (e) { report.gcError = String(e).slice(0, 200); }

  report.memory = { checkpoints };
  report.loadavgAtEnd = os.loadavg(); report.quiet.load1AtEnd = report.loadavgAtEnd[0];
  report.exploratory = !!(report.quiet.exploratoryStart || report.quiet.exploratoryPlay);
  report.finishedAt = new Date().toISOString();
  console.log('GATE-BENCH', LABEL, JSON.stringify({ budget: report.armCheck.budgetMB, readyObservedMs: report.loadTiming.readyObservedMs, appLoadMs: report.loadTiming.appLoadMsAtReady, gotoFrameMs: report.gotoFrameMs, fpsSteady: report.perf.raf.observedFpsSteady, rafP50: report.perf.raf.steadyIntervals?.p50, rafP90: report.perf.raf.steadyIntervals?.p90, draws: dRenders, drawsPerSec: report.render.drawsPerSec, trueDrawMs: report.render.trueDrawMsPerDraw, peakPixelsMB: report.after?.ap?.peakPixelsMB, peakPixelsMB_before: report.before?.ap?.peakPixelsMB, peakTotalMB: report.after?.ap?.peakTotalMB, loadedImgs: report.after?.ap?.loadedImgs, rssAfterSeek: checkpoints.find((c) => c.name === 'afterSeek')?.rss?.totalRssMB, rssAfterPause: checkpoints.find((c) => c.name === 'afterPause')?.rss?.totalRssMB, rssPeakPlay: summarizePoll()?.phases?.play?.maxMB, load1: report.loadavgAtStart[0], hostCpu: report.hostCpuPercentWindow, exploratory: report.exploratory }));
} catch (e) {
  report.fatal = String(e?.stack || e); report.consoleErrors.push(String(e?.message || e).slice(0, 500)); console.error('GATE-BENCH ERROR:', e?.stack || e);
} finally {
  try { if (poller) clearInterval(poller); } catch (_) {}
  if (rssPoll) { rssPoll.on = false; report.rssPoll = summarizePoll(); }
  try { if (ctx) await ctx.close(); } catch (_) {}
  try { if (origin) await origin.close(); } catch (_) {}
  report.finishedAt = report.finishedAt || new Date().toISOString(); report.loadavgAtEnd = report.loadavgAtEnd || os.loadavg();
  const out = path.join(RESULTS, LABEL + '.json'); fs.writeFileSync(out, JSON.stringify(report, null, 1));
  console.log('GATE-BENCH report ->', out);
  process.exit(report.fatal ? 1 : 0);
}

function stats(arr) { if (!arr.length) return null; const a = [...arr].sort((x, y) => x - y); const q = (p) => a[Math.min(a.length - 1, Math.floor(p * (a.length - 1)))]; const mean = a.reduce((x, y) => x + y, 0) / a.length; const variance = a.reduce((s, x) => s + (x - mean) ** 2, 0) / a.length; const r = (v) => Math.round(v * 100) / 100; return { n: a.length, min: r(a[0]), p50: r(q(0.5)), p90: r(q(0.9)), p99: r(q(0.99)), max: r(a[a.length - 1]), mean: r(mean), sd: r(Math.sqrt(variance)), over50: a.filter((x) => x > 50).length, over100: a.filter((x) => x > 100).length, over250: a.filter((x) => x > 250).length }; }
