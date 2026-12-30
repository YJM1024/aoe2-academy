# W3-R28 HUD-CLEAN2 candidate (isolated, not promoted)

Owner: w3-r28-hud-clean · 2026-12-25 · work dir `playback/game-ui/work/w3-r28-hud-clean/`
Evidence basis: `playback/engine-spec/W3-R28-UI-EVIDENCE-2026-12-25.md` §4 (P1/P2 + 必须删除), `W3-R28-LEAD-EVIDENCE-CLEANUP-2026-12-24.md` §1e/1f.

## Files
- `candidate/` = copy of current `public/` (prod hashes app.js `dec0de0c`, app.css `84ef7e71`, index.html `dc11d69d`) with the edits below.
- `snapshot-prod/` = frozen base.
- Patches: `results/diff-app.js.patch`, `results/diff-app.css.patch`, `results/diff-index.html.patch`.
- Candidate hashes: app.js `e7daf94b…`, app.css `6dc9c0b9…`, index.html `48f535b6…`. `node --check candidate/app.js` OK.
- Nothing written outside `work/w3-r28-hud-clean/` (public/, server.mjs, metrics untouched).

## What the default (no-query) branch now does

### Removed / default-off fitted items
| Item | Change | Restore switch (A/B only) |
|---|---|---|
| Right-side player list | `#score-panel` HTML `hidden`; `drawScoreboard`/`scoreboardRows` DOM not called; `html.hudfix-score` shift CSS removed | `?oldsb=1` (+ `html.oldsb` class) |
| AgeBar red progress fill | `#age-bar`, `#age-bar-fill` + CSS + updateHUD code removed (no engine data for ageUps window) | — |
| Age shield | `#age-shield` CSS/img use removed (CivAfriShield*AgeNormal has no widget reference) | — |
| Idle placeholder 0 | `#hud-idle` markup/CSS/data-bind removed; idle icon now plain `IdleVillagerNormal.png` at JSON slot (522.5,11,35×35), no opacity | — |
| HUDNEXT mini-map icons | old `.mini-btn` positions removed; new four JSON buttons (below) | — |
| R19 reference fits | defaults were already off in prod; kept off | `?r19=…` |
| Selection card | `SELCARD_MODE` default false (`?selcard=1` restores): ref-fit geometry/stat whitelist | `?selcard=1` |
| Stats-page fit | background LUT, text gain/gamma, title deco/text placement now only with `?statfit=1` | `?statfit=1` |
| Record table geometry (R28-C6) | RT constants → JSON ListBox: rowTop0 58, rowPitch 15.75, baseline0 70, nameX 78.5, numX 23.5, 15px rows, ink #391c1b, self not white; header at HeaderAnchor(33,84) Font2 32→16px; `?rtfit=1` restores old fitted values | `?rtfit=1` |

### Re-done from widgetui JSON / original art
- **Top bar** (resourcepanel.json): resource values 17px/400/white (Font0 34), no shadow; AgeTextLabel 22px white (Font2 44); WorldTimer label (850,6,500×20) 20px white (Font3 40) — no fitted suffix text (`clock-main` also drops suffix); `drop-shadow` removed from res-bg/res-ico/menu-bg/menu-ico/res-val.
- **Top-right menu**: JSON positions kept, only decoration filters removed.
- **Mini-map**: map bg / MapView kept, CSS border/bg on `#minimap` removed; four JSON buttons `mm-btn-flare/player/filter/color` at [1564.75,920.25]/[1860.25,920.25]/[1860.25,1014.75]/[1564.75,1014.75], 34.5×34.5, MinimapFlareNormal/MinimapPlayerStatsNormal/MinimapFilterEconomyNormal (both bottom slots filter, per JSON), no fitted opacity.
- **Replay controls** (commandpanel.json): `#rg-art` 0,873 330×206.5 (crop/top−16 removed), no drop-shadow; checkboxes 17.5px, labels 17.5px white (Font0 35, no KaiTi); `.rg-btn` CSS box/border/glow/hover filter/active translate removed, all Normal faces per JSON material table (restart=PreviousChapterNormal, play=recorded Pause icon state, 0.5× mirrored PlayChapter→kept `.slow` mirror rule, 1× DefaultSpeed, 2× SpeedupForward, 8× SpeedupExtraspeedupForward); top prev/next Normal faces.
- **WatchPlayer**: `DropDownLeft/Mid/RightValueNormal` + `DropDownButtonClosedNormal` slices at JSON geometry; 17.5px white label; CSS self-drawn box/border removed.
- **Event log / chat panels**: self-drawn gradient/border/radius/inner shadow replaced with real `BlackPanel_*` 9-slice (22px source → 11px corners; `data-bp9` hosts; `.bp9` images JS-inserted in `r28NineSlice`); padding 5px; text 20px/22px (Font3 40), shadow removed. Note: first 9-slice attempt lacked units on widths (values became px heights) — fixed to explicit px/calc values; verified via DOM probe `results/probe-hd-09.json`.
- **Notification banner**: same 9-slice host; `.banner-text` 20px white, no CSS gradient/border (Font0 40).
- **Record table DOM** (`updateRecordTableDom`): row pitch/left offsets now follow RT JSON values (.rt-row 15px, age 16.5, civ 31.5, num 46.5).

## Verification (18-frame A/B, same environment alternating per frame)
- Capture: `results/capture18-final2.json` (copied to `results/r28-capture.json`), log `logs/capture18-final2.log`, 36 shots in `shots/base|new/`.
  - base: 0 failures/0 exceptions/0 console errors; new: 0/0/0 (base also logs 7 HTTP 404s for `/ui-afri/civ/incas.png`, a pre-existing base-network issue only).
- Score: `results/score-r28-clean2.json`, log `logs/score18-final.log`.
- Known honest direction: **HUD-union SSIM drops** because fitted pixels are removed, not because they were replaced by matching ones:
  - hud_union luma 0.51038 → 0.48372 (Δ −0.02665), rgb 0.51252→0.48609, maeL 29.375→36.474
  - full luma 0.55906 → 0.55063 (Δ −0.00843), maeL 27.694→29.870; world_roi 0.55969→0.55890 (Δ −0.00079; camera/shadow noise)
  - per ROI Δluma: top_resources −0.0703 (17px white replaces fitted 18px cream shadow), bottomcenter_panel −0.0293 (maeL 16.09→15.81, slightly better MAE after the z-fix below; rows JSON 15px/ink), playerlist_right −0.2560 (deliberately removed), top_age_time +0.0243, top_buttons +0.0084, topleft_log +0.0222, topleft_idleicons +0.0115, minimap +0.0114, bottomleft_controls **+0.0637** (maeL 30.70→23.33).
  - diagnostics: bl_watch_row luma −0.053→0.556 (Δ+0.608), bl_check_warfog 0.285→0.521 (+0.236), top_clock +0.077; negative: top_res_text −0.088, bl_label3 −0.168 (17.5px white no KaiTi vs ref small cream KaiTi), bc_head −0.016, bc_rows −0.043, bc_leftcol +0.038, bc_numbers −0.059, idle_strip +0.012, slot_x98_pause_icon −0.064, slot_x136 +0.023 (playing group).
  - All 18 frames show the same direction. Per-frame detail in score JSON (`per_frame`).
- **z-order bug found & fixed during this run**: after restoring `#rg-art` to its JSON width 330px, `#replay-chrome` (z6, left 0, width 260px) painted over `#record-table` (z4, x258…) and covered the 「得分」 header with the arrow ornament. Fixed by `#replay-chrome { width: 0 }` and `#record-table`/`.sel-bg` z-index 4→8 (`shots/crop-rt-head4.png` shows the header restored; compare `crop-rt-head2.png`). First score run `results/score-r28-clean2-before-slowmirror.json` / earlier logs are superseded by the final2 numbers above.
- Visual smoke: `shots/new/new-hd-09.png` vs `shots/base/base-hd-09.png`; crops `shots/crop-bl.png`, `shots/crop-bl-base.png`, `shots/crop-rt-new.png`, `shots/crop-rt-base.png`, `shots/crop-event2.png`, `shots/crop-panels.png`, `shots/crop-btns3.png` (ref/base/new transport strip).

## Open questions / risks for Lead
1. **bottomcenter_panel −0.082**: JSON row geometry/15px/ink looks thinner than the reference's 16px dark-brown rows (ref uses larger brighter row text), so this is a fidelity-vs-evidence trade-off. If the gate requires SSIM ≥ base, keep row geometry but revert only font size/color? (not done — evidence says those were fitted).
2. **top_res_text −0.088**: 17px white is visibly smaller/lighter than ref 18px cream; per JSON.
3. **bl_label3 −0.168**: checkbox label 17.5px white (Font0 35) vs reference's small cream KaiTi — per evidence but noticeably different.
4. `slot_x98_pause_icon` −0.064: our 0.5× slot is mirrored PlayChapter but the reference shows DefaultSpeed-like face? (evidence table says Slow=PlayChapter*, kept as-is).
5. Event/chat 9-slice built at 11px corners; original BlackPanel is 22×22 so source corners are 22px→ expected 11px at 0.5. Visual check ok in crop.
6. `?oldsb=1` uses `html.oldsb` CSS which is unchanged old rules. Restore switches smoke-tested with `--query '?oldsb=1&rtfit=1&selcard=1&statfit=1'` (hd-09, `results/restore-switch-capture.json`, shot `shots/restore-switch-hd-09.png`): page ready, 0 exceptions/console errors; then default `hd-09` recaptured with the same sha256 as the final capture (9b9bb213…), so the final shots remain the default branch.
7. Base network has pre-existing 404 for incas.png; new run shows 0 http errors (probably cached/lazy), not caused by edits.
