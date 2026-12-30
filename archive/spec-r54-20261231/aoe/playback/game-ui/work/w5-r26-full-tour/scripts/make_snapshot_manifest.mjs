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
// snapshot already frozen at tour start; do NOT copy again

// Lead-announced R14 HUD-NEXT-promoted hashes (must match what we just froze).
const EXPECT = {
  'app.js': { sha256: '4818bdd95e7333753d892c0f2ad90dc16edf1d4904acd8a1703e56626fa6cd32', bytes: 277322 },
  'index.html': { sha256: 'dc11d69d366a79f8703e5f6b7bbd28bb74d9bcd01b528bac0d7803e5c0e07f5b', bytes: 13913 },
  'app.css': { sha256: '84ef7e71c2af1e65bcf9ff8ccc08c862ee6494ec9f9b294bd01e19598ed42930', bytes: 26443 },
  'ui-fonts.js': { sha256: '10f6f4ed3a24eed1c3977e101ae305bb2d841464002f1587bb6a781646f13d2b', bytes: 14378 },
  'server.mjs': { sha256: '9f43af6f34547c327adef533b94c6b4c110ac2d2769860d6c325a5068c26a38e', bytes: 19258 },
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
  purpose: 'R25 promoted FINAL default freeze (full tour rerun R26): frozen identical-byte copy of the current default public assets; served through fresh-socket in-process snapshot proxy during full tour (production public/server untouched)',
  snapshotDir: SNAP,
  files,
  snapshotEqualsDiskAtCapture: problems.length === 0,
};
fs.writeFileSync(path.join(RESULTS, 'snapshot-manifest.json'), JSON.stringify(manifest, null, 2) + '\n');
fs.writeFileSync(path.join(WORK, 'logs', 'snapshot-hashes.txt'), Object.entries(files).map(([k, v]) => `${v.sha256}  ${String(v.bytes).padStart(7)}  ${k}`).join('\n') + '\n');
console.log(JSON.stringify({ ok: problems.length === 0, problems, capturedAt: manifest.capturedAt, files }, null, 2));
process.exit(problems.length ? 1 : 0);
