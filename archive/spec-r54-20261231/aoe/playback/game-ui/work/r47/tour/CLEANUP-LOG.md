# R47-Tour-E1b 清理记录

## 2026-12-28 21:49 CST

- 删除本线自己产生的一次性临时目录：`tmp/tour/cache-2026-12-28T12-45-54-407Z`（206 MB，HTTP 缓存/中间产物）、`tmp/tour/profile-2026-12-28T12-45-54-407Z`（48 MB，无头 Chrome 一次性用户配置）、`tmp/tour/crops`、`tmp/tour/view`（自查用裁剪/缩放图）、`tmp/tour/pngtest`（PNG 解码自测）、`tmp/tour/diff-*.png`（三张差异标注图）；合计约 **270 MB**。随后删除空的 `tmp/` 目录。
- 本线全部无头 Chrome 进程已退出（每次脚本结束时 `Browser.close` + kill，finally 中删除自己的 profile/cache）；共享锁 `work/r47/.chrome-lock` 已释放（核对时占用者为 r47-audio-mixrules，非本线）。
- 保留（证据/交付，不删）：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`scripts/`（16 个）、`results/`（fullplay.json、samples.jsonl、transitions.json、cam-trace.json、seek-extra.json、hover-check.json、phaseA/B/C、shot-compare.json、e1b-summary.json、journal/、shots/ 60 张）、`logs/`、`snapshot/`（public 全量只读快照 459 文件 277 MB，作完整性证据）。
- 未改 public（app.js 仍 c377afee…，快照起止一致），未碰 `.git`，未改账本/阈值，未启动原版游戏或 Capture Age。
