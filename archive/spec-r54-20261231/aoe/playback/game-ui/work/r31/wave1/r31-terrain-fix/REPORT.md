# R31 地形修复：连续共享顶点高程（R31-TER-FIX）

## 1. 结论

R30 晋升后 live 首页首帧地形大片纯黑多边形的根因已复现并定位：R30-TER 把每个地形格作为一个以格中心为轴的菱形，按该格自身的 `elevLevel` 整体抬升；相邻格高程不同时，两格的公共边被分别抬起、不再重合，缝隙里露出页面背景 `#080400`。修复方式是按 TER-14 的顶点高度规则，让每个网格顶点只有一个高度（与它所属的所有格一致），每个格画成四个顶点组成的四边形，相邻格精确共享顶点与边。修复后 6 个检查帧的最大黑色背景连通块从上万像素降到最多 19 像素（孤立抗锯齿像素，全帧共 100–270 个），地形无缝隙。

未改 public/；仅 `snap/app.js` 一处地形绘制段被替换（diff 86 行，`patches/r31-terrain-fix.patch`）。

## 2. 根因复现（A/B 对照）

同一无头 Chrome 脚本、同一数据，分别跑 R31 base（= 当前 public）和修复快照，各取 6 帧：

| 帧 | base 纯 `#080400` 像素 | base 最大连通块 | fix 纯 `#080400` 像素 | fix 最大连通块 |
|---|---|---|---|---|
| 0 | 3674 | 12720 | 159 | 11 |
| 1200 | 2281 | 13494（截图层） | 98 | 7 |
| 2400 | 2863 | 12751 | 149 | 8 |
| 3600 | 4279 | 15986 | 272 | 19 |
| 4800 | 3421 | 13150 | 225 | 18 |
| 6000 | 623 | 26776 | 149 | 8 |

（base 的连通块数值取自 1920×1080 全帧 PNG 的 8 连通统计，脚本 `/tmp/bgcomp.js` 同一口径；base 帧 0 的全帧截图与 `work/r30/gate/shots/r30-live-first-frame.png` **字节完全一致**，SHA-256 `3113ee09…`，即复现的就是 live 首页那一帧。）

- 排除项：同一次运行里贴图默认画法、崖壁调度、HUD、AI 都未改动（`diff -rq` base vs snap 只有 `app.js` 不同；且 base 帧 0 与 live 截图一致）。黑块边缘与地块高程轮廓吻合，位于 elevLevel 台阶边界（如左侧 x≈0–285、y≈590–800 与 683–802 两片，x≈1634–1919、y≈59–154 一片），非贴图缺失（缺失会整格缺色而非线状楔形）。
- base 帧 0 画布内纯背景 3674 像素、修复后 159 像素，且最大块 11 像素（散布在精灵边缘的抗锯齿），视觉上已无楔形。

## 3. 修复依据与实现

- 规范 TER-14（修订）：实心地形顶点高度 = `(elevLevel + 形状角内插核) × 0.8426971`（系数 [exe+0x374]，tan50°·√2/2）；屏幕投影按 `48·√(1.5)` 像素/世界 z 单位升起（CAM-15，`worldToScreen` 的 z 参数）。
- 共享顶点：对每个网格顶点 (vx,vy)，由与它相接的至多 4 个格分别求高度，取一致值。脚本 `scripts/selftest.mjs` 实测 14,637 个顶点 0 处分歧；顶点高度恰等于相邻格 `elevLevel` 的最大值（0 分歧），且每格角点处 17 种形状核的取值都是 0/1（0 处非二值）。
- 形状核：采用 `work/p1-spec/p1-terrain/CONTINUATION.md` §3.2 的 17 项表；该表在分析文档中标注“X/Y 哪个对应行/列初步译码待复核”。本修复用**全图顶点连续性**定出参数顺序：`kernel(shape, fy, fx)`（fx=顶点相对格列的偏移、fy=相对格行的偏移），即核的第一个参数量 X 接行内小数 `fy`、第二个 Y 接列内小数 `fx`；该顺序是唯一使所有相邻格在公共顶点高度相等的选择（错序时相邻格高程在公共边相差 1）。此处不改写规范原文，只把“实测确定参数顺序”作为实现依据写入本报告与代码注释。
- 绘制：每格 `path = 四个顶点的屏幕坐标`（A(x,y)→B(x+1,y)→C(x+1,y+1)→D(x,y+1)），纹理裁剪到该四边形，外接框按四顶点包围盒计算（兼容被抬升、非轴对齐的四边形）。`worldToScreen(x,y,z)` 已内含 `−CAM_Z_LIFT·z·s`，修复代码只传 z，不再手工减一次（避免旧 R30 手工 lift 与 R30-CAM 合并后双重抬升的风险）。
- 未做（如实记录）：引擎的每格 3×3 子顶点网格（UpdateSolidVertices 用 1/3 步长细分）与坡面/内插着色未实现；当前每个格内是四个角顶点之间的平面四边形（分段线性近似），地形起伏观感比原版“台阶+斜坡细分”略平。实体（建筑/单位）仍以 z=0 绘制，未随地势抬升（属其它轨道）。崖壁仍是独立地块对象（TER-19 结论），本轮未涉及。

## 4. 自测

- `node --check snap/app.js` 通过。
- `node scripts/selftest.mjs`：4 项通过（共享顶点高度一致性 0 分歧；17 种形状角值全为 0/1；顶点高度=相邻 elevLevel 最大值；相邻格边为共享顶点对）。
- 无头 Chrome（`scripts/fix_shot.mjs`，复用 `work/r30/gate` 的 harness，最小内存门槛 500MB、自动等内存窗口）：6/6 通过。检查项：启动就绪且 9487 帧、无页面报错；无渲染失败（spritesFailed=0、missingUi 空、ap failedImgs=0）；帧 0、1200、2400、3600、4800、6000 最大背景连通块 ≤100 像素；无控制台/日志报错；无 HTTP ≥ 400 与非取消网络失败。结果 `results/fix-selftest.json`、`results/fix-selftest2.log`，截图 `shots/fix-frame*.png`。
- 对照 base 同一脚本：`results/ab-base.json`、`results/ab-base.log`，截图 `shots/base-frame*.png`（帧 0 与 live 截图字节一致）。

## 5. 交付物与位置

- 修复快照：`playback/game-ui/work/r31/wave1/r31-terrain-fix/snap/app.js`（唯一改动文件，其余与 `work/r31/base` 相同）
- 补丁：`patches/r31-terrain-fix.patch`（86 行 diff）
- 报告与证据：`REPORT.md`、`shots/`（base/fix 各 6 帧 + 左区裁剪）、`results/`（JSON 与日志）
- 脚本：`scripts/fix_shot.mjs`（修复快照自测）、`scripts/ab_shot.mjs`（base 对照）、`scripts/selftest.mjs`（静态规则校验）、`scripts/fix_lib.mjs` / `transport.mjs`（从 r30 gate 复制、仅改路径）、`scripts/run_when_free.sh` / `run_ab.sh`（等内存窗口）

## 6. 合并提示

- 只替换 `app.js` 中 `draw()` 里的地形绘制段（从 `// R31-TER-FIX:` 注释起到 `// R30-COL COL-07` 之前）；该段完全自包含（不再用 `hw/hh`、旧的 `elev` lift、旧菱形循环）。
- 与 R30-CAM 不冲突：只调用 `worldToScreen(x,y,z)`；合并后若 `CAM_Z_LIFT` 被改，无需再改本段。
- 与 R30-COL 无冲突：COLORPIPE 后处理位置不变；`TERRAIN_UV_MODE` 世界对齐 UV 分支保留（pattern fill 仍按四边形裁剪）。
