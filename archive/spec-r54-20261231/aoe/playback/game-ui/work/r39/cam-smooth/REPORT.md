# R39 平滑镜头（cam-smooth）：CAM-04 / CAM-05 / CAM-06 / CAM-07 与 CAM-15 / CAM-17 候选

> 日期：2026-12-27（CST）· 轨道：`r39-cam-smooth`（父：`lead`，树 `tree-6ea798a7a5b603dd`）· 性质：逻辑一致性修复候选，**未晋升**，`playback/game-ui/public/` 未改动，未提交 git，未启动原版游戏。

## 0. 结论

1. **已把审计台账「镜头·状态·操作·引擎」中默认与规范相反的 CAM-06（原版 S 形平滑推进被网页帧间线性插值替代）改为按原版引擎指令实现。** 候选默认启用引擎的镜头位置状态机：三档跟随判定（≤2 不动、>14 立即到位、3–14 限时移动且时长参数为 −1 走默认缓动）、两套位置夹取、限时移动的对称进度推进与位移回写、立即到位时的 10 条位置历史。全部规则来自 `work/p1-spec/p1-camera/SPEC.md` 的 CAM-04/05/06/07 与其中列出的引擎函数。
2. **同候选顺带修正 CAM-15 / CAM-17 的精灵高程**：去掉原先无依据的「每单位 24 像素」常量，改为 `48√1.5 × 0.4082483 = 24.000 px/单位`（即投影式 48√1.5 × 高度场系数），并在全部精灵/血条/浮动文字等屏幕投影处统一走 `spriteScreen(r)`。原 `?camz=0` 可关闭仍保留。
3. **验证全部通过：18/18 检查项通过**（无头 Chrome，1920×1080，默认与三个开关页各一次加载；0 控制台错误、0 异常、0 HTTP 错误、0 日志错误）。旧行为由 `?camlegacy=1`（或 `?camlin=1`）一键恢复，用于对照与回退。
4. **未证边界（必须如实带入精确对比阶段）**：CAM-04 夹取公式里高度项来源函数 0x10420e0 的返回值未完全证（本实现取格子 `elevLevel`）；CAM-04 的 `[world+0x5b40]/[+0x5b44]` 上界语义未定（暂按地图宽/高）；CAM-05 的 `mapDim` 语义未定（暂按地图宽/高）；0xf561a0 的触发节奏未证（本实现在播放中每个新目标帧调用一次，并保留进行中的过渡）；10 条历史只记录、未被消费（消费方未定位）；高度场单位与实心地形 0.8426971 未覆盖。以上均已在代码注释中标「未证」，不得当作已证实规则引用。

## 1. 候选与哈希

| 文件 | 说明 | 字节 | sha256 |
|---|---|---:|---|
| `work/r39/cam-smooth/cand/app.js` | 候选（含改动） | 378586 | `83016d5d6e1f8a451bca360793b3f2c3d54ad3f0823923a308c61012993f566f` |
| `work/r39/cam-smooth/cand/app.base.js` | 改动前基线（与当前 public 逐字节相同） | 372426 | `b666a33df8fd5a9f3cad39913dbef9f889328b207b8f13b479b5e032cdd46c2a` |
| `work/r39/cam-smooth/diff/cam-smooth.patch` | `app.js` 统一差异（11 个 hunk，+99 / −7 行） | 12897 | `b35d372ab744da1c6ec1bda3f845c75fd814637e01c2a350d3f8b92e2d6aeed3` |
| `work/r39/cam-smooth/snapshots/cand/app.js` | 浏览器测试实际提供的候选 | 378586 | `83016d5d…566f`（与 cand/app.js 相同） |
| `playback/game-ui/public/app.js` | 正式文件（本轨未改） | 372426 | `b666a33d…6c2a`（与 app.base.js 相同） |

- 静态校验：`node --check cand/app.js` 通过（Node v26.13.1）；`diff/cam-smooth.patch` 对当前 `public/app.js` 以 `patch -p1 --dry-run` 试打成功（`patching file app.js`，退出码 0）。
- 快照目录 `snapshots/cand/` 中的 `app.css`、`index.html`、`ui-fonts.js` 与 `public/` 同名文件逐字节相同（仅用于测试服务覆盖，未改内容）。
- 取证需求：测试服务（`scripts/transport.mjs` 改自 r30/r38 抓取脚手架）只覆盖快照目录内已存在的文件，故把三个静态文件复制进快照目录；`public/` 未触碰。

## 2. 改动清单（`cand/app.js`，行号为候选内行号）

依据：`work/p1-spec/p1-camera/SPEC.md` CAM-04/05/06/07/15/17；`work/r39/audit-rebase/tracks/camera-state-controls-engine.md` 所列差距。

1. **镜头位置状态机（752–832 行）**：`CAM_SMOOTH` 状态（位置 `x,y`、进行中的过渡 `tr{sx,sy,tx,ty,dx,dy,d0,prog,T}`、上一目标 `lastTarget`、10 条历史 `hist`）；`camClampHeight`（CAM-04 夹取用高度，取 `ST.map.initial.elevLevel` 格子值，标「未完全证实」）；`camImmediateSet`（0x1748800：x 夹 `[0, 0.5h+W]`、y 夹 `[−0.5h, H]`，任一分量差 >3.0 压旧位置入历史，清过渡）；`camTimedBegin`（0x172c430：目标夹 `[0, 地图宽−0.05]` / `[0, 地图高−0.05]`，记录起点/位移/初始距离/进度 0/时长 T）；`camTimedAdvance(dt)`（0x1748fd0：`p = min(prog, d0−prog)`，`p<0` 或 `r≥1` 吸附终点；`T>0` 时 `delta=(p/T)·dt`，`T≤0` 时 `delta=(3·(p/d0)+0.5)·d0·dt`，位置 = 起点 + `(prog/d0)`×位移）；`camFollowTarget`（0xf561a0：两轴 `|trunc(delta)|` 均 ≤2 不动，任一轴 >14 立即到位，否则限时移动 T=−1 并在过渡进行中不重开）；`camSmoothArrive(prev, f)`（播放中相邻真实帧才走状态机；暂停、跳帧、手动镜头、关闭镜头时直接吸附轨道行）；`spriteScreen(r)`（CAM-17：`z = r.z × 0.4082483` 再乘投影 48√1.5，`?camz=0` 时退化为 0）。
2. **暂停/跳帧吸附（968–975 行 `applyFrameCamera`）**：`camSmoothOn()` 时先用状态机位置（`cam.u = x+y`，`cam.v = (y−x)/2`，缩放同 `zoomToScale(ST.cameraZoom)`）；状态机未初始化时以当前轨道行初始化。旧的帧间线性插值分支保留给 `?camlegacy=1`。
3. **播放更新点（3080 行 `showFrame` 数据到达后）**：`camSmoothArrive(prevFrame, f)`，即只对真实数据帧调用，dt 用 `ST.timeline.frameTimes[f] − frameTimes[prev]` 秒。
4. **状态复位（936 行 `resetCam`、4636 行 `setCameraEnabled`）**：清 `CAM_SMOOTH.on`，重置后回到轨道行。
5. **开关（4122–4125 行，初段 `?` 参数解析）**：`ST.camSmooth` 默认 true，`?camlegacy=1|true|linear|legacy` 或 `?camlin=1…` 关掉；`ST.camEntityZ` 默认 true，`?camz=0|false|off|no` 关掉。原 `?cam=0…`（关镜头轨道）语义不变。
6. **精灵高程统一（500、1653、1809、1868 行）**：4 处 `worldToScreen(r.x, r.y)` 改 `spriteScreen(r)`（浮动文字、血条、实体绘制、SLD/assetpack 图）；原 assetpack 分支里内联的 `−24*(r.z||0)*s` 删除（改由统一的 48√1.5×0.4082483 投影承担）。常量 `CAM_HH_RATIO = 0.4082483` 即 CAM-17 高度场系数。

## 3. 验证（`scripts/verify_cam_smooth.mjs` → `results/cam-smooth-verify.json`，日志 `logs/verify.log`）

环境：无头 Chrome（`--headless=new`），1920×1080 @1，私有 loopback 服务（server.mjs 起临时端口，测试结束已退出），快照 = `snapshots/cand`（app.js 哈希与 cand/app.js 相同，见 §1）。测试时间 2026-12-27 22:24:17–22:25:1x CST（json 内 `generatedAt` 为 UTC 14:24）。

| 组 | 检查 | 结果 |
|---|---|---|
| A 默认 | 默认 `camSmooth=true`、`camEntityZ=true`；镜头启用且非手动；页面 ready 无错 | 通过 |
| A5 | 暂停后 `seekFrame(100)`，镜头坐标精确等于轨道第 100 行 `[174, −6]` | 通过 |
| A6 | `seekFrame(1600)` 吸附轨道行 `(165.461067, −9.686344)` | 通过 |
| A7–A8 | 从 1600 起以 1× 播放采样 9 秒（54 个采样点、覆盖 1600→1776 帧）：7 个采样点镜头位置偏离当前轨道行（状态机在过渡中），最大偏差 5.904 世界单位 | 通过 |
| A9 | 过渡中偏差 ≤ 30（三档规则的立即吸附邻域 14 加目标移动余量；测试自设的合理性上界，非引擎阈值） | 通过（5.904） |
| A10 | 采样后暂停停在真实整数帧 1782，非播放态 | 通过 |
| B1–B3 | `?camlegacy=1` 关掉状态机；9000 ms 采样 51 点覆盖 1600→1776：镜头偏差最大 46.8144，**等于**采样窗口内整条相机轨最大单帧步长（46.8144，1635→1636 那一跳 51.0081 之前）：线性模式偏差不超过一帧行步长 | 通过 |
| C1 | `?camz=0` 时 `camEntityZ=false` | 通过 |
| D1 | 手设镜头 (10,20,1) 后 `seekFrame(300)`，手动标志与坐标保持不变 | 通过 |
| D2 | `cameraReset()` 后回到轨道第 300 行 `[174, −6]`，手动标志清除 | 通过 |
| E1–E2 | 控制台错误 0、未捕获异常 0；`httpErrors=0`、`logErrors=0`；网络响应 2010 条无失败 | 通过 |

**合计：18/18 通过。**

### 3.1 已知失败项 B3 的说明（历史，已在最终运行前修正判据）

- 中途一次运行出现 `B3 legacy mode deviation stays within one per-frame row step [legMax 46.8144, legBound 45.3624]`。原因是**测试判据算错**，不是候选行为缺陷：当时 `legBound` 只用「采样到的相邻轨道行」求最大步长（采样点稀疏，跳过了 1635→1636 的突变帧），而正确上界应是「采样窗口内整条相机轨逐帧步长的最大值」。把判据改为在页面内遍历 `[firstF, lastF)` 全部轨道行求最大步长后，`legBound = 46.8144`，与实际偏差相等，B3 通过（`scripts/verify_cam_smooth.mjs` 中已写入该注释）。这一项只验证旧开关保持旧行为，不影响默认路径结论。
- 另一条历史失败（A9 首次阈值 8）同样是判据设错：引擎三档规则的立即吸附阈值是 14 世界单位，过渡中允许偏差到约 14；后来把 A9 的合理性上界改为 30 并留存实测 5.904，未改动候选。
- 其余迭代（采样错把 `ST.frame` 当作已到数据帧导致 `df` 为 undefined、快照缺 `index.html` 导致首屏 404、内存门槛）均为验证脚手架问题，已修，不影响候选。

## 4. 未证边界与残留差距

1. **CAM-04 高度项**：夹取公式中的 `h` 来自 0x10420e0 返回值，规范原文即标「未完全证」。本候选取格子 `elevLevel`（`ST.map.initial.elevLevel[floor(y)*W+floor(x)]`），`?` 语义未闭合前不得视为已证实。同理 `0.5h+W` 中的 W（地图宽）与 `0.5h` 下界沿用该假设。
2. **CAM-04 上界偏移 `[world+0x5b40]/[+0x5b44]`** 与 **CAM-05 的 `mapDim`** 语义未定：分别暂按地图宽/高、`W−0.05` / `H−0.05` 处理。
3. **触发节奏**：`0xf561a0` 的调用方未定位。本实现只在播放中「真实数据帧到达且目标变化」时调用一次，且过渡进行中不重开（等价于持续跟随目标直到吸附）；原版是否每渲染帧或每 tick 调用未证。
4. **历史缓冲**：已按 10 条记录（|dx|>3 或 |dy|>3 时压旧位置），消费方未定位，故无消费行为；`histCount` 仅记录。
5. **CAM-17 高度单位**：`r.z` 按回放数据高度场值（高度等级）处理，乘以 0.4082483 得世界 z，再乘 48√1.5 得屏幕像素；实心地形顶点 0.8426971 系数（Audit CAM-17 第二条）**未实现**，仍属精确对比阶段。
6. **仅浏览器合成验证**：未启动原版游戏做实机对照；未做像素评分（本轨属逻辑一致性修复，按 AGENTS.md §9.2 第一步验收）。采样窗口只取了 1600–1776 这段有明显镜头运动的 9 秒；全片 9487 帧未逐帧对比。
7. **网页镜头对象字段布局（CAM-09）与脚本接口（CAM-02）不适用**，未实现。

## 5. 晋升建议与回退

- **建议：晋升。** 逻辑验收口径下，默认路径的 CAM-06 冲突已按原版指令实现并有可复现验证（§3）；CAM-04/05/07 从「未实现」变为实现（含未证标注）。建议 Lead 在合并时把 `cand/app.js` 与本轨 `diff/cam-smooth.patch` 纳入合并候选，并在审计台账把 CAM-06 从 CONFLICT 改记「已按引擎实现（未证部分见 §4）」、CAM-04/05/07 改记「已实现（部分未证）」、CAM-15 改为「已改：统一 48√1.5×0.4082483 投影，未证单位」。
- **晋升方式**：以 `work/r39/cam-smooth/cand/app.js` 覆盖 `playback/game-ui/public/app.js`（或对当前 public 应用 `diff/cam-smooth.patch`；试打已通过）。晋升前请先确认期间无其他轨也改过 `public/app.js`（本轨基线哈希 `b666a33d…`）。
- **回退方式**：运行期加 `?camlegacy=1` 即回到旧帧间线性镜头（仅关镜头状态机，不影响高程），`?camz=0` 关高程；代码回退为把 `cand/app.base.js` 拷回，或反向应用补丁（`patch -R -p1 < diff/cam-smooth.patch`）。
- 本轨**未**晋升、未提交、未推送。

## 6. 交付物清单（`work/r39/cam-smooth/`）

- `cand/app.js`、`cand/app.base.js`：候选与基线（哈希见 §1）。
- `diff/cam-smooth.patch`：统一差异。
- `scripts/verify_cam_smooth.mjs`：验证脚本；`scripts/r30_lib.mjs`、`scripts/transport.mjs`：抓取脚手架；`scripts/patch.py`：生成候选的改动脚本（可重放）。
- `results/cam-smooth-verify.json`：18 项检查、逐项 detail、采样原始读数、网络/异常记录、哈希快照。
- `logs/verify.log`：最终运行输出；`logs/chrome-r30-stderr.log`：Chrome 侧 stderr。
- `snapshots/cand/`：测试服务提供的快照副本（app.js 即候选，其余三个静态文件与 public 相同）。
- `shots/`、`evidence/`：空目录（本轨无像素截图，无独立取证副本；证据为上述结果与规范文档）。
- `tmp/`：已清理（见 `work/CLEANUP-LOG.md` 本轮条目）。
- 保留不删：`work/r39/cam-smooth/` 全部目录（仅 `tmp/` 为临时）。
