# W5-R19 FPS / trueDraw attribution — preregistration

Date: 2026-12-22 (Asia/Shanghai). Owner: w5-fps-r19. Tree tree-6ea798a7a5b603dd, task perf-fps / perf-gpu.
Frozen reference snapshot: `snapshot/app.js` sha256 `c6b3250278ccae2afc9d4492c81f04f8142cb67ab3bf2a48915c4985aeac723b` (copied from w5-r18-gpu-baseline/snapshot).
Production `public/*`, `data/*`, `server.mjs`, manifest, metrics, timeline are read-only for this task.

## Constraint
- Only headless Chrome `--headless=new` (GPU allowed, `--use-angle=metal` etc.), no headed/visible Chrome, no desktop operations.
- No quality acceptance: optimisations must not lower resolution/quality, skip frames, or omit static content. Pixel parity checked at deterministic paused states (full-page screenshot sha256 + #map canvas sha256 + per-pixel diff/SSIM) vs the stock snapshot.

## Baseline (from w5-r18 runner, same harness/flags, will be re-measured this turn if load permits)
headless=new + GPU (ANGLE Metal Apple M1 Pro): steady rAF p50 33.3 ms, p90 33.4 ms, ~33–38 fps, trueDraw ~18.4–20.2 ms/draw, minimap ~0.14–0.16 ms/draw. Load1 varied 9.6 → 105 across r1–r4. At 21:23 load1=123 (other agents + r18 r5).

## Default-path facts (from code + data)
- `?cam=` absent → ST.cameraEnabled=false → camera stays at DEFAULT_CAM {u:173,v:-5,s:0.95}. `fitCamera` only runs with cameraEnabled.
- data/map.json has 0 terrain changes in frames 1200–2600 (first change 5715) → terrain array is constant over the 30s window starting at 1200.
- TERRAIN_UV_MODE default on (world-aligned CanvasPattern fills); FOG_LIVE default on (full-frame multiply drawImage of per-frame fog layer); GRADE off; FLM off; HP bars off; markers off; interp on.
- `updateHUD()` runs twice per frame change in showFrame and ends in `drawHudText()` (full 1920×1080 #hudtext canvas: clearRect + MSDF glyphs + scoreboard + record table). Not included in trueDraw.
- `drawMinimap()` is already tiny (0.14 ms/draw, r18).

## Hypotheses (ranked) — stage timers decide
H1 terrain diamonds: ~visible diamonds × 2 fills (solid + CanvasPattern), maybe 2000 fills GPU-side.
H2 fog multiply full-screen drawImage + layer build (fogFastLayersFor).
H3 entity drawables: hundreds of scaled atlas cell drawImage + a few player-mask composite paths using getImageData/putImageData in willReadFrequently 2D canvases (JS CPU) + scratch canvas uploads.
H4 fixed full-screen fills (bg gradient, vignette).
H5 minimap (already measured ~0.15 ms; sanity).
H6 frame-budget outside draw(): updateHUD / drawHudText / DOM text writes; candidate reason why even ~18ms trueDraw → 33.3 ms rAF.

## Method
1. `variants/app.profile.js`: instrumented copy of frozen snapshot. Adds performance.now() laps around draw stages inside draw() (`window.__W5R19_STAGES__`) and transparent wrappers for HUD functions (`window.__W5R19_HUD__`). Wrappers/timers only; no drawing changes. `?w5skip=` ablation switch (attribution runs only, never a shipped optimisation): `bg,patterns,terrain,entities,flm,markers,fog,hp,minimap,vignette,hudtext,updatehud`.
2. Harness = w5-r18 bench-gpu.mjs copied; same gotoFrame(1200)+apReset+cameraReset+waitAssets sequence, 30 s play at 1x. Additions: stage/HUD accumulator deltas (pre-play → exact pause instant), frame stats, camera/fog state. Same flags: `--headless=new --hide-scrollbars --mute-audio --no-first-run --no-default-browser-check` + `--use-angle=metal --enable-gpu-rasterization --ignore-gpu-blocklist`? (match r18 exactly: see r18 scripts/hq command; will copy its flags).
3. Attribution runs (single, short if needed): stock baseline, profile control, profile + skip terrain, skip patterns, skip entities, skip fog, skip bg/vignette, skip hudtext, skip updatehud, skip minimap. small n, sequential, annotate load before/after. Do NOT run concurrently with r18; if load1>~40 annotate.
4. Candidate optimisations only if stage data supports:
   C1 static terrain layer cache (offscreen 1920×1080) keyed on camera(terrain) state, invalidated on camera change / terrain change / texture load / resize. Default playback: camera constant + terrain constant → 1 drawImage instead of bg+2000 fills. When camera changes, rebuild (still correct).
   C2 terrain+fog composite cache keyed also on fog grid identity.
   C3 pattern cache / avoid createPattern per frame.
   C4 HUD-side (outside trueDraw) if it is the reason for 33.3 ms.
5. Acceptance: trueDraw / rAF / fps improvement replicated ≥2 runs (ABAB if feasible); pixel sha256 exact on deterministic paused frames 1200 (plus 600, 2400 etc.) full-page AND #map; if not exact → report SSIM/min diff and REJECT unless proven non-degrading. Patch + rollback lines in report; production untouched.

## Notes
- trueDraw timer = renderTotalMs delta / draws (from harness) as in r18. Stage numbers are JS-side; GPU work may be deferred to flush points, so attribution relies on ablation deltas plus stage laps.
- Temporary ports/profiles closed by harness finally block; no persistent server left.
