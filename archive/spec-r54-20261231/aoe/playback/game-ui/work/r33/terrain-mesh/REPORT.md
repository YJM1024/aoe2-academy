# R33 地形网格（r33-terrain-mesh）报告

任务：按《地形渲染规范·终版》（work/p1-spec/p1-terrain/SPEC-FINAL.md）把现行默认 app.js（sha256 7738a650…，339,806 B，未改动）的地形缺口补齐：子顶点/高度、法向/亮度、共享边一致、无黑块。候选只存在于本目录 snap/，不改 public。

## 一、结论

1. 规范 §5 一句话里「高度场系数 0.4082483」与「实心顶点按每格 3×3 顶点布置、四角掩码 × 0.8426970 写入」被此前读作同一个顶点缓冲。本轮反汇编核实：这是两条不同的数据，写进不同的缓冲。
   - 实心地形顶点缓冲每格 4 个顶点（全部位于格子的四个整数角），其高度来自高度场 `heightField[i,j]=(elevLevel+shapeKernel(shape,0,0))×0.4082483`，按下标截断到地图范围读取。依据：CreateSolidVertices 0x102959f98（分配 4·W·H 项、每项 32 字节，缓冲名 TerrainSolidVB），vertexfill 0x10295a3d4（逐格写入偏移 0x00/0x20/0x40/0x60，高度读 [terrain+0x388]，即 GenerateHeightfield 0x10295fcfc 用 [terrain+0x370]=0.4082483 乘出的高度场），边界格复制邻格顶点。证据文件：work/p1-spec/p1-terrain/evidence2/disasm/fn_0x102959f98_record.txt、fn_0x10295a3d4_vertexfill.txt、fn_0x10295fcfc_GenerateHeightfield.txt、fn_0x102fb16f0_getTerrainHeight.txt。
   - 每格 3×3 的子顶点循环在 UpdateSolidVertices 0x102960114 内，只写光照贴图漫反射字节 [terrain+0x320] 与法向数组 [terrain+0x3a8]（12 字节/格），用的是 [terrain+0x374]=0.8426970；它不写实心顶点缓冲 [terrain+0x2e8]。证据文件：evidence2/disasm/fn_UpdateSolidVertices_*.txt、本轮完整反汇编补发 tmp/usv.asm 与 tmp/usv_tail.asm。
   - 顶点着色器反射（evidence/reflection/TerrainSolid_vs.*）只读投影矩阵与地图宽高；像素着色器只用 g_TileTexture 与各向异性采样器；法向/亮度不在实心地形绘制链路上消费。所以「按 3×3 顶点网格做细分」不是实心地形的行为，本轮不实现；3×3 的产物（光照贴图与法向）属于光照/属性通道，未在本轨落地（未解项）。
2. 现行 R31 共享顶点四角四边形结构是对的，错在高度取值：R31 用 `max(相邻格 elev + 核四角) × 0.8426970`。候选把高度改为上述引擎高度场规则（同一 0.4082483 系数），网格拓扑、投影公式、共享顶点做法、绘制其余部分不变。
3. 效果（同帧 18 帧 old=base（public 副本）vs new=snap）：
   - 与旧默认相比：世界区内像素变化显著（完整图世界 SSIM 0.857–0.977，整屏 0.898–0.953），说明抬升高度从约两倍降到引擎值后，地形上下移动可达约 77 像素（1.303 高度单位）。
   - 与原版参考帧相比（世界区 340,100–1530,940）：18 帧中 9 帧提升（+0.010 左右），9 帧微降（−0.0012）；平均 +0.0045。帧 09–17（暂停、高缩放/后段镜头）一致提升；帧 01–08 与 18 微降。SSIM 只作证据不作门槛。
   - 无黑块/空洞：旧默认和候选在同一区域都无新增封闭黑区；暂停帧 09 候选的屏幕上方纯黑区是地图之外（原版参考帧同一区域也是黑，面积 130,516 px，候选 123,344 px，旧默认 103,584 px），是抬高后地图上边界与参考更接近，不是破洞。
   - 自测（scripts/selftest.mjs）：14,641 个屏幕顶点网格无 NaN；2,024 个可见四边形全部为严格共享顶点的格四边形（bad=0）；每个顶点坐标唯一；坐标与独立公式最大误差 0。
   - 数值对比（与 R31 规则）：14,641 个格顶点中 2,667 个高度不同，最大差 1.3033461 高度单位 ≈ 76.62 px；抬升角为高的格 1,222/14,400（形状 3,5,6,11,13,14,16 的角核为 1）。

## 二、规则→实现对应（snap/app.js 1452–1532，diff 见 diff/terrain-mesh.diff）

| 规范条目 | 实现 |
|---|---|
| §5 高度场：`(elevLevel + 形状角内插核)×0.4082483` | `vH[vy*VW+vx] = elev[cy*W+cx] + TER_K[sh](0,0)`，`z = vH * TER_HZ(0.4082483)`；格索引 `cy=min(vy,H-1)`、`cx=min(vx,W-1)` 对应 vertexfill 的截断读取（0x10295a4f8..0x10295a538）。整数顶点处的核值由角核 `(X,Y)=(0,0)` 取值（连续片上的分段线性核在角点为 0 或 1）。 |
| 实心顶点 = 每格 4 个整数角顶点、四角共享 | 保留 R31 的 `vH` 共享顶点 + 每格四边形四角取同一顶点；顶点数与索引与 CreateSolidVertices 的 4 顶点/格一致。 |
| 顶点投影（u=col+row, v=(row−col)/2, 抬升 48√1.5 px/世界单位） | 保留 R32 的屏幕坐标表（每帧一次投影，(W+1)×(H+1)），只把 z 换成高度场值。 |
| 法向、3×3 光照贴图（0.8426970） | 不实现：3×3 循环写入的是光照贴图与法向，不是实心顶点；当前渲染链路不消费法向。记入未解项/后续。 |
| 贴图、遮罩、混合（§3） | 未改（R31 现状：贴图 pattern + 纹理缩略图回退），本轨范围外。 |

## 三、未解项（如实记录）

1. 3×3 子顶点网格的产物（光照贴图漫反射与每格法向）属光照/法向通道：本轮已定位其写入位置与系数，但现行页面的光照/属性通道尚未按 §4 实现，因此未接入；不存在把 3×3 当作实心顶点网格的引擎依据。
2. 形状核表方向（TER_K 的 X/Y 参数）在角点与连续片取值已在本轨复核（角点取值与旧实现一致，连续性检查 0 失配），但 U1 的形状语义（朝向）仍是规范未解项，本轨未新增结论。
3. 轮廓/背面剔除、LOD 与 mip 对地形顶点的影响未核查；本轨只改顶点高度。
4. 形状核在格内（非角点）的取值未经正式实现（当前只在整数顶点用角值），因为实心顶点只在整数角。
5. 实体高度 z 未接入（仍按 r.z 既有做法）。

## 四、回退

候选未进入 public。回退即丢弃 snap/ 与 diff/ 即可；若已合入，把 diff/terrain-mesh.diff 反向应用（patch -R）恢复 R31 块，或从 base/app.js（sha256 7738a650…）复制 app.js。public/app.js 未被修改（sha256 7738a650d38268424480ff90f4f26a3b6cf2eed16e68e1a5ebf3ec11ba3bbd26）。

## 五、文件与哈希

- snap/app.js（候选，339,200 B）：sha256 539ba29a29f713b09b6bf81bdc3bff1756bbdd7c990661c5c0eb669dedf57e07；`node --check` 通过。
- base/app.js（public 副本）：sha256 7738a650d38268424480ff90f4f26a3b6cf2eed16e68e1a5ebf3ec11ba3bbd26。
- diff/terrain-mesh.diff（70 行）：sha256 3747260196175a3af4e0ab40205d73577fceb90b5146efd50b26c2f85a7c0c1d。
- scripts/selftest.mjs（从工作区根运行 `node playback/game-ui/work/r33/terrain-mesh/scripts/selftest.mjs`）：最后输出 SELFTEST PASSED。
- scripts/score_mesh.py（旧/候选 18 帧对比）、results/score-mesh.json；采集 results/r33-capture.json（36 张截图：shots/old-*.png、shots/new-*.png，无网络失败/异常/控制台错误）。
- 采集工具：scripts/r25_capture.mjs（改 SNAPS 指向 base/snap）、transport.mjs、specs18.json（自 work/r32/world-hud/scripts 复制）；一次一个无头 Chrome，顺序跑完退出。
- 截图证据：results/diff-hd-01.png、diff-hd-09.png、diff-hd-18.png；results/old-top-hd09.png / new-top-hd09.png / ref-top-hd09.png。
- 反汇编补充证据：tmp/usv.asm、tmp/usv_tail.asm（UpdateSolidVertices 全函数）。

## 六、决定记录

1. 不实现 3×3 子顶点网格：规范原句把它与实心顶点并列，但反汇编证明其写入目标（光照贴图、法向）不是实心顶点缓冲；按「以原版引擎为准」采用高度场+4 顶点/格，并把 3×3 归入未实现的光照/法向通道。
2. 高度系数用 0.4082483（[terrain+0x370]），不用 0.8426970（[terrain+0x374]，属 3×3 光照/法向循环）。
3. 边界顶点用截断格索引（与 vertexfill 的 clamp 一致），不再用 R31 的邻格最大值。
