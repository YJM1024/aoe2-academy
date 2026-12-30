# r49-perf 清理记录

日期：2026-12-29

- 临时目录 `work/r49/perf/tmp/`：收尾删除 `tmp/bench/`（5 次正式运行的 headless Chrome 用户配置与缓存 `profile-r49-perf-new-r{1..5}-*` / `cache-r49-perf-new-r{1..5}-*`、`crash`，约 668 MB）与 `tmp/snap-new/`（public 六文件快照副本 536 KB，哈希已记入 `logs/snapshot-manifest.txt`，可由 public 重建）。删除合计 684,396 KB ≈ 668 MB（`du -sk tmp` 684,396 → 0），`tmp/` 保留为空目录。
- 作废链 chain2 的临时 profile/cache（1 组，已随其 r1 终止后删除，含在上述 `tmp/bench` 计数内）；`results/aborted-chain2/` 与 `logs/aborted-chain2/` 的留痕 JSON/日志按规则保留。
- 删除前确认本线无 bench.mjs / Chrome 进程（ps 检查为空）。共享锁 `work/r49/.chrome-lock` 的归属：本线 00:09:22 接手、00:21:34 由 r49-gates 检测到本线 runner 已退出后清 stale 接手，本线未触碰之后的锁。
- 保留：REPORT.md、SUMMARY-TO-LEAD.md、CLEANUP-LOG.md、scripts/（bench.mjs、run_perf.sh、summarize_r49.mjs）、logs/（5 份正式日志、run_perf.log、runner-chain{3,4,5}-console.log、snapshot-manifest.txt、pmset-*.txt、aborted-chain2/）、results/（5 份正式 JSON、bench-ab-summary.json、aborted-chain2/）。
- 未改动 public（app.js 仍 0710984e…，六文件收尾复核一致），未动 .git，未删工作区文件（仅删本线 tmp 临时缓存），未启动原版游戏，未用 caffeinate。
