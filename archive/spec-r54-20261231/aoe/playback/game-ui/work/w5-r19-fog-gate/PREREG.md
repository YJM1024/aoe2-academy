# W5 · R19 fog-fidelity candidate — performance / memory / regression gate (PRE-REGISTRATION)

Written 2026-12-22 21:51 CST, **before** any benchmark of this gate was run (only the R19 harness was copied; no gate run had executed).
Tree `tree-6ea798a7a5b603dd`; task: independent perf/memory/regression gate for R19 best-union fog quality candidate. This gate does NOT touch production (`playback/game-ui/public/app.js` c6b32502…), the shared manifest/metrics/timeline, nor W1's work tree. All outputs live under `playback/game-ui/work/w5-r19-fog-gate/` and `playback/engine-spec/W5-R19-FOG-GATE-2026-12-22.md`.

## Inputs (sha256, full)

| file | sha256 | note |
|---|---|---|
| `work/w1-fog-fidelity/variants/fog-gated-tone-smooth.js` (candidate R19) | `d8baf5bb35d9b4efb2f4a5f1cb44c5baff51ffec6746e58593ab21916b427b12` | variant served for the candidate arm — byte-identical, not copied into snapshot |
| production `public/app.js` = `work/w1-fog-fidelity/variants/base.js` = `snapshot/app.js` | `c6b3250278ccae2afc9d4492c81f04f8142cb67ab3bf2a48915c4985aeac723b` | base arm (also the current default) |
| `snapshot/index.html` = production `public/index.html` | `a89aaf07c6815d57bba07a6dd41b1a42b5445072c98507e8c18040f0569ec2dd` | R19 snapshot |
| `snapshot/app.css` = production `public/app.css` | `0bf0da725a79a3fe6283ad93ff19b1d8997b80a1cf7bb826cd9b99045a9ed835` | R19 snapshot |
| `snapshot/ui-fonts.js` = production `public/ui-fonts.js` | `10f6f4ed3a24eed1c3977e101ae305bb2d841464002f1587bb6a781646f13d2b` | R19 snapshot |
| W1 report `work/w1-fog-fidelity/REPORT.md` (recorded in W1 digest) | `e5fba6b8…` | quality claim, not re-derived by this gate |
| diagnostic `variants/fog-nosmooth.js` | `9b620049447815a29ca24d636692428c3c4d46e92b23e3e4260bb6152d34f406` | candidate minus the fog `imageSmoothingEnabled=true; imageSmoothingQuality='high'` (set `false`) — equals W1 `fog-gated-tone.js` byte-for-byte |
| diagnostic `variants/fog-noshift.js` | `73b96b99ff715914922f4250846f293fb4f472e4a52034bb8288cfa4199b6c11` | candidate minus the `- (fogHasOOG ? kk : 0)` per-frame y shift |

Candidate-vs-base static diff (verified by `diff base candidate`): exactly 4 hunks — (1) fog fast-layer OOG dark bytes `[19,17,8,255]` (was `[128,64,0,255]`); (2) added OOG-index guard writing those 4 bytes for tiles outside 120×120; (3) world background fill `#080400` opaque instead of a linear gradient; (4) fog draw: new `fogHasOOG` test, per-frame y shift `-(fogHasOOG ? kk : 0)` inside the existing `setTransform` call, and `imageSmoothingEnabled=true; imageSmoothingQuality='high'` for the multiply draw (base `imageSmoothingEnabled=false`). No other code differs; the production world/terrain/app code path is untouched.

## What the candidate changes at runtime (mechanism to watch)

In `fogFast`: `ctx.save(); ctx.globalAlpha=1; ctx.globalCompositeOperation='multiply'; ctx.setTransform(kk, -kk*0.5, kk, kk*0.5, 960+(tx0+ty0-cu)*kk, 540+((ty0-tx0)*0.5-cv)*kk - (fogHasOOG?kk:0)); ctx.imageSmoothingEnabled=true; ctx.imageSmoothingQuality='high'; ctx.drawImage(layer, tx0,ty0,w,h, tx0,ty0,w,h); ctx.restore();` then `FOG_LIVE_STATS.applies++; applyMsTotal+=tf`.
Fast layer cache key = `grid object + tx0 + ty0 + w + h` (`fogFastLayersFor` builds once per key; `fastLayersBuilt++`, `fastBuildMsTotal`). Baseline draw-time layer fetch is unchanged.

## Hypotheses

- **H1 (GPU blur cost)**: `imageSmoothingEnabled=true`/`quality='high'` on the full-screen 1920×1080 multiply composite adds GPU work (skia high-quality filtering of a 1200×1200 → upscaled layer). If real, it should show in the GPU process CPU seconds over the play window and/or in steady rAF cadence, even when the JS draw timer (`renderTotalMs`) is unchanged (2D canvas is deferred to the GPU process).
- **H2 (transform-only shift)**: the per-frame 1px shift is arithmetic on the transform argument; raster cache key (grid,tx0,ty0,w,h) is unchanged → no extra fast-layer builds; JS draw time should stay flat. If `fastLayersBuilt` or `applyMs` rises → cache-miss / rebuilt-layer regression.
- **H3 (memory)**: constant buffer same size; background fill vs gradient irrelevant; expect neutral (whole Chrome tree RSS, renderer/GPU process RSS, post-GC JS heap, heap peak).
- **H4 (correctness/smoke)**: same frame advance, camera, fog applies; no console errors/page errors; no `fetchErrors`; screenshots deterministic; candidate's OOG world shows the new dark fog color.

## Method (same machine, isolated fresh headless Chrome per run)

Harness: `scripts/bench-fog.mjs` (R19 harness + camera/fog instrumentation), a local proxy in the same node process: `/app.js` → arm's file (base `snapshot/app.js` or `--app <candidate>`), everything else → local upstream (spawned `serve-live.mjs` rooted at `playback/game-ui`, serving snapshot `index.html`). Proxy forwards all byte ranges, records `pageUrlGets`. One fresh `--headless=new` Google Chrome (GPU allowed, Metal) per run, fresh profile/cache in `tmp/`, 1920×1080 dpr1, `--window-size=1920,1080 --force-device-scale-factor=1 --hide-scrollbars --disable-background-timer-throttling --disable-renderer-backgrounding --disable-backgrounding-occluded-windows --disable-features=CalculateNativeWinOcclusion --remote-debugging-port=0`; **no CPU throttling**, **no `--disable-gpu`** (GPU measurement is the point; note W1's screenshot hashes came from a `--disable-gpu` pipeline and are not expected to match ours). Runs execute strictly sequentially (one Chrome at a time); before each run the harness records `loadavg`, host CPU%, swap; during the play window it samples chrome process-tree CPU from `ps -axo` at 2 Hz and `SystemInfo.getProcessInfo` (renderer/GPU/browser per-process `cpuTime`, `idleWakeupsPerSecond`) at 1 Hz. It only ever kills its own freshly spawned upstream + own profile Chrome (never other agents' processes).

Interleaving: pairs `(base, candidate)` with balanced order — odd pairs `AB` (base first), even pairs `BA` (candidate first). N pairs per arm are pre-registered below; no run is discarded unless it fails to boot (then the pair index is reused with the same order; failure is reported). A requested arm list can be extended only if the pre-registered N did not complete; extension is reported separately.

### Arm A — default playback camera (production default path)
`--frame 1200 --play-ms 30000 --speed 1`, camera `cameraReset()` = DEFAULT_CAM {u:173,v:-5,s:0.95} (no `?cam` in production). At this camera `fogHasOOG` is false → only H1/H3/H4 apply plus the background fill. Play advances the real timeline for 30 s of wall-clock animation (rAF-driven, 1×). **N = 5 pairs** (10 runs).

### Arm B — OOG reference camera (the path that exercises the change)
`--frame 6306 --play-ms 30000 --speed 1 --camera 204.58287867197785,-10.395887679807455,1.0000110678108556` (W1 ref09 camera). `fogHasOOG` true throughout (camera manual, playback does not move it) → shift + high-quality smoothing + dark OOG bytes exercised every frame. **N = 5 pairs** (10 runs).

### Diagnostics (non-gating; run only after primary arms, N=3 pairs each)
- **D1**: `fog-nosmooth` vs `fog-gated-tone-smooth` in Arm B camera. Difference = only `imageSmoothingEnabled`/quality on the fog draw → attributes any cost to smoothing (H1).
- **D2**: `fog-noshift` vs `fog-gated-tone-smooth` in Arm B camera. Difference = only the per-frame transform y offset → attributes any cost to the shift (H2).
Both variants live in `variants/`; identical sha256 to W1's `fog-gated-tone.js` (D1) / candidate−shift (D2). If time/load forces cutting diagnostics, that is stated; diagnostics never change the gate verdict.

### Smoke / determinism (separate from perf N)
- `smoke-<arm>`: `--play-ms 4000` then `--jumps 2400,4500,7430,9000` (random-access seek while playing/after pause) + default camera; report console/page errors, ST.error, frame/camera, fog counters.
- `pixels-<arm>`: playback 5 s then screenshots at specified frame/camera pairs: default cam {1200, 6306, 7413}; OOG cam {6306, 7413}. Each spec: seekFrame → camera → wait fog grid `currentCached` → waitAssets → 2 screenshots 250 ms apart (hash stability) + `#map` canvas hash. Candidate run twice independently for cross-run determinism; base once for reference. (Full-page PNGs are hashed from the screenshot bytes; we can also compare pixel differences vs base/W1 as a sanity check — quality verdict stays W1's.)
- W1 candidate screenshots are `shots/gatedtonesmooth/gatedtonesmooth-hd-NN.png`; not required to match (different GPU rasterization path).

## Metrics (per run; derived in harness and post-analysis)

- JS draw: `renderTotalMs` delta / draws count = true JS ms per draw (incl. minimap); `perf.render` (avg/min/max/p50/p90, after warmup skip 5000 ms); probe `renderTotalMs` & `renders` & fog `applies`/`fastLayersBuilt` sampled at ~1 s during play → per-draw and per-apply JS-time distributions (p50/p90 via `stats()`), multi-draw samples flagged.
- Draw count: `perf.drawsInWindow`, draws/s, `rendersInWindow` from probe.
- rAF cadence: probe `dt` between callback starts in steady window (skip first 5 s) → p50/p90/p99; observed `rendersInWindow/ms → fps`; also from `dt` sum. Note rAF is hardware-vsync/timer pacing; throttling flags above ensure ~60 Hz baseline headroom not the limiter for a ~3 ms draw.
- GPU / renderer: `SystemInfo.getProcessInfo` per-type `cpuTime` deltas over play window → rendererMs, gpuMs, browserMs; GPU-process CPU ms per 30 s, plus GPU `idleWakeupsPerSecond` mean. Host `ps`-tree cpu (our own Chrome only) as cross-check.
- Memory: whole Chrome tree RSS (sum, KB) via `ps` at beforePlay/afterPause/afterGc + **peak sampled at 1 s light `ps` tree RSS + 10 s full checkpoint during play**; renderer / GPU / browser RSS separately; renderer JS heap after CDP `HeapProfiler.collectGarbage` in `Runtime.evaluate` (`usedSize,totalSize` of `Runtime.getHeapUsage`) + `performance.memory`; DOM nodes. Sampled app counters (from `getFogState`): applies, fastLayersBuilt, fastBuildMsTotal, applyMsTotal, fetched, fetchErrors, evictions, cacheSize, bytes; plus `getState().ap` pixel budgets.
- Errors: console error/exception via CDP `Runtime.exceptionThrown` + `Runtime.consoleAPICalled(type=error)` + `Log.entryAdded`; `ST.error`; frame advance; camera enabled/manual check; fps/frames anomalies.

Host: loadavg (`uptime`) right before/after every run, host CPU% from `ps -A -o %cpu` sum, swap (`vm.swapusage`), and a note if another agent's heavy process overlaps (we do not kill them; we only record; if load1 > 40 at run start we may short-wait up to ~3 min before starting the pair, per task instructions).

## Pre-registered decision rule (fix before data)

Pair ratios: `r = candidate / base` for the same pair index & arm. For metrics where lower is better (draw ms, rAF p50/p90, cores/CPU ms, memory): ratio > 1 = candidate worse. For fps/draw-count: ratio < 1 = worse. "Consistent" = ≥ 4 of 5 pairs in the same direction (ratio sign) and all pairs non-degenerate (both values > 0).

**REGRESSION (FAIL → reject or require optimization)** if any of:
1. JS draw time: median pair ratio of `renderTotalMsPerDraw` > 1.10 AND consistent ≥4/5, in Arm A or Arm B.
2. rAF cadence: median pair ratio of steady `drawInterval p50` or `p90` > 1.10 AND consistent ≥4/5, or steady observed fps ratio < 0.95 AND consistent ≥4/5, in A or B.
3. GPU / renderer: median pair ratio of `gpuProcessMs` (per play window, SystemInfo) > 1.10 AND consistent ≥4/5, or renderer CPU ms > 1.10 consistent, in A or B. (Cross-check with `ps` tree CPU and GPU idle wakeups; a lone >10% GPU delta with p50/p90/fps flat and opposite in the other arm is reported as inconclusive-suspect, not silently ignored.)
4. Memory: median pair ratio of peak whole-tree RSS > 1.10 OR absolute increase > 64 MB AND consistent ≥4/5; or after-GC whole-tree RSS / renderer-after-GC heap same rule (>10% or >64 MB, heap >10 MB) consistent; or afterPause RSS same.
5. Fog path: `fastLayersBuilt` in candidate Arm B > 1.5× base (median) or > base + 5 per run; `fetchErrors` or `evicted` anomalies; `applies` ratio outside [0.9,1.1] (should be same draw cadence); any console/page error, ST.error, boot failure, camera mismatch, or pixel-capture instability (two 250 ms-apart screenshots differ) in candidate smoke runs.
6. Draw count / fps sanity: drawsInWindow ratio outside [0.93,1.07] consistent (a jump up = duplicated draws/work; a drop = frames skipped/long task).

**PASS**: none of 1–6. Then classify: **positive** if candidate shows a consistent (≥4/5) ≥5% improvement in at least one primary metric (draw ms, fps, GPU ms, renderer ms, memory) with no regression; otherwise **neutral**.
**Recommendation**: PASS+neutral → "performance/memory neutral; eligible to become default, conditional on W1/W2/W3 quality and visual review (not re-issued here)". PASS+positive → "eligible to become default". FAIL → "reject or optimize (name the metric + numbers); do not flip default".

Reported result will include every run's raw JSON path under `results/`, per-run load1/renderer/GPU, absolute medians, paired ratios per pair, sign counts, and the rule evaluation. Contention caveat: loadavg/host CPU recorded; if load1 > 40 during most runs, we say the gate is load-noisy and base the verdict on paired ratios + consistency only, possibly adding a short re-check window; never silently discard a high-load run.

Not in scope: production edits, shared manifest/metrics/timeline defaults, APMB64 line (`w5-r19-apmb64-gate`), quality re-derivation.

## Amendment 1 — 2026-12-22 22:26 CST (before any gate data; based on 4 dev runs only)

Dev observations (not gate data): at frame 6306 (late game, the W1 ref09 shot frame) playback advances ~104 ms/frame and fog-grid fetches fall behind (dev-cand-b2: 8 s window, 490 draws, applies +55, fetched +0, pending 78; `/api/frame` 725 KB; only ~10% of draws had a fog grid). So the original Arm B would hardly exercise the fog draw change. The OOG predicate (`fogHasOOG`) depends only on the camera, not the frame. Amended:

- **Arm B = OOG reference camera at early-game frame 1200**: `--frame 1200 --play-ms 30000 --speed 1 --camera 204.58287867197785,-10.395887679807455,1.0000110678108556` (W1 ref09 camera, manual; `fogHasOOG` true throughout). Frame 1200 keeps fetches light like Arm A so the fog grid is cached for (nearly) every draw. This is a **performance workload** exercising the candidate's OOG draw path (shift + high-quality smoothing + dark OOG bytes); it is not a W1 visual re-check (W1's ref09 image was frame 6306).
- Per-run validity check in Arm B: `fogDelta.applies / drawsInWindow ≥ 0.9` (both arms); runs below that are flagged and the reason reported. `fogDelta.fetched`/`pending` recorded.
- Diagnostics D1 (`fog-nosmooth` vs candidate) and D2 (`fog-noshift` vs candidate) use the same Arm B camera/frame (1200), N=3 pairs each, non-gating.
- Harness corrections: the light sampler is 1 Hz `ps` tree RSS (no 2 Hz `ps` CPU); upstream is `node server.mjs --port 0`; GPU/renderer CPU comes from `SystemInfo.processInfo` deltas. `proxyStats` (per-path request latency through our proxy) and `cameraAtPause` were added for diagnosis; no page-side change.
- All other arms, metrics, N and the decision rule stand as pre-registered.

## Amendment 2 (2026-12-22 ~23:45 CST, before any gate pair is run): gzip-on-the-wire delivery workaround (both arms identical)
Host loopback TCP is currently rate-limited to ~148 KB/s **per connection** (4 parallel conns = 575 KB/s aggregate; measured 23:38–23:40), and it was fast only momentarily at 23:18. Boot needs `/data/hud-players.json` 19.9 MB raw on a single connection, so without workaround boot cannot finish in the harness's 120 s ready timeout (first gate attempt gate-r1-A-base failed `timeout ready`, 23:26–23:28). Workaround applied in the gate proxy `scripts/bench-fog.mjs` (same file/behaviour for arm A and arm B, base and candidate): when the browser sends `accept-encoding: gzip`, the proxy gzips (level 4, zlib.gzipSync) text/JSON payloads — `/app.js`, `/index.html`, `/app.css`, `/ui-fonts.js`, `/api/frame`, `/data/*.json`, and `.js/.css/.svg/.txt` — and sets `content-encoding: gzip`. Bytes after decompression are byte-identical to upstream (I verified gzip round-trip); images/PNG/other binaries stream unmodified. This changes only wire transport, never app code or the measured JS draw path; it is NOT a production setting. gzip stats recorded per run in `report.proxyGzip`; `report.inputs.chromeArgs` asserted to contain explicit `--headless=new` before spawn (lead instruction). This amendment only adds the delivery workaround; arms (A early frame 1200 default camera; B frame 1200 OOG reference camera), N=5 interleaving, metrics and decision thresholds stay as in the main prereg + Amendment 1.

## Amendment 3 (2026-12-23 ~00:35 CST, before any gate pair): upstream over unix socket + brotli on the browser hop
Measured: with gzip(level 4) the proxy still had to read raw payloads from upstream over throttled loopback (world-sprites.json 16.4 s) → boot failed. Also Chrome's 6-connection pool to one origin is capped to 6 × ~148 KB/s = ~890 KB/s total on the browser hop; a 284 KB `/api/frame` payload is 39 KB gzip l4 → 20 frames/s need 786 KB/s, leaving no queuing headroom, so frame data fell behind (`dataFrame` stuck at 1200, interp `noLook` 613/613, fog applies 32/613) in dev run dev-uds-candB.
Workaround (transport only, identical for base/candidate and arm A/B):
1) upstream `server.mjs` is started with `node --import scripts/upstream-uds.mjs scripts/../server.mjs --port 0`; the preload shim redirects only its `listen()` to a unix socket `TMP/up.sock` (unix socket was measured fast: 2 MB in 10 ms) and makes `address()` report port 0 so the existing stdout URL line still matches the harness. `/data/*.json`, `/api/frame`, `/api/visibility` are then read from the unmodified server over UDS; proxy→upstream hop is no longer TCP.
2) browser hop: text/JSON payloads (same eligibility list as Amendment 2) are compressed with **brotli quality 5** when the browser advertises `br` (Chrome does: `gzip, deflate, br, zstd`), else gzip level 9. Measured on `/api/frame?i=1200` (284,016 B): gzip l4 39,345 B, gzip l9 33,253 B, br q5 29,715 B (3 ms). This keeps 20 content frames/s ≈ 594 KB/s + fog grids (~90 KB/s) inside the ~890 KB/s browser-hop budget.
No game-ui JS/CSS/data bytes change; `report.proxyGzip` records counts (brRequests etc.). Verified dev run dev-uds-candB: ready 36.4 s (was never), `/api/frame` proxy avg 5.9 ms, `/api/visibility` avg 0.87 ms, 0 console errors.

## Amendment 4 (2026-12-23 01:10 CST; after gate round 1, before rounds 2–5): playback speed 0.5× for both arms
Round 1 ran the full N=1 pair at 1× with transport workarounds (Amd 3). Result: rAF cadence fine (58.7–60 fps, p50/p90 16.7 ms both arms) but **frame-data pipeline is still transport-starved** at 1×: interp active rate A 0.369 (base) / 0.392 (cand), B 0.815 / 0.787; `dataFrame` lags `frame` (A: 1442 vs 1803 at pause); fog applies per draw A 0.34–0.38, B 0.78–0.80. Root cause measured: browser hop (Chrome 6 conns to one origin × ~148 KB/s) + 20 frames/s × 30 KB br = ~600 KB/s plus grid fetches (~3.6 KB each) + asset PNG loads; arm A's pipeline fetched only ~8 frames/s (244 `/api/frame` requests in 30 s) vs arm B 16.9/s (506).
Decision: keep the 30 s wall-clock playback and 60 fps draw cadence, but set the app's own speed control to **0.5×** (`window.__GAME_UI__.api.setSpeed(0.5)` right after `play()`, harness flag `--speed 0.5`, `report.speedSet` recorded). This halves content-frame/grid fetch demand (10 frames/s) so the look-ahead can keep up; rAF draw count (≈1800/run), per-draw JS/GPU work and the candidate's per-draw fog path exposure stay the same or increase (≈6 draws per content frame instead of 3). Both arms use the identical setting. Round 1 (1×) is reported as **preliminary / transport-starved**, not counted toward N=5; gate rounds 1–5 are re-run at 0.5×.
