// R43 merge-audio post-promotion live check: served bytes on 54420 == public/ on disk for the three changed
// audio modules + the unchanged R42 defaults; also records the server pid/command observed by the caller.
import fs from 'node:fs'; import crypto from 'node:crypto';
const GAMEUI = new URL('../../../../', import.meta.url);
const out = { at: new Date().toISOString(), server: 'http://127.0.0.1:54420', files: {} };
const sha = (b) => crypto.createHash('sha256').update(b).digest('hex');
// audio-engine.js is NOT in server.mjs' static whitelist (pre-existing since R42: index.html loads the 7 audio
// modules below; audio-engine.js is only imported by audio-test.html, a standalone test page not part of the app).
const notServed = ['audio-engine.js'];
const names = ['audio-music.js', 'audio-game-music.js', 'audio-volume.js', 'audio-music-data.js',
  'audio-sfx-events.js', 'audio-sfx.js', 'audio-ui-sounds.js', 'audio-voice.js',
  'app.js', 'index.html', 'colorcompose.js', 'colorlight.js', 'app.css'];
for (const n of names) {
  const r = await fetch('http://127.0.0.1:54420/' + n); const b = Buffer.from(await r.arrayBuffer());
  const disk = fs.readFileSync(new URL('public/' + n, GAMEUI));
  out.files[n] = { status: r.status, bytes: b.length, sha256_served: sha(b), bytes_disk: disk.length, sha256_disk: sha(disk), match: sha(b) === sha(disk) };
  console.log(n, r.status, b.length, sha(b).slice(0, 16), 'match=' + (sha(b) === sha(disk)));
}
const root = await fetch('http://127.0.0.1:54420/'); out.root = { status: root.status, bytes: (await root.arrayBuffer()).byteLength };
const pre = {};
for (const n of notServed) { const r = await fetch('http://127.0.0.1:54420/' + n); const b = Buffer.from(await r.arrayBuffer()); const disk = fs.readFileSync(new URL('public/' + n, GAMEUI)); pre[n] = { status: r.status, bytes: b.length, sha256_disk: sha(disk), bytes_disk: disk.length }; console.log(n, 'status', r.status, '(not in static whitelist, pre-existing)'); }
out.notServed = pre;
out.ok = names.every((n) => out.files[n].match && out.files[n].status === 200) && out.root.status === 200;
fs.writeFileSync(new URL('../results/r43-merge-live-after.json', import.meta.url), JSON.stringify(out, null, 2));
console.log('OK', out.ok);
process.exit(out.ok ? 0 : 1);
