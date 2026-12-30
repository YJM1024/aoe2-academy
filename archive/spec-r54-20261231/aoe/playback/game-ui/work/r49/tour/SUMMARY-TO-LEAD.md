# r49-tour → Lead 摘要（2026-12-29 00:05 CST）

**结论：E1a 在新默认 0710984e（424,551 B）上 PASS，ratio 1.0（权重 4 → 4.0）；E6 独立复核 PASS（ratio 1.0 → 0.5）。** 9,487 帧逐个顺序 seek 全部装载、索引一致、每帧有绘制；`full-tour.json ok=true`，9/9 checks PASS；E1b、E4 仍 NOT_RUN（本遍历不产生像素证据）。

| 项 | 读数 |
|---|---|
| 目标 | app.js 0710984e… / 424,551 B（`shasum` 与清单条目一致）；public 全量快照 459 文件 / 289,260,049 B，起跑前、finalize、收尾三次一致；与 R45 快照相比仅 app.js 变化；代理实测 21 路静态资源全部命中快照 |
| 覆盖 | 9,487/9,487 attempted，dataOk 9,487，failed 0，gaps 0，0..9486 顺序完整 |
| 绘制活性 | drawObserved **9,487/9,487（100%）**，drawZero 0，drawDelta 最小 1、合计 15,286，分布 {1:4735, 2:3789, 3:881, 4:80, 5:2} |
| seek 耗时 | avg 161.2 / p50 151.6 / p90 251.6 / p95 297 / p99 329.9 / max 456.9 ms@5830；wallMs 1,991,708（33.2 min），单段一次跑完；23:29:14 起 → 00:02:31 finalize |
| 活性管线 | rAF 32,545；renders 8 → 20,011（Δ20,003） |
| 运行时 | exception 0 / console.error 0 / windowError 0 / rejection 0 / networkFailure 0；logEntry 2 条（Canvas2D warning，非错误）；无 502 |
| 末帧 | 9486 自动弹结算提示 open=true「游戏回放已完成。」[返回地图, 离开地图]；终态 frame=dataFrame=9486, playing false, timeMs 773272, rows 5152 |
| rows | min 2,140@21 / max 5,811@7467 / sum 36,650,584 / zero 0 |
| E1a 判定 | PASS；ratio 1.0；score_raw 4.0（阈值与 ratio_rule 逐字沿用 v2.22 账本文本） |
| E1b / E4 | NOT_RUN（无逐帧像素对照、无自然连续播放整片；不产生像素锚点） |

## E6（清单完整性）独立复核

- 命令：`cd playback/game-ui && node scripts/verify-hashes.mjs`（23:27:29 CST，exit 0，2.11 s）。日志 `work/r49/tour/logs/e6-verify-hashes.log`，判定 `work/r49/tour/results/e6-verdict.json`。
- 输出：evidence/SHA256SUMS **159 条 0 bad / 0 missing**；deliverables-sha256.txt **checked 3,475 条 0 bad / 0 missing**；检查合计 **3,634**；coverage files=118,054，evidence listed=159，deliverables listed=3,316，**uncovered(non-work)=0**；OK 行出现，exit 0。
- 清单状态：SHA256SUMS 16,276 B / sha256 686c84d1…（mtime 23:21）；deliverables-sha256.txt 428,758 B / sha256 b7b33b6c…（mtime 23:21）；`public/app.js` 条目 = 0710984e… 424,551 B。清单不含 `work/` 路径，本线新增的 `work/r49/tour/**` 不进 deliverables 清单、不需登记；本线未改 evidence 清单。
- 判定：PASS，ratio 1.0，score_raw 0.5（权重 0.5）。只证明清单与当前字节一致，不证明视觉/音频保真。

## 账本建议（由账本线/Lead 执行）

- E1a：state PASS，ratio 1.0，score_raw 4.0，measured 改写为 0710984e / 424,551 B 的 R49 读数（数字取上表），source 指向 `work/r49/tour/results/full-tour.json`、`e1a-verdict.json`、`journal/frames.jsonl`、`journal/segments.jsonl`、`snapshot-manifest.json`、`REPORT.md`；boundary 保留「顺序 seek 仅证装载/数据/绘制活性，≠ 逐像素 ≠ 自然连续播放 ≠ 帧率」。
- E6：state PASS，ratio 1.0，score_raw 0.5，measured 改为 v2.23 新默认 0710984e 复核读数（159/159 + 3475/3475，0 bad / 0 missing / 0 uncovered，coverage files=118054），source 指向 `work/r49/tour/logs/e6-verify-hashes.log`、`results/e6-verdict.json`、evidence 两套清单。
- E1b / E4 保持 NOT_RUN 0；指数变化由账本线算（E1a 4.0 + E6 0.5 若由旧默认 NOT_RUN 转 PASS 则 +4.5，具体以账本线核算为准）。

## 口径一致性、边界与清理

- 脚本适配（口径不变）：目标哈希/大小（0710984e / 424551）、3 处目标文字、make_snapshot/analyze/run_tour 的轮次与路径。已用归一化逐行 diff 确认除这些外与 R45 脚本 **无逻辑差异**；OBSERVE/INSTALL/seekFrame 节拍/drawDelta 定义/9 条 checks/阈值全未改。`node --check`、`bash -n`、`py_compile` 通过。
- 边界：顺序 seek ≠ 逐像素 ≠ 自然连续播放 ≠ 帧率证据；只对 0710984e 冻结快照成立；字体缺「缆」与 R45/R29 相同。
- 锁：23:29:13 取得 `work/r49/.chrome-lock`（attempt=1），00:02:32 释放；锁内独占 33m19s。起跑前 free_mb=2,531（门槛 1,700，others=0），运行中 free_mb 观测最小 64 MB，Chrome RSS 316–653 MB（98 采样）。
- 观察（供 Lead 留意共享锁）：23:27:56 r49-perf 第一个 runner 释放锁时，00:00 之后另一个 perf runner（23:28:09 START、23:28:25 仍有 bench.mjs 存活）未持锁在跑——第二个 runner 的 trap 把第一轮释放写进了日志；本线 23:29:01 确认无 bench/chrome 进程后才抢锁。详见 `logs/lock-wait.log`。
- 清理：删除 `work/r49/tour/tmp/tour` 下一次运行的 headless Chrome 一次性 profile（49,628 KB）与 cache（213,100 KB），tmp 归零并删除空目录（du 262,728 KB）；无残留本线进程；`.chrome-lock` 00:02:32 释放后 00:03:27 由 r49-gates 重新持有（非本线，未触碰）。未改 public（app.js 仍 0710984e…，459 文件快照三次一致）、未碰 `.git`、未写账本与 `PROJECT-STATUS.md`。
- 产物：`work/r49/tour/` 下 REPORT.md、SUMMARY-TO-LEAD.md、CLEANUP-LOG.md、scripts/（5）、results/（full-tour.json、full-tour-perframe.json、e1a-verdict.json、e6-verdict.json、final-endstate.json、live-state.json、snapshot-manifest.json、journal/）、logs/（tour-node.log、tour-progress.log、wrapper.log、wrapper-console.log、e6-*.log、memory-samples.log、lock-wait.log、snapshot-*.json、snapshot-hashes.txt、server-seg1.log、analyze-r49.out）、snapshot/（459 文件只读快照，证据保留）。
