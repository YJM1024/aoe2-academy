
## 2026-12-28 11:20 · r42-perf-recheck 收尾清理

- 目录 `work/r42/perf-recheck/`：删除 `tmp/bench/`（约 1.9 GB：20 个 Chrome 用户配置目录与缓存，含 smoke2/3/4 与各次 r42-recheck 运行；含 1 个重启前遗留的 110 MB cache）；删除 `tmp/keeper.pid`。
- 保留：`REPORT.md`、`scripts/`、`results/`（6 个有效臂 JSON、bench-ab-summary.json、4 个 smoke JSON）、`logs/`、`tmp/snap-new` 与 `tmp/snap-base`（各约 0.5 MB，为本次双臂测试的字节快照，sha256 与结果文件 inputs 一致，属证据）。
- 清理前核对无占用（`lsof +D tmp` 无输出）、无相关进程（bench.mjs / profile-r42-recheck / keep_awake 均已结束）；未改动 `public/`，未 git 提交。
