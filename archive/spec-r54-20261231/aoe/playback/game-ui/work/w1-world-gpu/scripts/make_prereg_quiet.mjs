import fs from 'node:fs'; import crypto from 'node:crypto'; import path from 'node:path';
const W=path.resolve(path.dirname(new URL(import.meta.url).pathname),'..');
const sha=(p)=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const stat=(p)=>({file:path.relative(W,p),bytes:fs.statSync(p).size,sha256:sha(p)});
const first=JSON.parse(fs.readFileSync(W+'/results/perf-gate-preregistration.json'));
const firstAna=JSON.parse(fs.readFileSync(W+'/results/perf-gate-analysis.json'));
const cand=stat(W+'/variants/gpu-fogfold.js'), base=stat(W+'/snapshot/app.js'), diff=stat(W+'/variants/gpu-fogfold.diff');
const tintV=stat(W+'/variants/gpu-tint.js');
if(tintV.sha256!=='c3611ce5f5908a3999365436bcb5ca34e890266d6233521af8a6464cee6a9a25') throw new Error('gpu-tint t3 evidence file changed');
if(base.sha256!==first.baseline.sha256) throw new Error('baseline changed since first prereg');
const order=[]; for(let r=1;r<=7;r++){ const a=r%2===1?'base':'cand', b=r%2===1?'cand':'base'; order.push({round:r,seq:[a,b]}); }
const obj={
 schema:'w1-world-gpu-perf-gate-quiet-replication-prereg/2', created_at:new Date().toISOString(), created_at_cst:new Date(Date.now()+8*3600e3).toISOString().replace('Z','+08:00'),
 supersedes:'results/quiet-replication-preregistration.json (v1, candidate gpu-tint.js; superseded BEFORE any run, per lead decision of 10:47 to make the zero-added-draw gpu-fogfold the final candidate)',
 replicates:'results/perf-gate-preregistration.json (sha256 '+sha(W+'/results/perf-gate-preregistration.json')+'); same gates G0-G5, same ITT, same N=7 interleaved design',
 why_rerun:'First pre-registered primary window (10:38:30-10:41:50 +08) ran under host contention: loadavg 6.26->11.08->9.55, system daemons XProtectRemediatorColdSnap (~29% CPU) and trustd (~14%) active, plus concurrent w3-ui font test. Same-window BASELINE median playingDraws 54 (< its own W5 P0 budget 60) and activePaintRate .685; baseline p50 wandered 83-183 ms across rounds. The first-round ITT result (overall FAIL: G4 fail [base draws 54<60; cand draws 49, p50 116.7, activePaintRate .3265], G5 fail [p50 +16.7 == one rAF tick], trueDraw ratio 0.9788, G0/G1/G2/G3 pass) is KEPT AS-IS as disturbed evidence and is NOT discarded or overwritten. This replication re-runs on the IDENTICAL harness, gates and ITT once w3-ui has finished and host load is low (lead decides when to start): the reason for re-running is the same-window baseline missing its own P0 budget, not picking a favourable result.',
 candidate_switch_note:'Candidate is gpu-fogfold.js (same t3 warm tint [255,236,212] folded into the EXISTING fog singlepass multiply layer; ZERO extra draw calls / no getImageData / no extra fillRect). Lead decision 10:47: prefer the zero-added-draw variant as final candidate. Its 18-frame SSIM was measured BEFORE this preregistration: world .590764 (+.005929 vs 419, min +.003804), full .574275 (+.003881, min +.001856), 18/18 positive, pixel meanabs 0.031 vs tested gpu-tint t3. The gpu-tint t3 candidate (c3611ce5..) keeps its own 18-frame (+.005870/+.003986) and first-round disturbed perf evidence; it is NOT part of this gate.',
 first_round_evidence:{ prereg_sha256:sha(W+'/results/perf-gate-preregistration.json'), analysis_file:'results/perf-gate-analysis.json', overall:firstAna.overall, summary:firstAna.summary, gates:{G0:firstAna.gates.G0.pass,G1:firstAna.gates.G1.pass,G2:firstAna.gates.G2.pass,G3:firstAna.gates.G3.pass,G4:firstAna.gates.G4.pass,G5:firstAna.gates.G5.pass}, candidate_tested:'variants/gpu-tint.js sha256 '+tintV.sha256 },
 tint_t3_evidence:{file:'variants/gpu-tint.js',sha256:tintV.sha256, ss18:JSON.parse(fs.readFileSync(W+'/results/gpu18-t3-score.json'))? 'results/gpu18-t3-score.json':''},
 fogfold_ss18:'results/gpu18-fogfold-score.json',
 hypothesis:'W1-WORLD-GPU: default-on warm tint t3 [255,236,212] folded into the existing fog singlepass multiply layer (gpu-fogfold: zero extra draw calls, no getImageData / JS loop, no extra fillRect) keeps the 419 baseline draw cadence/rAF and trueDraw within W5 P0 budget while retaining the robust SSIM gain (18-frame world +.005929 / full +.003881, 18/18 positive).',
 candidate:cand, baseline:base, diff,
 design:{ ...first.design, candidate_arm:'variants/gpu-fogfold.js (default URL: TINT_MODE=t3 folded into fog layer colors)', labels_prefix:'gpu2-', order, itt:'all 14 runs included, no exclusion/replacement/rerun for anomalies',
   quiet_eligibility:{ declared_before_start:true, rule:'start only after lead signals w3-ui finished AND host loadavg(1m) <= 5.0 sampled immediately before round 1; record loadavgAtStart/End per run; if load rises above 8.0 during the window the window is flagged as not-quiet (still reported ITT, no exclusion)', run_window_log:'logs/quiet-window.log' } },
 gates_pre_registered:first.gates_pre_registered,
 primary_estimand:first.primary_estimand, secondary:first.secondary
};
const out=W+'/results/quiet-replication-preregistration.json'; fs.writeFileSync(out, JSON.stringify(obj,null,1));
console.log('prereg ->',out,'\nsha256',sha(out),'\ncandidate',cand.sha256,'baseline',base.sha256);
