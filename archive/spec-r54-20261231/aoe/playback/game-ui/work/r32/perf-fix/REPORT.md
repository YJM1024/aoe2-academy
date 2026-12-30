# R32 性能修复候选快照（perf-fix）

基于当前 public 默认只应用“每帧顶点屏幕坐标表”优化，未改 public、未提交 git。目录：`playback/game-ui/work/r32/perf-fix/`。

## 1. 交付物与哈希

- 候选整包：`snap/`（与 public 前端文件一一对应，非前端文件 public/app.js.orig、audio/、audio-test.html 不在前端快照内）。
- 候选 `snap/app.js`：`7738a650d38268424480ff90f4f26a3b6cf2eed16e68e1a5ebf3ec11ba3bbd26`（339,777 字节）。
- 基线 `public/app.js`：`37ddf06e78a55bcd4127ffabf5686ea6a97292ab509c2bf3ab574fbd498207ff`（338,756 字节，未改动）。
- 候选共 33 个前端文件；除 `app.js` 外，其余 32 个文件与 public 逐字节相同（含 mainmenu/、options-data.js）；`snap/SHA256SUMS.txt` 已更新；完整差异见 `change.diff`（+23 / −5 行）。
- 主数据：`results/perf-fix-r1.json`（30 s）、`results/perf-fix-120.json`（120 s）、`results/summary.json`；截图 `shots/perf-fix-r1.png`、`shots/perf-fix-120-end.png`。

## 2. 改动范围（仅 app.js，两处）

1. `snap/app.js:693–695`（public `:691–692` 之后）：新增模块级暂存数组 `let terrainScreenX = null; let terrainScreenY = null;`（按需分配、长度不符才重新分配）。
2. `snap/app.js:1487–1509`（public `:1479–1492` 对应的 `draw()` 地形段）：在 vH 高度表计算完成之后、逐格绘制之前，先为整张共享顶点网格 (W+1)×(H+1) 建立一次屏幕坐标表；随后 4 个 `worldToScreen(...)` 调用改为从表中读取四个顶点的 (ax,ay)、(bx,by)、(cx,cy)、(dx,dy)。其余（包围盒、裁剪、贴图、描边、顺序、HUD、时间表、相机、worldToScreen 本身）均未改动；未新增任何开关、查询参数或全局对象。

## 3. 为何像素等价

- `worldToScreen(x, y, z)` 的实现是：`u = x + y`，`v = (y - x)/2`，`k = CAM_PX_PER_CELL * cam.s`，返回 `[viewCx() + (u - cam.u)*k, viewCy() + (v - cam.v)*k - CAM_Z_LIFT*(z||0)*cam.s]`。
- 新表对每个网格顶点 `(vx,vy)` 计算 `u = vx+vy`、`v = (vy-vx)/2`、`z = vH[i]*TER_HZ`，并按与 `worldToScreen` 相同的表达式、相同运算顺序写入 `terrainScreenX/Y`（`Float64Array`，存储的就是 JS 双精度原值，无 Float32 舍入）。因此每个顶点的两个坐标与旧代码逐位相同，所有后续几何、路径、包围盒与裁剪判断的结果完全一致。
- 表在每次 `draw()` 内重建，始终使用本帧的 `cam.u/v/s`、`viewCx/Cy`、`vH` 与 `TER_HZ`，不存在跨帧、跨地图或跨缩放残留。
- 实测：候选 30 s 截图与现行默认 30 s 截图（`../perf/shots/r32-gpu-awake-r1.png`）1920×1080 逐像素比较，差 0 字节；候选 120 s 末帧与现行默认 120 s 末帧（`../perf/shots/r32-long120-awake-end.png`）差 0 字节。

## 4. 与 snap-opt 试验方案的差异

| 项 | snap-opt（诊断原型） | 本候选 |
|---|---|---|
| 高度表 vH | 用 `window.__TER_VH_CACHE__` 按 `elev:shapes:WxH` 缓存跨帧复用 | **不缓存**，每次 `draw()` 照旧重建（仅约 0.4 ms，放弃它是为避免“同尺寸不同内容”时错误命中缓存的风险） |
| 屏幕坐标表存储 | `window.__TER_SX__` / `__TER_SY__` 全局，Float32Array | 模块级 `terrainScreenX/Y`，**Float64Array** |
| 精度 | Float32 存储，与旧值极少数相差 1/255（35 个通道字节） | Float64 存储，与旧值逐位相同，截图像素差 0 字节 |
| 代码洁净度 | 含 `PERF-EXP` 标记与 `window` 全局 | 仅本文件内部变量，命名自检无冲突，注释说明等价性 |

## 5. 单次冒烟（headless Chrome，1920×1080，DPR 1，静音，caffeinate -dims 持有）

- 语法：`node --check snap/app.js` 通过。
- 默认页冒烟（`?` 无查询参数，帧 1200 起 1x 播 30 s，`results/perf-fix-r1.json`）：能加载并开播，appSha256 与候选一致；稳态 60 fps、全程 59.99 fps；rAF 间隔 p50/p90/p99 = 16.7/16.7/16.8 ms，最大 16.8；绘制 1799 次、59.96/s；完整绘制 trueDraw **6.951 ms**（非小地图 5.178、小地图 1.772）；帧推进 599、内容 29942 ms 与时间表一致；console error 0、after.errors null；hostCpu 34.9%；RSS GC 后 1473.3 MB。
- 120 s 连续播放（`results/perf-fix-120.json`）：稳态/全程均为 **60.00 fps**；rAF 7201 次、绘制 7200 次（60/s）；间隔 p50/p90/p99 = 16.7/16.7/16.8 ms，**最大 16.8 ms**、均值 16.67、标准差 0.06，>50 ms 0 次；trueDraw **7.265 ms**（5.511 + 1.754）；帧 1200→3583（+2383，内容 +119.936 s，与时间表一致）；console error []、failedImgs/Meta 0、pixels 峰值 48 MB、evicted 0；hostCpu 31.5%；页面窗口 120.008 s 与挂钟 120.014 s 一致（无休眠挂起）；音频模块均就位、默认关闭、无错。
- 对照：R32 现行默认 N=9 中位 59.44 fps / 13.489 ms（30 s），120 s 58.71 fps / 13.895 ms；R30 上一版 120 s 为 60.00 fps / 8.418 ms；本候选 30 s 6.951 ms、120 s 7.265 ms，且无任何 33 ms 帧，已恢复并略优于 R30。与 snap-opt 原型的 6.539 ms 差约 0.4 ms，恰为放弃 vH 缓存所省下的那份开销。
- 注：旧 `activePaintRate` 字段在本候选 120 s 中仍为 0.3085（2959 号单位中途离开行数据，该旧口径失真）；`activeRafRate` 为 0.9999、7200 次绘制中 7200 次处于播放态，插值工作正常，勿引用旧值。

## 6. 已知遗留（与本次改动无关）

- 内存：本候选 120 s 期间 RSS 从播放前 1362.6 MB 缓升至 110 s 的 1930.8 MB、GC 后 1852.3 MB，与 R32 现行默认 120 s 的 1904 MB 同量级（R30 为 1474.8 MB），仍明显高于 R30；该增长在 snap-opt 原型同样存在，与地形绘制无关，需按 `../perf/REPORT.md` 建议另案排查。JS 堆 GC 后 35.45 MB，无泄漏迹象。
- 覆盖范围：仅帧 1200 起 1x 的 30 s 与 120 s；未做 N=9 重复、全量 9487 帧遍历、变速/跳转、选项屏与时间表等新 UI 交互、听感验收。

## 7. 脚本

`scripts/bench-fix.mjs`（R32 基准脚本复制，仅 SNAP 指向 `snap/`）、`run_smoke.sh`、`run_long120.sh`、`pngdiff.mjs`（逐像素 PNG 比对）。所有自起 Chrome 与 caffeinate 已退出。
