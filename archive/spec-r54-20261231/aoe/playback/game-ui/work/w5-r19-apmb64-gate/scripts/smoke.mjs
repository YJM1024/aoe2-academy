#!/usr/bin/env node
// W5-R19 APMB64 GATE — smoke test (headless=new + GPU, isolated snapshot origin).
// load -> ready -> seek 0/1200/1666/7413 -> manual camera -> screenshot -> play 1500ms -> pause.
// Usage: node scripts/smoke.mjs --label smoke-base --app variants/app-baseline.js --expect-budget 48
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { startOrigin, startChrome, readGpu, arg, sleep, sha256, stage, ROOT } from './common.mjs';

const LABEL = arg('label', 'smoke');
const APP = path.resolve(ROOT, arg('app', 'variants/app-baseline.js'));
const EXPECT_BUDGET = Number(arg('expect-budget', '0'));
const RESULTS = path.join(ROOT, 'results'); fs.mkdirSync(RESULTS, { recursive: true });
const SHOTS = path.join(ROOT, 'shots'); fs.mkdirSync(SHOTS, { recursive: true });
const TMP = path.join(ROOT, 'tmp', 'smoke'); fs.mkdirSync(TMP, { recursive: true });
const report = { schema: 'aoe-w5-r19-apmb64-gate-smoke/1', kind: 'smoke', generated_at: new Date().toISOString(), label: LABEL, loadavgAtStart: os.loadavg(), inputs: { mode: 'headless=new', gpu: 'on', app: APP, appSha256: sha256(fs.readFileSync(APP)), expectBudgetMB: EXPECT_BUDGET }, checks: [], consoleErrors: [] };
const check = (name, ok, detail) => { report.checks.push({ name, ok: !!ok, detail }); if (!ok) stage('SMOKE CHECK FAIL ' + name + ' ' + JSON.stringify(detail)); };
let origin = null, ctx = null;
try {
  origin = await startOrigin(APP, TMP);
  report.origin = origin.info;
  if (origin.info.servedAppSha256 !== origin.info.requestedAppSha256) throw new Error('served /app.js sha mismatch');
  ctx = await startChrome({ label: LABEL, tmpBase: TMP });
  report.chromePid = ctx.chrome.pid; report.chromeVersion = ctx.chromeVersion; report.inputs.chromeArgs = ctx.args;
  report.gpuInfo = await readGpu(ctx);
  const tNav = Date.now();
  await ctx.cdp('Page.navigate', { url: origin.origin + '/' });
  const ready = await ctx.waitFor(async () => { const s = await ctx.js('window.__GAME_UI__ && window.__GAME_UI__.api.getState ? window.__GAME_UI__.api.getState() : null'); if (s && s.ready) return s; if (s && s.errors) throw new Error('page error ' + s.errors); return null; }, 120000, 'ready');
  report.loadTiming = { navStartWall: tNav, readyObservedMs: Date.now() - tNav, appLoadMs: ready.loadMs ?? null };
  report.frameCount = ready.frameCount;
  check('ready', ready.ready === true, { ready: ready.ready, loadMs: ready.loadMs });
  check('budget', !EXPECT_BUDGET || ready.ap?.budgetMB === EXPECT_BUDGET, { budgetMB: ready.ap?.budgetMB, expect: EXPECT_BUDGET, limitsDefault: ready.ap?.limitsDefault });
  await ctx.api('waitAssets', 20000); await sleep(200);
  report.seeks = [];
  for (const f of [0, 1200, 1666, 7413]) {
    const t0 = Date.now();
    await ctx.api('seekFrame', f); const wa = await ctx.api('waitAssets', 20000); await sleep(300);
    const st = await ctx.api('getState');
    report.seeks.push({ target: f, frame: st.frame, rows: st.rows, renders: st.renders, ms: Date.now() - t0, waitOk: wa?.ok ?? null, errors: st.errors || null, peakPixelsMB: st.ap?.peakPixelsMB, loadedImgs: st.ap?.loadedImgs });
    check('seek@' + f, st.frame === f && st.rows > 0 && !(st.errors && st.errors.length), { frame: st.frame, rows: st.rows, waitOk: wa?.ok ?? null });
  }
  const cam = await ctx.api('setManualCamera', 200, -10, 1); await sleep(1000); const stShot = await ctx.api('getState');
  check('manualCamera', !!(stShot.cam && stShot.cam.manual === true), stShot.cam ? { manual: stShot.cam.manual, enabled: stShot.cam.enabled, u: stShot.cam.u, v: stShot.cam.v, zoom: stShot.cam.zoom } : null);
  const r = await ctx.cdp('Page.captureScreenshot', { format: 'png', fromSurface: true, captureBeyondViewport: false });
  const buf = Buffer.from(r.data, 'base64'); const shotFile = path.join(SHOTS, LABEL + '.png'); fs.writeFileSync(shotFile, buf);
  const w = buf.readUInt32BE(16), h = buf.readUInt32BE(20);
  report.shot = { file: path.relative(ROOT, shotFile), bytes: buf.length, width: w, height: h, sha256: sha256(buf) };
  check('screenshot-1920x1080', w === 1920 && h === 1080, { width: w, height: h });
  const mapStats = await ctx.js(`(() => { const c = document.querySelector('#map'); if (!c) return { error: 'no #map' }; const ctx2 = c.getContext('2d'); const im = ctx2.getImageData(0, 0, c.width, c.height); const d = im.data; let n = 0, sum = 0, sum2 = 0; const set = new Set(); for (let i = 0; i < d.length; i += 4 * 97) { const a = d[i] * 0.299 + d[i + 1] * 0.587 + d[i + 2] * 0.114; sum += a; sum2 += a * a; n++; if (set.size < 5000) set.add(((d[i] >> 3) << 10) | ((d[i + 1] >> 3) << 5) | (d[i + 2] >> 3)); } const mean = sum / n; const sd = Math.sqrt(Math.max(0, sum2 / n - mean * mean)); return { w: c.width, h: c.height, samples: n, meanLuma: Math.round(mean * 10) / 10, sdLuma: Math.round(sd * 100) / 100, distinctColors: set.size }; })()`);
  report.mapStats = mapStats;
  check('map-nonblank', !mapStats.error && mapStats.sdLuma > 5 && mapStats.distinctColors > 50, mapStats);
  const fBefore = stShot.frame;
  await ctx.api('play'); await sleep(1500); const stPlay = await ctx.api('getState'); await ctx.api('pause'); await sleep(300); const stStop = await ctx.api('getState');
  report.play = { frameBefore: fBefore, frameAfterPlay: stPlay.frame, frameAdvancing: stPlay.playing, frameAfterPause: stStop.frame, playingAfterPause: stStop.playing, rendersDelta: stPlay.renders - stShot.renders };
  check('play-advances', stPlay.playing === true && stPlay.frame > fBefore, { before: fBefore, during: stPlay.frame, playing: stPlay.playing });
  check('pause-stops', stStop.playing === false, { playing: stStop.playing, frame: stStop.frame });
  const sEnd = await ctx.api('getState');
  report.finalAp = { budgetMB: sEnd.ap?.budgetMB, peakPixelsMB: sEnd.ap?.peakPixelsMB, peakCommittedMB: sEnd.ap?.peakCommittedMB, peakTotalMB: sEnd.ap?.peakTotalMB, loadedImgs: sEnd.ap?.loadedImgs, failedImgs: sEnd.ap?.failedImgs, admissionViolations: sEnd.ap?.admissionViolations, evicted: sEnd.ap?.evicted, errors: sEnd.errors || null };
  check('no-page-errors', !(sEnd.errors && sEnd.errors.length), sEnd.errors || null);
  check('admission-violations-0', sEnd.ap?.admissionViolations === 0, { admissionViolations: sEnd.ap?.admissionViolations });
  check('no-console-errors', ctx.consoleErrors.length === 0, ctx.consoleErrors.slice(0, 5));
  report.finalStateSummary = { ready: sEnd.ready, frame: sEnd.frame, rows: sEnd.rows, frameCount: sEnd.frameCount, renders: sEnd.renders };
  report.loadavgAtEnd = os.loadavg();
} catch (e) {
  report.fatal = String(e?.stack || e); report.consoleErrors.push(String(e?.message || e).slice(0, 300)); report.checks.push({ name: 'fatal', ok: false, detail: String(e?.message || e).slice(0, 300) });
  console.error('GATE-SMOKE ERROR:', e?.stack || e);
} finally {
  try { if (ctx) await ctx.close(); } catch (_) {}
  try { if (origin) await origin.close(); } catch (_) {}
  report.consoleErrors = report.consoleErrors.concat(ctx ? ctx.consoleErrors : []);
  report.pass = !!report.checks.length && report.checks.every((c) => c.ok);
  report.finishedAt = new Date().toISOString();
  const out = path.join(RESULTS, LABEL + '.json'); fs.writeFileSync(out, JSON.stringify(report, null, 1));
  console.log('GATE-SMOKE', LABEL, 'pass=' + report.pass, 'checks=' + report.checks.filter((c) => c.ok).length + '/' + report.checks.length, '->', out);
  process.exit(report.pass ? 0 : 1);
}
