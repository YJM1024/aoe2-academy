
## r39-ctl-ledger 收尾清理（2026-12-27 22:39）

- 删除 `work/r39/ctl-ledger/scripts/__pycache__/`（2 个 .pyc，可重建）；无 Chrome profile、无帧缓存、无其它临时目录（tmp/shots/logs/results/cand/diff 均为空目录，保留结构）。
- 保留：`REPORT.md`、`evidence/`（10 个反汇编/扫描文本）、`scripts/`（9 个静态扫描脚本）。
- `playback/game-ui/public/` 未改动；未提交 git；未删除任何非临时文件。

## r39-merge（r39-gate 晋升轮）收尾清理（2026-12-28 01:52）

- 删除 `work/r39/merge/tmp/` 下全部临时目录：`bench/`（bench.mjs 的三个 60s Chrome profile 与帧缓存，350.7 MB）、`chrome/`（capture 的 profile，54.6 MB）、`chrome-r30/`（冒烟/探针的 profile，460.2 MB）、`snap-base/` 与 `snap-cand/`（capture/agebar 用的 public 与候选三文件快照副本，283.3 MB + 283.4 MB）。合计约 1432.2 MB（1398.6 MiB）；`tmp/` 现为空目录。
- 结束后发现两次 flags 首跑（01:35、01:37，脚本自身字段名错误的运行）遗留了两个无头 Chrome 主进程（PID 69250、75673，指向 `tmp/chrome-r30`），已一并结束；其子进程随之退出，此后无残留。
- 保留：`backup/`（晋升前 public 三文件 + evidence 两文件及哈希）、`snapshots/r38-baseline/`（同 public 三文件）、`cand/`、`diff/`、`snap/`、`scripts/`、`results/`、`logs/`、`shots/`、`PROMOTION.md`、`cand.sha256`。
- 未删除任何非临时文件；`playback/game-ui/public/` 为晋升后的正式版本；未提交 git。

## r39-hpcolor 收尾清理（2026-12-28 02:43）

- 删除 `work/r39/hpcolor/tmp/chrome-r30/`（探针与冒烟的 Chrome profile/缓存）与 `work/r39/hpcolor/tmp/snap-cand/`（public 全量 + 候选 app.js 的可重建快照副本，277 MB）；`tmp/` 现为空目录。
- 保留：`REPORT.md`、`cand/app.js`、`diff/app.js.diff`、`scripts/`（探针、像素量测、冒烟与 harness）、`results/`、`logs/`、`shots/`。
- `playback/game-ui/public/` 未改动；未提交 git；未删除任何非临时文件。
