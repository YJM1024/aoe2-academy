// R41 gate: fetch the three public files from live server 54420, compare with public/ on disk; record hashes.
import fs from 'node:fs'; import crypto from 'node:crypto';
const out = { at: new Date().toISOString(), server: 'http://127.0.0.1:54420', files: {} };
const sha = (b) => crypto.createHash('sha256').update(b).digest('hex');
const names = ['app.js', 'app.css', 'index.html'];
for (const n of names) {
  const r = await fetch('http://127.0.0.1:54420/' + n); const b = Buffer.from(await r.arrayBuffer());
  const disk = fs.readFileSync(new URL('../../../../public/' + n, import.meta.url));
  out.files[n] = { status: r.status, bytes: b.length, sha256_served: sha(b), bytes_disk: disk.length, sha256_disk: sha(disk), match: sha(b) === sha(disk) };
  console.log(n, r.status, b.length, sha(b), 'match=' + (sha(b) === sha(disk)));
}
const root = await fetch('http://127.0.0.1:54420/'); out.root = { status: root.status, bytes: (await root.arrayBuffer()).byteLength };
out.ok = names.every((n) => out.files[n].match && out.files[n].status === 200) && out.root.status === 200;
fs.writeFileSync('results/live-hashes.json', JSON.stringify(out, null, 2));
console.log('OK', out.ok);
