#!/usr/bin/env node
// Diagnostic only (not gate evidence): GPU headless capture with W1 live_capture timing (no per-anchor waitAssets)
import fs from 'node:fs'; import path from 'node:path';
import { startOrigin, startChrome, readGpu, arg, sleep, sha256, stage, ROOT } from './common.mjs';
const APP = path.resolve(ROOT, arg('app', 'variants/app-baseline.js'));
const LABEL = arg('label', 'diag'); const IDS = arg('ids', '1,3,4').split(',').map(Number);
const specs = JSON.parse(fs.readFileSync(path.join(ROOT, 'scripts/specs18.json'), 'utf8')).specs;
const TMP = path.join(ROOT, 'tmp', 'diag-' + LABEL); fs.mkdirSync(TMP, { recursive: true });
const OUT = path.join(ROOT, 'shots', 'diag-' + LABEL); fs.mkdirSync(OUT, { recursive: true });
let origin = null, ctx = null;
try {
  origin = await startOrigin(APP, TMP);
  ctx = await startChrome({ label: LABEL, tmpBase: TMP });
  await ctx.cdp('Page.navigate', { url: origin.origin + '/' });
  await ctx.waitFor(async () => { const s = await ctx.js('window.__GAME_UI__ && window.__GAME_UI__.api.getState ? window.__GAME_UI__.api.getState() : null'); return s && s.ready ? s : null; }, 120000, 'ready');
  await ctx.api('waitAssets', 20000); await sleep(500);
  for (const i of IDS) {
    const sp = specs.find(x => x.id === i);
    const t0 = Date.now();
    await ctx.api('seekFrame', sp.frame); await sleep(100);
    await ctx.js(`(()=>window.__GAME_UI__.api.setManualCamera(${sp.u},${sp.v},${sp.s}))()`);
    await sleep(800);
    const r = await ctx.cdp('Page.captureScreenshot', { format: 'png', fromSurface: true, captureBeyondViewport: false });
    const buf = Buffer.from(r.data, 'base64'); const n = 'hd-' + String(i).padStart(2, '0');
    fs.writeFileSync(path.join(OUT, n + '.png'), buf);
    stage('diag', LABEL, n, 'frame', sp.frame, 'ms', Date.now() - t0, 'bytes', buf.length);
  }
} catch (e) { console.error('DIAG ERROR', e?.stack || e); process.exitCode = 1; }
finally { try { if (ctx) await ctx.close(); } catch (_) {} try { if (origin) await origin.close(); } catch (_) {} }
