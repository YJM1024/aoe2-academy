# CLEANUP-LOG · r45-audio-b

## 2026-12-28 18:16 CST 收尾清理

- 目录 `playback/game-ui/work/r45/audio-b/`。
- 删除 `tmp/vgm/`：本次从 vgmstream.org 下载的 macOS CLI 压缩包（2.7 MB）+ 解出的 `vgmstream-cli`（5.7 MB），共约 8.5 MB；删除前已校验 sha256 与 2026-12-22 记录一致、并已用它完成 324 条 WEM 重解码。可复现：脚本头注释给出下载地址，sha256 记在 `results/r45-offline-recheck.json` 的 `inputs.vgmstream_sha256`（`5062848987a89858e9d74c7a37abc13ed45853e2ca3f1034b89a1a9019c81f56`）。
- 删除 `tmp/decode/`（空目录；逐条解码产生的 `*.wem`/`*.wav` 在脚本内每条用毕即删，未留存）。
- 删除 `tmp/ctx.txt`（46 KB，会话恢复用的上下文摘录文本，非证据）。
- `tmp/` 现为空目录；`du -sh` 本线目录 268 KB（仅 results/scripts/3 份 md）。
- 未启动 Chrome，未创建任何 profile 或缓存目录，未占 `work/r45/.chrome-lock`（收尾复核锁目录不存在）。
- 保留：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`scripts/`（recheck_offline.py、recheck_presence.py、recheck_bgm_bed_fit.py、r45lib.mjs、instrument.js（未用）、dump_leaves.py、inspect_v220.py、leaf_history.py）、`results/`（r45-offline-recheck.json、r45-presence-bgm-recheck.json、r45-bgm-bed-fit.json、v220-audio-leaves.txt）。
- 未改动 `playback/game-ui/public/**`（本轮只读）；未碰 `.git`；未删工作区既有文件；未启动原版游戏 / Capture Age。
