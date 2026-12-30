// R42-merge post-promotion live check: served bytes on 54420 == public/ on disk, incl. new colorcompose.js and server.mjs.
import fs from 'node:fs'; import crypto from 'node:crypto';
const GAMEUI = new URL('../../../../', import.meta.url);
const out = { at: new Date().toISOString(), server: 'http://127.0.0.1:54420', files: {} };
const sha = (b) => crypto.createHash('sha256').update(b).digest('hex');
const names = ['app.js', 'colorcompose.js', 'colorlight.js', 'index.html', 'app.css'];
for (const n of names) {
  const r = await fetch('http://127.0.0.1:54420/' + n); const b = Buffer.from(await r.arrayBuffer());
  const disk = fs.readFileSync(new URL('public/' + n, GAMEUI));
  out.files[n] = { status: r.status, bytes: b.length, sha256_served: sha(b), bytes_disk: disk.length, sha256_disk: sha(disk), match: sha(b) === sha(disk) };
  console.log(n, r.status, b.length, sha(b).slice(0, 16), 'match=' + (sha(b) === sha(disk)));
}
const root = await fetch('http://127.0.0.1:54420/'); out.root = { status: root.status, bytes: (await root.arrayBuffer()).byteLength };
const srv = fs.readFileSync(new URL('server.mjs', GAMEUI));
out.serverFile = { bytes: srv.length, sha256: sha(srv), listsColorcompose: srv.includes("'/colorcompose.js'") };
out.ok = names.every((n) => out.files[n].match && out.files[n].status === 200) && out.root.status === 200 && out.serverFile.listsColorcompose;
fs.writeFileSync(new URL('../results/r42-merge-live-after.json', import.meta.url), JSON.stringify(out, null, 2));
console.log('OK', out.ok);
