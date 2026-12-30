
## 2026-12-28 06:10 · r41-hud-residual 收尾清理

- 目录 `work/r41/hud-residual/`，删除本次测试产生：`tmp/chrome/`（89 MB）、`tmp/chrome-r30/`（53 MB）两个 Chrome 用户数据目录；测试用候选快照副本 `snap/`（277 MB，与 `cand/` 逐字节相同、可由 `cp -R cand snap` 重建）；编辑前备份 `tmp/bak-r41/` 与 `tmp/*.before|*.public`（约 1.3 MB）；`tmp/b1-brief.md`、`tmp/b8.md`（会话摘要导出）。`tmp/` 现为空目录。清理前 `lsof +D tmp` 无占用，无残留 Chrome 进程。
- 保留：`cand/`（候选 22 文件）、`scripts/`、`results/`、`shots/`（base/cand 18 帧、probe 截图、参考裁图）、`REPORT.md`。
- 未改动 `public/`（app.js 仍 dc5121da…）、未 git 提交、未启动原版游戏。

## 2026-12-28 06:15 · r41-color-terrain 收尾清理

- 目录 `work/r41/color-terrain/`，删除本轮测试产生的临时文件：`tmp/chrome/`（101 MB）、`tmp/chrome-r30/`（45 MB）两个 Chrome 用户数据目录（连带 `tmp/` 下三个 `prof-*` 临时配置）；与 `cand/` 内容相同、可重建的候选快照副本 `snap/`（277 MB）；编辑前备份 `cand/app.js.r41base`、`cand/colorlight.js.r41base`（约 1.1 MB，与 `public/` 原始文件相同）。删除前确认无进程占用。清理后 `work/r41/color-terrain/` 约 414 MB。
- 保留：`cand/`（候选）、`REPORT.md`、`scripts/`、`results/`、`shots/`（base/cand 18 帧、隔离帧、差异图与裁图）、`logs/`。
- 未改动 `public/`（app.js 仍 dc5121da…），未 git 提交，未启动原版游戏。

## 2026-12-28 06:37 · r41-ledger-v218 收尾清理

- 目录 `work/r41/ledger/`：本轮未创建无头浏览器、抓图或压测临时文件，无需删除；子目录仅 `logs/`（`v218-verify-hashes.log`、`verify-hashes-raw.txt`，为清单核对的原始证据）与空的 `results/`。合计不足 30 KB。
- 保留：`REPORT.md`、`logs/`。新增只在 `playback/engine-spec/metrics/`（v2.18 账本、脚本、审计与核验日志）；未修改 `public/`、未改 v2.17 任何文件、未 git 提交、未启动原版游戏。
