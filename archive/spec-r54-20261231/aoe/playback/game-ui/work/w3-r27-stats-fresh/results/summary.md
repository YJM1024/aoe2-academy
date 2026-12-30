# W3-R27 stats fresh re-shoot — verification summary

- schema: `aoe-w3-r27-stats-fresh-verify/1`; generated_at_utc: 2026-12-25T01:48:12.603753+00:00
- production default app.js: `20d152b946870fe8d0a83fcfddde92954205f930aedfb20af2a42a92e6825cac` (278507 B, R26 default; identical to R25 promoted)
- capture origin: http://127.0.0.1:49419 (private server {'pid': 92280, 'port': 49419, 'log': 'logs/private-server-1798162400649.log'}), exit cleanup: {'server': {'pid': 92280, 'exitCode': 0, 'signalCode': None}}
- all served files = snapshot = public now = default: **True**
- asset checks: {"app.js": {"snapshot_equals_default": true, "public_now_equals_default": true}, "app.css": {"snapshot_equals_default": true, "public_now_equals_default": true}, "index.html": {"snapshot_equals_default": true, "public_now_equals_default": true}, "ui-fonts.js": {"snapshot_equals_default": true, "public_now_equals_default": true}}

## Official measure_ssim.py (BT.709 luma, full 1920x1080, 11x11 sigma 1.5 Gaussian)

| tab | page | SSIM | MAE RGB | MAE luma | ≥0.98 | key HUD | R25 official SSIM | equal R25 |
|---|---|---|---|---|---|---|---|---|
| 1 | score | 0.983562 | 1.373506 | 1.376410 | PASS | 9/9 | 0.983562 | True |
| 2 | military | 0.983291 | 1.383676 | 1.386819 | PASS | 9/9 | 0.983291 | True |
| 3 | economy | 0.981697 | 1.501210 | 1.510692 | PASS | 9/9 | 0.981697 | True |
| 4 | technology | 0.982346 | 1.457168 | 1.463974 | PASS | 9/9 | 0.982346 | True |
| 5 | society | 0.983708 | 1.349724 | 1.351366 | PASS | 9/9 | 0.983708 | True |

- mean SSIM (BT.709, official tool) = **0.9829208**, min = 0.981697, max = 0.983708, 5/5 ≥ 0.98: **5/5**
- mean MAE RGB = 1.413057; all 9 key-HUD regions pass every tab: **True**
- legacy `ssim-official.json` (BT.601 luma weights 0.299/0.587/0.114, same map/window) mean = 0.9831096, min = 0.981888; recomputed on R27 shots with abs delta < 5e-7 → identical 5 screenshots, two luma conventions.

## A4 hint alpha (alpha-domain SSIM, tab2..5)

| tab | alpha SSIM | alpha MAE | inkMassRatio | hint_all (official box) | pass |
|---|---|---|---|---|---|
| 2 | 0.9784 | 0.035 | 1.027 | 0.953525 | PASS |
| 3 | 0.9808 | 0.0329 | 1.026 | 0.955578 | PASS |
| 4 | 0.9805 | 0.0325 | 1.021 | 0.954570 | PASS |
| 5 | 0.9816 | 0.0317 | 1.017 | 0.955390 | PASS |

- thresholds: alpha ≥ 0.975 and hint_all ≥ 0.95; all pass: **True**; equal to R25 values: **True**

## A5 text kinds

- STUIF_KIND keys (17): title, hdrD3, hdrD4, footer, val, valD2, valD3, valD4, valD5, timeLabel, hdrD2, hdrD5, hdr, timeDigits, legend, tabs, name; any `off:true`: 0 → **True**
- runtime UIFonts.draw capture (tabs 1..5): draw calls/texts = 1:108/97, 2:123/95, 3:124/105, 4:124/103, 5:121/84
- missing glyphs total: **0**; uiFontsStats = {"loaded": true, "pages": 6, "totalPages": 6, "decodes": 6, "pageDecodeMs": 5648, "draws": 708, "glyphs": 1646}; stuifErr = None
- hint texts drawn via UIFonts on tab2..5: {"2": true, "3": true, "4": true, "5": true}

## Tab 4 research % / counts vs reference-07

- researchPct [59, 72, 70, 73, 25, 38, 56, 55] == reference [59, 72, 70, 73, 25, 38, 56, 55]: **True**; no star on pct: **True**
- researchCount [49, 66, 59, 65, 4, 29, 43, 30] == reference [49, 66, 59, 65, 4, 29, 43, 30]: **True**

## Tabs 6 / noquery / runtime errors

- tab6: click ok:6, rows 8, note: no reference/data → empty state; shot fresh-r27-stats1-tab6.png (3010566 B)
- noquery chain: 5 shots, same bytes as stats1 per tab: **True**
- consoleErrors 0, exceptions 0, consoleWarnings 0, http 4xx: ['ui-afri/civ/incas.png'] (official Incas civ icon 404, pre-existing)
- anchor.eligible = false for all 5 (metric-only; not a sign-off): **True**

## Artifacts

- `results/verify-results.json` (machine-readable, full detail)
- `results-promoted/capture-both.json` (stats1 5 tabs + tab6, noquery 5 tabs, served/snapshot hashes, state, errors)
- `results-promoted/ssim/r27-stats1-tab{1..5}.json` (+ heatmaps/, contact sheets)
- `results-promoted/hint-alpha-recheck.json`, `results-promoted/kinds-probe.json`, `results-promoted/stuif-kinds.json`
- `shots-promoted/fresh-r27-{stats1,noquery}-tab{1..5}.png`, `fresh-r27-stats1-tab6.png`
- `scripts/{capture_promoted.mjs,probe_kinds.mjs,verify_results.py}`, `private-server-r27-stats.mjs`
- run1 aborted with HTTP 400 visibility (stale FOG_POLICIES in the R25-copied private server) → archived `results/run1-aborted-400/`; fixed line 53 adding `team1: 0x1e`; run2 clean logs in `logs/capture-both-run2.log`
