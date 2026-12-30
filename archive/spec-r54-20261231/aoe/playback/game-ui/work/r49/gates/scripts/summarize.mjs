// r49-gates-rerun: aggregate pass/fail/NA counts from result JSONs in ../results (and C1/C3/order folders).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const DIR = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(DIR, '..');
const R = path.join(ROOT, 'results');
const files = fs.existsSync(R) ? fs.readdirSync(R).filter((f) => f.endsWith('.json')).sort() : [];
function count(obj) {
  // Walk recursively collecting boolean-ish check records. Return {pass, fail, na, total, fails:[names]}
  const out = { pass: 0, fail: 0, na: 0, total: 0, fails: [] };
  const seen = new Set();
  function add(name, status) {
    if (seen.has(name + '|' + status)) return;
    seen.add(name + '|' + status);
    out.total++;
    if (status === 'pass') out.pass++; else if (status === 'na') out.na++; else { out.fail++; out.fails.push(name); }
  }
  function walk(v, p) {
    if (!v || typeof v !== 'object') return;
    if (Array.isArray(v)) { v.forEach((x, i) => walk(x, p + '[' + i + ']')); return; }
    // record shaped: {name, ok, ...} or {name, status}
    if (typeof v.name === 'string' && ('ok' in v || 'status' in v) && (typeof v.ok === 'boolean' || ['pass','fail','PASS','FAIL','FAILED'].includes(String(v.status).toUpperCase()))) {
      const st = 'ok' in v ? (v.ok === true ? 'pass' : (v.ok === 'na' || v.status === 'NA' || v.status === 'N/A' ? 'na' : 'fail')) : String(v.status).toLowerCase();
      add(p + ':' + v.name, st);
    }
    for (const k of Object.keys(v)) if (k !== 'name') walk(v[k], p + '.' + k);
  }
  walk(obj, '');
  return out;
}
for (const f of files) {
  const j = JSON.parse(fs.readFileSync(path.join(R, f), 'utf8'));
  const top = Object.keys(j).slice(0, 25).join(',');
  console.log('\n=== ' + f + ' keys: ' + top);
  const c = count(j);
  console.log('   counts pass=' + c.pass + ' fail=' + c.fail + ' na=' + c.na + ' total=' + c.total);
  if (c.fails.length) console.log('   FAILS: ' + c.fails.slice(0, 30).join(' | '));
  for (const k of ['ok', 'pass', 'failed', 'errors']) { const v = j[k]; if (Array.isArray(v)) console.log('   ' + k + ': ' + JSON.stringify(v).slice(0, 500)); else if (v !== undefined) console.log('   ' + k + '=' + JSON.stringify(v).slice(0, 200)); }
}
