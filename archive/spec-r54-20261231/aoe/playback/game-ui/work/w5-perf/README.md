# W5 perf bench（只读审计的实验区）

- `app.snapshot.js`：2026-12-22 01:16 的 `playback/game-ui/public/app.js` 只读快照（sha256 `8552843a…`）。`snapshot/` 是同日 index.html/app.css 快照。
- `bench.mjs`：独立上游 + 快照代理 + 全新 headless Chrome CDP；不读 `public/app.js`，不写生产文件，不切换默认服务。详见 `../../../engine-spec/W5-PERF-AUDIT-2026-12-22.md`。
- `variants/`：在快照上生成的实验变体（phases、minimap-phases、minimap-cache、minimap-cache-prefetch、minimap-pathcache）。`recommended-minimap-pathcache.patch` 是推荐补丁草案（相对快照，未应用）。
- `results/`：每次运行的 JSON、日志与截图。`baseline*.json` 为原样快照；`minimap-pathcache.json` 为推荐草案；`minimap-cache*.json` 为整层缓存对照。

从 `playback/game-ui` 运行：

```bash
node work/w5-perf/bench.mjs --label baseline --shot work/w5-perf/results/shot-baseline.png
node work/w5-perf/bench.mjs --label minimap-pathcache \
  --app work/w5-perf/variants/minimap-pathcache.js \
  --shot work/w5-perf/results/shot-pathcache.png
node work/w5-perf/bench.mjs --label phases --app work/w5-perf/variants/phases.js
node work/w5-perf/bench.mjs --label minimap-phases --app work/w5-perf/variants/minimap-phases.js
```

指标与门槛（含 `activePaintRate` 公式、建议阈值、方差注意事项）见审计文档 §6。`bench.mjs` 会剥离 shell 的 `http_proxy/NODE_USE_ENV_PROXY`（否则 Node WebSocket 连 127.0.0.1 会挂起）；每个 arm 用全新 Chrome profile 与全新上游，报告写到 `results/<label>.json`，进程结束会 `process.exit`。

## 第二轮（P1 合入，2026-12-22 01:42–01:54；P2 状态已被第三轮取代）

- `app.before-p1.js` = 改动前 `public/app.js` sha256 `6bd100c8…`（含 `?grade` opt-in）。
- `app.after-p1.js` = 第二轮结束时 `public/app.js` sha256 `f6e4a11a442a6ae6a84b300f885e7a1d4c471ef9b3b55b85a2b50b8009331bf6`（含 P1 Path2D 缓存 + `renderTotalMs`/`minimapMs` 计时字段；`?grade` 块未改），现为 **P1-only 回滚快照**。第二轮结束时未合入 P2。
- `variants/instrumented-before.js` = 6bd100c8 + 仅计时字段（无缓存），用于证明旧 `renderMs` 漏掉 minimap（旧 10.73ms/draw vs 真总 478.97ms/draw，N=5 中位）。
- `variants/after-p1-prefetch200.js` = P1 + P2 预测预取（`tick()` 预取到 target+200ms）；P2 N=5：active 100%、rAF p50 83.4ms、6s draws 71、真 draw 10.69ms、截图 sha `a7107063…`；相比 P1-only 是 active/吞吐取舍；第二轮结束时未合入，**第三轮已采纳并逐字节合入**（见下）。`after-p1-prefetch{100,150,300}.js` 为 lead 扫描变体（100/300 已 smoke，150 未运行）。
- 结果：`results/before-p1-r{1..5}.json`、`before-p1-instr-r{1..5}.json`、`after-p1-r{1..5}.json`、`p2-prefetch200-r{1..5}.json`、`grade-{warm,warm86m4}-{before,after}.json`、`summary-p1-p2.json`；截图 `results/shot-*.png`（默认模式全部 `a7107063…`，grade warm `dec7eb6a…`，grade warm86m4 `119e5481…`，前后一致）。完整表格与限制见 `playback/engine-spec/W5-PERF-AUDIT-2026-12-22.md` §9。
- 当前 `bench.mjs` 默认 `--app work/w5-perf/app.before-p1.js`；`--query '?grade=warm'` 可测 grade；报告 `render.trueDrawMsPerDraw`/`legacyRenderMsPerDraw`/`minimapMsPerDraw` 为新增真实耗时字段。`app-p1.diff` 是 before→after 的统一 diff。

## 第三轮（最终，P1 + P2 adopted，2026-12-22 01:56–02:00）

- **最终 `public/app.js` sha256 = `67945546f661db5e2bf71ac13d69e16ea611c44556b9f5efdb9cf8eca2c2104c`**（2661 行），与 `work/w5-perf/app.p1p2.js` 和 N=5 验证过的 `variants/after-p1-prefetch200.js` 逐字节一致；`node --check` 通过。仅新增 `tick()` 内 P2 预取 hunk（`public/app.js:1715-1716`，含注释 `:1708-1714`），P1、计时字段、`?grade` 块全部保留。`app-p1p2.diff` = after-p1 → final 的统一 diff。
- 评审裁决（lead m00389）：P2 采纳为默认，用 rAF p50 66.7→83.4ms、draws 88→71、真 draw 2.14→10.69ms 换 active 2.9%→100%、原生 tint 覆盖 ~157→~2000 calls/6s；相对 P1 前基线（4 draws、真 draw 478.97ms、rAF 500ms）整体大幅改善，且真 draw <16.7ms 帧预算。非 P1-only 的严格 Pareto，是明确接受的权衡（约 12 FPS headless 调度，不是 60 FPS）。
- 最终 smoke（`results/final-p1p2-*.json` 及同名 `.clean.json`，clean 版修复了被外部进程注入破坏的 `inputs.app` header，其余指标未改）：默认完整 rerun draws 71、active 67/67=100%、rAF p50 83.4 / p90 100ms、真 draw 10.62ms、minimap 0.15ms、截图 `a7107063…`、0 error；`?grade=warm` smoke draws 60、active 51/55=92.7%、rAF p50 100ms、真 draw 87.39ms、截图 `dec7eb6a…`、0 error。首次默认 smoke 被外部干扰截断（4 draws、3/3 active、同截图、0 error），保留但不作吞吐证据。
- 汇总 `results/summary-final-p1p2.json`；完整最终状态、权衡表、限制见 `playback/engine-spec/W5-PERF-AUDIT-2026-12-22.md` §10。未改 index.html/CSS/renderer/timeline/默认服务。
