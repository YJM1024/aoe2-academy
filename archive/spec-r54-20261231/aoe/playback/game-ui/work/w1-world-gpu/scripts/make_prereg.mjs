import fs from 'node:fs'; import crypto from 'node:crypto'; import path from 'node:path';
const W=path.resolve(path.dirname(new URL(import.meta.url).pathname),'..');
const sha=(p)=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const stat=(p)=>({file:path.relative(W,p),bytes:fs.statSync(p).size,sha256:sha(p)});
const cand=stat(W+'/variants/gpu-tint.js'), base=stat(W+'/snapshot/app.js'), diff=stat(W+'/variants/gpu-tint.diff');
const order=[]; for(let r=1;r<=7;r++){ const first=r%2===1?'base':'cand', second=r%2===1?'cand':'base'; order.push({round:r,seq:[first,second]}); }
const obj={
 schema:'w1-world-gpu-perf-gate-prereg/1', created_at:new Date().toISOString(), created_at_cst:new Date(Date.now()+8*3600e3).toISOString().replace('Z','+08:00'),
 hypothesis:'W1-WORLD-GPU: default-on warm tint via ONE canvas globalCompositeOperation=multiply fillRect (no getImageData / JS loop) keeps 419 baseline draw cadence/rAF and trueDraw within W5 P0 budget while retaining the robust SSIM gain (18-frame world +.005870 / full +.003986, 18/18 positive).',
 candidate:cand, baseline:base, diff,
 design:{ N:7, pairs:14, order, interleaved:true, itt:'all 14 runs included, no exclusion/replacement/rerun for anomalies; both descriptive outliers flagged only',
   arm_base:'snapshot/app.js (419c943a..., default URL, no query)', arm_cand:'variants/gpu-tint.js (default URL: TINT_MODE=t3 -> rgb(255,236,212) multiply fillRect)',
   harness:'scripts/bench-final.mjs (verbatim copy from w1-r8-perf/scripts, sha256 c037c5fa...): fresh upstream server + snapshot proxy + fresh headless Chrome (--headless=new --disable-gpu), frame 1200, playMs 6000, 1920x1080 DPR1',
   run_one:'scripts/run_one.sh <label> <app-rel-path> [query]', shots:'shots/perf/<label>-frame1200.png' },
 gates_pre_registered:{
  G0_inputs:'14/14 runs: inputs.appSha256 matches arm; query empty; frame 1200; playMs 6000; disableGpu true; no fatal',
  G1_console:'14/14: fatal=null and consoleErrors=[]',
  G2_baseline_golden:'7/7 baseline screenshots identical sha256 (expected f74397a710ba69b4be98d5cc329ec5c05d9d33dda66d031109cf80969176ab91)',
  G3_candidate_determinism:'7/7 candidate screenshots identical sha256; differs from baseline (expected visual change)',
  G4_w5_p0_budgets_median:'median(N=7) per arm: render.trueDrawMsPerDraw <= 16.7 ms; interp.playingDraws >= 60; raf.intervalsMs.p50 <= 100 ms; interp.activePaintRate >= 0.50',
  G5_relative_no_regression:'median(N=7): trueDrawMsPerDraw(cand)/trueDrawMsPerDraw(base) <= 1.25; playingDraws(cand)/playingDraws(base) >= 0.85; raf p50(cand) <= p50(base)+16.7; raf p90(cand) <= p90(base)+16.7 (boundary <= passes)',
  overall:'PASS only if G0..G5 all pass; otherwise FAIL -> do not recommend promotion' },
 primary_estimand:'per-arm median over N=7 + per-round paired differences (cand - base)',
 secondary:{ trueDrawMsPerDraw:'(renderTotalMs_after - renderTotalMs_before)/drawCountInWindow (full draw() incl grade/fog/minimap)', playingDraws:'interp.playingDraws = trace.filter(s => s.ms <= pauseInfo.pauseMs).length', p90:'raf.intervalsMs.p90', activeRafRate:'raf.activeRafRate', drawCountInWindow:'rendersAfter - rendersBefore (secondary only)' }
};
const out=W+'/results/perf-gate-preregistration.json'; fs.writeFileSync(out, JSON.stringify(obj,null,1));
console.log('prereg ->',out,'\nsha256',sha(out),'\ncandidate',cand.sha256,'baseline',base.sha256);
