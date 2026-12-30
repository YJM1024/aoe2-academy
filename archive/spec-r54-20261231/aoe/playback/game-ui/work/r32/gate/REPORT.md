# R32 性能修复候选晋升前门禁报告（r32-perf-fix）

- 验收对象：`playback/game-ui/work/r32/perf-fix/snap`（候选 `app.js` sha256 `7738a650…`，339,806 字节）。
- 基线与对照：`playback/game-ui/public`（`app.js` sha256 `37ddf06e…`，338,756 字节，未改动）；逐像素对照使用的基线快照为 `work/r31/merge2/snap`（`app.js` 同为 `37ddf06e…`）。
- 工具：`scripts/diffcheck.mjs`（文件差异）、`scripts/check_patch.mjs`（补丁/语法，基线经 `R30_BASE` 指向 public）、`run_candidate.mjs`（smoke + rules）、`scripts/r31_checks.mjs`（R31 交互专项，输出名 `checks-r32-perf-fix`，截图前缀 `r32-`）、`scripts/pixel_eq.mjs`（候选/基线双快照逐像素对照）、`scripts/r30_live.mjs`（真实 54420 服务复核）。
- 全程单个 headless Chrome 顺序执行；transport 为本机静态代理；未改 public、未改候选、未启动游戏、未提交 git。

## 1. 结论

| 关卡 | 结果 | 记录 |
|---|---|---|
| 差异核对 | 9/9 通过 | `results/diffcheck-r32.json` |
| 补丁/语法 | 通过（+22/−4，2 个 hunk，仅 app.js） | `results/patch-r32-perf-fix.json` |
| 基础冒烟 smoke | 25 过 / 1 不适用 / 0 失败 | `results/smoke-r32-perf-fix.json` |
| 回放规则 rules | 34 过 / 1 不适用 / 0 失败 | `results/rules-r32-perf-fix.json` |
| R31 交互专项 checks | 33/33 通过 | `results/checks-r32-perf-fix.json` |
| 候选 vs 基线逐像素对照 | 14/14 视图状态一致；14 对截图逐字节 0 差 | `results/eq-r32.json`、`results/pixel-eq-pairs.jsonl` |
| 真实服务 live 复核（当前 public 基线） | 13/13 通过 | `results/live-baseline-r32.json` |
| 总入口 | ok=true，memGateRefused=false | `results/run-r32-perf-fix.json` |

不适用两项属既有口径：默认启动下主菜单可选进入、不自动显示；规则脚本的 CAM-15 数值探针取不到模块内函数 `worldToScreen`。

## 2. 差异核对（step 1）

- 候选前端文件 33 个（不含 `SHA256SUMS.txt`），public 共 441 个文件（其中 33 个前端文件 + 408 个非前端遗留：`app.js.orig`、`audio-test.html`、`audio/**`）。两者共有 33 个文件，其中**仅 `app.js` 不同**，其余 32 个逐字节相同；候选相对 public 只多 `SHA256SUMS.txt`；public 侧没有候选缺失的前端文件。
- `public/app.js` 与 lead 声明的基线 `37ddf06e…` 一致，未被改动；候选 `app.js` 与声明 `7738a650…` 一致。
- `snap/SHA256SUMS.txt` 列出 34 个文件（含自身一行），除自身外的 33 个哈希全部匹配、无未列文件。
- 差异内容两处（共 hunk 2、+22/−4）：新增两个模块级暂存数组 `terrainScreenX / terrainScreenY`；地形段为共享顶点网格 `(W+1)×(H+1)` 建立一次屏幕坐标表（Float64Array，按需分配、长度不符才重分配），其余代码未动。
- 等价性静态核对：新旧表达式逐项一致（`u = x+y`、`v = (y-x)/2`、`k = CAM_PX_PER_CELL*cam.s`、`z = vH*TER_HZ`、`viewCx()+…`、`viewCy()+… - CAM_Z_LIFT*(z||0)*cam.s`），且 Float64 存的就是 JS 双精度原值，无舍入；表在每次 `draw()` 内依据本帧 `cam.u/v/s`、`viewCx/Cy`、`vH`、`TER_HZ` 重建，无跨帧残留；`draw()` 中 `W/H` 为常量 120、`cam` 为模块级状态，取用顺序（`vH` 计算完成之后）正确。

## 3. 门禁运行（step 2）

### 3.1 冒烟与规则

- smoke 25 过 / 1 不适用 / 0 失败：808 次响应、0 条 4xx、0 异常 / 控制台错误 / Log 错误；候选哈希在报告中核对为 `7738a650…`。
- rules 34 过 / 1 不适用 / 0 失败：679 次响应、0 错误。

### 3.2 R31 交互专项（真实鼠标/键盘，全部重跑）

- 默认启动：就绪、首帧 0、9,487 帧、3,877 行数据、0 张失败贴图；首帧 `rgb(8,4,0)` 最大 8 连通块 11 px（阈值 100），无黑块。
- 主菜单 + 选项：`?mainmenu=1` + Esc 打开 7 行菜单；真实点击「选项」→ 选项全屏打开于「图像」、主菜单关闭、8 张贴图 200；5 个页签真实点击各自到位；Esc 关闭后回放视图恢复、地图不空白。
- `?options=1` 自动打开于「界面」、Esc 关闭。
- 统计页：6 页签；回放模式页脚 4 键 / 游戏模式 6 键 / 切回 4 键；真实点击「重玩」→ 确认框打开（来源 stats-replay，帧 200、暂停）；Esc 关闭帧不变；再点 + Enter → 帧 0、暂停、提示出现；确认框 `loaded` 为真（两张补图在候选快照中均到位）。
- 主菜单「重新开始」：确认框叠于菜单（来源 mainmenu，帧 150、暂停）；Esc 只关确认框、菜单保留；再点 + Enter → 两者均关、帧 0、提示出现。
- 统计页「时间表」：真实点击第 6 页签 → 打开、加载完成、无错误、画布覆盖 97.5%；Esc 关闭。
- 全程 1,223 次响应、0 条 4xx、0 异常 / 控制台错误 / Log 错误；无异常渲染（`renders` 增加、`spritesFailed=0`）。

### 3.3 候选 vs 基线逐像素对照（独立于候选方自测）

同一 headless Chrome 流程下，先在候选快照、后在基线快照上按同一序列操作，对 `map` 画布 1920×1080 截图后逐字节比较（PNG 解码后 RGB 逐字节）。14 个视图：

- 10 个帧点（0、200、1200、2400、3600、4800、6000、7500、9000、9486）跟随录像镜头；
- 缩放 0.75 与 1.25（帧 1200）；手动镜头（60,60,1.1 @ 帧 2400）；关闭镜头跟随的手动镜头（75,50,0.9 @ 帧 4800）。

结果：14/14 视图的帧、播放态、镜头（u/v/s/zoom/enabled）完全一致；**14 对截图 diffBytes 均为 0、maxDiff 为 0、meanAbsDiff 为 0**。

- 另外与上一轮 R31 验收截图对照：`r32-default-frame0.png` 与 `r31-default-frame0.png`、`r32-mainmenu-open.png` 与 `r31-mainmenu-open.png`、`r32-stats-timeline.png` 与 `r31-stats-timeline.png` 均逐字节 0 差。

### 3.4 真实服务复核（step 3）

- 当前 54420 服务返回的 `/app.js` 是 **public 基线**（`37ddf06e…`，338,756 字节，200），说明候选尚未晋升、线上仍是未改动基线。
- `r30_live.mjs` 对真实服务 13/13 通过：首帧实际渲染、字体 6/6 页加载、窗口 1920×1080、点击播放前进并约 1×、暂停冻结、无异常 / 4xx、模块 200。
- 晋升后建议由 lead 将 54420 指向候选再跑一次 `r30_live.mjs`（本门禁不修改服务或 public，故未代做）。

## 4. 观察与提示

- 不影响结论：候选方报告写「+23/−5 行」，实际 `diff -u public/app.js snap/app.js` 为 +22/−4（含文件头统计口径差异不影响内容）；候选方报告写 `app.js` 339,777 字节，实际 339,806 字节，哈希一致。
- 候选方自测的 30 s / 120 s 末帧 0 字节差与本次 14 视图 0 字节差一致。
- 已知遗留（非本次改动）：内存增长同 R32 现行默认量级、需另案排查；本次门禁未做 N=9 重复基准与听感验收，属性能验收与用户签章范围。

## 5. 文件清单

- `results/diffcheck-r32.json`、`results/patch-r32-perf-fix.json`、`results/smoke-r32-perf-fix.json`、`results/rules-r32-perf-fix.json`、`results/checks-r32-perf-fix.json`、`results/pixel-eq-pairs.jsonl`、`results/eq-r32.json`、`results/live-baseline-r32.json`、`results/run-r32-perf-fix.json`。
- 截图：`shots/r32-*.png`（交互 12 张 + smoke 末尾 1 张）、`shots/eq-cand-*.png` 与 `shots/eq-base-*.png`（各 14 张）、`shots/r30-live-*.png`。
- 日志：`logs/run-candidate.log`、`logs/run-checks.log`、`logs/run-pixel-eq.log`、`logs/run-live-baseline.log`。
- 脚本：`scripts/diffcheck.mjs`、`scripts/pixel_eq.mjs`、`scripts/r31_checks.mjs`（截图前缀改为 r32）、其余沿用 R31 gate 脚本（`check_patch.mjs` 增加 `R30_BASE` 环境变量）。

## 6. 晋升后复核（post-promotion live）

- 晋升完成：`public/app.js` = 候选 `7738a650d3826842…`（339,806 字节），备份 `work/r32/backup/app.37ddf06e.pre-r32.js` 在位；`work/r32/perf-fix/snap/app.js` 与 public 逐字节一致。
- 真实 54420 服务：`GET /app.js` 返回 200、339,806 字节，哈希 `7738a650d3826842…`，与磁盘 `public/app.js` 一致（即线上已服务候选字节）。
- `r30_live.mjs --out postpromotion-r32`：13/13 通过、0 失败 → `results/postpromotion-r32.json`，日志 `logs/run-live-postpromotion.log`。
  - 就绪：首帧 frame 0、9,487 帧、3,877 行数据，无 errors；首次渲染 render 5 次、贴图 5 张、0 失败贴图。
  - 字体：6/6 页加载完成（解码 6 页，约 1.46 s）。
  - 窗口 1920×1080。
  - 真实点击播放：playing=true、帧从 4 前进 21 帧、speed=1、效率约 1.05×；随后暂停：playing=false 且帧冻结（26→26）。
  - 全程 0 条 4xx、0 页面异常、0 控制台错误、0 Log 错误；默认模块 200、colorpresets.json 200。
- 说明：本次只做晋升后的真实服务复核，未改 public/候选/服务以外的任何文件；Chrome 已退出，无残留进程。
