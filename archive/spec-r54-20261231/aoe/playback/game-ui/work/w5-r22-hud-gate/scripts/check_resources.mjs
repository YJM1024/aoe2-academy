import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto';
const ROOT = path.resolve('.'); const REPO = path.resolve(ROOT, '..', '..', '..', '..');
const base = fs.readFileSync(path.join(ROOT, 'snapshot-base', 'app.js'), 'utf8');
const cand = fs.readFileSync(path.join(ROOT, 'snapshot', 'app.js'), 'utf8');
const candCss = fs.readFileSync(path.join(ROOT, 'snapshot', 'app.css'), 'utf8');
const baseCss = fs.readFileSync(path.join(ROOT, 'snapshot-base', 'app.css'), 'utf8');
const re = /\/ui(?:-afri)?\/[A-Za-z0-9_./-]+\.(?:png|jpg|webp|gif|svg)/g;
const refs = (s) => new Set(s.match(re) || []);
const baseRefs = refs(base), candRefs = refs(cand), baseCssRefs = refs(baseCss), candCssRefs = refs(candCss);
const added = [...new Set([...candRefs, ...candCssRefs])].filter((r) => !baseRefs.has(r) && !baseCssRefs.has(r)).sort();
const removed = [...new Set([...baseRefs, ...baseCssRefs])].filter((r) => !candRefs.has(r) && !candCssRefs.has(r)).sort();
const map = (u) => u.startsWith('/ui/') ? path.join(REPO, 'playback', 'ui', 'extracted', 'materials', u.slice(4)) : path.join(REPO, 'playback', 'game-ui', 'data', 'ui-afri', u.slice(9));
const out = { schema: 'aoe-w5-r22-resource-deps/1', generatedAt: new Date().toISOString(), addedByCandidate: [], removedFromBase: [], allAddedPresent: true, totalAddedBytes: 0 };
for (const r of added) {
  const p = map(r); let e = { ref: r, path: path.relative(REPO, p), exists: false };
  try { const st = fs.statSync(p); const b = fs.readFileSync(p); e = { ...e, exists: true, bytes: st.size, sha256: crypto.createHash('sha256').update(b).digest('hex') }; out.totalAddedBytes += st.size; } catch (err) { e.error = String(err && err.code || err); out.allAddedPresent = false; }
  out.addedByCandidate.push(e);
}
for (const r of removed) { const p = map(r); out.removedFromBase.push({ ref: r, exists: fs.existsSync(p) }); }
fs.writeFileSync(path.join(ROOT, 'results', 'resource-deps.json'), JSON.stringify(out, null, 2));
console.log(JSON.stringify({ added: added.length, allPresent: out.allAddedPresent, totalBytes: out.totalAddedBytes, removed: removed.length, addedRefs: added }, null, 1));
// template-built refs introduced by r19c (not literal in source): enumerate explicitly
const tpl = [];
for (const age of [1,2,3,4]) tpl.push(`/ui-afri/age-${age}.png`);
for (const stem of ['DefaultSpeed','SpeedupForward','SpeedupExtraspeedupForward']) for (const suf of ['Normal','Active']) tpl.push(`/ui/RecordedGame${stem}${suf}.png`);
tpl.push('/ui/RecordedGamePauseNormal.png');
const tplOut = [];
for (const r of tpl) { const p = map(r); let e = { ref: r, path: path.relative(REPO, p), exists: false }; try { const st = fs.statSync(p); const b = fs.readFileSync(p); e = { ...e, exists: true, bytes: st.size, sha256: crypto.createHash('sha256').update(b).digest('hex') }; } catch (err) { e.error = String(err && err.code || err); out.allAddedPresent = false; } tplOut.push(e); }
out.templateBuiltByCandidate = tplOut; fs.writeFileSync(path.join(ROOT, 'results', 'resource-deps.json'), JSON.stringify(out, null, 2));
console.log('template deps:', tplOut.length, 'all present:', tplOut.every((x) => x.exists)); for (const x of tplOut) console.log(x.exists ? 'OK ' : 'MISSING ', x.ref, x.bytes ?? '');
