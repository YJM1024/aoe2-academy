# R46-a3-anchor 清理记录（2026-12-28）

- 全程只用 headless Chrome（headless=new，1920×1080 dpr1），未启动原版游戏、Capture Age 或 headed Chrome；未使用 caffeinate。
- Chrome 串行互斥：按约定 mkdir 抢 `work/r46/.chrome-lock`，只在自己的捕获进程持有期间占用；每轮捕获在 finally 释放锁（owner pid 校验后 rmdir），收尾确认锁目录不存在。
- 私有只读 HTTP 服务器：每轮独立进程、`--port 0`、只服务既有 public 与数据（未写 public），finally 中 SIGTERM 终止并确认 `exitCode=0`；日志保留在 `logs/private-server-*.log`（共 3 个，24 KB 总量级）。
- 浏览器临时用户配置：每轮捕获在 `work/r46/a3-anchor/tmp/chrome-prof-a3-<epoch>/` 下新建独立 profile，Chrome 关闭后即 `fs.rmSync` 删除并校验目录不存在；最后一轮（19:30 运行）profile 删除前 150,683,789 B（≈144 MB），已删除，`tmp/` 为空；前两轮同样删除（150,671,253 B 与未单独记体积但 `deleted:true, tmp_empty:true`），三轮合计回收约 430 MB 的临时浏览器 profile。
- 捕获脚本另记录：Chrome `exitCode=0 / aliveAfterClose=false`，服务器进程 `exitCode=0`；收尾 `ps` 检查无 HeadlessChrome/捕获进程残留（计数 0）。
- 保留（非临时）：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`scripts/`（capture_r46_a3.mjs / reconcile_r46_a3.mjs / verdict_r46_a3.mjs）、`private-server-r46-a3.mjs`、`server/scene-reader.mjs`、`results/`（capture、verification、pairs、verdict、ssim/ 及 heatmaps）、`shots/`（5 张 1920×1080 新拍）、`crops/`（查看用裁图）、`logs/`（捕获与服务日志）。这些都是报告、脚本、截图与证据，按规则保留。
- 未删除工作区内任何其他文件；未修改 `playback/game-ui/public/` 任何文件（捕获前后 20 个顶层文件哈希逐一相同：app.js c377afee…、index.html 68584084…、app.css 868f40f1… 等）；未碰 `.git`；未写 `PROJECT-STATUS.md` 与 engine-spec/metrics 账本。
- 回收规模：脚本内清理仅本次产生的 3 个 Chrome profile 目录（约 430 MB，`tmp/` 归零）与 .chrome-lock 自持锁；其余无缓存/压测目录产生。
