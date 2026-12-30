// R43-audio promotion: update evidence/deliverables-sha256.txt for the three audio files changed
// (public/audio-music.js, public/audio-game-music.js, public/audio-volume.js), then update the
// evidence/SHA256SUMS line for deliverables-sha256.txt. Same C-locale ordering the manifest uses;
// other lines untouched. Run from playback/game-ui: `node work/r43/merge-audio/scripts/update-hashes-r43.mjs`.
import fs from 'node:fs';
import crypto from 'node:crypto';
const GUI = process.cwd();
const EVID = `${GUI}/evidence`;
const DEL = `${EVID}/deliverables-sha256.txt`;
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const changed = ['public/audio-music.js', 'public/audio-game-music.js', 'public/audio-volume.js'];
const prefix = 'playback/game-ui/';
const lines = fs.readFileSync(DEL, 'utf8').split('\n').filter((l) => l.length > 0);
const out = [];
const seen = new Set();
for (const l of lines) {
  const m = /^([0-9a-f]{64})  (\d+)  (.+)$/.exec(l);
  if (!m) { out.push({ sortKey: l, line: l }); continue; }
  const rel = m[3].startsWith(prefix) ? m[3].slice(prefix.length) : null;
  if (rel && changed.includes(rel)) {
    const p = `${GUI}/${rel}`;
    const nl = `${sha(p)}  ${fs.statSync(p).size}  ${m[3]}`;
    seen.add(rel);
    out.push({ sortKey: m[3], line: nl });
  } else out.push({ sortKey: m[3], line: l });
}
const added = [];
for (const rel of changed) if (!seen.has(rel)) {
  const p = `${GUI}/${rel}`;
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
