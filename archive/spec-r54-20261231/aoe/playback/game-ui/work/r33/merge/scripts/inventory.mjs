#!/usr/bin/env node
// r33-merge inventory: compare snap/ against public baseline; write changed-files.txt, diffs, SHA256SUMS.txt, inventory.json
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const M = path.resolve(here, '..');
const BASE = path.resolve(M, '..', '..', '..', 'public');
const SNAP = path.join(M, 'snap');
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const walk = (d, rel = '') => { const o = []; for (const e of fs.readdirSync(d, { withFileTypes: true })) { const r = rel ? rel + '/' + e.name : e.name; if (e.isDirectory()) o.push(...walk(path.join(d, e.name), r)); else if (e.isFile()) o.push(r); } return o; };
const bf = walk(BASE).sort(), sf = walk(SNAP).sort();
const changed = [], added = [], removed = [];
for (const f of sf) { const bp = path.join(BASE, f); if (!fs.existsSync(bp)) added.push(f); else if (sha(bp) !== sha(path.join(SNAP, f))) changed.push(f); }
for (const f of bf) if (!sf.includes(f)) removed.push(f);
fs.writeFileSync(path.join(M, 'changed-files.txt'), ['# changed relative to public baseline 7738a650d382 (' + new Date().toISOString() + ')', '# CHANGED', ...changed.map((f) => 'M ' + f), '# ADDED', ...added.map((f) => 'A ' + f), '# REMOVED', ...removed.map((f) => 'D ' + f), ''].join('\n'));
fs.mkdirSync(path.join(M, 'diffs'), { recursive: true });
let d = '';
for (const f of [...changed, ...added]) { const isNew = added.includes(f); try { d += execFileSync('diff', ['-u', '--label', isNew ? '/dev/null' : 'public/' + f, '--label', 'merge/' + f, isNew ? '/dev/null' : path.join(BASE, f), path.join(SNAP, f)], { encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 }); } catch (e) { d += e.stdout || ''; } }
fs.writeFileSync(path.join(M, 'diffs', 'merge.diff'), d);
fs.writeFileSync(path.join(M, 'SHA256SUMS.txt'), sf.map((f) => sha(path.join(SNAP, f)) + '  ' + f).join('\n') + '\n');
const inv = { generatedAt: new Date().toISOString(), baselineApp: '7738a650d38268424480ff90f4f26a3b6cf2eed16e68e1a5ebf3ec11ba3bbd26', baselineFiles: bf.length, snapshotFiles: sf.length, changed, added, removed, sha256: Object.fromEntries([...changed, ...added].map((f) => [f, { sha256: sha(path.join(SNAP, f)), bytes: fs.statSync(path.join(SNAP, f)).size }])) };
fs.writeFileSync(path.join(M, 'results', 'inventory.json'), JSON.stringify(inv, null, 2));
console.log(JSON.stringify({ changed, added, removed, base: bf.length, snap: sf.length, diffBytes: d.length, sha256: inv.sha256 }, null, 1));
