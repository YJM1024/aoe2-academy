# r44-gate-final 清理记录

## 开工自检（2026-12-28 14:06–14:20）

- 工作目录：`playback/game-ui/work/r44/gate-final/`（新建 scripts/ results/ logs/ shots/ cand/ tmp/）。
- 开工时本目录为空；未删任何旧文件；未改 `public/`。
- 共享锁：`work/r44/.chrome-lock`，跑门禁前 `mkdir` 抢占，失败每 30 秒重试；释放由 `scripts/run_gates.sh` 的 trap 做。
- 可用内存门槛：200 MB（Lead 已批准偏离 1700），每个结果 JSON 的 `minFree` 字段记录 200；未用 caffeinate。

## 门禁期间的临时产物

- `tmp/snap-cand/`、`tmp/snap-public/`、`tmp/snap-base-r43audio/`：public 现行与晋升前默认的全量快照副本，供门禁与抓图两臂使用。
- `tmp/chrome/`：18 帧抓图的 Chrome 用户配置与缓存。
- `tmp/chrome-r30/`：冒烟、交互探针、音频冒烟、开关矩阵、人脸、地形图层、规则机检、专项检查等各次 Chrome 运行的用户配置与缓存。

## 收尾清理（2026-12-28 14:57）

- 清理前核对：`lsof +D tmp` 无占用；`ps` 无本目录残留 Chrome/探针/门禁进程；`work/r44/.chrome-lock` 不存在。
- 已删除（先 `realpath` 核对绝对路径均在 `…/work/r44/gate-final/tmp/` 下；`du -sk` 明细见 `logs/cleanup-size.txt`）：

| 目录 | 大小（KB） |
|---|---|
| tmp/chrome | 91,312 |
| tmp/chrome-r30 | 369,784 |
| tmp/snap-base-r43audio | 283,452 |
| tmp/snap-cand | 283,452 |
| tmp/snap-public | 283,452 |
| **合计** | **1,311,452 ≈ 1.25 GB** |

- 清理后 `tmp/` 为空目录。删除的均为可由 `public/`、r44 merge-hud 备份与 r43 备份重建的副本和 Chrome 缓存，不是证据；快照哈希已记入 `results/snapshot-provenance.json`、`results/patch-r44-gate-final.json`。
- 保留：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`results/`（21 个结果 JSON + gate-summary.json）、`logs/`（门禁日志、哈希校验、cleanup-size.txt）、`shots/`（18 帧 cand/base 对照、开关图、探针图）、`scripts/`、`cand/app.js`（当前默认 app.js 证据副本）。
- 收尾复核：`public/app.js` c377afee、`index.html` 68584084、`app.css` 868f40f1、`colorlight.js` 8a22c920，与开工一致；54420 实服返回同字节；未 git 提交，未启动原版游戏。

## r2 收口清理（2026-12-28 15:28）

- 清理前核对：`realpath` 确认目标均在 `…/work/r44/gate-final/tmp/` 下；`work/r44/.chrome-lock` 已释放（owner=r44-gate-final 67077）；`ps` 无本线残留 Chrome/探针/门禁进程。
- 已删除：`tmp/snap-cand`（从 `public/` 重新 `cp -cR` 的 23 文件副本，app.js c377afee，仅用于 r2 重跑）、`tmp/chrome-r30`（本次两次运行的 Chrome 用户配置与缓存，49 MB）、空目录 `tmp/`。
- 保留：`results/r44-gate-final-rules-r2.json`、`results/r44-gate-final-checks31-r2.json`、更新后的 `results/gate-summary.json`、`logs/r44-gate-final-rules-r2.log`、`logs/r44-gate-final-checks31-r2.log`，以及 r1 全部结果与日志。
- 收尾复核：`public/app.js` c377afee、`index.html` 68584084、`app.css` 868f40f1、`colorlight.js` 8a22c920 与开工一致；`cand/app.js` 未改；未提交 .git。
