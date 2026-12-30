# R42 门禁准备报告（r42-gate：当前默认回归门 + 性能对照 + 合并门脚本就绪）

日期：2026-12-28 07:34–08:27（Asia/Shanghai）。工作目录：`playback/game-ui/work/r42/gate/`。

测试对象：`playback/game-ui/public/`，即 R41 晋升后的当前正式默认。app.js `d5f8f71ff869441d9f5de3d469024d8b34ecd1707f931d0e721b44680c04e4f7`（408108 B）、colorlight.js `8a22c920201ddb16a71c67c3925e6025a656be2220b73965a6d4a8a3be126d81`（32653 B）、index.html `ecaba693188a3d1f8facaa553f5c2b48d40d8cea035a3da92f0be9b654457b15`（21798 B）、app.css `868f40f1c0d7f4b9e770a0aa8fe4a923e070c1b0158c9c5c3eeea0ac5b3074a3`（29308 B）。与 `work/r41/merge/PROMOTION.md` 记录逐字节一致，全程未修改 `public/`（收尾复核哈希不变）。

## 1. 结论

**通过，无新失败项；R42 合并门已就绪。** 在 d5f8f71f 默认字节上，冒烟 36/36、R40 交互探针 13/13、音频浏览器冒烟 27/27、开关矩阵 18/18、界面人脸探针 9/9、`?terlayer` 开关探针 4/4、18 帧抓图 18/18（零错误、零异常）、单元测试 37/37 + 16/16 + 14/14、完整性校验（0 坏 0 缺 未覆盖 0）、实服四文件哈希核对一致，全部通过。与 R41 晋升前默认 dc5121da 交错背靠背 A/B 共 4 个配对（2 批 × 2 轮，每臂 45 s 墙钟）：帧率两臂都在 56–60 fps，绘制耗时均值 7.213 对 7.217 ms（配对均值 −0.004 ms），**无性能回退**；常驻内存 +约 290–480 MB，与 R41 晋升记录（地形图层贴图代价）一致，不是本轮新增。

18 帧抓图与 R41 merge 候选记录逐张 sha256 相同（18/18），说明晋升后输出与 merge 时一致。

给 R42 各方向合并用的门禁脚本 `scripts/merge_gate.sh` 已写好并做语法检查（`bash -n` 通过）；**尚未端到端实跑**（本轮没有合并后的候选快照），首次使用时应先看它的 `logs/<tag>-chain.log`。

局限、测量假象（见 §4.4）与未测项见 §9。

## 2. 实服 54420 与哈希核对

`scripts/live_check_r42.mjs`（07:50）取回 54420 的 `/app.js`、`/colorlight.js`、`/index.html`、`/app.css`（均 HTTP 200，大小 408108 / 32653 / 21798 / 29308），与 `public/` 磁盘文件逐字节一致；`/` 返回 200。结果 `results/live-hashes.json`、`logs/live-hashes.log`。

快照来源与哈希（`results/snapshot-provenance.json`，`scripts/provenance.mjs`，全部 MATCH）：

- `tmp/snap-default`：`public/` 全量副本（`cp -cR`），四文件与 public 逐字节一致；各门禁结果 JSON 内 `hashes.snapshot/app.js` 也是 d5f8f71f。
- `tmp/snap-base`：晋升前默认快照，app.js = `work/r41/merge/backup/app.dc5121da.pre-r41.js`（dc5121da）、colorlight.js = `…/colorlight.705f9bad.pre-r41.js`（705f9bad）、index.html = `…/index.cb6193d9.pre-r41.html`（cb6193d9）、app.css = public 的 868f40f1；逐字节一致。
- `cand/app.js`：当前默认 app.js 的证据副本（供时代条、资源条单元测试读取），sha256 = d5f8f71f。
- 收尾复核（08:25）：public 四文件哈希与开工时相同，mtime 仍为 06:18（app.css 05:12）。

## 3. 回归门禁结果表

全部在 d5f8f71f 快照上实测（`tmp/snap-default`，经 harness 私有临时 server + loopback 传输提供，脚本 `scripts/` 沿用 work/r41/merge/scripts；新写 `waitrun.sh` 做空闲内存与互斥等待）。

| 门禁 | 要求 | 结果 | 时间 | 结果 JSON | 日志 |
|---|---|---|---|---|---|
| r39 冒烟（真鼠标/真键盘） | 36 项 | **36/36 PASS**；0 异常、0 控制台错误、0 日志错误、0 HTTP 错误、0 网络失败 | 07:45:29–07:46:50 | `results/r42-smoke-default.json` | `logs/r42-smoke-default.log` |
| r40 交互探针 | 13 项 | **13/13 PASS** | 07:47:11–07:47:33 | `results/r42-ctl-default.json` | `logs/r42-ctl.log` |
| 音频浏览器冒烟 | 27 项 | **27/27 PASS** | 07:47:33–07:48:10 | `results/r42-av-default.json` | `logs/r42-av.log` |
| 开关/回退矩阵 | 18 项 | **18/18 PASS**（结果另存 `r42-flags-default.json`，原文件 `merge-flags.json` 同内容） | 07:48:10–07:50:34 | `results/r42-flags-default.json` | `logs/r42-flags.log` |
| 界面人脸/原文字符串探针 | 9 项 | **9/9 PASS** | 07:50:36–07:50:58 | `results/r42-hudfaces-default.json` | `logs/r42-hudfaces.log` |
| `?terlayer` 开关探针 | 4 项 | **4/4 PASS** | 07:51:08–07:51:30 | `results/r42-terlayer-default.json` | `logs/r42-terlayer.log` |
| 18 帧抓图 | 18 帧、零错误零异常 | **18/18 通过**，`ok=true`；每帧 frame 与 specs18 相同、每帧播放/暂停态与预期一致（hd-01..08 playing、hd-09..18 paused），failuresSoFar 全 0；663 请求/663 响应，HTTP 错误 0、失败 0、取消 0、异常 0、控制台错误 0、日志错误 0 | 07:51:31–07:52:51 | `results/r42-capture-default.json` | `logs/r42-capture.log` |
| 音频单元测试 | 37 | **37/37 PASS** | 07:47:29 | `results/unit.json` | `logs/unit-audio.log` |
| 时代条单元测试 | 16 | **16/16 PASS** | 07:47:29 | `results/unit-report.json` | `logs/unit-agebar.log` |
| 资源条单元测试 | 14 | **14/14 PASS** | 07:47:29 | `results/unit-counters.json` | `logs/unit-counters.log` |
| 完整性校验 | 0 坏 0 缺 未覆盖 0 | **OK**：evidence 159 条 0 坏 0 缺；deliverables 3454 条 0 坏 0 缺；覆盖文件 109506，未覆盖（非 work）0 | 07:47:56 | `logs/verify-hashes.txt` | 同左 |
| 实服哈希核对 | 四文件一致 | **一致**（均 200，字节数与 sha256 同磁盘） | 07:50:29 | `results/live-hashes.json` | `logs/live-hashes.log` |

汇总文件 `results/gate-summary.json`（`scripts/make_gate_summary_r42.mjs`）：11 项门禁全部 `ok=true`；`captureVsR41Merge` 18/18；含性能汇总与未测项。各门禁结果 JSON 内目标哈希均为 d5f8f71f（app.js）/ 868f40f1（app.css）/ ecaba693（index.html）。所有门禁的网络请求数（responses）：冒烟 1801、交互探针 587、音频冒烟 722、开关矩阵 3562、人脸探针 474、terlayer 508；全部零失败。

过程说明：`scripts/waitrun.sh` 会等待空闲内存 ≥ 200 MB 且没有其他 harness 浏览器进程。首次直接调用冒烟（不经 waitrun）时 harness 的内存门拒绝启动两次（运行输出为 `MEM_GATE: free memory before Chrome 123 MB < 200 MB`、`180 MB < 200 MB`；refused 结果文件随后被成功运行覆盖，保留的结果 JSON 中已看不到；拒启记录只在本会话过程日志里，未单独留档）。改用 waitrun 后在空闲 974 MB 时启动，一次通过（结果 JSON 的 preflight.memBeforeChrome = 715）。这两次不算失败，只是内存门按设计拦截。

## 4. 性能背靠背 A/B

### 4.1 方法

- 臂定义：**new** = `tmp/snap-default`（d5f8f71f，当前默认）；**base** = `tmp/snap-base`（dc5121da，R41 晋升前默认，与 `work/r41/merge/backup` 一致）。
- 工具：`scripts/bench.mjs`（沿用 R41 gate 的 harness；`--mode headless --play-ms 45000 --sample-ms 0`），同一帧 1200 起播，1920×1080、DPR 1；一次只运行一个 Chrome；批内交替顺序（r1 先 new 后 base，r2 先 base 后 new），臂间间隔 6 s。
- 运行：`scripts/bench_ab_r42.sh` 两次（`PREFIX=r42-gate` 第一批 07:55:28–08:02:19；`PREFIX=r42-gate2` 第二批 08:03:32–08:10:27），`PLAY_MS=45000 ROUNDS=2`。共 4 个配对 = 8 次运行，全部 rc=0、一次通过。
- 汇总：`scripts/summarize_bench_r42.mjs` → `results/bench-ab-summary.json`、`logs/summarize-bench.txt`；逐次表格见 `logs/bench-rows.txt`、`results/bench-rows.json`。
- 内存门：`wait_free` 要求空闲内存 ≥ 300 MB 且无其他 harness 进程；`R30_MIN_FREE=300`。日志 `logs/bench-ab-r42-batch1.log`、`batch2.log` 中无 WAIT_FREE 超时、无 SKIP、无重试。

### 4.2 逐次结果

| 批次/配对 | 臂 | 文件 | 稳态 fps | p50 / p90 / p99 (ms) | 最大间隔 (ms) | >100 ms 数 | 真实绘制 (ms/次) | 小地图 (ms/次) | 绘制次数/秒 | activePaint | 页面窗口 (ms) | 起止负载 | RSS afterGc (MB) | 控制台错误 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| batch1-r1（new 先） | new | r42-gate-new-r1 | 59.27 | 16.7 / 16.7 / 16.8 | 283.3 | 1 | 7.146 | 1.823 | 58.34 | 0.9899 | 27234.7 | 3.29→3.9 | 2034.6 | 0 |
| batch1-r1 | base | r42-gate-base-r1 | 59.01 | 16.7 / 16.7 / 16.8 | 333.3 | 1 | 7.046 | 1.844 | 58.16 | 0.9908 | 24364.2 | 3.75→3.55 | 1686.6 | 0 |
| batch1-r2（base 先） | base | r42-gate-base-r2 | 56.18 | 16.7 / 16.7 / 16.8 | 1316.7 | 2 | 7.091 | 1.838 | 56.77 | 0.9807 | 30138.5 | 3.59→8.02 | 1738 | 0 |
| batch1-r2 | new | r42-gate-new-r2 | 58.51 | 16.7 / 16.7 / 16.8 | 316.7 | 2 | 7.2 | 1.835 | 58.73 | 0.9901 | 29131.8 | 7.45→18.05 | 2020.8 | 0 |
| batch2-r1（new 先） | new | r42-gate2-new-r1 | 58.53 | 16.7 / 16.7 / 16.8 | 333.4 | 2 | 7.318 | 1.874 | 58.72 | 0.9842 | 30159.3 | 10.45→8.3 | 1545 | 0 |
| batch2-r1 | base | r42-gate2-base-r1 | 58.63 | 16.7 / 16.7 / 16.8 | 300 | 2 | 7.485 | 1.916 | 58.84 | 0.9977 | 29791.8 | 7.41→11.75 | 1745.9 | 0 |
| batch2-r2（base 先） | base | r42-gate2-base-r2 | 58.89 | 16.7 / 16.7 / 16.8 | 349.9 | 1 | 7.247 | 1.88 | 57.67 | 0.9889 | 24936.7 | 10.32→9.17 | 1478.7 | 0 |
| batch2-r2 | new | r42-gate2-new-r2 | 60 | 16.7 / 16.7 / 16.8 | 16.8 | 0 | 7.187 | 1.805 | 59.97 | **0.8188**（见 §4.4） | 45008.5 | 8.83→5.37 | 2086.3 | 0 |

原始 JSON：`results/r42-gate-{new,base}-r{1,2}.json`、`results/r42-gate2-{new,base}-r{1,2}.json`；运行日志 `logs/r42-gate-new-r1.log` 等 8 份。所有运行 fatal=null、error 0；两臂 app hash 分别为 d5f8f71f / dc5121da，css 868f40f1，index 分别为 ecaba693 / cb6193d9。

### 4.3 汇总与结论

| 指标 | new（4 次） | base（4 次） | 配对差 new−base（4 个配对） |
|---|---|---|---|
| 稳态帧率（fps） | 均值 59.078（58.51–60） | 均值 58.177（56.18–59.01） | 均值 +0.90（−0.10…+2.33；差值 +0.26、+2.33、−0.10、+1.11） |
| 真实绘制（ms/次） | 均值 7.213（7.146–7.318） | 均值 7.217（7.046–7.485） | 均值 −0.004（−0.167…+0.109；2 个配对 new 略低、1 个略高、1 个持平以内） |
| 小地图（ms/次） | 均值 1.834（1.805–1.874） | 均值 1.870（1.838–1.916） | 4/4 为负，均值 −0.035（−0.075…−0.003，幅度在噪声内） |
| 帧间隔 p50 / p90 / p99 | 16.7 / 16.7 / 16.8 | 16.7 / 16.7 / 16.8 | 相同 |
| 控制台错误/崩溃 | 0 | 0 | — |

结论：**没有发现性能回退**。帧率配对差均值 +0.9 fps 主要来自 base 在 batch1-r2 的 1316.7 ms 一次停顿（56.18 fps）；去掉该次后 base 为 58.63–59.01 fps，与 new 的 58.51–60 fps 同档。真实绘制耗时均值差 −0.004 ms（−0.06%），在噪声内；小地图绘制 4 个配对新版都略低，幅度 0.003–0.075 ms。

**内存**（`memory.checkpoints`，4 次均值，MB）：new 总 RSS afterLoad 2053.6 / afterSeek 1916.4 / prePlay 1882.7 / afterPause 2019.4 / afterGc 1921.7；base 1633.9 / 1647.0 / 1609.9 / 1863.9 / 1662.3；差值 +419.7 / +269.4 / +272.8 / +155.5 / +259.4。渲染进程均值 new 1425.3 → 1335.3（afterLoad→afterGc），base 1072.9 → 1123.5；GPU 进程 new 270.4 → 209.5，base 204.5 → 163.5。配对 afterLoad 差 +353.8…+483.3 MB（4/4 一致）；afterGc 差 +282.8、−200.9、+348.0、+607.6（后两个受 base 或 new 抽到的高/低异常值影响，波动大于臂间差）。JS 堆 used（CDP）两臂 afterLoad 均值约 300 对 145 MB、afterGc 均约 134 MB。这是 R41 已记录的地形图层贴图常驻代价（`work/r41/merge/PROMOTION.md` §5：afterGc +约 290 MB、afterLoad +约 480 MB），**本轮相对 R41 默认没有新增内存成本**。

### 4.4 测量假象（必须知道）

`r42-gate2-new-r2` 的 activePaintRate 显示 0.8188，低于其余运行（0.984–0.998）。核查：该次运行 45 s 页面窗口内 rAF 稳态间隔 n=2399、p50/p90/p99 = 16.7/16.7/16.8 ms、最大 16.8 ms、>100 ms 0 个（8 次里最干净），说明**播放没有停顿**；`perf.trace` 共 2701 条，前 2220 条 `x=1`，从第 2221 条起（帧 1927 起，ms 53909）到最后 479 条 `active=true, t>0` 但 `x=null`。原因在指标探针本身：app.js 的插值追踪按固定行的 id 回查该行的位置（`const tr = rows.find((x) => x.i === ST.interpTraceId); x: tr ? tr.x : null`），bench.mjs 的 `TRACE_ID=2959` 是固定值；追踪时间拉长后该行不再出现在当前插值窗口的行表里，探针取不到 x 就记为 null，而 `activeTrace` 口径要求 `x !== null`，于是把这些帧算作“未走插值”。这是**测量假象**，不是回放缺陷；本轮不改 bench.mjs 口径，只记录。影响：仅该次 activePaintRate 一列，其余列（fps、绘制耗时、raf 间隔）不受影响。另一处同类轻微现象：`r42-gate-base-r2` 的 fallbackReasons.tZero=9（activePaint 0.9807），量级可忽略。建议下一轮可把探针改为：`active=true 且 0<t<1` 时即使 x 取不到也不计 fallback，或按 id 从 `ST.interpLook.rows` 回查；改前需另定口径并重测，不在本轮范围。

## 5. 完整性

`scripts/verify-hashes.mjs`（game-ui/scripts/）输出保存 `logs/verify-hashes.txt`（退出码 0）：

- evidence/SHA256SUMS：159 条，坏 0，缺 0
- deliverables-sha256.txt：检查 3454 条，坏 0，缺 0
- coverage：files=109506，evidence listed=159，deliverables listed=3295，未覆盖（非 work）0
- 结论行：`OK: all hashes match and all deliverables/evidence are covered`

未修改 `public/`；收尾复核 public 四文件哈希仍为 d5f8f71f / 8a22c920 / ecaba693 / 868f40f1。

## 6. 18 帧抓图与既有记录对照

- `results/r42-capture-default.json`：`ok=true`，18 条记录，每条 frame 与 `scripts/specs18.json` 相同，播放/暂停态与预期一致（hd-01..08 播放态、hd-09..18 暂停态），failuresSoFar 全 0；网络 663 请求 / 663 响应，HTTP 错误 0、失败 0、取消 0、异常 0、控制台错误 0、日志错误 0；服务端 app 与磁盘一致。
- 18 张 PNG：`shots/cand/cand-hd-01.png … cand-hd-18.png`（约 53 MB；sha256 记在 JSON）。
- 与 `work/r41/merge/results/r41-merge-capture.json` 的 cand 记录逐张比较：18/18 sha256 相同（`results/gate-summary.json` 的 `captureVsR41Merge`）；与 R41 晋升前默认 dc5121da 的抓图不同（预期，R41 的像素变化）。说明晋升后输出与 merge 时字节一致。

## 7. 开关矩阵覆盖（18/18 PASS）

沿用 merge 版 `scripts/probe_merge_flags.mjs`，18 项检查覆盖：默认 `r38Exact=true`、`scorelist`、`fog off`、`notifsfx`、`?hpcolor=fit`、默认血条色 `#4a79d0`（alpha 128）、`?hpclassic=1`、`?camlin=1`、`?rtfit=1`、`?clockfit=1`、`?camlegacy=1`、默认相机跟随录像、`?mainmenu=0`、`?r38=1`、`?r38=0`、`?r38=1&r39cache=0`、`?hudfix=all`、`?agefit=1`；全页面零错误。结果 `results/r42-flags-default.json`（= 当次 `results/merge-flags.json` 副本）；日志 `logs/r42-flags.log`。

## 8. R42 合并门脚本 `scripts/merge_gate.sh`（给 r42-merge 用）

**用法**：在 `playback/game-ui/work/r42/gate/` 下 `scripts/merge_gate.sh <候选全量快照目录> [标签]`。`<候选全量快照目录>` 是合并后候选的 public 全量副本（含 app.js、index.html、app.css 等）；`[标签]` 默认 `r42-merge`，结果与日志以它为前缀。

**环境变量**：`BASE_SNAP`（对照基线快照，默认 `../../../public`，即当前默认 d5f8f71f；要卡在合并前默认时传冻结副本）、`GATES`（默认 `"smoke ctl av flags hudfaces terlayer capture units live verify"`，可只跑子集）、`SKIP_UNITS=1`（跳过三个纯单元测试）、`R30_MIN_FREE`（harness 内存门，默认 200）、`MIN_FREE_MB`（waitrun 空闲门，默认 200）、`FAIL_FAST=1`（首个失败门即停；默认跑完所有门收集全部结果）、`NODE`（默认 `/Users/yangjunmin/.local/opt/node-v26.13.1-darwin-arm64/bin/node`）。

**动作**（顺序执行，一次一个 Chrome，经 `scripts/waitrun.sh` 等内存并互斥）：
1. `cp -cR` 候选 → `tmp/snap-cand`，基线 → `tmp/snap-public`（先 `rm -rf` 这两个目录；即使候选路径是符号链接也照拷），`cand/app.js` ← 候选 app.js 副本；两者 app.js 与 index.html 的 sha256 写进 `logs/<tag>-chain.log`。
2. 依次跑：smoke（→`results/<tag>-smoke.json`）、ctl（`-ctl.json`）、av（`-av.json`）、flags（当次 `results/merge-flags.json` 后拷为 `<tag>-flags.json`）、hudfaces（`-hudfaces.json`）、terlayer（`-terlayer.json`）、capture（`--variants cand,base` → `<tag>-capture.json`，抓图到 `shots/cand`、`shots/base`）、units（三份 → `<tag>-unit-agebar.json`、`-unit-counters.json`、`-unit-audio.json`）、live（`scripts/live_check_r42.mjs`，四文件 vs public 磁盘 → `<tag>-live.json`；注意它核对的是 `public/` 不是候选目录，合并前 public 仍是旧默认，候选人应看 capture/其余门禁结果）、verify（`../../../scripts/verify-hashes.mjs` → `logs/<tag>-verify-hashes.txt`）。
3. 写 `logs/<tag>-chain.log`（每门 BEGIN/END/rc、两臂哈希），结尾 `CHAIN_DONE failed_gates=N`；有门 rc≠0 时脚本退出码非 0。`flags` 使用固定输出名 `results/merge-flags.json`，不要与其他 flag 探针并发。
4. **不修改 `public/`，不清理 `tmp/`**（收尾人工清理并记 CLEANUP-LOG）。

**之后跑性能对照**：`NEW_SNAP=$PWD/tmp/snap-cand BASE_SNAP=$PWD/tmp/snap-public PREFIX=<tag> PLAY_MS=30000 ROUNDS=2 bash scripts/bench_ab_r42.sh`，再 `PREFIX=<tag> node scripts/summarize_bench_r42.mjs`（它按 `r42-gate2?` 模式汇总，给合并门用时可改 `bench_ab_r42.sh` 默认 PLAY_MS）。

**状态**：脚本已写好，`bash -n` 通过；**未端到端实跑**（本轮无合并候选）。首次实跑时注意：若候选完整度不同（缺 index.html 等）第 1 步会报错退出；`live` 门对候选而言只验旧 public，需 r42-merge 在晋升后另跑一次。

## 9. 未测 / 边界（如实记录）

- 本轮未运行 C3 统一交互探针（107 项）/ ORDER 11 项、rules 规则机检、独立静态检查；SSIM 与参考界面逐项对照（NOT_RUN）；18 帧像素对照本轮只比 sha256 与 R41 merge 候选一致性，不做参考图像素评分；`results/gate-summary.json.notRun` 已列。
- 性能依赖主机负载：本轮负载起点 3.3–10.5，最高到 18；部分运行出现 283–1317 ms 的一次性间隔（两臂都有），fps 绝对值仅作相对对照；两臂交错 + 4 配对抵消同窗漂移。
- §4.4 的 activePaintRate 0.8188 为探针假象，已单列；未改 bench.mjs 口径。
- `merge_gate.sh` 未端到端实跑（见 §8）。
- 其余逻辑/渲染差异判定不在本门禁范围（见各方向 REPORT 与 R41 逻辑验收台账）。

## 10. 临时文件清理

收尾（08:24–08:25）`lsof +D tmp` 无占用、无本目录残留 Chrome/bench 进程；已删除 `work/r42/gate/tmp/` 全部临时内容（`du -sk` 合计约 1,622,312 KB ≈ 1.55 GB）：`tmp/bench/`（884 MB，8 次 bench 的 Chrome 用户数据/磁盘缓存）、`tmp/chrome/`（46 MB）、`tmp/chrome-r30/`（122 MB，抓图/冒烟/探针 profile）、`tmp/snap-base/` 与 `tmp/snap-default/`（各 283 MB 快照副本）、`tmp/snap-cand`（指向 snap-default 的符号链接，0）。另删除了一个临时解压文本 `logs/_b1_orig.txt`。`tmp/` 保留为空目录。

保留：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`scripts/`、`results/`、`logs/`、`shots/`（18 帧抓图 53 MB、13 张开关图、3 张冒烟/探针图、terlayer 图）、`cand/app.js`（默认 app.js 证据副本）。清理记录见本目录 `CLEANUP-LOG.md` 与 `work/CLEANUP-LOG.md`。

约束遵守：未改动 `public/`；未提交/推送 git；未删除非本次产生的文件；未启动原版游戏或 Capture Age；只读原版程序与 public。

## 11. 复现

在 `playback/game-ui/work/r42/gate/` 下，Node 为 `/Users/yangjunmin/.local/opt/node-v26.13.1-darwin-arm64/bin/node`：

- 快照：`mkdir -p tmp && cp -cR ../../../public tmp/snap-default && ln -s snap-default tmp/snap-cand`；base 快照：`cp -cR ../../../public tmp/snap-base` 后用 `work/r41/merge/backup` 的 app.dc5121da.pre-r41.js、colorlight.705f9bad.pre-r41.js、index.cb6193d9.pre-r41.html 覆盖对应文件；`cp tmp/snap-default/app.js cand/app.js`。
- 门禁：`scripts/waitrun.sh logs/r42-smoke-default.log node scripts/r39_smoke.mjs --snap tmp/snap-default --out r42-smoke-default`；`… probe_r40_ctl.mjs --snap tmp/snap-default --out r42-ctl-default`；`… r40_av_smoke.mjs --snap tmp/snap-default --out r42-av-default`；`… probe_merge_flags.mjs --snap tmp/snap-default` 后 `cp results/merge-flags.json results/r42-flags-default.json`；`… probe_hudfaces.mjs --snap tmp/snap-default --out r42-hudfaces-default`；`… probe_terlayer.mjs --snap tmp/snap-default --out r42-terlayer-default`；`… capture_merge.mjs --variants cand --out results/r42-capture-default.json`。
- 单元与核对：`node scripts/unit.mjs`、`node scripts/unit_counters.mjs`、`node scripts/unit_audio.mjs`（读 snap-cand）；`node scripts/verify-hashes.mjs > logs/verify-hashes.txt`；`node scripts/live_check_r42.mjs`；`node scripts/provenance.mjs`。
- 性能：`PLAY_MS=45000 ROUNDS=2 PREFIX=r42-gate bash scripts/bench_ab_r42.sh`，再 `PREFIX=r42-gate2 … bash scripts/bench_ab_r42.sh`；`node scripts/summarize_bench_r42.mjs`；`node scripts/bench_rows_r42.mjs`。
- 汇总：`node scripts/make_gate_summary_r42.mjs`。
- 合并门（R42 后半）：`scripts/merge_gate.sh <候选快照目录> r42-merge`，然后见 §8。

## 12. 本轮新增/改动的脚本

- 新增：`waitrun.sh`（内存门+互斥包装）、`run_gates.sh`、`run_bench_r42.sh`、`bench_ab_r42.sh`、`summarize_bench_r42.mjs`、`make_gate_summary_r42.mjs`、`bench_rows_r42.mjs`、`live_check_r42.mjs`（四文件含 colorlight.js）、`provenance.mjs`、`merge_gate.sh`。
- 沿用：work/r41/merge/scripts 的 r39_smoke、probe_r40_ctl、r40_av_smoke、probe_merge_flags、probe_hudfaces、probe_terlayer、capture_merge、unit*、r30_lib、transport、bench、specs18 等（逐字节复制，未改口径）。
