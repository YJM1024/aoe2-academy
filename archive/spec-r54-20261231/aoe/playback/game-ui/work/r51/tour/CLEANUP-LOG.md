# r51-tour 清理记录

## 2026-12-29 03:27 CST

- 目录 `work/r51/tour/`。两次 headless Chrome 运行的一次性临时目录已全部删除（清理前 `du -sk tmp` = 384,920 KB，约 376 MB）：
  - `tmp/tour/cache-s1-2026-12-28T18-33-17-595Z` — 166,124 KB，seg1 HTTP 磁盘缓存；
  - `tmp/tour/cache-s2-2026-12-28T19-01-26-794Z` — 161,048 KB，seg2 HTTP 磁盘缓存；
  - `tmp/tour/profile-s1-2026-12-28T18-33-17-595Z` — 45,404 KB，seg1 一次性 Chrome 用户配置；
  - `tmp/tour/profile-s2-2026-12-28T19-01-26-794Z` — 12,344 KB，seg2 一次性 Chrome 用户配置；
  - 随后 `rmdir` 空的 `tmp/tour` 与 `tmp/`；现 `tmp/` 不存在。
- 删除前确认：无 `w5_full_tour_r51`、无 `--user-data-dir=…/r51/tour` 的 Chrome、无 `memory_sampler.sh` 进程；wrapper（pid 75960）与 node（pid 77201）已在 03:20:04 退出（最终 node rc=0）；`scripts/__pycache__` 不存在。memory_sampler 在 seg2 结束后随锁释放自行停止，无残留。
- 共享锁 `work/r51/.chrome-lock`：seg1 02:33:16 取得（attempt 58）→ 02:55:56 trap 释放（wrapper 第 2 次调用因 bash 空数组缺陷退出，已修）；seg2 03:01:20 取得（attempt 19）→ 03:20:04 释放（node rc=0）。03:27 复核时锁 owner=r51-gates pid 80776（03:22:47 取得），非本线，未触碰、未删除。
- 未删除任何报告、脚本、截图、证据、快照与日志；保留 `snapshot/`（460 文件）、`results/`、`logs/`、`scripts/`（6 个）。
- 未改 `playback/game-ui/public/**`（app.js 仍 2ec6dd0a… / 426,255 B，460 文件快照起止一致）、未碰 `.git`、未写账本与 `PROJECT-STATUS.md`、未改 `evidence/` 清单。
- 保留的中间观测（非临时缓存）：`results/live-state.json`（finalize 后 done=true covered 9487/9487 ok=true）、`logs/tour-progress.log`、`logs/memory-samples.log`（157 条）、`logs/lock-wait.log`、`logs/wrapper.log`/`wrapper-console.log`、`logs/transport-server-change.txt`、`logs/snapshot-verify-start/end.json`。
