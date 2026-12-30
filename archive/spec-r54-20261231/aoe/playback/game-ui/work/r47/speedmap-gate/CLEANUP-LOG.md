# r47-speedmap-gate 清理记录

- 每次 headless Chrome 运行使用一次性 profile（`tmp/chrome-*`），各脚本在 finally 中关闭浏览器后删除；最终 `tmp/` 为空（0 字节）。未产生压测帧缓存目录、无 headless 缓存目录残留。
- 共享锁 `work/r47/.chrome-lock` 各探针结束时只在 owner 为自己时移除；本线所有进程已退出（ps 复核无 speedmap-gate / private-server-speedmap 进程）。
- 保留：REPORT.md、SUMMARY-TO-LEAD.md、CLEANUP-LOG.md、cand/（候选）、cand-debug/（诊断插桩副本，436K，不作为候选）、scripts/、results/、logs/、shots/（证据，177 MB）、private-server-speedmap.mjs（私有只读服务器）。
- 未改 public（app.js 仍 c377afee…）、未碰 .git、未启动原版游戏或 Capture Age。
