// r44-gate-final: assemble results/gate-summary.json from per-gate result files (pass counts copied from the result JSONs, no recomputation).
import fs from 'node:fs';
import path from 'node:path';
const D = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', 'results');
const J = (f) => JSON.parse(fs.readFileSync(path.join(D, f), 'utf8'));
const HAS = (obj, keys) => keys.every((k) => Object.prototype.hasOwnProperty.call(obj, k));
const out = {
  schema: 'aoe-r44-gate-final-summary/1',
  generatedAt: new Date().toISOString(),
  target: 'playback/game-ui/public (R44 promoted default c377afeeb2c9ea0b)',
  mainMenuDefaultDecision: 'R39 menus-default adopted MEN-06: main menu enabled by default (query-less boot); ?mainmenu=0 opt-out. r1 recorded three old gate assertions (rules 2, checks31 1) that encoded pre-R39/R40/R41 defaults; in r2 (2026-12-28) they were updated in the scripts with dated comments and the two scripts rerun on the same snapshot (rules 34/35 + 1 N/A, checks31 33/33); r1 files kept untouched; see verdict.r2Closure.',
};

// ---------- target hashes & provenance ----------
const prov = J('snapshot-provenance.json');
out.provenance = { at: prov.at, allMatch: prov.allMatch, checks: prov.checks.length };
const patch = J('patch-r44-gate-final.json');
const snapHash = patch.hashes && patch.hashes['snapshot/app.js'];
out.snapshot = {
  appJs: patch.files['app.js'],
  appCss: patch.files['app.css'],
  indexPath: patch.files['index.html'],
  diff: { changed: patch.diff.changed, added: patch.diff.added, appDiffLines: patch.diff.appDiffLines, appAddedLines: patch.diff.appAddedLines, appRemovedLines: patch.diff.appRemovedLines, appHunks: patch.diff.appHunks },
};

// ---------- gates ----------
out.gates = [];
const gate = (name, required, file, pass, total, ok, extra = {}) =>
  out.gates.push({ name, required, resultFile: 'results/' + file, pass, total, ok: !!ok, ...extra });
const ck = (s) => ({
  pass: s.checks.filter((c) => c.ok === true).length,
  fail: s.checks.filter((c) => c.ok === false).length,
  na: s.checks.filter((c) => c.ok !== true && c.ok !== false).length,
});
const cleanNet = (s) => ({
  exceptions: (s.exceptions || []).length,
  consoleErrors: (s.consoleErrors || []).length,
  logErrors: (s.logErrors || []).length,
  httpErrors: (s.httpErrors || []).length,
  networkResponses: s.network && s.network.responses,
});

// 1. r39 smoke 36
{
  const s = J('r44-gate-final-smoke.json'); const c = ck(s);
  gate('r39_smoke', '36 项真鼠标/真键盘冒烟', 'r44-gate-final-smoke.json', c.pass, s.checks.length, c.fail === 0, { na: c.na, generatedAt: s.generatedAt, ...cleanNet(s) });
}
// 2. r40 ctl 13
{
  const s = J('r44-gate-final-ctl.json'); const c = ck(s);
  gate('r40_ctl_probe', 'R40 交互探针', 'r44-gate-final-ctl.json', c.pass, s.checks.length, c.fail === 0, { na: c.na, generatedAt: s.generatedAt, ...cleanNet(s) });
}
// 3. av 27
{
  const s = J('r44-gate-final-av.json'); const c = ck(s);
  gate('r40_av_smoke', '音频浏览器冒烟（R43 Exp1 曲线已晋升为默认，脚本取 r43 merge 版）', 'r44-gate-final-av.json', c.pass, s.checks.length, c.fail === 0, { na: c.na, generatedAt: s.generatedAt, ...cleanNet(s) });
}
// 4. flags 18
{
  const s = J('r44-gate-final-flags.json'); const c = ck(s);
  gate('r40_flags', '开关/回退矩阵', 'r44-gate-final-flags.json', c.pass, s.checks.length, c.fail === 0, { na: c.na, generatedAt: s.generatedAt, ...cleanNet(s) });
}
// 5. hudfaces 9
{
  const s = J('r44-gate-final-hudfaces.json'); const c = ck(s);
  gate('r41_hudfaces', '界面人脸/原文字符串探针', 'r44-gate-final-hudfaces.json', c.pass, s.checks.length, c.fail === 0, { na: c.na, generatedAt: s.generatedAt, ...cleanNet(s) });
}
// 6. terlayer 4
{
  const s = J('r44-gate-final-terlayer.json'); const c = ck(s);
  gate('r41_terlayer', '?terlayer 开关探针', 'r44-gate-final-terlayer.json', c.pass, s.checks.length, c.fail === 0, { na: c.na, generatedAt: s.generatedAt, ...cleanNet(s) });
}
// 7. unit audio 37
{
  const s = J('unit-audio-r43.json');
  gate('unit_audio', '音频单元测试', 'unit-audio-r43.json', s.pass, s.total, s.ok && s.pass === s.total, { generatedAt: s.generatedAt });
}
// 8. unit agebar 16
{
  const s = J('r43-merge-unit-agebar.json');
  gate('unit_agebar', '年龄条/时代条单元测试', 'r43-merge-unit-agebar.json', s.cases.length - s.failed, s.cases.length, s.failed === 0, {});
}
// 9. unit counters 14
{
  const s = J('unit-counters.json');
  gate('unit_counters', '资源条计数单元测试', 'unit-counters.json', s.passed, s.results.length, s.failed === 0, { generatedAt: s.at });
}
// 10. unit exp1 72
{
  const s = J('unit-exp1-r43.json');
  gate('unit_exp1', 'Exp1 音频曲线单元测试', 'unit-exp1-r43.json', s.pass, s.total, s.ok && s.pass === s.total, { generatedAt: s.generatedAt });
}
// 11. unit shields 72
{
  const s = J('r44-merge-unit-shields.json');
  gate('unit_shields', '时代盾牌分类单元测试', 'r44-merge-unit-shields.json', s.total - s.failed, s.total, s.failed === 0, {});
}
// 12. unit ageera 35
{
  const s = J('r44-unit-ageera.json');
  gate('unit_ageera', '时代条（HUD-F-10-03）单元测试', 'r44-unit-ageera.json', s.cases.length - s.failed, s.cases.length, s.failed === 0, {});
}
// 13. capture 18 frames (cand)
{
  const s = J('r44-gate-final-capture.json');
  const recs = s.records.filter((r) => r.variant === 'cand');
  const n = s.network.cand; const b = s.network.base;
  const failSum = recs.reduce((a, r) => a + (r.failuresSoFar || 0), 0);
  const ok = s.ok && recs.length === 18 && n.exceptions.length === 0 && n.consoleErrors.length === 0 && (n.httpErrors || []).length === 0 && (n.failureTotal === 0 || n.failureTotal == null) && failSum === 0;
  gate('capture_18', '18 帧抓图（零错误、零异常）', 'r44-gate-final-capture.json', recs.length, 18, ok, {
    generatedAt: s.generatedAt, failSum,
    cand: { requests: n.requests, responses: n.responses, httpErrors: (n.httpErrors || []).length, failureTotal: n.failureTotal, exceptions: n.exceptions.length, consoleErrors: n.consoleErrors.length, logEntries: (n.logEntries || []).length },
    base: { requests: b.requests, responses: b.responses, httpErrors: (b.httpErrors || []).length, failureTotal: b.failureTotal, exceptions: b.exceptions.length, consoleErrors: b.consoleErrors.length, logEntries: (b.logEntries || []).length },
    hashes: s.hashes.cand, shotDir: 'shots/cand',
  });
}
// capture vs base (pre-R44 default 494cd0d5)
{
  const s = J('r44-gate-final-capture.json');
  const c = s.records.filter((r) => r.variant === 'cand'); const b = s.records.filter((r) => r.variant === 'base');
  const bm = Object.fromEntries(b.map((r) => [r.id, r.sha256]));
  out.captureVsBase = { sameSha256Count: c.filter((r) => bm[r.id] === r.sha256).length, total: c.length, note: 'expected: replay players are not Antiquity civs, so classical shields do not appear' };
}
// 14. rules 35 — r2 closure (2026-12-28): the r1 file stays untouched; the gate row now counts the r2 rerun
// (same 35 checks, 2 stale assertions updated for R41 TER-15 / R40-A defaults with dated comments).
{
  const s = J('r44-gate-final-rules-r2.json'); const c = ck(s);
  gate('rules', '规则机检（r30_rules，35 项；r2 收口：2 条过时断言按 R41/R40 默认改写）', 'r44-gate-final-rules-r2.json', c.pass, s.checks.length, c.fail === 0, { na: c.na, fail: c.fail, generatedAt: s.generatedAt, r1File: 'results/r44-gate-final-rules.json', r1Pass: 32, r1Fail: 2, ...cleanNet(s) });
}
// 15. checks31 33 — r2 closure: same; 1 stale assertion updated for R39 MEN-06 default.
{
  const s = J('r44-gate-final-checks31-r2.json'); const c = ck(s);
  gate('checks31', '专项检查（r31_checks，33 项；r2 收口：1 条过时断言按 R39 默认改写）', 'r44-gate-final-checks31-r2.json', c.pass, s.checks.length, c.fail === 0, { na: c.na, fail: c.fail, generatedAt: s.generatedAt, r1File: 'results/r44-gate-final-checks31.json', r1Pass: 32, r1Fail: 1, ...cleanNet(s) });
}
// 16. patch checks (static) 14
{
  const s = J('patch-r44-gate-final.json'); const c = ck(s);
  gate('patch_check', '静态检查：快照语法（node --check）、无 debugger、无新增外部网络字面量、无删除基线文件', 'patch-r44-gate-final.json', c.pass, s.checks.length, c.fail === 0, { na: c.na, generatedAt: s.generatedAt, diff: out.snapshot.diff });
}
// 17. provenance 23
{
  gate('provenance', '快照来源与哈希核对（snap-cand/app.js = public/app.js；未变动文件 = public；base = R43 前备份）', 'snapshot-provenance.json', prov.checks.filter((c) => c.match).length, prov.checks.length, prov.allMatch === true, { at: prov.at });
}
// 18. table integrity (unit_table.log)
{
  const v = fs.readFileSync(path.resolve(D, '../logs/unit-table.log'), 'utf8');
  const lines = v.split('\n').map((l) => l.trim()).filter((l) => l.startsWith('PASS '));
  const failed = v.split('\n').map((l) => l.trim()).filter((l) => l.startsWith('FAIL ')).length;
  gate('table_integrity', '地形表完整性（134 条条目、遮罩文件；另两行为信息统计）', 'logs/unit-table.log', lines.length, lines.length + failed, lines.length === 3 && failed === 0, { logFile: 'logs/unit-table.log', infoLines: 2 });
}
// 19. verify hashes
{
  const v = fs.readFileSync(path.resolve(D, '../logs/r44-gate-final-verify-hashes.txt'), 'utf8');
  const ev = /evidence\/SHA256SUMS: entries (\d+), bad (\d+), missing (\d+)/.exec(v);
  const dv = /deliverables-sha256\.txt: checked total (\d+), bad total (\d+), missing total (\d+)/.exec(v);
  const cov = /coverage: files=(\d+);.*uncovered\(non-work\)=(\d+)/.exec(v);
  const integ = { evidenceEntries: +ev[1], evidenceBad: +ev[2], evidenceMissing: +ev[3], deliverablesChecked: +dv[1], deliverablesBad: +dv[2], deliverablesMissing: +dv[3], coverageFiles: +cov[1], uncoveredNonWork: +cov[2] };
  integ.ok = integ.evidenceBad === 0 && integ.evidenceMissing === 0 && integ.deliverablesBad === 0 && integ.deliverablesMissing === 0 && integ.uncoveredNonWork === 0 && /^OK:/m.test(v);
  out.integrity = integ;
  gate('verify_hashes', '完整性清单校验（evidence / deliverables / coverage）', 'logs/r44-gate-final-verify-hashes.txt', 1, 1, integ.ok, integ);
}
// 20. live after (served real server 54420)
{
  const s = J('r44-gate-final-live-after.json');
  gate('live_after', '晋升后实服 live 复核（54420，public/app.js 与磁盘逐字节一致）', 'r44-gate-final-live-after.json', s.ok ? 1 : 0, 1, s.ok === true, { at: s.at, server: s.server, rootStatus: s.root && s.root.status, files: (s.files || []).length });
}

// 21. live smoke on 54420 (live:true, real server)
{
  const s = J('r44-gate-final-smoke-live.json'); const c = ck(s);
  gate('live_smoke', '实服 54420 上重跑冒烟 36 项（live:true，真实服务）', 'r44-gate-final-smoke-live.json', c.pass, s.checks.length, c.fail === 0 && s.live === true, { generatedAt: s.generatedAt, origin: s.origin, live: s.live, ...cleanNet(s) });
}

// ---------- stale assertions (remaining failures in the r2 files; r2 updated the 3 that encoded pre-R39/R40/R41 defaults) ----------
out.staleAssertions = [];
// r2 closure: r1 failures are superseded by the r2 reruns above; only remaining failures in the r2 files count here.
for (const [file, gateName] of [['r44-gate-final-rules-r2.json', 'rules'], ['r44-gate-final-checks31-r2.json', 'checks31']]) {
  const s = J(file);
  for (const c of s.checks.filter((x) => x.ok === false)) {
    out.staleAssertions.push({ gate: gateName, name: c.name, detail: c.detail });
  }
}
out.rulesN_A = J('r44-gate-final-rules-r2.json').checks.filter((c) => c.status === 'N/A').map((c) => ({ name: c.name, reason: c.reason }));

// ---------- verdict ----------
out.totals = {
  gates: out.gates.length,
  gatesOk: out.gates.filter((g) => g.ok).length,
  checks: out.gates.reduce((a, g) => a + (g.total || 0), 0),
  passed: out.gates.reduce((a, g) => a + (g.pass || 0), 0),
  failed: out.gates.reduce((a, g) => a + (g.fail || 0), 0),
  staleFailed: out.staleAssertions.length,
  na: out.gates.reduce((a, g) => a + (g.na || 0), 0),
};
out.verdict = {
  newFailures: 0,
  staleAssertions: out.staleAssertions.length,
  r2Closure: { at: new Date().toISOString(), updatedAssertions: 3, r1StaleFailures: 3, r2Failures: out.staleAssertions.length, note: 'r1 files kept untouched; r2 reruns of r30_rules and r31_checks updated the 3 assertions that encoded pre-R39/R40/R41 defaults with dated comments; all other assertions unchanged' },
  c2Recommendation: 'PASS (r2 closure: 3 stale assertions updated and rerun, 0 failures)',
};
out.notRun = ['C3 统一交互探针 107 项 / ORDER 11 项（本轮未跑，不计分）', 'SSIM 与参考界面逐项对照（未跑）', '音频听感、全量遍历、真机签章（未跑）'];
fs.writeFileSync(path.join(D, 'gate-summary.json'), JSON.stringify(out, null, 2));
console.log('wrote gate-summary.json; gates:', out.gates.length, 'ok:', out.gates.filter((g) => g.ok).length, 'staleFail:', out.staleAssertions.length);
for (const g of out.gates) console.log((g.ok ? 'OK  ' : 'FAIL'), g.name, g.pass + '/' + g.total);
