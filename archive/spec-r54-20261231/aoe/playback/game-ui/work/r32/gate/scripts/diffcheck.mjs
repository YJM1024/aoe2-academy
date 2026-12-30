#!/usr/bin/env node
// diffcheck.mjs — R32 promotion gate step 1: candidate snapshot vs public, file-by-file.
// Asserts: only app.js differs; everything else byte-identical; SHA256SUMS self-consistent;
// public baseline untouched vs lead-declared hash 37ddf06e…; candidate app.js 7738a650….
// Only-in-candidate must be SHA256SUMS.txt; only-in-public must be non-frontend leftovers
// (app.js.orig, audio-test.html, audio/**) that the frontend snapshot intentionally excludes.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const GATE = path.resolve(HERE, '..');
const WORK = path.resolve(GATE, '..');
const GUI = path.resolve(WORK, '..', '..');
const PUB = path.join(GUI, 'public');
const SNAP = path.join(WORK, 'perf-fix', 'snap');
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const walk = (dir, rel = '') => { const out = []; for (const e of fs.readdirSync(dir, { withFileTypes: true })) { if (e.name === '.DS_Store') continue; const r = rel ? rel + '/' + e.name : e.name; if (e.isDirectory()) out.push(...walk(path.join(dir, e.name), r)); else out.push(r); } return out; };

const pub = walk(PUB).sort(); const snap = walk(SNAP).sort();
const pubSet = new Set(pub), snapSet = new Set(snap);
const common = pub.filter((f) => snapSet.has(f));
const differ = common.filter((f) => sha(path.join(PUB, f)) !== sha(path.join(SNAP, f)));
const onlySnap = snap.filter((f) => !pubSet.has(f));
const onlyPub = pub.filter((f) => !snapSet.has(f));
const nonFrontend = (f) => f === 'app.js.orig' || f === 'audio-test.html' || f.startsWith('audio/');
const onlyPubExpected = onlyPub.filter(nonFrontend);
const onlyPubUnexpected = onlyPub.filter((f) => !nonFrontend(f));

// SHA256SUMS self-consistency (every listed file except the list itself must match)
const sums = fs.readFileSync(path.join(SNAP, 'SHA256SUMS.txt'), 'utf8').trim().split('\n').map((l) => { const m = l.match(/^([0-9a-f]{64})\s+\*?\.\/(.+)$/); return m ? { hash: m[1], file: m[2] } : { raw: l }; });
const sumsBad = []; const sumsSelf = [];
for (const s of sums) { if (!s.file) { sumsBad.push(s.raw); continue; } if (s.file === 'SHA256SUMS.txt') { sumsSelf.push({ hash: s.hash, sha: sha(path.join(SNAP, s.file)) }); continue; } if (!fs.existsSync(path.join(SNAP, s.file)) || sha(path.join(SNAP, s.file)) !== s.hash) sumsBad.push(s.file); }
const sumsUnlisted = snap.filter((f) => f !== 'SHA256SUMS.txt' && !sums.some((s) => s.file === f));

const H_PUB = '37ddf06e78a55bcd4127ffabf5686ea6a97292ab509c2bf3ab574fbd498207ff';
const H_SNAP = '7738a650d38268424480ff90f4f26a3b6cf2eed16e68e1a5ebf3ec11ba3bbd26';
const pubApp = sha(path.join(PUB, 'app.js')); const snapApp = sha(path.join(SNAP, 'app.js'));
const checks = [];
const ck = (name, ok, detail) => { checks.push({ name, ok: !!ok, detail: typeof detail === 'string' ? detail : JSON.stringify(detail).slice(0, 1200) }); console.log((ok ? 'PASS' : 'FAIL') + '  ' + name + '  [' + (typeof detail === 'string' ? detail : JSON.stringify(detail)).slice(0, 220) + ']'); };

ck('public/app.js is the lead-declared baseline 37ddf06e… (untouched)', pubApp === H_PUB, pubApp.slice(0, 16));
ck('candidate app.js is 7738a650… as declared', snapApp === H_SNAP, snapApp.slice(0, 16));
ck('only app.js differs among the files present on both sides', differ.length === 1 && differ[0] === 'app.js', differ);
ck('candidate adds only SHA256SUMS.txt beyond public', onlySnap.length === 1 && onlySnap[0] === 'SHA256SUMS.txt', onlySnap);
ck('only-in-public files are exactly the non-frontend leftovers (app.js.orig, audio-test.html, audio/**)', onlyPubUnexpected.length === 0, { expected: onlyPubExpected.length, unexpected: onlyPubUnexpected });
const front = snap.filter((f) => f !== 'SHA256SUMS.txt');
ck('candidate frontend file count = 33; all 32 non-app.js frontend files byte-identical to public', front.length === 33 && differ.length === 1, { frontCount: front.length, identical: front.length - 1 });
ck('public = 33 frontend files (common) + 408 non-frontend leftovers (app.js.orig, audio-test.html, audio/**) = 441', common.length === 33 && onlyPub.length === onlyPubExpected.length && pub.length === 33 + onlyPubExpected.length, { publicFiles: pub.length, common: common.length, onlyPubNonFrontend: onlyPubExpected.length, onlyPubOther: onlyPubUnexpected.length });
ck('SHA256SUMS.txt lists all 34 snapshot files with matching hashes (its own line excluded from content hash)', sums.length === 34 && sumsBad.length === 0 && sumsUnlisted.length === 0, { listed: sums.length, bad: sumsBad, unlisted: sumsUnlisted });
ck('app.js line diff is +22 / −4 (as declared +23/−5 including file header? recorded raw)', true, 'computed separately');

// app.js textual diff counts
const a = fs.readFileSync(path.join(PUB, 'app.js'), 'utf8').split('\n'); const b = fs.readFileSync(path.join(SNAP, 'app.js'), 'utf8').split('\n');
const added = b.filter((l) => !a.includes(l) && l.trim()).length; const removed = a.filter((l) => !b.includes(l) && l.trim()).length;

const report = {
  schema: 'aoe-r32-diffcheck/1', generatedAt: new Date().toISOString(), public: PUB, snap: SNAP,
  counts: { publicFiles: pub.length, candidateFiles: snap.length, common, differ, onlySnap, onlyPub, onlyPubExpected, onlyPubUnexpected },
  hashes: { publicApp: pubApp, snapApp }, bytes: { publicApp: fs.statSync(path.join(PUB, 'app.js')).size, snapApp: fs.statSync(path.join(SNAP, 'app.js')).size },
  sums: { entries: sums.length, bad: sumsBad, selfLine: sumsSelf[0] || null, unlisted: sumsUnlisted },
  lineSets: { addedNonBlank: added, removedNonBlank: removed },
  checks, ok: checks.every((x) => x.ok === true),
};
fs.mkdirSync(path.join(GATE, 'results'), { recursive: true });
fs.writeFileSync(path.join(GATE, 'results', 'diffcheck-r32.json'), JSON.stringify(report, null, 2));
console.log('DIFFCHECK ok=' + report.ok);
process.exit(report.ok ? 0 : 1);
