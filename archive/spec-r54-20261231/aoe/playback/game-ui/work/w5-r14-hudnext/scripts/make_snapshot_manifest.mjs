#!/usr/bin/env node
// R14 full-tour prep (read-only w.r.t. production): freeze an identical-byte copy of the four
// current default public assets into work/w5-r14-hudnext/snapshot, then record a manifest of
// snapshot + public + server/data hashes in results/snapshot-manifest.json.
// The full-tour script serves ONLY snapshot/* through an in-process proxy and verifies these
// hashes at every segment start and at finalize (verifyTestedAssets()).
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const WORK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const GUI = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui';
const SNAP = path.join(WORK, 'snapshot');
const RESULTS = path.join(WORK, 'results');
const sha = (buf) => crypto.createHash('sha256').update(buf).digest('hex');
const hashFile = (p) => { const b = fs.readFileSync(p); return { sha256: sha(b), bytes: b.length }; };

for (const d of [SNAP, RESULTS]) fs.mkdirSync(d, { recursive: true });
const FILES = ['app.js', 'index.html', 'app.css', 'ui-fonts.js'];
for (const f of FILES) fs.copyFileSync(path.join(GUI, 'public', f), path.join(SNAP, f));

// Lead-announced R14 HUD-NEXT-promoted hashes (must match what we just froze).
const EXPECT = {
  'app.js': { sha256: 'c6b3250278ccae2afc9d4492c81f04f8142cb67ab3bf2a48915c4985aeac723b', bytes: 250927 },
  'index.html': { sha256: 'a89aaf07c6815d57bba07a6dd41b1a42b5445072c98507e8c18040f0569ec2dd', bytes: 13338 },
  'app.css': { sha256: '0bf0da725a79a3fe6283ad93ff19b1d8997b80a1cf7bb826cd9b99045a9ed835', bytes: 22176 },
  'ui-fonts.js': { sha256: '10f6f4ed3a24eed1c3977e101ae305bb2d841464002f1587bb6a781646f13d2b', bytes: 14378 },
  'server.mjs': { sha256: '8f03040b2b5fdde6fab3fc526b6232a06b1b4ba9aaa4659382e5a10e7d307c49', bytes: 18940 },
  'data/timeline.json': { sha256: '9e406e46fb9b16c9548ba16fd7fde79724335e7a70aaa715b33880c561999fed', bytes: 159704 },
};
const problems = [];
const files = {};
for (const f of FILES) {
  const s = hashFile(path.join(SNAP, f));
  const p = hashFile(path.join(GUI, 'public', f));
  const e = EXPECT[f];
  if (s.sha256 !== e.sha256 || s.bytes !== e.bytes) problems.push(`snapshot/${f} != announced ${e.sha256}/${e.bytes} (got ${s.sha256}/${s.bytes})`);
  if (p.sha256 !== s.sha256 || p.bytes !== s.bytes) problems.push(`public/${f} != snapshot/${f}`);
  files['snapshot/' + f] = s;
  files['public/' + f] = f === 'app.js' ? p : { ...p, equalsSnapshot: p.sha256 === s.sha256 && p.bytes === s.bytes };
}
for (const f of ['server.mjs', 'data/timeline.json', 'data/map.json', 'data/meta.json']) {
  const h = hashFile(path.join(GUI, f));
  files[f] = h;
  const e = EXPECT[f];
  if (e && (h.sha256 !== e.sha256 || h.bytes !== e.bytes)) problems.push(`${f} != announced ${e.sha256}/${e.bytes} (got ${h.sha256}/${h.bytes})`);
}
const manifest = {
  schema: 'aoe-w5-current-fulltour-snapshot/1',
  capturedAt: new Date().toISOString(),
  purpose: 'R14 HUD-NEXT-promoted FINAL default freeze: frozen identical-byte copy of the current default public assets; served through fresh-socket in-process snapshot proxy during full tour (production public/server untouched)',
  snapshotDir: SNAP,
  files,
  snapshotEqualsDiskAtCapture: problems.length === 0,
};
fs.writeFileSync(path.join(RESULTS, 'snapshot-manifest.json'), JSON.stringify(manifest, null, 2) + '\n');
fs.writeFileSync(path.join(WORK, 'logs', 'snapshot-hashes.txt'), Object.entries(files).map(([k, v]) => `${v.sha256}  ${String(v.bytes).padStart(7)}  ${k}`).join('\n') + '\n');
console.log(JSON.stringify({ ok: problems.length === 0, problems, capturedAt: manifest.capturedAt, files }, null, 2));
process.exit(problems.length ? 1 : 0);
