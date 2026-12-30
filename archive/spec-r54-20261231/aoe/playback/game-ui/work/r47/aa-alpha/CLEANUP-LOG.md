# R47-AA-ALPHA 临时文件清理记录（2026-12-28）

范围仅限 `work/r47/aa-alpha/`；保留全部报告、脚本、结果、截图与候选。

- 删除 headless Chrome 一次性用户配置目录 3 个（`tmp/chrome/prof-*`：18 帧正式采集的 comp 与 aa 各 1 个、4 帧诊断采集 1 个），随后删除空的 `tmp/chrome` 与 `tmp/`（约 146 MB）。
- 共享锁 `work/r47/.chrome-lock/` 采集结束时已由采集脚本释放（复核不存在）；ps 复核无本线 chrome 进程残留。
- 保留：REPORT.md、SUMMARY-TO-LEAD.md、CLEANUP-LOG.md、notes/、cand/、scripts/、results/、shots/、logs/。
- 未改 public（app.js 仍 c377afee…、index.html 仍 68584084…）、未碰 .git、未删除工作区任何正式文件或证据。
