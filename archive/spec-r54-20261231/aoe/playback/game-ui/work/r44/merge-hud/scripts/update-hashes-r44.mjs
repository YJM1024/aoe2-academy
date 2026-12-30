// R44-HUD promotion: update evidence/deliverables-sha256.txt for the HUD-F-10-04 change
// (public/app.js changed; 20 new data/ui-afri/*Shield*Normal.png files), then update the
// evidence/SHA256SUMS line for deliverables-sha256.txt. Same C-locale ordering the manifest
// uses; existing lines untouched. Run from playback/game-ui:
//   node work/r44/merge-hud/scripts/update-hashes-r44.mjs
import fs from 'node:fs';
import crypto from 'node:crypto';
const GUI = process.cwd();
const EVID = `${GUI}/evidence`;
const DEL = `${EVID}/deliverables-sha256.txt`;
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const prefix = 'playback/game-ui/';
const changed = ['public/app.js', 'data/ui-afri/manifest.json'];
const addDir = `${GUI}/work/r44/hud-evidence/cand/data/ui-afri`;
const addedFiles = fs.readdirSync(addDir).filter((f) => f.endsWith('.png')).map((f) => `data/ui-afri/${f}`);
const lines = fs.readFileSync(DEL, 'utf8').split('\n').filter((l) => l.length > 0);
const out = [];
const seen = new Set();
for (const l of lines) {
  const m = /^([0-9a-f]{64})  (\d+)  (.+)$/.exec(l);
  if (!m) { out.push({ sortKey: l, line: l }); continue; }
  const rel = m[3].startsWith(prefix) ? m[3].slice(prefix.length) : null;
  if (rel && changed.includes(rel)) {
    const p = `${GUI}/${rel}`;
    out.push({ sortKey: m[3], line: `${sha(p)}  ${fs.statSync(p).size}  ${m[3]}` });
    seen.add(rel);
  } else if (rel && addedFiles.includes(rel)) {
    // already listed: refresh so re-running the script is idempotent
    const p = `${GUI}/${rel}`;
    out.push({ sortKey: m[3], line: `${sha(p)}  ${fs.statSync(p).size}  ${m[3]}` });
    seen.add(rel);
  } else out.push({ sortKey: m[3], line: l });
}
const added = [];
for (const rel of addedFiles) if (!seen.has(rel)) {
  const p = `${GUI}/${rel}`;
  if (!fs.existsSync(p)) { console.error('MISSING', rel); process.exit(1); }
  added.push(rel);
  out.push({ sortKey: prefix + rel, line: `${sha(p)}  ${fs.statSync(p).size}  ${prefix}${rel}` });
}
out.sort((a, b) => (a.sortKey < b.sortKey ? -1 : a.sortKey > b.sortKey ? 1 : 0));
const content = out.map((x) => x.line).join('\n') + '\n';
fs.writeFileSync(DEL, content);
const delSha = sha(DEL), delSize = fs.statSync(DEL).size;
const SUMS = `${EVID}/SHA256SUMS`;
const sl = fs.readFileSync(SUMS, 'utf8').split('\n');
let hit = 0;
for (let i = 0; i < sl.length; i++) {
  if (/^([0-9a-f]{64})  (\d+)  deliverables-sha256\.txt$/.test(sl[i])) { sl[i] = `${delSha}  ${delSize}  deliverables-sha256.txt`; hit++; }
}
fs.writeFileSync(SUMS, sl.join('\n'));
console.log('changed lines:', seen.size, 'added lines:', added.length, added.join(','));
console.log('deliverables sha', delSha, delSize, 'SHA256SUMS hits', hit, 'lines', out.length);
console.log('SHA256SUMS sha', sha(SUMS), fs.statSync(SUMS).size);
