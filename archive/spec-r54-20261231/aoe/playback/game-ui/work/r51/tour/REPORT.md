# R51 全量帧遍历（E1a）与清单完整性复核（E6）— 新默认 app.js 2ec6dd0a / 426,255 B

内部详细文档。日期：2026-12-29。工作目录 `playback/game-ui/work/r51/tour/`。只读 `playback/game-ui/public/**`、未改 public / `.git` / 账本 / `PROJECT-STATUS.md`。

## 0. 结论

- **E1a 在新默认 2ec6dd0a（426,255 B，R50 hpwin-merge 晋升默认）上 PASS**：9,487 帧逐个顺序 seek 全部完成；requested 9,487 / attempted 9,487 / dataOk 9,487 / failed 0 / gaps 0 / completedInOrder true；每帧 `drawDelta ≥ 1`，drawObserved 9,487/9,487（100%），零绘制帧 0；`full-tour.json ok=true`，9/9 checks PASS；`e1a-verdict.json`：state PASS、ratio 1.0、score_raw 4.0。
- **E6 在新默认上独立复核 exit 0**：evidence/SHA256SUMS 159 条 0 bad / 0 missing；deliverables-sha256.txt checked 3,476 条 0 bad / 0 missing；检查合计 3,635 条；coverage files=127,040，evidence listed=159，deliverables listed=3,317，uncovered(non-work)=0。判定 PASS，ratio 1.0，score_raw 0.5。
- 快照：public 全量 460 文件 / 291,001,747 B 冻结为 `snapshot/`（含新文件 `hp-window-drops.json` 518f32e5… / 1,739,994 B）；起跑前、finalize、收尾三次 460/460 与 public 一致；代理实测 21 路静态资源全部 matchesSnapshot=true，实服 `/app.js` 哈希 = 2ec6dd0a…。
- **本轮与 R49 的流程差别**：第一段（seg1）在 7,185/9,487 帧（75.74%）时因 CDP websocket 断开（`Error: websocket closed while awaiting Runtime.evaluate`）异常结束；修复 wrapper 空数组缺陷后由 seg2 从 i=7185 断点续跑至 9,486，**同一份 journal、无重跑、无重复**（duplicateFrameRecords 0、badJournalLines 0）。seg2 期间另有 5 次按需贴图请求经本代理返回 502（上游 ECONNRESET）和 54 个 >2s 的帧间停顿（原因未确认，见 §2/§3），这些均已如实记入 journal 与本节；不影响 E1a 的 9 条 checks，但在读耗时数据时须知悉。
- 末帧 9486 自动弹结算提示：open=true、drawn=true、title「游戏回放已完成。」、buttons [返回地图, 离开地图]、frame=9486、drawMs=4.5；终态 frame 9486 / dataFrame 9486 / playing false / timeMs 773,272 / rows 5152。
- **E1b、E4 仍 NOT_RUN（0）**：本遍历是顺序 seek，不含逐帧像素对照，也不是自然连续播放整片，不产生像素锚点。
- 边界：顺序 seek ≠ 逐像素 ≠ 自然连续播放整片 ≠ 60 fps 帧率证据；seek 耗时为本机无头 Chrome 本轮实测；字体缺「缆」与 R49 相同（既有字形缺口）。

## 1. 数字表

| 项 | 值 |
|---|---|
| 目标 app.js | `2ec6dd0a45c6f46efce2738a34ef2a70442e316843b036cfb33942cfd224449d` / 426,255 B（与 public 一致；无 query 默认路径） |
| 新增数据 | `hp-window-drops.json` 518f32e5136a… / 1,739,994 B（在快照内，public 同哈希） |
| 其他关键哈希（与 R49 同） | index.html 68584084…/21,839；app.css 868f40f1…/29,308；ui-fonts.js 10f6f4ed…/14,378；colorlight 8a22c920…/32,653；colorcompose 3f190494…/15,618；audio-music 7f28509e…/16,073 |
| server.mjs | 起跑时 a235339dbf82… / 20,465 B（02:12:09 Lead 修复：新增 `/hp-window-drops.json` 路由；原 a3062f4e…/20,432 B 为 R49 版）。驱动在段开始时 spawn 该 server；EXPECTED 与 manifest 的 server 条目在起跑前更新为其 sha（见 `logs/transport-server-change.txt`）；public 460 文件未受影响。`logs/snapshot-hashes.txt` 内含修复前（02:06 捕获时）的 server.mjs 行 a3062f4e…/20,432，属历史记录；finalize 的 hashes['server.mjs@finalize'] = a235339d…/20,465 |
| 快照 | 460 文件，291,001,747 B（capturedAt 2026-12-28T18:06:42.107Z）；manifest 925 条（460 snapshot + 460 public + server.mjs + data/{timeline,map,meta,hud-players}.json），`snapshot-verify-start/end.json` 均 verify=true ok=true；`integrity.snapshotUnchangedAtFinalize=true`、`diskAppEqualsSnapshotAtFinalize=true` |
| 覆盖 | requested 9,487 / attempted 9,487 / dataOk 9,487 / failed 0 / gaps 0 / 0..9486 in order |
| drawObserved | **9,487/9,487 = 100%**；drawDelta 分布 {1:4652, 2:3809, 3:952, 4:72, 5:2}，最小 1，合计 15,424 |
| seek 耗时 avg / p50 / p90 / p95 / p99 / max（全 9,487 帧） | **164.83 / 161.2 / 261.8 / 306.9 / 357.3 / 600.3 ms @ 8204**；ms≥400 共 43 帧，≥300 共 548 帧，≥200 共 3,036 帧 |
| lastFetch ms p50 / p95 / max | 7 / 91 / 344（最大在 8565 / 7777 的 344/333） |
| sumSeekMs | 1,563,722 ms |
| 分段 | segmentsStarted 2 / segmentsCompleted 1（traverse 完成段 1 个：seg2）+ seg1 failed；uncleanCount 0；journalRecords 9,487；duplicateFrameRecords 0；badJournalLines 0 |
| 墙钟 | seg1：02:33:16.981 → 失败 02:55:53.230（22m36s，7,185 帧）；续跑 seg2：03:01:26.161 START → 03:20:03.747 FINAL（18m37s，2,302 帧）；中间 02:55:56–03:01:26（约 5.5 min）为等锁（d7 与 audio-rt/visual 短窗）。全过程 02:33:16 → 03:20:04 约 46m48s。`timing.wallMs=681,560` 系 seg2 的 loopWallMs（seg1 无 ended 记录，故合并值不含 seg1，见 §3） |
| 管线 rAF / renders | rAF 9,554（seg2 统计 rafDelta，含重启）；renders 9 → 6,172（Δ6,163，seg2）；终态 6,173。seg1 的渲染/rAF 计数因该段未走到 ended 记录而未写入 segments.jsonl，故 liveness 仅反映 seg2；不影响 E1a 判定 |
| 逐帧状态 | frame==dataFrame==i 全部成立；rows 全部 >0；err 全 null；toast 全空；bad=[] |
| rows min / max / sum | 2,140（i=21）/ 5,811（i=7467）/ 36,650,584；zero 0 |
| heap MB（逐帧）min / 中位 / max | 147 / 252 / 525（9,487 条均有；seg1 147–525，seg2 160–476） |
| 页面运行时错误 | exceptions 0 / consoleErrors 0 / windowErrors 0 / unhandledRejections 0 / networkFailures 0 |
| logEntry | **9 条**：4 条 Canvas2D willReadFrequently warning（seg1、seg2 各 2，url=colorlight.js、app.js）；**5 条 error：Failed to load resource: 502 (Bad Gateway)**（seg2，详见 §3） |
| 终态 state | frame 9486, dataFrame 9486, playing false, speed 1, rows 5152, timeMs 773272, chat 115, renders 6173, renderMsAvg 95.9, preset native, debug false |
| 终态资源 | spritesLoaded 47 / spritesFailed 0；missingUi []；ap.loadedMeta 335（R49 503）/ failedMeta 0；loadedImgs 10,824（R49 27,856）/ failedImgs 5（R49 0）；ap.loadedCount 43；budget 48 MB 未超、admissionViolations 0 |
| fonts | missing ['缆']（与 R45/R29/R49 相同） |
| 环境 | macOS darwin / Node v26.13.1；无头 Chrome `--headless=new --disable-gpu --mute-audio --window-size=1920,1080 --force-device-scale-factor=1`；默认路径无 query；loadavg at end [8.96, 6.72, 6.01] |
| 内存（本线采样） | 起跑前 free_mb seg1 2,617 / seg2 1,928（门槛 1,700，others=0）；运行中 free_mb 观测最小 64 MB、最大 3,103 MB（seg1）；seg2 区间 free 65–1,339 MB；headless Chrome 9 进程合计 RSS 1,661–2,949 MB（157 条采样，`logs/memory-samples.log`；02:25、02:56 两次因无活动进度自停，02:31、03:05 重启） |
| 锁 | seg1：02:33:16 取得（attempt 58）→ 02:55:56 trap 释放；seg2：03:01:20 取得（attempt 19）→ 03:20:04 释放；之后 03:22:47 由 r51-gates 重新持有（非本线，未触碰） |

## 2. 逐帧说明

- journal `results/journal/frames.jsonl` 9,487 条，i 严格 0..9486，无重复；seg1 覆盖 i=0..7184（7,185 条），seg2 覆盖 i=7185..9486（2,302 条）。
- `full-tour.json.bad = []`，无 FRAME-BAD 日志。
- 最慢 10 帧（ms / fetch / rows / draws）：8204 600.3/89/5560/3；7777 589.6/333/5316/3；8565 570.1/344/5384/3；7209 540.9/295/5634/4；7965 514.7/86/5600/3；7924 506.9/87/5397/3；7433 494.7/253/5701/3；7694 488.9/228/5503/3；9463 487.7/74/5087/3；7318 486.4/7/5617/2。慢帧均 drawDelta ≥ 2（有绘制）。
- 与 R49（0710984e）趋势对照：avg 161.2 → 164.83 ms；p50 151.6 → 161.2；p90 251.6 → 261.8；p95 297 → 306.9；p99 329.9 → 357.3；max 456.9 → 600.3；sumSeekMs 1,529,316 → 1,563,722（+2.25%）。仅趋势记录，不作归因（本轮跨两段运行且有 seg2 停顿）。
- drawDelta 分布对照：R49 {1:4735, 2:3789, 3:881, 4:80, 5:2}；本轮 {1:4652, 2:3809, 3:952, 4:72, 5:2}；两轮均无零绘制。rows 的 min/max/sum 与 R49 完全相同（数据源不变）。
- 起点/终点：i=0 与 i=9486 均 ok；末帧后自动结算提示与状态见 §0。
- **seg2 帧间停顿**：seg2 的 2,302 条记录中有 54 个相邻帧间隔 >2s（平均 8.32s，合计多出约 422s；间隔大致每 36–42 帧一次，落在每个整 10 秒的 xx:x7→xx:x8 处开始、到 xx:x6 结束，首在 7208→7209，末在 9462→9463）。seg1 无此现象（平均间隔 0.188s）；R49、R45 journal 也为 0 个 >2s 间隔（max 0.56 / 1.055 s）。对应帧本身 ms 读数正常或偏高（如 7209 ms 540.9、drawDelta 4、ok=true；7245 ms 371.3、ok=true），即停顿发生在帧间等待而非 seekFrame 内部，页面未报异常。原因未确认（停顿期间本线无其它进程在跑、未写工作区其它文件；仅见同机其他线曾有短时进程/锁活动，无法据此归因，故只记现象）。这使 seg2 的墙钟 18m37s 中约 7 分钟属帧间停顿。
- **seg2 的 5 次 502**（`results/journal/proxy-errors.jsonl` 与 `events.jsonl`）：均为代理向上游请求按需素材时上游连接被重置（ECONNRESET），代理按设计返回 502 并记入 events（页面 console error「Failed to load resource: the server responded with a status of 502 (Bad Gateway)」）：
  - 19:03:16.258Z `/assetpack-lite/pages/2653/p003.png`
  - 19:07:26.519Z `/assetpack-lite/pages/2627/p007.png`
  - 19:07:44.540Z `/assetpack-lite/pages/19535/p001.png`
  - 19:10:16.613Z `/assetpack-lite/pages/885/p004.png`
  - 19:15:36.929Z `/assetpack/sprites/9022/atlas-shadow.png`
  均发生在 seg2；每次前后帧全部 ok=true、drawDelta ≥ 1，未见 FRAME-BAD。终态 ap.failedImgs=5（R49 为 0）；spritesLoaded 47（R49 为 79）、loadedImgs 10,824（R49 27,856）、loadedMeta 335（R49 503）——这些差异部分源于 seg2 从 7,185 续跑（按需加载集合不同、前段已取资源不在本段内存中），部分与上述失败请求有关，本线不拆分归因，仅如实记录。**注意**：`consoleErrorCount=0` 表示脚本未捕获到 `console.error` 事件，logEntry 中的 5 条 error 是 `Log.entryAdded` 级别，两者统计口径不同；报告不以 consoleErrorCount=0 掩盖这 5 条 502。

## 3. 分段 / journal / 传输层

- seg1：`18:33:16.981Z START kind=traverse startIndex=0 coveredBefore=0/9487 pid=55124` → `18:33:21.614Z READY`（servedAppSha 2ec6dd0a…，initial ready=true frame=0 frameCount=9487 preset native debug=false rows=3877 renders=9 loadMs=2197）→ `18:55:53.230Z SEGMENT 1 FAILED: websocket closed while awaiting Runtime.evaluate`（`w5_full_tour_r51.mjs:593` 的 WebSocket onclose；TOUR ERROR；node rc=2；wrapper 读到，日志见 `logs/tour-node.log`）。此段 journal 7,185 条 i=0..7184 连续唯一、全部 ok、drawzero 0；最后一条 i=7184 ts=18:55:53.129Z ok=true drawDelta=2。
- wrapper invocation #2 于 02:55:56 立即失败：`scripts/run_tour_r51.sh: line 93: args[@]: unbound variable`（macOS bash 3.2 + `set -u` 下空数组 `"${args[@]}"` 的潜在缺陷，R45/R49 继承脚本首次续跑才触发）；trap 已正常释放锁。修复（仅包装脚本，遍历协议未动）：显式判断 `${#args[@]} -eq 0` 分支；`bash -n` 通过。
- seg2：`19:01:26.161Z START kind=traverse startIndex=7185 coveredBefore=7185/9487 pid=77201` → `19:01:39.144Z READY`（servedAppSha 同、initial rows 3877 renders 9 loadMs 2197）→ `19:20:03.072Z SEGMENT 2 END start=7185 end=9486 badThisSeg=0 loopWallMs=681560 endPromptOpen=true covered=9487/9487` → `19:20:03.747Z FINAL ok=true ... checks=9/9`，node rc=0，wrapper LOCK released 03:20:04。
- `segments.jsonl` 6 条：seg1 started/loaded/failed、seg2 started/loaded/ended。`resumability`：segmentsStarted 2、uncleanTerminations []、uncleanCount 0、duplicateFrameRecords 0、badJournalLines 0、journalRecords 9,487、archivedBeforeStart false、segmentFailures 含 seg1 的 websocket 栈。
- 传输层（每段各一份）：`PROXY-SNAPSHOT seg=1/2 {"snapHits":55,"upstreamRequests":171,"distinctSnapshotPaths":37}`（与 R49 的 54/171/36 相比多 1 个快照路径与 1 次命中，因 public 新增 hp-window-drops.json 相关；代理将冻结 snapshot 全树覆盖静态请求，其余上游取数据/贴图）。servedAssets 21 路全部 matchesSnapshot=true（`SERVED_LIST` 同 R49，见脚本）。
- `integrity`：snapshotUnchangedAtFinalize=true、diskEqualsSnapshotAtCapture=true、diskAppEqualsSnapshotAtFinalize=true、allServedAssetHashesMatchSnapshot=true、servedAssetsChecked=21、snapshotProblems=[]。
- `events.jsonl` 9 条：4 条 warning（Canvas2D）+ 5 条 error（502，见 §2）；另有 `proxy-errors.jsonl` 5 条。Network.loadingFailed 为 0、networkFailures []。
- 收尾 `python3 scripts/make_snapshot.py --verify`：460 文件、problems []、ok=true（`logs/snapshot-verify-end.json`）。
- 注：`full-tour.json.timing.wallMs` 为 681,560（仅 seg2 的 loopWallMs；合并逻辑取最后一个 traverse ended 记录，R49 单段时为整段）；`sumSeekMs`/`avgMs` 等为全 9,487 帧之和/均值。实际墙钟以 journal 时间戳与本报告 §1「墙钟」行为准。`timing.resumedSegments=1`、`liveness.rafCallbacksDuringTour=9,554`、`rendersDuringTour=6,163`、`renders0=9`、`rendersEnd=6,172` 均为 seg2（最终段）统计；seg1 相应计数未合并（脚本原行为，未改口径）。

## 4. E6 清单完整性复核

- 命令：`cd playback/game-ui && node scripts/verify-hashes.mjs > work/r51/tour/logs/e6-verify-hashes.log`（03:22:22 CST，exit 0）。解析 `python3 scripts/make_e6_verdict.py` → `results/e6-verdict.json`。
- 输出：`evidence/SHA256SUMS: entries 159, bad 0, missing 0`；`deliverables-sha256.txt: checked total 3476, bad total 0, missing total 0`；`coverage: files=127040; evidence listed=159; deliverables listed=3317; uncovered(non-work)=0`；OK 行出现。
- 清单状态：evidence/SHA256SUMS 16,276 B / sha256 c190bcd4…（mtime 02:12:28）；evidence/deliverables-sha256.txt 428,878 B / sha256 0b38c1e8…（mtime 02:12:28；两清单均在 R49 之后由账本线更新，与 R49 时的 3,475 条/428,758 B 不同）；清单内 `public/app.js` 条目 = 2ec6dd0a… / 426,255 B；清单不含 `work/` 路径，故本线新增的 `work/r51/tour/**` 不进 deliverables 清单、不需登记；本轮只读复核，未改 `evidence/**`。
- 判定：两套清单全部一致（bad 0 / missing 0）且 uncovered(non-work)=0 → PASS，ratio 1.0，score_raw 0.5（权重 0.5，沿用 v2.22 E6 口径）。E6 只证明清单与当前字节一致，不证明视觉/音频保真。

## 5. 与 R49 口径一致性（脚本适配）

源脚本 `work/r49/tour/scripts/{w5_full_tour_r49.mjs, run_tour_r49.sh, analyze_r49.py, make_e6_verdict.py, make_snapshot.py}` 复制为 R51 同名；替换仅：目标哈希/大小（2ec6dd0a / 426255）、目标文字与文件计数（459→460、含 hp-window-drops.json）、轮次号/路径/owner、锁等待参数（seq 900、sleep 4s）、make_snapshot 的 purpose 与路径、EXPECTED/manifest 的 server.mjs 条目（a3062f4e→a235339d，见 §1）。**未改动**：OBSERVE_EXPR、INSTALL_EXPR、seekFrame 调用与观测间隔、drawDelta 定义、journal 字段、resume/finalize 逻辑、9 条 checks 与阈值。新增 `scripts/memory_sampler.sh`（内存采样，仅观测）。wrapper 断点续跑分支的 bash 修复（§3）为唯一逻辑修复，仅使已存在的 resume 功能可用。语法自检：`node --check`、`bash -n`、`py_compile` 通过。

## 6. 文件与哈希

| 文件 | 大小 / sha256（前 16 位） |
|---|---|
| scripts/w5_full_tour_r51.mjs | 53,134 B / a7becbc4b8a9686a… |
| scripts/run_tour_r51.sh | 089ea4ec741790f2… |
| scripts/make_snapshot.py | 94ec6d744dbe2280… |
| scripts/analyze_r51.py | 42f9222a7debfad0… |
| scripts/make_e6_verdict.py | e339368d56f83bc0… |
| scripts/memory_sampler.sh | ab46613c6aabe5fe… |
| results/full-tour.json | 192,376 B（ok=true，9/9 checks） |
| results/full-tour-perframe.json | 187,272 B（count 9487） |
| results/e1a-verdict.json | 2,748 B |
| results/e6-verdict.json | 1,274 B |
| results/final-endstate.json | 5,656 B |
| results/snapshot-manifest.json | 147,572 B（925 条） |
| results/journal/frames.jsonl | 1,636,454 B（9,487 条） |
| results/journal/segments.jsonl | 9,453 B（6 条） |
| results/journal/events.jsonl | 2,527 B（9 条：4 warning + 5 error） |
| 清单（在 game-ui/evidence/） | evidence/SHA256SUMS 16,276 B、evidence/deliverables-sha256.txt 428,878 B |
| results/journal/proxy-errors.jsonl | 675 B（5 条） |
| logs/tour-node.log, tour-progress.log, wrapper.log, wrapper-console.log | 运行日志 |
| logs/e6-verify-hashes.log | 281 B |
| logs/snapshot-verify-start.json / snapshot-verify-end.json | 59 B 级，均 verify=true |

（完整清单见 results/ 与 logs/；`logs/snapshot-hashes.txt` 含 460 快照文件 + 5 服务端/数据文件哈希。）

## 7. 未测 / 边界（不得推论）

- 本轮不是逐帧像素对照（E1b/E4 的像素部分仍 NOT_RUN）；不产生 SSIM 或像素锚点。
- 本轮不是自然连续播放整片，不是帧率证据；每帧一次 seekFrame 后立即查状态。
- 结果只对 2ec6dd0a 的冻结快照（public 460 文件）成立；public 之后若再变，需重测。
- 字体缺「缆」仍存在，属既有字形缺口，不在本轮范围。
- seg2 的 54 个停顿与 5 次 502 已如实记录；其根因未在本轮确定，相关耗时/资源读数应带此注解读取。
- 账本 v2.24 的 E1a/E6 更新与指数计算由账本线/Lead 处理，本线只交读数。

## 8. 复现

```bash
cd playback/game-ui/work/r51/tour
python3 scripts/make_snapshot.py          # 冻结 public → snapshot/ 并写 manifest（先跑）
bash scripts/run_tour_r51.sh              # 锁、内存门槛、快照校验后跑；断点续跑（已覆盖帧视为已覆盖），自动 finalize
python3 scripts/analyze_r51.py            # 从 full-tour.json + journal 派生 e1a-verdict.json
cd ../.. && node scripts/verify-hashes.mjs > work/r51/tour/logs/e6-verify-hashes.log 2>&1
python3 work/r51/tour/scripts/make_e6_verdict.py
python3 work/r51/tour/scripts/make_snapshot.py --verify
```
（重跑会把已有 journal 视为已覆盖并直接 finalize；重测请先把旧 `results/journal` 与 `full-tour*.json` 归档到别处。若需从 7,185 续跑后的完整单段重测，需另行在无其它线活动时整段重跑。）
