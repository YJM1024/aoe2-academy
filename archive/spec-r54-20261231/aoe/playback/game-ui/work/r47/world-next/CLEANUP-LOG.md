# R47-world-next 清理记录

日期：2026-12-28。本线未启动浏览器、未创建 Chrome profile、未占用 `r47/.chrome-lock`（该锁在 21:23 时由 r47-tour-e1b-hover 持有，本线未触碰）。

| 时间 | 路径 | 动作 | 回收 | 说明 |
|---|---|---|---|---|
| 21:26 | `work/r47/world-next/tmp/`（ref/cand 世界区裁图、pair09/18 对照、`replay-header.bin` 临时拷贝） | 先把要保留的对照图拷到 `shots/`，再 `find tmp -type f -delete`、`rmdir` | ≈34 MB（原 tmp 含 replay-header.bin 等） | 仅删本线自建临时目录；脚本、结果、叠图、对照图全部保留 |
| — | `aoe/playback/game-ui/work/CLEANUP-LOG.md` | 未写 | — | 按任务约定只写本目录日志（未写共享账本） |

常驻保留：`scripts/`（10 个 .py）、`results/`（7 个 .json）、`shots/`（21 张 .png，约 14 MB）、`REPORT.md`、`SUMMARY-TO-LEAD.md`、`cand/README.md`。

未清理项：无（本线无缓存目录、无浏览器数据、无正在使用的中间产物）。
