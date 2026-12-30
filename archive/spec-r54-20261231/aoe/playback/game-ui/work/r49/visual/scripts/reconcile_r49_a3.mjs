#!/usr/bin/env node
// R46 A3 anchor reconciliation: compares the fresh R46 capture (results/capture-r49-a3.json) cell by
// cell against the REFERENCE TRANSCRIPTION stored in verification/pixel-baseline (produced at run29
// time from the reference screenshots S04/S05/S06/S07/S09):
//   - stats-score-audit.json  -> data_check.rows (40 values), markers (crown/mvp/stars), team
//   - stats-tabs-audit.json   -> data_evidence.four_pages.{military,economy,technology,society}
//                                column_evidence[].reference_values + reference_stars_manual_indices_zero_based
// plus state checks (1920x1080 zh-CN, frame 9486, timeMs 773272, stats open, 8 rows, time 00:12:53,
// consoleErrors/exceptions empty, shot hashes, public unchanged, replay provenance).
// Read-only on verification files. Outputs results/verification-r49-a3.json and results/verdict-r49-a3.json.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(HERE, '..');
const ROOT = path.resolve(WORK, '../../../../..');
const PB = path.join(ROOT, 'verification/pixel-baseline');
const sha256File = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const rel = (p) => path.relative(ROOT, p);

const cap = JSON.parse(fs.readFileSync(path.join(WORK, 'results/capture-r49-a3.json'), 'utf8'));
const scoreAudit = JSON.parse(fs.readFileSync(path.join(PB, 'stats-score-audit.json'), 'utf8'));
const tabsAudit = JSON.parse(fs.readFileSync(path.join(PB, 'stats-tabs-audit.json'), 'utf8'));
const run = cap.runs.noquery;
const problems = [];
const note = (msg) => { issues.push(msg); };
const issues = [];

const out = {
  schema: 'aoe-r49-a3-verification/1',
  generated_at: new Date().toISOString(),
  inputs: {
    capture: { path: rel(path.join(WORK, 'results/capture-r49-a3.json')), sha256: sha256File(path.join(WORK, 'results/capture-r49-a3.json')) },
    reference_transcription_score: { path: rel(path.join(PB, 'stats-score-audit.json')), sha256: sha256File(path.join(PB, 'stats-score-audit.json')) },
    reference_transcription_tabs: { path: rel(path.join(PB, 'stats-tabs-audit.json')), sha256: sha256File(path.join(PB, 'stats-tabs-audit.json')) },
  },
  state_checks: {},
  pages: {},
  issues: [],
};

// ---- state checks ----
const S = out.state_checks;
S.viewport = { expected: [1920, 1080], capture: cap.viewport, dpr: cap.dpr };
S.shots_1920x1080 = run.tabs.every((t) => t.shot.width === 1920 && t.shot.height === 1080 && t.shot.bytes === fs.statSync(path.join(WORK, 'shots', t.shot.file)).size && t.shot.sha256 === sha256File(path.join(WORK, 'shots', t.shot.file)));
S.html_lang_zh_CN = await (async () => { const h = fs.readFileSync(path.join(ROOT, 'playback/game-ui/public/index.html'), 'utf8'); return /<html[^>]*lang="zh-CN"/.test(h); })();
S.url_has_no_query_switches = run.url === cap.origin + '/' && !/[?&]/.test(run.url);
S.frame_9486_on_all_tabs = run.tabs.every((t) => t.state.frame === 9486 && t.domState.frame === 9486);
S.time_ms_773272_on_all_tabs = run.tabs.every((t) => t.state.timeMs === 773272);
S.frame_count_9487 = run.tabs.every((t) => t.state.frameCount === 9487) && run.state_at_final_frame.frameCount === 9487;
S.stats_open_loaded = run.tabs.every((t) => t.stats.open && t.stats.loaded && !t.stats.loading && t.stats.error == null && t.stats.error === null);
S.stats_tab_matches = run.tabs.every((t, i) => t.tab === i + 1 && t.stats.tab === i + 1 && t.domState.statsTab === i + 1 && t.stats.tabs?.[i] === ['得分', '军事', '经济', '科技', '社会'][i]);
S.stats_time_00_12_53 = run.tabs.every((t) => t.stats.time === '00:12:53');
S.rows_8 = run.tabs.every((t) => t.stats.rows.length === 8);
S.end_prompt_open_before_stats = run.end_open_at_final.open === true && run.end_open_at_final.drawn === true && run.end_open_at_final.frame === 9486;
S.console_errors_empty = run.consoleErrors.length === 0;
S.exceptions_empty = run.exceptions.length === 0;
S.http_errors_empty = run.httpErrors.length === 0;
S.network_failed_empty = run.networkFailed.length === 0;
S.no_missing_glyphs = run.tabs.every((t) => t.missingGlyphs.length === 0);
S.public_unchanged_during_capture = cap.public_unchanged === true && JSON.stringify(cap.public_hashes_before) === JSON.stringify(cap.public_hashes_after);
S.app_js_sha256 = cap.public_hashes_after['app.js'].sha256;
S.app_js_bytes = cap.public_hashes_after['app.js'].bytes;
// mode/trigger trace: page opened with no query, seekFrame(9486), end prompt closed via #end-return, #btnStats clicked, then tabs 2..5 clicked
S.path_noquery_final_tabs = run.tabs[0].trigger === 'opened-by-btnStats' && run.tabs.slice(1).every((t) => t.trigger === 'click:tab' + t.tab);
S.final_renders_painted = run.tabs.map((t) => ({ tab: t.tab, paintCalls: t.paintCalls, distinctPaintedTexts: t.paintedTexts.length, missing: t.missingGlyphs.length }));
S.provenance_chain = {
  reference_replay_sha256: 'e49d8033efee7281f750d3055e3c2c03f648d7a81a27861e74ce106dbe3e4b79',
  capture_short_summary_replay_sha256: (() => { try { return JSON.parse(fs.readFileSync(path.join(ROOT, 'capture-short/short-extra-fast.summary.json'), 'utf8')).replay.sha256; } catch (e) { return null; } })(),
  game_ui_meta_data_source: (() => { try { const m = JSON.parse(fs.readFileSync(path.join(ROOT, 'playback/game-ui/data/meta.json'), 'utf8')); return { frames: m.counts.frames, firstMs: m.counts.firstMs, lastMs: m.counts.lastMs, scene: m.sources.scene, sceneSha256: m.sources.sceneSha256 }; } catch (e) { return null; } })(),
  note: 'reference supplement and capture-short (from which game-ui data is derived) record the same replay sha256. Reference supplement alignment states final statistics shots clamped to 773,272 ms; game-ui frame 9486 -> timeMs 773272.',
};
const hs = cap.public_hashes_after;
const STATE_REQUIRED_TRUE = ['shots_1920x1080', 'html_lang_zh_CN', 'url_has_no_query_switches', 'frame_9486_on_all_tabs', 'time_ms_773272_on_all_tabs', 'frame_count_9487', 'stats_open_loaded', 'stats_tab_matches', 'stats_time_00_12_53', 'rows_8', 'end_prompt_open_before_stats', 'console_errors_empty', 'exceptions_empty', 'http_errors_empty', 'network_failed_empty', 'no_missing_glyphs', 'public_unchanged_during_capture', 'path_noquery_final_tabs'];
for (const k of STATE_REQUIRED_TRUE) if (S[k] !== true) issues.push('state check failed: ' + k);
if (S.app_js_sha256 !== '0710984e9dce0c5703478eaa67e9f3f78a562e2023ad2b6fee8c08f759fb0b0e' || S.app_js_bytes !== 424551) issues.push('app.js is not the R44 final default 0710984e (424551 B)');
if (S.provenance_chain.capture_short_summary_replay_sha256 !== S.provenance_chain.reference_replay_sha256) issues.push('replay provenance mismatch');

// header label variants: reference transcription headers (as displayed, wrapped lines collapsed)
const norm = (s) => String(s ?? '').replace(/\s+/g, '');
const normStarIdx = (arr) => arr.map((x) => (Number.isInteger(x) ? x : -1)).filter((x) => x >= 0).sort((a, b) => a - b).join(',');
const starIdx = (arr) => arr.map((v, i) => (v ? i : -1)).filter((i) => i >= 0).join(',');

// ---- Tab 1 score (reference transcription stats-score-audit.json data_check) ----
{
  const t = run.tabs[0];
  const rows = t.stats.rows; // {k,name,team,crown,mvp,stars[m,e,t,s,total],military,..}
  const ref = scoreAudit.data_check;
  const page = { tab: 1, name: 'score', ref_image: 'playback/reference/supplement/game/04-final-stats-score.png', cells_compared: 0, cells_matched: 0, mismatches: [], markers: {}, stars: {}, team: {} };
  for (const r of rows) {
    const rr = ref.rows[String(r.k)];
    const vals = [r.military, r.economy, r.technology, r.society, r.total];
    const refv = rr.values_m_e_t_s_total;
    for (let c = 0; c < 5; c++) { page.cells_compared++; if (vals[c] === refv[c]) page.cells_matched++; else page.mismatches.push({ row: r.k, col: ['military', 'economy', 'technology', 'society', 'total'][c], cand: vals[c], ref: refv[c] }); }
    if (r.name !== rr.name) page.mismatches.push({ row: r.k, col: 'name', cand: r.name, ref: rr.name });
    const refStars = ref.markers.stars_by_k[String(r.k)];
    const candStars = r.stars;
    page.stars[r.k] = { cand: candStars, ref: refStars, match: JSON.stringify(candStars) === JSON.stringify(refStars) };
    if (!page.stars[r.k].match) page.mismatches.push({ row: r.k, col: 'stars', cand: candStars, ref: refStars });
  }
  page.crowns = { cand: rows.filter((r) => r.crown).map((r) => r.k), ref: ref.markers.crowns };
  page.mvps = { cand: rows.filter((r) => r.mvp).map((r) => r.k), ref: ref.markers.mvp };
  page.team = { cand: rows.map((r) => r.team), ref: ref.team.reference };
  page.crowns_match = JSON.stringify(page.crowns.cand) === JSON.stringify(page.crowns.ref);
  page.mvps_match = JSON.stringify(page.mvps.cand) === JSON.stringify(page.mvps.ref);
  page.team_match = JSON.stringify(page.team.cand) === JSON.stringify(page.team.ref);
  page.stars_all_match = Object.values(page.stars).every((s) => s.match);
  page.markers.match = page.crowns_match && page.mvps_match && page.team_match && page.stars_all_match;
  page.rows_match_names = rows.every((r) => r.name === ref.rows[String(r.k)].name);
  page.ok = page.cells_compared === 40 && page.cells_matched === 40 && page.markers.match && page.rows_match_names;
  page.headers = t.stats.headers;
  // painted-text check: every numeric value + '00:12:53' actually went through UIFonts.draw
  const painted = new Set(Object.keys(t.paintedTextCounts));
  const need = new Set(['00:12:53']);
  for (const r of rows) for (const k of ['military', 'economy', 'technology', 'society', 'total']) need.add(String(r[k]));
  page.painted_values_all_present = [...need].every((x) => painted.has(x));
  page.painted_missing = [...need].filter((x) => !painted.has(x));
  if (!page.ok) issues.push('score page reconciliation failed');
  out.pages[1] = page;
}

// ---- Tabs 2..5 ----
const tabMeta = {
  2: { key: 'military', ref: 'playback/reference/supplement/game/05-final-stats-military.png' },
  3: { key: 'economy', ref: 'playback/reference/supplement/game/06-final-stats-economy.png' },
  4: { key: 'technology', ref: 'playback/reference/supplement/game/07-final-stats-technology.png' },
  5: { key: 'society', ref: 'playback/reference/supplement/game/09-final-stats-timeline.png' },
};
tabMeta[5].ref = 'playback/reference/supplement/game/09-final-stats-timeline.png';
for (const tab of [2, 3, 4, 5]) {
  const t = run.tabs[tab - 1];
  const meta = tabMeta[tab];
  const refp = tabsAudit.data_evidence.four_pages[meta.key];
  const d = t.stats.detail;
  const page = { tab, name: meta.key, ref_image: meta.ref, headers: { cand: d.headers, ref: refp.headers, match: JSON.stringify(d.headers.map(norm)) === JSON.stringify(refp.headers.map(norm)) }, cells_compared: 0, cells_matched: 0, mismatches: [], stars_all_match: true, clipped_handling: [], ok: false };
  const ncol = refp.column_evidence.length;
  for (let c = 0; c < ncol; c++) {
    const col = refp.column_evidence[c];
    const clipFor = (r) => (refp.reference_clipped_cells || []).find((x) => x.row === r + 1 && x.column === c + 1);
    for (let r = 0; r < 8; r++) {
      const refRaw = col.reference_values[r];
      const cl = clipFor(r);
      let refv = refRaw;
      if (cl) {
        // reference screenshot shows a clipped cell; the stored full transcription is the reference value
        refv = (cl.reference_hidden_full != null) ? cl.reference_hidden_full : cl.reference_visible;
        if (refRaw !== refv) page.clipped_handling.push({ row: r + 1, col: c + 1, ref_full: refv, ref_transcription: refRaw, used: refv });
      }
      const cand = d.rows[r].cells[c];
      page.cells_compared++;
      // transcription uses null for an empty/no-value cell; the page draws such cells as a dash
      const refNorm = refv === null || refv === undefined ? '-' : norm(refv);
      if (norm(cand) === refNorm) page.cells_matched++;
      else page.mismatches.push({ row: r + 1, col: c + 1, label: col.label, cand, ref: refv });
    }
  }
  for (let r = 0; r < 8; r++) {
    const refStars = refp.reference_stars_manual_indices_zero_based[r] || [];
    const candIdx = d.rows[r].stars.map((v, i) => (v ? i : -1)).filter((i) => i >= 0);
    if (JSON.stringify(candIdx) !== JSON.stringify(refStars)) { page.stars_all_match = false; page.stars_mismatch = page.stars_mismatch || []; page.stars_mismatch.push({ row: r + 1, cand: candIdx, ref: refStars }); }
  }
  page.stars = { cand: d.rows.map((x) => x.stars.map((v, i) => (v ? i : -1)).filter((i) => i >= 0)), ref: refp.reference_stars_manual_indices_zero_based, all_match: page.stars_all_match };
  page.ok = page.headers.match && page.cells_compared === 48 && page.cells_matched === 48 && page.stars_all_match;
  // painted texts present
  const painted = new Set(Object.keys(t.paintedTextCounts));
  const need = new Set(['00:12:53']);
  // a cell is considered painted if its full text was passed to UIFonts.draw (slash cells are drawn whole)
  for (const row of d.rows) for (const c of row.cells) if (c !== '' && c !== '-') need.add(String(c));
  page.painted_values_all_present = [...need].every((x) => painted.has(x));
  page.painted_missing = [...need].filter((x) => !painted.has(x));
  if (!page.ok) issues.push(`tab ${tab} (${meta.key}) reconciliation failed`);
  out.pages[tab] = page;
}

// ---- researchPercent coverage (the R45 blocker): tab 4 column 6 ----
{
  const t = run.tabs[3];
  const cols = t.stats.detail.rows.map((r) => r.cells[5]);
  out.research_percent_column = { header: t.stats.detail.headers[5], values: cols, reference: tabsAudit.data_evidence.four_pages.technology.column_evidence[5].reference_values, match: JSON.stringify(cols.map(Number)) === JSON.stringify(tabsAudit.data_evidence.four_pages.technology.column_evidence[5].reference_values) };
  if (!out.research_percent_column.match) issues.push('research percent column mismatch');
}

out.pages_summary = {
  score: { expected: 40, got: out.pages[1].cells_matched, total: out.pages[1].cells_compared, ok: out.pages[1].ok },
  military: { expected: 48, got: out.pages[2].cells_matched, total: out.pages[2].cells_compared, ok: out.pages[2].ok },
  economy: { expected: 48, got: out.pages[3].cells_matched, total: out.pages[3].cells_compared, ok: out.pages[3].ok },
  technology: { expected: 48, got: out.pages[4].cells_matched, total: out.pages[4].cells_compared, ok: out.pages[4].ok },
  society: { expected: 48, got: out.pages[5].cells_matched, total: out.pages[5].cells_compared, ok: out.pages[5].ok },
};
out.all_pages_ok = Object.values(out.pages_summary).every((p) => p.ok);
out.state_ok = STATE_REQUIRED_TRUE.every((k) => S[k] === true) && S.app_js_sha256 === '0710984e9dce0c5703478eaa67e9f3f78a562e2023ad2b6fee8c08f759fb0b0e';
out.issues = issues;
out.ok = out.all_pages_ok && out.state_ok && issues.length === 0;

fs.writeFileSync(path.join(WORK, 'results/verification-r49-a3.json'), JSON.stringify(out, null, 1));
console.log(JSON.stringify({ ok: out.ok, state_ok: out.state_ok, all_pages_ok: out.all_pages_ok, pages_summary: out.pages_summary, issues }, null, 1));
console.log('research%', out.research_percent_column.values.join(','), 'match', out.research_percent_column.match);
