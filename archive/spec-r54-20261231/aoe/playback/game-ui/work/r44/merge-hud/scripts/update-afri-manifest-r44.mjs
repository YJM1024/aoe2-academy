// R44-HUD merge: data/ui-afri/manifest.json is a provenance manifest (material -> original
// widgetui source path, bytes, sha256). It is not read by public/app.js or server.mjs (grep
// confirms no runtime consumer). Prior asset additions appended entries here (README run29
// note). The 20 new antiquity Normal shields were copied as bytes without manifest entries;
// this script appends them, preserving the existing file style (UTF-8 BOM, CRLF, 1-space
// indent, no trailing newline) and leaving every existing entry byte-identical. Idempotent.
// Run from playback/game-ui:
//   node work/r44/merge-hud/scripts/update-afri-manifest-r44.mjs
import fs from 'node:fs';
import crypto from 'node:crypto';
const GUI = process.cwd();
const MAN = `${GUI}/data/ui-afri/manifest.json`;
const MAP = `${GUI}/work/r44/hud-evidence/results/classic-shield-files.json`;
const SRC = `${GUI}/work/r44/hud-evidence/cand/data/ui-afri`;
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const raw = fs.readFileSync(MAN, 'utf8');
const bom = raw.charCodeAt(0) === 0xfeff ? '\ufeff' : '';
const entries = JSON.parse(raw.slice(bom.length));
const have = new Set(entries.map((e) => e.material));
const map = JSON.parse(fs.readFileSync(MAP, 'utf8'));
const added = [];
for (const material of Object.keys(map).sort()) {
  if (have.has(material)) continue;
  const file = `${material}.png`;
  const cand = `${SRC}/${file}`, dst = `${GUI}/data/ui-afri/${file}`;
  if (!fs.existsSync(dst)) throw new Error('missing target ' + dst);
  if (!fs.existsSync(cand)) throw new Error('missing candidate ' + cand);
  const b = fs.readFileSync(cand);
  if (Buffer.compare(b, fs.readFileSync(dst)) !== 0) throw new Error('byte mismatch ' + file);
  added.push({ material, file, source: 'widgetui/' + map[material], bytes: b.length, sha256: sha(cand) });
}
if (!added.length) { console.log('manifest already complete; entries', entries.length); process.exit(0); }
const all = entries.concat(added);
const out = all.map((e) => ' ' + JSON.stringify(e, null, 2).replace(/\n/g, '\r\n').replace(/\r\n\}$/, '\r\n }')).join(',\r\n') + '\r\n]';
const check = JSON.parse('[\r\n' + out);
if (check.length !== all.length) throw new Error('parse length mismatch');
if (JSON.stringify(check.slice(0, entries.length)) !== JSON.stringify(entries)) throw new Error('existing entries changed');
if (out !== all.map((e) => ' ' + JSON.stringify(e, null, 2).replace(/\n/g, '\r\n').replace(/\r\n\}$/, '\r\n }')).join(',\r\n') + '\r\n]') throw new Error('format mismatch');
fs.writeFileSync(MAN, bom + '[\r\n' + out);
console.log('appended', added.length, 'entries; total', check.length, 'manifest sha256', sha(MAN), 'bytes', fs.statSync(MAN).size);
