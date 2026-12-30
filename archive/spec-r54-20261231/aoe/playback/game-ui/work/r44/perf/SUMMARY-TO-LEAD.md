# r44-perf → Lead 回报（终版默认 c377afee 性能复测）

## 结论

终版默认 app.js c377afee（419,757 B）上按 r42 perf-recheck 同一协议、同一 bench.mjs 跑满 N=5 次可用运行（备用未启用），指标账本 v2.19 的 D1–D5 五片性能叶**全部 PASS**，与 494cd0d5 的旧读数同一水平。

## 逐叶结论

| 叶 | 门槛 | 5 次读数 | 结论 |
|---|---|---|---|
| D1 trueDraw | 中位 ≤33.3 ms | 7.256 / 7.204 / 7.172 / 7.233 / 7.247 ms；**中位 7.233 ms，范围 7.172–7.256** | PASS，余量分 0.821553 × 权重 4 = 3.286212 |
| D2 6 s 窗口绘制 | N≥5 且每个完整 6 s 窗口 ≥60 次 | N=5；每次 6 个完整窗口 [361,360,360,360,360,360]，**每轮最小 360** | PASS |
| D3 activePaintRate | ≥50%（p90 paint ≤0.5 ms 账本历史口径未测） | 0.9254 / 0.9166 / 0.9175 / 0.9158 / 0.9192，**最小 91.58%，中位 91.75%** | PASS |
| D4 rAF p50 | ≤16.7 ms | 5 次全 **16.7 ms** | PASS |
| D5 rAF p90 | ≤33.3 ms | 5 次全 **16.7 ms**（p99、max 16.8） | PASS |

## 其他必报项

- 墙钟 fps：5 次全 60.00（页内 fps 亦 60.00）。
- 页内时钟损失：2.4–3.5 ms（中位 2.8）。
- 睡眠事件：无。perf.clock.stalls 的 11 条约 350 ms 档均在 probe 起点前（采样阶段、播放窗外，与 r42 同位置），稳态窗内 0；pmset 15:10–15:28 无 Sleep/Wake 记录。未用 caffeinate。
- 自然推进：每次 before.playing=false → playing 满 40 s，frame 1200→1986（+786），内容时钟 60132→100074 ms（+39942 ms），probe 2400–2401 个 rAF 回调 100% playing。
- 控制台错误：0（5 次均无 fatal、无 consoleErrors）。
- RSS：afterPause 2208.3 / 2232.8 / 2212.0 / 2213.1 / 2218.1 MB，中位 2213.1。

## 口径说明（需知情）

- 视口按 r42 JSON 实际落盘值 1920×1080 DPR1（r42 REPORT.md 写的「1280×720」与其 JSON 不符；本线以 JSON 为准，已在 REPORT 注明）。
- 快照为 public 六文件副本，起跑前与收尾后均 sha256 核验一致；本线未写 public、未动 .git。
- MIN_FREE=200（vm_stat free 页），5 轮起跑前 free 991/2262/3062/1132/2262 MB。
- 共享锁 work/r44/.chrome-lock：15:14:25 抢占，15:26:45 释放；15:26:46 起为 r44-gate-final 持有，本线未动。
- 过程留痕：首版 runner 的可用判定读错日志路径，chain 1 的 2 次完好运行被误判 UNUSABLE 后整链重启（第 3 次中断无 JSON）；该 2 份 JSON 留档 results/chain1-aborted/、不计入汇总（读数 7.167/7.118 ms 与正式同水平）。正式 chain 2 5 次一次通过，无 retry。
- 清理：tmp 848,548 KB（≈828 MB）→ 0；已记入 work/r44/perf/CLEANUP-LOG.md 与 work/CLEANUP-LOG.md 追加条。

## 文件

`playback/game-ui/work/r44/perf/`：REPORT.md、SUMMARY-TO-LEAD.md、CLEANUP-LOG.md、scripts/{bench.mjs,run_new.sh,summarize_r44.mjs}、logs/、results/{r44-perf-new-r1..r5.json, bench-ab-summary.json, chain1-aborted/}。
