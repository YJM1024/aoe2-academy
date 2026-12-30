# r49-tour 清理记录

## 2026-12-29 00:03–00:05 CST

- 目录 `work/r49/tour/`，一次 headless Chrome 运行的临时目录已删除：
  - `tmp/tour/profile-s1-2026-12-28T15-29-15-177Z`（48 MB 级，`du -sk` 49,628 KB）— 一次性用户配置；
  - `tmp/tour/cache-s1-2026-12-28T15-29-15-177Z`（208 MB 级，`du -sk` 213,100 KB）— HTTP 磁盘缓存；
  - 随后删除空的 `tmp/tour` 与 `tmp/`（`du -sk tmp` 当时 262,728 KB，约 257 MB）；`tmp/` 已不存在。
- 本线与该次运行相关的进程：wrapper 68195、node 68234、headless Chrome 68236 均已退出（00:02:32 wrapper rc=0；00:03:51 `ps` 无 `w5_full_tour_r49` 进程、无 `--user-data-dir=…/r49/tour` 进程）；memory sampler 循环随锁释放自行停止（98 条采样，无残留）。
- 共享锁 `work/r49/.chrome-lock`：本线 23:29:13 取得、00:02:32 释放（owner.txt 已移除、目录 rmdir）；00:03:35 复核时目录已被 `r49-gates` 重新持有（owner: r49-gates pid 75799 at 00:03:27），非本线，未触碰、未删除。
- 脚本自检产生的 `scripts/__pycache__` 已删除。
- 工作区内其余文件未动；未改 `playback/game-ui/public/**`（app.js 仍 0710984e… / 424,551 B，459 快照文件起止一致）；未碰 `.git`；未写账本与 `PROJECT-STATUS.md`；未删任何报告/证据/快照。
- 保留（证据/交付）：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`scripts/`（5 个脚本）、`results/`（full-tour.json、full-tour-perframe.json、e1a-verdict.json、e6-verdict.json、final-endstate.json、live-state.json、snapshot-manifest.json、journal/{frames,segments,events}.jsonl）、`logs/`（16 个文件）、`snapshot/`（public 全量只读快照 459 文件 277 MB，作完整性证据）。
- 说明：`results/live-state.json`、`logs/lock-wait.log`、`logs/memory-samples.log` 为过程记录保留；`logs/wrapper-console.log` 与 `wrapper.log` 内容相同（417 B）。
