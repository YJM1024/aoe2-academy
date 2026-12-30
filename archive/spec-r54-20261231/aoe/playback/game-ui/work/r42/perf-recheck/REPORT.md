# R42 性能复测报告（新默认 494cd0d5 对 合并基线）

日期：2026-12-28　执行：r42-perf-recheck

## 一、结论

新默认（`app.js` 494cd0d5，`index.html` 68584084）与合并基线（`app.js` d5f8f71f，`index.html` ecaba693）在空载条件下 3 对交错复测中**没有可检出的性能回退**：两臂都能跑满 60 帧，稳态绘制耗时与内存持平。第三对测量期间主机受其他并发任务影响负载上升，两臂都掉帧，新默认掉得略少，但样本量不足以把这点差异当作结论。

- 有效运行：new 3 次（本目录 `results/r42-recheck-new-r{1,2,3}.json`），base 3 次（`base-r{1,2,3}`）。加上 `work/r42/merge/results/` 已有的 2 次 new，新默认共 5 次有效运行，满足 v2.18 账本 N≥5 的口径。
- 全部 6 次运行：无控制台错误、无 fatal，全程无睡眠（丢失时间 1.9–3.9 ms）。
- 汇总文件：`results/bench-ab-summary.json`（结构：arms / rows / pairs / paired，行字段与 merge 的 `bench-ab-summary.json` 兼容并 additive 加入墙钟字段）。

## 二、协议

- 脚本：`scripts/bench.mjs`（与 merge 同一份，只加了诊断/墙钟字段，不删旧字段），`scripts/run_pairs_plain.sh`。
- 模式：Chrome headless、GPU 开启（ANGLE Metal）、1280×720、`--play-ms 40000 --steady-skip-ms 10000 --sample-ms 0`、`query=''`。
- 顺序：pair 1 new→base，pair 2 base→new，pair 3 new→base；每臂单 Chrome，臂间无其他本任务进程。
- 快照目录 `tmp/snap-new`（取自 `public/` 当前五文件）与 `tmp/snap-base`（merge 的基线快照，index ecaba693 + app d5f8f71f + css 868f40f1）。均经 sha256 核验。
- **不启用任何 caffeinate 保活循环**。理由见第四节。

## 三、数据

墙钟口径 `perf.clock.wallFpsSteady`（rAF 回调的 `Date.now()` 间隔，稳态 30 s 窗口）为主，页内 `performance.now` 口径（`perf.raf.observedFpsSteady`）为辅。

| 运行 | 墙钟 fps | 页内 fps | p50/p90 ms | 绘制 ms | 小地图 ms | 超 50ms 帧 | 暂停后 RSS MB |
|---|---|---|---|---|---|---|---|
| new-r1 | 60.00 | 60.00 | 16.7 / 16.7 | 7.245 | 1.854 | 0 | 2232 |
| base-r1 | 60.00 | 60.00 | 16.7 / 16.7 | 7.177 | 1.833 | 0 | 2194 |
| base-r2 | 60.00 | 60.00 | 16.7 / 16.7 | 7.209 | 1.860 | 0 | 2196 |
| new-r2 | 60.01 | 60.00 | 16.7 / 16.7 | 7.236 | 1.858 | 0 | 2188 |
| new-r3 | 58.34 | 58.33 | 16.7 / 16.7 | 8.028 | 2.052 | 3 | 2232 |
| base-r3 | 55.65 | 55.70 | 16.7 / 16.8 | 9.065 | 2.294 | 6 | 2223 |

均值：new 墙钟 59.45 fps / 绘制 7.503 ms / 小地图 1.921 ms / 暂停后 RSS 2217.5 MB；base 墙钟 58.55 fps / 绘制 7.817 ms / 小地图 1.996 ms / 暂停后 RSS 2204.4 MB。

配对差（new − base）：墙钟 fps 0.00 / +0.01 / +2.69（均值 +0.90）；绘制 +0.068 / +0.027 / −1.037 ms（均值 −0.314）；主机 CPU% −3.4 / +3.2 / −2.6。

各次主机 load（起→止）：new-r1 3.12→4.19，base-r1 4.19→4.04，base-r2 4.04→3.04，new-r2 3.04→3.97，new-r3 3.97→5.40，base-r3 5.40→4.49。pair 1–2 落在 4 左右且两臂均顶到 60 fps 上限，差异分辨不了；pair 3 主机负载明显升高，两臂同时掉帧。pair 3 中 `perf.clock.stalls` 的 11 个 350 ms 档位都在播放窗口之前（采样阶段），不在稳态窗口内。

## 四、环境事实与失败记录（为什么不用保活）

- 本机无人操作时约每 10–20 s 进入 Maintenance/Clamshell Sleep（`pmset -g log` 可见）。睡眠期间 wall 时钟走、页内 `performance.now` 停：早期 smoke 实测墙钟 16.7 s 而页内 8.8 s，页内 fps 会被高估。因此给 `bench.mjs` 增加了墙钟 rAF 字段（`perf.clock.wallFpsSteady` / `wallPlayWindowMs` / `steadyIntervalsWall` / `lostToWallMs`），判定以墙钟为主。
- 曾用 `caffeinate -u -d -i -t 6` 循环保活（`scripts/keep_awake.sh`、`scripts/run_ab.sh`），核对 40 s 无间隙；但合盖/息屏时 Chrome 主进程被系统收掉：10:24–10:51 期间 7 次运行停在 ready 前后，DevTools WebSocket 报 code 1006，`chrome exit code=0`，`pmset` 同时记录 `Entering Sleep state due to 'Clamshell Sleep'`。这是主机电源事件，不是页面错误。失败运行的 JSON 都被后续有效运行覆盖（同名标签），失败记录保存在 `logs/bench-ab-recheck.log`、`logs/smoke2.log`、`logs/smoke3.log` 及对应的 `results/smoke2.json`、`results/smoke3.json`（fatal 字段非空）。
- 11:07 之后主机保持清醒（显示休眠但无睡眠事件），去掉保活后 6 次运行全部一次成功（无 retry）。
- 因此 `scripts/bench_ab_recheck.sh` / `scripts/run_ab.sh` / `scripts/keep_awake.sh` 保留为记录，**不再使用**；正式测量走 `scripts/run_pairs_plain.sh`。

## 五、边界与局限

- 每臂 40 s、稳态 30 s，3 对；两臂多数时间都顶在 60 fps 上限上，属于饱和态对比，对「上限以下还有多少余量」不敏感。真实余量要看绘制耗时：两臂同为约 7.2–7.5 ms/帧。
- pair 3 受外部负载干扰，不构成「新默认更快」的证据；仅说明重负载下未见更差。
- 仅测默认查询串、默认相机与 1 个跳转帧（与 merge 协议一致），不含 `?compose=1` 或其它开关；`?compose=1` 单臂在 merge 已单独记录，不在本次复测范围。
- 未测长时播放（>40 s）与长时间内存增长；内存只取 `afterSeek` / `afterPause` 两个检查点，两臂差异在运行间波动范围（−7.5…+37.6 MB）内。

## 六、文件

- `results/r42-recheck-{new,base}-r{1,2,3}.json`：六次有效运行（bench.mjs 完整输出）。
- `results/bench-ab-summary.json`：汇总（arms / rows / pairs / paired）。
- `results/smoke*.json`：环境探路运行，`smoke2/3` 为电源事件失败样本，`smoke4` 有效短跑。
- `logs/`：各臂日志与 runner 日志（`bench-ab-r42-recheck.log` 为正式 3 对的流水）。
- `scripts/`：bench.mjs、run_pairs_plain.sh、summarize_recheck.mjs、历史脚本（keep_awake.sh、run_ab.sh、bench_ab_recheck.sh）。
- `tmp/`：Chrome 配置/缓存/快照，属于可重建临时产物，收尾已清理。
