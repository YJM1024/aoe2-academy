# r44-perf 清理记录

日期：2026-12-28

- 临时目录 `work/r44/perf/tmp/`：收尾删除 `tmp/bench/`（5 次正式运行的 Chrome 用户配置与缓存 profile-r44-perf-new-r{1..5}-* / cache-r44-perf-new-r{1..5}-* 及 crash 目录，684,172 KB ≈ 668 MB）、`tmp/snap-new/`（public 六文件快照副本，532 KB，哈希已记入 `logs/snapshot-manifest.txt`，可由 public 重建）、`tmp/pmset-full.txt`（163,844 KB 的 pmset 全量导出，仅取其中 15:10–15:28 窗口统计）。删除合计约 828 MB（du -sk 848,548 → 0），`tmp/` 保留为空目录。
- 作废链 chain 1 的 `tmp/bench/`（3 组 profile/cache，约 400 MB）在终止该链后、重启前已删除。
- 删除前确认本线无 bench.mjs / Chrome 进程占用（ps 检查为空），共享目录 `work/r44/.chrome-lock` 已由本线 runner 于 15:26:45 释放；15:26:46 起该锁由 r44-gate-final 自行占用，本线未动。
- 保留：REPORT.md、SUMMARY-TO-LEAD.md、CLEANUP-LOG.md、scripts/（bench.mjs、run_new.sh、summarize_r44.mjs）、logs/（5 份正式日志、run_new.log、snapshot-manifest.txt、pmset-*.txt、chain1-aborted/）、results/（5 份正式 JSON、bench-ab-summary.json、chain1-aborted/ 2 份留痕 JSON）。
- 未改动 public（app.js 仍 c377afee…、index.html 68584084…、app.css 868f40f1…，收尾复核一致），未动 .git，未删工作区文件（仅删本线 tmp 临时缓存），未启动原版游戏，未用 caffeinate。
