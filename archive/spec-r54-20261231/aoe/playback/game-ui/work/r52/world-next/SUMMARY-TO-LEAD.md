# r52-world-next 交回 lead 摘要

## 交付物
- `playback/game-ui/work/r52/world-next/WORLD-RENDER-SPEC.md`：世界渲染（合成 / 光照 / 可见度 / 雾）全量静态规范，9 节 248 行。含：一帧顺序、中间表面、合成程序逐段公式（行号对齐 asm）、合成常量写入点、光照三项式与光照贴图生成、可见度数据结构/两套曲线/合成内用法、雾与噪声、世界其它 pass 归属、着色器完整性核对、未解清单、证据索引。
- 本线不产生任何默认代码改动（符合「规范产出后停下等用户确认」）。

## 关键结论（规范里已有，供总册合并引用）
1. 世界绘制只写中间表：清零 SceneRGB(+0x698)、Meta(+0x6a8)、Shadow(+0x6a0) 后，以 +0x698 为目标进世界入口；世界结束后主帧两次世界后处理，再绑 +0x6b0 跑全屏合成 `CombineTerrainSpriteSMP`（五张输入纹理 + 约 60 个常量）。
2. 合成次序 12 步（地形预修正 → 属性 → 场景采样 → 阴影 → 场景混合 → 光照 → 自阴影 → 场景α混合 → 距离雾 → 视野雾/边界/噪声 → 晕影 → 五步后处理 → 伽马 → 输出），本轮把行 12–71 与 500–581 按 asm 逐条翻译并订正了旧册的几处含糊处（地形色乘 g_TerrainTintColor 与辉光 lerp 是两步、距离雾是加性项、seen 混合按 α 分三种取权重）。
3. 光照常量三组值由二进制直接读出：diffuse (1.25,1.10,1.00)、ambient (.30,.30,.35)、base (.05,.10,.15)。
4. 界面/血条/文字不进合成后处理链（COL-09/21 一致）。

## 未闭合（规范 §8 已列，不补位）
呈现目标 sRGB（COL-U-01）、可见度调色表本体与 7 类语义（FOG U-1/U-7）、光照贴图 16 类分支语义（COL-U-08）、颜色预设选择规则（COL-U-07）、可见度 16bpp 上传字节序（W-U-01）、两次世界后处理内部（W-U-02）、调制纹理分支（W-U-03）、0x10290c360 常量写入来源（W-U-04）。

## 协作
- 与 spec-flow：帧入口/调度已在 spec-flow 证据；本册引用其地址并补世界内层规则。
- 与 spec-inventory：着色器 87 文件全量核对引用其清单；本册给「谁解释哪些着色器」的归属。
- 与 spec-ui / spec-state / spec-fx：交叉点只做指针，不重复定义。

## 下一步
世界部分规范已成稿，按用户指令停下等确认。若总册需要，我方可继续静态闭合 §8 的 W-U-01..04 与 FOG/COL 未解项。

## 第二轮（2026-12-29，按 lead m00990 要求继续静态闭合）
- 规范新增 §10：W-U-02 已闭合（两次「世界后处理」实为 HUD 覆盖层/线框/烟雾批次提交到场景 RGB 表，不是全屏后处理，已逐指令翻译并订正全文措辞）；W-U-04 部分闭合（0x10290c360 是视图/投影与尺寸常量刷新，不写光照色）；W-U-03 部分闭合（:72–83 为云/噪声坐标与三维梯度噪声，不读调制纹理）；COL-U-09 **改回未闭合**（按 r52-spec-inventory 更正：`resources/_common/dat/lightMaps.dat` 确实存在，73,800 字节=72 头+18 块×4096，正文为 18 张 64×64 字节矩阵取值 0..16；二进制无字面加载串，加载入口与用途未定位；另注明 modes/Pompeii 有独立的 water_json / colorcorrection_json / 调色表）；FOG U-1/U-7 改判闭合（所谓调色表是水体类型记录，雾色来自颜色校正预设字段）。
- 与 r52-spec-flow、r52-spec-inventory 已交叉：世界入口唯一调用者 0x10290c6a4；帧内顶层次序；11 处 dispatch 四组列表；全部相关着色器归属（合成仅 CombineTerrainSpriteSMP；抗锯齿 antialias；辉光 bloomfilterhorz/vert 4/8/12/16 + downsample4 + CopyDirect；无专用可见度上传着色器）。
- 仍为静态边界（写入 §10.2/10.4 并给后续路径）：W-U-01 设备层 vtable+0x180、COL-U-01 呈现格式、COL-U-02（属 spec-ui）、COL-U-07 渐变触发者、COL-U-08 分支语义、FOG U-2/U-4/U-8/U-9/U-10、W-U-04 光照常量写入点、W-U-03 调制纹理采样点。
- 新证据：logs/f_1029164c4.txt、logs/f_102915eb4.txt。

## 第三轮（2026-12-29，按 lead m01101）
- 新增 §11.1 M28 地形混合层纹理生成 0x10295cf20（GenerateBlendTextureLayers）全流程八步：唯一调用点 0x102963034；输入为 renderer、层描述结构体、标志 w2；每层由类型 A/B 与记录字段 +0x60（整数权重）比较，逐格四邻 64 位掩码检查，生成 0x24/0x20/0x18 字节记录数组，收尾写回 x1+0x18/+0x20/+0x28 并创建名为 TerrainBlendVB、TerrainBlendIB 的两张缓冲（0x103443cc4、0x10343f160）；语义层（掩码类别、0x1046166a0 表、+0xf8 覆盖字段含义）列入未证，交地形分册确认。证据 logs/m28_10295cf20.txt（1252 行）。
- 新增 §11.2 M48 第二入口 0x1035193d8 登记：双关时一帧纯 2D 合成（0x10290c5c0(r,0,0,0) 只走前置上传/最终拷贝/界面尾段），无直接调用者；完整语义交叉引用 r52-spec-flow PIPELINE.md §5.3（总流程 C 字）。
- §1 第 12 步核对：实为条件段——tbnz [this+0x2a7] 位0，或浮点 [this+0x158]≠0，或 [this+0x160]≠0，任一才进入；全不成立跳到 0x10290d120。已按此订正（与 spec-flow v2 一致）。

## 第四轮（2026-12-29，按 lead m01164，回应 inventory 第二轮对照）
- 新增 §12：地形四条着色程序（TerrainSelect / TerrainSolidLayer / TerrainWireframe / TerrainLightmapDebug）规则与入口；世界各类绘制入口表（总入口、派发器、提交、地形帧段、精灵、粒子、火星）；small-trees 与 graphics_x1/x2.txt 归属判定；shadow.col 与 g_ShadowColor 关系（未证，新增 COL-U-10）；旧 p1-color/fog/terrain 全量条目本机复证表（逐条标「本机复核」/「沿用旧分册」）；新增未解 W-U-05/W-U-06。
- 要点：TerrainSolidLayer 逐指令为 底色·(1−遮罩) + 图层·遮罩、alpha 0；TerrainSelect 为常量色乘选择强度；TerrainWireframe 常量色；TerrainLightmapDebug 调试路径且调用者未找到。small-trees 只有 104 个 sld、加载入口未闭合；graphics_x1/x2.txt 位置已按 R45 重判定正：位于 resources/_common/drs/graphics_x1.txt（137 B，6 行）与 graphics_x2.txt（491 B，22 行）、确实存在，纯文本类别标题、程序无字面引用，判定仍为非渲染规则、不属本机读取路径（§12.8 更正记录）。shadow.col 读取函数与调用方（BaseWorld.cpp）已复核：256 项字节表挂对象 +8，与合成常量 g_ShadowColor（预设 shadow_color 字段）关系无直接链，不得称二者相同。抗锯齿条件段已与 spec-flow v2 一致（§1 第 12 步）。
