# r49-perf → Lead 回报（新默认 0710984e 性能重测）

## 结论

新默认 app.js 0710984e（424,551 B，R48 speed-merge 晋升）上，按 R44 终版同一协议、同一 bench.mjs 字节跑满 N=5 次可用运行（备用未启用），指标账本 v2.22 的 D1–D5 五片性能叶**全部 PASS**，D1–D5 得分 **11.291408**（旧默认 c377afee 为 11.286212）；与旧默认同一水平，无回退。

## 逐叶结论

| 叶 | 门槛 | 5 次读数 | 结论 |
|---|---|---|---|
| D1 trueDraw | 中位 ≤33.3 ms | 7.169 / 7.139 / 7.215 / 7.206 / 7.148 ms；**中位 7.169 ms，范围 7.139–7.215** | PASS，余量分 0.822852 × 权重 4 = 3.291408 |
| D2 6 s 窗口绘制 | N≥5 且每个完整 6 s 窗口 ≥60 次 | N=5；每次 6 个完整窗口，首窗 361，其余 359–360；**每轮最小 360 / 359 / 360 / 359 / 360** | PASS |
| D3 activePaintRate | ≥50%（p90 paint ≤0.5 ms 账本历史口径未测） | 0.9213 / 0.9199 / 0.9204 / 0.9195 / 0.9195，**最小 91.95%，中位 91.99%** | PASS |
| D4 rAF p50 | ≤16.7 ms | 5 次全 **16.7 ms** | PASS（权重 5） |
| D5 rAF p90 | ≤33.3 ms | 5 次全 **16.7 ms**（p99 均 16.8；max 两次 33.3） | PASS |

## 其他必报项

- 墙钟 fps：60.00 / 59.97 / 60.01 / 59.97 / 60.00（页内同值）。页内时钟损失 2.2–3.0 ms（中位 2.8）。
- 睡眠事件：无。perf.clock.stalls 的 11 条约 343–364 ms 档全部位于 probe 起点前 3.6 s（采样阶段、播放窗外）；pmset 在 23:00–00:30 无 Sleep/Wake/DarkWake 记录。未用 caffeinate。
- 自然推进：每次 before.playing=false（frame 1200）→ playing 40 s，暂停 frame 1986（+786），内容时钟 +39942 ms，probe 2399–2400 个 rAF 回调全部 playing。
- 控制台错误：0（5 次均无 fatal、无 consoleErrors）。over50/over100/over250 全 0。
- RSS：afterPause 2362.6 / 2184.1 / 2206.6 / 2235.3 / 2222.8 MB，中位 2222.8（R44 2213.1，+0.4%）；afterGc 2026.7–2179.6；堆暂停后 166–220 MB、GC 后 134.6 MB。
- 起跑前 free：2651 / 2545 / 2317 / 2643 / 2550 MB（≥200）。主机 CPU 25.0–29.5%，load 2.69–3.21 → 2.90–5.32。

## 口径说明（需知情）

- 协议与 R44 逐项相同：bench.mjs sha 31a92795… 未改一行；headless Chrome 159.0.8154.113 GPU ANGLE Metal；1920×1080 DPR1；play 40000 / steady-skip 10000 / sample 0；query ""；frame 1200；traceId 2959；MIN_FREE 200。快照 public 六文件副本，起跑前双向 sha256 核验，测后 public 未变。本线未写 public、未动 .git、未写账本与 PROJECT-STATUS.md。
- 6 s 窗口规则与 R42/R44 一致（trace 首行起完整 6000 ms 窗）。
- 锁协调：tour 23:29:13–00:02:31 → visual 00:02:32–00:03:24 → gates c1（00:03:27–00:08:13 按 LOCK-QUEUE 放锁）→ visual vis2 00:08:15–00:08:43（结束后未删锁目录，stale）→ 本线 00:09:22 清 stale 锁拿锁，00:10:12 r1 → 00:19:47 r5 结束。本线 runner 收尾因遗留 `trap - EXIT` 未删锁，gates 于 00:21:34 清 stale 接手；已修正 runner。本线之后无 Chrome 需求。
- 作废链：chain2 的 r1 完整 JSON/日志留档 results/aborted-chain2、logs/aborted-chain2（读数 7.316 ms 等，未计入）；chain3/4 未起跑 bench。正式 chain5 5/5 一次通过，无 retry。
- 清理：tmp 684,396 KB（≈668 MB）→ 0（5 组 profile/cache + snapshot 副本），已记 CLEANUP-LOG.md 与 work/CLEANUP-LOG.md 追加条。

## 文件

`playback/game-ui/work/r49/perf/`：REPORT.md、SUMMARY-TO-LEAD.md、CLEANUP-LOG.md、scripts/{bench.mjs,run_perf.sh,summarize_r49.mjs}、results/{r49-perf-new-r1..r5.json, bench-ab-summary.json, aborted-chain2/}、logs/。

## 给账本线的口径备注

- D1–D5 建议按 v2.22 相同阈值/权重/连续余量公式代入 R49 读数：D1 3.291408 + D2 1 + D3 1 + D4 5 + D5 1 = 11.291408。
- 旧账本 v2.22 读数为 11.286212，D1 差异 +0.005196，其余四叶同分。
- 注意：D3 的 p90 paint 计时仍未测（沿历史口径仅按 activePaintRate）。
