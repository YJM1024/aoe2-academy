# CLEANUP-LOG · r49-audio-b

## 2026-12-29 00:47 CST 收尾清理

- 目录 `playback/game-ui/work/r49/audio-b/`。
- 删除 `tmp/vgm/vgmstream-cli`（5,740,512 B）：本次从本地留存 `/private/tmp/r30-music/vgmstream-cli` 复制的 r2168 解码器（复制前 sha256 核对为 `5062848987a89858e9d74c7a37abc13ed45853e2ca3f1034b89a1a9019c81f56`，与 R45 / 2026-12-22 记录一致），已用它完成 324 条 WEM 重解码；随后删除空 `tmp/vgm`、空 `tmp/decode`、空 `tmp`。`tmp` 合计 5,608 KB → 0，已移除空目录。原 `/private/tmp/r30-music/` 为他人既有文件，未动。
- 未启动 Chrome，未创建 profile / 缓存目录，未占 `work/r49/.chrome-lock`；未删除任何既有文件。
- 保留：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`scripts/`（recheck_offline.py、recheck_presence.py、recheck_bgm_bed_fit.py、r49baseline.py）、`results/`（r49-offline-recheck.json、r49-presence-bgm-recheck.json、r49-bgm-bed-fit.json、r49-public-hashes.json 及两份当次快照）、`logs/`（3 份运行日志）。本线目录 `du -sh` 464 KB。
- 未改动 `playback/game-ui/public/**`（本轮只读，459 文件快照前后一致，app.js 仍 0710984e… 424,551 B）；未写账本 / `PROJECT-STATUS.md`；未碰 `.git`；未启动原版游戏 / Capture Age。
