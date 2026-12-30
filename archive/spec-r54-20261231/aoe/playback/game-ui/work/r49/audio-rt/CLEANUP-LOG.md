# R49-audio-rt 清理记录

## 2026-12-28 23:24–23:29 · r49-audio-rt 收尾清理

- 目录 `work/r49/audio-rt/tmp/`：一次运行（`node scripts/rt_probe_v4.mjs --out r49rt-runtime`）创建的无头 Chrome 用户配置 `tmp/runtime-r49-65183-1798471586823`（profile/cache）由探针 `close()` 在运行结束时删除；收尾复查 `tmp/` 为空目录（0 B），随后移除该空目录。浏览器运行期间未落盘保留任何 profile/cache。
- Chrome 进程：本次运行进程 pid 66407 已退出（`ps` 复核无 `runtime-r49` 相关进程），无本线残留。
- 串行锁 `work/r49/.chrome-lock`：本线 15:26:26.820Z 取得、15:26:53.767Z 释放；当前目录存在且 owner 为 `r49-perf 66750 at 2026-12-28 23:27:03`（其他线持有，非本线遗留，未动）。
- 未创建其他临时文件（无 `/tmp` 本线文件）；未改动 `public/`（运行前 15:24:31Z 与运行后 15:28:00Z 两次快照 10/10 一致，app.js `0710984e…` 424,551 B）；未写 PROJECT-STATUS.md 与 metrics 账本；未碰 `.git`；未启动原版游戏或 Capture Age。
- 保留（证据）：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`scripts/`（rt_probe_v4.mjs、r44rt_lib.mjs、compare.mjs、hashes_before.mjs）、`results/`（r49rt-runtime.json、r49rt-compare.json、r49rt-hashes-before.json、r49rt-hashes-after.json）、`logs/`（r49rt-runtime*.log、chrome-stderr-runtime-r49.log）。
- 估算回收：约 100–200 MB 量级（一次 headless Chrome profile/cache，已随探针 close 删除，无法精确计量）；无需删除的残留，`tmp/` 已移除。
