# R50-d7：默认路径 frame1200 确定性回归（N=9）实测报告

日期：2026-12-29（01:08–01:29，Asia/Shanghai）。工作目录：`playback/game-ui/work/r50/d7/`。
账本 v2.23 叶 D7 / 门 G12：「20d152b9 默认路径确定性回归（9/9 frame1200 golden 6ab53c21… + 0 console error）」，权重 2，本轮开始时 NOT_RUN 0。
本轮未改 `public/`、未写 `PROJECT-STATUS.md` 与指标账本、未碰 `.git`、未启动原版游戏或 Capture Age、未删既有文件、未装依赖。

## 1. 结论

**D7 按现有阈值的字面口径实测 FAIL，ratio 0，得分 0。** 原因不是确定性失败，也不是控制台报错：当前默认无参数路径的 9 轮 frame1200 截图 **9/9 逐字节相同**（1920×1080，3,106,757 B，sha256 `14dd070b077b2b233b53dab3b4395362cb85b657d3de8a08d13a4a2cb9660ce9`），9/9 轮 `consoleErrors=[]`，无 fatal；但该哈希 **不等于** 旧 golden `6ab53c212269b1866b5a36f12c1c4f4efbb0e00a8b789c60ff956e5c89ec4cd4`（3,351,844 B）。按指令口径「不改 golden、不改阈值」，判 FAIL 0，是否重立 golden 交由 Lead 决定。

本轮为当前默认 0710984e 在「同协议 R26 口径」下新测得的基准如下（事实记录，不改判定）：

| 项 | 值 |
|---|---|
| app.js | `0710984e9dce0c5703478eaa67e9f3f78a562e2023ad2b6fee8c08f759fb0b0e`，424,551 B |
| app.css | `868f40f1c0d7f4b9e770a0aa8fe4a923e070c1b0158c9c5c3eeea0ac5b3074a3`，29,308 B |
| index.html | `68584084ddc37b849bf687b752cf121672d6ed5a2c32d94fc95c3258e9dd245a`，21,839 B |
| ui-fonts.js | `10f6f4ed3a24eed1c3977e101ae305bb2d841464002f1587bb6a781646f13d2b`，14,378 B |
| 本轮 N | 9（每轮全新 headless Chrome、全新 upstream server 与代理端口、全新 profile/cache） |
| 轮次哈希一致 | 9/9 同一 sha256 `14dd070b…660ce9` |
| 轮次 consoleErrors | 9/9 `[]`；fatal 9/9 null |
| 与旧 golden 对比 | 0/9 相等（哈希不同、字节数不同 3,106,757 vs 3,351,844） |
| 字面判定 | FAIL，ratio 0.0，得分 0.0 |

## 2. 同协议核对（与 R26 `bench-final.mjs` 的差异）

- 复制 `work/w5-r26-perf/scripts/bench-final.mjs`（sha256 `c037c5fa6fc055095530fa01ec9ac625ae5be4f0213465e2bea48a15d6924cb9`）到 `scripts/bench-final.mjs`（sha `4e949702…`）。逐行 diff 只有两类改动：头部注释；`GUI` 由 `..,..,..` 改为 `..,..,..,..`（r50/d7/scripts 多一层），`RESULTS` 由 `results/perf` 改为 `results`，`TMP` 仍是 `tmp/perf`（相对脚本目录，落在 d7 下）。**协议代码一行未改**（见 `results/scripts-sha256.txt` 与 `diff -u ../../w5-r26-perf/scripts/bench-final.mjs scripts/bench-final.mjs`）。
- 启动参数与 R26 相同：`--headless=new`、`--disable-gpu`、`--hide-scrollbars`、`--mute-audio`、`--window-size=1920,1080`、`--force-device-scale-factor=1`、`--remote-debugging-port=0`、独立 `--user-data-dir`/`--disk-cache-dir`，另经 CDP `Emulation.setDeviceMetricsOverride(1920,1080,1,false)`；不传 `--gpu`（即 disableGpu=true）；`chromeHeadless:true`。
- 服务链同 R26：每轮 `node server.mjs --port 0`（只读数据）+ 进程内静态代理；代理仅覆盖 `/`、`/index.html`、`/app.js`、`/app.css`、`/ui-fonts.js` 五条路由到 d7 快照，其余走 upstream（当前 public 只读）。因运行前后 459 文件清单与快照一致（§3），等价于全部走快照。
- URL 与顺序同 R26：`--query` 不传（默认 URL，无任何查询参数）；`waitFor ready` → sleep 700 → `waitAssets` → sleep 250 → `seekFrame(1200)` → sleep 120 → `apReset` → sleep 300 → `cameraReset` → sleep 300 → `waitAssets` → sleep 350 → sleep 300 → `Page.captureScreenshot(format=png, fromSurface=true, captureBeyondViewport=false)`。之后再取 `before` 状态、`beforeFrameStats`（R26 报告里 shot 之后才取这些字段，本轮未改）。
- 其余与 R26 一致的参数：`--frame 1200 --playMs 6000 --traceId 2959`；截图后照旧播放 6000 ms 取性能/插值字段（不影响截图，本文只用于事实记录）。
- `server.mjs` 与 R26 不同：R26 记录 `9f43af6f…`，本次 `a3062f4e0c98d88ce8d9720f06d82abe373c5a8e1c09b1538a171c6830b2f81f`（R50 现状，未改）。`index.html`/`app.css`/`app.js` 也与 R26 快照不同（R26 为 `dc11d69d…`/`84ef7e71…`/`20d152b9…`）。

## 3. 快照与 public 一致性

- `snapshot/`：起跑前从 `playback/game-ui/public/` 整树复制（rsync -a --delete 到新建空目录），**459 文件**，283,456 KB（`du -sk`），只读使用。
- `results/snapshot-manifest.txt`：459 行 `sha256␠␠相对路径`（LC_ALL=C 排序），文件 sha256 `0a128bc0311e1dfd89ab01b6befd81ad5635ac1a037125d06ce3d176039c1e5b`。
- 起跑前 `diff` public 现算清单与快照清单为空；`rsync -rcn --itemize-changes public/ snapshot/` 无输出（rc 0）；运行后再次 diff 仍为空（`results/public-hashes-after.txt`）。`run_d7.sh` 的 `check_snap` 在起跑前校验 4 个被代理覆盖文件哈希 + 459 文件清单 + 清单 459 行 + 清单等于归档 manifest，输出 `PROVENANCE_OK`。
- 运行后 public 4 文件哈希未变（同上文件）。profile/cache 未写 public（临时目录在 d7/tmp/perf，已清）。

## 4. 逐轮结果

报告 JSON：`results/r50-d7-r{1..9}.json`；截图：`shots/r50-d7-r{1..9}-frame1200.png`。机器可读汇总：`results/d7-summary.json`（逐轮 sha/字节/consoleErrors/frame/耗时/内存，与 golden 逐轮比对；9 轮 PNG 与 golden 的逐字节比较 `sameBytes:false`）。

| 轮 | sha256 | 字节 | consoleErrors | before.dataFrame / before.frame / after.dataFrame | gotoFrameMs | 轮耗时 ms | before.heapMB |
|---|---|---|---|---|---|---|---|
| 1 | 14dd070b077b2b233b53dab3b4395362cb85b657d3de8a08d13a4a2cb9660ce9 | 3106757 | 0 | 1200 / 1200 / 1318 | 1420 | 15142 | 392.5 |
| 2 | 同 r1 | 3106757 | 0 | 1200 / 1200 / 1318 | 1402 | 21253 | 402 |
| 3 | 同 r1 | 3106757 | 0 | 1200 / 1200 / 1318 | 1522 | 29262 | 390.7 |
| 4 | 同 r1 | 3106757 | 0 | 1200 / 1200 / 1300 | 1400 | 20089 | 388.3 |
| 5 | 同 r1 | 3106757 | 0 | 1200 / 1200 / 1294 | 1494 | 19959 | 391.8 |
| 6 | 同 r1 | 3106757 | 0 | 1200 / 1200 / 1296 | 1490 | 20028 | 438.5 |
| 7 | 同 r1 | 3106757 | 0 | 1200 / 1200 / 1296 | 1379 | 19885 | 445.5 |
| 8 | 同 r1 | 3106757 | 0 | 1200 / 1200 / 1296 | 1501 | 19928 | 388.3 |
| 9 | 同 r1 | 3106757 | 0 | 1200 / 1200 / 1296 | 1506 | 19780 | 390.4 |

- 每轮 `shot.sha256` 与落盘 PNG 现算 sha256、字节数一致（9/9）；`shot.width/height=1920/1080`；报告 `shot.file` 指向 `work/r50/d7/shots/…`。
- 每轮 `report.shot.sha256` = 上表；`consoleErrors` 均为 `[]`（无 exception、无 console.error）；`fatal` 均为 null；进程 rc 全 0（`logs/run_d7.log`，`ALL_DONE launch_ok=9 rc_fail=0`）。
- 状态：每轮 `before.playing=false`、`before.frame=1200`、`beforeFrameStats.frame=1200`；截图后的 6000 ms 播放使帧推进到 `afterFrameStats.frame` 1292–1318（轮次间差异为宿主负载差异，与截图无关）。
- 时长与内存事实：单轮总耗时（报告 generated_at→finishedAt）15.1–29.3 s；gotoFrame 1379–1522 ms；r1/r2 的 `windowMs` 6450/6451，r3–r9 为 13196–14253（6000 ms 播放窗口后的 pause 求值在宿主 busy 时被延迟；截图在此之前已固定，不影响 shot）。`before.heapMB` 388.3–445.5 MB；`after.heapMB` 133.8–258 MB。`loadavgAtStart` 依次 3.06/5.52/5.51/5.62/5.14/6.41/5.80/9.78/14.67（r8/r9 遇上其他线未释放的负载升高），9 轮哈希仍相同；每轮起跑前空闲内存均 ≥ 200 MB 门槛（实际 511–2875 MB，pressure level 1）。
- 与 R26 的形态差异（仅作事实记录）：当前默认每轮 `before.heapMB` 约 390 MB（R26 r1 133.6 MB），`renders` 16–17（R26 14），`beforeFrameStats.drawables` 387（R26 277），`entitiesDrawnTotal` 239（R26 186），`beforeFrameStats` 多出 `hp` 字段；这些是 0710984e 的实现变化，非本轮协议变动。

## 5. 与旧 golden 的像素差异（定位用，不改判定）

`results/compare-vs-r26-golden.json`（`r49/gates/scripts/compare_png.mjs` 的 decode+比较结果，只读复用）：

- `identical:false`；差异像素 1,886,178 / 2,073,600（90.96%）；差异包围盒 (0,0)–(1919,1079) 全屏；maxChannelDiff 255；meanAbsDiffAllPixels 53.97；gray SSIM 0.3198。
- 人工对照（`results/compare-side-new-vs-r26.png` 及 `new-r1-half.png` / `r26-golden-half.png`、`cmp-{topbar,bottom,chat}.png`）：新旧帧不是同一镜头位置（世界区单位/地形/建筑分布不同），顶部资源条与昼夜/时间显示、底部计分板小图标、小地图形状均不同；新帧是当前默认在该协议下的真实画面，不是空白/损坏。
- 差异发生时点（旁证，非本轮重测）：`14dd070b…` 这一哈希在 R47/R48 的冻结帧抓拍里已存在——`work/r47/speedmap-gate/shots/public-default-f1200-paused-1920x1080.png`（当时 public `c377afee`）与 `work/r48/speed-merge/shots/freeze-*-f1200-1920x1080.png` 五个场景（含 `r48-default` = `0710984e`、`public-default` = `c377afee`）都是 `14dd070b…`。即当前默认 0710984e 的 frame1200 冻结帧与其上一默认 c377afee 完全相同（本轮与 R48 那批逐字节一致，`results/compare-vs-r48-freeze.json`：identical=true，diffPixels=0），但相对 R26 旧默认 20d152b9 的 golden `6ab53c21…` 不同。故「新默认与旧默认 1× 冻结帧逐字节相同」成立的对象是 **c377afee→0710984e**，而不是 **20d152b9→0710984e**；R26 golden 的拍摄时间早于 R28 之后的多次默认变更。旁证哈希清单：`results/corroboration-freeze-sha256.txt`。
- 边界：本轮未做 golden 归因（未定位 20d152b9→c377afee 间哪次合入改变了 frame1200 画面），未改阈值/未换 golden；按 Lead 指令「若 9/9 一致但哈希不同，按现有 threshold 字面判 FAIL 0，交由 Lead 决定账本怎么记」。

## 6. 脚本与执行

- `scripts/bench-final.mjs`：R26 原脚本，仅路径/注释改动（见 §2）。
- `scripts/run_d7.sh`：链脚本。持共享锁 `work/r50/.chrome-lock`（mkdir；owner.txt 写 owner/pid/acquired_at；15 s 重试、等待上限 15 min）；起跑前 `check_snap`；每轮前等空闲内存 ≥ 200 MB；每轮：`node scripts/bench-final.mjs --label r50-d7-r$i --app d7/snapshot/app.js --frame 1200 --playMs 6000 --shot d7/shots/r50-d7-r$i-frame1200.png`，日志 `logs/r50-d7-r$i.log`；trap 释放锁（`rm owner.txt` + `rmdir`）。
- `scripts/summarize_d7.mjs`：读本轮 9 份 JSON + 9 张 PNG + R26 9 张 golden，核对落盘哈希、compare 字节、产出 `results/d7-summary.json`。
- 执行记录：`logs/run_d7.log`、`logs/memory.log`。本轮 01:12:12 首次尝试即拿到 `work/r50/.chrome-lock`（`owner: r50-d7`），01:12:25 `PROVENANCE_OK`，01:12:25–01:15:31 九轮串行，01:15:31 `ALL_DONE launch_ok=9 rc_fail=0` 并释放锁（`rmdir` 成功，随后该锁被其他线重新持有，非本线）。链外无本线残留 Chrome/bench 进程。
- 复跑：`cd playback/game-ui/work/r50/d7 && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY -u all_proxy -u ALL_PROXY NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost scripts/run_d7.sh`（`NODE` 默认 `/Users/yangjunmin/.local/opt/node-v26.13.1-darwin-arm64/bin/node`，v26.13.1；Chrome 159.0.8154.113）。复跑会重新生成 d7/tmp/perf，跑完需清理。

## 7. 产物

- 根：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`。
- `results/`：`r50-d7-r1..9.json`、`d7-summary.json`、`snapshot-manifest.txt`、`public-hashes-after.txt`、`scripts-sha256.txt`、`compare-vs-r26-golden.json`、`compare-vs-r48-freeze.json`、`corroboration-freeze-sha256.txt`、定位用图 `compare-side-new-vs-r26.png`、`new-r1-half.png`、`r26-golden-half.png`、`cmp-topbar.png`、`cmp-bottom.png`、`cmp-chat.png`。
- `shots/`：9 张原始 frame1200 PNG（1920×1080，各 3,106,757 B）。
- `logs/`：`run_d7.log`、`memory.log`、`r50-d7-r1..9.log`。
- `scripts/`：`bench-final.mjs`、`run_d7.sh`、`summarize_d7.mjs`。
- `snapshot/`：459 文件只读副本（283,456 KB，保留以便复跑/取证）。
- 清理：`d7/tmp/perf`（9 组 profile + cache，18 目录）已删并记 `CLEANUP-LOG.md` 与 `work/CLEANUP-LOG.md`。
