# R51-audio-rt 清理记录

## 2026-12-29 02:33–02:35 · r51-audio-rt 收尾清理

- 目录 `work/r51/audio-rt/tmp/`：一次运行（`node scripts/rt_probe_v4.mjs --out r51rt-runtime`，pid 42193）创建的无头 Chrome 用户配置 `tmp/runtime-r51-42193-1798482754601`（profile/cache）由探针 `close()` 在运行结束时删除（`report.preflight.profileDeleted` 字段在本次 JSON 中因 close 时点顺序未回写，但收尾实测 `tmp/` 为空目录，随后移除该空目录）；浏览器运行期间未落盘保留任何 profile/cache。
- Chrome 进程：本次运行 pid 54376 已退出（`pgrep` 复核无 `runtime-r51` 相关进程），无本线残留。
- 私有快照服务器（`scripts/server_snapshot.mjs`，node 子进程）：由探针 finally 关闭；复核 `pgrep -fl server_snapshot` 无残留。
- 串行锁 `work/r51/.chrome-lock`：本线 attempt 1–221 busy，第 222 次 2026-12-28T18:32:34.287Z 取得，18:33:01.508Z 释放（持锁 27.2 s）；当前 owner=`r51-tour` pid 51904（18:33:16Z 取得，别线持有，非本线遗留，未动）。
- 未创建其他临时文件（无本线 `/tmp` 文件）；未改动 `public/`（起止 11 文件哈希全等；收尾整树 460 文件比对全等）；未写 PROJECT-STATUS.md 与 metrics 账本；未碰 `.git`；未启动原版游戏或 Capture Age。
- 保留（证据）：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`scripts/`（rt_probe_v4.mjs、r51lib.mjs、compare.mjs、hashes_before.mjs、server_snapshot.mjs）、`results/`（r51rt-runtime.json、r51rt-compare.json、r51rt-provenance-check.json、r51rt-hashes-before/after.json、r51rt-snapshot-tree-integrity.json）、`logs/`（r51rt-runtime.log、run-wrapper.log、chrome-stderr-runtime-r51.log、run.pid）、`snapshot/`（public 只读副本 460 文件 / 278 MB，留作字节归属证据，未删）。
- 估算回收：约 100–200 MB 量级（一次 headless Chrome profile/cache，已随探针 close 删除，无法精确计量）；无需删除的残留，`tmp/` 已移除。
