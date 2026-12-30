# r51-perf → Lead 回报（新默认 2ec6dd0a 性能重测）

## 结论

新默认 app.js 2ec6dd0a（426,255 B，R50 hpwin-merge 晋升）上，按 R44/R49 同一协议、同一 bench.mjs 字节跑满 N=5 次可用运行（无 retry、无 spare），D1–D5 五片性能叶**全部 PASS**，D1–D5 得分 **11.280140**（R49 为 11.291408，差 −0.011268 全部来自 D1）。

## 逐叶

| 叶 | 门槛 | 5 次读数 | 结论 |
|---|---|---|---|
| D1 trueDraw | 中位 ≤33.3 ms | 7.551 / 7.379 / 7.264 / 7.308 / 7.235 ms；**中位 7.308 ms**，范围 7.235–7.551，均值 7.347 | PASS，余量分 0.820035 × 4 = 3.280140 |
| D2 6 s 窗口绘制 | N≥5 且每完整 6 s 窗口 ≥60 次 | N=5；每轮 [361,360,360,360,360,360]；每轮最小 360 | PASS (1.0) |
| D3 activePaintRate | ≥50% | 0.9237 / 0.9175 / 0.9192 / 0.9175 / 0.9183（中位 0.9183，最小 0.9175） | PASS (1.0；p90 paint 计时仍按历史口径未测) |
| D4 rAF p50 | ≤16.7 ms | 5 轮全 16.7 ms | PASS (5.0) |
| D5 rAF p90 | ≤33.3 ms | 5 轮全 16.7 ms（p99/max 全 16.8，over50 全 0） | PASS (1.0) |

## 其他必报项

- 墙钟 fps 5 轮全 60.00；页内时钟损失 2.4/2.5/2.9/3.3/3.0 ms；stalls 每轮 11 条全在 probe 起点前（播放窗外）；pmset 02:09–02:30 无 Sleep/Wake。
- 自然推进：每轮 1200 → 1986（+786 帧），内容时钟 +39942 ms，playing rAF 回调 2400/2400/2401/2400/2400。
- consoleErrors 0、consoleWarnings 0（5 轮）。
- RSS afterPause 1456.5 / 2239.1 / 2260 / 2218.5 / 2240.6 MB（中位 2239.1，R49 2222.8，+0.7%；r1 为个别偏低值）；afterSeek 1990.8–2010.7；afterGc 1437.4–2118.2；页内堆 afterGc 141.1–141.2 MB（R49 134.6，+6.5），CDP 堆 afterGc 40.68–40.75 MB（R49 34.1–34.2，+6.6）。
- 主机 CPU 27.3–38.4%（R49 25.0–29.5）；load 起 3.03–6.20（R49 2.69–3.21）。
- 门槛：按 Lead 02:11 批准，MIN_FREE 1700→300，另 pressure level==1 且 inactive+free≥4000 MB（实测每轮 sum 10586–11882 MB，pressure 全 1）；每轮落 START 的 free/inactive/sum/pressure。其他协议不变，bench.mjs sha 31a92795… 同字节。

## hpwin 影响定位

- trueDraw +0.139 ms（+1.94%）全部落在小地图之前的部分（legacyPreMinimap 中位 5.487 vs R49 5.355，+0.132）；小地图中位 1.830 不变；绘制次数 2399–2400 不变；行数 2354/2560 同 R49。→ **稳态每帧开销**：`drawHpBars` 每行一次 `hpwinInWindow` 二分查表；表常驻堆（CDP 堆 GC 后 +6.6 MB）。
- **不是首帧一次性加载**：同步 XHR 读 1.74 MB JSON 发生在 seek 后首个绘制帧（before.renders 16–20，R49 16–18；gotoFrameMs 1282–1304，R49 1284–1292），位于 40 s 测量窗之前；consoleWarnings 0 表明快照 proxy 正常提供 JSON。
- 边界：未做 `?hpwin=off` 配对对照（单臂 query "" 协议），归因为机制+分量差一致的推断，不是因果实测。D1 变化远小于门槛，PASS 不受影响。

## 口径备注

- 5 份正式 JSON 的 `inputs.serverMjsSha256` 均为 a235339d…（R50 修 /hp-window-drops.json 路由后的生产 server），快照为 7 文件（六文件 + hp-window-drops.json 518f32e5…）。
- 首次 runner 因旧 1700 MB 门槛空等 4.5 分钟（无数据），02:10:59 SIGTERM 释放锁；正式链 02:17:24–02:27:31；02:28:26 PRIMARY_DONE 5/5；02:29:15 锁释放给 gates。等在锁上的时段：gates c1 02:11:03–02:15:18、visual allvis 02:15:29–02:16:33、本线 02:16:35 取得。
- 未改 public/.git/PROJECT-STATUS.md/账本。清理 perf/tmp 683,012 KB → 0。

## 文件

`playback/game-ui/work/r51/perf/`：REPORT.md、SUMMARY-TO-LEAD.md、CLEANUP-LOG.md、results/{r51-perf-new-r1..5.json, bench-ab-summary.json, snapshot-manifest.txt, scripts-sha256.txt}、logs/（5 份运行日志、run_perf.log、runner-console{,-2}.log、threshold-policy.txt、snapshot-manifest.txt、pmset-*）、scripts/{bench.mjs,run_perf.sh,summarize_r51.mjs}、snapshot/（7 文件）。
