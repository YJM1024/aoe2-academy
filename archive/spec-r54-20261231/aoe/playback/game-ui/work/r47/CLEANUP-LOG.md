
## 2026-12-28 21:20 · r47-speedmap-gate 收尾清理

- 目录 `work/r47/speedmap-gate/`，headless 探针的一次性 Chrome 用户配置目录按次删除（`tmp/chrome-*`，含正式采集、1× 到达回归、高速度诊断、混合对照、插桩诊断各次），`tmp/` 已归零；共享锁 `work/r47/.chrome-lock` 本线每次运行后均释放（当前占用者为 r47-aa-alpha，非本线）。明细见 `work/r47/speedmap-gate/CLEANUP-LOG.md`。
- 保留：REPORT.md、SUMMARY-TO-LEAD.md、CLEANUP-LOG.md、cand/、cand-debug/（诊断插桩副本）、scripts/、results/、logs/、shots/。未改 public（app.js 仍 c377afee…）、未碰 .git、未启动原版游戏/Capture Age。

## 2026-12-28 21:49 · r47-tour-e1b 收尾清理

- 目录 `work/r47/tour/`，删除本线一次性 headless Chrome 用户配置与缓存目录（`tmp/tour/profile-2026-12-28T12-45-54-407Z` 48 MB、`cache-2026-12-28T12-45-54-407Z` 206 MB）、自查裁剪/缩放图（`tmp/tour/{crops,view,pngtest}`）与三张差异标注图，合计约 270 MB，`tmp/` 归零并移除；共享锁 `work/r47/.chrome-lock` 本线运行后均已释放（核对时占用者为 r47-audio-mixrules）。明细见 `work/r47/tour/CLEANUP-LOG.md`。
- 保留：REPORT.md、SUMMARY-TO-LEAD.md、CLEANUP-LOG.md、scripts/、results/（fullplay.json、samples.jsonl、transitions.json、cam-trace.json、seek-extra.json、hover-check.json、shot-compare.json、e1b-summary.json、shots/ 60 张）、logs/、snapshot/（459 文件只读证据）。未改 public（app.js 仍 c377afee…）、未碰 .git、未改账本与阈值、未启动原版游戏或 Capture Age。

## 2026-12-28 22:24 · r47-fog-weakness 收尾清理

- 目录 `work/r47/fog-weakness/`，删除本线自建的一次性调试/旧版脚本 2 个（`scripts/_dbg.py`、`scripts/scan_14c.py.bak`，约 2 KB）；未生成浏览器 profile/缓存/临时图片，无 tmp 目录；共享锁 `.chrome-lock` 本线未使用。保留 REPORT.md、SUMMARY-TO-LEAD.md、CLEANUP-LOG.md、results/findings.json、scripts/、logs/；`public/` 未改（app.js c377afee），`.git` 未碰。明细见 `work/r47/fog-weakness/CLEANUP-LOG.md`。
