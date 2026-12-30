# R51 画面读数重测 · 清理记录

日期：2026-12-29 02:25（Asia/Shanghai）。目录：`playback/game-ui/work/r51/visual/`。

| 项目 | 大小（KB） | 处理 | 说明 |
|---|---:|---|---|
| `tmp/chrome`（headless 用户配置，`prof-1798481730962-aqrgn`） | 45,656 | 删除 | 18 帧 A1/A6/A7 抓拍（capture_merge.mjs）一次性 profile；进程退出后删除 |
| `tmp/chrome-prof-kinds-1798481787289` | 144,692 | 删除 | A5 字形探针一次性 profile；脚本无自动自清，本轮手工删除 |
| `tmp/chrome-prof-stats1-1798481778385` | 145,124 | 删除 | A4/A5 统计页抓拍一次性 profile；脚本无自动自清，本轮手工删除 |
| `tmp/`（空目录） | — | 保留空目录 | 上述三项清完后为空；A3 抓拍将复用此目录（其自身 profile 由脚本自删） |
| 合计 | 335,472 | | 约 328 MB |

- 以上三项在 02:25:06 删除，删前核对路径均在 `/work/r51/visual/tmp/` 下，且为无头 Chrome 一次性用户配置；`logs/cleanup-sizes.txt` 记录删前 `du -sk` 原始值。
- A3 抓拍（capture_r49_a3.mjs）一次性 profile `tmp/chrome-prof-a3-*` 由脚本自己删除（记录在 `results/capture-r51-a3.json` cleanup.profile），收尾时复核 `tmp/` 是否为空。
- 临时视觉裁剪目录 `/tmp/r51vis-crop`（亚像素差异定位用，非证据）已删除。
- 保留：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`snapshot/`（278 MB 冻结快照）、`shots/`、`results/`、`scripts/`、`logs/`。
- 未删除任何报告、脚本、截图、证据与快照。共享锁 `work/r51/.chrome-lock` 由 `scripts/with_lock.sh` 管理，每段结束即释放，本线不再持有。
- 公开目录 `playback/game-ui/public/` 未改动：`app.js` 仍为 `2ec6dd0a…`（426,255 B），`hp-window-drops.json` `518f32e5…`（1,739,994 B），`server.mjs` 为 Lead 02:12 修复后的 `a235339d…`（20,465 B）。未碰 `.git`，未写指标账本与 `PROJECT-STATUS.md`。
- 首轮 allvis 中 a3 失败的日志（`logs/a3-capture.err`）保留作失败证据，不属临时浏览器缓存。
