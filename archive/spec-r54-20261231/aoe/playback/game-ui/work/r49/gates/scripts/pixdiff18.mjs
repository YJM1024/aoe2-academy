// Compare the 18 captured frames of cand vs base: sha256 and byte length must be equal for
// every id (sample recording has no classical civs, so the default visual must be unchanged).
// Usage: node scripts/pixdiff18.mjs results/r44-merge-hud-capture.json > logs/...log
import fs from 'node:fs';
const rep = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const by = {};
for (const r of rep.records) (by[r.id] ||= {})[r.variant] = r;
const out = [];
for (const id of Object.keys(by).sort()) {
  const c = by[id].cand, b = by[id].base;
  const ok = !!(c && b && c.sha256 === b.sha256 && c.bytes === b.bytes);
  out.push({ id, ok, cand: c && { sha256: c.sha256, bytes: c.bytes, file: c.file }, base: b && { sha256: b.sha256, bytes: b.bytes, file: b.file } });
  console.log((ok ? 'SAME ' : 'DIFF ') + id + ' ' + (c ? c.sha256.slice(0, 16) : '-') + ' ' + (b ? b.sha256.slice(0, 16) : '-'));
}
const failed = out.filter((x) => !x.ok).length;
const result = { schema: 'r44-merge-hud-pixdiff18/1', at: new Date().toISOString(), report: process.argv[2], total: out.length, same: out.length - failed, diff: failed, ok: out.length === 18 && failed === 0 && rep.ok === true, records: out };
fs.writeFileSync(new URL('../results/r44-merge-hud-pixdiff18.json', import.meta.url), JSON.stringify(result, null, 1));
console.log('TOTAL', out.length, 'DIFF', failed, 'ok', result.ok);
process.exit(result.ok ? 0 : 1);
