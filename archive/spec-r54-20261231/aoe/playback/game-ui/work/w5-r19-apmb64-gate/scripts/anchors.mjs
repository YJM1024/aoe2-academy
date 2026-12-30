#!/usr/bin/env node
// W5-R19 APMB64 GATE — independent 18-anchor capture, headless=new + GPU on, isolated snapshot origin.
// Per spec: seekFrame(frame) -> waitAssets(20000) -> setManualCamera(u,v,s) -> sleep(settle) -> waitAssets(20000) -> sleep(post) -> screenshot PNG.
// Usage: node scripts/anchors.mjs --label anchors-base-a --app variants/app-baseline.js --expect-budget 48
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { startOrigin, startChrome, readGpu, arg, sleep, sha256, stage, hostCpuPercent, cpuTimes, ROOT } from './common.mjs';

const LABEL = arg('label', 'anchors');
const APP = path.resolve(ROOT, arg('app', 'variants/app-baseline.js'));
const EXPECT_BUDGET = Number(arg('expect-budget', '0'));
const SPECS_FILE = path.resolve(ROOT, arg('specs', 'scripts/specs18.json'));
const SETTLE_MS = Number(arg('settle-ms', 1300));
const POST_MS = Number(arg('post-ms', 400));
const OUTDIR = path.join(ROOT, 'shots', LABEL);
const RESULTS = path.join(ROOT, 'results'); fs.mkdirSync(RESULTS, { recursive: true });
const TMP = path.join(ROOT, 'tmp', 'anchors'); fs.mkdirSync(TMP, { recursive: true });
const specs = JSON.parse(fs.readFileSync(SPECS_FILE, 'utf8'));

const report = {
  schema: 'aoe-w5-r19-apmb64-gate-anchors/1', kind: 'anchors', generated_at: new Date().toISOString(), label: LABEL, loadavgAtStart: os.loadavg(),
  inputs: { mode: 'headless=new', gpu: 'on', app: APP, appSha256: sha256(fs.readFileSync(APP)), expectBudgetMB: EXPECT_BUDGET, specsFile: SPECS_FILE, specsSha256: sha256(fs.readFileSync(SPECS_FILE)), settleMs: SETTLE_MS, postMs: POST_MS, viewport: { width: 1920, height: 1080, deviceScaleFactor: 1 } },
  consoleErrors: [], anchors: [],
};
let origin = null, ctx = null;
const host0 = cpuTimes();
try {
  origin = await startOrigin(APP, TMP);
  report.origin = origin.info;
  if (origin.info.servedAppSha256 !== origin.info.requestedAppSha256) throw new Error('served /app.js sha mismatch');
  ctx = await startChrome({ label: LABEL, tmpBase: TMP });
  report.chromePid = ctx.chrome.pid; report.chromeVersion = ctx.chromeVersion; report.inputs.chromeArgs = ctx.args;
  report.gpuInfo = await readGpu(ctx);
  stage('anchors ' + LABEL + ' gpu=' + (report.gpuInfo?.webgl?.unmaskedRenderer || 'null'));
  const tNav = Date.now();
  await ctx.cdp('Page.navigate', { url: origin.origin + '/' });
  const ready = await ctx.waitFor(async () => { const s = await ctx.js('window.__GAME_UI__ && window.__GAME_UI__.api.getState ? window.__GAME_UI__.api.getState() : null'); if (s && s.ready) return s; if (s && s.errors) throw new Error('page error ' + s.errors); return null; }, 120000, 'ready');
  report.loadTiming = { navStartWall: tNav, readyObservedMs: Date.now() - tNav, appLoadMs: ready.loadMs ?? null };
  report.windowMetrics = await ctx.js(`({ inner: [innerWidth, innerHeight], dpr: devicePixelRatio, visibility: document.visibilityState, ua: navigator.userAgent })`);
  await ctx.api('waitAssets', 20000); await sleep(300);
  { const s = await ctx.api('getState'); report.armCheck = { expectBudgetMB: EXPECT_BUDGET, budgetMB: s.ap?.budgetMB ?? null, limitsDefault: s.ap?.limitsDefault ?? null, limitsQuery: s.ap?.limitsQuery ?? null, ok: (EXPECT_BUDGET ? s.ap?.budgetMB === EXPECT_BUDGET : true) }; if (!report.armCheck.ok) throw new Error('arm budget check failed: ' + JSON.stringify(report.armCheck)); }
  fs.mkdirSync(OUTDIR, { recursive: true });
  for (const sp of specs) {
    const t0 = Date.now();
    await ctx.api('seekFrame', sp.frame); await sleep(100);
    await ctx.api('waitAssets', 20000);
    await ctx.js(`(() => window.__GAME_UI__.api.setManualCamera(${sp.u},${sp.v},${sp.s}))()`);
    await sleep(SETTLE_MS);
    await ctx.api('waitAssets', 20000);
    await sleep(POST_MS);
    const st = await ctx.api('getState');
    const r = await ctx.cdp('Page.captureScreenshot', { format: 'png', fromSurface: true, captureBeyondViewport: false });
    const buf = Buffer.from(r.data, 'base64');
    const file = path.join(OUTDIR, sp.name + '.png'); fs.writeFileSync(file, buf);
    const row = {
      name: sp.name, frame: sp.frame, actualFrame: st.frame, renders: st.renders, captureMs: Date.now() - t0,
      shotFile: path.relative(ROOT, file), bytes: buf.length, width: buf.readUInt32BE(16), height: buf.readUInt32BE(20), sha256: sha256(buf),
      cam: st.cam ? { u: st.cam.u, v: st.cam.v, zoom: st.cam.zoom, manual: st.cam.manual, enabled: st.cam.enabled } : null,
      ap: { budgetMB: st.ap?.budgetMB, peakPixelsMB: st.ap?.peakPixelsMB, peakCommittedMB: st.ap?.peakCommittedMB, peakTotalMB: st.ap?.peakTotalMB, peakLiveCount: st.ap?.peakLiveCount, loadedImgs: st.ap?.loadedImgs, pixelsMB: st.ap?.pixelsMB, evicted: st.ap?.evicted, admissionViolations: st.ap?.admissionViolations, loadedCount: st.ap?.loadedCount, failedImgs: st.ap?.failedImgs, selectedEffectiveBytesMB: st.ap?.scheduler?.selectedEffectiveBytesMB, selectedPages: st.ap?.scheduler?.selectedPages, skippedPages: st.ap?.scheduler?.skippedPages, selectedImages: st.ap?.scheduler?.selectedImages, demandPages: st.ap?.scheduler?.demandPages, selectedDrawables: st.ap?.scheduler?.selectedDrawables },
      pageErrors: st.errors || null, ready: st.ready,
    };
    report.anchors.push(row);
    stage(`${LABEL} ${sp.name} frame=${row.actualFrame} renders=${row.renders} ${row.captureMs}ms peakPx=${row.ap.peakPixelsMB} total=${row.ap.peakTotalMB} loadedImgs=${row.ap.loadedImgs} sha=${row.sha256.slice(0, 12)} errs=${JSON.stringify(st.errors || null)}`);
  }
  report.hostCpuPercent = hostCpuPercent(host0, cpuTimes());
  report.loadavgAtEnd = os.loadavg();
} catch (e) {
  report.fatal = String(e?.stack || e); report.consoleErrors.push(String(e?.message || e).slice(0, 500)); console.error('GATE-ANCHORS ERROR:', e?.stack || e);
} finally {
  try { if (ctx) await ctx.close(); } catch (_) {}
  try { if (origin) await origin.close(); } catch (_) {}
  report.finishedAt = new Date().toISOString(); report.loadavgAtEnd = report.loadavgAtEnd || os.loadavg();
  const out = path.join(RESULTS, LABEL + '.json'); fs.writeFileSync(out, JSON.stringify(report, null, 1));
  console.log('GATE-ANCHORS report ->', out, 'fatal=', report.fatal ? 'yes' : 'no');
  process.exit(report.fatal ? 1 : 0);
}
