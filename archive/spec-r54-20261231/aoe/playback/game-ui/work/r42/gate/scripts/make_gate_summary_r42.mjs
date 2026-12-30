// r42-gate: assemble results/gate-summary.json from per-gate result files (no recomputation of pass counts).
import fs from 'node:fs'; import path from 'node:path';
const D = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', 'results');
const j = (f) => JSON.parse(fs.readFileSync(path.join(D, f), 'utf8'));
const out = { schema: 'aoe-r42-gate-summary/1', generatedAt: new Date().toISOString(), target: 'playback/game-ui/public (R41 promoted default d5f8f71f)' };
const live = j('live-hashes.json');
out.liveHashes = { at: live.at, ok: live.ok, files: live.files };
out.gates = [];
const add = (name, req, file, pass, total, ok, extra = {}) => out.gates.push({ name, required: req, resultFile: 'results/' + file, pass, total, ok: !!ok, ...extra });
let s = j('r42-smoke-default.json');
add('r39_smoke', '36 项真鼠标/真键盘冒烟', 'r42-smoke-default.json', s.checks.filter(c => c.ok).length, s.checks.length, s.ok, { consoleErrors: (s.consoleErrors || []).length, exceptions: (s.exceptions || []).length, httpErrors: (s.httpErrors || []).length, generatedAt: s.generatedAt });
s = j('r42-ctl-default.json');
add('r40_ctl_probe', 'R40 交互探针', 'r42-ctl-default.json', s.checks.filter(c => c.ok).length, s.checks.length, s.ok, { consoleErrors: (s.consoleErrors || []).length, exceptions: (s.exceptions || []).length, httpErrors: (s.httpErrors || []).length, generatedAt: s.generatedAt });
s = j('r42-av-default.json');
add('r40_av_smoke', '音频浏览器冒烟', 'r42-av-default.json', s.checks.filter(c => c.ok).length, s.checks.length, s.ok, { consoleErrors: (s.consoleErrors || []).length, exceptions: (s.exceptions || []).length, httpErrors: (s.httpErrors || []).length, generatedAt: s.generatedAt });
s = j('r42-flags-default.json');
add('r40_flags', '开关/回退矩阵', 'r42-flags-default.json', s.checks.filter(c => c.ok).length, s.checks.length, s.ok, { consoleErrors: (s.consoleErrors || []).length, exceptions: (s.exceptions || []).length, httpErrors: (s.httpErrors || []).length, generatedAt: s.generatedAt });
s = j('r42-hudfaces-default.json');
add('r41_hudfaces', '界面人脸/原文字符串探针', 'r42-hudfaces-default.json', s.checks.filter(c => c.ok).length, s.checks.length, s.ok, { consoleErrors: (s.consoleErrors || []).length, exceptions: (s.exceptions || []).length, httpErrors: (s.httpErrors || []).length, generatedAt: s.generatedAt });
s = j('r42-terlayer-default.json');
add('r41_terlayer', '?terlayer 开关探针', 'r42-terlayer-default.json', s.checks.filter(c => c.ok).length, s.checks.length, s.ok, { consoleErrors: (s.consoleErrors || []).length, exceptions: (s.exceptions || []).length, httpErrors: (s.httpErrors || []).length, generatedAt: s.generatedAt });
s = j('unit.json');
add('unit_audio', '音频单元测试', 'unit.json', s.pass, s.total, s.ok, { generatedAt: s.generatedAt });
s = j('unit-report.json');
add('unit_agebar', '时代条单元测试', 'unit-report.json', s.cases.filter(c => c.ok).length, s.cases.length, s.failed === 0, {});
s = j('unit-counters.json');
add('unit_counters', '资源条单元测试', 'unit-counters.json', s.passed, s.checks, s.failed === 0, { generatedAt: s.at });
{
  s = j('r42-capture-default.json');
  const net = s.network.cand; const recs = s.records;
  add('capture_18', '18 帧抓图（零错误、零异常）', 'r42-capture-default.json', recs.length, 18, s.ok && recs.length === 18 && net.exceptions.length === 0 && net.consoleErrors.length === 0 && net.httpErrors.length === 0 && net.failureTotal === 0,
    { requests: net.requests, responses: net.responses, httpErrors: net.httpErrors.length, failureTotal: net.failureTotal, exceptions: net.exceptions.length, consoleErrors: net.consoleErrors.length, logErrors: (net.logEntries || []).length,
      shotDir: 'shots/cand', hashes: s.hashes.cand, servedAppMatchesDisk: s.hashes.cand.servedAppMatchesDisk, generatedAt: s.generatedAt, finishedAt: s.finishedAt });
  const mfile = path.resolve(D, '../../../r41/merge/results/r41-merge-capture.json');
  if (fs.existsSync(mfile)) {
    const m = JSON.parse(fs.readFileSync(mfile, 'utf8')); const mc = Object.fromEntries(m.records.filter(r => r.variant === 'cand').map(r => [r.id, r.sha256]));
    out.captureVsR41Merge = { sameSha256Count: recs.filter(r => mc[r.id] === r.sha256).length, total: recs.length, differs: recs.filter(r => mc[r.id] !== r.sha256).map(r => r.id) };
  }
}
{
  const v = fs.readFileSync(path.resolve(D, '../logs/verify-hashes.txt'), 'utf8');
  const ev = /evidence\/SHA256SUMS: entries (\d+), bad (\d+), missing (\d+)/.exec(v);
  const dv = /deliverables-sha256\.txt: checked total (\d+), bad total (\d+), missing total (\d+)/.exec(v);
  const cov = /coverage: files=(\d+);.*uncovered\(non-work\)=(\d+)/.exec(v);
  out.integrity = { evidenceEntries: +ev[1], evidenceBad: +ev[2], evidenceMissing: +ev[3], deliverablesChecked: +dv[1], deliverablesBad: +dv[2], deliverablesMissing: +dv[3], coverageFiles: +cov[1], uncovered: +cov[2], ok: /^OK:/m.test(v) };
  out.gates.push({ name: 'verify_hashes', required: '完整性清单校验', resultFile: 'logs/verify-hashes.txt', ok: out.integrity.ok, ...out.integrity });
}
const bfile = path.join(D, 'bench-ab-summary.json');
if (fs.existsSync(bfile)) {
  const b = j('bench-ab-summary.json');
  out.bench = { method: 'interleaved A/B, one headless Chrome at a time, --mode headless --play-ms 45000 --sample-ms 0 --snap <snap>, 4 pairs, new = public d5f8f71f snapshot, base = pre-R41 default dc5121da snapshot', required: '交错 2 轮 × 30 s 以上（本轮 4 个配对 × 45 s）', new: b.new, base: b.base, pairs: b.pairs, paired: b.paired, rows: b.rows };
}
out.notRun = ['C3 统一交互探针 107 项 / ORDER 11 项（未测，NOT_RUN 记 0）', 'rules 规则机检（未测）', 'SSIM 与参考 UI 对照（NOT_RUN）', '18 帧像素对照（本轮只比 sha256 与 R41 merge 候选一致性，不做参考图像素评分）'];
fs.writeFileSync(path.join(D, 'gate-summary.json'), JSON.stringify(out, null, 2));
console.log('wrote gate-summary.json; gates:', out.gates.length, 'all ok:', out.gates.every(g => g.ok));
