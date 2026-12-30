# R49 全量帧遍历（E1a）与清单完整性复核（E6）— 新默认 app.js 0710984e / 424,551 B

内部详细文档。日期：2026-12-28 23:22 开工 → 2026-12-28 23:29:14 起跑 → 2026-12-28 23:29:19 首帧 → 2026-12-28 00:02:31(+CST 为 12-29 00:02:31) finalize → 00:03 清理完成。工作目录 `playback/game-ui/work/r49/tour/`。只读 `playback/game-ui/public/**`，未改 public、未碰 `.git`、未改账本与 `PROJECT-STATUS.md`。

## 0. 结论

- **E1a 在新默认 0710984e（424,551 B）上 PASS**：9,487 帧逐个顺序 seek 全部完成，requested 9,487 / attempted 9,487 / dataOk 9,487 / failed 0 / gaps 0 / completedInOrder true；每帧 `drawDelta ≥ 1`，drawObserved 9,487/9,487（100%），零绘制帧 0；`full-tour.json ok=true`，9/9 checks PASS；`e1a-verdict.json` 判定 PASS、ratio 1.0、score_raw（权重 4）4.0。阈值与 ratio_rule 逐字沿用 v2.22 账本 measured / ratio_rule 文本，未改。
- **E6 在晋升后新默认上独立复核 exit 0**：evidence/SHA256SUMS 159 条 0 bad / 0 missing；deliverables-sha256.txt checked 3,475 条 0 bad / 0 missing；检查合计 3,634 条；coverage files=118,054，uncovered(non-work)=0。清单中 `public/app.js` 条目哈希 = 0710984e… / 424,551 B。`e6-verdict.json`：PASS、ratio 1.0、score_raw 0.5。
- 快照：public 全量 459 文件 / 289,260,049 B 冻结为 `snapshot/`，起跑前、finalize、收尾三次 459/459 与 public 一致；代理实测 21 路静态资源全部 `matchesSnapshot=true`，实服 `/app.js` 哈希 = 0710984e…；与 R45 快照对比**仅 `app.js` 变化**（其余 458 文件与 server.mjs、data/{timeline,map,meta,hud-players}.json 哈希同 R45）。
- 运行时干净：0 exception / 0 console.error / 0 windowError / 0 unhandledRejection / 0 Network.loadingFailed / 无 proxy-errors（无 502）；logEntry 仅 2 条 Canvas2D willReadFrequently warning（非错误）。
- 末帧 9486 自动弹结算提示：open=true、drawn=true、title「游戏回放已完成。」、buttons [返回地图, 离开地图]、frame=9486、drawMs=4.4；终态 frame 9486 / dataFrame 9486 / playing false / timeMs 773,272 / rows 5152 / renders 20,011。
- **E1b、E4 仍 NOT_RUN（0）**：本遍历是顺序 seek，不含逐帧像素对照，也不是自然连续播放整片，不产生像素锚点（结论同 R45 口径）。
- 边界：顺序 seek ≠ 逐像素 ≠ 自然连续播放整片 ≠ 60 fps 帧率证据；seek 耗时为本机无头 Chrome 本轮实测；字体缺「缆」与 R45/R29 相同（既有字形缺口，非本轮新增）。

## 1. 数字表

| 项 | 值 |
|---|---|
| 目标 app.js | `0710984e9dce0c5703478eaa67e9f3f78a562e2023ad2b6fee8c08f759fb0b0e` / 424,551 B |
| 其他关键哈希（与 R45 同） | index.html 68584084…/21,839；app.css 868f40f1…/29,308；ui-fonts.js 10f6f4ed…/14,378；colorlight 8a22c920…/32,653；colorcompose 3f190494…/15,618；audio-music 7f28509e…/16,073；server.mjs a3062f4e…/20,432 |
| 快照 | 459 文件，289,260,049 B（capturedAt 15:27:22Z 左右，`snapshot-manifest.json` 记录）；起跑前/ finalize / 收尾三次一致 |
| 覆盖 | requested 9,487 / attempted 9,487 / dataOk 9,487 / failed 0 / gaps 0 / 0..9486 in order |
| drawObserved | **9,487/9,487 = 100%**；drawDelta 分布 {1:4735, 2:3789, 3:881, 4:80, 5:2}，最小 1，合计 15,286 |
| seek 耗时 avg / p50 / p90 / p95 / p99 / max | **161.2 / 151.6 / 251.6 / 297 / 329.9 / 456.9 ms @ 5830**；ms≥400 共 9 帧，ms≥300 共 413 帧，ms≥200 共 2,958 帧 |
| lastFetch ms p50 / p95 / max | 7 / 88 / 255（最大在 5830） |
| sumSeekMs / wallMs | 1,529,316 ms / 1,991,708 ms（33.20 min）；起跑 23:29:14 → finalize 00:02:31，日历约 33m17s |
| 段 | segmentsStarted 1 / completed 1 / unclean 0；segmentFailures []；duplicateFrameRecords 0；badJournalLines 0；journalRecords 9,487；wrapper 第 1 次调用 rc=0 |
| 管线 rAF / renders | 32,545；8 → 20,011（Δ20,003） |
| 逐帧状态 | frame==dataFrame==i 全部成立；rows 全部 >0；err 全 null；toast 全空 |
| rows min / max / sum | 2,140（i=21）/ 5,811（i=7467）/ 36,650,584；zero 0 |
| heap MB（逐帧）min / 中位 / max | 142 / 244 / 537；终态 used 372.9 MB / total 429.0 MB |
| 页面错误 | exceptions 0 / consoleErrors 0 / windowErrors 0 / unhandledRejections 0 / networkFailures 0；logEntryCount 2（Canvas2D warning，url=colorlight.js 与 app.js） |
| 终态 state | frame 9486, dataFrame 9486, playing false, speed 1, rows 5152, timeMs 773272, chat 115, renders 20011, preset native, debug false, skin afri |
| 资源终态 | ap loadedMeta 503 / failedMeta 0；loadedImgs 27,856 / failedImgs 0；spritesLoaded 79 / spritesFailed 0；missingUi [] |
| fonts | missing ['缆']（与 R45/R29 相同） |
| 环境 | macOS darwin / Node v26.13.1；无头 Chrome `--headless=new --disable-gpu --mute-audio --window-size=1920,1080 --force-device-scale-factor=1`；默认路径无 query |
| 内存（本线采样） | 起跑 free_mb=2,531（门槛 1,700，others=0）；运行中 free_mb 观测最小 64 MB、最大 3,034 MB；headless Chrome 进程 RSS 316–653 MB（98 个采样，`logs/memory-samples.log`）；loadavg 起 4.66 → 终 2.85（3 个 1 分钟区间均值） |
| 锁 | 23:29:13 取得 `work/r49/.chrome-lock`（attempt=1），00:02:32 释放；锁内独占 33m19s |

## 2. 逐帧说明

- journal `results/journal/frames.jsonl` 9,487 条，i 严格 0..9486，单段（seg=1），时间 15:29:19.418Z → 16:02:31.027Z。
- `full-tour.json.bad = []`，无 FRAME-BAD 日志。
- 最慢 10 帧（ms / fetch / rows / draws）：5830 456.9/255/4231/5；8244 427.9/166/5583/4；9032 424.7/174/5276/4；8326 423.7/165/5511/4；7906 417/175/5309/4；5677 416/237/4153/5；7492 403.1/173/5769/4；9005 401.8/165/5230/4；其余见 `full-tour.json.topSlow`（25 条）。慢帧全部有绘制（drawDelta ≥ 4），属取数/求值/绘制耗时，不是失败。
- 与 R45（c377afee）趋势对照：avg 177.12 → 161.2 ms；p50 167 → 151.6；p90 295.7 → 251.6；p95 330.7 → 297；p99 426 → 329.9；max 809.7 → 456.9 ms；wallMs 2,166,299 → 1,991,708（36.1 → 33.2 min）。仅趋势记录，不作归因。
- 与 R45 的 drawDelta 分布对照：R45 {1:4598, 2:3888, 3:926, 4:74, 5:1}；本轮 {1:4735, 2:3789, 3:881, 4:80, 5:2}；两轮均无零绘制。
- 起点/终点：i=0（frame 0）与本轮 9486 均 ok；末帧后自动结算提示与状态见 §0。

## 3. 分段 / journal / 传输层

- 单段一次跑完：seg 1 started 15:29:14.570Z → loaded 15:29:19.315Z → ended 16:02:31.034Z；attemptedThisSegment 9,487、badThisSegment 0、loopWallMs 1,991,708、rafDelta 32,545、rendersDelta 20,003、coveredAfter 9,487。
- 代理 `PROXY-SNAPSHOT seg=1 {"snapHits":54,"upstreamRequests":171,"distinctSnapshotPaths":36}`，与 R45 相同（54 / 171 / 36）。
- servedAssets 21 路全部 `matchesSnapshot=true`（清单同 R45 `SERVED_LIST`：`/`、`/index.html`、`/app.js`、`/app.css`、`/ui-fonts.js`、`/colorpipe.js`、`/colorlight.js`、`/colorcompose.js`、`/colorpresets.json`、`/audio-music*.js`、`/audio-sfx*.js`、`/audio-ui-sounds.js`、`/audio-voice.js`、`/audio-volume.js`、`/audio-engine.js`、`/options-data.js`、`/mainmenu/options/options*.js`）。
- `integrity`：snapshotUnchangedAtFinalize=true、diskEqualsSnapshotAtCapture=true、diskAppEqualsSnapshotAtFinalize=true、allServedAssetHashesMatchSnapshot=true、servedAssetsChecked=21、snapshotProblems=[]。
- `events.jsonl` 仅 2 条 logEntry（warning，非 error）；无 `proxy-errors.jsonl`；无 HTTP ≥400 记录（Network.loadingFailed 0）。
- 收尾 `make_snapshot.py --verify`：459 文件、0 problems、ok=true（`logs/snapshot-verify-end.json`）。
- 注：`full-tour.json.timing.calendarElapsedMs` 为 null，系 finalize 的阶段合并把 `startedAt` 覆盖丢失（R45 原脚本同款行为，未改口径）；起止时间以 journal segments.jsonl 与 `logs/wrapper.log` 的 23:29:13 → 00:02:32 为准。

## 4. E6 清单完整性复核

- 命令：`cd playback/game-ui && node scripts/verify-hashes.mjs`（23:27:29 CST，CPU only，2.11 s，exit 0）。日志 `logs/e6-verify-hashes.log`，计时 `logs/e6-verify-hashes.time`，清单元信息 `logs/e6-manifest-meta.txt`；解析结果 `results/e6-verdict.json`（脚本 `scripts/make_e6_verdict.py`）。
- 输出：`evidence/SHA256SUMS: entries 159, bad 0, missing 0`；`deliverables-sha256.txt: checked total 3475, bad total 0, missing total 0`；`coverage: files=118054; evidence listed=159; deliverables listed=3316; uncovered(non-work)=0`；`OK: all hashes match and all deliverables/evidence are covered`。
- 清单状态：evidence/SHA256SUMS 16,276 B / sha256 686c84d1…（mtime 12-28 23:21）；deliverables-sha256.txt 428,758 B / sha256 b7b33b6c…（mtime 12-28 23:21）；清单内 `public/app.js` 条目 = 0710984e… 424,551 B；清单不含 `work/` 路径（grep 计数 0），故本线新增的 `work/r49/tour/**` 不影响 deliverables 清单，也不需登记。
- 判定：两套清单全部一致（bad 0 / missing 0）且 uncovered(non-work)=0 → PASS，ratio 1.0，score_raw 0.5（权重 0.5，沿用 v2.22 E6 口径）。E6 只证明清单与当前字节一致，不证明视觉/音频保真。
- 本轮只读复核，未改 `evidence/**`；重算清单与否由 Lead 决定。

## 5. 与 R45 口径一致性（脚本适配）

源脚本 `work/r45/tour/scripts/w5_full_tour_r45.mjs`（sha256 045d9ac6…）复制为 `work/r49/tour/scripts/w5_full_tour_r49.mjs`。用「把哈希/大小/轮次号归一化后逐行 diff」核对：除以下 5 处文字/目标更换外**无任何逻辑差异**：

1. `EXPECT_APP_SHA` → 0710984e…、`EXPECT_APP_BYTES` → 424551；`EXPECTED.snapshot/app.js` 同步（其余 EXPECTED 项哈希复核未变：index/app.css/ui-fonts/colorlight/colorcompose/audio-music/server.mjs/data/timeline.json）。
2. targetLabel / e1a.note / 首条 check 名称中的目标哈希与大小文字（424551 B、R48 speed-merge promoted default）。
3. 文件头加一行 R49 说明注释。
4. make_snapshot.py：purpose 文本与轮次号；目标拷贝路径改为 `work/r49/tour/snapshot`、manifest 写入 `work/r49/tour/results/`。
5. analyze_r49.py / run_tour_r49.sh：轮次号与路径（锁 `work/r49/.chrome-lock`、日志/结果路径、owner=r49-tour）。
- **未改动**：OBSERVE_EXPR、INSTALL_EXPR、seekFrame 调用与该脚本既有的 ≥60 ms 观测间隔（脚本本身没有额外固定 sleep，逐帧由 CDP 往返节拍决定，与 R45 同）、drawDelta=ST.renders 后减前、per-frame journal 字段、resume / finalize 逻辑、各阈值与 checks 内容（9 条全部原样）。
- 脚本语法自检：`node --check`、`bash -n`、`py_compile` 均通过；临时 `__pycache__` 已删。

## 6. 文件与哈希

| 文件 | sha256（前 16 位）/ 大小 |
|---|---|
| scripts/w5_full_tour_r49.mjs | 9fb229c1cb75e33f… / 52,891 B |
| scripts/run_tour_r49.sh | f4b658c2446aaeba… |
| scripts/make_snapshot.py | 7673e7d726a23447… |
| scripts/analyze_r49.py | 0e3d58f7e6dbdcb4… |
| scripts/make_e6_verdict.py | f8f650e13f111b46… |
| snapshot/app.js | 0710984e9dce0c57… / 424,551 B |
| results/snapshot-manifest.json | 146,970 B（459 snapshot + 459 public + 5 服务端/数据文件） |
| results/full-tour.json | 189,522 B（`ok=true`，9/9 checks） |
| results/full-tour-perframe.json | 186,896 B |
| results/e1a-verdict.json | 2,505 B |
| results/e6-verdict.json | 1,274 B |
| results/final-endstate.json | 5,665 B |
| results/journal/frames.jsonl | 1,636,078 B（9,487 条） |
| results/journal/segments.jsonl | 4,520 B（started/loaded/ended 共 3 条，无 final-verify） |
| results/journal/events.jsonl | 681 B（2 条 warning） |

（完整清单见 results/ 与 logs/；`logs/snapshot-hashes.txt` 含 459 快照文件 + 5 服务端/数据文件哈希。）

## 7. 未测 / 边界（不得推论）

- 本轮不是逐帧像素对照（E1b/E4 的像素部分仍 NOT_RUN）；不产生 SSIM 或像素锚点。
- 本轮不是自然连续播放整片，不是帧率证据；每帧一次 seekFrame 后立即查状态，帧间节奏由 CDP 往返决定。
- 结果只对 0710984e 的冻结快照成立；public 之后若再变，需重测。
- 字体缺「缆」仍存在，属既有字形缺口，不在本轮范围。
- 账本 v2.23 的 E1a/E6 更新与指数计算由账本线/Lead 处理，本线只交读数。

## 8. 复现

```bash
cd playback/game-ui/work/r49/tour
python3 scripts/make_snapshot.py          # 冻结 public → snapshot/ 并写 manifest（先跑）
bash scripts/run_tour_r49.sh              # 锁、内存门槛、快照校验后跑单段，自动 finalize
python3 scripts/analyze_r49.py            # 从 full-tour.json + journal 派生 e1a-verdict.json
cd ../.. && node scripts/verify-hashes.mjs > work/r49/tour/logs/e6-verify-hashes.log 2>&1
python3 work/r49/tour/scripts/make_e6_verdict.py
python3 work/r49/tour/scripts/make_snapshot.py --verify
```
（重跑会把已有 journal 视为已覆盖并直接 finalize；重测请先把旧 `results/journal` 与 `full-tour*.json` 归档到别处。）
