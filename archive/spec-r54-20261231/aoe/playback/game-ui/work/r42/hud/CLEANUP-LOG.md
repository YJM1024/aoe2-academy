# r42-hud 清理日志

- 开工自检：work/r42/hud 下仅存在空目录（scripts/ cand/ results/ logs/ shots/），无旧临时文件、无遗留浏览器 profile/缓存。
- 临时目录约定：本线产生的临时浏览器 profile 一律放在 `work/r42/hud/tmp/`，收工前删除并在此登记。

## 2026-12-28 08:38 · r42-hud 收尾清理

- 目录 `work/r42/hud/`，删除整个 `tmp/`（约 96 MB）：`tmp/chrome/prof-1798418133930-is4bh` 45 MB、`tmp/chrome/prof-1798418179114-7xa7o` 45 MB（18 帧抓图两臂的浏览器用户数据/缓存），`tmp/dds/` 7.1 MB（afri.png、afri_crop.png、crop1.png、test.png，贴图裁剪中间产物）；此前抓图后已删 `tmp/chrome-r30`。
- 保留：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`cand/public/`、`scripts/`、`results/`、`logs/`、`shots/`（18 帧候选与基线截图、冒烟截图）。
- 未改动 `public/`（app.js 仍 d5f8f71f…、其余三文件未碰），未 git 提交。
