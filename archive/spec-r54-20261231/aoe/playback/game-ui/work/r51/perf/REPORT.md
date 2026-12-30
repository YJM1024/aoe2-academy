# R51 新默认性能重测报告（2ec6dd0a 单臂 N=5）

日期：2026-12-29（正式链 02:17:24–02:27:31 实测）
执行：r51-perf
交付目录：`playback/game-ui/work/r51/perf/`

## 一、结论

新默认 `public/app.js` 2ec6dd0a45c6f46efce2738a34ef2a70442e316843b036cfb33942cfd224449d（426,255 B，R50 hpwin-merge 晋升）上，按 R44/R49 同一协议、同一份 `scripts/bench.mjs` 字节（sha256 31a9279591e127d325d1c998ca58c51a6a8c1ad131761f6ed0fa9353b05ebea9，未改一行）跑满 5 次可用运行（无 retry、无 spare），指标账本 v2.24 口径的 D1–D5 五片性能叶**全部 PASS**，D1–D5 得分 **11.280140**（R49 旧默认 0710984e 为 11.291408，差 −0.011268，全部来自 D1 连续余量项）。读数仍处同一水平：稳态 trueDraw 中位 **7.308 ms**（R49 7.169 ms，+0.139 ms / +1.94%），60 fps 满帧，无控制台错误与警告，自然推进 40 s，无睡眠事件。

| 叶 | 门槛 | 5 次读数 | 结论 |
|---|---|---|---|
| D1 真 JS 主线程 draw 时间 | 中位 ≤ 33.3 ms | trueDraw 逐次 7.551 / 7.379 / 7.264 / 7.308 / 7.235 ms；**中位 7.308 ms**，范围 7.235–7.551（均值 7.347） | **PASS**（余量分 33.3/(33.3+7.308)=0.820035，权重 4 → 3.280140） |
| D2 6 s 窗口绘制次数 | N≥5 次可用运行，且每次运行每个完整 6 s 窗口 ≥ 60 次 | 可用 N=5；每轮 6 个完整窗口均为 361,360,360,360,360,360；每轮最小 360 | **PASS**（1.0） |
| D3 active paint rate | activePaintRate ≥ 50%（p90 paint ≤ 0.5 ms 历史口径未测） | 0.9237 / 0.9175 / 0.9192 / 0.9175 / 0.9183；**最小 91.75%，中位 91.83%** | **PASS**（1.0） |
| D4 rAF 帧间隔 p50 | ≤ 16.7 ms | 5 次全为 **16.7 ms** | **PASS**（1.0，权重 5） |
| D5 rAF 帧间隔 p90 | ≤ 33.3 ms | 5 次全为 **16.7 ms**（p99 均 16.8；max 均 16.8；over50/100/250 全 0） | **PASS**（1.0） |

其余要求项：

- **墙钟帧率**：5 次 `perf.clock.wallFpsSteady` 全为 60.00（页内 `observedFpsSteady` 全 60.00，`observedFpsOverall` 59.99–60.01）。
- **页内时钟损失**：逐次 2.4 / 2.5 / 2.9 / 3.3 / 3.0 ms（最大 3.3 ms；页内 40.0027–40.0091 s 对墙钟 40.006–40.012 s）。
- **睡眠事件**：无。`perf.clock.stalls` 每轮 11 条，全部位于 probe 起点**之前**（last stall 距 probeFirstWall 115–131 ms），播放窗内 0 条；`pmset -g log` 在 2026-12-29 02:09–02:30 无任何 `Entering Sleep` / `Wake from` 记录（最后一条为 01:27:32）。未用 caffeinate。
- **自然推进**：每次 `before.playing=false`（frame 1200）→ 进入 playing 满 40 s 自然结束，暂停时 frame 1986（前进 786 帧），内容时钟前进 39942 ms；probe 在播放窗内 2400–2401 个 rAF 回调全部 playing 态。无跳转、无人工推进。
- **控制台错误**：5 次均为 0（无 fatal，无 consoleErrors，无 consoleWarnings）。
- **内存**：暂停后（afterPause）RSS 逐次 1456.5 / 2239.1 / 2260 / 2218.5 / 2240.6 MB，中位 **2239.1 MB**（R49 中位 2222.8 MB，+0.7%；r1 1456.5 为该轮个别偏低值，非缺失，如实记录）；afterSeek 1990.8–2010.7 MB（R49 1956.8–1972.1）；afterGc 1437.4 / 2074.7 / 2118.2 / 2107 / 2082.2 MB（R49 2026.7–2179.6）；页内堆（`app.heap.usedJSHeapSize`）afterGc 全 141.1–141.2 MB（R49 同字段 134.6 MB 左右，+约 6.5 MB），暂停后 148.3–207.8 MB（R49 166.2–220.2）；CDP 堆 afterGc 全 40.68–40.75 MB（R49 34.12–34.15，+约 6.6 MB）；页内 `before.heap` 全 139.09 MB（R49 132.49–132.51 MB）。
- **起跑前内存**：free_mb 1891 / 3840 / 2299 / 2301 / 2027；inactive 8042–9775 MB；free+inactive 10586–11882 MB；`kern.memorystatus_vm_pressure_level` 全 1（normal）。主机 CPU 27.3–38.4%（R49 25.0–29.5），load 起 3.03–6.20（R49 2.69–3.21；本时段 gates/visual 等线在后处理，CPU 负载略高）。

## 二、hpwin 新增血条与表加载的影响定位

| 项（5 轮中位或逐次） | R49（0710984e） | R51（2ec6dd0a） | 差 |
|---|---|---|---|
| trueDraw ms/次 | 7.169 | 7.308 | +0.139（+1.94%） |
| 小地图之前部分（legacyPreMinimap）ms/次 | 5.355 | 5.487 | +0.132（+2.5%） |
| 小地图 ms/次 | 1.830 | 1.830 | 0 |
| drawsInWindow | 2398–2400 | 2399–2400 | 同 |
| before.rows / after.rows | 2354 / 2560 | 2354 / 2560 | 同 |
| before.renders（seek/加载期绘制次数） | 16–18 | 16–20 | 略多 |
| before.heap 页内值 | 132.5 MB | 139.1 MB | +6.6 MB |
| afterGc 页内堆 / CDP 堆 | 134.6 / 34.1–34.2 MB | 141.1–141.2 / 40.68–40.75 MB | +6.5 / +6.6 MB |

- **是稳态每帧开销，不是首帧一次性加载**：trueDraw 的增量**全部**落在小地图之前的部分（+0.132 ms），小地图耗时与绘本次数完全不变；若为一次性加载，只会抬高 seek 后首次绘制的耗时而不进入 40 s 稳态窗的平摊。`drawHpBars` 对每个被绘行调用一次 `hpwinInWindow(r.i, ST.frame, now)`，即对 `hp-window-drops.json`（47,193 实体 / 88,444 条）中该实体条目的二分查找；此外该表解析后常驻 JS 堆，与 afterGc CDP 堆 +6.6 MB 一致（R49 34.1 → R51 40.7 MB）。
- 首次同步 XHR 读取 1,739,994 B JSON 发生在 seek 后首个需要血条绘制的帧（`hpwinDrops()` 内 `XMLHttpRequest` 同步 GET，snapshot proxy 以 `application/json` 提供）。该开销落在 40 s 测量窗之前：before.renders 16–20 次（R49 16–18），gotoFrameMs 1282–1304（R49 1284–1292），差值仅数十毫秒级，未进入 D1 取样（D1 取 `before` 状态到暂停之间的 `renderTotalMs` 增量）。日志中无 `[r50-hpwin] ... load failed` 警告，consoleWarnings 全 0，表明快照 proxy 成功提供了该 JSON。
- **边界（如实说明）**：本轮未做 `?hpwin=off`/`?hpwin=legacy` 的配对对照（协议规定 query ""、单臂），故以上归因是“机制 + 各分量差一致”的推断，不是因果实测。若 Lead 需要因果结论，可另开一轮小对照（不在本轮协议内）。D1 数值变化本身（+1.94%）在近几轮噪声量级内，但方向与血条每帧开销一致，且远小于门槛 33.3 ms，D1 仍 PASS。
- 附注：R50 修正了生产 `server.mjs` 对 `/hp-window-drops.json` 的路由（sha a235339d…，20,465 B）。本线 5 份正式 JSON 的 `inputs.serverMjsSha256` 均为 a235339d…（5 轮实测期间生效），快照本身为 7 文件（原六文件 + hp-window-drops.json，见 `logs/snapshot-manifest.txt`）。

## 三、协议与环境

- 脚本：`scripts/bench.mjs` 为 R44/R49 同一份字节（sha256 31a92795…，未改一行）；`scripts/run_perf.sh` 为本线 runner（由 R49 runner 拷贝，仅改 R51 路径/哈希/门槛）；`scripts/summarize_r51.mjs` 由 R49 汇总脚本拷贝并改 pinned app sha。
- 参数：`--mode headless`、不传 `--disable-gpu`（GPU 开）、`--play-ms 40000 --steady-skip-ms 10000 --sample-ms 0`、`--query ""`、frame 1200、traceId 2959、jumps 空、postJumpPlayMs 0；Chrome 159.0.8154.113；视口 1920×1080 DPR1；MIN_FREE 见第四节（300，Lead 02:11 批准）。
- 快照：`snapshot/` 为 public 7 文件副本（app.js 2ec6dd0a…、index.html 68584084…、app.css 868f40f1…、ui-fonts.js 10f6f4ed…、colorlight.js 8a22c920…、colorcompose.js 3f190494…、hp-window-drops.json 518f32e5…），`logs/snapshot-manifest.txt` 为其 sha256 清单；runner 起跑前对快照与 public 双向 sha256 核验并打印 `SNAP_OK snap=.../r51/perf/snapshot sha256 verified`；测后复核 public 七文件未变。本线未写 public、未动 .git。
- 互斥：单臂 5 次串行（r1–r5），每次一个 headless Chrome，间隔约 6 s（再加内存检查）；runner 持共享 `work/r51/.chrome-lock`（mkdir，4 s 重试，等待上限 60 分钟）。
- 可用定义（同 R44/R49）：rc 0、日志含 `W5R18 report`、无 fatal、无 consoleErrors、webgl.ok、三文件 sha 与快照一致、视口 1920×1080、query ""、参数 40000/10000/0、disableGpu=false、wallPlayWindowMs>0、|lostToWallMs|≤50、advance>0、contentAdvanceMs>0。**5 次主运行一次通过。**

## 四、内存门槛调整（Lead 批准，只改门槛）

- 02:06:26 旧 runner 首轮起跑前按原协议等待 `vm_stat free ≥ 1700 MB`，但当时系统 page cache 大（inactive 约 10.5–11.4 GB、free 60–190 MB 偶至 587 MB、pressure level 1、`memory_pressure` 报告 61% free、32 GB 内存），门槛长期无法满足。空等约 4.5 分钟、未启动任何 Chrome/bench，02:10:59 按 Lead 指示以 SIGTERM 终止 runner 并释放锁（`logs/run_perf.log`：`SIGNAL received, releasing lock and exiting` / `LOCK released at 02:10:59`）。该段没有产生任何轮次数据。
- Lead 02:11 决定：MIN_FREE 降为 **300 MB**，并在每次 START 前额外记录 `kern.memorystatus_vm_pressure_level` 与 `inactive`，要求 **pressure level == 1 且 inactive+free ≥ 4000 MB**；每轮若 Chrome 失败（如 `cdp ws not open`）自动重试一次并记录；其他协议不变。详见 `logs/threshold-policy.txt`，runner 日志每次 START 含 free/inactive/sum/pressure/min_free。
- 调整后 5 轮全部一次可用，无 retry、无 spare；5 轮的 pressure level 全 1、sum 10586–11882 MB。未出现内存相关失败。

## 五、逐次数据

| 运行 | trueDraw ms | 小地图 ms | legacyPreMinimap ms | 墙钟 fps | rAF p50/p90/p99/max | activePaintRate | 6 s 窗口绘制（逐窗） | 每轮最小 | 页内损失 ms | 暂停后 RSS MB | afterGc RSS MB | CDP 堆 GC 后 MB | 主机 load 起→止 | 主机 CPU% |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 7.551 | 1.845 | 5.705 | 60.00 | 16.7/16.7/16.8/16.8 | 0.9237 | 361,360,360,360,360,360 | 360 | 2.4 | 1456.5 | 1437.4 | 40.68 | 6.20→5.14 | 38.4 |
| r2 | 7.379 | 1.830 | 5.548 | 60.00 | 16.7/16.7/16.8/16.8 | 0.9175 | 361,360,360,360,360,360 | 360 | 2.5 | 2239.1 | 2074.7 | 40.73 | 3.23→3.10 | 32.8 |
| r3 | 7.264 | 1.777 | 5.487 | 60.00 | 16.7/16.7/16.8/16.8 | 0.9192 | 361,360,360,360,360,360 | 360 | 2.9 | 2260.0 | 2118.2 | 40.71 | 4.34→4.04 | 31.5 |
| r4 | 7.308 | 1.832 | 5.476 | 60.00 | 16.7/16.7/16.8/16.8 | 0.9175 | 361,360,360,360,360,360 | 360 | 3.3 | 2218.5 | 2107.0 | 40.73 | 3.43→3.80 | 34.7 |
| r5 | 7.235 | 1.776 | 5.459 | 60.00 | 16.7/16.7/16.8/16.8 | 0.9183 | 361,360,360,360,360,360 | 360 | 3.0 | 2240.6 | 2082.2 | 40.75 | 3.03→4.59 | 27.3 |
| **中位 / 范围** | **7.308** / 7.235–7.551 | 1.830 / 1.776–1.845 | 5.487 / 5.459–5.705 | 60.00 | 16.7/16.7/16.8/16.8 | 0.9183 / 0.9175–0.9237 | — | 360 | 2.9 / 2.4–3.3 | **2239.1** / 1456.5–2260.0 | 2082.2 / 1437.4–2118.2 | 40.73 | — | 32.8 / 27.3–38.4 |

补充：drawsPerSec 59.97–59.99，稳态窗内绘制数 2399–2400（R49 2398–2400）；over50/over100/over250 全 0；activeRafRate 0.9913–0.9996；pagePlayWindowMs 40002.7–40009.1，wallPlayWindowMs 40006–40012；`before.rows` 全 2354，`after.rows` 全 2560（与 R49 同）；`before.renders` 20/17/16/20/18；gotoFrameMs 1282/1295/1297/1302/1304。

6 s 窗口计数规则（与 R42/R44/R49 一致）：以 `perf.trace` 首行时刻为 0，完整窗口 `[t0+k·6000, t0+(k+1)·6000)`，k < floor((t1−t0)/6000)；每次 trace 2400–2401 行，首窗 361 含窗口边界起点行。

## 六、与 R49（0710984e）的对照

| 项 | R49 0710984e（5 次） | R51 2ec6dd0a（5 次） |
|---|---|---|
| trueDraw 中位 / 范围 | 7.169 ms / 7.139–7.215 | 7.308 ms / 7.235–7.551 |
| legacyPreMinimap 中位 | 5.355 | 5.487 |
| minimap 中位 | 1.830 | 1.830 |
| rAF p50 / p90 | 16.7 / 16.7 | 16.7 / 16.7 |
| rAF p99 / max | 16.8 / 16.8–33.3 | 16.8 / 16.8（全） |
| activePaintRate | 0.9195–0.9213（中位 0.9199） | 0.9175–0.9237（中位 0.9183） |
| activeRafRate | 0.9933–0.9958 | 0.9913–0.9996 |
| 6 s 最小绘制次数 | 360/359/360/359/360 | 360 ×5（首窗 361） |
| 墙钟 fps | 60.00–60.01 | 60.00 ×5 |
| 页内时钟损失 ms | 2.2–3.0（中位 2.8） | 2.4–3.3（中位 2.9） |
| 暂停后 RSS MB（中位） | 2184.1–2362.6（2222.8） | 1456.5–2260（2239.1） |
| afterGc CDP 堆 MB | 34.1–34.2 | 40.7 |
| 主机 CPU% | 25.0–29.5（中位 27.0） | 27.3–38.4（中位 32.8） |
| 主机 load 起 | 2.69–3.21 | 3.03–6.20 |
| 可用运行 | 5/5 | 5/5 |

说明：R51 的 D1 中位差 +0.139 ms（+1.94%），其中 legacyPreMinimap 部分 +0.132 ms、小地图 0，机制上与 hpwin 每行二分查表一致（见第二节，未做配对对照）；主机负载整体略高于 R49，但 5 轮全部一次可用、p50/p90 全 16.7 ms、无失帧档。

## 七、过程留痕

- 02:06:26 建快照副本、runner 首次拿锁（attempt 1）；02:06:26–02:10:59 等 1700 MB 门槛（无数据）；02:10:59 SIGTERM 终止并释放锁；改写 runner 门槛（见第四节、`logs/threshold-policy.txt`）。
- 02:11:17 新 runner 起跑等锁：锁先后由 r51-gates（02:11:03–02:15:18，c1）与 r51-visual（02:15:29–02:16:33，allvis）持有；02:16:35 本线取得 lock（attempt 80）。02:17:24 首轮 START；02:27:31 r5 END；02:28:26 `PRIMARY_DONE usable=5 / 5`、`CHAIN_DONE usable=5 spares_used=0`；02:28:26–02:29:15 runner 收尾执行 `pmset -g log`（主机负载下较慢）；02:29:15 `LOCK released at 02:29:15`（owner.txt 移除、rmdir 成功，随后锁由 r51-gates 取得）。本段结束后本线无 Chrome / bench 进程。
- runner 两次运行日志：`logs/runner-console.log`（首次，含 02:10:59 SIGNAL）、`logs/runner-console2.log`（正式链，含等锁与 `LOCK acquired attempt=80`）；`logs/run_perf.log` 为合并流水。
- 无作废轮次（正式链无 retry / 无 spare）；首次空等段没有结果 JSON。

## 八、文件

- `results/r51-perf-new-r{1..5}.json`（bench.mjs 原样输出）；`results/bench-ab-summary.json`（汇总：rows / arms.new / leaves d1–d5 + scoreD1D5 + allPass / protocol；中位在 `arms.new.*.median`）；`results/snapshot-manifest.txt`；`results/scripts-sha256.txt`。
- `logs/`：5 份正式运行日志、run_perf.log、runner-console{,-2}.log、threshold-policy.txt、snapshot-manifest.txt、pmset-{before,during,after}.txt。
- `scripts/`：bench.mjs（R44/R49 同字节）、run_perf.sh、summarize_r51.mjs。
- `snapshot/`：7 文件只读副本（保留取证）。`tmp/` 已清空（见 CLEANUP-LOG.md）。`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md` 同目录。`shots/` 为空（性能协议不截图）。
