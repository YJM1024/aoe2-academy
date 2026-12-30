# R40 精灵精确路径默认化 · 报告

- 日期：2026-12-28（CST，03:00–03:17）
- 范围：在 R39 缓存候选（`work/r39/sprites-cache/candidate-app.js`）基础上，把精确精灵路径（原 `?r38=1`）改为默认开启，并在空闲主机上复测默认 / 精确 / 候选三条路径。
- 约束遵守：只写 `playback/game-ui/work/r40/sprites-default/`；`playback/game-ui/public/` 未改动（app.js 仍 `0e12652b268ea8ce…`）；未提交 git；未启动原版游戏或 Capture Age；临时 Chrome profile 与 bench 缓存已清理并记入 `work/CLEANUP-LOG.md`。

## 0. 结论（先行）

1. **候选成立**：`cand/app.js` 仅改 1 行开关（精确路径默认开启，`?r38=0` 回退旧近似路径；缓存默认开，`?r39cache=0` 仍可关）。候选无参数运行与 public `?r38=1` 在 18 帧真实锚点上逐像素相同（0 差异像素，18/18 帧）；候选 `?r38=0` 与 public 默认路径同样逐像素相同（0 差异），回退开关有效。
2. **性能门通过**：本机空闲（load 4–7）复测，候选无参数稳态 59.96 / 59.98 / 60.00 fps（30s、60s×2），与 public 默认（60.00）和 public `?r38=1`（60.00）持平；绘制耗时 7.13–7.47 ms/次，低于 public 默认 7.96–8.22 ms，与精确路径 7.12–7.23 ms 同量级。缓存稳态占用约 15.4 MB（峰值约 18.1 MB），零逐出。
3. **建议**：把 `cand/app.js`（或 `cand/app.patch`）作为下一版 public 的候选。它让正式默认路径使用有引擎依据的 1:1 原始 L 层合成，不再进入近似式；且不降帧。是否晋升由 Lead 按其流程定。遗留边界见 §4。

## 1. 改了什么

### 1.1 候选文件

- `cand/app.js` = `cand/candidate-app.js`（sha256 `09bedd17a19dd7be41af…`，394781 B，`node --check` 通过）
- `cand/base-app.js` = 当前 public app.js 副本（sha256 `0e12652b268ea8ce…`）
- `cand/app-v0-r39.js` = 改动前（R39 缓存候选）副本
- `cand/app.patch` = 相对 `snap/app.js`（即 public app.js）的统一补丁，1 个 hunk；已在临时副本上以 `patch -p0` 干净应用并得到上述 sha256
- `cand/snap-r40/` = 候选快照目录：app.js 为候选，其余静态文件是指向 `snap/*` 的符号链接；`snap/` 是 public 的完整副本（app.js 与 public 相同，逐文件 sha 校验）
- `scripts/bench.mjs`：沿用 `work/r39/merge/scripts/bench.mjs`，仅新增 `--post-eval '<js>'`（after 快照后执行，结果写入 `report.postEvalResult`），用于读取候选页面内 `window.__GAME_UI__.state.r39c` 的缓存命中统计
- `scripts/capture.mjs`：沿用 r39 版，仅把 `SNAPS` 改为本目录的 `snap` 与 `cand/snap-r40`
- `scripts/specs18.json`、`scripts/transport.mjs`、`scripts/diff_shots.py`：原样复用

### 1.2 唯一的逻辑改动（app.js 第 4445 行附近）

原（public，r38 默认关）：

```js
ST.r38Exact = ['1', 'true', 'on', 'yes'].includes(String(q.get('r38') || 'off').toLowerCase());
```

改（候选，r38 默认开）：

```js
/* R40: the cached exact sprite path is the default. ?r38=0 restores the legacy approximate layers (trial fallback only). */
ST.r38Exact = q.get('r38') === null ? true : ['1', 'true', 'on', 'yes'].includes(String(q.get('r38')).toLowerCase());
```

行为：无 `r38` 参数 → 精确路径（使用 raw SLD L 层：player 全分辨率 mask + shadow 全分辨率层，走 R39 缓存）；`?r38=0`（以及 `off/no/false`）→ 旧近似路径，与 public 默认一致；`?r38=1` 等 → 同原语义。`?layers=off|main|none` 的优先级不变。R39 缓存逻辑（`r39Conf / r39C / r39Invalidate / r39PlayerCrop / r39ShadowCrop` 与两处命中分支）原样保留，未改动预算默认值（32 + 32 MiB）或缓存键。旧的上方注释（"OFF by default" 等历史说明）保留未动，仅开关行更新；如晋升建议顺手同步注释文字，不影响行为。

### 1.3 为什么不再继续优化

空闲主机复测显示三条路径都稳定在 60 fps，瓶颈不在精灵合成（候选绘制 7.1–7.5 ms < 16.7 ms 帧预算）；r39 报告中的达不到 60 是机器被其他任务占满（load 20–90）所致，本轮 load 4–7 下全部 60.00。故不再做脏区重算 / 离屏 worker / 命中判定去分配等改动——没有证据表明需要它们，改动越大风险越高。若未来在更慢硬件或更复杂场景上需要余量，§4 的两条低风险方向可再评估。

## 2. 基准数字（多轮）

环境：同一回放、headless Chrome（`--headless=new`，GPU 开启，ANGLE Metal Apple M1 Pro）、1920×1080、dpr 1、简体中文；`bench.mjs --mode headless --sample-ms 0`，播放前 gotoFrame(1200) 并等资源；稳态跳过前 5 秒。每条皆为独立 Chrome 进程、串行执行（一次仅一个 Chrome，`R30_MIN_FREE=200`）。全部运行 consoleErrors 为 0、逐 5 秒桶 fps ≥59.8、稳态间隔 p50 16.7 / p90 16.7 / p99 16.8 ms、无 >50 ms 帧。

| 运行 | 程序 | 查询参数 | 播放窗 | 稳态 fps | 稳态最小/最大间隔 ms | 绘制 ms/次（含小地图） | 小地图 ms/次 | 系统 load 起→播放前→止 | 宿主 CPU 占用 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| r40-base-default-30s | public | 无（近似默认） | 30 s | 60.00 | 16.5 / 16.8 | 7.958 | 1.855 | 5.92→5.40→5.76 | 39.1% |
| r40-base-r38-30s | public | `?r38=1`（精确） | 30 s | 60.00 | 16.5 / 16.8 | 7.116 | 1.805 | 5.38→5.17→7.68 | 46.2% |
| r40-cand-default-30s | 候选 | 无 | 30 s | 59.96 | 16.5 / 33.3 | 7.129 | 1.827 | 4.54→4.01→5.47 | 41.7% |
| r40-cand-default-60s-r1 | 候选 | 无 | 60 s | 59.98 | 16.5 / 33.3 | 7.226 | 1.823 | 5.20→5.13→6.72 | 35.7% |
| r40-cand-default-60s-r2 | 候选 | 无 | 60 s | 60.00 | 16.5 / 16.8 | 7.472 | 1.835 | 6.72→5.75→5.37 | 47.6% |
| r40-base-r38-60s | public | `?r38=1`（精确） | 60 s | 60.00 | 16.5 / 16.8 | 7.230 | 1.865 | 5.26→4.53→5.08 | 41.7% |
| r40-base-default-60s | public | 无（近似默认） | 60 s | 60.00 | 16.5 / 16.8 | 8.219 | 1.854 | 5.08→4.45→4.46 | 41.4% |

- 实际绘制帧数/秒：候选 59.93–59.99，public 精确 59.96–59.98，public 默认 59.96–59.99（30 s 窗 1798–1799 次，60 s 窗 3598–3600 次）。
- 候选的 33.3 ms 单帧为一次 v-sync 漏拍（稳态 1498–2998 个间隔中出现 1 次；同一帧绘制耗时仍 7 ms 量级），p99 仍 16.8 ms；r2 60 s 无漏拍。候选 60s-r1 的每 5 s 桶为 [60,60,60,60,59.8,60,60,60,60,60,60,60]，r2 与两条 60 s public 基线全为 60（各有一桶 60.2）。
- 首帧/首次命中不在稳态窗内；缓存重建计入绘制耗时但单次仅 1.06 ms（玩家，191 次合计 201.9 ms）与 0.51 ms（阴影，424 次合计 215.9 ms），不构成卡顿。
- 进程树 RSS（MB，afterSeek→afterPause→afterGC）：候选 r1 1651→1867→1751，r2 1652→1458→1420；public 精确 1661→1926→1810；public 默认 1637→1836→1762。同量级，未见显著额外开销。说明：afterPause 为暂停后 500 ms 读数，含暂停重绘，跨进程可比性有限，仅作参考。
- 原始记录：`results/r40-*.json`，日志 `logs/bench-*.log`。JSON 内含 `inputs.query`、`inputs.appSha256`、`perf.raf.observedFpsSteady`、`perf.raf.buckets`、`render.trueDrawMsPerDraw`、`loadavgAtStart/BeforePlay/AtEnd`、`consoleErrors`。

### 2.1 缓存命中（候选 60 s，播放结束 `--post-eval` 读取）

| 运行 | 玩家命中 / 未命中 | 玩家缓存字节（峰值） | 阴影命中 / 未命中 | 阴影缓存字节（峰值） | 逐出 / 绕过 |
| --- | --- | --- | --- | --- | --- |
| 60s-r1 | 138,032 / 191 | 5.12 MB（6.05 MB） | 600,881 / 424 | 10.25 MB（12.07 MB） | 0 / 0 |
| 60s-r2 | 138,835 / 189 | 5.12 MB（6.05 MB） | 604,275 / 422 | 10.25 MB（12.07 MB） | 0 / 0 |

命中率 99.86% 以上；稳态占用约 15.4 MB，峰值 18.1 MB（含被淘汰前峰值），远低于 32+32 MiB 默认预算；无逐出。默认预算无需上调。

## 3. 像素一致性证据

方法：`scripts/capture.mjs`（沿用 r39 的状态正确捕获：暂停帧走 api.seekFrame + 手动镜头；播放帧经 CDP 真实点击播放按钮并冻结 rAF）对 18 个真实帧锚点 `hd-01…hd-18`（8 播放态 + 10 暂停态）截图 1920×1080，全部 `ok:true`、18/18 帧、控制台错误 0、异常 0。逐帧用 RGBA `ImageChops.difference` 统计（`diff-shots` 逻辑，PIL 在 r39 的 `tools/pylib` 下运行）。

| 对照 | 查询参数（候选/基线） | 差异帧数 | 差异像素总数（18×1920×1080） | 最大通道差 | 结果 |
| --- | --- | --- | --- | --- | --- |
| 候选默认 vs public `?r38=1`（精确路径） | 无 / `?r38=1` | 0/18 | **0** | 0 | `results/diff-r40-18.json` |
| 候选 `?r38=0` vs public 默认（近似路径） | `?r38=0` / 无 | 0/18 | **0** | 0 | `results/diff-r40-r38off-18.json` |
| 候选默认 vs public 默认 | 无 / 无 | 18/18 | 5,320,679 | 233 | 同文件，证明默认路径确实由近似换成了精确 |
| public 默认 vs public `?r38=1` | 无 / `?r38=1` | 18/18 | 5,320,679 | 233 | 同上（与上一行一致） |

- 截图：`shots/base-r38on/base-hd-*.png`（public 精确）、`shots/cand/cand-hd-*.png`（候选默认）、`shots/base/base-hd-*.png`（public 默认）、`shots/cand-r38off/cand-hd-*.png`（候选回退）。
- 捕获报告：`results/capture-base-r38on-18.json`、`capture-cand-default-18.json`、`capture-base-default-18.json`、`capture-cand-r38off-18.json`；哈希 base `0e12652b268ea8ce…`、cand `09bedd17a19dd7be…`，`servedAppMatchesDisk:true`。
- 结论：候选默认输出与 R39 已验证的精确缓存路径逐像素同源；近似默认与精确的 5.32M 像素差异被整体消除。

## 4. 未证边界与遗留问题

1. 覆盖面：仅一个回放、一个镜头/缩放（gotoFrame(1200) 起）、1920×1080、dpr 1、简体中文、headless Chrome（GPU 开）。未覆盖其它地图、缩放级别、界面缩放、更长时段、窗口/真机显示（真机有合成器 vsync 差异，帧率门槛以 Lead 的门禁口径为准）。
2. r39 报告已列的缓存键边界沿袭未改：键为 主图 URL + 队伍颜色 + 裁切矩形，依赖遮罩 URL 由主图页 + 颜色唯一决定；失效仅由 `apRelease(url)` 触发（依赖页面 URL 内容不可变）。当前数据布局下未发现反例；若未来布局变更需补键/补失效。
3. 逐出路径正确性仅 r39 在 1 MB 预算、18 帧验证过（0 差异）；本轮 0 逐出，未重测。
4. 陈旧注释：app.js 4470 行附近及 `apLayerImagesFor` 内仍写 "OFF by default" / "opt-in trial switch" 的历史说明。建议晋升时一并改为现状描述（纯注释，不影响已测字节；若改注释则候选 sha256 变化，需要重算 §1.1 哈希并重验补丁）。
5. 本轮未改代码去进一步降低开销（无需）：空闲主机上精确缓存路径 7.1–7.5 ms 绘制耗时，≤16.7 ms 帧预算的约 45%。若未来遇到更慢机器，优先可做：缓存命中路径把 Map.get + delete/set 的 LRU 刷新改为不重排（v8 Map 稳定迭代序无需刷新）、把 key 字符串拼接改为按页嵌套 Map 避免每帧字符串分配——两者都不改变像素与可观察行为，但需要新基准证明收益，本轮无此证据故未做。
6. load 记录：本轮系统 load 1 分钟均值 4.0–7.7，期间有 r40-gate 等其它任务在部分时段运行（我与其约定互斥：我的全部 bench 在 03:14:20 前完成，其后才轮到它）；跨时段数字仍只宜作同量级比较，同一轮内的三条路径互为对照。

## 5. 晋升建议

Lead 可将 `cand/app.js`（`cand/app.patch` 基线为 public app.js `0e12652b268ea8ce…`）作为默认开启精确精灵路径的候选：1 行逻辑改动 + 保留 R39 缓存；18 帧与 public `?r38=1` 0 差异、回退 `?r38=0` 与 public 默认 0 差异；空闲主机 30/60 s 稳态 59.96–60.00 fps（pass ≥58 fps 门），绘制耗时 7.1–7.5 ms/次低于 public 默认 8.0–8.2 ms；缓存占用约 15.4 MB 且零逐出。若 Lead 还需按自己的门禁在更多时段复测，`results/r40-*.json` 与 `REPORT.md` §2 可直接引用。
