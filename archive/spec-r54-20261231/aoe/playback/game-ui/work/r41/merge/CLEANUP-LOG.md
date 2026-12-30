# r41-merge 清理记录

## 2026-12-28 06:59 · r41-merge 收尾清理

- 目录 `work/r41/merge/`，删除本次合并门禁与压测产生的临时文件（`tmp/` 全部内容，约 1.5 GB / 1589332 KB）：
  - `tmp/bench/`（433 MB）：4 次 bench 的 Chrome 用户数据/缓存目录（cache-*/profile-*/crash）；
  - `tmp/chrome/`（178 MB）、`tmp/chrome-r30/`（370 MB）：抓图/冒烟/探针/开关矩阵/terlayer 探针的 Chrome profile；
  - `tmp/snap-cand/`（291 MB）、`tmp/snap-public/`（277 MB）：测试用快照副本，可由 `cp -R cand tmp/snap-cand` 与 `cp -R ../../../public tmp/snap-public` 重建；
  - `tmp/recon/`（1.6 MB）：合并重建核验的中间文件 a.js/b.js（可由 public + 两方 diff 重放）；
  - `tmp/*.diff`（ct-app、ct-colorlight、hud-app、hud-index、merged-app、merged-app-fresh）、`tmp/v1.js`、`tmp/v2.js`、`tmp/v3.js`、`tmp/verify-app.js`（约 1.4 MB）：合并过程的中间比对文件与编辑前版本；差异已保留在 `results/merged-*.diff` 与 `cand.patch`。
- 清理前确认：`lsof +D tmp` 无占用；ps 无本目录残留 headless Chrome / bench / capture / 探针 / smoke 进程；只删自己 `merge/tmp/` 内生成的文件。
- 保留：`MERGE.md`、`cand/`（463 文件，含 `assets/terrain/` 5 文件）、`cand.sha256`、`cand.patch`、`scripts/`、`results/`（全部门禁 JSON + 差异 + 汇总）、`logs/`（运行日志 + verify-hashes）、`shots/`（cand/base 18 帧、flags 13 张、terlayer 2 张、probe/smoke 终图、diff-amp 4 张）。
- 注意：`scripts/unit_audio.mjs` 读 `tmp/snap-cand`，清理后如需重跑先重建该快照（内容等于 `cand/`）。其余单元脚本读 `cand/app.js` 不受影响。
- 未改动 `public/`（app.js 仍 dc5121da…、app.css 868f40f1…、index.html cb6193d9…、colorlight.js 705f9bad…）、未改 `server.mjs`（4035fee9…）、未 git 提交、未更新正式哈希清单/资源 manifest、未启动原版游戏。
- 正式资源目录新增：`playback/assets/extracted/terrain/textures/g_ds3.png`、`g_gr5.png`（2026-12-28 06:22:38 由 color-terrain 候选复制，合并任务开始时已在位、哈希与候选一致；非本次清理范围，保留）。
