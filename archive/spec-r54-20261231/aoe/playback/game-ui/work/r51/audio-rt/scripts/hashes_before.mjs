// r51-audio-rt: snapshot public/ page+audio hashes before the run (same 10 files as R44/R49 report.hashes) + hp-window-drops.json
// Copied from work/r49/audio-rt/scripts/hashes_before.mjs; paths anchored at the script directory; output names r51.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { execFileSync } from 'node:child_process';
const SCRIPT_DIR = path.dirname(new URL(import.meta.url).pathname);
const PUBLIC = path.resolve(SCRIPT_DIR, '..', '..', '..', '..', 'public');
const SNAP = path.resolve(SCRIPT_DIR, '..', 'snapshot');
const label = process.argv[2] || 'before';
const files = ['app.js', 'audio-music.js', 'audio-game-music.js', 'audio-music-data.js', 'audio-volume.js', 'audio-sfx.js', 'audio-sfx-events.js', 'audio-voice.js', 'audio-ui-sounds.js', 'index.html', 'hp-window-drops.json'];
const h = (p) => { const b = fs.readFileSync(p); return { sha256: crypto.createHash('sha256').update(b).digest('hex'), bytes: b.length }; };
const out = { at: new Date().toISOString(), label, publicDir: PUBLIC, files: {}, snapshotFiles: {}, snapshotEqualsPublic: true };
for (const f of files) { const p = path.join(PUBLIC, f); if (!fs.existsSync(p)) continue; out.files[f] = h(p); const q = path.join(SNAP, f); if (fs.existsSync(q)) { out.snapshotFiles[f] = h(q); if (out.snapshotFiles[f].sha256 !== out.files[f].sha256) out.snapshotEqualsPublic = false; } }
out.vmstat = execFileSync('vm_stat', { encoding: 'utf8' });
out.pressure = execFileSync('sysctl', ['-n', 'kern.memorystatus_vm_pressure_level'], { encoding: 'utf8' }).trim();
fs.writeFileSync(path.resolve(SCRIPT_DIR, '..', 'results', 'r51rt-hashes-' + label + '.json'), JSON.stringify(out, null, 1));
console.log(label, JSON.stringify(Object.fromEntries(Object.entries(out.files).map(([k, v]) => [k, v.sha256.slice(0, 8) + ' ' + v.bytes]))), 'snapshotEqualsPublic=' + out.snapshotEqualsPublic);
