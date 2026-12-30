# R44 RUN29 CLEANUP-LOG

## 开工自检
- 2026-12-28 12:04 — `work/r44/run29/` 依次建立 scripts/ results/ logs/ shots/ tmp/ snapshot-cand/。本线只读 `public/`，不删工作区文件，不提交 git。
- 内存门：起 Chrome 前按 Lead 批准用 RUN29_MIN_FREE=200（原 1700）；实测启动前可用 2156 MB、memory_pressure 58%。未用 caffeinate。Chrome 串行占用 `work/r44/.chrome-lock`，每次运行前 `mkdir` 抢占、结束后 `rmdir`。

## 收工清理（2026-12-28 12:45 CST）
- 清理前确认：`lsof +D tmp/run29` 无占用输出；`ps` 无 run29 的 Chrome / 门禁残留进程；互斥锁 `.chrome-lock` 已释放（本线四次运行均正常收尾：attempt4 结束 04:44:41Z，Chrome 退出码 0，server 已退出，cleanup.remainingRun29Chrome=0）。
- 已删除 `work/r44/run29/tmp/run29/` 全部内容（`du -sm` 口径 73 MB）：
  - `run29-profile-<4 个时间戳>` 无头 Chrome 用户配置（约 24 MB）
  - `run29-cache-<4 个时间戳>` 无头 Chrome 磁盘缓存（约 49 MB）
  - 删除后 `tmp/` 空目录一并 `rmdir`。
- 保留：results/（正式 JSON 133 KB）、logs/（attempt1–4 运行日志 + server 日志）、scripts/（run29_mac.mjs、music_block_r44.txt、transport.mjs）、shots/run29/（16 张抓图，41 MB）、snapshot-cand/（484 KB，与 public/ 四文件哈希一致）、REPORT.md、SUMMARY-TO-LEAD.md、CLEANUP-LOG.md。
- 未改动 `public/`（app.js 仍 494cd0d5…），未 git 提交，未启动原版游戏。
- 已同步登记到 `playback/game-ui/work/CLEANUP-LOG.md`。

## 终版默认复跑（c377afee）收工清理（2026-12-28 14:07 CST）
- 本轮启动前 `mkdir work/r44/.chrome-lock` 抢占成功（未被占用），运行约 3 分 24 秒（06:03:19–06:06:43Z），退出后立即释放锁。
- 清理前：`lsof +D tmp/run29` 无占用；`ps` 无 run29 profile 残留进程；Chrome 退出码 0；结果 JSON cleanup 显示 remainingRun29Chrome=0、serverExited=true。
- 已删除 `work/r44/run29/tmp/run29/`（20 MB，1 对 `run29-profile-2026-12-28T06-03-19-603Z`/`run29-cache-…`），`tmp/` 空目录一并 `rmdir`。
- 保留：`results/run29-hud-verify-prod-r24-c377afee.json`（160 KB；首轮 `…prod-r24.json` 未覆盖）、`logs/run29-run-r44-c377afee.log`、`logs/run29-server-prod-r24-c377afee.log`、`shots/run29-c377afee/`（16 张 42 MB）、`snapshot-cand-c377afee/`。
- 14:06:58Z 他线 r44-c3（attempt 5，pid 36811）重新占了 `work/r44/.chrome-lock`，本线收尾未动。
- 未改 `public/`（app.js 仍 c377afee…），未 git 提交。已同步登记 `work/CLEANUP-LOG.md`。
