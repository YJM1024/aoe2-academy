# R33 terrain-blend 内部追查记录（只读分析 + 快照改动）

基线 public/app.js sha256 7738a650d38268424480ff90f4f26a3b6cf2eed16e68e1a5ebf3ec11ba3bbd26（未改）。

## 1. 运行期地形记录（0x1f0 字节/条）由文本解析器 0x102fae254 填充

- 格式串 0x1041dd897（"%hd %s %s %d %d %d %hd ..."），扫描例程 0x100bae770 / 0x100bae770 是 sscanf 型文字解析。
- 0x102fae7cc: `ldur w8,[x29,#-0xa0]; str w8,[x26,#0x60]`；0x102fae7d4: `ldur w8,[x29,#-0xa4]; str w8,[x26,#0x64]`。
- 栈槽 -0xa0 / -0xa4 在 0x102fae454..0x102fae458 作为输出指针进参数区，与 DAT 结构 genieutils terrainblock.py 字段顺序（wwise_sound_id, wwise_sound_stop_id, blend_priority, blend_type, overlay_mask_name）一致：+0x60=blend_priority、+0x64=blend_type。
- 旁证（数据）：R31 terrain-blend-fields.json 中 DAT blendType 与运行时 state 的 TerrainType.drawClass 完全对应（134/134：0↔null 62 条、1↔1 10、2↔2 11、3↔3 15、4↔4 9、5↔5 10、6↔6 4、7↔7 13）；blendPriority 与运行时 drawLevel 133/134 相等（唯一例外 69 Very Evil Fog，drawLevel 为 None）。运行时 TerrainType 字段无 blend_type 名，drawClass/drawLevel 即其投影。

## 2. 8×8 混合矩阵 0x104d38168（程序常量，逐字读取）

row0 [2,3,2,1,1,6,5,4]
row1 [3,3,3,1,1,6,5,4]
row2 [2,3,2,1,1,6,1,4]
row3 [1,1,1,0,7,6,5,4]
row4 [1,1,1,7,7,6,5,4]
row5 [6,6,6,6,6,6,5,4]
row6 [5,5,1,5,5,5,5,4]
row7 [4,3,4,4,4,4,4,4]

GenerateBlendTextureLayers 0x10295cf38：
- 0x10295d020 ldrb w8,[x24] = 当前记录自身 type；0x10295d034 ldr w11,[x24,#4] = 其 layer；layer≠−1 时 0x10295d040 `and x8,x11,#0xff`，否则 x8 保持自身 type。0x10295d06c umaddl x8,w8,w12,x9 → 0x10295d070 `ldrsw x8,[x8,#0x64]` → [sp+0x60]。**列号 = 当前记录（自身或覆盖图层）的 blend_type**。
- 0x10295d178 `and w11,w25,#0xff`（w25 = 0x102fb1590 取该格"覆盖类型"：tilegrid 单元 +0x39 缓存非 0xff 用它，否则 +9 底色），存入 [sp+0x70]（0x10295d1d4/0x10295d264）。0x10295d6cc..0x10295d6fc：`and w9,w19,#0xff; cmn w19,#-1; ldr x10,[sp,#0x70]; csel x9,x10,x9,eq` → `umaddl ... #0x1f0` → `ldrsw x8,[x8,#0x64]` → 作行号；`ldr x9,[sp,#0x60]; ldrsw x8,[x8,x9,lsl#2]` → 桶号（0..8），落 sp+0xd0 起 9 个桶（步长 0x18）。**行号 = 该格覆盖类型（layer 为 −1 时取底色类型）的 blend_type**；列号 = 当前记录 blend_type。两者都是 desc+0x64。
- 因此「blend_type(0..7) → 矩阵下标」换算已由程序证实：下标直接就是 desc+0x64 的取值，无额外映射。
- 上一句的「当前记录」来自 [mapobj+0x48] 向量里的 8 字节记录 {terrainType ldrb, layerId}（0x10295d018/0x10295d020/0x10295d034），并非回放格记录；邻格 3×3 比较含优先级（+0x60×1000）判定。

## 3. 0x103239554 绘制设置（逐格取图）

- 0x1032399c4 起：取渲染单元记录 x25（0x10295a148 返回对应当前 terrainType 的 32 字节"类型记录"：[0]=type,[4]=layer,[8]=...；此处 w23=[x25+8]）；0x103239a00 `bl 0x103245aa0(w23)` = 混合表[桶号]。w23 为 0x10295cf38 按桶攒出的渲染条目 +8。
- 0x103239cb0 起（layer 分支）：w27=[x23] 底色类型、w23=[x23+4] 图层类型、w26=[x20+8] 桶号。0x103239cb4 `bl 0x103245ab4(w23)` = 地形贴图表[图层类型]；0x103239cc8 `bl 0x103245b28(w23)` = 掩码向量[图层类型].+0x18 → 掩码下标 → 缓存+0x3f0 掩码纹理；0x103239b14 `bl 0x103245aa0(w26)` = 混合表[桶号]。
- 结论：图层分支的遮罩取**图层地形类型自己的 overlayMaskName**（+0x3d8 向量按地形类型 id 建索引，来自 0x103241d3c 加载器）；该类型名为空 → 加载器回落 blend_mask_01.png。四种图层类型：3 Dirt 3(g_ds3, dirt.png)、6 Dirt(g_des, dirt.png)、11 Dirt 2(g_ds2, dirt.png)、41 Savannah(g_gr5, 无遮罩名 → blend_mask_01.png)。
- 0x103239c5c `cmn w8,#-1; b.eq`（layer==−1）置 g_OverlayForEdges=0.0，layer≠−1 置 1.0（对应 TerrainBlend_ps 第 14–23 行分支）。非图层格：只输出底色 rgb，混合纹理仅作为输出第四通道（红色通道）——该 alpha 的后续消费者在 CombineTerrainSpriteSMP_ps 中未找到读取 → 可见效果未证。

## 4. 回放「混合编号列」

- 回放状态模型 MapTile 只有 4 个标量字段（terrainType/shape/elevLevel/layerType，replay-format/schema/state_schema.json），无 blend 字段；scene FORMAT 亦只导出这四列。混合编号是渲染端派生量（0x10295cf38 的桶号，写进渲染条目 +8），不是回放数据。
- 原始场景记录（capture-short gostate 流）解码模型同样只有这四字段，故无法"补导该列"；但由 §2 的矩阵可以用 terrainType/layerType + 地形表的 blend_type 推出（还须复刻邻格优先/边界位逻辑，本轮未做完整复刻，故只作说明不做全量渲染）。

## 5. 缺口（如实保留）

- 非图层格的混合桶/混合纹理可见效果：桶号可推但 alpha 消费者不明；且完整邻格主导判定（优先级、边位）未复刻 → 不渲染混合纹理，不猜。
- 贴图相位 (4.5,0.5)/mip1 未证：快照不改默认，混合模式实验开关 `?terrain=blend`，UV 用已证的 u=fmod(col,10)/10 世界格坐标（无相位常量）。
- Canvas 2D 的图案采样为双线性、忽略高程 z 抬升后的 3D 纹理插值；正交引擎用各向异性。皆为实验近似，不进入正式默认。
- 掩码项 +0x18 的赋值点：加载器里 [x29,#-0x70] = 掩码向量中匹配名的下标（0x103241f98 加载后压入 +0x3f0，0x103241e94 取 +0x18），即「同组同名的遮罩去重下标」；跨地形类型按名字复用。此项本轮定位到写值处，语义合理但未做逐值验证。
