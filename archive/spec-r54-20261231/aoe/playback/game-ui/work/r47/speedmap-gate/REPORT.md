# R47 speedmap-gate 自测报告（页面级，默认关候选）

日期：2026-12-28　线：r47-speedmap-gate　目录：`playback/game-ui/work/r47/speedmap-gate/`
候选来源：`work/r46/hud-residual/cand/speedmap/{app.js,index.html}`，本线已原样复制到 `cand/`（sha256 与 R46 候选一致）；`public/` 只读未改（app.js 仍 c377afeeb2c9…，419757B）。全程 headless，共享锁 `work/r47/.chrome-lock` 串行占用，临时 profile 每次用完即删（`tmp/` 0 字节）。

## 1. 结论

- **候选页面级自测通过，可以并入但保持默认关（`?speedmap=1` 才启用）。** 启用后原版四档 0.5×/1×/4×/8× 真实生效，四条速度按钮的槽位、时钟标签、倍率与 R46 引擎依据一致；非法值全部被拒；结束提示、进度显示、暂停/恢复、截图一致性与内存/性能均无新问题。
- **不建议现在就默认开启。** 原因不是本候选引入的问题，而是现有回放时间轴在 2× 以上存在显示帧与数据帧脱节的固有限制（见 §5，旧对照集 `?speedfit=1` 同样存在，公开版本无任何速度可用故未暴露）。默认开启会把用户直接放进一个高频但画面停滞的 4×/8× 模式。建议默认开启前置条件：另立一项修复 2× 以上播放时的数据帧推进/插值路径（R30-TIME 架构问题），或先只开放 1× 并对其余档位做处理。最终由 Lead 决定。
- 旧 `?speedfit=1` 对照集、默认 URL、`?speedmap=0`、`?speedmap=true`、双开关并存的行为全部符合预期；19 对截图逐字节一致。

## 2. 场景与操作

`scripts/capture_speedmap.mjs`（正式采集，结果 `results/capture-speedmap.json`；比对 `results/screenshot-compare.json`）：私有静态服务器分别挂 public 与 cand（`scripts/private-server-speedmap.mjs`，只读），八个场景：
cand-default、cand-speedmap0、cand-speedmaptrue、cand-speedmap1、cand-speedfit1、cand-both1、public-default、public-speedfit1。
每场景记录：初始/按钮点击矩阵、API 取值矩阵、截图（f0/f1200/f5000 暂停静态）、每档速度 3.2–4.5 s 播放测量、暂停/恢复、结束提示（1× 或设置速度）、重启行为、12 s 性能窗。采集前后对 public 与 cand 全部文件做 sha256 比对：`public_unchanged=true`、`cand_unchanged=true`。全场景无 console error、无 exception、无 HTTP≥400、无网络失败。

## 3. 按钮与取值（四档映射正确，非法输入拒绝）

- `?speedmap=1`：四槽 slow/normal/fast/faster → 0.5/1/4/8，时钟标签 0.5×/1×/4×/8×；`#speed-group` 调试按钮同样受映射约束；`SPEED_SLOT_ENGINE` 与 R46 引擎依据（idx0 0.5 / idx1 1.0 / idx2 4.0 / idx3 8.0，FASTREPLAY 选项关时 16× 不可用）一致。
- API setSpeed 接受 0.5/1/4/8（数字串 '4'/'0.5' 亦接受）；2、3、16、0.25、1.5、0、-8、'abc'、null 全部被拒并保持原值。
- cand-default、cand-speedmap0、cand-speedmaptrue、public-default：所有值被拒，保持 1，四槽全部高亮 normal、时钟 1×（默认 URL 行为不变）。
- cand-speedfit1、public-speedfit1：仍为旧对照集 [0.5,1,2,4,8]。
- cand-both1（`?speedmap=1&speedfit=1`）：speedmap 优先，[0.5,1,4,8]；f0 截图与 cand-default f0 逐字节一致（双开关不影响画面）。
- 与基线/开关对照共 19 对截图全部 identical=true、ssimGray=1、diffPixels=0：default cand vs public（f0/f1200/f5000）、`?speedmap=0`/`?speedmap=true` vs cand-default、`?speedmap=1` 的 1× 与 public 同帧、`?speedfit=1` 的 cand vs public、both1 f0 vs default、public 上 `?speedfit=1` f1200 vs default。

## 4. 实际播放节奏（测得倍率与内容推进）

| 场景 | 设定 | 实测（内容增量/墙钟） | 数据帧滞后（暂停瞬间 frame−dataFrame） | 插值激活采样 | 结论 |
|---|---|---|---|---|---|
| cand-speedmap1 | 0.5× | 0.482× | 0 | 24/25 | 正确 |
| cand-speedmap1 | 1× | 0.962× | 0 | 16/17 | 正确 |
| cand-speedmap1 | 4× | 3.863× | 253 帧 | 1/19 | 内容速度正确，显示数据滞后 |
| cand-speedmap1 | 8× | 7.734× | 525 帧 | 0/19 | 内容速度正确，显示数据滞后 |
| cand-speedfit1（旧集） | 0.5/1/2/4/8× | 0.487/0.959/1.938/3.873/7.764× | 0/0/117/240/497 | 25/17/1/1/0 | 同样存在滞后 |
| cand-default / public-default | 1× | 0.953× / 0.967× | 0 | 16+/17 | 正常 |
| public-speedfit1 | 1× | 0.963× | 0 | 15/16 | 正常 |

- 实测倍率定义为结束暂停时的 timeMs 增量 ÷ 墙钟增量；各档相对设定统一下偏 −4.7%～−3.0%（含暂停与调度开销），4×/8× 内容推进确实是 1× 的约 4/8 倍。挂钟帧率 4×≈75 帧/s、8×≈151 帧/s。
- 暂停后 `dataFrame` 在 1 s 内追上 `frame`（4×：1107→1107，renders +5，frameMoved 0；8×：1214→1214），恢复后继续推进。public 的 4× 行为完全一致（1000→1002 滞后）。
- 1× 到达帧后暂停：cand-speedmap1 f1142、cand-default f1143、public-default f1143；**每个场景 reached 截图与再定位（seekFrame 同帧）截图 sha256 逐字节相同**；cand-default 与 public-default 的 f1143 截图完全一致。说明：速度候选启用后，通过真实 1× 播放到达的帧画面与静态序一致，暂停后显示的就是该帧本身。
- 1× 播放中（未暂停）用 CDP 抓的 mid-play 截图与静止帧对照（`probe_midplay_hybrid`）：与当时 `frame` 的静止帧 SSIM：cand 4× 0.419、cand 8× 0.412、public 4× 0.416；与当时 `dataFrame` 的静止帧 SSIM：cand 4× 0.402、cand 8× 0.693、public 4× 0.692。不是任何一帧的静止画面。这与既有 R30-TIME 显示插值（帧间 row 位置插值）的设计相合：播放中画面是手绘的中间态，暂停才恢复精确帧。**此项不是 speedmap 引入，属既有显示插值行为**，记录边界即可。

## 5. 2× 以上 dataFrame 落后的原因（诊断，非候选引入）

- `results/probe-highspeed-lag.json`（scripts/probe_highspeed_lag.mjs）：4× 时 `/api/frame` 请求约 64 次/s、p50 4.3 ms、p90 24–27 ms，平均每次 275 KB；8× 约 66 次/s、p50 4.8 ms、p90 24–26 ms、283 KB/次。1× 时 21 次/s、p50 2.4 ms、p90 3.6 ms、267 KB/次。播放中每秒发出约 64 次帧请求 ≈ 帧率，**但 dataFrame 始终停在初始帧（1001/1002）**。
- `results/probe-debug-showframe.json`（`cand-debug/app.js` 插桩副本，仅作诊断、不提交）：4× 下 32 次 `showFrame` 调用（帧>1000）中 31 次 fetch 返回时 `ST.frame` 已前进 1–2 帧，`token !== showFrame.token || ST.frame !== f` 的守卫把它们全部丢弃（accepted=0）；到暂停后无新 tick，最后一次 fetch 才落地，dataFrame 追上。机制：`app.js` 的 showFrame 对每个目标帧 `++token`，慢于 tick 的响应全部作废，而动画只画最近一次成功的数据帧（1000），故 4×/8× 播放中“数据帧”不前进；`interpActive()` 还要求 `ST.dataFrame===ST.frame`，因此插值在 >1× 也几乎不激活。
- 上述是 R30-TIME 既有架构在 >1× 下的固有限制：旧 `?speedfit=1`（public 与 cand）同样存在（public 4×：dataFrame 1000，maxLag 138；2×：1004，lag 63）。**不在本轮修改范围（不改 public/cand），仅如实记录为默认开启的前置风险。**

## 6. 结束提示、进度与重启

- `?speedmap=1` 4×：从 f9434 起播落到 9486（timeMs 773272），playing=false，dataFrame=9486，结束提示 open=true drawn=true、标题“游戏回放已完成。”、按钮“返回地图”“离开地图”，DOM 时钟 00:12:53、帧 9486 / 9486、seekValue 9486、stageClass end-open。8×：从 f9382 起同样落到 9486，提示正常。
- public-default 1×：从 f9473 起落到 9486，同提示。
- 从结束状态调用 `api.play()`：frame →0、playing=true，但 end 弹窗仍开（endOpenBefore/After 均 true），700 ms 后暂停时 4× 前进了 49 帧、8× 98 帧、1× 12 帧。**这是 public 既有行为**（API 绕过模态弹窗，未发现候选引入差异），仅记录，不在本轮处理。
- 结束截图：`shots/cand-speedmap1-end-4x-f9486-1920x1080.png`、`…-end-8x-…`、`shots/public-default-end-1x-f9486-…`；4× vs 8× SSIM 0.999588（差异为时钟数字），4× vs public 1× SSIM 0.998215（差异在时钟/统计文字等 UI 文本），画面主体一致。

## 7. 性能与内存

- 12 s 性能窗（f1000 起 1×）：cand-default / cand-speedmap1 / public-default 的 framesAdvanced 239/239/237，contentRateVsWall 0.99/0.989/0.985，单次 trueDraw 83.55/85.63/85.55 ms，legacy 81.54/83.46/83.38 ms，minimap 2.02/2.18/2.16 ms，draw 次数 126/123/123，rAF 帧时间戳帧率 10.53/10.27/10.31 帧/s。二者同级、无回退（±2% 属测量波动）。
- 原生对象/内存占用无新增结构（候选仅换常量与取值）。采集时 Chrome 堆无异常：错误列表全空。注：采集环境可用内存偏低时由 wrapper 的内存闸门控制（MIN_FREE 1700）；采集开始时 free 约 64 MB、available ≈ 10.9 GB、compress-free 62%。

## 8. 改哪条规则 / 依据 / 开关 / 回退 / 是否建议默认

- 规则：HUD-F-09-06 回放速度四档倍率（原版引擎 ReplayButtons 写入速度索引，倍率分派 0.5/1/4/8；16× 仅在 FASTREPLAY 选项开时可用）。候选只改数值与允许集合，不改渲染/UI 逻辑。
- 依据：R46 `work/r46/hud-residual/REPORT.md` §2；本报告 §3–§6 页面级观测。
- 开关：`?speedmap=1`；默认关；`?speedfit=1` 旧对照集保留；两者同时给时 speedmap 优先。
- 回退：不传或 `?speedmap=0` 时逐字恢复现有行为；撤销即删除开关分支或保持默认关。
- 建议：**并入候选、默认关**；等 2× 以上 dataFrame/插值路径修复后再评估默认开启。此建议与 R46 一致，本线补齐了页面级自测。

## 9. 已证 / 未证边界

- 已证：四档点击/API/时钟标签、非法值拒绝、默认与旧集回归、1× 静态截图一致、19 对截图逐字节一致、暂停 settle、4×/8× 结束提示、性能同级、无异常。
- 未证：4×/8× 播放过程中逐帧像素（画面是插值中间态且数据帧滞后，无法与本轮静态帧口径对齐）；真实长时自然播放的稳定性（由 tour 线覆盖）；Windows 原版实机听感/手感（由 Lead 安排对照实验）。仅 headless，非桌面实机。
- `4×/8×` 播放中 dataFrame 滞后、`api.play()` 不清 end 弹窗均为既有限制，**不因速度候选消除，也不作为候选缺陷**，但后者应列入默认开启前的修复项。

## 10. 产物清单

- 报告：`REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`
- 候选：`cand/app.js`、`cand/index.html`（与 R46 `cand/speedmap/` 逐字节一致）；`cand-debug/` 为诊断插桩副本，不作为候选
- 脚本：`scripts/capture_speedmap.mjs`、`compare_all.mjs`、`compare_png.mjs`、`reach_play_1x.mjs`、`probe_highspeed_lag.mjs`、`probe_midplay_hybrid.mjs`、`probe_debug_showframe.mjs`、`run_gate.sh`、`private-server-speedmap.mjs`
- 结果：`results/capture-speedmap.json`、`screenshot-compare.json`、`reach-play-1x.json`、`probe-highspeed-lag.json`、`probe-midplay-hybrid.json`、`probe-debug-showframe.json`
- 日志：`logs/*.log`；截图：`shots/`（63 张 1920×1080）
