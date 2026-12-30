<!-- r54:nav:start -->
# P03 §4–§9 光照、可见度与雾、其它 pass、完整性与证据

> r54 金字塔篇文件 · **V03-C03** · 所属卷：[V03　世界渲染：合成、光照、可见度与雾](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L745–L865（121 行） |
| 原文字节 | 12,612 |
| 本篇原文 sha256 | `132367a2e73381fc1fd28400e1e79765bced530df10d491c0f399577c2a163da` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V03-C02](02-combine-program.md) · 下一篇：[V03-C04](04-round2-round3.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L745　4. 光照（COL-02/03/24/25/30）
- L747　4.1 地形与建筑（COL-02）
- L752　4.2 精灵（COL-03）
- L756　4.3 光照贴图生成（COL-24/25/30；程序：0x10295fcfc、0x102960114）
- L763　4.4 物体对象明暗的另一个来源
- L768　5. 可见度与雾（FOG-01..05、3.1–3.7、4.x）
- L770　5.1 数据结构与生成（FOG-01/03；程序 0x10295f0f8 / 0x10295eff8 / 0x102960114）
- L785　5.2 渲染阶段两条曲线（FOG-3.1/3.2；着色器 `TerrainAttributes_ps:10–15,22`）
- L796　5.3 合成程序中的使用（FOG-3.3/3.4）
- L804　5.4 状态→颜色 与 实体可见性（FOG-02/04/05、§4）
- L811　6. 世界其它 pass（归属本册范围外的分册，此处登记其与合成的关系）
- L826　7. 完整性核对（着色器全量枚举）
- L835　8. 未解与取证边界（不得以推断补位）
- L857　9. 证据索引（本机只读，全部静态）

<!-- r54:nav:end -->
<!-- r54:src:start -->
### 4. 光照（COL-02/03/24/25/30）

#### 4.1 地形与建筑（COL-02）
- 颜色 = 地形色 × (漫射·light.x + 环境 + 基底)。无逐光源、无方向光累加、无地形高光。
- 常量值（W-03）：漫射 (1.25, 1.10, 1.00)、环境 (0.30, 0.30, 0.35)、基底 (0.05, 0.10, 0.15)。第四分量分别为 1.0、0.35、0.15。
- 适用范围：合成程序覆盖的陆地地形与进入 Scene RGB 的场景对象；水面另算（§6.1）。

#### 4.2 精灵（COL-03）
- `Sprites_ps` / `SpritesSLD_ps`：采样地形属性纹理 t11（SLD 为 t15）取第三分量 z：`k = 1 − 0.05·sat(light.z + 0.25)²`，`v3.x` 取整小于 2 时 k 取 1；乘入精灵颜色。系数范围 0.95–1。
- 精灵着色器不读任何可见度常量（FOG-3.5）。

#### 4.3 光照贴图生成（COL-24/25/30；程序：0x10295fcfc、0x102960114）
1. 高度场：`+0x388` 为宽×高 float32；每格调用 `0x102fb16f0(terrain, x, y, 1)` 取值乘 `+0x370` 写入。
2. 法线：`+0x3a8` 宽×高×12 字节 float3；中心与上下左右四邻高度差，按单位轴向量固定次序组合，归一化（0x1028d0698）；邻域越界夹边界。
3. 三倍放大：`+0x320` 为 3W×3H 单通道 8 位；每输出像素取 3×3 邻域、固定权重四角 a=0.057118267、四边 b=0.12475775、中心 c=0.27249599（和=1）；×255+0.5 取整钳 [0,255]（COL-25）；放大后置 `+0x351=1` 表示需重传。
4. 逐像素权重分支（COL-30，`0x102960114`）：每格内 3×3 像素按地形类型（1..16）取 16 条公式之一得四角权重与标量 α；减 K·α（K=[x19+0x374]）得相对中心四角向量并归一化；加 MT19937 温度变换抖动点归一化后与 −dir 点积写入逐像素 float 数组（3W×3H 行主序）。16 条闭式见 COL-30 原文（144 组仿真一致）；**编号→地形名的对应、非 1..16 分支、输出标量的下游读取者未证**（COL-U-08）。
5. 生成的通道被属性着色器采到 `o0.zw`（`TerrainAttributes_ps:14–15 sample r0, v1.zw, t1; mov o0.zw, r0.xy`），合成程序用 `attr.z` 作漫射项系数（COL-02）。

#### 4.4 物体对象明暗的另一个来源
- `g_ModulationTexture`（A8，`+0x6a0`，每帧清零）在合成程序 `:74–83` 参与云/距离类调制（`g_Cloud*`、`g_DistanceFog*`、`g_OptionFogBorder` 等）；`g_OptionDamage` 在 `:304–348` 附近决定受损着色路径（详见 p1-sprites 分册 SP 编号）。此处仅登记其在合成中的位置。

---

### 5. 可见度与雾（FOG-01..05、3.1–3.7、4.x）

#### 5.1 数据结构与生成（FOG-01/03；程序 0x10295f0f8 / 0x10295eff8 / 0x102960114）
- 地形对象字段：`+0x2f0` 可见度纹理；`+0x2f8` 3 倍光照/属性纹理；`+0x300` 水类型纹理；`+0x308` 每格 4 字节记录缓冲（x26 指向第 2 字节）；`+0x320` 每格 9×4 字节 3W×3H 缓冲；`+0x338` 每格 1 字节类别缓冲；`+0x350/+0x351` 更新标记。
- 每格查询 `0x10340e100(world, col, row)`（越界→0），返回码 → 写入记录两个字节：

| 返回码 | 字节1 | 字节2 |
|---|---|---|
| 0x00 | 0x00 | 0x00 |
| 0x40 | 0x70 | 0x70 |
| 0x0F | 0xFF | 0xFF |
| 0x80（其他非零） | 0x00 | 0xFF |

- 9 权重卷积（FOG-3.7，0x102960114）：3W×3H float 工作数组（全局 0x1055a6920）每输出点取 3×3 邻域、9 权重 [a,b,a,b,c,b,a,b,a] 同上值（与光照放大同组常量）；×255+0.5 取整钳 [0,255]，写入字节、第 4 字节 0；备用单点路径为死代码（[sp,#4] 只有值 1 一处写入），不作行为依据。
- 输出上传为 3 倍纹理 `+0x2f8`。**可见度纹理 16bpp 的字节序/格式（设备层 vtable+0x180）静态读不到**（FOG U-?，见 §8）。
- `g_FogWeakness` 全静态唯一写点 0x102903750，值 1.515（对象 +0x14c）。

#### 5.2 渲染阶段两条曲线（FOG-3.1/3.2；着色器 `TerrainAttributes_ps:10–15,22`）
- 采样坐标 = 地形顶点格坐标 ÷ 地图宽高（`TerrainSolid_vs_vs` 中 `div o1.zw, v0.xxxy, cb0[4].xxxy`）；`TerrainAttributes_ps` 用 `sample r1, v1.zw, t0, s1`（双线性）。
- 记采样可见度两分量为 (R, G)，输出权重 x、y：

| `g_OptionFogBorder` | 属性 R（x） | 属性 G（y） |
|---|---|---|
| 开 | sat((R−0.5)·1.5+0.5) | sat((G−0.5)·2.0+0.5) |
| 关 | sat((R−0.5)·2.0+0.5) | sat((G−0.5)·5.0+0.5) |

- 属性 z、w = 光照贴图第一、第二通道（`sample r0, v1.zw, t1; mov o0.zw, r0.xy`）。

#### 5.3 合成程序中的使用（FOG-3.3/3.4）
- `r1.x` 距离雾开关（`cb0[2].x`），`r1.y` 视野雾开关（`cb0[2].y`），`r1.z` `g_OptionFogBorder`（`cb0[3].x`），`r1.w` 晕影开关（`cb0[3].z`）（`:65,72`）。
- `:530 movc r1.xz, r1.z, r8.xy, r2.wx` 选两个权重；`:535/538` 两次 mad 混合；`:544,558–564` 权重驱动晕影。
- 雾色 = `g_FogTintColor`（cb0[5].xyz，偏移 80），数值来自 `colorcorrection.json`（Default 0.25,0.25,0.25；Desert 0.30,0.15,0.075）。Default 其他：`g_DistanceFogColor`=0.25,0.25,0.25、`g_DistanceFogVisibleIntensity`=0.25、`g_fogCellSize`=2、`g_fogFadeAmount`=0.5（`fog_seen_land_mult`）、`fog_anim_speed`=7500、`g_Res`=1920×1080。
- 雾色噪声：2D 梯度值噪声 4 次求值三层频率 (0.5,0.5)/(4,4)/(8,8)，乘 `g_OptionFogIntensity`×0.1 后加到雾色。
- 可见度权重分段线性（斜率 2、折点 0.5），乘 `g_OptionFogBorderIntensity`（`:499–529`）。
- 输出的 A 通道 = 雾段留下的可见度权重（`:581`）。

#### 5.4 状态→颜色 与 实体可见性（FOG-02/04/05、§4）
- 查询函数 `0x10340e100` 四返回码条件已穷举（FOG-02）：0xF / 0x80 / 0x40 / 0 的判定式见原文；0x40 唯一来源 `0x102fb2c04`（全局开关 `0x1033888d4`≠0 且 `[map+0x5fdc]` 位0）。
- 状态逐格归类别 0–6（`0x10323ab48`），在 `[x21+0xec]` 表按类别步长 0xc 取颜色字（块尾 `+0x18/+0x1c/+0x20`）→ 类别 0–6 语义未命名、调色表本体未静态读到（FOG-04/05、U-1/U-7）。
- 实体绘制筛选：`0x10295f0f8`→3W×3H 覆盖缓冲 `0x102961020`（按返回码+类型+掩码）→ 矩形拾取 `0x103316d10`（只认 0xF，少数豁免）→ 实体加入列表 `0x103406390`（0xF 放行，其余走掩码/玩家/特殊类型豁免）→ 绘制前逐实体过滤 `0x102fb27bc`。**禁止给精灵乘可见度系数**。

---

### 6. 世界其它 pass（归属本册范围外的分册，此处登记其与合成的关系）

| 段 | 程序/着色器 | 输入→输出 | 规则出处 |
|---|---|---|---|
| 地形颜色 | TerrainSolid / TerrainBlend / CombineTerrainSpriteSMP_ps | 高度场、混合纹理 → `+0x6c0` | TER-01..20、COL-01 |
| 地形属性 | TerrainAttributes_ps；TerrainSolid_vs 等 | 可见度纹理、光照贴图 → `+0x6c8` | COL-01、FOG-3.1/3.2 |
| 水面 | Water_* | 法线三采样→海底+天空+高光按深度 α 合成、岸滩混合 | COL-13..15、TER |
| 精灵/建筑 | Sprites_ps / SpritesSLD_ps | 地形属性光照系数 → Scene RGB `+0x698`、元数据 `+0x6a8`、阴影 `+0x6a0` | COL-03、SP-xx |
| 粒子/火星 | Particles_vs/ps、ember_vs/ps | 图集×顶点色、深度比较；ember 距离平方衰减 | FX-01/02/11/12/13/17/18/20/21 |
| 抗锯齿/锐化 | antialias_ps（`+0x1cf8`） | 采中心与四对角，边缘强度映射；模糊/锐化按开关强度选择 | COL-12、W-01 第 12 步 |
| 辉光 | downsample4 → bloomfilterhorz/vert{4,8,12,16} → CopyDirect | 降采样4取平均×场景强度、减阈值取零下限、饱和度；每档 horz/vert 各 4 抽样，权重由高斯核累计分布换算；垂直末乘 `gBloomTintColor`；CopyDirect 相加回主表面 | COL-11/26/29、W-01 第 14 步 |
| 界面/血条/文字 | HUD*, font*, widgetui*, MouseIcon 等 | 各自独立常量与着色器，不经合成后处理 | COL-09 |

---

### 7. 完整性核对（着色器全量枚举）

- 数据目录 `_common/shaders/d3d11/` 87 文件（46 ps + 41 vs），全部 DXBC；两端（Windows/Mac）86/87 同名逐字节相同，唯一差异 `HUDStatusBars_vs.so`（无关）。清单与每文件常量/资源绑定见 `work/p1-spec/p1-engine/evidence/shader-inventory.md / .json`、`work/p1-spec/p1-engine/evidence/shader-files.tsv`。
- 只能由本册（世界合成/光照/可见度/雾）解释的着色器：`CombineTerrainSpriteSMP_ps/vs`、`CombineCheapNoise_ps`、`TerrainAttributes_ps`（及各自配对 vs）、`TerrainSolid*/TerrainBlend*`、`Water*`、`antialias_ps/vs`、`downsample4`、`bloomfilterhorz/vert{4,8,12,16}`、`CopyDirect_ps/vs`、`Sprites*`、`SpriteShadows*`、`Particles*`、`ember*`、`TerrainLightmapDebug_ps`（调试，无正式路径）。
- 常量作用域：`gPost*`、`g_OptionGammaIntensity`、`g_Vignette*`、`g_TerrainTintColor`、`g_BloomTerrainCorrection`、`vLightColor*`、`g_OptionColorCorrection` 只出现在合成程序一对文件（COL-09）；水专属常量只在水面程序。界面着色器不读这些常量（COL-21）。
- 外部资源：地形 134 类型、85 张贴图、9 张混合纹理（0 WaterWater、1 WaterShore、2 LandLand、3 FarmLand、4 snowland、5 IceWater、6 RoadLand、7 ShallowsWater、8 Reserved），地形条目 +0x38 名字、+0x390 贴图缓存、+0x3d8 遮罩缓存（TER-04..06）；`colorcorrection.json` 19 套预设（COL-16/22）；地图高度场 `[map+0x110/+0x114]` 等。

---

### 8. 未解与取证边界（不得以推断补位）

| 编号 | 事项 | 现存状态 | 下一步静态取证 |
|---|---|---|---|
| COL-U-01 | 交换链/呈现目标是否 sRGB 视图 | 未解；COL-28 为推断 | 读呈现对象创建函数与格式枚举 |
| COL-U-02 | 界面显示 1.00 对应的伽马浮点值 | 未解 | 选项界面层控件换算 |
| COL-U-07 | 颜色预设编号→地图/场景的选择规则、渐变触发者 | 部分已证（COL-27） | 读调用 `0x102907008` 的代码与对局字段写入点 |
| COL-U-08 | 光照贴图生成 16 类分支编号→地形名、非 1..16 分支、输出标量下游读取者 | 公式已闭合，语义未证 | 取地形枚举 + 追 float 数组读取点 |
| COL-U-09 | `lightMaps.dat` 用途 | 未解 | 追文件名/读取入口 |
| FOG U-1/U-7 | 可见度调色表颜色值、7 类语义与通道顺序 | 静态读不到（堆数组） | 取表函数调用链/表初始化 |
| FOG U-2 | 四返回码业务命名、两掩码归属、`[map+0x32c]` 的 −1/−2 | 条件式已定，语义待命名 | 追掩码写入者/地图字段 |
| FOG U-4 | 实体雾中显示/剔除的虚方法实现名、列表插入点、排序带语义 | 骨架已闭合 | 虚表与调用追踪 |
| FOG U-8 | 9 权重数组初始化时机、常量缓冲实际取值 | 未解 | 初始化点与上传路径 |
| FOG U-9 | 小地图迷雾 | 未解 | 小地图绘制与可见度读取 |
| FOG U-10 | 矩形拾取 w4 与返回值用途 | 未解 | 读上层调用者 0x10331c4b4、0x103325f7c |
| W-U-01 | 可见度纹理 16bpp 上传（设备 vtable+0x180）的字节序 | 静态不可达 | 换设备层实现入口/读虚函数目标 |
| W-U-02 | `0x1029164c4`、`0x102915eb4` 两次世界后处理的内部行为 | 仅知调用点 | 反汇编后续 |
| W-U-03 | 合成程序 `:74–83` 调制纹理与云/距离参数的分支语义 | 只登记了位置 | 逐行翻译并标注条件 |
| W-U-04 | `0x10290c360` 对常量（光照色等）的每帧写入来源 | 只知调用点 | 反汇编该函数 |

---

### 9. 证据索引（本机只读，全部静态）

- 新证（r52-world-next）：`logs/f_10290c5c0.txt`（帧函数全文，本次逐段读 1–66、66–112、504–560、560–700 行）、`logs/f_102957910.txt`（世界入口）、`scripts/frame_names.py`（常量名字符串还原）、`scripts/read_va.py`。
- 旧分册（已证实条目，直接引用）：`work/p1-spec/p1-color/SPEC-FINAL.md`（COL-01..30）、`work/p1-spec/p1-fog/SPEC.md`+`CONTINUATION.md`+`FOURTH.md`（FOG-01..05、3.1–3.7、4.x）、`work/p1-spec/p1-terrain/SPEC-FINAL.md`（TER）、`work/p1-spec/p1-sprites/SPEC-FINAL.md`（SP）、`work/p1-spec/p1-fx/SPEC-FINAL.md`（FX）、`work/p1-spec/p1-engine/ENGINE-MAP.md`+`evidence/{frame-pipeline.md, shader-inventory.md, combine-constants-map.txt}`。
- 同名着色器汇编：`work/p1-spec/p1-fog/evidence/CombineTerrainSpriteSMP_ps.asm` 等。
- 本册与兄弟分册的分工：世界绘制的「步骤顺序/输入输出/数据来源/规则」在本册；界面与交互在 spec-ui；镜头与状态在 spec-state；精灵/特效细则在 spec-fx；全量枚举核对在 spec-inventory；全帧入口在 spec-flow。交叉处只做指针引用，不重复定义。

---

<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V03-C02](02-combine-program.md) · 下一篇：[V03-C04](04-round2-round3.md)
<!-- r54:nav:end -->
