#!/usr/bin/env node
// run_candidate.mjs — run the three R30 gates for ONE snapshot, STRICTLY SEQUENTIALLY (never two Chrome at once).
// Usage: node run_candidate.mjs [--snap DIR] [--label NAME] [--skip-smoke] [--skip-rules] [--base]
//   --snap DIR defaults to env R30_SNAP, then work/r30/integrated/snap.
//   --base runs against work/r30/base (early proof that the gate can fail the old build).
// Steps: (1) check_patch.mjs (node only) → gate/results/patch-<label>.json
//        (2) r30_smoke.mjs  (headless Chrome, single instance) → results/smoke-<label>.json
//        (3) r30_rules.mjs  (headless Chrome, single instance) → results/rules-<label>.json
// A memory refusal (MEM_GATE) is reported and exits 2; the refusal is recorded in the result JSON, never retried in a loop.
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const arg = (n, d) => { const i = process.argv.indexOf('--' + n); return i >= 0 ? process.argv[i + 1] : d; };
const has = (n) => process.argv.includes('--' + n);
const dir = path.dirname(fileURLToPath(import.meta.url));
const snap = path.resolve(arg('snap', process.env.R30_SNAP || path.resolve(dir, '..', '..', 'integrated', 'snap')));
const label = arg('label', process.env.R30_LABEL || path.basename(path.dirname(snap)));
const env = { ...process.env, R30_SNAP: snap, R30_LABEL: label };
const run = (script, args, outLabel) => { console.log('\n=== ' + script + ' → ' + outLabel + ' ==='); const r = spawnSync(process.execPath, [path.join(dir, script), ...args], { stdio: 'inherit', env }); console.log('exit=' + r.status); return r.status; };
const summary = { snap, label, generatedAt: new Date().toISOString(), steps: [], ok: true, memGateRefused: false };
run('check_patch.mjs', ['--snap', snap, '--out', 'patch-' + label], 'patch-' + label);
if (!has('skip-smoke')) { const rc = run('r30_smoke.mjs', ['--snap', snap, '--out', 'smoke-' + label], 'smoke-' + label); summary.steps.push({ step: 'smoke', rc }); if (rc === 2) summary.memGateRefused = true; if (rc !== 0) summary.ok = false; if (rc === 2) { console.log('MEM_GATE: stopping (single-instance rule; no retries in a loop)'); fs.writeFileSync(path.join(dir, '..', 'results', 'run-' + label + '.json'), JSON.stringify(summary, null, 2)); process.exit(2); } }
if (!has('skip-rules')) { const rc = run('r30_rules.mjs', ['--snap', snap, '--out', 'rules-' + label], 'rules-' + label); summary.steps.push({ step: 'rules', rc }); if (rc === 2) summary.memGateRefused = true; if (rc !== 0) summary.ok = false; if (rc === 2) { console.log('MEM_GATE: stopping'); fs.writeFileSync(path.join(dir, '..', 'results', 'run-' + label + '.json'), JSON.stringify(summary, null, 2)); process.exit(2); } }
fs.writeFileSync(path.join(dir, '..', 'results', 'run-' + label + '.json'), JSON.stringify(summary, null, 2));
console.log('RUN ' + label + ' ok=' + summary.ok + ' memGateRefused=' + summary.memGateRefused);
process.exit(summary.ok ? 0 : 1);
