# R45 全量帧遍历 — 9,487 帧顺序 seek（目标：R44 终版默认 app.js c377afee）

内部详细文档。日期：2026-12-28（CST 17:11:37 起跑 → 17:47:49 finalize，单段一次跑完）。工作目录 `playback/game-ui/work/r45/tour/`。只读 `playback/game-ui/public/**`，未改 public、未碰 `.git`、未改账本。

## 0. 结论（TL;DR）

- **E1a 在终版默认 c377afee 上 PASS**：9,487 帧逐个顺序 seek 全部装载、索引一致、每帧 `drawDelta ≥ 1`；`failed 0 / gaps 0 / drawObserved 9487/9487`；`ratio = 1.0`（权重 4 → 4.000000）。`full-tour.json ok=true`，`checks 9/9 PASS`，`e1a-verdict.json` 同步写出。**账本当由账本线按新默认口径**（v2.20 的 E1a 叶为旧默认 NOT_RUN，读数不在本报告写账本）。
- 与 R29（e7daf94b）对照：R29 唯一零绘制帧 i=532 在本轮 **drawDelta=1**（ms 78.3），不再出现零绘制；旧严格阈值 FAIL（9486/9487）不再成立。
- 管线活性：rAF 回调 32,827；renders 10 → 19,987（决策增量 19,977）；drawDelta 合计 15,453；逐帧 `ok=true`、`ST.frame===i && ST.dataFrame===i`、rows>0、err=null、toast 空。
- 运行时干净：0 exception / 0 console.error / 0 windowError / 0 unhandledRejection / 0 Network.loadingFailed / 0 条 502。`logEntryCount=2`，均为 Canvas2D willReadFrequently 性能 warning（非错误），**没有** R29 的 12 条 502 ECONNRESET 噪声。
- 末帧 9486（timeMs 773,272）自动弹结算提示：`open=true title=「游戏回放已完成。」 buttons=[返回地图, 离开地图] drawn=true frame=9486 drawMs=4.4`。
- 完整性：快照为 public 全量 459 文件（289,255,255 B）；起跑前、finalize、收尾三次均 459/459 一致；代理实测 21 路静态资源全部 `matchesSnapshot=true`；磁盘 app.js 起止均为 c377afee。
- **E1b：NOT_RUN（0）**——本遍历是顺序 seek，不含逐帧像素对照，也不是自然连续播放整片。
- **E4：NOT_RUN（0）**——本遍历不产生像素锚点（E4 只计当前默认上实测的像素锚点；本轮其他线 A1/A6 的 18 锚点抓图是否计分由账本线判，不在本线结果内）。
- 边界：顺序 seek ≠ 逐像素 ≠ 自然连续播放整片 ≠ 60 fps 帧率证据；seek 耗时是本机无头 Chrome 本轮实测。

## 1. 数字表

| 项 | 值 |
|---|---|
| 目标 app.js | `c377afeeb2c9ea0b3c71c3d094d17d7232c7d6aaf29a8d8f798cdded14fe9f99` / 419,757 B |
| index.html / app.css / ui-fonts.js | `68584084…`/21,839；`868f40f1…`/29,308；`10f6f4ed…`/14,378 |
| colorlight / colorcompose / audio-music | `8a22c920…`/32,653；`3f190494…`/15,618；`7f28509e…`/16,073 |
| server.mjs | `a3062f4e0c98d88ce8d9720f06d82abe373c5a8e1c09b1538a171c6830b2f81f` / 20,432 |
| 快照 | 459 文件，289,255,255 B（459/459 与 public 一致，capturedAt 09:06:17Z） |
| 覆盖 | requested 9,487 / attempted 9,487 / dataOk 9,487 / failed 0 / gaps 0 / 0..9486 in order |
| drawObserved | **9,487/9,487 = 100%**；drawDelta 分布 {1:4598, 2:3888, 3:926, 4:74, 5:1}，最小 1，合计 15,453 |
| seek 耗时 avg / p50 / p90 / p95 / p99 / max | **177.12 / 167 / 295.7 / 330.7 / 426 ms / 809.7 ms @ 7908**（ms≥500 共 21 帧，ms≥400 共 164 帧） |
| lastFetch ms p50 / p95 / max | 7 / 105 / 350（最大在 7908） |
| sumSeekMs / wallMs / 日历时间 | 1,680,376 ms / 2,166,299 ms（36.10 min）/ 2,171 s |
| 段 | segmentsStarted 1 / completed 1 / unclean 0；segmentFailures []；duplicateFrameRecords 0；badJournalLines 0；journalRecords 9,487 |
| 管线 rAF / renders | 32,827；10 → 19,987（Δ19,977） |
| 逐帧状态 | frame==dataFrame==i 全部成立；rows 全部 >0；err 全 null；toast 全空 |
| rows min / max / sum | 2,140（i=21）/ 5,811（i=7467）/ 36,650,584；zero 0 |
| heap MB（逐帧）min / 中位 / max | 141 / 242 / 544；终态 used 341.9 MB / total 400.9 MB |
| 页面错误 | exceptions 0 / consoleErrors 0 / windowErrors 0 / unhandledRejections 0 / networkFailures 0 |
| logEntryCount | 2（均为 Canvas2D willReadFrequently warning；无 502、无 404） |
| 终态 state | frame 9486, dataFrame 9486, playing false, speed 1, rows 5152, timeMs 773272, chat 115, renders 19987, preset native, debug false, skin afri |
| 资源终态 | ap loadedMeta 503 / failedMeta 0；loadedImgs 27,868 / failedImgs 0；admissionViolations 0；evicted 0；deferred 0；pixelsMB 48；spritesLoaded 79 / spritesFailed 0；missingUi [] |
| fonts | missing ['缆']（与 R29 相同，既有字形缺口，非本轮新增） |
| 环境 | macOS darwin / Node v26.13.1 / 无头 Chrome（`--headless=new --disable-gpu --mute-audio --window-size=1920,1080 --force-device-scale-factor=1`）；无 query 默认路径；loadavg 起 3.90 / 止 4.81 |
| 平台 | 无并行 Chrome（锁内独占）；起跑 free_mb 1811，运行中最低观测约 146 MB；Chrome 退出后内存回收 |

## 2. 逐帧说明

- journal `results/journal/frames.jsonl` 9,487 条，i 严格 0..9486，单段（seg=1），时间 09:11:42.726Z → 09:47:48.916Z。
- 无 `FRAME-BAD` 日志（`grep -c` = 0）；`full-tour.json.bad = []`。
- 与 R29 的 i=532 对照（同帧同脚本同口径）：

| i | 本轮 ms / fetch / rows / drawDelta | R29（e7daf94b） |
|---|---|---|
| 530 | 81.9 / 4 / 2194 / 1 | 107.3 ms / dd 2 |
| 531 | 83.3 / 4 / 2194 / 1 | 66.5 ms / dd 1 |
| **532** | **78.3 / 3 / 2194 / 1** | 126.9 ms / 3 / 2194 / dd 0（R29 唯一零绘制帧） |
| 533 | 83.5 / 3 / 2194 / 1 | 69.6 ms / dd 1 |
| 534 | 79.5 / 3 / 2191 / 1 | 105.7 ms / dd 2 |

（R29 列取自 `work/r29/tour/results/journal/frames.jsonl`；本轮 i=532 已有绘制，**不据此做“已修好”的归因**，只如实记录：本轮 9,487 帧逐帧 drawDelta 均 ≥1，无零绘制帧。）

- 最慢 10 帧（ms / fetch / rows / draws）：7908 809.7/350/5298/4；7907 705.2/234/5308/3；7906 667.1/219/5309/3；7912 635/179/5341/3；7880 603.5/216/5180/3；8213 602/204/5640/3；7909 597.3/349/5363/3；8880 596.3/191/5579/3；8059 590.7/17/5542/2；7850 573.3/268/5182/4。慢帧集中在高行数帧且全部有绘制，属求值/取数/绘制耗时，不是失败。
- 快/慢趋势：前半 avg ≈ 87–105 ms/帧（17:12 486 帧时 87.4），到 80% 后 avg 升至 156–177 ms；wallMs 36.1 min 短于 R29 的 37.1 min。

## 3. 分段 / journal / 传输层

- 单段一次跑完：seg 1 started 09:11:37.737Z → loaded 09:11:42.618Z → ended 09:47:48.922Z，`badThisSegment 0`，`rafDelta 32,827`，`rendersDelta 19,977`；wrapper 第 1 次调用即 rc=0（未发生重试/续跑/final-verify）。
- 代理 `PROXY-SNAPSHOT seg=1 {"snapHits":54,"upstreamRequests":171,"distinctSnapshotPaths":36}`：起跑后所有经代理的请求中，54 次由快照直出（36 个不同路径，含 index/app.js/css/各脚本与字体等），171 次转上游（/api/frame 等）。`servedAssets` 采样 21 路全部命中快照（`matchesSnapshot=true`，含 `/`、`/index.html`、`/app.js`、`/app.css`、`/ui-fonts.js`、`/colorpipe.js`、`/colorlight.js`、`/colorcompose.js`、`/colorpresets.json`、`/audio-music*.js`、`/audio-sfx*.js`、`/audio-ui-sounds.js`、`/audio-voice.js`、`/audio-volume.js`、`/audio-engine.js`、`/options-data.js`、`/mainmenu/options/options*.js`）。
- events.jsonl 仅 2 条 logEntry（warning，非 error）；无 proxy-errors.jsonl（无 502/ECONNRESET）。与 R29（12 条 502 + 12 条 ECONNRESET）不同，本轮传输层零错误。
- 完整性：`snapshotUnchangedAtFinalize=true`、`diskEqualsSnapshotAtCapture=true`、`diskAppEqualsSnapshotAtFinalize=true`、`allServedAssetHashesMatchSnapshot=true`、`servedAssetsStable=true`、`snapshotProblems=[]`。
- 收尾 `make_snapshot.py --verify`：459 文件、0 problems、ok=true（public 与快照仍一致）。

## 4. 与 R29 的趋势对照（同脚本同口径，仅趋势参考）

| 项 | R29（e7daf94b） | R45（c377afee） |
|---|---|---|
| 快照文件数 | 4 文件（仅前端 4 件） | 全量 459 文件（289,255,255 B） |
| app.js 大小 | 282,104 B | 419,757 B |
| coverage | 9487/9487, failed 0, gaps 0 | 9487/9487, failed 0, gaps 0 |
| drawObserved | 9486/9487（i=532 dd0） | **9487/9487**（无零绘制） |
| drawDelta 分布 | 1:2607, 2:4315, 3:2001, 4:556, 5:7 | 1:4598, 2:3888, 3:926, 4:74, 5:1 |
| seek avg / p50 / p90 / max | 174.29 / 170.2 / 272.3 / 1366.4@3817 | 177.12 / 167 / 295.7 / 809.7@7908 |
| wallMs | 2,226,760 ms（37.1 min） | 2,166,299 ms（36.1 min） |
| rAF / renders Δ | 38,735 / 25,323 | 32,827 / 19,977 |
| 502 / 404 噪声 | 12 条 502 + 12 ECONNRESET | 0；仅 2 条 Canvas2D warning |
| 字体 missing | ['缆'] | ['缆'] |
| heap 终态 | 172 MB used | 341.9 MB used（峰值 544 MB） |
| E1a（旧严格口径） | FAIL，ratio 9486/9487=0.9998946 | **PASS，ratio 1.0** |

注：heap 终态高于 R29 是事实记录，不推断原因；系统 VM 观测到的 free 内存并非 Chrome 进程 RSS。

## 5. 对测量脚本的适配（口径不变，只换目标与覆盖范围）

源脚本 `work/r29/tour/scripts/w5_full_tour_r29.mjs` 复制为 `work/r45/tour/scripts/w5_full_tour_r45.mjs`（sha256 `045d9ac6…`）。改动：

1. 目标哈希与大小换为 c377afee / 419,757；EXPECTED 增加 colorlight/colorcompose/audio-music 三项（同 public 哈希）。
2. `verifyTestedAssets()` 改为对 manifest 中全部 snapshot/* 做 hash+bytes 校验（原 4 文件），并校验 server.mjs 与 data/{timeline,map,meta,hud-players}.json。
3. 代理从「仅 4 个文件」改为服务整棵 snapshot 静态树：`UPSTREAM_ONLY_PREFIXES` 强制 `/api/ /data/ /assetpack/ /assetpack-lite/ /renderpack/ /stats-assets/ /end-assets/ /audio-web/ /ui/ /ui-afri/ /uifonts/ /sprites/ /ref/ /assets/` 转上游；其余路径按快照内同名文件直出（MIME 补全）。`servedAssets` 从 4 路增至 21 路，逐路核对 `matchesSnapshot`。
4. finalize 哈希/完整性字段相应扩展（全量哈希见 snapshotManifest）；新增一条 check「all 459 snapshot files are unchanged at finalize and every sampled static asset matches the snapshot」，checks 8 → 9 条（原 8 条保留）。
5. **未改动**：OBSERVE_EXPR、INSTALL_EXPR、seekFrame 调用与 60ms 间隔、drawDelta=ST.renders 后减前、per-frame journal 记录与 progress/分段续跑逻辑、各阈值定义。
6. 新增 `scripts/make_snapshot.py`（全量快照+manifest，起跑前运行）、`scripts/analyze_r45.py`（从 full-tour.json+journal 派生 E1a 判定到 `results/e1a-verdict.json`）、`scripts/run_tour_r45.sh`（Chrome 锁等待/stale 清理、内存门槛、快照校验、rc 重试）。
7. 跑前核查：R29 脚本其他旧断言（`preset==='native' && debug===false`、`frameCount===9487`）在 c377afee 上仍成立，未改断言。

运行环境与串行互斥：`work/r45/.chrome-lock`。17:11:37 发现锁残留（owner=r45-stats pid 79455，acquired 17:07:21），`kill -0 79455` 失败，按 stale 规则清理后取得锁；17:47:50 释放。未改别的线目录。内存门槛：起跑时 free_mb=1811（≥MIN_FREE 1700），运行中 free_mb 最低约 146 MB（观测），未发生 Chrome 被杀、未重试、未用 caffeinate。

## 6. 文件与哈希

| 文件 | sha256（前 16 位）/ 大小 |
|---|---|
| scripts/w5_full_tour_r45.mjs | 045d9ac64367de5f… / 52,773 B |
| scripts/run_tour_r45.sh | 00754181fc6de93e… |
| scripts/make_snapshot.py | 3e4f471aa02c65c9… |
| scripts/analyze_r45.py | 3535b7e33d05922f… |
| snapshot/app.js | c377afeeb2c9ea0b… / 419,757 B |
| results/snapshot-manifest.json | 146,967 B（459 snapshot 条目 + 459 public 条目 + 5 个服务端/数据文件） |
| results/full-tour.json | 189,487 B（`ok=true`，9/9 checks） |
| results/full-tour-perframe.json | 187,861 B |
| results/e1a-verdict.json | 2,486 B |
| results/final-endstate.json | 5,664 B |
| results/journal/frames.jsonl | 1,637,043 B（9,487 条） |
| results/journal/segments.jsonl | 4,526 B（seg 1 started/loaded/ended 共 3 条，无 final-verify） |
| results/journal/events.jsonl | 681 B（2 条 warning） |

（完整清单见 results/ 与 logs/；`logs/snapshot-hashes.txt` 含 459 快照文件 + 5 服务端/数据文件哈希。）

## 7. 未测 / 边界（不得推论）

- 本轮不是逐帧像素对照（E1b/E4 的像素部分 NOT_RUN）；不产生 SSIM 或像素锚点。
- 本轮不是自然连续播放整片，不是帧率证据；每帧停留约 60ms 后立即查状态。
- 结果只对 `c377afee` 的冻结快照成立；public 之后若再变，需重测。
- 字体缺「缆」（与 R29 同）仍存在，属既有字形缺口，不在本轮范围。
- E1a 的账本状态（v2.20 目前为 NOT_RUN；本轮应改 PASS）由账本线处理；本线只交读数。

## 8. 复现

```bash
cd playback/game-ui/work/r45/tour
bash scripts/run_tour_r45.sh            # 抢 locks、校验快照、内存门槛后跑段，结束后自动 finalize
python3 scripts/analyze_r45.py          # 只读 results 生成 e1a-verdict.json
python3 scripts/make_snapshot.py --verify
```
（重跑会把 journal 视为已有覆盖并直接 finalize，故重测请先移走/归档 results/journal 与 full-tour*.json。）
