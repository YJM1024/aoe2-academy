// Run ctlSelfTest() from cand/app.js (CTL-02/06/07/10/11/12 pure rules) without a browser.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const DIR = path.dirname(fileURLToPath(import.meta.url));
const root = path.join(DIR, '..');
const src = fs.readFileSync(path.join(root, 'cand/app.js'), 'utf8');
const start = src.indexOf('/* ===================== R30-CTL:');
const end = src.indexOf('function ctlSelfTest()');
const endFn = src.indexOf('\n}\n', end) + 3;
if (start < 0 || end < 0 || endFn < end) { console.error('CTL block not found'); process.exit(1); }
const code = src.slice(start, endFn) + '\nreturn ctlSelfTest();';
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const res = new Function('clamp', code)(clamp);
const out = { schema: 'aoe-r42-ctl-pure/1', generatedAt: new Date().toISOString(), snapshot: path.join(root, 'cand'), result: res };
fs.writeFileSync(path.join(root, 'results/ctl-pure-selftest.json'), JSON.stringify(out, null, 1));
const bad = Object.entries(res).filter(([, v]) => !v).map(([k]) => k);
console.log(bad.length ? 'FAIL: ' + bad.join(', ') : 'ALL PASS (' + Object.keys(res).length + ')');
console.log(JSON.stringify(res));
