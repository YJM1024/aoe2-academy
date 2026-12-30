# R42 地形混合与色彩段（r42-terrain）临时文件清理记录

开工自检：`work/r42/terrain/` 为新建空目录（scripts/ cand/ results/ logs/ 均由本轮创建）。
本轮只在本目录、以及系统临时目录下的无头浏览器 profile 中产生临时文件；
不改 `playback/game-ui/public/`、不删工作区文件、不改他人目录。

| 时间 | 文件/目录 | 原因 | 回收 |
|---|---|---|---|
| 2026-12-28 07:35 | （开工登记，暂无） | — | — |
| 2026-12-28 08:10 | tmp/chrome（capture 无头 profile，2 份） | 抓图结束，进程已退出 | 已删 |
| 2026-12-28 08:10 | tmp/chrome-r30（r39_smoke 无头 profile，含首次跑错输出路径残留的一份） | 冒烟结束，进程已退出 | 已删，合计回收约 143 MB |
| 2026-12-28 08:10 | results/results/（首次 smoke 因 --out 带目录误写的一层 profile 目录） | 误写路径，无报告产物 | 已删 |

保留：cand/（候选快照）、shots/（18 帧自测截图，106 MB）、results/（报告 JSON）、scripts/、logs/。
清理后 tmp/ 为空；未触碰 aoe 下其他目录或文件。
