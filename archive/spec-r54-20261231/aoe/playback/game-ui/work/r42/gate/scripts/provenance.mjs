// R42 gate: record hashes of the tested snapshots vs the R41 promotion record / backups.
import fs from 'node:fs'; import crypto from 'node:crypto'; import path from 'node:path';
const R = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..'); const G = path.resolve(R, '../../..');
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const checks = [];
const add = (label, file, a, b) => { const ha = fs.existsSync(a) ? sha(a) : null, hb = fs.existsSync(b) ? sha(b) : null; checks.push({ label, file, a, b, ha, hb, match: ha === hb }); };
for (const f of ['app.js', 'colorlight.js', 'index.html', 'app.css']) add('snap-default vs public', f, path.join(R, 'tmp/snap-default', f), path.join(G, 'public', f));
add('snap-base app.js vs r41 merge backup pre-r41', 'app.js', path.join(R, 'tmp/snap-base/app.js'), path.join(G, 'work/r41/merge/backup/app.dc5121da.pre-r41.js'));
add('snap-base colorlight.js vs r41 merge backup pre-r41', 'colorlight.js', path.join(R, 'tmp/snap-base/colorlight.js'), path.join(G, 'work/r41/merge/backup/colorlight.705f9bad.pre-r41.js'));
add('snap-base index.html vs r41 merge backup pre-r41', 'index.html', path.join(R, 'tmp/snap-base/index.html'), path.join(G, 'work/r41/merge/backup/index.cb6193d9.pre-r41.html'));
add('snap-base app.css vs public', 'app.css', path.join(R, 'tmp/snap-base/app.css'), path.join(G, 'public/app.css'));
add('cand/app.js vs public app.js', 'app.js', path.join(R, 'cand/app.js'), path.join(G, 'public/app.js'));
const out = { at: new Date().toISOString(), checks, allMatch: checks.every((c) => c.match) };
fs.writeFileSync(path.join(R, 'results/snapshot-provenance.json'), JSON.stringify(out, null, 1));
console.log(checks.map((c) => (c.match ? 'MATCH ' : 'DIFF  ') + c.label + ' :: ' + c.file + ' ' + (c.ha || '').slice(0, 12)).join('\n'));
console.log('allMatch', out.allMatch);
