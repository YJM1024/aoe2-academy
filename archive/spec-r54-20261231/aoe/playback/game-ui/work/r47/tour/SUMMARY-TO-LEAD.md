# R47-Tour-E1b 给 Lead 的汇要

- 任务：R47 轮计划第 6 项——按 E1b 口径设计并执行默认路径自然连续播放全片与抽样像素检查，不改阈值，如实报告。
- **结论：E1b 仍 NOT_RUN（0 分），未通过。** 默认路径自然连续播放全片已实际跑完并通过 9/9 检查；但按门槛（「9,487 帧逐像素对比通过 + 默认自然连续播放全片通过并签章」），既没有 9,487 帧逐像素回归证据，也未签章，不能判通过。
- 自然播放实测：默认 URL（无 query）装载 public 全量快照（app.js 仍 c377afee，459 文件起止一致），真实 CDP 鼠标点击 `#btn-play`，`seekFrame` 调用 0；0 → 9486 耗时 780,828 ms（时间线 773,148 ms 的 1.010 倍）；显示帧 6522 次、跳帧 2965（skip 分布 {1:3771,2:2537,3:209,4:3}）、帧号单调不回退；相对墙钟滞后 p50 1 帧 / p95 3 / max 4；异常 0、警告 6 条 Canvas2D、无网络失败；末帧自动弹「游戏回放已完成。」并停 9486；结束后 4 s 与再点播放后仍停 9486（未复位）。`results/fullplay.json` ok=true、checks 9/9。
- 逐像素对照不成立的根因（已证）：同帧自然播放图与纯 seek 图不可直接逐像素比较。
  1. 截屏滞后：CDP 截屏期间页面继续推进，锚点图的真实显示帧由 pre 状态给出（100→103、500→500、1000→1002、2000→2001、4000→4003、6000→6001、8000→8001）。
  2. 镜头平滑跟随：`cam-trace.json` 实测自然播放中 `cam` 落后 `track`，`frame=7999` 最大 11.65 世界单位（`du=8.88,dv=2.77` → 屏幕 426/133 px，最大约 446 px）；8001 回到 0。7994–7999 有连续拖尾。离线按 app.js `camSmoothArrive/camFollowTarget/camTimedAdvance` 对 6522 次显示过渡递推：lag>1 共 384，p50 0、p95 1.76、max 16.3，8000 一带与观测一致。
- 对照数字（`shot-compare.json`）：起始 0 帧逐字节相同；末帧 vs seek-9486 差 0.6757%、max 50（散点，内容一致）；play-0500 vs seek-0500 差 1.97%；自然暂停三例 106/506/1009 vs seek 同帧差 0.0345%、max 18，**仅按钮悬停面**——`hover-check.json` 证明移开指针的 nohover 图 sha 与 seek 同帧完全相同、hover 图 sha 与 natural-paused 相同。故暂停态画面与 seek 一致。
- 锚点 vs seek 显示帧：play-0100(103) 0.2977%；1000(1002) 84.15%；2000(2001) 1.38%；4000(4003) 5.91%；6000(6001) 7.07%；8000(8001) 83.58%——镜头滞后所致。seek_extra 对 7978/7981/7985/7988/7995/7988 等逐一 seek 亦不匹配 play-8000（最小 rmse 25.9）；自然播放探针独立复核得到同样现象。
- 未证边界：原版引擎镜头平滑跟随是否与页面表现一致（无对照）；「显示帧 6522/9487、跳帧 2965 是否满足『播放可做显示插值』口径」由 Lead/Ledger 判；全片 9,487 帧逐像素参考对比（无参考源）未做；GPU/真机未做。
- 交付：`work/r47/tour/REPORT.md`（详细）、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`scripts/`（16 个脚本）、`results/`（fullplay.json、samples.jsonl 3300 条、transitions.json 6522 条、cam-trace.json、seek-extra.json、hover-check.json、phaseA/B/C、shot-compare.json、e1b-summary.json、shots/ 60 张）、`logs/`、`snapshot/`（只读证据 277 MB）。未改 public、未碰 .git、未改账本与阈值、未启动原版游戏或 Capture Age。
- 建议：E1b 口径若要落地，需一条「可对齐时刻」的像素比较方法（例如暂停态对 seek 同帧，或用 pre 状态时间戳插值）；本轮证明暂停态与 seek 逐字节一致，可作为 E1b 下一轮的设计依据，需 Lead 定口径。
