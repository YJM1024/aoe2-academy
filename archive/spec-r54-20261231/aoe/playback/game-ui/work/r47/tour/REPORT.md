# R47 自然连续播放全片验收（E1b）— 内部详细报告

日期：2026-12-28（CST 20:46 起跑，21:03 全片自然播放结束，21:23 补充对照完成）。工作目录 `playback/game-ui/work/r47/tour/`。只读 `playback/game-ui/public/**`（经冻结核对快照），未改 public、未碰 `.git`、未改账本与阈值。默认路径（无 query）、真实 CDP 鼠标点击播放按钮、页面内从未调用 seekFrame。

## 0. 结论

- **E1b 未通过、仍记 NOT_RUN（0 分）**。本轮做完了「默认路径自然连续播放全片」的实际执行与关键事实记录，但没有取得可签收的 9,487 帧逐像素回归证据；按既有门槛（「9,487 帧逐像素对比通过 + 默认自然连续播放全片通过并签章」）不能判定通过。未改任何阈值或口径。
- **自然连续播放本身是通的**：默认 URL 装载冻结快照后，真实点击开始，从第 0 帧播放到第 9486 帧（末帧），耗时 780.8 s（时间线长度 773.1 s 的 1.010 倍），无异常、无报错、无网络失败，末帧自动弹出结算提示并停在该帧。9 项自然播放检查全过（`results/fullplay.json` checks 9/9）。
- **逐像素对照不成立的原因已定位到观察方法层，而非复刻逻辑层**：同一帧的纯 seek 画面与自然播放画面无法直接逐像素比较——自然播放的锚点截图在拍摄瞬间页面已推进数帧（CDP 截屏耗时），且自然播放时镜头存在平滑跟随（`cam` 落后于轨道 `track`），而 seek 直接把镜头对齐到轨道。递推验证：在 8000 帧一带自然播放的 `cam` 与 `track` 同时观测到相差最多约 446 屏幕像素（`results/cam-trace.json`：`frame=7999` `cam u=195.88` vs `track u=187`，换算屏幕位移水平 426 px、垂直 133 px）。
- **一致的地方**：帧 0 自然播放起始图与 seek 图逐字节相同；自然暂停后（静置）与同帧 seek 图只差 0.0345%（仅按钮悬停面）；末帧结束画面与 seek 9486 只差 0.6757%（最大差 50，散点状，目检内容一致）。三个自然暂停样本（106 / 506 / 1009）在把鼠标移开后与 seek 同帧图逐字节相同（`hover-check.json`：nohover 面 = seek 图 sha；hover 面 = natural-paused 图 sha）。说明**暂停后画面与 seek 一致；差异来自播放中的镜头与截屏时点**。
- 未改 public（app.js 仍 `c377afeeb2c9…`，459 文件快照起止一致），无候选、无开关。

## 1. 数字表

| 项 | 值 |
|---|---|
| 目标 | R44 默认（app.js `c377afeeb2c9ea0b3c71c3d094d17d7232c7d6aaf29a8d8f798cdded14fe9f99` / 419,757 B） |
| 快照 | 459 文件；起跑 `integrity.snapStart`、收尾 `snapEnd` 均 ok；public 与快照同 sha |
| 载入 | 默认 URL，无 query；ready=true，frame=0，frameCount=9487，preset=native，debug=false，paused，loadMs 2064 |
| 起动 | 真实 CDP 鼠标点击 `#btn-play` 中心（rect x=78,y=1036.5,w=35,h=35）；之后 playing=true；play 期间 `seekCalls=0` |
| 全片播放 | phaseWallMs **780,828**；时间线 124 → 773,272 ms（773,148 ms，1.010×） |
| 显示帧 | framesShown **6522**，missingFrames 2965；skipHistogram {1:3771, 2:2537, 3:209, 4:3}；nonMonotonic **0** |
| 相对墙钟滞后 | 样本 3299：p50 1 帧 / p90 2 / p95 3 / max 4（p50 114 ms，p95 200 ms，max 296 ms；zeroLag 316） |
| 渲染 | rAF 约 10.3 次/s；末态 renders 7480、raf 7633 |
| 内存 | heap 138.9–468.9 MB；rss 1901–3650 MB；末态 heap 323.1 MB |
| 页面错误 | exceptions 0、console.error 0、window error 0、unhandled rejection 0；console 仅 6 条 warning（Canvas2D）；无 HTTP ≥400、无 loadingFailed |
| 末态 | frame=9486，dataFrame=9486，playing=false，interpT=0，timeMs=773,272，rows>0 |
| 结算提示 | open=true，drawn=true，title「游戏回放已完成。」，buttons [返回地图, 离开地图]，结束时 3 ms 绘出；之后 4 s 及再点播放后仍停 9486、playing=false（`postEnd`） |
| 9 项检查 | **9/9 ok**，`fullplay.json.ok=true` |

## 2. 阶段与证据

### Phase A　默认路径自然连续播放全片（`w5_fullplay_r47.mjs`）

- 起止：13:01:14Z 点击 → 13:02:29Z 检测末帧。结果 `fullplay.json`；逐次状态 `samples.jsonl`（3300 条）；帧变化 `transitions.json`（6522 条）；进度日志 `logs/fullplay-progress.log`。
- 8 个锚点截图（按墙钟目标帧，拍到的是页面当刻显示帧）：`play-0100 / 0500 / 1000 / 2000 / 4000 / 6000 / 8000 / 9486-end`，另有 `-post4s`、`-restart-1p5s`、`play-0000-initial`。
- 播放完成后自动结算并停住；点击「重新播放」后仍停在 9486（未复位），属现有行为，记录备查。

### Phase B　同帧纯 seek 对照（`seek_extra_r47.mjs`）

- 用只读快照 + 全新无头 Chrome 逐个 `api.seekFrame(f)` 后静置截图：0 / 103 / 500 / 1002 / 2001 / 4003 / 6001 / 8001 / 9486。
- 对照（`shot-compare.json`）：

| 对照 | 差异像素% | maxAbs | 说明 |
|---|---|---|---|
| 自然起始 play-0000-initial vs seek-0000 | 0 | 0 | sha 相同 |
| play-0500 vs seek-0500 | 1.9677 | 255 | 世界零星单位/一处建筑与一行界面数字；非同一时刻可解释 |
| end play-9486-end vs seek-9486 | 0.6757 | 50 | 散点，内容一致 |
| natural-paused-0106/0506/1009 vs seek 同帧 | 0.0345 | 18 | 仅按钮悬停面；移开鼠标后逐字节相同 |
| anchor play-0100（显示 103）vs seek-0103 | 0.2977 | 212 | 已对齐真实显示帧 |
| anchor play-1000（显示 1002）vs seek-1002 | 84.153 | 242 | 镜头平滑滞后 |
| anchor play-2000（显示 2001）vs seek-2001 | 1.3832 | 248 | — |
| anchor play-4000（显示 4003）vs seek-4003 | 5.9084 | 250 | 镜头滞后 |
| anchor play-6000（显示 6001）vs seek-6001 | 7.0712 | 236 | 镜头滞后 |
| anchor play-8000（显示 8001）vs seek-8001 | 83.5825 | 255 | 镜头大幅移动后滞后 |

- 锚点截图对应的真实显示帧来自 `fullplay.json.phaseA.anchors`（每个锚点 pre/post 状态），最早的对齐已用 `bestmatch` 复核（例如 1000 的锚点图与 seek-1005 仅差 1.77%，与 1002 差更大，说明拍摄时页面又前进了几帧）。

### Phase C　暂停/继续与 hover 归因（`w5_fullplay_r47.mjs` phaseC + `hover_check_r47.mjs`）

- 自然播放中分别请求在 100 / 500 / 1000 处暂停，实际停在 106 / 506 / 1009；`dataFrame==frame`、`playing=false`、`interpT=0`。
- 三个暂停样本与 seek 同帧的差异都落在 `[64,1022,93,1051]`（按钮区），0.0345%、max 18 → 是鼠标仍悬停在暂停按钮上导致的 Hover 面。
- `hover_check_r47.mjs` 用无头 Chrome：把指针移到按钮上截得 hover 图（sha 与 natural-paused 相同），移到别处截得 nohover 图（sha 与 seek 同帧相同）。三帧全部一致 → **暂停态画面与 seek 同帧逐字节一致**。

### 镜头滞后取证（`cam_trace_r47.mjs`、`natural_probe_r47.mjs`、`seek_extra_r47.mjs`）

- `cam-trace.json`：自然播放中每 ~50 ms 读 `api.getCameraState()`（`cam` 当前值、`track` 目标值）。28 个样本里 9 个 `cam≠track`；最大世界偏移 11.65 单位（frame 7999 `du=8.88, dv=2.77`）。换算屏幕位移最大 446 px（frame 7999：dx=426, dy=133）。8001 时又回到 0。
- 7000 帧后段镜头一次大跳（camera.json 7980→7981 从 `[117.66,-30.66]` 到 `[189,-6]`），之后 7994–7999 出现连续拖尾（du 2→5.68→7.25→8.88，帧间隔有跳帧）。
- `seek-extra.json`：对 7978/7981/7985/7988/7995 等逐个纯 seek 截图；锚点图 play-8000 与其中任何一张都不匹配（最小 rmse 25.9，远高于匹配阈值），因为它既不是 `track` 位置也不是任何单帧的 cam 位置，而是截屏时页面已推进数帧后的中间态。
- 用 `app.js` 现有 `camSmoothArrive/camFollowTarget/camTimedAdvance` 逻辑对 `transitions.json` 6522 次显示帧做离线递推（临时脚本口径，不入库）：全片 384 个显示过渡有滞后（lag>1），p50 0、p95 1.76、max 16.3；8000 附近的递推与观测一致（7983 du −8.7，7997 du 7.6）。**说明滞后是自然播放的平滑跟随在页面渲染节拍下的正常表现，与 seek 的瞬时对齐不同**；这不证明自然播放行为本身正确或有错——原版引擎的镜头平滑规则与页面帧节奏是否一致尚未取得对照证据，列为未证边界。

## 3. 判定与边界

- E1b 门槛含「9,487 帧逐像素对比通过」+「默认自然连续播放全片通过并签章」。本轮只拍 8 个锚点 + 9 个 seek 对照，且这些锚点因镜头滞后/截屏时点无法作为逐像素回归样本 → **E1b 不通过，记 NOT_RUN（0）**。不改任何阈值。
- 自然连续播放全片这半项：全片跑通、无错、真实时间一致、末帧结算提示出现。**「通过并签章」需要签章，未签**；同时全片播放时显示帧 6522/9487（约 31% 的帧因渲染节拍被跳过，只渲染到某帧而不逐帧显示），这是否满足「播放可做显示插值」的验收口径由 Ledger/Lead 判，本线不自行定。
- 未做：全片 9,487 帧逐像素参考对比（无参考源）；原版引擎镜头平滑行为的对照；GPU/真机。
- 复现：`node scripts/w5_fullplay_r47.mjs`（Phase A/C）、`node scripts/seek_extra_r47.mjs`、`node scripts/hover_check_r47.mjs`、`node scripts/cam_trace_r47.mjs`、`node scripts/compare_pngs.mjs`。全部只用冻结快照与本机无头 Chrome，占用 `work/r47/.chrome-lock` 串行互斥。
