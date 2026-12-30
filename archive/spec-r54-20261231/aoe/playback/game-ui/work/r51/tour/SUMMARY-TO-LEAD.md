# r51-tour → Lead 摘要（2026-12-29 03:28 CST）

**结论：在 R51 新默认（app.js 2ec6dd0a… / 426,255 B，R50 受伤血条窗口数据晋升默认）上，E1a 全量帧遍历与 E6 清单完整性两项独立复核均通过。E1a 判定 PASS，ratio 1.0（权重 4 → 4.0）；E6 判定 PASS，ratio 1.0（权重 0.5 → 0.5）。** 全部 9,487 帧逐个顺序 seek 均可装载、索引一致、每帧有绘制，`full-tour.json ok=true`，9 条检查全部通过。E1b、E4 仍为 NOT_RUN（本遍历不产生像素证据）。

## 一、关键读数

| 项 | 读数 |
|---|---|
| 目标 | app.js 2ec6dd0a… / 426,255 B（无 query 的默认路径）；public 全量快照 460 文件 / 291,001,747 B，含新增 `hp-window-drops.json` 518f32e5… / 1,739,994 B；起跑前、finalize、收尾三次一致；代理实测 21 路静态资源全部命中快照 |
| 服务端 | `server.mjs` 为 Lead 02:12 修复后的 a235339d… / 20,465 B（新增 `/hp-window-drops.json` 路由）；快照清单与驱动期望值在起跑前已更新，见 `logs/transport-server-change.txt`；public 460 文件未受影响 |
| 覆盖 | requested 9,487 / attempted 9,487 / dataOk 9,487 / failed 0 / gaps 0 / 0..9486 顺序完整 |
| 绘制活性 | drawObserved **9,487/9,487（100%）**，drawZero 0；drawDelta 最小 1、合计 15,424，分布 {1:4652, 2:3809, 3:952, 4:72, 5:2} |
| seek 耗时（全 9,487 帧） | avg 164.83 / p50 161.2 / p90 261.8 / p95 306.9 / p99 357.3 / max 600.3 ms@8204；sumSeekMs 1,563,722；lastFetch p50 7 / p95 91 / max 344 |
| 分段与墙钟 | seg1 02:33:16 起跑，02:55:53 在 7,185/9,487 帧（75.74%）因 CDP websocket 断开异常结束（错误 `websocket closed while awaiting Runtime.evaluate`，页内无异常）；seg2 03:01:26 自 i=7185 续跑，03:20:03 到 9,486 并 FINAL 通过。同一 journal 无重跑无重复（duplicate 0 / badJournalLines 0）；锁 03:20:04 已释放 |
| 终态 | frame=dataFrame=9486，playing false，timeMs 773,272，rows 5152，chat 115，renders 6173；末帧自动弹结算提示 open=true、drawn=true「游戏回放已完成。」[返回地图, 离开地图] |
| rows | min 2,140@21 / max 5,811@7467 / sum 36,650,584 / zero 0（与 R49 完全相同） |
| heap MB（逐帧） | min 147 / 中位 252 / max 525 |
| 运行时错误 | exception 0 / console.error 0 / windowError 0 / rejection 0 / networkFailure 0；**但 logEntry 有 9 条：4 条 Canvas2D warning + 5 条 502 资源加载 error（见下）** |
| 字体、终态资源 | 字体缺「缆」（既有，同 R49）；spritesLoaded 47 / failed 0；ap.loadedMeta 335（R49 503）/ failedMeta 0；loadedImgs 10,824（R49 27,856）/ failedImgs 5（R49 0）；missingUi [] |
| 环境 | macOS darwin / Node v26.13.1；无头 Chrome，1920×1080，原生默认参数、无 query |

## 二、需要账本与 Lead 知悉的三件异常（均已记入报告与 journal，不改变 E1a/E6 判定）

1. **seg1 在 75.74% 处停于传输层断开。** 原因是驱动与页面的调试通道（CDP websocket）在等待一次求值时关闭；节点日志记 `SEGMENT 1 FAILED`，该段 7,185 条记录全部 ok（i=0..7184，无零绘制）。这是运行通道的问题，不是页面逻辑报错。
2. **自动续跑曾因包装脚本缺陷失败一次，已修复。** 本机 bash 3.2 在严格模式下对空参数数组报错（`args[@]: unbound variable`），这是从 R45/R49 继承的潜在缺陷，首次续跑才触发；trap 已正常释放锁。修复仅限包装脚本的分支判断，遍历协议、观测表达式、阈值与 9 条 checks 未动。已核实 R45/R49 单段跑完故未触发。
3. **seg2 期间有 54 个帧间停顿与 5 次 502 资源请求。**
   - 54 个停顿平均 8.3 秒（共多出约 422 秒，约占 seg2 墙钟的 7 分钟），大致每 36–42 帧一次、落在整十秒附近；停顿前后帧均 ok=true、有绘制，seekFrame 内部耗时读数正常或偏高；seg1 与 R45/R49 均无此现象。停顿期间本线无其它进程、未写其它文件；**原因未确认**，只记现象，不作归因。
   - 5 次 502 都是代理向上游按需要求贴图时被对端重置（ECONNRESET），页面记录了 5 条 console error；对应时刻前后帧全部 ok=true。终态 loadedImgs 10,824（R49 27,856）、spritesLoaded 47（R49 79）、loadedMeta 335（R49 503）——部分源于 seg2 从 7,185 续跑按需加载集合不同，部分可能与失败请求有关，未拆分归因。
   - 读耗时数据时请带此注：avg/p50 等为全 9,487 帧的 seekFrame 内耗时，不含帧间停顿；实际墙钟为 seg1 22m36s + 等锁约 5.5 min + seg2 18m37s ≈ 46m48s。
   - `consoleErrorCount=0` 的统计口径是脚本捕获的 `console.error` 事件，不含 `Log.entryAdded` 的 error 级条目；报告已明确列出这 5 条 502，不以 0 掩盖。

## 三、E6（清单完整性）独立复核

- 命令：`cd playback/game-ui && node scripts/verify-hashes.mjs`（03:22:22 CST，exit 0）。日志 `work/r51/tour/logs/e6-verify-hashes.log`，判定 `work/r51/tour/results/e6-verdict.json`。
- 输出：evidence/SHA256SUMS **159 条 0 bad / 0 missing**；evidence/deliverables-sha256.txt **checked 3,476 条 0 bad / 0 missing**；检查合计 **3,635**；coverage files=127,040，evidence listed=159，deliverables listed=3,317，**uncovered(non-work)=0**；OK 行出现，exit 0。
- 清单状态：SHA256SUMS 16,276 B / sha256 c190bcd4…（mtime 02:12:28）；deliverables-sha256.txt 428,878 B / sha256 0b38c1e8…（mtime 02:12:28）；清单内 `public/app.js` 条目 = 2ec6dd0a… / 426,255 B，含 `hp-window-drops.json` 条目。清单不含 `work/` 路径，本线新增文件不进清单；本轮只读复核，未改 evidence 清单。
- 判定：PASS，ratio 1.0，score_raw 0.5（权重 0.5）。只证明清单与当前字节一致，不证明视觉/音频保真。

## 四、与 R49 对照（趋势，不归因）

avg 161.2 → 164.83 ms；p50 151.6 → 161.2；p90 251.6 → 261.8；p95 297 → 306.9；p99 329.9 → 357.3；max 456.9@5830 → 600.3@8204；sumSeekMs 1,529,316 → 1,563,722（+2.25%）。drawDelta 分布 R49 {1:4735,2:3789,3:881,4:80,5:2} → R51 {1:4652,2:3809,3:952,4:72,5:2}，两轮均无零绘制；rows 三项与 R49 完全相同。慢帧全部 drawDelta≥2。

## 五、账本建议（由账本线/Lead 执行）

- E1a：state PASS，ratio 1.0，score_raw 4.0；measured 改写为 2ec6dd0a / 426,255 B 的 R51 读数（取上表），source 指向 `work/r51/tour/results/full-tour.json`、`e1a-verdict.json`、`journal/frames.jsonl`、`journal/segments.jsonl`、`snapshot-manifest.json`、`REPORT.md`；boundary 保留「顺序 seek 仅证装载/数据/绘制活性，≠ 逐像素 ≠ 自然连续播放 ≠ 帧率」，并可附注「两段续跑，seg1 因 CDP websocket 断开，seg2 有 54 个帧间停顿与 5 次资源 502（前后帧 ok）」。
- E6：state PASS，ratio 1.0，score_raw 0.5；measured 改为 159/159 + 3,476/3,476，0 bad / 0 missing / 0 uncovered，coverage files=127,040；source 指向 `work/r51/tour/logs/e6-verify-hashes.log`、`results/e6-verdict.json`、evidence 两套清单。
- E1b / E4 保持 NOT_RUN 0；指数变化由账本线核算。

## 六、口径、边界与清理

- 脚本适配：源为 R49 五脚本；替换仅目标哈希/大小、目标文字与文件计数（459→460、含 hp-window-drops.json）、轮次/路径/owner、锁等待参数（seq 900、4s）、make_snapshot 文本与路径、EXPECTED/manifest 的 server.mjs 条目（a3062f4e→a235339d）；另增 memory_sampler.sh（只观测）。OBSERVE/INSTALL/seekFrame 节拍/drawDelta 定义/journal 字段/resume-finalize/9 条 checks/阈值全未改；wrapper 空数组修复见二.2。`node --check`、`bash -n`、`py_compile` 通过。
- 边界：顺序 seek ≠ 逐像素 ≠ 自然连续播放 ≠ 帧率证据；只对 2ec6dd0a 冻结快照成立；字体缺「缆」同前；seg2 停顿与 502 根因未定。
- 锁：seg1 02:33:16 取得（attempt 58）→ 02:55:56 trap 释放；seg2 03:01:20 取得（attempt 19）→ 03:20:04 释放。期间按 Lead 02:24/02:30 让位 audio-rt 等短窗（原 wrapper 02:24:57 暂停，02:29:28 重排，02:58:20 重排；详见 `logs/lock-wait.log`）。03:22:47 起锁由 r51-gates 持有（非本线）。
- 清理：删除 `work/r51/tour/tmp` 下两次运行的一次性 profile 与 cache 共 4 个目录（`du` 384,920 KB，约 376 MB），空 `tmp/tour` 与 `tmp` 目录一并删除；无本线残留进程；scripts/__pycache__ 无。已在 `work/r51/tour/CLEANUP-LOG.md` 与 `playback/game-ui/work/CLEANUP-LOG.md` 记明。
- 未改 public、`.git`、账本、`PROJECT-STATUS.md`；未删任何报告、脚本、证据与快照。
- 产物（`work/r51/tour/`）：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`；`scripts/`（6）；`results/`（full-tour.json、full-tour-perframe.json、e1a-verdict.json、e6-verdict.json、final-endstate.json、live-state.json、snapshot-manifest.json、journal/{frames,segments,events,proxy-errors}.jsonl）；`logs/`（tour-node.log、tour-progress.log、wrapper.log、wrapper-console.log、memory-samples.log、lock-wait.log、server-seg1/2.log、transport-server-change.txt、snapshot-verify-start/end.json、snapshot-hashes.txt、e6-verify-hashes.log 等）；`snapshot/`（460 文件冻结快照）。
