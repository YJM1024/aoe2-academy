# R42 MERGE CLEANUP-LOG

(骨架：收工后补全清理动作与回收量)

## 临时目录自检（开工）
- 2026-12-28 09:07 — 自检 work/r42/merge/（初始为空）；已建 scripts/ cand/ logs/ results/ backup/ tmp/ shots/。
- 空内存：Pages free 33104 × 16KB ≈ 518 MB（偏低，Chrome 串行运行，不并发多实例）。

## 收工清理（2026-12-28 09:53）
- 已清理 `work/r42/merge/tmp/` 全部内容：snap-base / snap-cand / snap-public / public-full-copy（基线/候选快照副本，各约 277 MB，合计 1108 MB）、chrome、chrome-r30（无头浏览器用户配置与缓存，约 990 + 434 MB）、bench（压测产物，482 MB）、mf（合并中间文件，4 MB）。`tmp` 目录已删。合计约 3.0 GB（du -sm 口径 3015 MB）。
- 保留：shots/（606 MB，全部抓图证据）、results/（8 MB，门禁/抓图/性能/实服 JSON 与像素差）、logs/（1 MB）、cand/、backup/、scripts/ 与四份文档。未删除任何正式目录或他线文件。
- 清理前确认：无 harness Chrome、无 bench/capture/smoke 进程运行（ps 计数 0）；实服 54420 为独立 node 进程，不受影响。
- 相关但不在本目录：`/tmp/r40-server-54420.log` 为实服运行日志（活跃进程写入，保留）；无其他本线产生的临时目录。
