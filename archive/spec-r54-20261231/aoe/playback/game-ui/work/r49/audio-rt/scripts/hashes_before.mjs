// r49-audio-rt: snapshot the 10 page/audio file hashes before the run (same list as r44 v4 report.hashes)
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { execFileSync } from 'node:child_process';
const PUBLIC = path.resolve('..', '..', '..', 'public');
const files = ['app.js', 'audio-music.js', 'audio-game-music.js', 'audio-music-data.js', 'audio-volume.js', 'audio-sfx.js', 'audio-sfx-events.js', 'audio-voice.js', 'audio-ui-sounds.js', 'index.html'];
const out = { at: new Date().toISOString(), files: {} };
for (const f of files) { const p = path.join(PUBLIC, f); const b = fs.readFileSync(p); out.files[f] = { sha256: crypto.createHash('sha256').update(b).digest('hex'), bytes: b.length }; }
out.vmstat = execFileSync('vm_stat', { encoding: 'utf8' });
fs.writeFileSync('results/r49rt-hashes-before.json', JSON.stringify(out, null, 1));
console.log(JSON.stringify(out.files, null, 0));
