
## 2026-12-29 02:33 · r51-perf 收尾清理（性能段）

- 目录 `work/r51/perf/`：删除 `tmp/bench/` 下 5 组 headless Chrome profile + cache + crash（`du -sk tmp` 683,012 KB ≈ 667 MB → 0，rmdir）。删除前确认无本线 bench/Chrome 进程。
- 保留 REPORT.md、SUMMARY-TO-LEAD.md、CLEANUP-LOG.md、scripts/、logs/、results/、snapshot/（7 文件只读副本，可重建）；作废的首段空等无临时产物，仅日志留痕（threshold-policy.txt 记录 Lead 02:11 批准的门槛调整）。
- 共享锁：本线 02:06:26–02:10:59（首段 SIGTERM）、02:16:35–02:29:15（正式链）；未改 public/.git/账本。

## 2026-12-29 03:10 · r51-perf 收尾清理（D7）

- 目录 `work/r51/d7/`：删除 `tmp/perf/` 下 9 组 headless Chrome profile + cache（18 目录，`du -sk tmp` 1,016,116 KB ≈ 992 MB → 0，rmdir）；删除前确认无本线进程。保留 REPORT/SUMMARY/results/shots/logs/scripts/snapshot（460 文件只读副本，278 MB）。
- 删除 `/tmp/d7crops/` 临时裁剪图（定位用 3 张已存 `d7/results/`）。
- `d7/logs/pmset-before.txt`（144 MB，非本线生成的系统日志采集）未删，待 Lead 定夺。
- 共享锁：本线等待 02:36:54–02:55:59，首段 02:55:59–02:56:29（provenance 中止），正式 02:57:44–03:01:16；未改 public/.git/账本。
