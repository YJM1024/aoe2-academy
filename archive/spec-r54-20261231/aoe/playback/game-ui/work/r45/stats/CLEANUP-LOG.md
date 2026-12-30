# R45-STATS CLEANUP-LOG

## 2026-12-28 17:32 Asia/Shanghai（收尾）
- 删除自建无头 Chrome 用户配置/缓存目录 5 个：`work/r45/stats/tmp/chrome-prof-kinds-1798449021343`、`chrome-prof-noquery-1798448854469`、`chrome-prof-noquery-1798448993753`、`chrome-prof-stats1-1798448845788`、`chrome-prof-stats1-1798448984978`（合计 726,636 KB ≈ 710 MB；`du -sk tmp` 后归 0，`tmp/` 留空目录）。删除前 `lsof +D tmp` 无占用，`ps -axo` 无这 5 个 profile 的 Chrome 残留（本线三次抓图/探针 Chrome 均 exitCode 0、aliveAfterClose false）。
- 共享锁 `work/r45/.chrome-lock`：本线抓图/探针运行期间持有（17:04–17:10 前后），完成即释放；收尾时锁 owner 为 r45-tour（17:11:37 起，pid 80891），属他线，未触碰。
- 临时私有服务器子进程（private-server-r45-stats.mjs，端口 53036 与探针端口 0）由脚本 finally 结束，`results/capture-both.json` 的 cleanup.server 记录 exitCode 0。
- 保留：`REPORT.md`、CLEANUP-LOG.md、`snapshot/`（20 个静态文件只读副本，277 MB，与 public 字节一致，证据）、`shots/`（11 张 1920×1080 截图，25 MB）、`scripts/`（5 个脚本）、`results/`（capture-both.json、kinds-probe.json、stuif-kinds.json、r45-hint-alpha-recheck.json、diff-vs-r29.json、verdict-r45-stats.json、4 张裁切对照图、ssim/ 5 份官方结果 + heatmaps/ 10 张、public-sha256.txt、snapshot-sha256.txt、server-adaptation.md）、`logs/`（3 份私有服务器日志 + 5 份 SSIM 日志）、`private-server-r45-stats.mjs`、`server/scene-reader.mjs`。
- 未改 `public/`（收尾复核：app.js c377afee…、index.html 68584084…、app.css 868f40f1…、colorcompose.js 3f190494…、colorlight.js 8a22c920…，与快照逐字节相同），未 git 提交，未启动原版游戏/Capture Age，未用 caffeinate。
