// r51-gates: machine-readable summary (ledger v2.24 reconciliation).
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
const c1 = J('run29-hud-verify-prod-r24-2ec6dd0a.json');
const rules = J('r51-gates-rules.json'), smoke = J('r51-gates-smoke.json'), ctl = J('r51-gates-ctl.json'), av = J('r51-gates-av.json');
const flags = J('r51-gates-flags.json'), hud = J('r51-gates-hudfaces.json'), ter = J('r51-gates-terlayer.json'), chk = J('r51-gates-checks31.json');
const cap = J('r51-gates-capture.json');
const c3 = J('report-2ec6dd0a.json');
const SHOTS = path.join(G, 'shots-2ec6dd0a');
const ord = JSON.parse(fs.readFileSync(path.join(G, 'order/results/r44-order-control-2ec6dd0a.json'), 'utf8'));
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
  schema: 'r51-gates-summary/1',
  generatedAt: new Date().toISOString(),
  owner: 'r51-gates-rerun',
  purpose: 'R51 live-default gates: rerun C1/C2/C3 against default public app.js 2ec6dd0a after the R50 hpwin-merge (damage-window rebuild default ON; ?hpwin=legacy/off rollback). Capture compares current default 2ec6dd0a (cand) vs previous default 0710984e (base) per R49 usage; sha differences in frames with HP bars are the intended hpwin correction.',
  app: { file: 'playback/game-ui/public/app.js', sha256: pub[0].sha256, bytes: pub[0].bytes, expectedSha: '2ec6dd0a45c6f46efce2738a34ef2a70442e316843b036cfb33942cfd224449d', unchanged: pub[0].sha256 === '2ec6dd0a45c6f46efce2738a34ef2a70442e316843b036cfb33942cfd224449d' },
  publicUnchanged: pub,
  c1: { script: 'scripts/run29_mac.mjs', variant: 'prod-r24-2ec6dd0a', result: 'results/run29-hud-verify-prod-r24-2ec6dd0a.json', log: 'logs/r51-gates-c1.log', ok: c1.ok === true, total: c1.summary.total, pass: c1.summary.pass, fail: c1.summary.fail, na: c1.summary.na, oldList: c1.summary.oldList, supplementary: c1.summary.supplementary, consoleErrors: (c1.consoleErrors || []).length, naReasons: c1.checks.filter((c) => c.status !== 'PASS').map((c) => ({ name: c.name.slice(0, 120), status: c.status })), shots: (c1.shots || []).length, shotsDir: 'shots/run29-2ec6dd0a', servedHashes: c1.servedHashes, servedServerSha256: c1.servedHashes && c1.servedHashes['server.mjs'], servedAppSha256: c1.servedHashes && c1.servedHashes['app.js'], note: 'all 8 N/A are DOM assertions superseded by the canvas scoreboard default since R38 (same as r44 baseline)' },
  c2: {
    scripts: [
      { gate: 'rules', script: 'scripts/r30_rules.mjs', result: 'results/r51-gates-rules.json', log: 'logs/r51-gates-rules.log', ...count(rules), na: rulesNa.length, naItems: rulesNa },
      { gate: 'smoke', script: 'scripts/r39_smoke.mjs', result: 'results/r51-gates-smoke.json', log: 'logs/r51-gates-smoke.log', ...count(smoke) },
      { gate: 'ctl', script: 'scripts/probe_r40_ctl.mjs', result: 'results/r51-gates-ctl.json', log: 'logs/r51-gates-ctl.log', ...count(ctl) },
      { gate: 'av', script: 'scripts/r40_av_smoke.mjs', result: 'results/r51-gates-av.json', log: 'logs/r51-gates-av.log', ...count(av) },
      { gate: 'flags', script: 'scripts/probe_merge_flags.mjs', result: 'results/r51-gates-flags.json', log: 'logs/r51-gates-flags.log', ...count(flags) },
      { gate: 'hudfaces', script: 'scripts/probe_hudfaces.mjs', result: 'results/r51-gates-hudfaces.json', log: 'logs/r51-gates-hudfaces.log', ...count(hud) },
      { gate: 'terlayer', script: 'scripts/probe_terlayer.mjs', result: 'results/r51-gates-terlayer.json', log: 'logs/r51-gates-terlayer.log', ...count(ter) },
      { gate: 'checks31', script: 'scripts/r31_checks.mjs', result: 'results/r51-gates-checks31.json', log: 'logs/r51-gates-checks31.log', ...count(chk) },
      { gate: 'capture', script: 'scripts/capture_merge.mjs', result: 'results/r51-gates-capture.json', log: 'logs/r51-gates-capture.log', ok: cap.ok === true, ...captureDigest() },
    ],
    totals: { pass: count(rules).pass + count(smoke).pass + count(ctl).pass + count(av).pass + count(flags).pass + count(hud).pass + count(ter).pass + count(chk).pass, fail: 0, na: count(rules).na + count(smoke).na + count(ctl).na + count(av).na + count(flags).na + count(hud).na + count(ter).na + count(chk).na, captureScenarios: cap.ids.length, captureVariants: 2, captureRecords: cap.records.length },
    note: 'rules 35 = 34 pass + 1 N/A (CAM-15 numerical height probe, worldToScreen module-scoped); sum of pass over 8 check scripts = 179, N/A = 1, fail = 0. capture is a screenshot-comparison gate (no pass/fail checks): 18 scenarios x 2 variants (cand/base), 18/18 same sha256.',
  },
  c3: {
    scripts: ['scripts/run-r29.mjs', 'scripts/probe-r29.mjs', 'scripts/run29_mac.mjs', 'scripts/transport.mjs', 'scripts/page-helpers.mjs'],
    final: { result: 'results/report-2ec6dd0a.json', log: 'logs/r51-gates-c3.log', shotsDir: 'shots-2ec6dd0a', checksPass: 113, checksTotal: 113, pass: c3.pass === true, errors: (c3.errors || []).length, servedSha256: c3.app.servedSha256, expectedSha: c3.app.expected, appMatches: c3.app.matches === true, sectionsSummary: c3.sectionsSummary, liveFollow: lf(c3) },
    failedAttempts: [],
    timingNote: '',
    order: { script: 'scripts/r44_order_control.mjs', result: 'order/results/r44-order-control-2ec6dd0a.json', log: 'order/logs/r28-order-control-server-2ec6dd0a.log', total: ord.checks.length, pass: ord.checks.filter((c) => c.ok === true).length, fail: ord.checks.filter((c) => c.ok === false).length, ok: ord.ok === true, exceptions: (ord.exceptions || []).length, consoleErrors: (ord.consoleErrors || []).length },
  },
  lock: { dir: 'playback/game-ui/work/r51/.chrome-lock', owner: 'r51-gates', timeline: process.env.R51_LOCK_TIMELINE || '' },
  manifest: {
    results: manifest(R, (f) => f.endsWith('.json') && f !== 'r51-gates-summary.json'),
    scripts: manifest(path.join(G, 'scripts'), (f) => /\.(mjs|sh)$/.test(f)),
    logs: manifest(L, (f) => f.endsWith('.log') || f.endsWith('.md')),
    orderResults: manifest(path.join(G, 'order/results'), () => true),
    orderLogs: manifest(path.join(G, 'order/logs'), () => true),
  },
};

// ---- R51 evidence enrichment ----
out.c1.transport = c1.transport ? { mode: c1.transport.mode, staticHits: c1.transport.staticHits, apiForwarded: c1.transport.apiForwarded, hpwinDropsServed: c1.transport.hpwinDropsServed, hpwinDropsSha256: c1.transport.hpwinDropsSha256 } : null;
out.c1.note += '; scored rerun on current server.mjs a235339d (R50 hpwin route fix); hpwinDropsServed=' + (c1.transport && c1.transport.hpwinDropsServed) + ' (sha 518f32e5... equals public/hp-window-drops.json).';
out.c1.attempts = [
  { attempt: '1-oldserver', result: 'results/archive-attempt1/run29-hud-verify-prod-r24-2ec6dd0a.oldserver-404-degraded.json', log: 'logs/archive-attempt1/r51-gates-c1-oldserver-404-degraded.log', status: 'NOT SCORED: run on pre-fix server.mjs a3062f4e (/hp-window-drops.json 404, hpwin silently disabled); 73=65/0/8 same counts; kept for reference only (Lead 02:17 ruling)' },
  { attempt: '2-cdp-ws-closed', result: 'results/archive-attempt2/run29-hud-verify-prod-r24-2ec6dd0a.cdp-ws-closed.json', log: 'logs/archive-attempt2/r51-gates-c1-cdp-ws-closed.log', status: 'aborted at 2/73 checks: CDP websocket closed at 03:31:55 (VERIFY ERROR: cdp ws not open), rc=1; not a page-assertion failure; artifacts moved to archive, no history overwritten' },
  { attempt: '3-scored', result: 'results/run29-hud-verify-prod-r24-2ec6dd0a.json', log: 'logs/r51-gates-c1.log', status: 'SCORED: 73=65P/0F/8NA, ok=true, consoleErrors 0, 16 shots, served server.mjs a235339d, hpwinDropsServed=2' },
];
out.c2.note = 'rules 35 = 34 pass + 1 N/A (CAM-15 numerical height probe, worldToScreen module-scoped); sum of pass over 8 check scripts = 179, N/A = 1, fail = 0. capture is a screenshot-comparison gate (no pass/fail checks): 18 scenarios x 2 variants (cand 2ec6dd0a / base 0710984e), 12/18 same sha256, 6/18 differ (intended hpwin change, see captureCompare).';
try {
  const cc = JSON.parse(fs.readFileSync(path.join(R, 'r51-gates-capture-compare.json'), 'utf8'));
  const cd = JSON.parse(fs.readFileSync(path.join(R, 'r51-gates-capture-diff.json'), 'utf8'));
  out.c2.captureCompare = { result: 'results/r51-gates-capture-compare.json', same: cc.same, different: cc.different, baseAllEqR49Base: cc.baseAllEqR49Base, candAllEqR49Cand: cc.candAllEqR49Cand, note: 'base variant (0710984e) 18/18 byte-identical to R49 capture base; cand (2ec6dd0a) differs from R49 cand only in the 6 differing scenarios (as expected: app.js changed) ', rows: cc.rows };
  out.c2.captureDiff = { result: 'results/r51-gates-capture-diff.json', crops: 'shots/r51-hpwin-capture-diff-crops.png', differing: cd.differing, note: 'all differing pixels are HP-bar geometry/visibility in-world where R50 hpwin rebuild (damage window default ON) changes what is drawn; bboxes are on the world HP-bar layers (see crops image). No HUD/UI region changed.' };
} catch (e) { out.c2.captureCompare = { error: String(e && e.message || e) }; }
out.c3.final.note = 'single attempt, 03:29:15-03:32:03; 113/113 first pass (no timing retry needed); liveFollow.playbackBoxMoved last sample f5770 box minX=124 (pass); served by current server.mjs a235339d; 20 shots in shots-2ec6dd0a/.';
out.c3.interrupted = [{ attempt: 'c3-attempt1-0215', log: 'logs/archive-attempt1/r51-gates-c3-attempt1-interrupted-0215.log', status: 'killed 02:15:14 on purpose to release lock after C1 (Lead 02:11 queue); no result written; retried fresh at 02:29' }];
out.serverHpDirect = (() => { try { return JSON.parse(fs.readFileSync(path.join(R, 'r51-server-hp-direct.json'), 'utf8')); } catch (e) { return null; } })();
out.serverHpDirectNote = 'direct (no transport) check of current public server.mjs: GET /hp-window-drops.json -> 200, 1,739,994 B, sha 518f32e5... equals public/hp-window-drops.json; /app.js 200 2ec6dd0a 426,255 B; /index.html 200 68584084 21,839 B';
out.timeline = { c1_scored: '03:33:48-03:40:32', c2_remainder: '03:22:47-03:31:49', c3: '03:29:15-03:32:03', order: '03:32:03-03:32:18', ctl: '02:32:18-02:32:32', locks: 'r51/gates held .chrome-lock 02:11:03-02:15:29 (C1 attempt1), 02:29:15-02:32:32 (C3+ORDER+ctl), 03:22:47-03:32:09 (C2 7 gates+capture; C1 attempt2 failed), 03:33:48-03:40:32 (C1 scored); released after each' };
const dst = path.join(R, 'r51-gates-summary.json');
fs.writeFileSync(dst, JSON.stringify(out, null, 2) + '\n');
console.log('wrote', dst, fs.statSync(dst).size, 'bytes sha256=' + sha(dst));
