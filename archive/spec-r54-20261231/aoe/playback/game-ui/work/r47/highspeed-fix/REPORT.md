# R47 highspeed-fix 报告：倍速播放的显示追赶（FASTCATCH 候选）

日期：2026-12-28　目录：`playback/game-ui/work/r47/highspeed-fix/`　状态：候选完成、默认关闭（`?fastcatch=1`），未改 `public/`。

## 1. 结论

`?speedmap=1&fastcatch=1` 打开后，4×、8× 播放中画面始终是真实、已载入数据的完整帧：画面帧号与数据帧号在全部采样点上一致（旧路径差 253–614 帧），暂停后画面不再继续追赶（旧路径暂停后仍差 257–670 帧），中途截图与同一帧的静止重绘几乎一致（4× 灰度 SSIM 0.99905，8× 0.99477；旧路径 8× 为 0.457），1× 以及关闭开关时的默认路径完全不受影响（1× 截图与 public 逐字节相同，`interpActive` 仍为 5–6）。暂停/继续、播放中改速、播放中寻址、自然播到末帧停止、从末帧重播均已实跑通过，无控制台错误、无失败请求。

依据与边界：本候选只改显示调度，不新增也不引用任何未经证实的原版规则。时间到帧、暂停/寻址用精确帧、离线用浏览器时钟按交付倍速推进播放，沿用既有规范 ST-06/20/25（见 `work/p1-spec/p1-state/SPEC-FINAL.md`）。倍速数值本身来自 R46 speedmap 候选（引擎倍速表 0.5/1/4/8），本线未改。原版游戏在高倍速下是否跳帧、如何跳帧没有拿到规范依据，因此本报告只说明「播放器按墙钟推进到最新已载入帧」，不声称与原版逐帧一致。`?speedmap=1` 与本候选均为默认关闭的候选开关，正式版本是否及何时打开由 lead 决定。

## 2. 候选改动（`cand/app.js`，相对 `public/app.js` 见 `results/cand-vs-public.diff`，105 行）

- 新增 `FASTCATCH`（`?fastcatch=1`）、纯函数 `fastcatchDecide(g)`、`fastcatchInvalidate()`、`fastcatchRequest(f)`；`cand/index.html` 与 public 相同，未改。
- `tick()`：只在大倍速且开关打开时走新分支。决策表：非播放/≤1×/开关关 → 照旧 `showFrame(target)`；目标等于当前帧 → 不动；已有一个帧在飞 → 跳过（`wait`）；否则 `fastcatchRequest(target)`。旧分支保持原样（若关着开关，旧行为完全不变；原 `if (f !== ST.frame) showFrame(f)` 改写成 `else if (f !== ST.frame) showFrame(f)`，逻辑一致）。
- `fastcatchRequest(f)`：`fastcatchInvalidate()` 后取序号 `seq = ST.fcSeq`，`ST.fcWant = f`，`ensureFrame(f).then(...)` 回调里若 `seq === ST.fcSeq && ST.playing` 则清 `fcWant` 并 `showFrame(f)`（帧已在 `frameCache`，`showFrame` 在一个微任务里同步提交 `ST.frame`、`ST.dataFrame`、`ST.rows`），所以 `frame` 与 `dataFrame` 一起前进，不会出现「新镜头的相机配旧帧数据」。
- 取消：`showFrame()` 开头（显式显示任何帧都取消追赶）、`setPlaying()` 开头（暂停/恢复）、`tick()` 末帧停止分支、`setSpeed()` 开头都调用 `fastcatchInvalidate()`。序列号让迟到的响应对不上号而作废；`ST.fcWant` 在 `catch` 时也清空。
- 插值：`showFrame` 中的 `interpLookaheadFor` 与 `tick` 中的 `interpT/interpLookaheadFor` 块仅在 `!(FASTCATCH && ST.speed > 1)` 时执行——高倍速下不用 1× 的帧间混合，画面只显示真实帧；1× 时 `ST.speed > 1` 为假，插值照旧。
- 单测：`scripts/unit_fastcatch_guard.mjs`（vm 抽取真实源码的 `fastcatchDecide`，24 条全过：决策表 + 旧守卫模拟 + 候选状态机模拟）。

## 3. 实跑证据（全部 headless Chrome 1920×1080，共享锁 `.chrome-lock` 已释放，临时 profile 已删）

探针：`scripts/probe_fastcatch.mjs`（core / fit1x / freeze / perf 模式）、`scripts/probe_lifecycle.mjs`、`scripts/probe_whichframe.mjs`；结果在 `results/`，日志在 `logs/`，截图为 1920×1080 PNG。

### 3.1 主探针（`results/probe-fastcatch.json` 现存 perf 模式结果；core 与 fit1x 的数值在 `logs/probe-core.log`、`logs/probe-fit1x.log`）

| 场景 | 倍速 | frame−dataFrame 最大 / 均值 / 零数（每 180ms 采样） | 暂停时差 / 暂停 250ms 后 | 要求耗时（p50） | 渲染次数 / 采样数（interp 命中） | 截图对比同一帧静止图（灰度 SSIM） |
|---|---|---|---|---|---|---|
| cand `?speedmap=1` 旧路径 | 4× | 145 / 66.1 / 1 | 257 / 0 | 64.5 次/秒，4.3ms | — | 0.4289（对照 dataFrame 0.4019） |
| cand `?speedmap=1&fastcatch=1` | 4× | **0 / 0 / 8** | **0 / 0** | 4.6 次/秒，2.2ms | — | 0.3978（与 8→1204 瞬时截图，截屏时已再前进） |
| cand `?speedmap=1&fastcatch=1` | 8× | **0 / 0 / 8** | **0 / 0** | 5.1 次/秒，2.8ms | — | 0.9509（同上，瞬时截图时已再前进） |
| public `?speedfit=1` | 4× | 123 / 54.3 / 1 | 232 / 0 | 65.8 次/秒，4.4ms | — | 0.4126（对照 dataFrame 0.4025） |

- `perf` 4 秒长窗（不截屏）：旧路径 4× 实际 3.888×、8× 7.801×，期间 frame−dataFrame 最大 301 / 614、均值 126 / 277，暂停后差 329 / 670（暂停 250ms 内归零，因为暂停后 showFrame 重画当前帧）；FASTCATCH 4× 3.707×、8× 7.442×，frame−dataFrame 最大 0 / 0，暂停后 0 / 0，`?/api/frame` 请求 4.6–4.8 次/秒（旧 57.8–58.5），heapPeak 约 795MB（旧约 630MB；未证实为泄漏，见 3.4）。
- `?speedfit=1&fastcatch=1` 2× 也有效（`logs/probe-fit1x.log`：lag 全 0，截图 SSIM 0.9647），即此路径对任意 >1× 的 allowed speed 生效，不限于 4/8。
- 1× 等价（`logs/probe-fit1x.log`）：cand `?speedmap=1&fastcatch=1` 1× 与 cand 默认、public 默认的帧前进（1000→1031 / 1031 / 1030）、请求频率（约 21/s）、插值命中（5–6）一致；`freeze` 模式 0 / 1200 / 5000 帧截图五个场景（public、cand 默认、cand fc、cand speedmap、cand speedmap+fc）**逐字节哈希两两相同**（2651399 / 3106757 / 3403595 字节，sha256 前缀 a7d82717 / 14dd070b / 5076e5b1），说明开关关、1× 开都不改画面。

### 3.2 生命周期（`results/probe-lifecycle.json`，日志 `logs/probe-lifecycle.log`）

`?speedmap=1&fastcatch=1`：
1. 4× 播放 → 暂停：暂停前后 frame=dataFrame（1047），暂停后不变；继续后 1065/1065；8× 播放 1119/1119。
2. 播放中把 8× 改成 1×：下一采样 1215/1215，仍播放，无卡死。
3. 非法倍速 1.5 被 `setSpeed` 拒绝（速度仍为 8）。
4. 暂停状态下寻址 2000 → 精确 2000/2000；4× 播放中寻址 3000 → 立即到 3000/3000，`playing` 变 false（与原逻辑一致：寻址即暂停）；再播放 3008/3008。
5. 自然播到末帧（`logs/probe-lifecycle.log` 第二次运行，从 9434 帧以 4× 播放）：最终停在 9486/9486，`playing=false`，结束画面已绘制（endOpen true，note 空），截图 `shots/life-cand-fc-end-4x-f9486.png`。
6. 全过程控制台错误 0、异常 0、HTTP≥400 为 0、网络失败 0。

### 3.3 播放中画面究竟是哪一帧（`results/probe-whichframe.json`，日志 `logs/probe-whichframe.log`）

逐帧比对方法：播放到 ≥某帧时**不暂停**截屏，立刻暂停，记录截图前后的 frame（`pre`/`post`），再把 `pre.frame−3 … post.frame+3` 的每一帧用 `seekFrame` 静止重绘并截图，与播放中截图逐像素/SSIM 比对。若播放中画面是混合或错位图，应找不到接近的静止帧。

| 场景 | pre / post（截屏前后） | 最接近的静止帧 | 灰度 SSIM | 差异像素数（占全屏） | 次近帧 |
|---|---|---|---|---|---|
| cand fc 4× | 1164 / 1231 | 1186 | **0.999049** | 1923（0.093%） | 1185：0.995114 |
| cand fc 8× | 1156 / 1308 | 1199 | **0.994768** | 11068（0.534%） | 1196：0.4737 |
| 旧路径 8× | 1172 / 1297 | 1198 | 0.45672 | 1748613（84.33%） | 1236：0.4404 |

结论：FASTCATCH 播放中屏幕上是单一真实帧（4× 与最接近的静止帧只差 0.09% 像素，8× 差 0.53%），处在 `pre` 与 `post` 之间，不是「最新目标帧」——因为时钟在截图/停下过程中仍在前进，当时已载入的最新帧就是 1186 / 1199；暂停后 `paused` 帧立即补到当时时钟位置（1247 / 1308，8× 本来就是 1308）。残余差异集中在顶部几段细小的界面条带（y≈85/310–315/372–377/390–430），逐像素对比两图可见内容和位置一致、只有极少量像素不同，推测为滚动/悬停/动画类界面或抗锯齿的瞬时差异，未再深究；不声称逐字节相等。
旧路径 8× 的截图与任何真实静止帧都差 84% 像素，与旧实现「相机已到新目标、地形/单位仍是旧数据」的缺陷吻合。

### 3.4 内存

`probe-whichframe` 每个场景新建浏览器：空闲（GC 后）约 155MB → 停止播放并 GC 后约 139MB（4×、8× 都是 139MB，低于空闲值）；旧路径 8× 停止后 GC 为 157MB。**候选在暂停后未保留起跑期间的内存**。`probe-fastcatch` 的 `heapPeak`（不强制 GC 的 `usedJSHeapSize` 峰值）FASTCATCH 约 790MB、旧路径约 630MB：差值可能来自候选每次 `showFrame` 新分配 `ST.rows`/地形对象而 GC 节奏更慢，也可能是帧缓存保留；本次只测了峰值未做泄漏归因。若要确认可加一次强制 GC 前后的差值序列（未做，属可选）。

## 4. 与规范的关系（逐条）

- ST-06（时间到帧取不晚于目标的最后一帧；alpha 只用于播放显示插值；暂停/寻址/步进用精确帧）：高倍速下 tick 读的是墙钟目标、取最新**已载入**帧显示，暂停/寻址/步进用精确帧，符合；1× 仍走原路径。
- ST-20（离线用浏览器时钟推进属离线等价物）：不变。
- ST-25（寻址/步进精确，播放时允许显示插值）：不是新的引擎规则；本候选在高倍速关闭 1× 帧间混合（不再对看不见的帧做插值），保留 1× 的插值。
- ST-22（加速改交付速度不改帧内容）：候选不改数据/内容，只改显示哪些真实帧。
- 未发现原版游戏高倍速播放的丢帧/追赶规则可引（R30-TIME 报告与 SPEC 均无）；报告只说「播放器按墙钟推进并只显示已载入帧」，不声称原版也如此。

## 5. 未做 / 留给 lead 的决定

1. **没有接入默认路径，也没有改 `public/`**：候选需要 `?speedmap=1&fastcatch=1` 两个开关同时打开才生效（`?speedfit=1&fastcatch=1` 下 2× 也生效）。R46 建议 speedmap 默认关；本候选不替 lead 决定是否合入及默认值。
2. 高倍速下 `?fastcatch=1` 不显示插值混合（只有 1× 才有）。这是有意为之：插值需要下一帧 `f+1` 的预取与 CPU 混帧，在高倍速下正是旧路径卡顿/错位的来源；若原版规范日后要求高倍速也做混合，需另案。
3. 未在真机 GUI（非 headless）复核，未测 1920×1080 以外的分辨率与简体中文以外的语言；未启动原版游戏（本线只做离线自测）。
4. 8× 截图的残余差异（0.53% 像素，集中顶部界面条带）尚未定位到具体界面元素，可另开一条调查；不影响「单一真实帧」的判定。
5. 当前 `results/probe-fastcatch.json` 只保留最后一次 `perf` 模式的记录，core/fit1x/freeze 的原始数值在 `logs/probe-*.log`（每次 runOne 写日志，结果文件按模式重建）。

## 6. 文件清单

- `cand/app.js`（候选）、`cand/app.before-fastcatch.js`（改前备份＝speedmap cand，sha256 458c28e1…）、`cand/index.html`（同 public）
- `results/`：`cand-vs-public.diff`、`probe-fastcatch.json`、`probe-lifecycle.json`、`probe-whichframe.json`、`unit-fastcatch-guard.json`
- `scripts/`：`probe_fastcatch.mjs`、`probe_lifecycle.mjs`、`probe_whichframe.mjs`、`unit_fastcatch_guard.mjs`、`compare_png.mjs`、`ssim_one.mjs`、`diffpix.mjs`
- `shots/`：探针截图 247MB（逐帧扫过的旧帧截图已按「保留最优与次优所对应的静态帧 + 全部 mid 截图」精简，释放约 1.13GB）
- `logs/`：`probe-core.log`、`probe-fit1x.log`、`probe-freeze.log`、`probe-lifecycle.log`、`probe-perf.log`、`probe-whichframe.log`
- `private-server-fastcatch.mjs`、`server/`（只读数据服务器，指向 public/data）
- `CLEANUP-LOG.md`
