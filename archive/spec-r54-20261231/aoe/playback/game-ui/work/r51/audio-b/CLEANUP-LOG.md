# R51-audio-b 清理记录

## 2026-12-29 02:39–02:42 · r51-audio-b 收尾清理

- 目录 `work/r51/audio-b/tmp/`：复制本机 r2168 解码器 `tmp/vgm/vgmstream-cli`（5.74 MB，sha 50628489… 与记录一致）用完已删；`tmp/decode/` 中每次解码产生的 WEM/WAV 由脚本逐条删除（收尾为空）；随后删除空 `tmp/vgm`、`tmp/decode`、`tmp`。无其他临时文件、无 `/tmp` 本线文件。
- 未启动 Chrome、未占用 `work/r51/.chrome-lock`（纯 CPU 复检，运行窗口约 18 s，02:40:47Z–02:41:03Z）。
- 未改动 `playback/game-ui/public/`（460 文件快照前后一致，app.js `2ec6dd0a…` 426,255 B；与 R49 比仅 app.js 变化 + hp-window-drops.json 新增）；未写账本与 `PROJECT-STATUS.md`；未碰 `.git`。
- 保留（证据）：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`scripts/`（recheck_offline.py、recheck_presence.py、recheck_bgm_bed_fit.py、r51baseline.py、run_with_numpy.py）、`results/`（r51-offline-recheck.json、r51-presence-bgm-recheck.json、r51-bgm-bed-fit.json、r51-public-hashes.json + 3 份时间戳快照）、`logs/`（3 份 recheck 日志）。
- 估算回收：约 6 MB（解码器副本，已删）；解码中间 WAV/WEM 已在脚本内逐条删除，无残留。
