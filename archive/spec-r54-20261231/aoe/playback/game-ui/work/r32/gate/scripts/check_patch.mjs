#!/usr/bin/env node
// check_patch.mjs — R30 merge check for ONE snapshot dir (no browser, no server; node only).
// Usage: node check_patch.mjs [--snap DIR] [--out NAME] [--json]
//   env R30_SNAP (default work/r30/integrated/snap)
// Verifies: (1) file inventory + sha256 manifest of the snapshot, (2) `node --check app.js` (syntax), (3) summary of
// diffs vs work/r30/base (changed files, line counts, top-level changed constants, risky markers), (4) snapshot-level
// checks: no external network references added, no debug leftovers, base hash recorded. Writes gate/results/patch-<name>.json
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { GATE, WORK, snapshotDir, labelFor } from './r30_lib.mjs';

const arg = (name, def) => { const i = process.argv.indexOf('--' + name); return i >= 0 ? process.argv[i + 1] : def; };
const snap = snapshotDir(arg('snap'));
const label = arg('out', process.env.R30_LABEL || 'patch-' + labelFor(snap));
const BASE = process.env.R30_BASE ? path.resolve(process.env.R30_BASE) : path.join(WORK, 'base');
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const walk = (dir, rel = '') => { const out = []; for (const e of fs.readdirSync(dir, { withFileTypes: true })) { const r = rel ? rel + '/' + e.name : e.name; if (e.isDirectory()) out.push(...walk(path.join(dir, e.name), r)); else if (e.isFile()) out.push(r); } return out; };
const report = { schema: 'aoe-r30-check-patch/1', generatedAt: new Date().toISOString(), snapshot: snap, base: BASE, checks: [], measurements: {}, diff: {}, files: {}, manifest: {} };
const checks = report.checks;
const push = (name, ok, detail = '') => { const c = { name, ok: !!ok, status: ok ? 'PASS' : 'FAIL', detail: String(typeof detail === 'string' ? detail : JSON.stringify(detail)).slice(0, 1400) }; checks.push(c); console.log(`${c.status}  ${name}  [${c.detail.slice(0, 300)}]`); return c.ok; };
const warn = (name, detail = '') => { const c = { name, ok: null, warn: true, status: 'WARN', detail: String(typeof detail === 'string' ? detail : JSON.stringify(detail)).slice(0, 1400) }; checks.push(c); console.log(`WARN  ${name}  [${c.detail.slice(0, 300)}]`); return true; };

// ---- existence ----
if (!fs.existsSync(snap)) { push('snapshot directory exists', false, snap); fs.mkdirSync(path.join(GATE, 'results'), { recursive: true }); fs.writeFileSync(path.join(GATE, 'results', label + '.json'), JSON.stringify(report, null, 2)); process.exit(1); }
const appPath = path.join(snap, 'app.js');
push('snapshot has app.js', fs.existsSync(appPath), '');
if (!fs.existsSync(appPath)) { fs.writeFileSync(path.join(GATE, 'results', label + '.json'), JSON.stringify(report, null, 2)); process.exit(1); }

// ---- manifest (sha256 of every file) ----
const files = walk(snap).sort();
for (const f of files) { const p = path.join(snap, f); report.files[f] = { sha256: sha(p), bytes: fs.statSync(p).size }; }
report.manifest = { files: files.length, totalBytes: Object.values(report.files).reduce((a, b) => a + b.bytes, 0), appSha256: report.files['app.js']?.sha256 };
const baseJson = fs.existsSync(path.join(WORK, 'base.json')) ? JSON.parse(fs.readFileSync(path.join(WORK, 'base.json'), 'utf8')) : {};
report.baseRecorded = baseJson;
const baseAppSha = fs.existsSync(path.join(BASE, 'app.js')) ? sha(path.join(BASE, 'app.js')) : null;
if (baseJson.sha_app) push('base snapshot hash matches recorded base.json sha_app', baseAppSha === baseJson.sha_app, 'base now=' + String(baseAppSha).slice(0, 16) + ' recorded=' + String(baseJson.sha_app || '').slice(0, 16));
else { warn('no base.json manifest in this work dir; base is taken from work/r31/base (R30 promoted d4f90dd4) and recorded by hash only', 'base app sha=' + String(baseAppSha).slice(0, 16)); }
push('snapshot differs from work/r31/base app.js', baseAppSha !== report.files['app.js']?.sha256, 'base=' + String(baseAppSha).slice(0, 12) + ' snap=' + String(report.files['app.js']?.sha256).slice(0, 12));

// ---- syntax ----
let syntaxOk = false, syntaxMsg = '';
try { execFileSync(process.execPath, ['--check', appPath], { stdio: 'pipe', timeout: 60000 }); syntaxOk = true; }
catch (e) { syntaxMsg = String((e.stderr || e.stdout || e.message || '')).slice(0, 1200); }
report.syntax = { ok: syntaxOk, message: syntaxMsg };
push('node --check app.js (snapshot is syntactically valid)', syntaxOk, syntaxMsg || 'syntax OK');
for (const extra of ['audio-engine.js', 'ui-fonts.js', 'mainmenu/options/options.js', 'mainmenu/options/options-data.js', 'options-data.js', 'colorpipe.js']) { const p = path.join(snap, extra); if (fs.existsSync(p)) { let ok = false, msg = ''; try { execFileSync(process.execPath, ['--check', p], { stdio: 'pipe', timeout: 60000 }); ok = true; } catch (e) { msg = String((e.stderr || e.stdout || e.message || '')).slice(0, 400); } push('node --check ' + extra, ok, msg || 'syntax OK'); } }

// ---- diff vs base ----
const baseFiles = fs.existsSync(BASE) ? walk(BASE).sort() : [];
const changed = [], added = [], removed = [];
for (const f of files) { const b = fs.existsSync(path.join(BASE, f)) ? path.join(BASE, f) : null; if (!b) added.push(f); else if (sha(path.join(BASE, f)) !== report.files[f].sha256) changed.push(f); }
for (const f of baseFiles) if (!fs.existsSync(path.join(snap, f)) || fs.statSync(path.join(snap, f)).isDirectory() === false && false) {} // removed handled below
for (const f of baseFiles) if (!files.includes(f)) removed.push(f);
report.diff = { changed, added, removed, changedCount: changed.length, addedCount: added.length, removedCount: removed.length };
if (removed.length === 0) push('snapshot has no removed base files', true, ''); else warn('snapshot lacks files present in base (check whether intentional)', JSON.stringify(removed.slice(0, 20)));
if (changed.length + added.length > 0) push('snapshot differs from base (something was patched)', true, 'changed=' + changed.length + ' added=' + added.length); else warn('snapshot is byte-identical to base (no change to verify)', 'changed=0 added=0');

// text diff of app.js: line-level stats + constant/value summary
let diffText = '';
try { diffText = execFileSync('diff', ['-u', '--no-dereference', '--', path.join(BASE, 'app.js'), appPath], { encoding: 'utf8', maxBuffer: 16 * 1024 * 1024 }); } catch (e) { diffText = String(e.stdout || '').slice(0, 4 * 1024 * 1024); }
report.diff.appDiffLines = diffText ? diffText.split('\n').length : 0;
report.diff.appAddedLines = diffText ? diffText.split('\n').filter((l) => l.startsWith('+') && !l.startsWith('+++')).length : 0;
report.diff.appRemovedLines = diffText ? diffText.split('\n').filter((l) => l.startsWith('-') && !l.startsWith('---')).length : 0;
const hunks = (diffText.match(/^@@ /gm) || []).length;
report.diff.appHunks = hunks;
// changed top-level declarations/functions in app.js
const oldLines = fs.readFileSync(path.join(BASE, 'app.js'), 'utf8').split('\n');
const newLines = fs.readFileSync(appPath, 'utf8').split('\n');
const oldSet = new Set(oldLines), newSet = new Set(newLines);
const addedLines = newLines.filter((l) => !oldSet.has(l) && l.trim()), removedLines = oldLines.filter((l) => !newSet.has(l) && l.trim());
const sig = (l) => /^(async\s+)?function\s+[A-Za-z_$][\w$]*/.exec(l) || /^const\s+[A-Z_][A-Z0-9_]*\s*=/.exec(l) || /^let\s+[A-Za-z_$][\w$]*\s*=/.exec(l);
report.diff.touchedDeclarations = [...new Set([...addedLines.map(sig), ...removedLines.map(sig)].filter(Boolean).map((m) => m[0].slice(0, 80)))].slice(0, 80);
report.diff.addedSamples = addedLines.slice(0, 30).map((l) => l.slice(0, 160));
// risky markers in added lines
const allAddedText = addedLines.join('\n') + '\n' + added.filter((f) => /\.(js|mjs)$/.test(f)).map((f) => fs.readFileSync(path.join(snap, f), 'utf8')).join('\n');
const risk = {
  consoleLogInAdded: (allAddedText.match(/console\.log\(/g) || []).length,
  debuggerStmt: (allAddedText.match(/\bdebugger\b/g) || []).length,
  hardcodedLocalhost: (allAddedText.match(/127\.0\.0\.1|localhost/g) || []).length,
  TODOorFIXME: (allAddedText.match(/\b(TODO|FIXME|XXX)\b/g) || []).length,
  networkFetchLiteral: (allAddedText.match(/https?:\/\/(?!127\.0\.0\.1)/g) || []).length,
};
report.diff.risky = risk;
push('no debugger statements in added app.js lines', risk.debuggerStmt === 0, 'debugger=' + risk.debuggerStmt);
push('no new external network literals in added app.js lines', risk.networkFetchLiteral === 0, 'external literals=' + risk.networkFetchLiteral);

// entry manifest cross-check: what OTHER files changed relative to the base (full file list report)
report.otherChangedFiles = changed.filter((f) => f !== 'app.js').slice(0, 60);
report.diff.otherChangedCount = changed.filter((f) => f !== 'app.js').length;

// ---- result ----
report.ok = checks.every((c) => c.ok === true || c.warn === true);
fs.mkdirSync(path.join(GATE, 'results'), { recursive: true });
fs.writeFileSync(path.join(GATE, 'results', label + '.json'), JSON.stringify(report, null, 2));
if (arg('json', null) !== null) console.log(JSON.stringify(report, null, 2));
console.log(`PATCH-CHECK ${path.basename(snap)} ok=${report.ok} changed=${changed.length} added=${added.length} hunks=${hunks} +${report.diff.appAddedLines}/-${report.diff.appRemovedLines}`);
process.exit(report.ok ? 0 : 1);
