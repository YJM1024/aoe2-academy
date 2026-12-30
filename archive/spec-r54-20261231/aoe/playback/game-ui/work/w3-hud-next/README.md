# w3-hud-next — 小地图四角原生图标 opt-in 候选（R12 之后，2026-12-22）

- 正式报告：`playback/engine-spec/W3-HUD-NEXT-2026-12-22.md`
- 候选：`?hudnext=minimap`（别名 `all`/`on`/`1`）→ 3 个原生 `Minimap*` 素材；左下地球无素材保持空槽。
- 结果（18 帧隔离实拍）：HUD 并集 luma SSIM `0.4966 → 0.5009`（+0.0043）；minimap ROI `+0.0335`；world_roi 0 变化；默认/未知参数 18/18 帧逐字节不变。
- 被弃：`?hudnext=controls`（文案+战雾勾，原型构建）目标 ROI SSIM −0.0003、并集 −0.000023 → 已从最终 patch 移除；最终构建上该 token 18/18 帧逐字节等于 base。
- 产物：`patches/w3-hud-next-minimap.patch`（+30 行，仅 app.js）、`patches/apply-w3-hud-next.sh`（check/apply/rollback；已测，未对生产执行）、`results/hudnext-metrics.json`、`results/compare-minimap-09.png`、`results/compare-minimap-corners-09.png`、`results/rollback-verify.json`。
- 隔离服务：`http://127.0.0.1:54512/`（`copy/`，pid 见 `server.pid`；`scripts/start_isolated_server.sh`）。生产 54420 未触碰、未重启。
