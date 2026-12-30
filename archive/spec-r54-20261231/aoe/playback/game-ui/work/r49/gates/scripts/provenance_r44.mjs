// R44 gate-final: provenance of the tested snapshots vs the promoted public/ and the pre-R44 backup.
import fs from 'node:fs'; import crypto from 'node:crypto'; import path from 'node:path';
const R = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..'); const G = path.resolve(R, '../../..');
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const checks = [];
const add = (label, file, a, b) => { const ha = fs.existsSync(a) ? sha(a) : null, hb = fs.existsSync(b) ? sha(b) : null; checks.push({ label, file, a, b, ha, hb, match: ha === hb }); };
for (const f of ['app.js', 'colorlight.js', 'index.html', 'app.css', 'audio-music.js', 'audio-game-music.js', 'audio-volume.js', 'audio-ui-sounds.js', 'ui-fonts.js']) add('snap-cand vs public', f, path.join(R, 'tmp/snap-cand', f), path.join(G, 'public', f));
for (const f of ['colorlight.js', 'index.html', 'app.css', 'audio-music.js', 'audio-game-music.js', 'audio-volume.js']) add('snap-public vs public (unchanged file)', f, path.join(R, 'tmp/snap-public', f), path.join(G, 'public', f));
add('snap-public app.js vs r44 merge-hud backup pre-r44', 'app.js', path.join(R, 'tmp/snap-public/app.js'), path.join(G, 'work/r44/merge-hud/backup/app.494cd0d5.pre-r44.js'));
add('cand/app.js vs public app.js', 'app.js', path.join(R, 'cand/app.js'), path.join(G, 'public/app.js'));
add('snap-base-r43audio audio-music.js vs r43 backup pre-r43', 'audio-music.js', path.join(R, 'tmp/snap-base-r43audio/audio-music.js'), path.join(G, 'work/r43/merge-audio/backup/audio-music.4cc450e9.pre-r43.js'));
add('snap-base-r43audio audio-game-music.js vs r43 backup pre-r43', 'audio-game-music.js', path.join(R, 'tmp/snap-base-r43audio/audio-game-music.js'), path.join(G, 'work/r43/merge-audio/backup/audio-game-music.d9be66b7.pre-r43.js'));
add('snap-base-r43audio audio-volume.js vs r43 backup pre-r43', 'audio-volume.js', path.join(R, 'tmp/snap-base-r43audio/audio-volume.js'), path.join(G, 'work/r43/merge-audio/backup/audio-volume.7673b6de.pre-r43.js'));
for (const f of ['audio-music-data.js', 'audio-ui-sounds.js', 'audio-voice.js']) add('snap-base-r43audio other audio file vs snap-cand', f, path.join(R, 'tmp/snap-base-r43audio', f), path.join(R, 'tmp/snap-cand', f));
const out = { at: new Date().toISOString(), checks, allMatch: checks.every((c) => c.match) };
fs.mkdirSync(path.join(R, 'results'), { recursive: true });
fs.writeFileSync(path.join(R, 'results/snapshot-provenance.json'), JSON.stringify(out, null, 1));
console.log(checks.map((c) => (c.match ? 'MATCH ' : 'DIFF  ') + c.label + ' :: ' + c.file + ' ' + (c.ha || '').slice(0, 12)).join('\n'));
console.log('allMatch', out.allMatch);
