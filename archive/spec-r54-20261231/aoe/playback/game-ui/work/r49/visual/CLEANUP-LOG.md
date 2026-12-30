# R49 画面读数重测 · 清理记录

日期：2026-12-29 00:11（Asia/Shanghai）。目录：`playback/game-ui/work/r49/visual/`。

| 项目 | 大小（KB） | 处理 | 说明 |
|---|---:|---|---|
| `tmp/chrome`（headless 用户配置，`prof-1798473753556-e9ei7`） | 45,656 | 删除 | 18 帧 A1/A6/A7 抓拍（capture_merge.mjs）一次性 profile；进程退出后删除 |
| `tmp/chrome-prof-kinds-1798474117314` | 142,116 | 删除 | A5 字形探针一次性 profile；脚本无自动自清，本轮手工删除 |
| `tmp/chrome-prof-stats1-1798474108121` | 143,420 | 删除 | A4/A5 统计页抓拍一次性 profile；脚本无自动自清，本轮手工删除 |
| `tmp/`（空目录） | — | rmdir | 上述三项清完后为空 |
| 合计 | 331,192 | | 约 323 MB |

- A3 抓拍（capture_r49_a3.mjs）一次性 profile `tmp/chrome-prof-a3-1798474097456`（150,676,012 B）由脚本自己删除（记录在 `results/capture-r49-a3.json` cleanup.profile）。
- 复核：`ps` 无本线 `private-server-r49-a3`/`private-server-stats`/Chrome profile 进程残留；删前核对目录均以 `/work/r49/visual/tmp/` 开头，且均为无头 Chrome 一次性用户配置。
- 未删除任何报告、脚本、截图、证据、快照；保留 `snapshot/`、`shots/`、`results/`、`scripts/`、`logs/`。
- 共享锁 `work/r49/.chrome-lock`：本线已在 00:08:43 释放（修复 rmdir 前未删 owner.txt 的问题后再次成功释放；00:09:22 起 owner 为 r49-perf）。本线不再申请 Chrome 锁。
- 公开目录 `playback/game-ui/public/` 未改动（`public/app.js` 仍 0710984e…，424,551 B；`public_unchanged=true`）。未碰 `.git`，未启动原版游戏或 Capture Age，未写指标账本与 PROJECT-STATUS.md。
- 首轮 allvis 中两次失败运行的私有服务器日志（`logs/private-server-1798473801269.log`、`-1798473802558.log`、`-1798473803825.log`）保留作失败证据，不属临时浏览器缓存。
