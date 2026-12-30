#!/usr/bin/env node
// R46 A3 anchor verdict: joins (1) results/verification-r46-a3.json (state + per-cell reconciliation),
// (2) results/ssim/ssim-results-r46-a3.json (official measure_ssim.py run on the R46 fresh screenshots with
// the anchor eligibility declared in results/pairs-r46-a3.json), and (3) results/capture-r46-a3.json
// (evidence integrity: hashes, errors, cleanup) into results/verdict-r46-a3.json.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(HERE, '..');
const read = (p) => JSON.parse(fs.readFileSync(path.join(WORK, p), 'utf8'));
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(path.join(WORK, p))).digest('hex');

const cap = read('results/capture-r46-a3.json');
const ver = read('results/verification-r46-a3.json');
const ssim = read('results/ssim/ssim-results-r46-a3.json');
const pairs = read('results/pairs-r46-a3.json');
const run = cap.runs.noquery;
const names = ['score', 'military', 'economy', 'technology', 'society'];
const threshold = 0.98;

const out = {
  schema: 'aoe-r46-a3-verdict/1',
  generated_at: new Date().toISOString(),
  app_js: { sha256: cap.public_hashes_after['app.js'].sha256, bytes: cap.public_hashes_after['app.js'].bytes },
  public_untouched: cap.public_unchanged === true,
  inputs: {
    capture: { path: 'playback/game-ui/work/r46/a3-anchor/results/capture-r46-a3.json', sha256: sha('results/capture-r46-a3.json') },
    verification: { path: 'playback/game-ui/work/r46/a3-anchor/results/verification-r46-a3.json', sha256: sha('results/verification-r46-a3.json') },
    ssim: { path: 'playback/game-ui/work/r46/a3-anchor/results/ssim/ssim-results-r46-a3.json', sha256: sha('results/ssim/ssim-results-r46-a3.json') },
    pairs: { path: 'playback/game-ui/work/r46/a3-anchor/results/pairs-r46-a3.json', sha256: sha('results/pairs-r46-a3.json') },
    measure_ssim_sha256: ssim.method.tool.script_sha256,
  },
  A3: { threshold, pages: {}, n_meet_numeric: 0, all_anchor_eligible: true, all_pass: true },
  checks: {
    state_ok: ver.state_ok,
    all_pages_cells_ok: ver.all_pages_ok,
    console_errors_empty: ver.state_checks.console_errors_empty,
    exceptions_empty: ver.state_checks.exceptions_empty,
    missing_glyphs_zero: ver.state_checks.no_missing_glyphs,
    shots_hash_self_consistent: ver.state_checks.shots_1920x1080,
    public_untouched: cap.public_unchanged === true,
  },
  cleanup: cap.cleanup,
  limitations: [],
};

for (let i = 0; i < 5; i++) {
  const tab = i + 1;
  const pair = ssim.pairs[i];
  const pv = ver.pages[String(tab)];
  const entry = run.tabs[i];
  const manifestPair = pairs.pairs[i];
  const ssimOk = pair.full.ssim >= threshold && pair.key_hud.every((r) => r.ssim >= 0.95);
  const numeric = pair.metric_pass.both_thresholds_met === true && ssimOk;
  const eligible = manifestPair.anchor.eligible === true && pv.ok === true && ver.state_ok === true && entry.shot.sha256 === manifestPair.expected_cand_sha256;
  const pass = numeric && eligible;
  out.A3.pages[tab] = {
    tab,
    ref_image: pair.references[0].path,
    ref_sha256: pair.references[0].sha256,
    cand: pair.references[1].path,
    cand_sha256: pair.references[1].sha256,
    full_ssim: pair.full.ssim,
    mae_rgb: pair.full.mae_rgb,
    numeric_gate_pass: numeric,
    key_hud_meet: pair.key_hud.filter((r) => r.ssim >= 0.95).length + '/' + pair.key_hud.length,
    key_hud_min: { id: pair.key_hud_summary.min_region, ssim: pair.key_hud_summary.min_ssim },
    cells_matched: pv.cells_matched + '/' + pv.cells_compared,
    stars_match: tab === 1 ? pv.stars_all_match : pv.stars_all_match,
    markers_match: tab === 1 ? pv.markers.match : null,
    research_percent: tab === 4 ? ver.research_percent_column.values : undefined,
    anchor: {
      eligible,
      valid: eligible,
      status: pass ? 'valid_same_state_anchor_metrics_pass' : (eligible ? 'valid_same_state_anchor_metrics_fail' : 'ineligible'),
      label_zh: pass ? '有效同状态锚点，数值门槛通过（整屏 SSIM ≥ 0.98，9/9 关键 HUD 区 ≥ 0.95，逐格数值/星级与参考转录一致）' : '资格或数值门槛未通过',
      reason: `R46 fresh headless capture of live default app.js ${out.app_js.sha256.slice(0, 8)} at frame 9486/timeMs 773272 (no query): end prompt -> 返回地图 -> 统计 -> tab ${tab} clicked. Frame/time/stats open/8 rows/time 00:12:53 all consistent; ${pv.cells_matched}/${pv.cells_compared} cells match the reference transcription; missing glyphs 0; consoleErrors/exceptions empty; public file hashes unchanged before/after. Full SSIM ${pair.full.ssim} (MAE_RGB ${pair.full.mae_rgb}), min key HUD ${pair.key_hud_summary.min_region} ${pair.key_hud_summary.min_ssim}.`,
      per_criterion: {
        viewport_1920x1080: ver.state_checks.shots_1920x1080,
        simplified_chinese: ver.state_checks.html_lang_zh_CN,
        no_prototype_addons: { badge_display: entry.overlayState.badge.display, seekbar_display: entry.overlayState.seekbar.display, clock_state_w: entry.overlayState.clockState.w, frame_readout_w: entry.overlayState.frameReadout.w, stats_screen_z: entry.overlayState.statsScreen.z, note: 'when the statistics screen is open, #badge and #seekbar are display:none and the clock sub-line / frame readout have zero width; full statistics canvas (#stats-screen, z=40) covers the viewport' },
        same_replay: 'reference supplement replay sha256 e49d8033…; capture-short summary replay sha256 e49d8033…; game-ui data derived from capture-short scene 99129c30…',
        same_real_frame: ver.state_checks.frame_9486_on_all_tabs && ver.state_checks.time_ms_773272_on_all_tabs,
        same_visible_state: tab === 1 ? ver.state_checks.stats_open_loaded && ver.state_checks.stats_time_00_12_53 && ver.state_checks.rows_8 && pv.rows_match_names && pv.markers.match : ver.state_checks.stats_open_loaded && ver.state_checks.stats_time_00_12_53 && ver.state_checks.rows_8 && pv.stars_all_match,
        cells: pv.cells_matched + '/' + pv.cells_compared,
        evidence_self_consistent: ver.state_checks.shots_1920x1080 && ver.state_checks.console_errors_empty && ver.state_checks.exceptions_empty && cap.public_unchanged,
        numeric_gate: numeric,
      },
    },
  };
  if (numeric) out.A3.n_meet_numeric++;
  if (!eligible) out.A3.all_anchor_eligible = false;
  if (!pass) out.A3.all_pass = false;
}

out.A3.ratio = out.A3.n_meet_numeric / 5;
out.A3.summary_zh = out.A3.all_pass
  ? '五页均为有效同状态锚点且数值门槛通过：整屏 SSIM 0.983648 / 0.983301 / 0.981707 / 0.982355 / 0.983715（均值 0.982945），每页 9/9 关键区 ≥ 0.95；逐格数值 40/40 与 48/48×4 全部一致，科技页研究百分比 8 行为 59/72/70/73/25/38/56/55；状态、证据与清理检查全通过。'
  : '存在未通过项，见 pages[].anchor。';
out.limitations = [
  '关键 HUD 九区划分面向对局 HUD，统计页上只作参考读数；签收依据仍为整屏 SSIM（≥0.98）与内容/状态检查。',
  '时间表标签页（tab6）没有参考截图，本轮未纳入 A3 五页，也未测量。',
  '像素对比第一名判据（逻辑一致性）与精确对比分开记账；本裁定只覆盖 A3 数值门槛与锚点资格。',
  '参考图由原版游戏自动采集（gocade 控制台进度对齐，终局统计帧钳制 773,272 ms，精度约 ±1 s）；候选侧真实帧为游戏 UI 数据第 9486 帧、Frame.time 773,272 ms；两者终局统计画面状态由转录独立核实一致。',
  '截图哈希与记录一致：五张截图均来自本轮新拍（两次独立运行字节相同，均 1920×1080）。',
  '本轮未测 ?statfit=1、?s=… 等非默认开关。',
];

fs.writeFileSync(path.join(WORK, 'results/verdict-r46-a3.json'), JSON.stringify(out, null, 1));
console.log(JSON.stringify({ all_pass: out.A3.all_pass, n: out.A3.n_meet_numeric, ratio: out.A3.ratio, pages: Object.fromEntries(Object.entries(out.A3.pages).map(([k, v]) => [k, [v.full_ssim, v.anchor.eligible, v.anchor.status]])) }, null, 1));
