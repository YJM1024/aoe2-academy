# r42-gate 清理记录

## 开工自检（2026-12-28 07:34–07:36）

- 工作目录：`playback/game-ui/work/r42/gate/`（scripts/ results/ logs/ shots/ tmp/ 均在本次开工时新建，除 tmp/ 外均为空）。
- 开工时本目录无旧临时文件；`work/r42/` 下仅见本轮各方向的空目录与 `ROUND-PLAN.md`。
- 未删任何文件；未改 `public/`。
- 起始空闲内存：约 2.3 GB（Pages free 152467 × 16 KB；memory_pressure 报告系统可用约 65%）。

## 收尾清理（2026-12-28 08:24–08:25）

- 清理前：`lsof +D tmp` 无占用；`ps` 无本目录残留 Chrome/bench/探针进程。
- 已删除（均为本次测试产生的临时数据，先核对绝对路径 `…/work/r42/gate/tmp` 后删除，`tmp/` 现为空目录）：
  - `tmp/bench/` — 8 次 bench 的 Chrome 用户数据目录与磁盘缓存，884,064 KB
  - `tmp/chrome/` — 抓图 Chrome profile，46,704 KB
  - `tmp/chrome-r30/` — 冒烟/探针/音频冒烟/开关矩阵/人脸/terlayer 的 Chrome profile，122,304 KB
  - `tmp/snap-base/` — R41 晋升前默认 dc5121da 全量快照副本，283,416 KB
  - `tmp/snap-default/` — public 全量副本快照，283,424 KB
  - `tmp/snap-cand` — 指向 snap-default 的符号链接（0 KB）
  - `logs/_b1_orig.txt` — 会话上下文临时解压文本（13,730 B，非证据）
- 合计约 1,622,312 KB ≈ 1.55 GB。清理后本目录 118,036 KB（其中 shots 112,008 KB）。
- 保留（证据，不是临时文件）：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`cand/app.js`（默认 app.js 证据副本，单元测试读）、`scripts/`、`results/`、`logs/`、`shots/`（18 帧抓图 52,952 KB、开关图 41,484 KB、冒烟/探针 3 张、terlayer 6,140 KB、probe 2,592 KB）。
- 边界：未改动 `public/`（收尾复核 app.js d5f8f71f、colorlight.js 8a22c920、index.html ecaba693、app.css 868f40f1，mtime 06:18/06:18/06:18/05:12 未变）；未 git 提交；未删除非本次产生的文件。

