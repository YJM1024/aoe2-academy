# R49 新默认性能重测报告（0710984e 单臂 N=5）

日期：2026-12-29（00:10:12–00:19:47 实测）
执行：r49-perf
交付目录：`playback/game-ui/work/r49/perf/`

## 一、结论

新默认 `public/app.js` 0710984e9dce0c5703478eaa67e9f3f78a562e2023ad2b6fee8c08f759fb0b0e（424,551 B，R48 speed-merge 晋升）上，按 R44 终版同一协议、同一份 bench.mjs 字节跑满 5 次可用运行（备用未启用），指标账本 v2.22 的 D1–D5 五片性能叶**全部 PASS**，得分 11.291408（旧默认 c377afee 为 11.286212）。读数与旧默认同一水平：稳态绘制耗时中位 7.169 ms、60 fps 满帧、无控制台错误、无睡眠事件，内存与旧默认相当。

| 叶 | v2.22 门槛 | 5 次读数 | 结论 |
|---|---|---|---|
| D1 真 JS 主线程 draw 时间 | 中位 ≤ 33.3 ms | trueDraw 逐次 7.169 / 7.139 / 7.215 / 7.206 / 7.148 ms；**中位 7.169 ms**，范围 7.139–7.215（均值 7.175） | **PASS**（余量分 33.3/(33.3+7.169)=0.822852，权重 4 → 3.291408） |
| D2 6 s 窗口绘制次数 | N≥5 次可用运行，且每次运行每个完整 6 s 窗口 ≥ 60 次 | 可用 N=5；逐次最小 360 / 359 / 360 / 359 / 360；每次 6 个完整窗口，全部 359–361 | **PASS**（1.0） |
| D3 active paint rate | activePaintRate ≥ 50%（p90 paint ≤ 0.5 ms 历史口径未测） | 逐次 0.9213 / 0.9199 / 0.9204 / 0.9195 / 0.9195；**最小 91.95%，中位 91.99%** | **PASS**（1.0） |
| D4 rAF 帧间隔 p50 | ≤ 16.7 ms | 5 次全为 **16.7 ms** | **PASS**（1.0，权重 5） |
| D5 rAF 帧间隔 p90 | ≤ 33.3 ms | 5 次全为 **16.7 ms**（p99 均 16.8；max 16.8 / 33.3 / 16.8 / 33.3 / 16.8） | **PASS**（1.0） |

其余要求项：

- **墙钟帧率**：5 次 `perf.clock.wallFpsSteady` 为 60.00 / 59.97 / 60.01 / 59.97 / 60.00（页内 `observedFpsSteady` 同值，全程 `observedFpsOverall` 59.97–60.00）。
- **页内时钟损失**：逐次 2.9 / 2.8 / 3.0 / 2.2 / 2.3 ms（最大 3.0 ms；页内 40.002–40.007 s 对墙钟 40.004–40.010 s）。
- **睡眠事件**：无。`perf.clock.stalls` 的 11 条均为约 343–364 ms 档，全部位于 probe 起点**之前** 3.6 s 左右（采样阶段、播放窗外，与 R44/R42 同一位置），last stall 距 probeFirstWall 仅 116–128 ms，播放窗内 0 条；`pmset -g log` 在 2026-12-28 23:00–2026-12-29 00:30 无任何 `Entering Sleep` / `Wake from` / `DarkWake` 记录（见 `logs/pmset-window-check.txt`、`pmset-{before,during,after}.txt`）。未用 caffeinate。
- **自然推进**：每次 `before.playing=false`（frame 1200）→ 进入 playing 满 40 s 自然结束，暂停时 frame 1986（前进 786 帧），内容时钟前进 39942 ms；probe 在播放窗内 2399–2400 个 rAF 回调全部 playing 态。无跳转、无人工推进。
- **控制台错误**：5 次均为 0（无 fatal，无 consoleErrors）。
- **内存**：暂停后（afterPause）RSS 逐次 2362.6 / 2184.1 / 2206.6 / 2235.3 / 2222.8 MB，中位 **2222.8 MB**（R44 中位 2213.1 MB，差 +0.4%）；afterSeek 1956.8–1972.1 MB（R44 1964.2–1975.2）；afterGc 2026.7–2179.6 MB（R44 2039.8–2067.3）；暂停后渲染器堆 166.2 / 172.3 / 182.3 / 220.2 / 170.3 MB，GC 后 134.6 MB 左右（R44 同口径 134.6）。
- **预热**：起跑前自身 `free_mb` 2651 / 2545 / 2317 / 2643 / 2550 MB，均 ≥ 200。

## 二、协议与环境（与 work/r44/perf、work/r42/perf-recheck 同一协议、同一脚本）

- 脚本：`scripts/bench.mjs` 为 R44 同一份字节（sha256 31a9279591e127d325d1c998ca58c51a6a8c1ad131761f6ed0fa9353b05ebea9），未改一行；另有 `scripts/run_perf.sh`（本线 runner）与 `scripts/summarize_r49.mjs`（汇总，行字段与 r44 summary 兼容并 additive 增加 freeAtStartMB / rssAfterGcMB / heapAfterPauseMB / heapAfterGcMB / leaves.scoreD1D5）。
- 参数（已逐次核对 `inputs`）：`--mode headless`、不传 `--disable-gpu`（GPU 开，`webgl.unmaskedRenderer="ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Unspecified Version)"`）、`--play-ms 40000 --steady-skip-ms 10000 --sample-ms 0`、`--query ""`、frame 1200、traceId 2959、jumps 空、postJumpPlayMs 0；Chrome 159.0.8154.113；视口 1920×1080 DPR1。
- 快照：`tmp/snap-new/` 为 public 六文件副本（app.js 0710984e…、index.html 68584084…、app.css 868f40f1…、ui-fonts.js 10f6f4ed…、colorlight.js 8a22c920…、colorcompose.js 3f190494…），起跑前 runner 对快照与 public 双向 sha256 核验（`logs/snapshot-manifest.txt`）；测后复核 public 六文件哈希未变，本线未写 public、未动 .git。
- 顺序与互斥：单臂 5 次串行（r1–r5），每次一个 headless Chrome，间隔约 6 s；runner 全程持共享 `work/r49/.chrome-lock`（00:09:22 接手，00:19:47 末轮结束）。锁排队过程见第五节。
- 可用定义（同 R44）：rc 0、日志含 `W5R18 report`、无 fatal、无 consoleErrors、webgl.ok、三文件 sha 与快照一致、视口 1920×1080、query ""、参数 40000/10000/0、disableGpu=false、wallPlayWindowMs>0、|lostToWallMs|≤50、advance>0、contentAdvanceMs>0。**5 次主运行一次通过，备用 s1/s2 未启用。**

## 三、逐次数据

| 运行 | trueDraw ms | 小地图 ms | 墙钟 fps | rAF p50 / p90 / p99 / max | activePaintRate | 6 s 窗口绘制（逐窗） | 每轮最小 | 页内损失 ms | 暂停后 RSS MB | 主机 load 起→止 | 主机 CPU% |
|---|---|---|---|---|---|---|---|---|---|---|---|
| r49-perf-new-r1 | 7.169 | 1.830 | 60.00 | 16.7 / 16.7 / 16.8 / 16.8 | 0.9213 | 361,360,360,360,360,360 | 360 | 2.9 | 2362.6 | 3.21→3.79 | 27.0 |
| r49-perf-new-r2 | 7.139 | 1.830 | 59.97 | 16.7 / 16.7 / 16.8 / 33.3 | 0.9199 | 361,360,360,359,360,360 | 359 | 2.8 | 2184.1 | 2.72→2.90 | 27.9 |
| r49-perf-new-r3 | 7.215 | 1.809 | 60.01 | 16.7 / 16.7 / 16.8 / 16.8 | 0.9204 | 361,360,360,360,360,360 | 360 | 3.0 | 2206.6 | 2.69→3.77 | 29.5 |
| r49-perf-new-r4 | 7.206 | 1.838 | 59.97 | 16.7 / 16.7 / 16.8 / 33.3 | 0.9195 | 361,360,360,359,360,360 | 359 | 2.2 | 2235.3 | 2.79→3.36 | 26.6 |
| r49-perf-new-r5 | 7.148 | 1.792 | 60.00 | 16.7 / 16.7 / 16.8 / 16.8 | 0.9195 | 361,360,360,360,360,360 | 360 | 2.3 | 2222.8 | 2.91→5.32 | 25.0 |
| **中位 / 范围** | **7.169** / 7.139–7.215 | 1.830 / 1.792–1.838 | 60.00 | 16.7 / 16.7 / 16.8 / 33.3 | 0.9199 / 0.9195–0.9213 | — | 360（最少 359） | 2.8 / 2.2–3.0 | **2222.8** / 2184.1–2362.6 | — | 27.0 / 25.0–29.5 |

补充：drawsPerSec 59.95–59.99，稳态窗内绘制数 2398–2400；over50/over100/over250 全 0（max 33.3 ms 的两次是单个 33.3 ms 间隔，未被计入失帧档）；activeRafRate 0.9933–0.9958；小地图中位 1.830 ms；页内 40 s 窗 wallPlayWindowMs 40004–40010，pagePlayWindowMs 40001.7–40007.1。

6 s 窗口计数规则（与 R42/R44 JSON 复核一致）：以 `perf.trace` 首行时刻为 0，完整窗口 `[t0+k·6000, t0+(k+1)·6000)`，k < floor((t1−t0)/6000)；每次 trace 2399–2401 行（首行 16206–16289 ms，末行 56180–56275 ms），首窗 361 因含窗口边界起点行。

## 四、与 R44 旧默认 c377afee 的对照（仅参考，不构成配对比较）

| 项 | R44 c377afee（5 次） | R49 0710984e（5 次） |
|---|---|---|
| trueDraw 中位 / 范围 | 7.233 ms / 7.172–7.256 | 7.169 ms / 7.139–7.215 |
| rAF p50 / p90 | 16.7 / 16.7 | 16.7 / 16.7 |
| rAF p99 / max | 16.8 / 16.8 ×5 | 16.8 / 16.8–33.3 |
| activePaintRate | 0.9158–0.9254（中位 0.9175） | 0.9195–0.9213（中位 0.9199） |
| activeRafRate | 0.985–0.9963 | 0.9933–0.9958 |
| 6 s 最小绘制次数 | 360 ×5（首窗 361） | 360 / 359 / 360 / 359 / 360（首窗 361） |
| 墙钟 fps | 60.00 / 60.00 / 60.00 / 60.00 / 60.00 | 60.00 / 59.97 / 60.01 / 59.97 / 60.00 |
| 页内时钟损失 ms | 2.4–3.5（中位 2.8） | 2.2–3.0（中位 2.8） |
| 暂停后 RSS MB（中位） | 2208.3–2232.8（2213.1） | 2184.1–2362.6（2222.8） |
| 主机 CPU% | 24.5–30.6（中位 28.8） | 25.0–29.5（中位 27.0） |
| 主机 load 起→止 | 1.92–3.37 → 2.53–3.96 | 2.69–3.21 → 2.90–5.32 |
| 可用运行 | 5/5 | 5/5 |

说明：R49 在第 5 轮结束时主机 load 爬升到 5.32（周边线已开始在后台跑门禁/汇总等 CPU 负载），但该轮 trueDraw 7.148 ms、p50/p90 16.7 ms 仍为常态，5 轮均一次可用；R49 主机负载整体略高于 R44（R44 时段更闲）。两侧读数差均在噪声级（trueDraw 中位差 −0.064 ms，−0.88%）。

## 五、过程留痕与失败记录

- **时间线 / 锁协调**：23:22 开工建快照；23:24–23:49 先后三次起跑因本线 runner 缺陷或等待共享锁而作废（见下）。r49-tour 自 23:29:13 持锁至 00:02:31（全量遍历 9487/9487 完成），r49-visual 00:02:32 接手、00:03:24 释放；00:03:27 r49-gates 按 lead 的 `LOCK-QUEUE.md` 顺序在 c1 落盘后于 00:08:13 提前放锁；r49-visual 第二段（vis2）00:08:15–00:08:43 跑完后其 release 未删锁目录（owner pid 已退出，stale）；本线 00:09:22 清 stale 锁并立即按队列拿到锁（owner 文件已改写为 `owner: r49-perf / pid: 91400 / label: perf-N5`），00:10:12 起 r1，00:19:47 r5 结束，00:20:42 汇总节点打印。本线 runner 收尾时也因遗留的 `trap - EXIT` 未删锁目录，r49-gates 于 00:21:34 检测到 pid 91400 已退出后清 stale 并接手；此后无任何本线 Chrome/bench 进程，锁的后续归属为 r49-gates。已修正 runner 收尾逻辑（显式 release），但修正发生在实测之后、不影响数据。
- **作废链记录**：chain2 因 `others()` 自匹配与两个 runner 并发被终止，其 r1 的 JSON/日志（389,160 B，trueDraw 7.316、6 s min 360、activePaintRate 0.925、0 错误）留档在 `results/aborted-chain2/`、`logs/aborted-chain2/`，**未进入汇总与门槛判定**；chain3/chain4 未起跑 bench（仅等锁/被协调让出），其流水保存在 `logs/runner-chain3-console.log`、`logs/runner-chain4-console.log`。chain2 的临时 profile/cache 已删除。
- **正式链（chain5）**：5 次主运行一次通过，无 retry、无备用。运行日志 `logs/r49-perf-new-r{1..5}.log`，runner 流水 `logs/run_perf.log`，`logs/runner-chain5-console.log`。

## 六、文件

- `results/r49-perf-new-r{1..5}.json`：5 次正式运行（bench.mjs 原样输出，未改字段）。
- `results/bench-ab-summary.json`：汇总（rows / arms.new / leaves d1–d5 + scoreD1D5 + allPass / protocol），行字段与 R44 summary 兼容；中位数在 `arms.new.*.median`。
- `results/aborted-chain2/`：作废链留痕（1 JSON）。`logs/`：5 份正式运行日志、`run_perf.log`、`runner-chain{3,4,5}-console.log`、`snapshot-manifest.txt`、`pmset-{before,during,after}.txt`、`pmset-window-check.txt`、`aborted-chain2/`。
- `scripts/`：`bench.mjs`（R44 同字节）、`run_perf.sh`、`summarize_r49.mjs`。
- `tmp/`：已清空（见 CLEANUP-LOG.md）。`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md` 同目录。
