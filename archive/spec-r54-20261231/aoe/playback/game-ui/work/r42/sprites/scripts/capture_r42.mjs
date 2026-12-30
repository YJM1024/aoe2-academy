#!/usr/bin/env node
// r42-sprites: A/B capture + numeric probes for the R42 sprite candidate.
// Runs ONE headless Chrome at a time through the local copy of the r30 harness.
// Usage: node scripts/capture_r42.mjs --ids hd-01,hd-04 --variants base,cand
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { makeReport, makeCheck, createHarness, finish, sleep, sha, shaBuf, GATE } from './r30_lib.mjs';

const argv = process.argv.slice(2);
const arg = (name, def) => { const i = argv.indexOf('--' + name); return i >= 0 ? argv[i + 1] : def; };
const ids = arg('ids', 'hd-01,hd-04,hd-09').split(',').map((s) => s.trim()).filter(Boolean);
const variants = arg('variants', 'base,cand').split(',').map((s) => s.trim()).filter(Boolean);
const specs = JSON.parse(fs.readFileSync(path.join(GATE, '..', '..', 'r41', 'merge', 'scripts', 'specs18.json'), 'utf8')).filter((s) => ids.includes(s.name));
const SNAPS = { base: path.join(GATE, 'snap-base'), cand: path.join(GATE, 'cand') };
const minFree = Number(process.env.R30_MIN_FREE || 800);
const label = arg('out', 'r42-capture');
const report = makeReport('aoe-r42-sprites-capture/1', SNAPS.cand);
report.ids = ids; report.variants = variants; report.query = arg('query', '');
const check = makeCheck(report);

async function runVariant(tag) {
  const snap = SNAPS[tag];
  const H = createHarness(report, { snap, minFree });
  const vr = { tag, shots: [] };
  try {
    await H.start();
    const query = arg('query', '');
    const boot = await H.goto(H.origin + '/' + query, 'boot-' + tag);
    vr.boot = { fontWaitMs: boot.fontWaitMs };
    const s0 = await H.ev(`(() => { const s = window.__GAME_UI__.api.getState(); return { ready: s.ready, fc: s.frameCount, r38Exact: !!window.__GAME_UI__.state.r38Exact, alpha: window.__GAME_UI__.state.r42TeamAlpha, layers: s.layers, liteLayers: s.liteLayers, liteEnabled: s.liteEnabled }; })()`);
    vr.state0 = s0;
    for (const spec of specs) {
      await H.api('seekFrame', spec.frame);
      await H.waitFor(async () => { const s = await H.ev(`(() => { const s = window.__GAME_UI__.api.getState(); return { f: s.frame, df: s.dataFrame, playing: s.playing, rows: s.rows, renders: s.renders }; })()`); return s.f === spec.frame && s.df === spec.frame && s.playing === false && s.rows > 0; }, 120000, 'seek ' + tag + ' ' + spec.name);
      await H.api('setManualCamera', spec.u, spec.v, spec.s);
      await sleep(1200);
      await H.api('waitAssets', 8000);
      await sleep(700);
      const st = await H.ev(`(() => { const s = window.__GAME_UI__.api.getState(); const ST = window.__GAME_UI__.state; return { frame: s.frame, dataFrame: s.dataFrame, renders: s.renders, r38Calls: ST.r38Calls || 0, r38Pixels: ST.r38Pixels || 0, r38ShadowCalls: ST.r38ShadowCalls || 0, r39c: ST.r39c ? { phits: ST.r39c.phits, pmiss: ST.r39c.pmiss, shits: ST.r39c.shits, smiss: ST.r39c.smiss } : null, apDraw: ST.frameStats && ST.frameStats.apDrawables, apLayerCompositeCalls: ST.frameStats && ST.frameStats.apLayerCompositeCalls, apNotDrawnTop: ST.frameStats && ST.frameStats.apNotDrawnTop, errors: s.errors || null }; })()`);
      const f = await H.shot(tag + '-' + spec.name + '.png');
      vr.shots.push({ id: spec.name, frame: spec.frame, file: path.relative(GATE, f), bytes: fs.statSync(f).size, sha256: sha(f), state: st });
      console.log('SHOT', tag, spec.name, JSON.stringify(st));
    }
    // ---- numeric probes (pure functions in the page) ----
    if (tag === 'cand') {
      vr.probe = await H.ev(`(() => {
        const T = [[0, 0, 1], [1, 0.094, 0.094], [0.039, 0.659, 0.137], [0.855, 0.855, 0.114], [0.452, 0.903, 0.903], [0.572, 0.106, 1], [0.5, 0.5, 0.5], [0.96, 0.58, 0.072]];
        const out = [];
        for (let cid = 0; cid < 8; cid++) out.push({ cid, a: 0.299 * T[cid][0] + 0.587 * T[cid][1] + 0.114 * T[cid][2], rgb: T[cid] });
        const samples = [[0, 0, 1, 1, 0], [0, 0, 1, 0.5, 0], [0, 0, 1, 0, 0], [0.5, 0.5, 0.5, 1, 1], [0.5, 0.5, 0.5, 0.5, 1], [0.8, 0.8, 0.8, 1, 2], [0.9, 0.9, 0.9, 0.25, 2], [1, 1, 1, 1, 3]];
        const pix = samples.map(([R, G, B, M, cid]) => ({ R, G, B, M, cid, now: window.__R42__.r38TeamPixel(R, G, B, M, T[cid]), old: (() => { const a = 1, gl = 1; const L = 0.299 * R + 0.587 * G + 0.114 * B; const t1 = a + M * (0.5 - a), t2 = 0.5 + M * (a - 0.5); let shaded, fac; if (L < t1) { const u = L / t1; shaded = [u * T[cid][0], u * T[cid][1], u * T[cid][2]]; fac = 2 * t2; } else { const u = (1 - L) / (1 - t1); shaded = [u * (T[cid][0] - 1) + 1, u * (T[cid][1] - 1) + 1, u * (T[cid][2] - 1) + 1]; fac = 2 * ((2 * L - 1) * (0.5 - t2) + t2); } const sd = [R * gl * fac, G * gl * fac, B * gl * fac]; return [M * shaded[0] + (1 - M) * sd[0], M * shaded[1] + (1 - M) * sd[1], M * shaded[2] + (1 - M) * sd[2]]; })() }));
        return { team: out, pixel: pix, outline: window.__R42__.r42OutlineColour(4), q: location.search, alphaOn: window.__R42__.r42TeamAlphaOn() };
      })()`);
    }
    vr.exceptions = report.exceptions.length;
    vr.consoleErrors = report.consoleErrors.length;
    vr.httpErrors = report.httpErrors.length;
  } catch (e) {
    vr.error = String(e && e.stack || e);
    report.fatal = report.fatal || ('variant ' + tag + ': ' + e.message);
    console.log('ERR', tag, vr.error.slice(0, 800));
  } finally {
    try { await H.close(); } catch (_) {}
  }
  return vr;
}

for (const tag of variants) {
  if (!SNAPS[tag]) continue;
  report.variantsRun = report.variantsRun || {};
  report.variantsRun[tag] = await runVariant(tag);
  await sleep(1500);
}
finish(report, label, check);
console.log('DONE', label, report.fatal || 'no-fatal');
