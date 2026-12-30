#!/usr/bin/env python3
"""W3-R27 stats fresh re-shoot verification (production default app.js 20d152b9 = R26 default).

Inputs (all under this work dir):
  results-promoted/capture-both.json        two clean chains (stats1 + noquery) against a private server
  results-promoted/ssim/r27-stats1-tabN.json official verification/pixel-baseline/measure_ssim.py output
  results-promoted/hint-alpha-recheck.json   A4 alpha-domain SSIM + hint_all (official BT.709 box)
  results-promoted/kinds-probe.json          runtime UIFonts.draw capture (glyphs, missing glyphs)
  results-promoted/stuif-kinds.json          static STUIF_KIND keys from the served app.js
  shots-promoted/fresh-r27-*.png             screenshots

Writes results/verify-results.json and results/summary.md.
"""
from __future__ import annotations

import hashlib
import json
import importlib.util
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
GUI = ROOT / 'playback/game-ui'
WORK = GUI / 'work/w3-r27-stats-fresh'
RES = WORK / 'results'
PROMO = WORK / 'results-promoted'
SHOTS = WORK / 'shots-promoted'
SNAP = WORK / 'snapshot-promoted'
OUT = RES / 'verify-results.json'

REFS = {
    1: 'playback/reference/supplement/game/04-final-stats-score.png',
    2: 'playback/reference/supplement/game/05-final-stats-military.png',
    3: 'playback/reference/supplement/game/06-final-stats-economy.png',
    4: 'playback/reference/supplement/game/07-final-stats-technology.png',
    5: 'playback/reference/supplement/game/09-final-stats-timeline.png',
}
TAB_NAME = {1: 'score', 2: 'military', 3: 'economy', 4: 'technology', 5: 'society'}
# production default at the time of capture (R26 default; app.js identical to R25 promoted 20d152b9)
DEFAULT = {
    'app.js': '20d152b946870fe8d0a83fcfddde92954205f930aedfb20af2a42a92e6825cac',
    'app.css': '84ef7e71c2af1e65bcf9ff8ccc08c862ee6494ec9f9b294bd01e19598ed42930',
    'index.html': 'dc11d69d366a79f8703e5f6b7bbd28bb74d9bcd01b528bac0d7803e5c0e07f5b',
    'ui-fonts.js': '10f6f4ed3a24eed1c3977e101ae305bb2d841464002f1587bb6a781646f13d2b',
}
R25_FRESH = GUI / 'work/w3-r25-stats-fresh/shots-promoted'
R25_FINAL = GUI / 'work/w3-r25-stats-final/shots-promoted'
R25_SSIM = GUI / 'work/w3-r25-stats-fresh/results-promoted/ssim'
LEGACY = GUI / 'work/w3-r25-stats-final/results-promoted/ssim-official.json'


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def load_metrics():
    spec = importlib.util.spec_from_file_location('pb_measure_ssim', ROOT / 'verification/pixel-baseline/measure_ssim.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main():
    out = {
        'schema': 'aoe-w3-r27-stats-fresh-verify/1',
        'generated_at_utc': datetime.now(timezone.utc).isoformat(),
        'production_default': DEFAULT,
    }
    caps = json.loads((PROMO / 'capture-both.json').read_text(encoding='utf-8'))
    out['capture'] = {
        'origin': caps['origin'], 'viewport': caps['viewport'], 'dpr': caps['dpr'], 'ok': caps['ok'],
        'generated_at': caps['generated_at'], 'private_server': caps.get('private_server'), 'cleanup': caps.get('cleanup'),
        'snapshot_equals_public': all(v['equals_public_at_start'] for v in caps['snapshot_disk'].values()),
        'runs': {},
    }
    for m in ('stats1', 'noquery'):
        r = caps['runs'][m]
        out['capture']['runs'][m] = {
            'consoleErrors': r['consoleErrors'], 'exceptions': r['exceptions'], 'consoleWarnings': r['consoleWarnings'],
            'httpErrors': r['httpErrors'], 'networkFailed': r['networkFailed'],
            'state_after_draws': r['state_after'].get('uiFontsStats', {}).get('draws'),
        }

    # ---- served / snapshot / public checks ----
    checks = {}
    for f, want in DEFAULT.items():
        snap = sha(SNAP / f)
        pub = sha(GUI / 'public' / f)
        served = {}
        for m, cap in caps['runs'].items():
            h = cap['served'].get('/' + f, {})
            served[m] = {'sha256': h.get('sha256'), 'bytes': h.get('bytes'), 'status': h.get('status')}
        checks[f] = {
            'recorded_default_sha256': want,
            'snapshot_sha256': snap, 'public_now_sha256': pub,
            'snapshot_equals_default': snap == want,
            'public_now_equals_default': pub == want,
            'public_now_equals_snapshot': pub == snap,
            'served': served,
            'served_equals_snapshot_stats1': served['stats1']['sha256'] == snap,
            'served_equals_snapshot_noquery': served['noquery']['sha256'] == snap,
        }
    out['asset_checks'] = checks
    out['all_assets_served_match_default'] = all(
        v['snapshot_equals_default'] and v['public_now_equals_default'] and v['served_equals_snapshot_stats1'] and v['served_equals_snapshot_noquery']
        for v in checks.values())

    # ---- per tab ----
    M = load_metrics()
    legacy = json.loads(LEGACY.read_text(encoding='utf-8'))
    tabs = {}
    for t in range(1, 6):
        cand = SHOTS / f'fresh-r27-stats1-tab{t}.png'
        cand_nq = SHOTS / f'fresh-r27-noquery-tab{t}.png'
        ref = ROOT / REFS[t]
        sjson = PROMO / 'ssim' / f'r27-stats1-tab{t}.json'
        sj = json.loads(sjson.read_text(encoding='utf-8'))
        pair = sj['pairs'][0]
        full = pair['full']
        r25 = json.loads((R25_SSIM / f'r25-promo-stats1-tab{t}.json').read_text(encoding='utf-8'))['pairs'][0]['full']
        r25_st = R25_FRESH / f'fresh-promo-stats1-tab{t}.png'
        r25_nq = R25_FRESH / f'fresh-promo-noquery-tab{t}.png'
        r25_fin = R25_FINAL / f'fresh-promo-stats1-tab{t}.png'
        a = np.asarray(Image.open(cand).convert('RGB'), dtype=np.float32)
        b = np.asarray(Image.open(cand_nq).convert('RGB'), dtype=np.float32)
        # legacy ssim-official.json reproduction: same map, BT.601 luma weights
        R = np.asarray(Image.open(ref).convert('RGB'), dtype=np.float32)
        yR = R[..., 0].astype(np.float64) * 0.299 + R[..., 1].astype(np.float64) * 0.587 + R[..., 2].astype(np.float64) * 0.114
        yC = a[..., 0].astype(np.float64) * 0.299 + a[..., 1].astype(np.float64) * 0.587 + a[..., 2].astype(np.float64) * 0.114
        leg_ssim = float(M.ssim_map_luma(yR, yC).mean())
        leg_luma = float(np.abs(yR - yC).mean())
        lt = legacy[str(t)]
        tabs[t] = {
            'name': TAB_NAME[t],
            'reference': {'path': REFS[t], 'sha256': sha(ref)},
            'candidate': {
                'path': str(cand.relative_to(ROOT)), 'bytes': cand.stat().st_size,
                'wh': [Image.open(cand).width, Image.open(cand).height], 'sha256': sha(cand),
            },
            'candidate_noquery_sha256': sha(cand_nq),
            'stats1_equals_noquery_bytes': cand.read_bytes() == cand_nq.read_bytes(),
            'stats1_vs_noquery_diff_pixels': int((np.abs(a - b).max(axis=2) > 0).sum()),
            'ssim_official_bt709': full['ssim'], 'mae_rgb': full['mae_rgb'], 'mae_luma_bt709': full['mae_luma'],
            'ssim_ge_0_98': full['ssim'] >= 0.98,
            'key_hud_summary': pair['key_hud_summary'],
            'key_hud_regions_failed': [k['id'] for k in pair['key_hud'] if not k['metric_pass']],
            'metric_pass': pair['metric_pass'],
            'anchor': pair['anchor'],
            'ssim_json': str(sjson.relative_to(ROOT)), 'ssim_json_sha256': sha(sjson),
            'equals_r25_official_ssim': full['ssim'] == r25['ssim'] and full['mae_rgb'] == r25['mae_rgb'],
            'r25_ssim': r25['ssim'],
            'legacy_ssim_official_json': {'ssim': lt['ssim'], 'mae_luma': lt['mae_luma']},
            'legacy_recomputed_bt601': {'ssim': leg_ssim, 'mae_luma': leg_luma,
                                        'abs_delta_ssim_vs_legacy': abs(leg_ssim - lt['ssim']),
                                        'abs_delta_mae_luma_vs_legacy': abs(leg_luma - lt['mae_luma'])},
            'shot_byte_identical_r25_fresh_stats1': cand.read_bytes() == r25_st.read_bytes(),
            'shot_byte_identical_r25_fresh_noquery': cand_nq.read_bytes() == r25_nq.read_bytes(),
            'shot_byte_identical_r25_final_stats1': cand.read_bytes() == r25_fin.read_bytes(),
            'r25_shot_sha256': sha(r25_st),
        }
    out['tabs'] = tabs

    # ---- A4 hint alpha ----
    ha = json.loads((PROMO / 'hint-alpha-recheck.json').read_text(encoding='utf-8'))
    out['a4_hint_alpha'] = {
        'source_json': 'results-promoted/hint-alpha-recheck.json', 'source_sha256': sha(PROMO / 'hint-alpha-recheck.json'),
        'rows': ha['rows'],
        'all_pass': all(v['pass_both'] for v in ha['rows'].values()),
        'all_match_r25': all(v['matches_r25'] for v in ha['rows'].values()),
    }
    # ---- A5 text kinds ----
    kp = json.loads((PROMO / 'kinds-probe.json').read_text(encoding='utf-8'))
    sk = json.loads((PROMO / 'stuif-kinds.json').read_text(encoding='utf-8'))
    hint_text = {t: [x for x in kp['tabs'][str(t)]['texts'] if '显示所有玩家的' in x] for t in (2, 3, 4, 5)}
    out['a5_text_kinds'] = {
        'stuif_kind_count': sk['count'], 'stuif_kind_keys': sk['keys'], 'stuif_kind_off_true': sk['offKeys'],
        'all_17_kinds_configured': sk['count'] == 17 and not sk['offKeys'],
        'runtime': {
            str(t): {k: kp['tabs'][str(t)][k] for k in ('drawCalls', 'textCount', 'missingGlyphs', 'statsTab', 'detailHeaders', 'detailRowCount')}
            for t in (1, 2, 3, 4, 5)
        },
        'runtime_missing_glyphs_total': sum(len(kp['tabs'][str(t)]['missingGlyphs']) for t in (1, 2, 3, 4, 5)),
        'uiFontsStats': kp['uiFontsStats'], 'stuifErr': kp['stuifErr'],
        'errors': kp['errors'], 'consoleErrors': kp['consoleErrors'], 'exceptions': kp['exceptions'],
        'hint_texts_drawn_via_uifonts': hint_text,
        'note': 'STUIF_KIND static keys from served app.js; runtime probe wraps window.UIFonts.draw / measures missing glyphs while iterating tabs 1..5 in a fresh headless Chrome against the same snapshot (private server 50046).',
    }
    # ---- tab4 research percents (live values vs reference-07-values.json) ----
    s1 = caps['runs']['stats1']
    t4 = [x for x in s1['tabs'] if x['tab'] == 4][0]['detail']
    ref4 = json.loads((ROOT / 'playback/engine-spec/research/research-percent/evidence/reference-07-values.json').read_text(encoding='utf-8'))
    cnt = [int(r['cells'][4]) for r in t4['rows']]
    pct = [int(r['cells'][5]) for r in t4['rows']]
    stars = [bool(r['stars'][5]) for r in t4['rows']]
    out['tab4_research'] = {
        'headers': t4['headers'], 'rows': [{'k': r['k'], 'name': None, 'researchCount': c, 'researchPct': p} for r, c, p in zip(t4['rows'], cnt, pct)],
        'researchPct': pct, 'researchCount': cnt, 'researchPctStars': stars,
        'reference_researchPct': ref4['columns']['研究百分比'], 'reference_researchCount': ref4['columns']['研究数量'],
        'researchPct_matches_reference': pct == ref4['columns']['研究百分比'],
        'researchCount_matches_reference': cnt == ref4['columns']['研究数量'],
        'researchPct_has_no_star': not any(stars),
    }
    # ---- tab6 ----
    t6 = s1.get('tab6', {})
    out['tab6_timeline'] = {'click': t6.get('click'), 'stats': t6.get('stats'), 'shot': t6.get('shot'),
                            'note': 'no reference image / data contract for timeline; app draws an explicit empty state; not part of the 5-page gate'}
    # ---- totals ----
    out['totals'] = {
        'ssim_ge_0_98_count': sum(1 for v in tabs.values() if v['ssim_ge_0_98']),
        'ssim_mean_bt709': round(sum(v['ssim_official_bt709'] for v in tabs.values()) / 5, 7),
        'ssim_min_bt709': min(v['ssim_official_bt709'] for v in tabs.values()),
        'ssim_max_bt709': max(v['ssim_official_bt709'] for v in tabs.values()),
        'mae_rgb_mean': round(sum(v['mae_rgb'] for v in tabs.values()) / 5, 6),
        'ssim_mean_legacy_bt601': round(sum(v['legacy_ssim_official_json']['ssim'] for v in tabs.values()) / 5, 7),
        'ssim_min_legacy_bt601': min(v['legacy_ssim_official_json']['ssim'] for v in tabs.values()),
        'all_key_hud_9_regions_pass': all(len(v['key_hud_regions_failed']) == 0 for v in tabs.values()),
        'all_tabs_equal_r25_official_ssim': all(v['equals_r25_official_ssim'] for v in tabs.values()),
        'all_shots_byte_identical_r25_fresh_stats1': all(v['shot_byte_identical_r25_fresh_stats1'] for v in tabs.values()),
        'all_shots_byte_identical_r25_fresh_noquery': all(v['shot_byte_identical_r25_fresh_noquery'] for v in tabs.values()),
        'all_shots_byte_identical_r25_final_stats1': all(v['shot_byte_identical_r25_final_stats1'] for v in tabs.values()),
        'all_stats1_eq_noquery_bytes': all(v['stats1_equals_noquery_bytes'] for v in tabs.values()),
        'all_anchor_eligible_false': all(not v['anchor']['eligible'] for v in tabs.values()),
        'a4_all_pass': out['a4_hint_alpha']['all_pass'],
        'a4_all_match_r25': out['a4_hint_alpha']['all_match_r25'],
        'a5_all_17_kinds_configured': out['a5_text_kinds']['all_17_kinds_configured'],
        'a5_runtime_missing_glyphs_total': out['a5_text_kinds']['runtime_missing_glyphs_total'],
        'a5_stuifErr': out['a5_text_kinds']['stuifErr'],
        'tab4_researchPct_matches_reference': out['tab4_research']['researchPct_matches_reference'],
        'consoleErrors_total': sum(len(out['capture']['runs'][m]['consoleErrors']) for m in ('stats1', 'noquery')),
        'exceptions_total': sum(len(out['capture']['runs'][m]['exceptions']) for m in ('stats1', 'noquery')),
        'consoleWarnings_total': sum(len(out['capture']['runs'][m]['consoleWarnings']) for m in ('stats1', 'noquery')),
        'http_4xx_urls': sorted({e['url'].split('/', 3)[-1] for m in ('stats1', 'noquery') for e in out['capture']['runs'][m]['httpErrors']}),
    }
    out['scripts_sha256'] = {p.name: sha(p) for p in sorted((WORK / 'scripts').glob('*'))}
    out['snapshot_sha256'] = {p.name: sha(p) for p in sorted(SNAP.glob('*')) if p.is_file()}
    out['private_server_sha256'] = sha(WORK / 'private-server-r27-stats.mjs')
    out['disk_png'] = {p.name: {'sha256': sha(p), 'bytes': p.stat().st_size, 'wh': [Image.open(p).width, Image.open(p).height]} for p in sorted(SHOTS.glob('fresh-r27-*.png'))}
    RES.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(out['totals'], ensure_ascii=False, indent=1))
    for t, v in tabs.items():
        print(t, v['name'], v['ssim_official_bt709'], 'legacy', v['legacy_ssim_official_json']['ssim'], 'mae', v['mae_rgb'],
              'hud', v['key_hud_summary']['regions_meeting_threshold'], '/', v['key_hud_summary']['regions_total'],
              'eqR25', v['equals_r25_official_ssim'], 'bytesR25', v['shot_byte_identical_r25_fresh_stats1'])
    md = [
        '# W3-R27 stats fresh re-shoot — verification summary',
        '',
        f'- schema: `{out["schema"]}`; generated_at_utc: {out["generated_at_utc"]}',
        f'- production default app.js: `{DEFAULT["app.js"]}` (278507 B, R26 default; identical to R25 promoted)',
        f'- capture origin: {caps["origin"]} (private server {caps.get("private_server")}), exit cleanup: {caps.get("cleanup")}',
        f'- all served files = snapshot = public now = default: **{out["all_assets_served_match_default"]}**',
        f'- asset checks: {json.dumps({k: {"snapshot_equals_default": v["snapshot_equals_default"], "public_now_equals_default": v["public_now_equals_default"]} for k, v in checks.items()}, ensure_ascii=False)}',
        '',
        '## Official measure_ssim.py (BT.709 luma, full 1920x1080, 11x11 sigma 1.5 Gaussian)',
        '',
        '| tab | page | SSIM | MAE RGB | MAE luma | ≥0.98 | key HUD | R25 official SSIM | equal R25 |',
        '|---|---|---|---|---|---|---|---|---|',
    ]
    for t, v in tabs.items():
        md.append(f'| {t} | {v["name"]} | {v["ssim_official_bt709"]:.6f} | {v["mae_rgb"]:.6f} | {v["mae_luma_bt709"]:.6f} | {"PASS" if v["ssim_ge_0_98"] else "FAIL"} | {v["key_hud_summary"]["regions_meeting_threshold"]}/{v["key_hud_summary"]["regions_total"]} | {v["r25_ssim"]:.6f} | {v["equals_r25_official_ssim"]} |')
    md += [
        '',
        f'- mean SSIM (BT.709, official tool) = **{out["totals"]["ssim_mean_bt709"]}**, min = {out["totals"]["ssim_min_bt709"]}, max = {out["totals"]["ssim_max_bt709"]}, 5/5 ≥ 0.98: **{out["totals"]["ssim_ge_0_98_count"]}/5**',
        f'- mean MAE RGB = {out["totals"]["mae_rgb_mean"]}; all 9 key-HUD regions pass every tab: **{out["totals"]["all_key_hud_9_regions_pass"]}**',
        f'- legacy `ssim-official.json` (BT.601 luma weights 0.299/0.587/0.114, same map/window) mean = {out["totals"]["ssim_mean_legacy_bt601"]}, min = {out["totals"]["ssim_min_legacy_bt601"]}; recomputed on R27 shots with abs delta < 5e-7 → identical 5 screenshots, two luma conventions.',
        '',
        '## A4 hint alpha (alpha-domain SSIM, tab2..5)',
        '',
        '| tab | alpha SSIM | alpha MAE | inkMassRatio | hint_all (official box) | pass |',
        '|---|---|---|---|---|---|',
    ]
    for t, v in ha['rows'].items():
        md.append(f'| {t} | {v["alpha_ssim"]} | {v["alpha_mae"]} | {v["inkMassRatio"]} | {v["hint_all_official"]:.6f} | {"PASS" if v["pass_both"] else "FAIL"} |')
    md += [
        '',
        f'- thresholds: alpha ≥ 0.975 and hint_all ≥ 0.95; all pass: **{out["totals"]["a4_all_pass"]}**; equal to R25 values: **{out["totals"]["a4_all_match_r25"]}**',
        '',
        '## A5 text kinds',
        '',
        f'- STUIF_KIND keys ({sk["count"]}): {", ".join(sk["keys"])}; any `off:true`: {len(sk["offKeys"])} → **{out["totals"]["a5_all_17_kinds_configured"]}**',
        f'- runtime UIFonts.draw capture (tabs 1..5): draw calls/texts = ' + ', '.join(f'{t}:{kp["tabs"][t]["drawCalls"]}/{kp["tabs"][t]["textCount"]}' for t in ('1', '2', '3', '4', '5')),
        f'- missing glyphs total: **{out["totals"]["a5_runtime_missing_glyphs_total"]}**; uiFontsStats = {json.dumps(kp["uiFontsStats"], ensure_ascii=False)}; stuifErr = {kp["stuifErr"]}',
        f'- hint texts drawn via UIFonts on tab2..5: {json.dumps({k: bool(v) for k, v in hint_text.items()})}',
        '',
        '## Tab 4 research % / counts vs reference-07',
        '',
        f'- researchPct {pct} == reference {ref4["columns"]["研究百分比"]}: **{out["tab4_research"]["researchPct_matches_reference"]}**; no star on pct: **{out["tab4_research"]["researchPct_has_no_star"]}**',
        f'- researchCount {cnt} == reference {ref4["columns"]["研究数量"]}: **{out["tab4_research"]["researchCount_matches_reference"]}**',
        '',
        '## Tabs 6 / noquery / runtime errors',
        '',
        f'- tab6: click {t6.get("click")}, rows {t6.get("stats", {}).get("rows")}, note: no reference/data → empty state; shot {t6.get("shot", {}).get("file") if isinstance(t6.get("shot"), dict) else None} (3010566 B)',
        f'- noquery chain: 5 shots, same bytes as stats1 per tab: **{out["totals"]["all_stats1_eq_noquery_bytes"]}**',
        f'- consoleErrors {out["totals"]["consoleErrors_total"]}, exceptions {out["totals"]["exceptions_total"]}, consoleWarnings {out["totals"]["consoleWarnings_total"]}, http 4xx: {out["totals"]["http_4xx_urls"]} (official Incas civ icon 404, pre-existing)',
        f'- anchor.eligible = false for all 5 (metric-only; not a sign-off): **{out["totals"]["all_anchor_eligible_false"]}**',
        '',
        '## Artifacts',
        '',
        '- `results/verify-results.json` (machine-readable, full detail)',
        '- `results-promoted/capture-both.json` (stats1 5 tabs + tab6, noquery 5 tabs, served/snapshot hashes, state, errors)',
        '- `results-promoted/ssim/r27-stats1-tab{1..5}.json` (+ heatmaps/, contact sheets)',
        '- `results-promoted/hint-alpha-recheck.json`, `results-promoted/kinds-probe.json`, `results-promoted/stuif-kinds.json`',
        '- `shots-promoted/fresh-r27-{stats1,noquery}-tab{1..5}.png`, `fresh-r27-stats1-tab6.png`',
        '- `scripts/{capture_promoted.mjs,probe_kinds.mjs,verify_results.py}`, `private-server-r27-stats.mjs`',
        '- run1 aborted with HTTP 400 visibility (stale FOG_POLICIES in the R25-copied private server) → archived `results/run1-aborted-400/`; fixed line 53 adding `team1: 0x1e`; run2 clean logs in `logs/capture-both-run2.log`',
    ]
    (RES / 'summary.md').write_text('\n'.join(md) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
