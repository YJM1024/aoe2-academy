# r51-perf 清理记录

日期：2026-12-29

- 临时目录 `work/r51/perf/tmp/bench/`：5 次正式运行的 headless Chrome 用户配置与缓存（`profile-r51-perf-new-r{1..5}-*` / `cache-r51-perf-new-r{1..5}-*` + `crash`），`du -sk tmp` 683,012 KB（≈667 MB）→ 删除后 `tmp/` 为空并 rmdir。删除前确认本线无 bench.mjs / Chrome 进程。
- 保留：REPORT.md、SUMMARY-TO-LEAD.md、CLEANUP-LOG.md、scripts/（bench.mjs、run_perf.sh、summarize_r51.mjs）、logs/（5 份正式日志、run_perf.log、runner-console{,-2}.log、threshold-policy.txt、snapshot-manifest.txt、pmset-{before,during,after}.txt）、results/（5 份正式 JSON、bench-ab-summary.json、snapshot-manifest.txt、scripts-sha256.txt）、snapshot/（public 七文件只读副本 1.74MB JSON 含在内，供复跑/取证）。
- 作废段：02:06:26–02:10:59 的首次 runner 空等 1700 MB 内存门槛，无结果 JSON、无 profile/cache；仅留 runner 日志（`logs/runner-console.log`、`logs/run_perf.log`）与 `logs/threshold-policy.txt`。
- 共享锁 `work/r51/.chrome-lock`：本线 02:06:26–02:10:59 首次持有（SIGTERM 释放）、02:16:35–02:29:15 正式链持有（release 正常）；之后锁由 gates 持有，本线未触碰。
- 未改动 public（app.js 仍 2ec6dd0a…，七文件收尾复核一致），未动 .git，未写 PROJECT-STATUS.md 与账本，未删既有文件，未用 caffeinate，未启动原版游戏。
