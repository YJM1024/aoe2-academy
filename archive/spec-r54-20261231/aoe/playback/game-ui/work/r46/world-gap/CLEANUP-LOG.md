# R46-WORLD-GAP 临时文件清理记录（2026-12-28）

范围仅限 `work/r46/world-gap/` 与共享锁 `work/r46/.chrome-lock/`；保留全部报告、脚本、结果、截图与候选。

- 删除 headless Chrome 一次性用户配置目录 8 个（均位于 `work/r46/world-gap/tmp/chrome/prof-*`），来自冒烟采集 1–4 与 18 帧正式采集（comp、aa 两个变体各一次）；随后删除空的 `tmp/chrome` 与 `tmp/`（回收约 142 MB，`tmp/` 归零后移除）。
- 共享锁 `work/r46/.chrome-lock/` 采集结束时已释放；ps 复核无本线 chrome 进程残留。
- 保留：REPORT.md、SUMMARY-TO-LEAD.md、CLEANUP-LOG.md、cand/（候选快照）、scripts/、results/、shots/（comp 与 aa 各 18 帧，合计约 100 MB）、logs/。
- 未改 public、未碰 .git、未删除工作区任何正式文件或证据。
