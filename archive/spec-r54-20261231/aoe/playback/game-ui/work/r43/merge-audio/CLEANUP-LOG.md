# R43 MERGE-AUDIO CLEANUP-LOG

## 临时目录自检（开工）
- 2026-12-28 11:25 — `work/r43/merge-audio/` 初始不存在，本线新建 scripts/ cand/ logs/ results/ backup/ shots/ tmp/。
- 空闲内存：vm_stat Pages free 146637 × 16KB ≈ 2.3 GB（充足；浏览器门禁串行、一次一个 Chrome，未做保活）。

## 收工清理（2026-12-28 11:32）
- 清理前确认：`lsof +D tmp` 无占用输出；`ps` 中无 merge-audio 的 Chrome / 冒烟 / 抓图 / waitrun 残留进程（run_gates 链 11:30:27 结束，实服冒烟 11:32:13 结束）；实服 54420 为独立 node 进程 pid 51159，未受影响。
- 已删除 `work/r43/merge-audio/tmp/` 全部内容（`du -sm` 口径 915 MB，见 `logs/cleanup-size.txt`）：
  - `tmp/snap-cand/` 277 MB（晋升前 public 全量副本 + 三个候选文件；可由 backup 三文件 + 现 public 其余重建）
  - `tmp/snap-public/` 277 MB（晋升前 public 全量副本；可由 backup 三文件 + 现 public 其余重建）
  - `tmp/chrome/` 54 MB（18 帧抓图两臂的无头 Chrome 用户配置与缓存）
  - `tmp/chrome-r30/` 308 MB（冒烟、音频冒烟、开关矩阵、实服冒烟的 profile 与缓存）
- 合计回收 915 MB。
- 保留：shots/（152 MB，18 帧 cand/base 抓图与冒烟/探针末帧）、results/（4 MB，各门 JSON）、logs/（1 MB）、cand/、backup/、scripts/、cand.patch 与 MERGE.md / PROMOTION.md / SUMMARY-TO-LEAD.md / CLEANUP-LOG.md。未删除任何正式目录或他线文件。
- 相关但不在本目录：无新增 /tmp 文件（实服日志 `/tmp/r40-server-54420.log` 为既有活跃进程日志，保留且未写入）；未 git 提交。
- 已同步登记到 `playback/game-ui/work/CLEANUP-LOG.md`。
