# r45-tour 清理记录

## 2026-12-28 17:48 CST 收尾清理

- 目录 `playback/game-ui/work/r45/tour/`。删除 `tmp/tour/profile-s1-2026-12-28T09-11-38-353Z/`（无头 Chrome 用户配置，49 MB）与 `tmp/tour/cache-s1-2026-12-28T09-11-38-353Z/`（浏览器缓存，208 MB）；删除前核对绝对路径为 `work/r45/tour/tmp/tour/` 下、`lsof +D` 无占用、无同名 Chrome/Node 残留进程。`du -sk tmp/tour` 262,920 KB（≈257 MB）→ `tmp/tour` 为空目录（0 B）。
- 共享锁 `work/r45/.chrome-lock`：17:11:37 清理了 stale 锁（owner=r45-stats pid 79455 已不存活），本线持有至 17:47:50，wrapper 退出时释放；收尾复核锁目录不存在。
- 残留进程：`w5_full_tour_r45.mjs` / `run_tour_r45.sh` / 本线 profile 的 Chrome 进程均无；`.chrome-lock` 已释放。
- 未清理（保留为证据）：`snapshot/`（public 全量 459 文件只读副本 277 MB，哈希在 `logs/snapshot-hashes.txt` 与 `results/snapshot-manifest.json`）、`results/`（full-tour.json、full-tour-perframe.json、e1a-verdict.json、final-endstate.json、snapshot-manifest.json、journal/）、`logs/`（tour-node.log、tour-progress.log、wrapper*.log、server-seg1.log）、`scripts/`、REPORT.md、SUMMARY-TO-LEAD.md。
- 未改动 `playback/game-ui/public/**`（收尾 `make_snapshot.py --verify` 459 文件 0 problems；app.js 仍 c377afee…），未碰 `.git`，未删工作区既有文件，未启动原版游戏/Capture Age，未用 caffeinate。
