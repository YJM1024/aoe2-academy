// R44 merge-hud post-promotion live check: served bytes on 54420 == public/data on disk for
// app.js, the 20 new classical Normal shields, data/ui-afri/manifest.json and the R43 defaults.
import fs from 'node:fs'; import crypto from 'node:crypto';
const GAMEUI = new URL('../../../../', import.meta.url);
const out = { at: new Date().toISOString(), server: 'http://127.0.0.1:54420', files: {} };
const sha = (b) => crypto.createHash('sha256').update(b).digest('hex');
const shields = fs.readdirSync(new URL('work/r44/hud-evidence/cand/data/ui-afri', GAMEUI)).filter((f) => f.endsWith('.png')).map((f) => ['data/ui-afri/' + f, '/ui-afri/' + f]);
const names = [
  ['public/app.js', '/app.js'], ['data/ui-afri/manifest.json', '/ui-afri/manifest.json'],
  ['public/index.html', '/index.html'], ['public/colorcompose.js', '/colorcompose.js'], ['public/colorlight.js', '/colorlight.js'],
  ['public/app.css', '/app.css'], ['public/audio-music.js', '/audio-music.js'], ['public/audio-game-music.js', '/audio-game-music.js'],
  ['public/audio-volume.js', '/audio-volume.js'], ['public/audio-music-data.js', '/audio-music-data.js'],
  ['public/audio-sfx-events.js', '/audio-sfx-events.js'], ['public/audio-sfx.js', '/audio-sfx.js'],
  ['public/audio-ui-sounds.js', '/audio-ui-sounds.js'], ['public/audio-voice.js', '/audio-voice.js'],
  ...shields,
];
for (const [rel, url] of names) {
  const r = await fetch('http://127.0.0.1:54420' + url); const b = Buffer.from(await r.arrayBuffer());
  const disk = fs.readFileSync(new URL(rel, GAMEUI));
  out.files[rel] = { url, status: r.status, bytes: b.length, sha256_served: sha(b), bytes_disk: disk.length, sha256_disk: sha(disk), match: sha(b) === sha(disk) && b.length === disk.length };
  console.log(rel, r.status, b.length, sha(b).slice(0, 16), 'match=' + out.files[rel].match);
}
const root = await fetch('http://127.0.0.1:54420/'); out.root = { status: root.status, bytes: (await root.arrayBuffer()).byteLength };
out.ok = names.every(([rel]) => out.files[rel].match && out.files[rel].status === 200) && out.root.status === 200;
fs.writeFileSync(new URL('../results/r44-merge-live-after.json', import.meta.url), JSON.stringify(out, null, 2));
console.log('OK', out.ok);
process.exit(out.ok ? 0 : 1);
