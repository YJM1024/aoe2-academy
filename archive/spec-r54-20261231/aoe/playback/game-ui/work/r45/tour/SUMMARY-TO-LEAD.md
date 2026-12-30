# r45-tour → Lead 摘要（2026-12-28 17:49 CST）

**结论：E1a 在终版默认 c377afee 上 PASS，ratio 1.0（权重 4 → 4.000000）。** 9,487 帧逐个顺序 seek 全部装载、索引一致、每帧有绘制；`full-tour.json ok=true`，9/9 checks PASS；E1b、E4 均 NOT_RUN（本遍历不产生像素证据）。

| 项 | 读数 |
|---|---|
| 目标 | app.js c377afee… / 419,757 B；public 全量快照 459 文件 / 289,255,255 B，起跑前、finalize、收尾三次一致；代理实测 21 路静态资源全部命中快照 |
| 覆盖 | 9,487/9,487 attempted，dataOk 9,487，failed 0，gaps 0，0..9486 顺序完整 |
| 绘制活性 | drawObserved **9,487/9,487（100%）**，drawDelta 最小 1、合计 15,453，分布 {1:4598, 2:3888, 3:926, 4:74, 5:1}；R29 的零绘制帧 i=532 本轮 drawDelta=1 |
| seek 耗时 | avg 177.12 / p50 167 / p90 295.7 / max 809.7 ms@7908；wallMs 2,166,299（36.1 min），单段一次跑完 |
| 活性管线 | rAF 32,827；renders 10 → 19,987 |
| 运行时 | exception 0 / console.error 0 / windowError 0 / rejection 0 / networkFailure 0；logEntry 2 条（Canvas2D warning，非错误）；无 502 |
| 末帧 | 9486 自动弹结算提示 open=true「游戏回放已完成。」[返回地图, 离开地图] |
| E1a 判定 | PASS；ratio 1.0；score_raw 4.0（按 v2.20 叶权 4、阈值“每帧 drawDelta≥1、0 failed / 0 gaps”） |
| E1b | NOT_RUN（无逐帧像素对照、无自然连续播放整片） |
| E4 | NOT_RUN（无像素锚点；18 锚点的 A1/A6 抓图由 ab 线/账本线处理） |

- 账本建议：把 E1a 的 measured/source/boundary 更新为 c377afee（source 指向 `work/r45/tour/results/full-tour.json`、`e1a-verdict.json`、`journal/frames.jsonl`、`snapshot-manifest.json`），state PASS，ratio 1.0，score_raw 4.0；E1b/E4 保持 NOT_RUN 0。指数变化由账本线算（E1a +4）。
- 边界：顺序 seek 不是逐帧像素对照、不是自然连续播放、不是帧率证据；字体缺「缆」与 R29 相同。
- 脚本适配（口径不变）：目标哈希/大小、全量快照校验、代理从 4 文件扩为整棵快照树、采样 4→21 路、新增 1 条快照一致性 check（8→9 条）。OBSERVE/INSTALL/60ms 间隔/drawDelta 定义未改。详见 REPORT.md §5。
- 产物：REPORT.md、SUMMARY-TO-LEAD.md、CLEANUP-LOG.md；results/（full-tour.json、full-tour-perframe.json、e1a-verdict.json、final-endstate.json、snapshot-manifest.json、journal/）；logs/；scripts/；snapshot/（459 文件，作证据保留）。
- 清理：删 tmp/tour 下 profile（49 MB）+ cache（208 MB）共约 250 MB（du -sk 262,920 KB），tmp 归零；`.chrome-lock` 已释放（17:47:50），无残留进程；未改 public。
