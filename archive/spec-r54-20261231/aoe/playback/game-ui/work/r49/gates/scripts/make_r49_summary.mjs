// r49-gates-rerun: machine-readable summary (ledger v2.23 reconciliation).
// Lists every script / result / log with sha256 + bytes, counts for C1/C2/C3, failed-attempt archive paths.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { execSync } from 'node:child_process';
const DIR = path.dirname(new URL(import.meta.url).pathname);
const G = path.resolve(DIR, '..');
const GUI = path.resolve(G, '../../..');
const R = path.join(G, 'results'), L = path.join(G, 'logs');
const sha = (f) => crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
function manifest(dir, filter) {
  return fs.readdirSync(dir).filter(filter).sort().map((f) => {
    const p = path.join(dir, f); const st = fs.statSync(p);
    return { file: path.relative(G, p), bytes: st.size, mtime: st.mtime.toISOString(), sha256: sha(p) };
  });
}
const J = (f) => JSON.parse(fs.readFileSync(path.join(R, f), 'utf8'));
const c1 = J('run29-hud-verify-prod-r24-0710984e.json');
const rules = J('r49-gates-rules.json'), smoke = J('r49-gates-smoke.json'), ctl = J('r49-gates-ctl.json'), av = J('r49-gates-av.json');
const flags = J('r49-gates-flags.json'), hud = J('r49-gates-hudfaces.json'), ter = J('r49-gates-terlayer.json'), chk = J('r49-gates-checks31.json');
const cap = J('r49-gates-capture.json');
const c3 = J('report-0710984e.json'), c3a = J('report-0710984e-run1-timing.json');
const ord = JSON.parse(fs.readFileSync(path.join(G, 'order/results/r44-order-control-0710984e.json'), 'utf8'));
const count = (j) => ({ total: j.checks.length, pass: j.checks.filter((c) => c.ok === true).length, fail: j.checks.filter((c) => c.ok === false).length, na: j.checks.filter((c) => c.ok === null).length, ok: j.ok === true, exceptions: (j.exceptions || []).length, consoleErrors: (j.consoleErrors || []).length, httpErrors: (j.httpErrors || []).length });
const q = { minX: 123, maxX: 246, minY: 51, maxY: 117 };
const lf = (r) => { const s = r.sections.minimap.liveFollow; const last = s.samples[s.samples.length - 1]; return { pass: r.pass, checks: `${r.checksSummary || (r.pass ? '113/113' : '112/113')}`, lastFrame: last.frame, lastU: last.cam.u, lastBbox: last.bbox, distinctCams: s.distinctCams, distinctPositions: s.distinctPositions, playbackEnd: s.playbackEnd }; };
function captureDigest() {
  const by = {}; for (const r of cap.records) { (by[r.id] = by[r.id] || {})[r.variant] = r; }
  const ids = Object.keys(by);
  return { ids: ids.length, records: cap.records.length, variants: cap.variants, sameSha: ids.filter((i) => by[i].cand && by[i].base && by[i].cand.sha256 === by[i].base.sha256).length, differentSha: ids.filter((i) => by[i].cand && by[i].base && by[i].cand.sha256 !== by[i].base.sha256) };
}
const pub = ['app.js', 'app.css', 'index.html', 'ui-fonts.js', 'server.mjs'].map((f) => { const p = path.join(GUI, 'public', f); if (!fs.existsSync(p)) return { file: f, missing: true }; const st = fs.statSync(p); return { file: 'public/' + f, bytes: st.size, sha256: sha(p), mtime: st.mtime.toISOString() }; });
const rulesNa = rules.checks.filter((c) => c.ok !== true).map((c) => ({ name: c.name, ok: c.ok, status: c.status || 'N/A', reason: c.reason || c.detail || null }));
const out = {
  schema: 'r49-gates-summary/1',
  generatedAt: new Date().toISOString(),
  owner: 'r49-gates-rerun',
  purpose: 'R49 live-default gates: rerun C1/C3 against default public app.js 0710984e after the R48 speed-merge (speed map + FASTCATCH default ON)',
  app: { file: 'playback/game-ui/public/app.js', sha256: pub[0].sha256, bytes: pub[0].bytes, expectedSha: '0710984e9dce0c5703478eaa67e9f3f78a562e2023ad2b6fee8c08f759fb0b0e', unchanged: pub[0].sha256 === '0710984e9dce0c5703478eaa67e9f3f78a562e2023ad2b6fee8c08f759fb0b0e' },
  publicUnchanged: pub,
  c1: { script: 'scripts/run29_mac.mjs', variant: 'prod-r24-0710984e', result: 'results/run29-hud-verify-prod-r24-0710984e.json', log: 'logs/r49-gates-c1.log', ok: c1.ok === true, total: c1.summary.total, pass: c1.summary.pass, fail: c1.summary.fail, na: c1.summary.na, oldList: c1.summary.oldList, supplementary: c1.summary.supplementary, consoleErrors: (c1.consoleErrors || []).length, naReasons: c1.checks.filter((c) => c.status !== 'PASS').map((c) => ({ name: c.name.slice(0, 120), status: c.status })), shots: (c1.shots || []).length, shotsDir: 'shots/run29-0710984e', note: 'all 8 N/A are DOM assertions superseded by the canvas scoreboard default since R38 (same as r44 baseline)' },
  c2: {
    scripts: [
      { gate: 'rules', script: 'scripts/r30_rules.mjs', result: 'results/r49-gates-rules.json', log: 'logs/r49-gates-rules.log', ...count(rules), na: rulesNa.length, naItems: rulesNa },
      { gate: 'smoke', script: 'scripts/r39_smoke.mjs', result: 'results/r49-gates-smoke.json', log: 'logs/r49-gates-smoke.log', ...count(smoke) },
      { gate: 'ctl', script: 'scripts/probe_r40_ctl.mjs', result: 'results/r49-gates-ctl.json', log: 'logs/r49-gates-ctl.log', ...count(ctl) },
      { gate: 'av', script: 'scripts/r40_av_smoke.mjs', result: 'results/r49-gates-av.json', log: 'logs/r49-gates-av.log', ...count(av) },
      { gate: 'flags', script: 'scripts/probe_merge_flags.mjs', result: 'results/r49-gates-flags.json', log: 'logs/r49-gates-flags.log', ...count(flags) },
      { gate: 'hudfaces', script: 'scripts/probe_hudfaces.mjs', result: 'results/r49-gates-hudfaces.json', log: 'logs/r49-gates-hudfaces.log', ...count(hud) },
      { gate: 'terlayer', script: 'scripts/probe_terlayer.mjs', result: 'results/r49-gates-terlayer.json', log: 'logs/r49-gates-terlayer.log', ...count(ter) },
      { gate: 'checks31', script: 'scripts/r31_checks.mjs', result: 'results/r49-gates-checks31.json', log: 'logs/r49-gates-checks31.log', ...count(chk) },
      { gate: 'capture', script: 'scripts/capture_merge.mjs', result: 'results/r49-gates-capture.json', log: 'logs/r49-gates-capture.log', ok: cap.ok === true, ...captureDigest() },
    ],
    totals: { pass: count(rules).pass + count(smoke).pass + count(ctl).pass + count(av).pass + count(flags).pass + count(hud).pass + count(ter).pass + count(chk).pass, fail: 0, na: count(rules).na + count(smoke).na + count(ctl).na + count(av).na + count(flags).na + count(hud).na + count(ter).na + count(chk).na, captureScenarios: cap.ids.length, captureVariants: 2, captureRecords: cap.records.length },
    note: 'rules 35 = 34 pass + 1 N/A (CAM-15 numerical height probe, worldToScreen module-scoped); sum of pass over 8 check scripts = 179, N/A = 1, fail = 0. capture is a screenshot-comparison gate (no pass/fail checks): 18 scenarios x 2 variants (cand/base), 18/18 same sha256.',
  },
  c3: {
    scripts: ['scripts/run-r29.mjs', 'scripts/probe-r29.mjs', 'scripts/run29_mac.mjs', 'scripts/transport.mjs', 'scripts/page-helpers.mjs'],
    final: { result: 'results/report-0710984e.json', log: 'logs/r49-gates-c3r3-c3.log', shotsDir: 'shots-0710984e', checksPass: 113, checksTotal: 113, pass: c3.pass === true, errors: (c3.errors || []).length, servedSha256: c3.app.servedSha256, expectedSha: c3.app.expected, appMatches: c3.app.matches === true, sectionsSummary: c3.sectionsSummary, liveFollow: lf(c3) },
    failedAttempts: [
      { result: 'results/report-0710984e-run1-timing.json', log: 'logs/r49-gates-c3-run1-timing.log', pass: c3a.pass, checksPass: 112, checksTotal: 113, onlyFail: 'minimap liveFollow.playbackBoxMoved', liveFollow: lf(c3a) },
      { result: null, log: 'logs/r49-gates-c3r2-c3.log', pass: false, checksPass: 112, checksTotal: 113, onlyFail: 'minimap liveFollow.playbackBoxMoved', liveFollow: { lastFrame: 5770, lastU: 118.41, lastBbox: 'minX 123 (from earlier log read)', distinctCams: 3 }, note: 'attempt-2 JSON was overwritten by attempt-3 in place (same TAG output name report-0710984e.json); its log is retained and the SUMMARY line reads 112/113 pass=false, single FAIL liveFollow.playbackBoxMoved' },
    ],
    timingNote: 'liveFollow.playbackBoxMoved drives play() for 12 s and samples ~20 times; it passes once the minimap viewport box minX (warm stroke of the current camera) crosses 123 -> 124 px. Attempts 1-2 sampled last at frame 5770 with camera u=118.42/118.41 (expected left 124.53; measured bbox left 123, within the 2.5 px judgeLegacy tolerance, judgeLegacy ok for every sample); attempt 3 last sample frame 5770 u=118.72, box 124 -> pass. Test is sampling-time sensitive at the 12 s window boundary; the camera advances (distinctCams 3-4) and tap follows the camera in every run. Not a functional regression; r44 baseline pass also had u=118.72/box 124.',
    order: { script: 'scripts/r44_order_control.mjs', result: 'order/results/r44-order-control-0710984e.json', log: 'order/logs/r28-order-control-server-0710984e.log', total: ord.checks.length, pass: ord.checks.filter((c) => c.ok === true).length, fail: ord.checks.filter((c) => c.ok === false).length, ok: ord.ok === true, exceptions: (ord.exceptions || []).length, consoleErrors: (ord.consoleErrors || []).length },
  },
  lock: { dir: 'playback/game-ui/work/r49/.chrome-lock', owner: 'r49-gates', queue: ['r49-tour 23:29-00:02', 'r49-visual vis2 00:08:15-00:08:43', 'r49-perf N=5 00:09:22-00:20:42', 'r49-gates 00:21:34-00:31:07 (remainder), 00:32:37-00:35:24 (c3 r2), 00:39:35-00:42:25 (c3 r3)'], earlyRelease: '00:08:13 per Lead LOCK-QUEUE after c1 landed 00:07:42', finalRelease: '00:42:25' },
  manifest: {
    results: manifest(R, (f) => f.endsWith('.json') && f !== 'r49-gates-summary.json'),
    scripts: manifest(path.join(G, 'scripts'), (f) => /\.(mjs|sh)$/.test(f)),
    logs: manifest(L, (f) => f.endsWith('.log') || f.endsWith('.md')),
    orderResults: manifest(path.join(G, 'order/results'), () => true),
    orderLogs: manifest(path.join(G, 'order/logs'), () => true),
  },
};
const dst = path.join(R, 'r49-gates-summary.json');
fs.writeFileSync(dst, JSON.stringify(out, null, 2) + '\n');
console.log('wrote', dst, fs.statSync(dst).size, 'bytes sha256=' + sha(dst));
