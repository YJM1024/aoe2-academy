# R31 性能与稳定性复核：新默认（app.js d4f90dd4）

工作目录：`playback/game-ui/work/r31/wave1/r31-perf/`（父任务 r31-perf，Lead=lead）。本报告只读复核 `playback/game-ui/public/`，未改动任何生产文件、未提交 git、未碰 54420 服务。

## 1. 结论（给 Lead）

- **性能：新默认达到 60 fps，显著优于 R29 基线。** 在被测机保持唤醒的有效条件下，N=9 次短基准稳态 fps 中位数 **60.00**（59.96–60.00），每次 trueDrawMs 中位数 **8.117 ms**（8.074–8.203）；对比 R29 基线（fps 中位 47.23、trueDrawMs 中位 15.812），约 **+27% fps、−49% 每帧绘制耗时**。即使不用唤醒断言、把系统休眠干扰计入，9 次原始中位也有 54.81 fps / 9.541 ms，仍高于基线。
- **稳定性：120 s 真实默认连续播放无异常。** 帧从 1200 推进到 3583（2383 帧、内容时钟 119.936 s），与 9487 帧锚点时间表逐帧核对完全一致；稳态 60 fps，rAF 间隔最大 16.8 ms（无卡顿）；console error 0；资源加载失败 0；音频模块就位、音乐按默认关闭且无报错；整段进程内存无单调增长。
- **必须先说明的测试条件问题：** 本轮测试时段这台机器处于合盖/空闲状态，macOS 反复进入 Maintenance Sleep（休眠）。第一次 N=9 与第一次 120 s 运行被休眠打断（页面 rAF 停止、挂钟时间多于内容时间），数据不可直接与 R29 比。已用同一脚本在保持唤醒（caffeinate -dims）条件下重跑干净的 N=9 与 120 s，报告以唤醒组为主口径，并保留原始组作为对照。R29 基线本身也有同类干扰（r1–r3 有 300 ms 级 rAF 缺口），其“干净子集 r4–r9”中位为 46.41 fps / 15.88 ms，唤醒组同样明显更优。

## 2. 方法

- 快照：把 `public/` 下 12 个前端文件（app.js、app.css、index.html、ui-fonts.js、colorpipe.js、colorpresets.json、audio-music.js、audio-music-data.js、audio-sfx.js、audio-voice.js、audio-engine.js）复制到 `snapshot/` 并记 `snapshot/SHA256SUMS.txt`。app.js = d4f90dd494f63cdb23527f5361e6596fb07b20818a466a52c86f88784d783e5c（304116 B）。复核时再次确认 snapshot 与 public 逐文件 sha256 相同。
- 脚本：`scripts/bench-r31.mjs` 由 R29 的 `bench-gpu.mjs` 复制改造，仅三处改动：① 快照代理覆盖全部 12 个文件（R29 只覆盖 4 个）；② 额外记录 console.warn；③ 每个内存检查点附加音频模块状态（musicState、SFX/MUSIC/VOICE 全局是否就位、voice.audio.log 最近 20 条）。其余与 R29 同：自起 `server.mjs --port 0` 上游 + 本地代理（仅替换快照文件），自有临时 profile 的 `--headless=new` Chrome，1920×1080、DPR 1、GPU 开（无 --disable-gpu）、`--mute-audio`、`--autoplay-policy=no-user-gesture-required`；seek 到帧 1200 (+apReset +cameraReset +waitAssets)，1x 播放 `--play-ms`，rAF 探针 + interp trace(2959)，10 s 采样一次内存，暂停后 GC 采样。一次只跑一个 Chrome，脚本 finally 关闭 Chrome/proxy/上游并删除临时目录（tmp 累计 1.1 G 为结束进程后残留的 profile/cache，已确认无 Chrome/服务残留；`pgrep -fl --headless=new` 为空）。
- 运行方式：`scripts/run_n9_awake.sh`（caffeinate -dims 整个循环持有，N=9 次顺序执行），`node scripts/bench-r31.mjs --label r31-long120-awake --mode headless --play-ms 120000 --sample-ms 10000`（同样持有 caffeinate）；原始组为 `scripts/run_n9.sh` 与 `--label r31-long120`（无 caffeinate）。代理变量全部 unset、NO_PROXY=127.0.0.1,localhost。
- 机器：macOS arm64，10 核，32 GB，Node v26.13.1，Chrome ANGLE Metal Renderer Apple M1 Pro。测试期间主机有其他任务在跑，loadavg 约 7–17；所有运行都记录 loadavg 与主机 CPU 百分比。
- 分析：`scripts/analyze-r31.py` 读 `results/r31-gpu-r*.json` 生成 `results/summary.json`；唤醒组由内联脚本汇总为 `results/summary-awake.json`。帧推进与时间表核对：用 `data/timeline.json` 的 frameTimes 计算 内容时间→期望帧 与实际帧对比。

## 3. 数据

### 3.1 唤醒组 N=9（主口径）：`results/r31-gpu-awake-r1..9.json`、`results/summary-awake.json`、`logs/run-n9-awake.log`

| 指标 | 中位 | 最小 | 最大 |
|---|---|---|---|
| 稳态 fps（5 s 后） | **60.00** | 59.96 | 60.00 |
| 全程 fps | 60.00 | 59.95 | 60.03 |
| rAF 间隔 p50 / p90 / p99 (ms) | 16.7 / 16.7 / 16.8 | — | 单次最大 33.2（仅 r6 一次） |
| trueDrawMs/次（含小地图） | **8.117** | 8.074 | 8.203 |
| minimapMs/次 | 1.817 | 1.806 | 1.831 |
| draws/s | 59.96 | 59.95 | 59.98 |
| 播放窗口 rAF 数/绘制数（30 s） | 1799 | 1799 | 1800 |
| 帧推进（每次） | 599 | 599 | 599 |
| 内容推进 ms | 29942 | 29942 | 29942 |
| 页面窗口 ms | 30003.6 | 30000.4 | 30009.6 |
| 主机 CPU%（播放窗口） | 59.5 | 53.6 | 68.3 |
| activePaintRate（2959 号单位） | 0.9994 | 0.9956 | 1.0 |
| console error / warn | 0 / 0 | — | — |

- 每次播放窗口约 30.00 s（挂钟 30.005–30.014 s），无休眠缺口；`logs/power-awake-window.txt` 显示 23:32:09–23:32:35 两次 Maintenance Sleep 只落在 `caffeinate` 启动前/启动早期（23:32:42 之后无休眠），23:38:41 的 Entering Sleep 是循环结束 caffeinate 释放后的正常空闲。
- 每次帧推进 599 帧均与时间表完全一致（内容时间 29942 ms）。
- 音频：每次 checkpoint 均显示 `__R30_SFX__`、`__R30_MUSIC__`、`__VOICE__` 就位；music `enabled:false`、`plays:0`、`error:null`；voiceLog 空；`failedImgs:0`、`failedMeta:0`。默认路径不触发任何音频播放，故同样没有音频错误。
- 对比 R29 基线：fps 47.23 → 60.00（+27.0%）；trueDrawMs 15.812 → 8.117（−48.7%）；R29 无休眠污染子集 r4–r9：fps 46.41、15.88 ms，对应 +29%、−49%。trueDraw 预算占 16.7 ms 帧格从 R29 的 ~95% 降到 ~49%，首帧余量充裕。小地图耗时从 R29 中位 1.638 ms 略升到 1.817 ms（占 trueDraw 约 22%）。

### 3.2 原始组 N=9（无唤醒断言，受休眠打断，仅作对照）：`results/r31-gpu-r1..9.json`、`results/summary.json`、`logs/run-n9.log`

- 中位：fpsSteady 54.81（52.05–59.00），trueDraw 9.541 ms（8.152–11.37），activePaintRate 0.9939，draws/s 55.17，主机 CPU 71.1%。
- 机制证据：`logs/power-raw-n9-window.txt` 记录同一 23:13–23:19 窗口内 21 次 Entering Sleep；每次播放的 rAF 间隔出现约 300–500 ms 的缺口（每次 1–2 个），导致页面窗口只有 13.3–22.8 s（挂钟 30 s），帧推进随之变少（265–455 帧）；内容时间与帧推进仍与时间表逐项一致，证明是页面被系统挂起而非播放逻辑出错。console error 0、音频模块同样正常。
- 因此这组 54.81 fps 是“被休眠扣分”的下界，不代表新默认真实能力；后续比较请以 3.1 为主。

### 3.3 120 s 真实默认连续播放（唤醒组，主口径）：`results/r31-long120-awake.json`、`logs/run-long120-awake.log`、`shots/r31-long120-awake-end.png`

- 挂钟 120.015 s，页面窗口 120.0105 s（两者一致，说明整段无休眠挂起）；实际播放 120 s：**rAF 7200 次、绘制 7200 次、59.99–60.00 fps**；rAF 间隔 p50/p90/p99 = 16.7/16.7/16.8 ms，**最大 16.8 ms，无 >16.8 的间隔**。
- 帧推进：1200 → 3583（**+2383 帧**），内容时钟 60132 → 180068 ms（**+119.936 s**）；与 `data/timeline.json` 的期望帧完全一致（期望 2383）。
- 绘制：trueDraw 8.418 ms/次（legacy pre-minimap 6.641 ms + 小地图 1.776 ms），与 N=9 的 8.117 ms 接近（长跑略高约 3.7%）。
- 错误：consoleErrors `[]`、consoleWarnings 无；`failedImgs 0 / failedMeta 0`、`ST.error` null。
- 内存（RSS 为 Chrome 进程树合计 + 页面 JS heap）：
  - afterLoad 1327.3 / afterSeek 1386.2 / prePlay 1359.0 MB；
  - 播放中 RSS 1677 → 1794.5（20 s）→ 1655（30 s）→ … → 1581.7（110 s）→ afterPause 1626.5 → afterGc 1474.8 MB：**在 30 s 后平台期上下波动、无单调增长**；JS heap 随 GC 在 42.7–68.6 MB 间锯齿波动，afterGc 35.27 MB。
  - 图片像素缓存 pixelsMB 46.5 → 47–48 MB，峰值 48 MB 全程不涨；evicted 0；failedImgs 0。loadedImgs 计数随播放累计到 3532（这是加载次数/缓存条目计数，不是常驻内存；pixelsMB 与 RSS 已显示常驻不涨）。
  - DOM nodes 在 1200–3900 间随 HUD 刷新波动（GC 后 1207），无泄漏迹象。
- 音频：music enabled=false、plays 0、seeks 0、error null（默认关闭，musicInit 仍就绪）；SFX/MUSIC/VOICE 三个全局 API 就位；voiceLog 空；未出现任何 audio error。全程 `--mute-audio`，属无声测量，不代表听感验收。
- 主机 CPU 66%（renderer 95 s + GPU 69 s / 120 s），loadavg 8.23 → 8.40。

### 3.4 附加：音乐预览开关（`?music=1`）短跑验证（非默认路径，仅证模块不报错）：`results/r31-music-preview.json`、`logs/run-music-preview.log`

20 s、1200→1600 帧（400 帧与时间表一致）、60 fps、trueDraw 7.938 ms、consoleErrors 0。music `enabled:true`、readyState 4、曲目 A→B 切换 2 次、seeks 209、plays 0（seek 驱动，非重新 play）、error null；voiceLog 空。证明音频模块在开启预览时也能正常切换音轨且不报错。注意：该预览本身是“近似”实现（源码自注 PREVIEW/approximate，仅 `?music=1` 开启），不在默认路径，是否符合规范由音频线负责。

### 3.5 休眠干扰的原始 120 s（无 caffeinate）：`results/r31-long120.json`、`logs/run-long120.log`

- 挂钟 126.5 s、页面窗口 97.7 s；rAF 5310 次、帧 1200→3133（+1933，与内容时间 97.452 s 时间表一致）；期间出现 9 次 ~300–500 ms 间隔（周期 ~12 s，与 macOS Maintenance Sleep 周期一致）与 27 次 active=false 的插值回退（休眠唤醒后重新对准），随后恢复正常、无报错。trueDraw 10.07 ms、fps 54.49。该组证明：即使被系统挂起，播放器恢复后能重新对齐到真实帧、不丢错误；但不能用来评估真实吞吐。

## 4. 风险与限制

1. **本机测试窗口处于合盖/空闲状态**，macOS 定期 Maintenance Sleep 对任何无唤醒断言的长跑都有干扰；后续回归务必在测试前检查 `pmset -g assertions | grep -i prevent` 或持有 `caffeinate -dims`，否则 fps 会被低估、帧推进变少。这是测试条件限制，不是新默认的缺陷。
2. **主机有其他任务并行**（loadavg 7–17、主机 CPU 55–89%），绝对数值有噪声；但因为新默认帧余量很大（8.1 ms / 16.7 ms），即使在原始受扰组仍高于基线。建议不把本轮当作“与 R29 同条件绝对排名”，而是“同方法、同机器、更优且接近 60 fps”。
3. **无头/静音条件**：所有运行为 `--headless=new --mute-audio`，没有真实听感与 GPU 呈现采样（无 headed 可见窗口）；音频只核对了模块状态/无错误，不代表音效实际发声验证。
4. **单一场景**：只测了 seek 到帧 1200 起的 30 s 与 120 s 默认 1x 连续播放，未做 9487 帧整场遍历、变速（2x/4x/8x）、跳转序列或 HUD/统计/菜单等交互路径。整场遍历可作为下一步。
5. 120 s 长跑 RSS 在中段曾到 1794 MB 后回落（GC 后 1475 MB），未见单调增长；但 120 s 不足以排除极慢泄漏，建议整场遍历时继续按 10 s 采样观察 RSS/pixelsMB。
6. `activePaintRate` 一栏在本脚本沿用 R29 旧口径（要求 2959 号单位在相邻帧中有坐标，x 非空），本次 120 s 中段后该单位消失于帧数据，导致该旧口径数值降到 0.3078；**不是插值失效**：同一 trace 中 `active` 标志 7200/7201 次为真、look 存在 7200/7201 帧。评估插值请用 `active` 与 `look` 比例（0.9999 / 0.9999），勿引用旧 `activePaintRate` 作为回退率。
7. R29 基线当时的 loadavg 也偏高（r1 2.94 → r9 9.91），其自身也有 3 次受扰；本报告同时给出全量中位与干净子集对比，结论方向一致。

## 5. 原始数据路径清单

- 脚本：`scripts/bench-r31.mjs`（改造自 R29，另存 `scripts/bench-r31.orig.mjs`）、`scripts/analyze-r31.py`、`scripts/run_n9.sh`、`scripts/run_n9_awake.sh`
- 快照：`snapshot/`（12 文件，`snapshot/SHA256SUMS.txt`）
- 唤醒组 N=9：`results/r31-gpu-awake-r1..9.json`、`results/summary-awake.json`、`results/awake-rows.json`、`logs/run-n9-awake.log`
- 原始组 N=9：`results/r31-gpu-r1..9.json`、`results/summary.json`、`logs/run-n9.log`
- 120 s：`results/r31-long120-awake.json`、`results/r31-long120.json`、`logs/run-long120-awake.log`、`logs/run-long120.log`
- 音乐预览：`results/r31-music-preview.json`、`logs/run-music-preview.log`
- 冒烟：`results/r31-smoke.json`
- 系统休眠/唤醒证据：`logs/power-awake-window.txt`、`logs/power-raw-n9-window.txt`（由 `log show --predicate 'process == "powerd"'` 提取）
- 截图（1920×1080）：`shots/r31-gpu-awake-r1..9.png`、`shots/r31-gpu-r1..9.png`、`shots/r31-long120-awake-end.png`、`shots/r31-long120-end.png`、`shots/r31-music-preview.png`、`shots/r31-smoke.png`（各次 sha256 相同 = b328de0b…，seek 后固定帧画面）
- 基线：`playback/game-ui/work/r29/perf/results/summary.json`（及 r29-gpu-r*.json）
