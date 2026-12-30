#!/usr/bin/env node
// Read-only: summarize results/full-tour.json + results/full-tour-perframe.json + journal for the report.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';
const WORK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const R = path.join(WORK, 'results');
const J = JSON.parse(fs.readFileSync(path.join(R, 'full-tour.json'), 'utf8'));
const perf = JSON.parse(fs.readFileSync(path.join(R, 'full-tour-perframe.json'), 'utf8'));
const lines = [];
const p = (s = '') => lines.push(s);
p(`schema=${J.schema}`);
p(`generatedAt=${J.generatedAt}`);
p(`ok=${J.ok} checksPassed=${J.checks.filter(c => c.ok).length}/${J.checks.length}`);
p(`hashes: snapshot=${J.hashes?.snapshotAppSha256} publicAtFinalize=${J.hashes?.publicAppSha256AtFinalize} served=${J.hashes?.['served:/app.js']?.sha256}`);
p(`coverage=${JSON.stringify(J.coverage)}`);
p(`timing=${JSON.stringify(J.timing)}`);
p(`rows=${JSON.stringify(J.rows)}`);
p(`liveness=${JSON.stringify(J.liveness)}`);
p(`after=${JSON.stringify(J.after)}`);
p(`endPrompt=${JSON.stringify(J.endPromptAtFinal)}`);
p(`resumability=${JSON.stringify(J.resumability)}`);
p(`integrity=${JSON.stringify(J.integrity)}`);
p(`badCount=${J.bad?.length ?? 'n/a'} events: exceptions=${J.exceptions?.length} consoleErrors=${J.consoleErrors?.length} logEntries=${J.logEntries?.length} networkFailures=${J.networkFailures?.length}`);
p(`topSlow=${JSON.stringify(J.topSlow)}`);
for (const c of J.checks) p(`CHECK ${c.ok ? 'PASS' : 'FAIL'} ${c.name}`);
// independent recomputation from perframe JSONL
const raw = fs.readFileSync(path.join(R, 'journal', 'frames.jsonl'), 'utf8').trim().split('\n');
const recs = []; let badLines = 0; for (const l of raw) { try { recs.push(JSON.parse(l)); } catch (_) { badLines++; } }
const seen = new Set(); const dup = []; for (const r of recs) { if (seen.has(r.i)) dup.push(r.i); seen.add(r.i); }
const miss = []; for (let i = 0; i < 9487; i++) if (!seen.has(i)) miss.push(i); if (seen.size && Math.max(...seen) >= 9487) for (const i of [...seen].sort((a, b) => a - b)) if (i >= 9487) miss.push(i);
const bad = recs.filter(r => r.ok !== true || r.frame !== r.i || r.dataFrame !== r.i || !(r.rows > 0) || r.err || r.drawDelta < 1);
const drawZero = recs.filter(r => !(r.drawDelta >= 1));
p(`journal: lines=${raw.length} parsed=${recs.length} badLines=${badLines} unique=${seen.size} min=${seen.size ? Math.min(...seen) : null} max=${seen.size ? Math.max(...seen) : null} missing=${miss.length}${miss.length ? ' firstMissing=' + miss.slice(0, 10).join(',') : ''} duplicates=${dup.length} badRecords=${bad.length}`);
p(`journal drawDelta>=1: ${recs.length - drawZero.length}/${recs.length}; drawDelta min=${Math.min(...recs.map(r => r.drawDelta))} max=${Math.max(...recs.map(r => r.drawDelta))}`);
p(`perframe object keys=${Object.keys(perf).join(',')} count=${perf.count} msLen=${perf.ms?.length} rowsLen=${perf.rows?.length} drawDeltaLen=${perf.drawDelta?.length} lastFetchLen=${perf.lastFetchMs?.length}`);
// hashes of artifacts
for (const f of ['results/full-tour.json', 'results/full-tour-perframe.json', 'results/journal/frames.jsonl', 'results/journal/segments.jsonl', 'results/journal/events.jsonl']) {
  const b = fs.readFileSync(path.join(WORK, f)); p(`sha256 ${f} = ${crypto.createHash('sha256').update(b).digest('hex')} (${b.length} B)`);
}
p(`segments:`); for (const s of J.resumability.traverseSegments || []) p(`  ${JSON.stringify(s)}`);
console.log(lines.join('\n'));
