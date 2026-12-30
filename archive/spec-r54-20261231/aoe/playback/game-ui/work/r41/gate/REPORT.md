# R41 新默认回归门与性能门报告（r41-gate-default）

日期：2026-12-28 05:24–05:58（Asia/Shanghai）。工作目录：`playback/game-ui/work/r41/gate/`。

测试对象：`playback/game-ui/public/`，即 R40 晋升后的**当前正式默认**。app.js `dc5121da984c3cff4536f6808ed808e717d88263a1cb13b987d37306dd0fcb6b`（400086 B）、app.css `868f40f1c0d7f4b9e770a0aa8fe4a923e070c1b0158c9c5c3eeea0ac5b3074a3`（29308 B）、index.html `cb6193d9a2af76d648ecbc9b67ca26c7eb9e0489c0a0a02b52f2fd3164b05d61`（20586 B）。

## 1. 结论

**通过，无新失败项。** 在 dc5121da 默认字节上，r39 冒烟 36/36、r40 交互探针 13/13、音频浏览器冒烟 27/27、开关矩阵 18/18、18 帧抓图 18/18（零错误、零异常）、单元测试 37/37 + 14/14 + 16/16、完整性校验（0 坏 0 缺 未覆盖 0）、实服三文件哈希核对一致，全部通过。

性能：与晋升前默认 0e12652b 做交错背靠背 A/B 共 4 个配对（分两批，每批 2 轮，每臂每轮 45 s 墙钟），**无性能回退**。新默认稳态帧率 58.51–59.11 fps（均值 58.89），基线 58.67–59.32 fps（均值 58.97），配对差均值 −0.08 fps（范围 −0.45…+0.42，在噪声内）；真实绘制耗时新默认 6.991–7.273 ms（均值 7.104）对基线 7.735–8.114 ms（均值 7.953），4 个配对全部新默认更低（配对均值 −0.848 ms，−0.744…−0.934）。两臂 p50/p90 均为 16.7 ms、p99 均为 16.8 ms；无控制台错误、无崩溃。

18 帧抓图与 R40 merge 候选快照抓图逐张 sha256 相同（18/18），说明当前默认输出与 merge 记录一致。

局限与未测项见 §9。

## 2. 实服 54420 与哈希核对

`scripts/live_check.mjs`（05:28）取回 54420 的 `/app.js`、`/app.css`、`/index.html`（均 HTTP 200，大小 400086 / 29308 / 20687），与 `public/` 磁盘文件逐字节一致；`/` 返回 200。结果：`results/live-hashes.json`、`logs/live-hashes.log`。

快照来源与哈希（`results/snapshot-provenance.json`）：

- `tmp/snap-default`：`public/` 全量副本（`cp -cR`），app.js/app.css/index.html 与 public 逐字节一致；各门禁结果 JSON 内 `hashes.snapshot/app.js` 也是 dc5121da。
- `tmp/snap-base`：`work/r40/audio-volume/snap`（晋升前 public 0e12652b 全量快照）副本；其 app.js `0e12652b…`、app.css `097e7f91…`、index.html `cda778cb…`，与 `work/r40/merge/backup/` 对应文件逐字节一致。
- `cand/app.js`：当前默认 app.js 的证据副本（供时代条、资源条单元测试读取），sha256 = dc5121da。

## 3. 回归门禁结果表

全部在 dc5121da 快照上实测（`tmp/snap-default`，经 harness 私有的临时 server.mjs + loopback 传输提供，脚本 `scripts/`）。

| 门禁 | 要求 | 结果 | 时间 | 结果 JSON | 日志 | 图/证据 |
|---|---|---|---|---|---|---|
| r39 冒烟（真鼠标/真键盘） | 36 项 | **36/36 PASS**，0 FAIL、0 N/A；0 异常、0 控制台错误、0 HTTP 错误、0 网络失败 | 05:29–05:30 | `results/r41-smoke-default.json` | `logs/r41-smoke-default.log` | `shots/r39-smoke-snap-default-final.png` |
| r40 交互探针（折叠/展开按钮、命令网格、点击音） | 13 项 | **13/13 PASS** | 05:30 | `results/r41-ctl-probe-default.json` | `logs/r41-ctl-probe-default.log` | `shots/r40-ctl-f7419.png` |
| 音频浏览器冒烟（音量滑杆、RTPC、点击音表） | 27 项 | **27/27 PASS** | 05:30–05:31 | `results/r41-av-smoke-default.json` | `logs/r41-av-smoke-default.log` | `shots/r40-av-smoke-snap-default-final.png` |
| 开关/回退矩阵 | 18 项 | **18/18 PASS**；13 个页面变体全部 0 控制台错误/异常/日志错误/HTTP 错误/网络失败 | 05:31–05:33 | `results/r41-flags-default.json` | `logs/r41-flags.log` | `shots/flags-r40/d-*.png`（13 张） |
| 18 帧抓图 | 18 帧、零错误零异常 | **18/18 通过**，`ok=true`；18 条记录实际帧与预期播放/暂停态一致；657 请求/657 响应，HTTP 错误 0、失败 0、异常 0、控制台错误 0、日志错误 0；服务端 app 与磁盘一致 | 05:34–05:35 | `results/r41-capture-default.json` | `logs/r41-capture-default.log` | `shots/cand/cand-hd-01..18.png` |
| 音频单元测试 | 37 | **37/37 PASS** | 05:34 | `results/unit.json` | `logs/unit-audio.log` | — |
| 时代条单元测试 | 16 | **16/16 PASS** | 05:34 | `results/unit-report.json` | `logs/unit-agebar.log` | — |
| 资源条单元测试 | 14 | **14/14 PASS** | 05:34 | `results/unit-counters.json` | `logs/unit-counters.log` | — |
| 完整性校验 | 0 坏 0 缺 未覆盖 0 | **OK**：evidence 159 条 0 坏 0 缺；deliverables 3454 条 0 坏 0 缺；覆盖文件 140979，未覆盖（非 work）0 | 05:35 | `logs/verify-hashes.txt` | 同左 | — |
| 实服哈希核对 | 三文件一致 | **一致**（200，字节数与 sha256 同磁盘） | 05:28 | `results/live-hashes.json` | `logs/live-hashes.log` | — |

汇总文件：`results/gate-summary.json`（9 项门禁 pass/total/ok + 性能汇总 + 未测项）。其中记录 18 帧抓图 sha256 与 `work/r40/merge/results/capture-merge-default.json` 的候选记录逐张相同（18/18）。

门禁结果 JSON 内的目标哈希（冒烟、探针、音频冒烟、抓图、性能四类均记录）：app.js dc5121da…、app.css 868f40f1…、index.html cb6193d9…。

## 4. 性能背靠背 A/B

### 4.1 方法

- 臂定义：**new** = `tmp/snap-default`（dc5121da，晋升后默认）；**base** = `tmp/snap-base`（0e12652b，晋升前默认；与 `work/r40/merge/backup` 一致）。
- 工具：`scripts/bench.mjs`（沿用 merge 的 R32 perf harness；`--mode headless --play-ms 45000 --sample-ms 0`），同一帧 1200 起播，1920×1080、DPR 1、相同参数；一次只运行一个 Chrome；每轮交替顺序（批内 r1 先 new 后 base，r2 先 base 后 new），臂间间隔 6 s。
- 运行：`scripts/bench_ab_r41.sh` 两次（`PREFIX=r41-gate`、`PREFIX=r41-gate2`），批次间隔约 1 分钟；`PLAY_MS=45000 ROUNDS=2`。共 4 个配对 = 8 次运行。
- 汇总：`scripts/summarize_bench_r41.mjs` → `results/bench-ab-summary.json`、`logs/summarize-bench.txt`。
- 内存门：脚本 `wait_free` 要求空闲内存 ≥ 300 MB 且无其他 bench/capture/smoke 进程才开跑；实际起跑时 free_mb 575–2639。

### 4.2 逐次结果

| 批次/配对 | 臂 | 文件 | 稳态 fps | p50 / p90 / p99 (ms) | 最大间隔 (ms) | >100 ms 数 | 真实绘制 (ms/次) | 小地图 (ms/次) | 绘制次数/秒 | activePaint | activeRaf | 页面窗口 (s) | 起止负载 | 控制台错误 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| batch1-r1（new 先） | new | r41-gate-new-r1 | 59.11 | 16.7 / 16.7 / 16.8 | 316.7 | 1 | 7.273 | 1.834 | 58.18 | 0.9961 | 0.9968 | 26.64 | 3.98→8.06 | 0 |
| batch1-r1 | base | r41-gate-base-r1 | 59.32 | 16.7 / 16.7 / 16.8 | 366.6 | 1 | 8.114 | 1.839 | 59.39 | 0.9950 | 0.9986 | 37.18 | 7.90→6.32 | 0 |
| batch1-r2（base 先） | base | r41-gate-base-r2 | 58.67 | 16.7 / 16.7 / 16.8 | 300.1 | 2 | 8.014 | 1.841 | 58.88 | 0.9977 | 0.9977 | 29.11 | 6.22→5.26 | 0 |
| batch1-r2 | new | r41-gate-new-r2 | 59.09 | 16.7 / 16.7 / 16.8 | 366.6 | 1 | 7.080 | 1.839 | 57.94 | 0.9945 | 0.9951 | 28.20 | 6.37→4.22 | 0 |
| batch2-r1（new 先） | new | r41-gate2-new-r1 | 58.51 | 16.7 / 16.7 / 16.8 | 333.3 | 2 | 7.073 | 1.841 | 58.74 | 0.9971 | 0.9965 | 29.15 | 5.64→5.82 | 0 |
| batch2-r1 | base | r41-gate2-base-r1 | 58.96 | 16.7 / 16.7 / 16.8 | 383.4 | 1 | 7.947 | 1.878 | 57.92 | 0.9974 | 0.9980 | 26.43 | 5.51→3.73 | 0 |
| batch2-r2（base 先） | base | r41-gate2-base-r2 | 58.94 | 16.7 / 16.7 / 16.8 | 366.6 | 1 | 7.735 | 1.793 | 57.64 | 0.9945 | 0.9938 | 25.10 | 3.63→4.86 | 0 |
| batch2-r2 | new | r41-gate2-new-r2 | 58.86 | 16.7 / 16.7 / 16.8 | 383.3 | 1 | 6.991 | 1.844 | 57.40 | 0.9958 | 0.9958 | 24.74 | 4.63→3.85 | 0 |

原始 JSON：`results/r41-gate-{new,base}-r{1,2}.json`、`results/r41-gate2-{new,base}-r{1,2}.json`；运行日志 `logs/r41-gate-new-r1.log` 等 8 份、`logs/bench-ab-r41.log`、`logs/bench-ab-r41-batch2.log`。

### 4.3 汇总与结论

| 指标 | new（4 次） | base（4 次） | 配对差 new−base（4 个配对） |
|---|---|---|---|
| 稳态帧率（fps） | 均值 58.89（58.51–59.11） | 均值 58.97（58.67–59.32） | 均值 −0.08（范围 −0.45…+0.42；4 个配对差：−0.08、−0.45、+0.42、−0.21） |
| 真实绘制耗时（ms/次） | 均值 7.104（6.991–7.273） | 均值 7.953（7.735–8.114） | **均值 −0.848（4/4 全为负；−0.744…−0.934）** |
| 小地图绘制（ms/次） | 均值 1.840（1.834–1.844） | 均值 1.838（1.793–1.878） | 均值 −0.001（噪声内） |
| 帧间隔 p50 / p90 / p99 | 16.7 / 16.7 / 16.8 | 16.7 / 16.7 / 16.8 | 相同 |
| 绘制次数/秒 | 均值 58.07 | 均值 58.46 | — |
| activePaintRate | 0.9945–0.9971 | 0.9945–0.9977 | 相同档位 |
| 控制台错误/崩溃 | 0 | 0 | — |

结论：**没有发现 dc5121da 晋升带来的性能回退**；帧率两臂均在 58.5–59.3 fps（受主机负载影响的稳态），差值在 ±0.5 fps 噪声内；真实绘制耗时新默认在全部 4 个配对中稳定低约 0.7–0.9 ms，与 R40 merge 记录（候选 7.02–7.20 ms 对 public 7.96–8.08 ms）方向一致。

说明：本轮主机负载较高（loadavg 3.6–8.6 起，20+ 进程环境），每臂墙钟 45 s 但页面时钟窗口只有 24.7–37.2 s（页面内 rAF 停顿导致，两臂都出现 1–2 个 300 ms 级间隔；与 R40 gate/merge 记录同性质）。因此 fps 绝对值只作相对对照，不作绝对承诺；两臂交错 + 4 个配对抵消同窗漂移。`pageWindowMs` 等字段均保留在 JSON 中。

## 5. 完整性

`scripts/verify-hashes.mjs`（game-ui/scripts/）输出并保存 `logs/verify-hashes.txt`（退出码 0）：

- evidence/SHA256SUMS：159 条，坏 0，缺 0
- deliverables-sha256.txt：检查 3454 条，坏 0，缺 0
- coverage：files=140979，未覆盖（非 work）0
- 结论行：`OK: all hashes match and all deliverables/evidence are covered`

未修改 `public/`；收尾复核 public 三文件哈希仍为 dc5121da / 868f40f1 / cb6193d9。

## 6. 18 帧抓图与既有记录对照

- `results/r41-capture-default.json`：`ok=true`，18 条记录，每条 frame=spec 帧、playing/paused 态与预期一致、`failuresSoFar=0`；网络 657 请求 / 657 响应，HTTP 错误 0、失败 0、取消 0、异常 0、控制台错误 0、日志错误 0。
- 18 张 PNG：`shots/cand/cand-hd-01.png … cand-hd-18.png`（合计约 54 MB，单张 sha256 记在 JSON）。
- 与 `work/r40/merge/results/capture-merge-default.json` 的 cand 记录逐张比较：18/18 sha256 相同（`results/gate-summary.json` 的 `captureVsR40Merge`）。说明晋升前后与 merge 时抓图字节一致，无像素变化。

## 7. 开关矩阵覆盖（18/18 PASS）

沿用 merge 版 `scripts/probe_merge_flags.mjs`：默认 `r38Exact=true`、`?hpcolor=fit`、默认血条色 `#4a79d0`（alpha 128，inferred=false）、`?hpclassic=1`（绿填充/红槽）、`?camlin=1`、`?camlegacy=1`、默认相机跟随录像且 camSmooth=true、`?mainmenu=0`、`?r38=0` 回退、`?r38=1`、`?r38=1&r39cache=0`、`?hudfix=all`、`?agefit=1`（旧拟合无效，与默认同）、`?speedfit=1` 等；全页面零错误。结果：`results/r41-flags-default.json`；日志 `logs/r41-flags.log`；截图 `shots/flags-r40/d-*.png`。

## 8. 是否有 CDP ws 失败/重试

全程 13 次浏览器运行（冒烟/探针/音频冒烟/开关/抓图 5 次 + 8 次 bench）均一次通过，无 `cdp ws not open`、无内存杀进程、无重试。日志中 grep `FAIL`、`FATAL`、`ws not open` 均 0 命中（除说明文字外）。

## 9. 未测 / 边界（如实记录）

- 本轮按任务要求只跑上述门禁；**未**运行 C3 统一交互探针（107 项）/ ORDER 11 项、rules 规则机检、独立静态检查（仅既有脚本语法层面未另做）、SSIM 与参考界面逐项对照。账本如需这些项应按 NOT_RUN 记 0。
- 性能依赖主机负载：低负载干净窗口未取得，fps 绝对值仅在本轮负载窗口内可比；无回退结论只对两臂相对比较成立。
- `?agefit=1` 是 R39 起即失效的旧开关（行为同默认），不属新回归；已在矩阵中确认。
- 其余逻辑/渲染差异判定不在本门禁范围（见各方向 REPORT 与 R40 逻辑验收台账）。

## 10. 临时文件清理

收尾时 `lsof +D tmp` 无占用；无本目录残留的 Chrome/bench 进程。已删除 `work/r41/gate/tmp/` 全部临时内容（`du -sk` 合计约 1,604,804 KB ≈ 1.53 GB）：`tmp/bench/`（8 次 bench 的 Chrome 用户数据/缓存，816 MB）、`tmp/chrome/`（45 MB）、`tmp/chrome-r30/`（176 MB，抓图/冒烟/探针 profile）、`tmp/snap-default/` 与 `tmp/snap-base/`（各 277 MB 快照副本）、`tmp/snap-cand` 符号链接。`tmp/` 保留为空目录。

保留：`REPORT.md`、`scripts/`、`results/`、`logs/`、`shots/`（18 帧 + 13 张开关图 + 3 张冒烟/探针图）、`cand/app.js`（默认 app.js 证据副本）。清理记录见本目录 `CLEANUP-LOG.md` 与 `work/CLEANUP-LOG.md`。

约束遵守：未改动 `public/`、`server.mjs`；未 git 提交/推送；未删除任何非临时文件；未启动原版游戏或 Capture Age。

## 11. 复现

在 `playback/game-ui/work/r41/gate/` 下，Node 为 `/Users/yangjunmin/.local/opt/node-v26.13.1-darwin-arm64/bin/node`：

- 快照：`cp -cR ../../../public tmp/snap-default`；`cp -cR ../../r40/audio-volume/snap tmp/snap-base`；`ln -s snap-default tmp/snap-cand`；`cand/app.js` 为 public/app.js 副本。
- 门禁：`R30_MIN_FREE=600 node scripts/r39_smoke.mjs --snap tmp/snap-default --out r41-smoke-default`；`probe_r40_ctl.mjs --snap tmp/snap-default --out r41-ctl-probe-default`；`r40_av_smoke.mjs --snap tmp/snap-default --out r41-av-smoke-default`；`probe_merge_flags.mjs --snap tmp/snap-default`（写 `results/merge-flags.json`，本次另存/命名为 `results/r41-flags-default.json`）；`capture_merge.mjs --variants cand --out results/r41-capture-default.json`。
- 单元：`node scripts/unit.mjs`、`unit_audio.mjs`（读 `tmp/snap-cand`）、`unit_counters.mjs`（读 `cand/app.js`）。
- 性能：`PLAY_MS=45000 ROUNDS=2 bash scripts/bench_ab_r41.sh`，再 `PREFIX=r41-gate2 PLAY_MS=45000 ROUNDS=2 bash scripts/bench_ab_r41.sh`；`node scripts/summarize_bench_r41.mjs`。
- 汇总：`node scripts/make_gate_summary.mjs`；实服核对：`node scripts/live_check.mjs`；完整性：`node ../../../scripts/verify-hashes.mjs > logs/verify-hashes.txt`。
