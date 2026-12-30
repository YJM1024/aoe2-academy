// r51-gates: compare r51 capture (cand 2ec6dd0a vs base 0710984e) per scenario, and cross-check base variant sha against R49 capture.
import fs from 'node:fs';
import path from 'node:path';
const G = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const cap = JSON.parse(fs.readFileSync(path.join(G, 'results/r51-gates-capture.json'), 'utf8'));
const r49 = JSON.parse(fs.readFileSync(path.join(G, '../../r49/gates/results/r49-gates-capture.json'), 'utf8'));
const by = {}; for (const r of cap.records) { (by[r.id] = by[r.id] || {})[r.variant] = r; }
const r49by = {}; for (const r of r49.records) { (r49by[r.id] = r49by[r.id] || {})[r.variant] = r; }
const rows = Object.keys(by).map((id) => {
  const c = by[id].cand, b = by[id].base;
  const r49c = r49by[id]?.cand?.sha256, r49b = r49by[id]?.base?.sha256;
  return { id, frame: c.frame, expect: c.expect, candSha: c.sha256, baseSha: b.sha256, same: c.sha256 === b.sha256,
    candEqR49Cand: c.sha256 === r49c, baseEqR49Base: b.sha256 === r49b, baseEqR49Cand: b.sha256 === r49c };
});
const out = { schema: 'r51-capture-compare/1', generatedAt: new Date().toISOString(), capOk: cap.ok === true, ids: Object.keys(by).length,
  same: rows.filter((r) => r.same).length, different: rows.filter((r) => !r.same).map((r) => r.id),
  baseAllEqR49Base: rows.every((r) => r.baseEqR49Base), candAllEqR49Cand: rows.every((r) => r.candEqR49Cand), rows };
fs.writeFileSync(path.join(G, 'results/r51-gates-capture-compare.json'), JSON.stringify(out, null, 2) + '\n');
console.log('same', out.same, 'of', out.ids, 'different:', out.different.join(',') || '(none)', 'baseAllEqR49Base', out.baseAllEqR49Base, 'candAllEqR49Cand', out.candAllEqR49Cand);
