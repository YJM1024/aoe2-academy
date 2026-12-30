#!/usr/bin/env node
// W1-R8-PERF: errata for a clerical field-shadowing bug in make_prereg.mjs.
// The pre-registration file itself is NOT rewritten (registered bytes preserved); this errata corrects only metadata.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';
const WORK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const P = (...x) => path.join(WORK, ...x);
const sha = (f) => crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
const size = (f) => fs.statSync(f).size;
const preregFile = P('results', 'perf-gate-preregistration.json');
const prereg = JSON.parse(fs.readFileSync(preregFile, 'utf8'));
const runInputs = fs.readdirSync(P('results', 'perf')).filter(f => /^r8-(base|cand|diag)-.*\.json$/.test(f)).map(f => JSON.parse(fs.readFileSync(P('results', 'perf', f), 'utf8'))).map(j => ({ label: j.label, appSha256: j.inputs.appSha256, app: j.inputs.app }));
const errata = {
  schema: 'aoe-w1-r8-perf-gate-preregistration-errata/1',
  created_at: new Date().toISOString(),
  affects: 'results/perf-gate-preregistration.json (sha256 ' + sha(preregFile) + ', registered ' + prereg.registered_at + ') — metadata of candidate.bytes / candidate.sha256 ONLY. File left byte-identical to registration; not rewritten after data.',
  finding: 'In scripts/make_prereg.mjs the candidate object spread `...stat(CAND)`, then later `...stat(BASE)` and `...stat(diff)` inside the same object literal; the later spreads overwrote bytes/sha256. The registered candidate object therefore shows bytes 2818 and sha256 760c941e… (which are variants/r8-minimal.diff) instead of the candidate JS file.',
  corrected_values: {
    candidate_js: { file: 'variants/r8-minimal.js', bytes: size(P('variants', 'r8-minimal.js')), sha256: sha(P('variants', 'r8-minimal.js')) },
    baseline_js: { file: 'snapshot/app.js', bytes: size(P('snapshot', 'app.js')), sha256: sha(P('snapshot', 'app.js')) },
    diff_file: { file: 'variants/r8-minimal.diff', bytes: size(P('variants', 'r8-minimal.diff')), sha256: sha(P('variants', 'r8-minimal.diff')) },
  },
  evidence: [
    'sha256sum at 09:52:04 and again now: snapshot/app.js == 419c943ac7c5426df4feb1fac8689144d4cafd46a3e1d3a78eb8e7b88424328f (244654 B), identical to task baseline playback/game-ui/public/app.js; variants/r8-minimal.js == f8918738ed5578273f5dae87ba66dfa69d23be6ccf109594c62f7be587d59618 (245537 B).',
    'The pre-registration itself contains the correct candidate sha in candidate.patch_reproducibility: "patch retry of diff onto snapshot/app.js reproduces candidate sha256 f8918738… exactly".',
    'All candidate runs report inputs.appSha256 == f8918738… (the candidate bytes actually served); all baseline runs report 419c943a…. See run_inputs below.',
    'Candidate file bytes/sha did not change during the whole session (re-verified now).',
  ],
  impact_on_gates: 'None. G0 in the registered gates says "baseline==419c943a… or candidate==f8918738… (matching arm)"; the analyzer uses those two explicit constants plus on-disk assertions. Design, order, N, metrics, thresholds, inclusion rule unchanged. No data-dependent choice was made.',
  run_inputs: [...new Map(runInputs.map(r => [r.appSha256, { appSha256: r.appSha256, app: r.app, count: runInputs.filter(x => x.appSha256 === r.appSha256).length, labels: runInputs.filter(x => x.appSha256 === r.appSha256).map(x => x.label) }])).values()],
};
fs.writeFileSync(P('results', 'perf-gate-preregistration-errata.json'), JSON.stringify(errata, null, 1));
console.log(JSON.stringify({ prereg_sha256: sha(preregFile), corrected: errata.corrected_values, run_inputs: errata.run_inputs.map(r => ({ sha: r.appSha256, count: r.count })) }, null, 1));
