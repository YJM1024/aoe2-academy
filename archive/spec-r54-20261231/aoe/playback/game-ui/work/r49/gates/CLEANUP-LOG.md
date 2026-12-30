# R49 gates cleanup log

## 2026-12-29 00:45 · r49-gates-rerun 收尾清理

- 目录：`playback/game-ui/work/r49/gates/`。已确认本线无残留 Chrome / 探针进程（最后一项 C3 第三次运行 00:42:25 结束、锁已释放），删除以下可重建临时目录：
  - `gates/tmp/`（1,312,356 KB）：四个 headless Chrome 用户配置与缓存目录（chrome-profile-*，约 38–48 MB/个）、`tmp/chrome`、`tmp/chrome-r30`、`tmp/run29`（run29 的缓存与 profile）、三份 public 快照副本（`tmp/snap`、`tmp/snap-cand`、`tmp/snap-public`，各约 277 MB）。
  - `gates/snapshot-cand/`（283,456 KB）：run29 使用的 public 快照副本（快照文件由 `results/snapshot-hashes-0710984e.json` 与 `results/r49-gates-summary.json` 记录哈希，可重建）。
  - `gates/order/tmp/`（9,116 KB）：顺序控制探针的 Chrome 临时目录。
- 删除合计 1,604,928 KB（约 1.53 GB）；`gates/` 由约 1,882 MB 降至 284,992 KB。`du -sk` 复核三个目录均已不存在。
- 保留：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`scripts/`（含 r49 包装器与汇总生成器）、`results/`（全部正式 JSON 与两次失败留档）、`logs/`（链日志、各门禁日志、diff 与 partial-notes）、`shots/`（含 run29 16 张、capture 36 张、flags/terlayer/ctl 图）、`shots-0710984e/`（C3 20 张）、`order/results`、`order/logs`、`order/shots-0710984e`。
- 未改 `public/`（app.js 仍 0710984e…，424,551 B；app.css 868f40f1…、index.html 68584084…、ui-fonts.js 10f6f4ed…、server.mjs a3062f4e… 运行前后一致）；未碰 `.git`；未写 PROJECT-STATUS.md 与账本；未启动原版游戏或 Capture Age。
- 共享锁：本线窗口 00:03:27–00:08:13（C1，按 LOCK-QUEUE 提前放锁）、00:21:34–00:31:07（余下 C2 链）、00:32:37–00:35:24（C3 第二次）、00:39:35–00:42:25（C3 第三次），每次结束时 rmdir 释放；当前 `work/r49/.chrome-lock` 不存在。
