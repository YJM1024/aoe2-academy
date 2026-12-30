# R51-d7：新默认 2ec6dd0a frame1200 确定性回归（N=9）实测报告

日期：2026-12-29（02:58:00–03:01:16 正式 9 轮，Asia/Shanghai）。工作目录：`playback/game-ui/work/r51/d7/`。
账本 v2.24 叶 D7 / 门 G12「默认路径确定性回归（9/9 frame1200 golden 6ab53c21… + 0 console error）」，权重 2，本轮开始时 NOT_RUN 0。
本轮未改 `public/`、未写 `PROJECT-STATUS.md` 与指标账本、未碰 `.git`、未启动原版游戏或 Capture Age、未删既有文件、未装依赖。

## 1. 结论

**D7 按现有阈值的字面口径实测 FAIL，ratio 0，得分 0。** 依据有三层：

1. 当前默认 2ec6dd0a 的 9 轮 frame1200 截图中，**8 轮（r1、r2、r3、r5、r6、r7、r8、r9）逐字节相同**，sha256 `f87a3761cbb84b61db5f750410425853dcf95b58304c4558c23083292e4f9228`（1920×1080，3,106,930 B）；**第 4 轮不同**，sha256 `4465c7df0d50d9667e9556062728c75fc01b66dfb1d2468ec5022aaa767181cb`（3,105,877 B）。因此「9/9 逐字节自一致」**不成立**，重复性为 8/9。
2. 该哈希 **不等于** 旧 golden `6ab53c212269b1866b5a36f12c1c4f4efbb0e00a8b789c60ff956e5c89ec4cd4`（3,351,844 B），0/9 相等。
3. 9/9 轮 `consoleErrors=[]`、无 fatal；但按「不改 golden、不改阈值」判 FAIL 0。

关于第 4 轮的差异，Lead 03:04 已裁定其原因是「截图时刻落在相邻帧」：第 4 轮 `after.frame=1317`，其余各轮 `after.frame=1318`（截图后播放 6000 ms 的结束帧），Liveness 帧推进 117 对 118；两个哈希的像素差异也集中在画面左上地形的菱形分块（见 §5）。该裁定的具体帧归属本轮未另行用逐帧重放复核（无从 1200 到 1317/1318 的中间采样），本文只如实记录读数与差异定位，不改变判定与得分。

本轮为当前默认 2ec6dd0a 在「同协议 R26 口径」下新测得的基准如下（事实记录，不改判定）：

| 项 | 值 |
|---|---|
| app.js | `2ec6dd0a45c6f46efce2738a34ef2a70442e316843b036cfb33942cfd224449d`，426,255 B |
| app.css | `868f40f1c0d7f4b9e770a0aa8fe4a923e070c1b0158c9c5c3eeea0ac5b3074a3`，29,308 B |
| index.html | `68584084ddc37b849bf687b752cf121672d6ed5a2c32d94fc95c3258e9dd245a`，21,839 B |
| ui-fonts.js | `10f6f4ed3a24eed1c3977e101ae305bb2d841464002f1587bb6a781646f13d2b`，14,378 B |
| hp-window-drops.json | `518f32e5136aa2baf8345fc2461309c30cb8aa2510c447347975e58dfab64aca`，1,739,994 B（新增文件，R50 无） |
| 本轮 N | 9（每轮全新 headless Chrome、全新 upstream server 与代理端口、全新 profile/cache） |
| 轮次哈希一致 | 8/9 同一 sha256 `f87a3761…`（3,106,930 B）；r4 为 `4465c7df…`（3,105,877 B） |
| 轮次 consoleErrors | 9/9 `[]`；fatal 9/9 null |
| 与旧 golden 对比 | 0/9 相等（哈希不同、字节数不同 3,106,930 / 3,105,877 vs 3,351,844） |
| 字面判定 | FAIL，ratio 0.0，得分 0.0；重复性 8/9 |

## 2. 同协议核对（与 R50 及 R26 `bench-final.mjs` 的差异）

- `scripts/bench-final.mjs` 从 R50 版本复制，只改了三处（diff 以现有 R50 文件为准）：头部注释；MIME 表增加 `.json: application/json; charset=utf-8`；代理覆盖增加一条 `u.pathname === '/hp-window-drops.json' ? path.join(SNAP, 'hp-window-drops.json')`（新默认 2ec6dd0a 会请求该文件）。**协议代码（导航顺序、等待时长、CDP 参数、seekFrame/apReset/cameraReset、截图参数）一行未改**，sha256 `e7a8fc97dfa06596723a3b3606e278679ba840d84f5fd89db25b2c07d7ac2c7b`。
- 启动参数与 R26 相同：`--headless=new`、`--disable-gpu`、`--hide-scrollbars`、`--mute-audio`、`--window-size=1920,1080`、`--force-device-scale-factor=1`、`--remote-debugging-port=0`、独立 `--user-data-dir`/`--disk-cache-dir`，另经 CDP `Emulation.setDeviceMetricsOverride(1920,1080,1,false)`；不传 `--gpu`（即 disableGpu=true）；`chromeHeadless:true`。
- 服务链同 R50/R26：每轮 `node server.mjs --port 0`（只读数据）+ 进程内静态代理；代理覆盖 `/`、`/index.html`、`/app.js`、`/app.css`、`/ui-fonts.js` 五条路由到 d7 快照（本轮另加 `/hp-window-drops.json`），其余走 upstream（当前 public 只读）。运行前后 460 文件清单与快照一致（§3），等价于全部走快照。
- URL 与顺序同 R26：`--query` 不传（默认 URL，无任何查询参数）；`waitFor ready` → sleep 700 → `waitAssets` → sleep 250 → `seekFrame(1200)` → sleep 120 → `apReset` → sleep 300 → `cameraReset` → sleep 300 → `waitAssets` → sleep 350 → sleep 300 → `Page.captureScreenshot(format=png, fromSurface=true, captureBeyondViewport=false)`。之后再取 `before` 状态、`beforeFrameStats`、`fonts`，然后照旧播放 6000 ms（只用于性能/插值读数，不影响此前已抓的截图）。
- 其余参数：`--frame 1200 --playMs 6000 --traceId 2959`。
- 与 R50 的唯一口径差：内存门槛。按 Lead 02:11 批准，`run_d7.sh` 门槛改为 MIN_FREE_MB=300 且 `kern.memorystatus_vm_pressure_level==1` 且 (free+inactive)≥4000 MB、每 5 s 轮询；轮次/协议/bench 不变。该门槛变动只影响起跑时机，不影响截图内容。阈值记录在 `logs/threshold-policy.txt`。

## 3. 快照与 public 一致性

- `snapshot/`：起跑前从 `playback/game-ui/public/` 整树复制（rsync -a --delete 到新建空目录），**460 文件**，278 MB（`du -sk` 285,160 KB，含 `hp-window-drops.json` 新增），只读使用。
- `results/snapshot-manifest.txt`：460 行 `sha256␠␠相对路径`（LC_ALL=C 排序），文件 sha256 `ab3d920e92653b495a2cca14b06feff3de06c2a1c9656547c2df9b97f81c4c04`（与 `logs/run_d7.log` 的 PROVENANCE_OK 行一致）。
- 起跑前 `run_d7.sh` 的 `check_snap` 校验 5 个被代理覆盖文件哈希（app.js 2ec6dd0a、hp-window-drops 518f32e5、app.css 868f40f1、index 68584084、ui-fonts 10f6f4ed）+ 460 文件清单 + 清单 460 行 + 清单等于归档 manifest，输出 `PROVENANCE_OK snapshot=460files`。
- 运行后再次核对 public 460 文件清单与快照清单一致（`results/public-hashes-after.txt` 460 行，与 manifest 同）。
- profile/cache 未写 public（临时目录在 d7/tmp/perf，已清）。

## 4. 逐轮结果

报告 JSON：`results/r51-d7-r{1..9}.json`；截图：`shots/r51-d7-r{1..9}-frame1200.png`。机器可读汇总：`results/d7-summary.json`（逐轮 sha/字节/consoleErrors/frame/耗时/内存，与 golden、R50 逐轮比对）。

| 轮 | sha256 | 字节 | consoleErrors | before.frame / after.frame | gotoFrameMs | 轮耗时 ms | before.heapMB |
|---|---|---|---|---|---|---|---|
| 1 | f87a3761cbb84b61db5f750410425853dcf95b58304c4558c23083292e4f9228 | 3106930 | [] | 1200 / 1318 | 1712 | 21892 | 410.7 |
| 2 | 同 r1 | 3106930 | [] | 1200 / 1318 | 9519 | 21610 | 404.3 |
| 3 | 同 r1 | 3106930 | [] | 1200 / 1318 | 1796 | 21194 | 453.1 |
| 4 | 4465c7df0d50d9667e9556062728c75fc01b66dfb1d2468ec5022aaa767181cb | 3105877 | [] | 1200 / 1317 | 1508 | 21520 | 402.9 |
| 5 | 同 r1 | 3106930 | [] | 1200 / 1318 | 1403 | 29195 | 413.2 |
| 6 | 同 r1 | 3106930 | [] | 1200 / 1318 | 1612 | 20035 | 173.4 |
| 7 | 同 r1 | 3106930 | [] | 1200 / 1318 | 1503 | 19843 | 451 |
| 8 | 同 r1 | 3106930 | [] | 1200 / 1318 | 1397 | 19996 | 444.2 |
| 9 | 同 r1 | 3106930 | [] | 1200 / 1318 | 1397 | 19781 | 448.3 |

（`after.frame` 即 `liveness.frameAfter`；每轮 `before.playing=false`、`before.frame=1200`、`beforeFrameStats.frame=1200`、`beforeDataFrame=1200`。）

- 每轮 `shot.sha256` 与落盘 PNG 现算 sha256、字节数一致（9/9）；`shot.width/height=1920/1080`。
- 每轮 `consoleErrors` 均为 `[]`，`fatal` 均为 null；进程 rc 全 0（`logs/run_d7.log`，`ALL_DONE launch_ok=9 rc_fail=0`）。
- 每轮 `beforeFrameStats` 一致：`drawables=387`、`entitiesDrawnTotal=239`、`apDrawables=237`、`frameActiveRows=559`、`visibleActiveRows=121`、`decay*` 全 0（decayLiteEnabled=false）；`before.renders` 15–19 为宿主时序统计，非内容差异。
- 时长与内存事实：单轮总耗时（报告 generated_at→finishedAt）19.8–29.2 s；gotoFrame 1397–9519 ms（r2 遇上加载慢，9.5 s，但最终截图仍与多数一致）；`before.heapMB` 173.4（r6 低点）–453.1 MB；9 轮起跑 loadavg1 依次 7.68/11.48/10.28/8.88/8.36/7.46/6.78/5.50/5.58（r2 最高 loadavg 但哈希相同）。内存门槛均满足（每轮起跑 free ≥ 300 MB 且 pressure level 1 且 free+inactive≥4000 MB）。
- **第 4 轮与其余轮的报告差异**（除端口/标签/时间戳/计时类字段外）：`shot.sha256/bytes`；`after.frame` 1317 对 1318、`liveness.frameAdvance` 117 对 118；`before.renders` 17 对 18、`before.liteDrawCalls` 244 对 274；`interp.traceN` 65 对 67；`raf.activeFrames` 51 对 55。这些是截图后 6 s 播放窗口内的宿主时序差异。

## 5. 第 4 轮差异的像素定位（不改判定）

`results/compare-r51-d7.json`（`r49/gates/scripts/compare_png.mjs` 的 decode+compare，只读复用）：

- r1 vs r4：`identical:false`；差异像素 59,034 / 2,073,600（2.8469%）；差异包围盒 (26,0)–(996,475)；maxChannelDiff 83；meanAbsDiffAllPixels 0.2276；meanAbsDiffDiffPixels 7.99；gray SSIM 0.998677。差异集中在左上地形区的若干菱形分块（最大连通块 51,705 px，x544–996 / y211–475，另有 (231..464, 57..163) 的小块与 (57..76, 82..102) 等），其余画面（单位、建筑、HUD）一致。
- r1 vs r2：`identical:true`，差异 0（多数轮之间完全一致）。
- r1 vs R50 r1（2ec6dd0a 对 0710984e）：差异 924 px（0.0446%），包围盒 (894,424)–(1059,488)，maxChannelDiff 165，SSIM 0.999186 —— 即新默认相对 R50 只在一小块区域（受伤显示窗口相关）不同；其余 99.96% 像素相同。这说明 2ec6dd0a 的帧1200画面基本延续 R50 的 14dd070b… 帧，仅 hpwin-merge 带来的局部差异。逐字节比较：`vsR50.sameAsR50Png=false`。
- r1 vs 旧 golden：差异 1,886,178 px（90.9615%），全屏包围盒，SSIM 0.319772（与 R50 报告一致，说明相对 R26 golden 的变化继承自 R50，非本轮引入）。
- 定位图：`results/cmp-r1-frame1200-top-1000x480.png`、`cmp-r4-frame1200-top-1000x480.png`（左上 1000×480 原始裁剪，肉眼可见地形色调差异）、`diff-r1-vs-r4-amplified.png`（差异 ×6 放大灰度图，差异呈菱形地形分块）。
- 边界：本轮未做逐帧重放复核「1317 对 1318」与差异块的一一对应，故原因归因沿用 Lead 03:04 裁定与 `after.frame` 读数；未改阈值、未换 golden。

## 6. 脚本与执行

- `scripts/bench-final.mjs`：R50 复制，三处改动（见 §2），sha `e7a8fc97…`。
- `scripts/run_d7.sh`：链脚本。持共享锁 `work/r51/.chrome-lock`（mkdir；owner.txt 写 owner/pid/acquired_at；4 s 重试、等待上限 3600 s）；起跑前 `check_snap`（5 文件哈希 + 460 文件清单，输出 PROVENANCE_OK）；每轮前等内存门槛；每轮：`node scripts/bench-final.mjs --label r51-d7-r$i --app d7/snapshot/app.js --frame 1200 --playMs 6000 --shot d7/shots/r51-d7-r$i-frame1200.png`，日志 `logs/r51-d7-r$i.log`；trap 释放锁（`rm owner.txt` + `rmdir`）。sha `fcd03c48…`。
- `scripts/summarize_d7.mjs`：读 9 份 JSON + 9 张 PNG + 旧 golden + R50 9 张 PNG，核对落盘哈希、compare 字节、产出 `results/d7-summary.json`；sha `5f55dce1…`。最终三个脚本哈希已重算落盘 `results/scripts-sha256.txt`（修正 02:39 旧记录）。
- 执行记录：`logs/run_d7.log`、`logs/memory.log`。时间线：02:36:54 启动 runner 等锁（tour 持有），02:55:59 首次拿锁（attempt 286），02:56:29 因快照文件数旧断言（459 对实际 460）**中止，未跑轮次**，已修为 460；02:57:44 再次拿锁（attempt 1），02:58:00 `PROVENANCE_OK`，02:58:00–03:01:16 九轮串行，`ALL_DONE launch_ok=9 rc_fail=0`，03:01:16 释放锁（随后 r51-tour 于 03:01:20 重新持有）。链外无本线残留 Chrome/bench 进程。
- 复跑：`cd playback/game-ui/work/r51/d7 && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY -u all_proxy -u ALL_PROXY NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost scripts/run_d7.sh`。复跑会重新生成 d7/tmp/perf，跑完需清理。

## 7. 产物

- 根：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`。
- `results/`：`r51-d7-r1..9.json`、`d7-summary.json`、`compare-r51-d7.json`、`snapshot-manifest.txt`、`public-hashes-after.txt`、`scripts-sha256.txt`、3 张定位图（`cmp-r1-frame1200-top-1000x480.png`、`cmp-r4-frame1200-top-1000x480.png`、`diff-r1-vs-r4-amplified.png`）。
- `shots/`：9 张原始 frame1200 PNG（1920×1080，8 张 3,106,930 B、r4 3,105,877 B）。
- `logs/`：`run_d7.log`、`memory.log`、`r51-d7-r1..9.log`、`threshold-policy.txt`、`runner-console.log`、`runner-pid.txt`。
- `scripts/`：`bench-final.mjs`、`run_d7.sh`、`summarize_d7.mjs`。
- `snapshot/`：460 文件只读副本（278 MB，保留以便复跑/取证）。
- 清理：`d7/tmp/perf`（9 组 profile + cache，18 目录）已删并记 `CLEANUP-LOG.md` 与 `work/CLEANUP-LOG.md`。`logs/pmset-before.txt`（144 MB，来自 runner 外的手工系统日志采集，本轮未使用）不属临时产物范畴，未删，留作者（r51-perf 另一段遗留），待 Lead 定夺。
