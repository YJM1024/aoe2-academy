# R47 highspeed-fix 清理记录

## 2026-12-28 21:58 · 收尾清理

- 全程 headless Chrome，共享锁 `work/r47/.chrome-lock`：每次探针进程退出即释放，收尾复核锁目录不存在、无残留 `probe_*`/`private-server-fastcatch` 进程。
- 每个探针场景自建一次性浏览器配置目录 `tmp/chrome-fc-*`、`tmp/chrome-life-*`、`tmp/chrome-wf-*`，进程退出前关闭 Chrome 并删除，收尾 `tmp/` 为空。
- 删除 `shots/wf-*-static-f*.png` 中未进入结论的逐帧扫描截图 365 张，以及自查用裁剪/放大图 3 张，共 368 个文件，释放约 1131 MB；保留全部 mid 截图、每个场景最优静态帧对照图（`wf-fc-4x-static-f1186`、`wf-fc-8x-static-f1199`、`wf-old-8x-static-f1198`）以及既有探针截图。`shots/` 从 1.3 GB 降到 247 MB（85 个文件）。
- 保留：REPORT.md、SUMMARY-TO-LEAD.md、CLEANUP-LOG.md、cand/、results/、scripts/、logs/、shots/、private-server-fastcatch.mjs、server/。
- 未改 `public/`（复核 app.js 仍 `c377afee…`、index.html 仍 `68584084…`），未碰 `.git`，未写 PROJECT-STATUS.md / 指标账本，未启动原版游戏或 Capture Age。
