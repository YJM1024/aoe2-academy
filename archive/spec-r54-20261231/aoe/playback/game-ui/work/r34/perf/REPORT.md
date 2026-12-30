# R34 perf：现行默认（R33 合并候选）性能与内存复核

工作目录：`playback/game-ui/work/r34/perf/`。只读 `playback/game-ui/public/`，未修改 public / server.mjs，未提交 git。全部改动只在本目录内。

冻结输入（sha256 前 12 位）：`app.js` 2a1092c75b10（338149 B）、`index.html` 9c92e39a100c、`app.css` 250187b17185、`colorlight.js` 043ec12fc728、`audio-game-music.js` 2ed40c3e112f；`server.mjs` 4ff6629082e5（未改）。`snap/` 与 `public/` 逐文件一致（`diff -rq` 无差异）；`snap-r32/` = `snap/` 换成 `work/r33/backup/` 的 app.7738a650 / app.b8bd6c99 / index.e7cfd110 三个文件，即 R32 基线。

## 1. 结论

- **需要后续优化线，当前默认在无头软件 Canvas 下不可接受。** 默认开启色彩光照后，同样条件下 30 s 播放的平均帧间隔从 16.7 ms 变成 66.7 ms，帧率从 60 fps 降到约 14 fps（约 4.3 倍变慢）；单次完整绘制耗时从约 7.1 ms 升到约 64 ms（约 9 倍）。回退幅度远大于此前 R32 已判定「必须修」的 13.5 ms 回退（约 2 倍），属于同类问题的加重版本。
- **增量几乎全部来自 colorlight，与 R33 其余合并内容无关。** 同一份 app.js 加 `?colorlight=0`：60 fps、绘制 7.06 ms，与 R32 快照的 60 fps、7.26 ms 基本一致（差值 0.2 ms 内）。即 HUD 条、统计页、地形高度场、配乐这些 R33 其它改动没有引入可测的性能回退。
- **成本结构：** 光照贴图 `apply()` 的首次构建（约 18–30 ms，按地图对象缓存一次，不是每帧成本）可以忽略；每帧成本是两项各约 30 ms：① 把光照贴图以 `multiply` 仿射缩放叠到整幅地形（实测该 `drawImage` 均值约 27–32 ms）；② `applyPost()` 的整画布五步颜色链：`getImageData` 约 10 ms、2,073,600 像素（1920×1080）的 JS 循环约 24.5 ms、`putImageData` 约 0.6 ms。即每帧多出约 57 ms，由一次整屏像素回读、一次整屏 JS 像素改写、一次整幅缩放混合构成。
- **时间轴正确性未被破坏：** 30 s 内所有运行内容时间推进 29,912–29,942 ms、帧推进 598–599，与未开光时一致；渲染变慢只是少画了帧，没有错帧或漂移。
- **内存：没有发现新增的 JS 侧泄漏，但 GC 后原生侧残留在同一方向上有抬升，需留意。** 120 s 播放（每 10 s 采样）在新默认下 JS 堆在 GC 后 36.7 MB（对照关光 34.6 MB），DOM 节点 / 监听器回落到同一水平，Canvas 对象 606–620（对照 610–613）；总 RSS 峰值 2090 / 2180 MB，对照 2057 / 2202 MB，基本同一区间。差异在暂停后强制 GC 的残留：新默认 2032 / 2090 MB，关光 1867 / 2001 MB（两对都高 165 / 89 MB，主渲染进程高 261 / 191 MB）。120 s 内两版都在本底上锯齿上行（这是 R33 perf-memory 已记录、与版本无关的 Chrome 原生分配行为），是否因果需要多对样本确认。
- **控制台错误 0、警告 0：** 本轮 18 次运行（12 次 30 s 交错 A/B、4 次 120 s 内存、1 次子项剖析、1 次冒烟）全部 `consoleErrors=[]`、无 fatal、无资源失败（failedImgs 0、failedMeta 0），页面 `after.errors` 为 null。

## 2. 方法

- 复用 r33 perf-memory 的 `bench-ab-mem.mjs` 流程（`scripts/bench-r34.mjs` 仅做两处增量：包装 `window.R33_LIGHT.apply/applyPost` 逐次计时；记录 120 s 内存）。无头 Chrome 159 `--headless=new`，GPU 开（ANGLE Metal，Apple M1 Pro），1920×1080、DPR 1、静音；独立 `server.mjs --port 0` + 快照代理，不碰 54420。一次一个 Chrome，`caffeinate -dims` 全程持有。
- 固定路径：加载 → seekFrame(1200) → apReset → cameraReset → waitAssets → 装 rAF 探针 → play 30 s（或 120 s）→ pause 后一次 `Runtime.evaluate` 读状态差分（排除暂停重绘）。每组运行独立 profile / cache / 端口。
- 30 s 交错组（同一天连续跑）：默认 on ×3（顺序 on→off→r32）、R32 基线 ×3；外加 3 次同参数默认运行（脚本参数顺序写错，跑成了默认，结果与 on 组一致，保留为额外样本 ab30-onx-r1..3）。合计 on 6 次、off 3 次、R32 基线 3 次。
- 主机 loadavg 全程 10–29（有并行任务），所以做了同条件下大量重复与交错；每次运行记录 loadavg 与 hostCpu。无头软件 Canvas 的约定阈值（60 fps / 16.7 ms）与 R32 报告相同。

## 3. 数据

### 3.1 30 s 组（中位数，括号内为各次范围）

| 指标 | 默认 on（6 次） | `?colorlight=0`（3 次） | R32 快照 7738a650（3 次） |
|---|---|---|---|
| 稳态 fps | **13.88**（13.50–14.22） | 60.00（60.00–60.00） | 60.00（60.00–60.00） |
| rAF 间隔 p50 (ms) | **66.7**（66.7–66.7） | 16.7 | 16.7 |
| rAF 间隔 p90 / p99 (ms) | 83.4 / 100.0 | 16.7 / 16.8 | 16.7 / 16.8 |
| rAF 最大间隔 (ms) | 133.3（116.8–233.3） | 16.8（16.8–16.8） | 16.8（16.8–16.8） |
| trueDraw 每次 (ms) | **63.95**（62.89–65.45） | 7.06（6.88–7.14） | 7.26（7.22–7.26） |
| 其中非小地图 (ms) | 62.06 | 5.21 | 5.43 |
| 小地图 (ms) | 1.89 | 1.83 | 1.83 |
| 30 s 内绘制次数 | 418.5（406–428） | 1800（1799–1800） | 1799（1799–1800） |
| 帧推进 / 内容推进 | 599 / 29,942 ms | 599 / 29,942 ms | 599 / 29,942 ms |
| console error / warn | 0 / 0 | 0 / 0 | 0 / 0 |

逐次：on r1/r2/r3 = 14.22/14.15/14.02 fps，62.89/63.15/63.58 ms，428/426/422 draws；onx r1/r2/r3 = 13.52/13.73/13.50 fps，65.45/64.31/65.15 ms，406/415/406 draws。off r1/r2/r3 = 60/60/60 fps，7.06/6.88/7.14 ms，1800/1799/1800 draws。r32base r1/r2/r3 = 60/60/60 fps，7.26/7.26/7.22 ms，1799/1800/1799 draws。

### 3.2 归因（`scripts/bench-prof.mjs`，`snap-prof/` 仅把 `colorlight.js` 的逐次计时拆到子步骤，不改逻辑）

默认组 6 次包装统计（非剖析运行，r33Light 总计）：
- `apply`：默认 6 次中调用次数 406–431（≈每绘制 1 次），单次 p50 26.7–28.6 ms，均值 21.4–27.3 ms，p90 28–29 ms，max 29–32 ms。首次 `apply` 含 `build`：**25.4–30 ms 一次**（文本 p50 的 28 ms，仅每地图一次）。
- `applyPost`：单次 p50 27.6–29.4 ms，均值 27.6–30.8 ms，p90 28.9–32.5 ms。

子项剖析运行 `prof-on-r1`（30 s，283 次调用，负荷较高，loadavg 10.9→26.6，结果作量级参考）：`build` 一次 18 ms；`multiply drawImage` 均值 31.58 ms、p50 27.5、p90 54（bimodal：27.5 与 54）；后处理 `getImageData` 均值 10.2 ms（p50 6.7，p90 11.1，max 366 一次尖峰）、JS 循环均值 24.5 ms（p50 20.9，p90 42.3）、`putImageData` 均值 0.57 ms（p50 0.5）。合计约 66 ms/帧，与 `trueDraw` 74.7 ms 的差距 = 其余世界绘制 + 小地图。

要点：**光照贴图本身只构建一次（约 18–30 ms/地图），不是每帧成本；每帧的 57 ms 完全是「整屏光照 multiply + 整画布读回改像素写回」两趟整屏操作。** 其中 JS 循环（207 万像素 × 约 12 次浮点运算/通道）单独就占约 24.5 ms。

### 3.3 120 s 内存（每 10 s 采样；`scripts/run_mem120*.sh`）

| 运行 | 版本 | prePlay RSS | 峰值 RSS | afterPause RSS | afterGc RSS | 主渲染进程 GC 后 | JS 堆 GC 后 | DOM 节点 GC 后 | 监听器 GC 后 | Canvas 对象 GC 后 | fps（120 s 内） | draws |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mem120-default | 默认 on | 1585.4 | 2090.0 | 2090.0 | 2031.9 | 1378.6 | 36.72 | 1259 | 306 | 606 | 6.58 | 854 |
| mem120-on-r2 | 默认 on | 1117.7 | 2180.1 | 2180.1 | 2089.9 | 1421.6 | 36.67 | 1271 | 302 | 620 | 6.75 | 855 |
| mem120-off | `?colorlight=0` | 1534.7 | 2056.7 | 2056.7 | 1867.4 | 1117.8 | 34.66 | 1266 | 306 | 613 | 29.86 | 3733 |
| mem120-off-r2 | `?colorlight=0` | 1538.4 | 2201.5 | 2201.5 | 2001.3 | 1231.1 | 34.60 | 1263 | 306 | 610 | 29.55 | 3698 |

- 120 s 内总 RSS 曲线（MB）：on r1 = 1353/1316/1421/1278/1333/1376/1504/1595/1727/1860/1944（10–110 s）；on r2 = 1366/1352/1430/1508/1438/1455/1565/1654/1784/1921/2027；off r1 = 1486/1637/1725/1752/1735/1753/1854/1863/1948/1995/2028；off r2 = 1678/1797/1874/1887/1856/1883/1966/2007/2076/2135/2147。两版都是 70 s 后单调上行、暂停后才回落——与 R33 perf-memory 记录的「Chrome 原生分配随绘制量锯齿」一致，不是 colorlight 新增的形态。
- 新默认与关光在**峰值**上同一区间（2090/2180 对 2057/2202），说明 120 s 内没有因 colorlight 多占内存而导致 OOM 风险。**GC 后残留**两对都同方向偏高（总 RSS +165 / +89 MB，主渲染进程 +261 / +191 MB）；对照的 JS 堆和 DOM / 监听器完全回落且相同，所以差异在原生侧。本轮 n=2 对，不能定性为泄漏；若需要结论，建议把 120 s on/off 各补到 3–4 对并对照 R33 perf-memory 已有的 1263–1515 MB 区间。
- 120 s on 组帧率只有 6.6–6.75 fps、off 组 29.6–29.9 fps（主机负荷高）；off 组峰值 1733/2383 draws 与 on 的 854/855 相差 4 倍以上，所以本组内存不能按「同绘制量」直接比较。

### 3.4 过程与污染

- 全部运行的 chrome 进程、隔离上游 server、快照代理在退出时关闭；结束时 `pgrep -fl "bench-r34|bench-prof"` 为空。未碰用户 Chrome（profile 独立），未碰 54420。
- 期间主机存在其它并行任务（loadavg 10–29），故所有结论取同条件交错与方向一致的数据；绝对数值只代表无头软件 Canvas 路径。

## 4. 判定与下一步建议

**判定：需要后续优化线（needs opt）。** 当前默认在无头软件 Canvas 上从满帧（60 fps、约 7 ms/帧）跌到约 14 fps、约 64 ms/帧，4.3 倍帧率损失 / 9 倍绘制耗时；虽然时间轴帧推进正确、无报错，但按 R32 的性能验收口径（满帧、单次绘制 <16.7 ms 留余量）不通过。真机有头 GPU 浏览器是否同样受影响未测（本轮只有无头），但 `getImageData` 的整屏回读 + JS 像素循环在 CPU 侧与渲染路径无关，预计在真机上也占主导。

建议的优化候选（按收益/改动量排序，均不改画面规则，只改执行路径）：
1. **把「光照 multiply + 五步颜色链 + gamma」合并成一个 WebGL/WebGPU 着色器**，每帧一次 draw call 输出到世界层。可消掉整屏 `getImageData`（约 10 ms）、JS 循环（约 24.5 ms）、`putImageData`；光照贴图作为纹理只上传一次。这是唯一能把每帧 57 ms 压到毫秒级的方向；代价是要重接世界画布（世界层现在 2D Canvas 与单位/血条共享）。
2. 若暂不引入 WebGL：至少把颜色链从 `getImageData` 的逐像素 JS 循环改为**查表**（每个通道 0–255 的 5 步链可预计算成 256 项 LUT，JS 循环从每像素 12 次浮点降到 3 次查表 + 3 次写），并把 `putImageData` 与 `getImageData` 之外的工作限制在可见区域；预计能把后处理从约 35 ms 降到 15 ms 以内，但仍有约 27 ms 的 `multiply` 画布混合开销，单靠此项无法回到 60 fps。
3. 光照 `multiply` 本身 27–32 ms/帧，与 drawImage 缩放 + 混合在软件 Canvas 上的回退有关；若 1 落地它自然消失（着色器内相乘）。在未落地前可尝试关闭 imageSmoothing 或改用与地形同分辨率的光照位图（减少缩放采样），但这属于视觉精度变更，需先确认与原版 3×3 放大的等价性，不作为默认建议。
4. 光照贴图构建（约 18–30 ms 一次）与缓存已按地图对象生效，**不必再优化**。

建议在优化线落地前，默认保持现状并把本报告的数值登记进 R34 性能记录；若需要立即缓解，`?colorlight=0` 能把性能拉回与 R32 一致（60 fps、7.06 ms），代价是回到旧默认像素（光照与颜色链全部关闭，见 r33 color REPORT §4）。

## 5. 文件索引

- `scripts/bench-r34.mjs`（复用 r33 perf-memory 的测法，加 `window.R33_LIGHT` 逐次计时）、`scripts/bench-prof.mjs`、`scripts/analyze_ab.mjs`、`scripts/summarize_mem.mjs`。
- `scripts/run_ab30.sh`（on/off/r32 交错）、`scripts/run_ab30_r32.sh`（R32 基线 ×3）、`scripts/run_mem120.sh`、`scripts/run_mem120_off.sh`、`scripts/run_mem120_pair2.sh`。
- `results/ab30-on-r1..3.json`、`results/ab30-onx-r1..3.json`（同参数默认，脚本误标）、`results/ab30-off-r1..3.json`、`results/ab30-r32base-r1..3.json`、`results/prof-on-r1.json`、`results/mem120-default.json`、`results/mem120-on-r2.json`、`results/mem120-off.json`、`results/mem120-off-r2.json`、`results/smoke-on.json`。
- `logs/`：`run-ab30.log`、`run-ab30-r32.log`、`run-mem120.log`、`run-mem120-off.log`、`run-mem120-pair2.log`、`prof-on-r1.log`、`smoke-on.log`。
- `shots/`：各运行终点截图（on/off/r32 组截图 sha256 互不相同，符合预期）。
- `snap/`（= public 当前默认，逐字节一致）、`snap-r32/`（R32 基线三文件替换）、`snap-prof/`（仅 `colorlight.js` 加子项计时，未引用进任何结论以外的场景）。
- `tmp/bench/`：各运行独立 Chrome profile / cache（未删除，按不删除文件规则保留，约 975 MB）。
