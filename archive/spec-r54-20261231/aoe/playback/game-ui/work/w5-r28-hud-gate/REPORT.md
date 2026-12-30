# W5-R28 HUD-CLEAN gate report (w5-r28-hud-gate)

Variant: `r28-c6-hud-clean-candidate` (snapshot-new/app.js sha256 e7daf94b96599ceb69a05818d6578c7b2db6109090075c06da39d80da24236f0, 282104 bytes)
Base control: `snapshot-base` = R28-C5 production before C6 (same harness, same run).

## Verdict

| Run | Result | Evidence |
|---|---|---|
| Full regression smoke (real CDP mouse/keyboard, headless Chrome, private server + loopback transport) | **81/81 PASS**, ok=true, 0 exceptions, 0 console.error, 0 non-canceled network failures | results/r28-smoke.json, logs/r28-smoke.log |
| Order-control (End first → prompt open → Escape → Home/Space/click) | **11/11 PASS** | results/r28-order-control.json, logs/r28-order-control.log |
| BASE control (R28-C5) inside the same run | rate parity 1×/2×/8× and digests recorded | results/r28-smoke.json → measurements.baseControl |

Recommendation: **promote** (R28-C6 restore switches verified, default rendering = R28-C5 base digests; old R26 mainmenu-default assertions are N/A by R28-C1 rule, not a candidate regression).

## R28-C1 rule: mainmenu is OPT-IN

Default boot has the fitted main menu **off** on purpose (R28-C1). Therefore the old R26 assertions "mainmenu enabled by default / icon armed / Esc opens" are N/A and rewritten as:
- default boot: `enabled=false`, `open=false`, `visible=false`, `hidden=true`, icon passive (`pointer-events:none`, `cursor:auto`, title 菜单（装饰）), real key Esc is a no-op;
- `?mainmenu=1` opt-in: boot closed + armed icon, **zero** `/mainmenu/*` requests before first open (lazy), real key Esc opens (7 items, loaded), Esc closes, real mouse on `#menu-open` opens, `/mainmenu/` 9 PNG all 200 after first open, overlay covers icon, real click 取消 closes, real click `#mm-close` closes.

**主菜单默认关是 R28 规则导致的预期项，不是候选回归。**

## R28-C6 restore switches (`?oldsb=1 ?rtfit=1 ?selcard=1 ?statfit=1`)

Default (no query): `__OLDSB__=false`, `__STATFIT__=false`; right score-panel canvas region **empty** (digest 64892885ffaddc13, nonEmpty 0), selection-card region empty (11a36b453fe49593, nonEmpty 0), record table in commandpanel.json geometry (fbaf1b65f1fdb913, nonEmpty 5027), stats LUT/gain/title-fit off (59074c0c2188f822).

Each switch verified alone with page-side RGBA region digests:
- `?oldsb=1`: DOM `#score-panel` visible at 1564,685 356×214 with 8 rows; right region nonEmpty 21600, digest dfe63d1e1e11e12c.
- `?rtfit=1`: record table nonEmpty 6219, digest 426c206e56900ed8 **= base R28-C5 fitted draw**.
- `?selcard=1`: entity 2751 @ frame 5940 card nonEmpty 8408, digest fb4061fdf06e9ec7.
- `?statfit=1`: stats canvas digest 320a0125674deabb ≠ default; tab1 loaded.
- all four together: right=31d87a3d24a38da7, rt=426c206e56900ed8, sel=d5ee78470da7fc39, stats=320a0125674deabb — **all four equal the R28-C5 base digests** (rightEqBase / rtEqBase / selEqBase / statsEq = true).

Note on composition: `oldsb=1` ALONE (right dfe63…) differs from `oldsb=1&statfit=1` because STATFIT controls the shared `stText` glyph alpha gain/gamma (stText line 2462), which also tints scoreboard and selection-card text in R28-C5. Combined digest = base R28-C5 proves no C6 regression. The earlier combined-check failure was the test comparing to isolated-switch digests (wrong expectation), now corrected to base digests.

## Earlier failure explanations (both test-harness artefacts, candidate untouched)

1. **Playback keys failed when End ran first.** End → frame 9486 opens the end prompt (`ST.endOpen`, modal; keydown ignores Space/arrows/Home/End, `#end-screen` z-order covers `#btn-play`). Section C already does Escape → Home → Space after that; the 21:05 rerun passes all. Order-control independently proves: End FIRST → frame 9486 = last frame index of 9487 frames (frames 0..9486), prompt open; while open Space/Home/click on #btn-play centre are blocked (hit test shows overlay); REAL Esc closes prompt; Home → 0; Space starts 1× playback (eff 0.984, df 27), pauses; real mouse #btn-play starts (eff 0.999) and pauses; End again → 9486 + prompt reopens.
2. **Late-run minimap/switch anomalies.** In the 20:39 long run, phases after `r25-stats-tabs` showed no `/api/visibility` and no sprite-atlas requests and `renders` frozen at 6–7: headless Chrome had rAF-starved the backgrounded renderer so `drawMinimap()` never ran (`mmFogRequest` is only called from `drawMinimap`). Fix in harness only: add Chrome flags `--disable-renderer-backgrounding --disable-backgrounding-occluded-windows --disable-background-timer-throttling` and `Page.bringToFront` after each navigation. Fresh-page debug runs (dbg/dbg2/dbg3) always had mmFog cacheSize=5/fetched=5; it was never a candidate code change.

## Other verified sections (all PASS)

- A default-load: R19 flags off, speeds [0.5,1,2,8] at 98.5/136.5/174.5/212.5, no `#btn-play-go`, native preset, frameCount 9487, removed HUD pieces absent (`#age-bar`, `.age-shield`, `#score-panel` hidden, oldsb class absent), core resources 200.
- B real mouse speed buttons 0.5×/1×/2×/8×; D playback 1×, 0.5× while playing, 2×, 8× with effective-rate checks (page-side, 0.60–1.40) and parity vs BASE control; E `?r19=btnbot` restoration; E2 `?debug=1` chrome; F BASE control identity + digests.
- G opt-in mainmenu (above). H stats 5 tabs via real clicks; tab4 research% column has no star. I minimap team1 mask: default getMinimapState mmFog=true policy=team1 cacheSize 5 fetched 5 bytes 18000; 5 URLs frame=0..4 all 200; seek 1500 prefetches 1500..1504 currentCached=true; `?mmfog=off` → zero team1 requests. J switches as above.

## Files

- scripts/r28_smoke.mjs (builder scripts/_build_r28.mjs + scripts/r28_body.txt) → results/r28-smoke.json, logs/r28-smoke.log, shots/cand/smoke-*.png
- scripts/r28_order_control.mjs (scripts/_build_order.mjs + scripts/r28_order_body.txt) → results/r28-order-control.json, logs/r28-order-control.log, shots/cand/order-end-prompt-at-9486.png
- debug helpers: scripts/dbg_r28.mjs, dbg2_r28.mjs, dbg3_r28.mjs (logs/r28-dbg*.log)
