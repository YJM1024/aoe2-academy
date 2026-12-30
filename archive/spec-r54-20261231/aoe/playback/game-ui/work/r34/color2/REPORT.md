# R34 配色线 2：光照贴图按地形网格采样 + 单位/建筑光照系数（候选，未转正）

## 1. 结论

在 R33 配色管线的候选副本 `snap/`（相对 `public/`）上做了两项有规范依据的改动，均为候选，**未改动 public/、未提交、未删除任何文件**：

- **COL-02/COL-24 地形光照贴图按原版投影网格采样**：R33 用一张平面仿射把 3W×3H 光照贴图画到屏幕上，忽略了地形顶点的高度抬升，导致高地格上的光斑位置偏移、在地图边缘外溢。现在每个地形格按原版的地形三角划分（a-b-d / b-c-d）和顶点高度投影，逐三角求解"贴图坐标→屏幕坐标"的仿射后裁剪绘制；四角同高的格子按高度分组用一条裁剪路径一次绘出（与逐三角路径像素一致）。
- **COL-03 场景对象（单位/建筑）光照系数**：精灵着色器在本体屏幕位置采样地形属性纹理的第三分量（即光照标量），把 rgb 和 alpha 同乘 `1 − 0.05·saturate(l+0.25)²`（0.95—1）。在每个精灵四边形中心用同一高度抬升修正后的逆相机仿射做双线性采样，得到系数，用画布 `globalAlpha` 在合成时对 rgb 和 alpha 同乘（等价于着色器的 rgb×c, a×c）。阴影层不乘（SpriteShadows_ps 不采样地形属性），UI/HUD 不在世界画布上、不受影响。

## 2. 依据

- COL-02：地形光色 = 地形色 × (diffuse·l + ambient + base)，l 为光照贴图通道。
- COL-24/25：光照贴图由高度场→逐格法线→3× 上采样得到，3W×3H 纹理存于地形属性纹理第三分量。
- TER-17/CAM-15：地形网格顶点带高度抬升，屏幕坐标 = 投影 - CAM_Z_LIFT·z·s，z = 高度场 × 0.4082483；R33 app.js 地形网格即用此式（vH、terrainScreenX/Y）。
- COL-03 / SP-17：Sprites_ps :103-110（见 `work/p1-spec/p1-sprites/SPEC.md` SP-17，asm 在 `evidence/shader/Sprites_ps.asm`）——`sample TEMP3, TEMP0.yzyy, RESOURCE11` 在本体屏幕 UV 采样地形属性第三分量，`add .25 → mul ² → mad -0.05, 1`，`mul TEMP1, TEMP1, TEMP2.xxxx`；只在地形属性模式 ≥2 时生效。

## 3. 实现位置

- `snap/colorlight.js`：新增 `tri(...)`（三对应点仿射求解 + 裁剪绘制）、改写 `apply(ctx,o)` 的 `o.mesh` 分支（按地形格/高度投影）、新增并导出 `spriteCoeff(o,sx,sy)`（含与地形光层相同的高度抬升修正，两次固定点迭代求所在格高度）。
- `snap/app.js`：`R33_LIGHT.apply` 调用增加 `mesh:true, screenX: terrainScreenX, screenY: terrainScreenY, VW, heights: vH`；新增 `r34SpriteLight(sx,sy)` 及在 assetpack 主路径（含 player 合成路径/无 player 路径）与 sample 路径两处精灵绘制前设置 `ctx.globalAlpha`，绘制后恢复 1。`ST.r34Heights/r34VW` 记下本帧高度网格；`ST.r34LitSprites` 计数。
- 回退：`?colorlight=0` 保持 R33 回退路径（光线/后处理/精灵系数全关）；候选默认 ON 仅指候选副本内。

## 4. 验证（headless Chrome，1920×1080，单实例顺序执行，自有端口；无 console 错误/异常/网络失败）

- 自测 `node scripts/test_color2.mjs`：17 项全过（public 哈希未变、R33 常量/grade/lightColour 未变、光照贴图尺寸与取值域、spriteCoeff 三个定值：l=0→0.996875、l=0.5→0.971875、l=1→0.95、界内范围、缓存缺失与界外返回 1）。
- 18 帧方向性对照（参考图未对齐，仅方向参考）：`results/score-f18c.json`（最终候选，含高度修正）与 `results/score-f18.json`（仅地形网格采样）。全帧 RGB-SSIM 均值：R33 0.238243 → 最终候选 0.239493（+0.001249，18 帧全部改善）；RGB 均值绝对误差 51.696 → 51.459。仅地形网格采样时为 0.238214（略低于 R33，-0.00003）；精灵系数贡献了全部净改善。
- 回退等价：`?colorlight=0` 与 R33 公开版 off 像素一致（rollback2：public+`?colorlight=0` 与本候选+`?colorlight=0` 逐像素为 0 差异）。注意：R33 公开版默认（开）与新捕获 base 有 170 万像素差异，这是 R33 使用 `performance.now` 或环境差异导致的非确定性（与本次改动无关：baseoff 与 off 也一致说明，两者都在快照内确定性一致）。
- 性能（headless 软件绘制，frame 1666，6 次 seek 中位数）：base 64.4ms → 候选 78.6ms（+14.2ms；另有两次测量 63.7→80.2、62.2→76.6，波动来自环境）。

## 5. 未完成 / 继续事项（如实）

- 精灵系数取"每个精灵四边形中心一个值"（canvas 2D 无逐像素着色器钩子）；原版按像素采样。对大面积建筑有轻微近似。
- 3×3 子顶点网格（COL-30）语义未证，未实现。
- COL-06 场景 alpha、COL-07 预设选择规则、gamma 浮点、泛光/抗锯齿/模糊/暗角（ENG-05..16 部分未解）、水体、动态阴影、战争迷雾、标记未动。
- 后处理 `applyPost` 仍对整个画布（含单位）执行，而 COL-09/21 规定只有 Combine 读取后处理常量、HUD 不读；当前把世界层（地形+单位）整体后处理是 R33 既有近似，未改。
- 候选文件：`snap/app.js`、`snap/colorlight.js`；差异 `out/app.diff`、`out/colorlight.diff`；哈希 `out/sha256.txt`。候选处于可转正状态（自测通过、回退路径保留），建议由 Lead 决定是否合入 public 并重跑 R33 集成测试（其期望公开哈希会随之更新）。
