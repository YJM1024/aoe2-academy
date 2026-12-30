# R44 终版默认性能复测报告（c377afee 单臂 N=5）

日期：2026-12-28　执行：r44-perf
交付目录：`playback/game-ui/work/r44/perf/`

## 一、结论

终版默认 `public/app.js` c377afeeb2c9ea0b3c71c3d094d17d7232c7d6aaf29a8d8f798cdded14fe9f99（419,757 B）上，5 次可用运行全部满足指标账本 v2.19 的 D1–D5 五片性能叶门槛，**五叶全部 PASS**。性能与上一默认 494cd0d5 的 5 次读数同一水平：稳态绘制耗时中位 7.233 ms，60 fps 满帧，无控制台错误，无睡眠事件。

| 叶 | v2.19 门槛 | 5 次读数 | 结论 |
|---|---|---|---|
| D1 真 JS 主线程 draw 时间 | 中位 ≤ 33.3 ms | trueDraw 逐次 7.256 / 7.204 / 7.172 / 7.233 / 7.247 ms；**中位 7.233 ms**，范围 7.172–7.256 ms（均值 7.222） | **PASS**（连续余量分 33.3/(33.3+7.233)=0.821553，权重 4 → 3.286212） |
| D2 6 s 窗口绘制次数 | N≥5 次可用运行，且每次运行每个完整 6 s 窗口 ≥ 60 次 | 可用 N=5；每次 6 个完整窗口 `[361,360,360,360,360,360]`，逐次最小 **360**（5 次全为 360） | **PASS**（1.0） |
| D3 active paint rate | activePaintRate ≥ 50%（active 期 p90 ≤ 0.5 ms 历史口径未测） | 逐次 0.9254 / 0.9166 / 0.9175 / 0.9158 / 0.9192；**最小 91.58%**，中位 91.75%（activeRafRate 0.985–0.9963 旁证） | **PASS**（1.0） |
| D4 rAF 帧间隔 p50 | ≤ 16.7 ms | 5 次全为 **16.7 ms** | **PASS**（1.0，权重 5） |
| D5 rAF 帧间隔 p90 | ≤ 33.3 ms | 5 次全为 **16.7 ms**（p99/max 均 16.8 ms） | **PASS**（1.0） |

其余要求项：

- **墙钟帧率**：5 次 `perf.clock.wallFpsSteady` 均 60.00 fps（页内 `observedFpsSteady` 亦 60.00，全程 observedFpsOverall 59.99–60.01）。
- **页内时钟损失**：逐次 3.4 / 2.8 / 3.5 / 2.6 / 2.4 ms（最大 3.5 ms；页内 40.002–40.010 s 对墙钟 40.005–40.013 s）。
- **睡眠事件**：无。`perf.clock.stalls` 的 11 条都是约 350 ms 档，位于 probe 起点**之前** 3.7–0.1 s（播放窗外的采样阶段，与 r42 相同的位置），稳态 30 s 窗口内 0 条；`pmset -g log` 在 15:10–15:28 窗口内无任何 `Entering Sleep` / `Wake from` 记录。
- **自然推进**：与 r42 相同，从加载（`before.playing=false`，frame 1200）到进入 playing 并自然结束：每次暂停时 frame 1986（前进 786 帧），内容时钟 60132→100074 ms（前进 39942 ms），probe 在播放窗内 2400–2401 个 rAF 回调全部 playing 态（2400/2400、2401/2401）。无跳转、无人工推进。
- **控制台错误**：5 次均为 0（无 fatal，无 consoleErrors）。
- **内存 RSS**：暂停后（afterPause）逐次 2208.3 / 2232.8 / 2212.0 / 2213.1 / 2218.1 MB，中位 **2213.1 MB**，范围 2208.3–2232.8 MB；afterLoad 1985–2118 MB，afterSeek（播放前）1929–1975 MB，afterGc 2040–2067 MB。

## 二、协议与环境（与 work/r42/perf-recheck 同一协议、同一脚本）

- 脚本：`scripts/bench.mjs` 为 r42 perf-recheck 的同一份字节（sha256 31a9279591e127d325d1c998ca58c51a6a8c1ad131761f6ed0fa9353b05ebea9），未改一行；另有 `scripts/run_new.sh`（本线 runner）与 `scripts/summarize_r44.mjs`（汇总）。
- 参数（脚本实际落盘 `inputs` 字段已逐次核对）：`--mode headless --disable-gpu` 不传（GPU 开，`webgl.unmaskedRenderer="ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Unspecified Version)"`）、`--play-ms 40000 --steady-skip-ms 10000 --sample-ms 0`、`--query ""`、frame 1200、traceId 2959、jumps 空、postJumpPlayMs 0；Chrome 159.0.8154.113。
- **视口**：按 r42 落盘 `inputs.viewport` 的实际值 1920×1080、deviceScaleFactor 1 沿用（r42 REPORT.md 第二节写的「1280×720」与其 JSON 不符，以 JSON 实际参数为准）。让步后本目录 `results/bench-ab-summary.json.protocol.viewport` 记为 1920×1080。
- 快照：`tmp/snap-new/` 为 public 六文件副本（app.js c377afee…、index.html 68584084…、app.css 868f40f1…、ui-fonts.js 10f6f4ed…、colorlight.js 8a22c920…、colorcompose.js 3f190494…），起跑前由 runner 对快照与 public 双向 sha256 核验并记 `logs/snapshot-manifest.txt`；测后复核 public 三文件哈希未变，本线未写 public、未动 .git。
- 顺序与互斥：单臂 5 次串行（r1–r5），每次单 Chrome，间隔 6 s；runner 全程持有 `work/r44/.chrome-lock`（mkdir 抢占，15:14:25 一次成功），15:26:45 释放；当时 `r44-gate-final` 于 15:26:46 自行占锁，本线未触碰。运行期间本线无其他负载，起跑前用 `ps` 确认无本线 bench/Chrome 进程。
- 内存门槛：MIN_FREE=200 MB（vm_stat free 页），5 轮起跑前 free 991 / 2262 / 3062 / 1132 / 2262 MB，均 ≥ 200；未用 caffeinate。
- 可用定义（同 r42）：rc 0、日志含 `W5R18 report`、无 fatal、无 consoleErrors、webgl.ok、三文件 sha 与快照一致、视口 1920×1080、query ""、参数 40000/10000/0、disableGpu=false、wallPlayWindowMs>0、|lostToWallMs|≤50、advance>0、contentAdvanceMs>0。**5 次主运行一次通过，备用 s1/s2 未启用。**

## 三、逐次数据

| 运行 | trueDraw ms | 小地图 ms | 墙钟 fps | rAF p50 / p90 | activePaintRate | 6 s 窗口绘制（逐窗） | 最小 | 页内损失 ms | 暂停后 RSS MB | 主机 load 起→止 | 主机 CPU% |
|---|---|---|---|---|---|---|---|---|---|---|---|
| r44-perf-new-r1 | 7.256 | 1.835 | 60.00 | 16.7 / 16.7 | 0.9254 | 361,360,360,360,360,360 | 360 | 3.4 | 2208.3 | 2.98→3.69 | 29.9 |
| r44-perf-new-r2 | 7.204 | 1.787 | 60.00 | 16.7 / 16.7 | 0.9166 | 361,360,360,360,360,360 | 360 | 2.8 | 2232.8 | 2.52→3.28 | 28.8 |
| r44-perf-new-r3 | 7.172 | 1.840 | 60.00 | 16.7 / 16.7 | 0.9175 | 361,360,360,360,360,360 | 360 | 3.5 | 2212.0 | 2.52→2.53 | 24.5 |
| r44-perf-new-r4 | 7.233 | 1.867 | 60.00 | 16.7 / 16.7 | 0.9158 | 361,360,360,360,360,360 | 360 | 2.6 | 2213.1 | 3.37→2.90 | 24.6 |
| r44-perf-new-r5 | 7.247 | 1.839 | 60.00 | 16.7 / 16.7 | 0.9192 | 361,360,360,360,360,360 | 360 | 2.4 | 2218.1 | 1.92→3.96 | 30.6 |
| **中位 / 范围** | **7.233** / 7.172–7.256 | 1.839 / 1.787–1.867 | 60.00 | 16.7 / 16.7 | 0.9175 / 0.9158–0.9254 | — | 360 | 2.8 / 2.4–3.5 | **2213.1** / 2208.3–2232.8 | — | 28.8 / 24.5–30.6 |

补充：drawsPerSec 59.97–59.99，稳态窗口绘制数 2399–2400；steadyIntervalsWall n=1799–1800，min 8–9 ms，p50 17，p90 18，p99 19，max 30–31，over50/over100/over250 全 0；activeRafRate 0.985–0.9963；小地图中位 1.839 ms；页内 40 s 窗 wallPlayWindowMs 40005–40013，pagePlayWindowMs 40002.2–40009.6。

6 s 窗口计数规则（与 r42 JSON 复核一致，可复现 v2.19 账本逐窗值 317/339/360/360/326）：以 `perf.trace` 首行时刻为 0，完整窗口 `[t0+k·6000, t0+(k+1)·6000)`，k < floor((t1−t0)/6000)；每次 trace 2401 行（首行 0.079 ms，末行 inactive），首窗 361 因含窗口边界起点行。

## 四、与 r42 默认 494cd0d5 的对照（仅参考，不构成配对比较）

| 项 | r42 494cd0d5（5 次） | r44 c377afee（5 次） |
|---|---|---|
| trueDraw 中位 / 范围 | 7.245 ms / 7.214–10.247 | 7.233 ms / 7.172–7.256 |
| rAF p50 / p90 | 16.7 / 16.7–16.8 | 16.7 / 16.7 |
| activePaintRate | 0.9115–0.9912 | 0.9158–0.9254 |
| 6 s 最小绘制次数 | 317 / 339 / 360 / 360 / 326 | 360 ×5 |
| 墙钟 fps | 60.00 / 60.00 / 58.34 | 60.00 ×5 |
| 暂停后 RSS MB | ~2188–2232 | 2208.3–2232.8 |

r42 的 5 次含合并门禁 2 次（45 s 参数），本线 5 次全部按 40 s 口径，且本轮主机较闲（load 1.9–3.4，无其他重负载）。

## 五、过程留痕与失败记录

- **chain 1（已作废，不计入）**：首版 runner 的可用判定读错了日志路径，把 3 次实际正常完成的运行误判为 UNUSABLE；人工核对后确认属 runner 判据缺陷而非测量失败，15:13:18 终止该链（run r1 att3 以 rc=143 中断、无 JSON），修复 `usable()` 入参（lab/rc/logfile）后于 15:14:25 重启 chain 2。被作废的 2 份完整 JSON 与日志留档在 `results/chain1-aborted/`、`logs/chain1-aborted/`（其读数：trueDraw 7.167 / 7.118 ms，6 s 最小 359 / 360，activePaintRate 0.9191 / 0.9137，与正式 5 次同一水平），**未进入汇总与门槛判定**。
- chain 1 的 `tmp/bench` 已清理；正式链每次运行的 Chrome profile/cache 在 `tmp/bench/`。
- 全部 5 次正式运行一次通过，无 retry、无备用。

## 六、文件

- `results/r44-perf-new-r{1..5}.json`：5 次正式运行（bench.mjs 原样输出，未改字段）。
- `results/bench-ab-summary.json`：汇总（rows / arms.new / leaves d1–d5 / allPass / protocol），行字段与 r42 的 bench-ab-summary 兼容并 additive 增加 sixSec、playing、sleep、usable、D1–D5 判定；中位数在 `arms.new.*.median`。
- `results/chain1-aborted/`：作废链留痕（2 JSON）。`logs/`：5 份正式运行日志、runner 流水 `run_new.log`、`snapshot-manifest.txt`、`pmset-{before,during,after}.txt` 与 `chain1-aborted/`。
- `scripts/`：`bench.mjs`（r42 同字节）、`run_new.sh`、`summarize_r44.mjs`。
- `tmp/`：已清空（见 CLEANUP-LOG.md）。`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md` 同目录。
