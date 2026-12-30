# R51 gates cleanup log

## 2026-12-29 03:43 · r51-gates 收尾清理

- 目录：`playback/game-ui/work/r51/gates/`。已确认本线无残留 Chrome / 探针进程（最后一项 C1 计分运行 03:40:32 结束、锁已释放），且工作锁 `work/r51/.chrome-lock` 当时不存在。删除以下可重建临时目录（均已用 `du -sk` 核实路径与大小）：
  - `gates/tmp/`（1,277,876 KB）：headless Chrome 用户配置与缓存目录（`chrome` 91,320 KB、`chrome-r30` 226,856 KB、`run29` 13,720 KB、两个 `chrome-profile-2026-12-28T18-15-14-478Z` / `…18-29-15-328Z`）、三份 public 快照副本（`snap`、`snap-cand`、`snap-public`，各约 285,160 KB）；另有两个小测试文件先移入 `scripts/`（`test_server_hp_direct.mjs` → `scripts/check_server_hp_direct.mjs`、`test_transport_hp.mjs` → `scripts/check_transport_hp.mjs`），不随临时目录删除。
  - `gates/snapshot-cand/`（285,160 KB）：C1/探针使用的 public 快照副本（快照哈希已记录在 `results/snapshot-hashes-2ec6dd0a.json` 与 `results/r51-gates-summary.json`，可重建）。
  - `gates/order/tmp/`（13,504 KB）：顺序控制探针的 Chrome 临时目录（其中 `chrome-smoke` 等）。
- 删除合计约 1,576,540 KB（约 1.50 GB）；`gates/` 由 1,904,508 KB 降至 327,972 KB（约 320 MB）。`du -sk` 复核三个目录均已不存在。
- 保留：`REPORT.md`、`SUMMARY-TO-LEAD.md`、本文件、`scripts/`（含 r51 包装器、汇总生成器、取证与对照脚本、`transport.mjs.orig-r49` 备份）、`results/`（全部正式 JSON、三次 C1 尝试的计分与归档）、`logs/`（链日志、各门禁日志、`archive-attempt1/`、`archive-attempt2/`）、`shots/`（run29 16 张、capture 36 张、ctl/flags/terlayer 等探针图、`r51-hpwin-capture-diff-crops.png`、`r51-hd01-diff-zoom.png`）、`shots-2ec6dd0a/`（C3 20 张）、`order/results`、`order/logs`、`order/shots-2ec6dd0a`。
- 未改 `public/`（`app.js` 仍 2ec6dd0a… / 426,255 B；`app.css` 868f40f1…、`index.html` 68584084…、`ui-fonts.js` 10f6f4ed…、`hp-window-drops.json` 518f32e5…、`server.mjs` a235339d… 20465 B 运行前后一致）；未碰 `.git`；未写 PROJECT-STATUS.md 与账本；未启动原版游戏或 Capture Age。
- 共享锁：本线窗口 02:11:03–02:15:29（C1 第 1 次，02:15:14 主动中止并释放）、02:29:15–02:32:32（C3+ORDER+ctl）、03:22:47–03:32:09（C2 七套+capture 与 C1 第 2 次失败）、03:33:48–03:40:32（C1 计分重跑）；每次结束时释放，最后释放 03:40:32。
- 过程中的权限侧注：本会话 `bash` 对 `/Users/yangjunmin/.dsh/dsh-runtimes/...` 路径有只读策略拦截，故图像差分改用 `/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python`（Pillow）执行；仅做差分析，未产生临时缓存文件；`/tmp` 下误拷的一个 app.js 副本已于 03:42:56 删除。
