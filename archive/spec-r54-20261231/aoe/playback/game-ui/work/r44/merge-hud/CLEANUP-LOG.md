# R44 MERGE-HUD CLEANUP-LOG

## 临时目录自检（开工）
- 2026-12-28 13:44 — `work/r44/merge-hud/` 初始不存在，本线新建 scripts/ results/ logs/ backup/ tmp/ shots/ cand/；开工前检查 work/r44 下 .chrome-lock 不存在、无 harness Chrome 运行。
- 空闲内存：vm_stat Pages free 约 590 MB（低于默认门槛 1700 MB，经 Lead 批准本轮用 MIN_FREE=200）；浏览器门禁串行、一次一个 Chrome，未做保活。

## 收工清理（2026-12-28 13:56–14:00）
- 清理前确认：`lsof +D tmp` 无占用输出；`ps` 中无 headless Chrome / 冒烟 / 抓图残留；run_gates 链 13:54:30 结束并释放 `.chrome-lock`（实服冒烟 13:59:13 结束并释放）；实服 54420 为独立 node 进程 pid 51159，未受影响。
- 已删除 `work/r44/merge-hud/tmp/` 全部内容（`du -sm` 口径合计约 921 MB，首轮 733 MB + 实服冒烟 188 MB，见 `logs/cleanup-size.txt`）：
  - `tmp/snap-cand/` 277 MB（晋升前 public 全量副本 + 候选 app.js；可由 backup 与现 public 重建）
  - `tmp/snap-public/` 277 MB（晋升前 public 全量副本）
  - `tmp/chrome/` 90 MB、`tmp/chrome-r30/` 90 MB（18 帧抓图两臂 profile 与缓存）+ 实服冒烟后重建的 `tmp/chrome-r30/` 188 MB（无头 Chrome 用户配置与缓存）
  - `tmp/mtest/` 1 MB
- 合计回收约 921 MB；`tmp/` 目录已空并删除。
- 保留：shots/（152 MB，18 帧 cand/base 抓图、开关矩阵 14 张、冒烟末帧）、results/（各门 JSON）、logs/、cand/（1.1 MB，含 20 张盾牌证据副本）、backup/、scripts/、cand.patch 与 MERGE.md / PROMOTION.md / SUMMARY-TO-LEAD.md / CLEANUP-LOG.md。未删除任何正式目录或他线文件。
- 相关但不在本目录：无新增 /tmp 临时文件；未 git 提交；未改 `server.mjs`，未重启 54420。
- 已同步登记到 `playback/game-ui/work/CLEANUP-LOG.md`。
