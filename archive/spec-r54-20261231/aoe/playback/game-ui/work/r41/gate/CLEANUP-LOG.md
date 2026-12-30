# r41-gate-default 清理记录

日期：2026-12-28 05:59（Asia/Shanghai）。目录：`playback/game-ui/work/r41/gate/`。

已删除（均为本次测试产生的临时数据，`tmp/` 现为空目录）：

- `tmp/bench/` — 8 次 bench 的 Chrome 用户数据目录与磁盘缓存（cache-*/profile-*），816,116 KB
- `tmp/chrome/` — 抓图 Chrome profile，45,656 KB
- `tmp/chrome-r30/` — 冒烟/探针/音频冒烟/开关矩阵的 Chrome profile，176,248 KB
- `tmp/snap-default/` — public 全量副本快照，283,416 KB
- `tmp/snap-base/` — 晋升前 0e12652b 全量快照副本，283,368 KB
- `tmp/snap-cand` — 符号链接

合计约 1,604,804 KB ≈ 1.53 GB。清理前 `lsof +D tmp` 无占用，无本目录残留 Chrome/bench 进程。

保留（证据，不是临时文件）：`REPORT.md`、`CLEANUP-LOG.md`、`cand/app.js`（默认 app.js 证据副本，单元测试读）、`scripts/`、`results/`、`logs/`、`shots/`（18 帧抓图、13 张开关图、3 张冒烟/探针图）。

边界：未改动 `public/`、`server.mjs`；未 git 提交；未删除非自己产生的文件。
