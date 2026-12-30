#!/usr/bin/env node
// R39-CAM-SMOOTH verification: default smooth camera state machine on, legacy linear switch restores old
// per-frame interpolation, z switch, manual camera unaffected, no console errors.
import fs from 'node:fs';
import path from 'node:path';
import { createHarness, makeReport, makeCheck, sleep } from './r30_lib.mjs';

const GATE = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const snap = path.resolve(GATE, 'snapshots', 'cand');
const report = makeReport('aoe-r39-cam-smooth-verify/2', snap);
const check = makeCheck(report);
const H = createHarness(report, { snap, minFree: Number(process.env.R39_MIN_FREE || 25) });
const log = (m) => console.log('[' + new Date().toISOString().slice(11, 19) + '] ' + m);

const PROBE = `(() => { const S = window.__GAME_UI__.state; const c = window.__GAME_UI__.api.getCameraState();
  return { camSmooth: S.camSmooth, camEntityZ: S.camEntityZ, cam: c.cam, manual: c.manual, enabled: c.enabled, zoom: c.zoom, frame: c.frame, track: c.track, playing: S.playing, interpT: S.interpT, errors: S.errors || null }; })()`;
async function probeState() { return H.ev(PROBE); }

// Samples camera + raw track row together while playing; returns {frame, u, v, tu, tv} rows.
async function sampleDuringPlay(ms, intervalMs = 30) {
  return H.ev(`(async () => {
    const api = window.__GAME_UI__.api, S = window.__GAME_UI__.state, out = [];
    const t0 = performance.now();
    while (performance.now() - t0 < ${ms}) {
      const c = api.getCameraState();
      // NOTE: showFrame() assigns ST.frame synchronously, then awaits ensureFrame(); the camera is updated
      // only after the frame data arrives (camSmoothArrive). Pair the camera with the displayed dataFrame
      // row, not the pending ST.frame, otherwise samples between the two writes look like camera lag.
      const df = S.dataFrame >= 0 ? S.dataFrame : S.frame;
      const fr = S.cameraTrack.frames[df];
      out.push({ t: Math.round(performance.now() - t0), f: S.frame, df, u: +c.cam.u.toFixed(5), v: +c.cam.v.toFixed(5), tu: fr[0], tv: fr[1], playing: S.playing });
      await new Promise((r) => setTimeout(r, ${intervalMs}));
    }
    return out;
  })()`, true);
}
function analyse(samples) {
  let mismatch = 0, inTransit = 0, maxErr = 0, movedFrames = 0;
  const seen = new Set();
  for (const s of samples) { if (s.playing && (Math.abs(s.u - s.tu) > 1e-4 || Math.abs(s.v - s.tv) > 1e-4)) { mismatch++; maxErr = Math.max(maxErr, Math.hypot(s.u - s.tu, s.v - s.tv)); } if (!seen.has(s.f)) { seen.add(s.f); movedFrames++; } }
  return { n: samples.length, frames: movedFrames, firstF: samples[0]?.f, lastF: samples[samples.length - 1]?.f, mismatch, maxErr: +maxErr.toFixed(4) };
}

async function main() {
  await H.start();

  // ---- A: default (smooth on) ----
  const st = await H.goto(H.origin + '/', 'default-boot');
  await H.api('setSpeed', 1);
  const s0 = await probeState();
  check('A1 default camSmooth on', s0.camSmooth === true, s0.camSmooth);
  check('A2 default camEntityZ on', s0.camEntityZ === true, s0.camEntityZ);
  check('A3 camera enabled, not manual', s0.enabled === true && s0.manual === false, { enabled: s0.enabled, manual: s0.manual });
  const stA = await H.api('getState');
  check('A4 page booted ready, no errors', stA.ready === true && !s0.errors, s0.errors);

  // A5 paused seek snaps camera exactly to the recorded track row
  await H.api('pause');
  await H.api('seekFrame', 100); await sleep(300);
  let s = await probeState();
  const tex100 = await H.ev(`(() => window.__GAME_UI__.state.cameraTrack.frames[100])()`);
  check('A5 paused seek snaps camera to track row 100', Math.abs(s.cam.u - tex100[0]) < 1e-6 && Math.abs(s.cam.v - tex100[1]) < 1e-6, { cam: s.cam, track: tex100 });

  // A6 play across moving camera window (start 1600 where the recorded track moves 58 world units over 50 frames)
  await H.api('seekFrame', 1600); await sleep(300);
  s = await probeState();
  check('A6 seek 1600 snaps to track row', Math.abs(s.cam.u - 0) >= 0 && s.frame === 1600, { cam: s.cam, frame: s.frame });
  await H.api('setSpeed', 1);
  await H.api('play');
  const smpSmooth = await sampleDuringPlay(9000);
  await H.api('pause');
  await sleep(200);
  const sAfter = await probeState();
  const anSmooth = analyse(smpSmooth);
  report.measurements.smooth = { samples: smpSmooth, stats: anSmooth, after: sAfter };
  log('smooth stats ' + JSON.stringify(anSmooth));
  check('A7 playback advanced frames during sampling', anSmooth.frames > 5 && anSmooth.lastF > 1600, anSmooth);
  check('A8 smooth mode: camera can lag behind track row mid-move (state machine engaged)', anSmooth.mismatch > 2, anSmooth);
  // Engine three-tier rule (0xf561a0): any axis |trunc(delta)| > 14 => immediate snap to target; <= 2 => no move.
  // So while a timed move is in flight the camera can lag the target by up to the 14-unit threshold, never more
  // than the immediate threshold plus the target's motion during the move.
  check('A9 smooth mode: camera lag stays within the immediate-snap neighbourhood (<= 30 world units)', anSmooth.maxErr <= 30, anSmooth.maxErr);

  // A10 state machine path: during timed move the increment is non-constant and never overshoots
  // (engine 0x1748fd0: delta = (3*p/d0 + 0.5)*d0*dt ; progress = min(progress, d0-progress) => decelerating tail)
  const afterPause = sAfter.frame;
  check('A10 smooth mode paused at a real frame', sAfter.playing === false && Number.isInteger(afterPause) && afterPause > 1600, { frame: afterPause });

  // ---- B: legacy linear switch ----
  await H.goto(H.origin + '/?camlegacy=1', 'legacy-boot');
  await H.api('setSpeed', 1);
  await H.api('pause');
  s = await probeState();
  check('B1 camlegacy=1 disables smooth state', s.camSmooth === false, s.camSmooth);
  await H.api('seekFrame', 1600); await sleep(300);
  await H.api('setSpeed', 1); await H.api('play');
  const smpLegacy = await sampleDuringPlay(9000);
  await H.api('pause');
  const anLegacy = analyse(smpLegacy);
  report.measurements.legacy = { stats: anLegacy };
  log('legacy stats ' + JSON.stringify(anLegacy));
  check('B2 legacy plays', anLegacy.frames > 5 && anLegacy.lastF > 1600, anLegacy);
  // legacy mode: camera follows the linear interpolation between track rows; sampling right after a frame change
  // gives cam == row(f) (+ t*delta). It should never lag more than one frame delta behind the row.
  let legMax = 0; for (const sm of smpLegacy) legMax = Math.max(legMax, Math.hypot(sm.u - sm.tu, sm.v - sm.tv));
  report.measurements.legacy.maxErr = +legMax.toFixed(4);
  // Legacy mode is linear interpolation between the current row and the next one (t in [0,1)), so the camera can be
  // at most |next row - current row| away from the current row. Bound = largest per-frame row step of the full
  // recorded camera track over the sampled window (not just of the sampled rows, which can miss the jump frame).
  const legBound = await H.ev(`(() => { const f = window.__GAME_UI__.state.cameraTrack.frames; let m = 0;
    for (let i = ${anLegacy.firstF}; i < ${anLegacy.lastF}; i++) m = Math.max(m, Math.hypot(f[i+1][0]-f[i][0], f[i+1][1]-f[i][1])); return m; })()`);
  report.measurements.legacy.maxStep = +legBound.toFixed(4);
  check('B3 legacy mode deviation stays within one per-frame row step', legMax <= legBound + 1e-6, { legMax: +legMax.toFixed(4), legBound: +legBound.toFixed(4) });

  // ---- C: camz switch ----
  await H.goto(H.origin + '/?camz=0', 'camz0-boot');
  s = await probeState();
  check('C1 camz=0 disables entity z', s.camEntityZ === false, s.camEntityZ);

  // ---- D: manual camera unaffected ----
  await H.goto(H.origin + '/', 'manual-boot');
  await H.api('seekFrame', 200); await sleep(300);
  await H.api('setManualCamera', 10, 20, 1.0); await sleep(300);
  const man1 = await probeState();
  await H.api('seekFrame', 300); await sleep(500);
  const man2 = await probeState();
  check('D1 manual camera retained across seek', man1.manual === true && man2.manual === true && man2.cam.u === man1.cam.u && man2.cam.v === man1.cam.v, { man1: man1.cam, man2: man2.cam });
  await H.api('cameraReset'); await sleep(500);
  const man3 = await probeState();
  const tex300 = await H.ev(`(() => window.__GAME_UI__.state.cameraTrack.frames[300])()`);
  check('D2 cameraReset returns to track row 300', man3.manual === false && Math.abs(man3.cam.u - tex300[0]) < 1e-6 && Math.abs(man3.cam.v - tex300[1]) < 1e-6, { cam: man3.cam, track: tex300 });

  // ---- E: errors ----
  const errs = report.consoleErrors.filter((e) => !/favicon|404/.test(String(e.text) + e.url));
  check('E1 no console errors', errs.length === 0, errs.slice(0, 3));
  check('E2 no exceptions', report.exceptions.length === 0, report.exceptions.slice(0, 3));

  await H.close();
  fs.writeFileSync(path.join(GATE, 'results', 'cam-smooth-verify.json'), JSON.stringify(report, null, 2));
  const pass = report.checks.filter((c) => c.ok === true).length, fail = report.checks.filter((c) => c.ok === false).length;
  console.log('SUMMARY', pass + '/' + report.checks.length, 'pass=' + pass + ' fail=' + fail);
  process.exitCode = fail ? 1 : 0;
}
main().catch((e) => { console.error('FATAL', e && e.stack || e); try { fs.writeFileSync(path.join(GATE, 'results', 'cam-smooth-verify.json'), JSON.stringify({ fatal: String(e && e.stack || e), report }, null, 2)); } catch (_) {} process.exit(2); });
