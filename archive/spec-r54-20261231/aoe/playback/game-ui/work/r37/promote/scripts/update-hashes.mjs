// R37 promote: update evidence/deliverables-sha256.txt for the 5 public files changed by the
// R37-MERGE2 promotion, then update evidence/SHA256SUMS line for deliverables-sha256.txt.
// Sorted in the same C-locale order the existing manifests use. Other lines untouched.
import fs from 'node:fs';
import crypto from 'node:crypto';
const GUI = process.cwd();
const EVID = `${GUI}/evidence`;
const DEL = `${EVID}/deliverables-sha256.txt`;
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const changed = ['app.js','app.css','index.html','mainmenu/options/options.js','mainmenu/options/hotkeys-data.js'];
const prefix = 'playback/game-ui/public/';
const lines = fs.readFileSync(DEL, 'utf8').split('\n').filter((l) => l.length > 0);
const out = [];
const seen = new Set();
for (const l of lines) {
  const m = /^([0-9a-f]{64})  (\d+)  (.+)$/.exec(l);
  if (!m) { out.push(l); continue; }
  const rel = m[3].startsWith(prefix) ? m[3].slice(prefix.length) : null;
  if (rel && changed.includes(rel)) {
    const p = `${GUI}/public/${rel}`;
    const nl = `${sha(p)}  ${fs.statSync(p).size}  ${m[3]}`;
    seen.add(rel);
    if (nl !== l) out.push({ sortKey: m[3], line: nl, old: l });
    else out.push({ sortKey: m[3], line: l });
  } else out.push({ sortKey: m[3], line: l });
}
for (const rel of changed) if (!seen.has(rel)) {
  const p = `${GUI}/public/${rel}`;
  out.push({ sortKey: prefix + rel, line: `${sha(p)}  ${fs.statSync(p).size}  ${prefix}${rel}`, isNew: true });
}
const fixed = out.map((x) => typeof x === 'string' ? x : x.line);
// existing file has a comment header line? check
const ts = Date.now();
const header = fixed.filter((l) => l.startsWith('#')).length;
const data = fixed.filter((l) => !l.startsWith('#'));
const before = data.slice();
data.sort((a, b) => (a.split(/  /)[2] < b.split(/  /)[2] ? -1 : a.split(/  /)[2] > b.split(/  /)[2] ? 1 : 0));
// only rewrite if order differs from original to verify sort
console.log('header lines:', header, 'data lines:', data.length);
const content = (header ? fixed.filter((l) => l.startsWith('#')).join('\n') + '\n' : '') + data.join('\n') + '\n';
fs.writeFileSync(DEL, content);
const delSha = sha(DEL), delSize = fs.statSync(DEL).size;
const SUMS = `${EVID}/SHA256SUMS`;
const sl = fs.readFileSync(SUMS, 'utf8').split('\n');
let hit = 0;
for (let i = 0; i < sl.length; i++) {
  const m = /^([0-9a-f]{64})  (\d+)  deliverables-sha256\.txt$/.exec(sl[i]);
  if (m) { sl[i] = `${delSha}  ${delSize}  deliverables-sha256.txt`; hit++; }
}
fs.writeFileSync(SUMS, sl.join('\n'));
console.log('updated deliverable lines:', [...seen].length, 'new files:', changed.filter((c) => ![...seen].length ? false : false).length);
console.log('deliverables sha', delSha, delSize, 'SHA256SUMS hits', hit);
