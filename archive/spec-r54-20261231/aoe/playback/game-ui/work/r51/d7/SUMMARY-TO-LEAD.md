# R51-d7 摘要（致 Lead）

## 结论

D7 在默认 2ec6dd0a 上已实测：**按现有阈值字面口径 FAIL，ratio 0.0，得分 0.0**。9 轮 frame1200 截图 **8/9 逐字节相同**（r1、r2、r3、r5、r6、r7、r8、r9 为 `f87a3761cbb84b61db5f750410425853dcf95b58304c4558c23083292e4f9228`，1920×1080，3,106,930 B），**第 4 轮不同**（`4465c7df0d50d9667e9556062728c75fc01b66dfb1d2468ec5022aaa767181cb`，3,105,877 B）。因此「9/9 逐字节自一致」不成立；且两个哈希都**不等于**旧 golden `6ab53c21…`（3,351,844 B），0/9 相等。9/9 轮 `consoleErrors=[]`、无 fatal、rc 全 0。按 Lead 03:04 裁定，第 4 轮差异是截图时刻落在相邻帧（其 `after.frame=1317`，其余为 1318），非渲染差异；未重跑、未改判定与得分、未改阈值或 golden。

## 关键事实

- 默认确认：`public/app.js` = `2ec6dd0a45c6f46efce2738a34ef2a70442e316843b036cfb33942cfd224449d`，426,255 B；css `868f40f1…`（29,308 B）；index `68584084…`（21,839 B）；ui-fonts `10f6f4ed…`；新增 `hp-window-drops.json` = `518f32e5136aa2baf8345fc2461309c30cb8aa2510c447347975e58dfab64aca`（1,739,994 B）。`snapshot/` 为 public 460 文件只读副本（278 MB，`du -sk` 285,160 KB）；起跑前 `PROVENANCE_OK snapshot=460files`，清单 sha `ab3d920e…`，运行后 public 460 文件清单与快照一致（`results/public-hashes-after.txt`）。
- 同协议：`bench-final.mjs` 从 R50 复制，仅加 `.json` MIME 与 `/hp-window-drops.json` 代理路由及注释（协议代码未改，sha `e7a8fc97…`）；headless=new、--disable-gpu、1920×1080 dpr1、默认 URL（无 query）、`seekFrame(1200)→apReset→cameraReset→waitAssets` 顺序、shot 后取 before/beforeFrameStats、playMs 6000 与 R26/R50 相同。唯一口径差：按 Lead 02:11 批准，内存门槛为 MIN_FREE_MB=300 且 pressure level 1 且 free+inactive≥4000 MB（`logs/threshold-policy.txt`）。
- 每轮结果（JSON `results/r51-d7-r1..9.json`；PNG `shots/r51-d7-r1..9-frame1200.png`）：

| 轮 | shot.sha256 | 字节 | consoleErrors | before.frame / after.frame | gotoFrameMs | 轮耗时 ms | before.heapMB |
|---|---|---|---|---|---|---|---|
| 1 | f87a3761cbb84b61db5f750410425853dcf95b58304c4558c23083292e4f9228 | 3106930 | [] | 1200 / 1318 | 1712 | 21892 | 410.7 |
| 2 | 同 r1 | 3106930 | [] | 1200 / 1318 | 9519 | 21610 | 404.3 |
| 3 | 同 r1 | 3106930 | [] | 1200 / 1318 | 1796 | 21194 | 453.1 |
| 4 | 4465c7df0d50d9667e9556062728c75fc01b66dfb1d2468ec5022aaa767181cb | 3105877 | [] | 1200 / 1317 | 1508 | 21520 | 402.9 |
| 5 | 同 r1 | 3106930 | [] | 1200 / 1318 | 1403 | 29195 | 413.2 |
| 6 | 同 r1 | 3106930 | [] | 1200 / 1318 | 1612 | 20035 | 173.4 |
| 7 | 同 r1 | 3106930 | [] | 1200 / 1318 | 1503 | 19843 | 451.0 |
| 8 | 同 r1 | 3106930 | [] | 1200 / 1318 | 1397 | 19996 | 444.2 |
| 9 | 同 r1 | 3106930 | [] | 1200 / 1318 | 1397 | 19781 | 448.3 |

（每轮 `before.playing=false`、`beforeFrameStats.frame=1200`、`drawables=387`、`entitiesDrawnTotal=239`；fatal 9/9 null，rc 9/9 0；shot sha 与落盘 PNG 现算一致 9/9；loadavg1 起跑 7.68/11.48/10.28/8.88/8.36/7.46/6.78/5.50/5.58。）
- 差异定位（`results/compare-r51-d7.json`）：r1 vs r4 差异 59,034 px（2.8469%），包围盒 (26,0)–(996,475)，maxChannelDiff 83，meanAbsDiffAllPixels 0.2276，SSIM 0.998677；差异集中在左上地形菱形分块（最大连通块 51,705 px，x544–996/y211–475），单位/建筑/HUD 一致。r1 vs r2 identical（0）。r1 vs R50 r1 仅差 924 px（0.0446%，包围盒 894,424–1059,488，SSIM 0.999186）——新默认相对 R50 只在受伤窗口相关小块变化。r1 vs 旧 golden：1,886,178 px（90.96%），SSIM 0.319772（继承自 R50 的镜头/界面差异，非本轮引入）。定位图 3 张在 `results/`。边界：未做逐帧重放复核 1317↔1318 与差异块的逐一对应，原因归因沿用 Lead 裁定与 `after.frame` 读数。
- 时间线：02:36:54 runner 启动等锁（tour 持有），02:55:59 首次拿锁，02:56:29 因快照文件数旧断言（459 对实际 460）中止未跑轮次（已修），02:57:44 再次拿锁，02:58:00 PROVENANCE_OK，02:58:00–03:01:16 九轮串行，`ALL_DONE launch_ok=9 rc_fail=0`，**03:01:16 释放锁**（tour 03:01:20 重新持有）。共享锁 `work/r51/.chrome-lock` 当前不属本线。
- 清理：`d7/tmp/perf` 9 组 profile+cache（18 目录，`du -sk` 1,016,116 KB）已删；`work/CLEANUP-LOG.md` 与 `d7/CLEANUP-LOG.md` 已记。`logs/pmset-before.txt`（144 MB，系统电源日志原始采集，本轮未使用、非本线生成）未删，待 Lead 定夺。
- 脚本/日志：`scripts/{bench-final.mjs,run_d7.sh,summarize_d7.mjs}`（sha `e7a8fc97…` / `fcd03c48…` / `5f55dce1…`，已重算 `results/scripts-sha256.txt`）；`logs/run_d7.log`、`logs/memory.log`、`logs/r51-d7-r1..9.log`、`logs/threshold-policy.txt`。

## 产物路径

`playback/game-ui/work/r51/d7/`：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`results/`（9 份轮次 JSON、`d7-summary.json`、`compare-r51-d7.json`、`snapshot-manifest.txt`、`public-hashes-after.txt`、`scripts-sha256.txt`、3 张定位图）、`shots/`（9 张原图）、`logs/`、`scripts/`、`snapshot/`（460 文件，保留）。

## 需 Lead 知道的决定/事项

1. 本轮按 Lead 03:04 裁定记账：D7 FAIL 0、重复性 8/9、r4 1317 为相邻帧；未另行重跑。
2. 账本 v2.24 中 D7 的措辞请写「8/9 一致，1 轮差异为截图相邻帧」，不要写「9/9 自一致」。
3. 旧 golden `6ab53c21…` 是否重立由 Lead 决定；本轮未改。
