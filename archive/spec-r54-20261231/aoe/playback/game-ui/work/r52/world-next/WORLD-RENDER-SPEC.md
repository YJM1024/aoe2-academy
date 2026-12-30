# 世界渲染规范 · 合成 / 光照 / 可见度 / 雾（全量静态提取 · r52-world-next）

> 范围：原版《帝国时代 II：决定版》macOS 版（1.3，BuildTag AgeOfEmpires2_1_3，BuildID 110040）**可执行文件与随游戏分发的 DXBC 着色器、游戏自带配置数据**的静态分析。
> 本册不采用运行期取样、不采用试凑拟合；未获依据处一律标为「未解」。
> 取证分级：**程序**（Mach-O 反汇编，镜像内虚拟地址）、**着色器**（DXBC 反汇编与反射）、**数据**（游戏自带 JSON/资源）、**未解**。
> 本册为世界渲染（合成、光照、可见度、雾）的**整体流程与全部规则**；它是《原版游戏逻辑规范》世界部分的来源件。r52 轮新证的编号以 W 开头（W-xx），承接既有分册的条目以原编号（COL-xx / FOG-xx / TER-xx / SP-xx / FX-xx）标注并注明出处。

---

## 0. 一页结论

1. 原版每帧先把「场景 RGB、精灵深度/元数据、阴影」三张屏幕大小的表清零，再以场景 RGB 表为目标调用世界绘制入口；世界全部内容（地形、水、精灵、粒子、覆盖层）画进这组表，再由主帧流程提交两批世界阶段的界面覆盖与烟雾线框几何（不是全屏后处理），最后用**一个全屏合成着色程序**（`CombineTerrainSpriteSMP`）把地形色、地形属性、场景 RGB、调制、元数据五张纹理加上约 60 个逐帧写入的常量，一次性算出最终世界画面；其后依次是抗锯齿、辉光（降采样+双向模糊+直接拷贝相加），最后才是界面层。
2. 一帧颜色的唯一出口是合成程序，其固定次序为：地形预修正 → 地形光照三项式 → 场景 RGB 按透明度混合（阴影权重来自元数据纹理第四分量、按奇偶抖动）→ 距离雾 → 视野雾/已探索压暗（两通道可见度权重 + 程序化梯度噪声）→ 晕影 → 五步颜色后处理 → 伽马 → 输出；**界面与血条不经过这条链**。
3. 光照不是逐光源计算：地形/建筑的明暗来自三项常量（漫射、环境、基底）与一张由高度场生成的光照贴图第一通道；精灵只用系数 `1 − 0.05·sat(光照片 + 0.25)²`，且**精灵着色器不读可见度**，可见与否则由程序筛选层逐格判定。
4. 可见度来自每格 4 字节记录与逐格查询函数的四种返回码，经一组 9 权重卷积放大到 3 倍分辨率，再在属性着色器里按「雾边界」开关走两套增益曲线，得到两个 0–1 的权重，供合成程序做颜色混合与晕影强度抬升。
5. 尚缺原版依据的关键点已逐条列出（呈现目标格式、颜色预设选择规则、可见度调色表本体、可见度纹理 16bpp 的字节序、光照贴图生成阶段 16 类分支的语义等），全部需要继续静态取证；不得以推断补位。

---

## 1. 入口与一帧顺序（W-01，程序：帧函数 0x10290c5c0）

帧级渲染函数 `0x10290c5c0` 的调用序列如下（按地址；参数为对象 this、宽、高、未知第三参）：

| 序 | 调用 | 作用 |
|---|---|---|
| 1 | `0x102906398`(+0x10) | 每帧状态清理/计数复位 |
| 2 | `0x103437850` | 图形设备层每帧准备 |
| 3 | `0x10290d2dc` | 每帧状态刷新（视口/矩阵/选项更新） |
| 4 | `0x10290c360` | 逐帧常量整理（光照颜色、雾参数等） |
| 5 | `0x102907008` | 颜色预设（颜色校正配置）取当前/目标集 |
| 6 | `0x103434bcc` ×3 | 以零清空 `+0x698`（Scene RGB）、`+0x6a8`（精灵深度/元数据）、`+0x6a0`（阴影）三张屏幕大小的表 |
| 7 | 条件 `[0x105696010]≠0` | 绑 `+0x698` 为目标（`0x1034372c0`），调 `0x102957910` 世界绘制 |
| 8 | `0x1029164c4`、`0x102915eb4` | 两批世界阶段覆盖层几何提交，目标仍是场景 RGB 表（§10.2 订正：并非全屏后处理） |
| 9 | `0x1034372c0` | 绑 `+0x6b0`（Scene Surface）为合成输出目标 |
| 10 | 常量写入 0x10290c6d4–0x10290ce4c | 按名字取合成程序常量地址并写值（见 §3.3） |
| 11 | `0x103437620`/`0x10343722c`/`0x10343a6d8`/`0x103437204`(6,1)/`0x10343aa90`/`0x103437944`(3,1) | 绑定输入纹理、设置混合/采样状态、发出合成全屏绘制 |
| 12 | 条件块 0x10290ced0–0x10290d120 | 判据（反汇编 `0x10290ced0–0x10290ceec`）：`tbnz w8,#0` 即 `[this+0x2a7]` 的位 0 为 1，或 `[this+0x158]`（浮点）≠0，或 `[this+0x160]`（浮点）≠0，三者任一成立才进入（与 spec-flow v2 一致）；三者全不成立则 `b.eq #0x10290d120` 跳过整段。故该段是条件执行，不是无条件。进入后：绑 `+0x6b8`（AntiAlias Surface），用 `+0x1cf8`（antialias 程序）写 `g_OptionAntiAlias`、`g_OptionEdgeBlur`、`g_OptionEdgeBlurIntensity`、`g_OptionUnsharp`、`g_OptionUnsharpIntensity`、`g_BlurBorder`、`g_BlurRadius`、`g_BlurSmoothness`、`g_BlurIntensity`、`g_AASampleSize` 后绘制。`g_BlurBorder` 由对象字段 `+0xf8` 取地址（`add x2, x22, #0xf8`），`g_BlurRadius` 与 `g_BlurSmoothness` 取浮点，其余取选项值 |
| 13 | `0x102931190`/`0x102931194` | 图形设备状态（前后两个调用的入参为 0/1） |
| 14 | 条件 `[this+0x2a7]位0` 或 `[this+0x12c]≠0`：`0x10290e7b0` | 辉光/画面后处理段：downsample4 → 4 级水平+垂直带权模糊 → CopyDirect 相加（见 §6） |
| 15 | `0x1034372c0` 绑 `+0x6b0`，`0x102931194`/`0x1029313c4`，`0x10290d148`… | 回到主表面、绑定界面层前状态 |
| 16 | `0x102915eb4`、`0x102916350`、`0x102916130` 等尾段 | 界面与覆盖层、最终呈现准备（属总流程分册） |

要点：**世界绘制在 Scene RGB 表清零之后、组合成之前**；`+0x698`（Scene RGB）不是最终画面，只是合成程序的一张输入。合成输出写回 Scene Surface（`+0x6b0`）。

---

## 2. 中间表面（COL-18，程序：0x10290ad10；0x10290868c 构造）

除两侧四分之一缓冲外均与渲染分辨率（`[this+0x5d4]`、`[this+0x5d8]`）相同。格式只有两种，均为 `_UNORM`（非 sRGB），硬件不做 sRGB 编解码：

| 字段 | 名称 | 尺寸 | 格式 | 用途 |
|---|---|---|---|---|
| +0x6b0 | Scene Surface | 屏幕 | B8G8R8A8_UNORM | 主表；合成输出、最终世界画面 |
| +0x6b8 | AntiAlias Surface | 屏幕 | B8G8R8A8_UNORM | 抗锯齿程序输出 |
| +0x6c0 | Terrain render surface | 屏幕 | B8G8R8A8_UNORM | 合成输入 `g_TerrainTexture` |
| +0x6c8 | Terrain attribute surface | 屏幕 | B8G8R8A8_UNORM | 合成输入 `g_TerrainAttributeTexture`（R/G 可见度两权重，B/A 光照贴图前两通道） |
| +0x6d0 | WaterBeach Blend Strength Surface | 屏幕 | A8_UNORM | 水面岸滩混合强度 |
| +0x698 | Scene RGB Surface | 屏幕 | B8G8R8A8_UNORM | 合成输入 `g_SceneRGBTexture`（单位/建筑等场景色） |
| +0x6a0 | Shadow Surface | 屏幕 | A8_UNORM | 合成输入 `g_ModulationTexture` |
| +0x6a8 | Sprite depth/metadata buffer | 屏幕 | B8G8R8A8_UNORM | 合成输入 `g_MetaTexture`；w 通道即阴影权重来源 |
| +0x680 | quarter Surface（一） | 1/4 | B8G8R8A8_UNORM | 辉光降采样 |
| +0x688 | quarter Surface（二） | 1/4 | B8G8R8A8_UNORM | 辉光模糊中间 |

可见度/光照/水类型三张纹理不在本函数分配，在地形对象（`+0x2f0` 可见度、`+0x2f8` 光照、`+0x300` 水类型，FOG-03）。
每帧清空 `+0x698`、`+0x6a8`、`+0x6a0` 三张（W-01 第 6 步）；`+0x6c0`、`+0x6c8` 由地形 pass 覆盖。

---

## 3. 合成程序 CombineTerrainSpriteSMP（COL-01/02/05/06/07/08/10/28）

### 3.1 输入与采样器（W-02，程序：帧函数常量绑定段）
合成程序对象 `+0x1cf0`（另一路 `CombineCheapNoise` 依能力分支）。逐帧按名字绑定五张纹理：

| 采样寄存器 | 常量名 | 来源字段 |
|---|---|---|
| t0 双线性 s1 | `g_TerrainTexture` | `[this+0x6c0]` |
| t1 双线性 s1 | `g_TerrainAttributeTexture` | `[this+0x6c8]` |
| t2 双线性 s1 | `g_SceneRGBTexture` | `[this+0x698]` |
| t3 双线性 s1 | `g_ModulationTexture` | `[this+0x6a0]` |
| t4 点采样 s0 | `g_MetaTexture` | `[this+0x6a8]` |

（`0x10343b2a8` = 按名设纹理，`0x10343a20c` = 按名取常量地址。）

### 3.2 固定次序与公式（着色器：`CombineTerrainSpriteSMP_ps`，指令行 12–581；逐行对照 `work/p1-spec/p1-fog/evidence/CombineTerrainSpriteSMP_ps.asm`）
1. **地形预修正（行 12–19）**：
   - `:12` 采地形色 `r0 = t0`；`:13` `r1.xy = (cb0[1].w ≠ 0, cb0[1].x ≠ 0)` 即 (颜色校正开, 辉光开)；
   - `:14–15` `r1.x` 为真时 `r0.xyz *= g_TerrainTintColor`（`cb0[11].xyz`），否则乘 (1,1,1)；
   - `:16–17` `w = (1 − g_BloomTerrainCorrection) · g_OptionBloomIntensity`（`cb0[11].w`、`cb0[1].y`）；
   - `:18–19` 辉光开时 `r0.xyz = sat(r0.xyz · (1 − w))`（`mad_sat r2 = w·(−r0)+r0`），否则不变。
2. **地形属性（行 20）**：`r2 = t1`，其 x、y 为可见度两权重（§5），z、w 为光照贴图第一、第二通道。
3. **场景采样（行 21–26）**：`v1.yz = v1.xy·0.5 / g_zoom + g_smpUVoffset`（`cb0[17].x`、`cb0[17].zw`）；`r3 = t2`（Scene RGB，双线性）、`r4 = t3`（Modulation，双线性）、`r5 = t4`（Meta，点采样）。
4. **阴影权重与阴影色（行 27–46）**：
   - `:27–35` `n = round(meta.w × 32)`，`r0.w = (n 为奇数)`（`frc`/`ge` 组合得奇偶布尔）；
   - `:36–40` `r4.x = meta.w ≤ 0 ? 0 : clamp(meta.w, 0, 0.375) × 2`；
   - `:41–43` `r1.yzw = r1.x ? g_ShadowColor : 0`（颜色校正开才取阴影色，关则为 0）；`r5.x = r4.x · g_ShadowStrength`；`r2.w = r1.x ? r5.x : r4.x`；
   - `:44–45` `r1.yzw = scene + r2.w·(scene·shadowColor − scene)`（`scene = r3.xyz`）；
   - `:46` 奇偶为真取上式，否则取原场景色（棋盘式交替）。
5. **场景透明度分支（行 47–53）**：记 `α = r3.w`。`r0.w = α > 0`；`r3.yz = (α == 1) ? (1,1) : (r2.y, r2.x)`；`r3.x = 1`；`r6 = (0, r2.y, r2.x, ·)`；`r2.x = (α>0) ? r3.z : r6.z`、`r2.y = (α>0) ? 1 : 0`、`r2.w = (α>0) ? r3.y : r6.y`。逐条等价于：**α == 1（不透明覆盖）时进入雾计算的可见度权重取 1；α ∈ (0,1) 时取属性 x、y 原值；α == 0 时交换两通道并令 `r2.y = 0`**。这三个值在 `:520–:564` 的雾与晕影段被读取。
6. **地形光照（行 54–56，COL-02）**：`r2.z = 属性 z`（光照贴图第一通道）；`L = r2.z·vLightColorDiffuse + vLightColorAmbient + vLightColorBase`（`cb0[18]/[19]/[20]`，各 4 分量）；`r0.xyz = r0.xyz · L`。
7. **地形自阴影（行 57–62）**：`r5.x = sat(r5.x)`（`sat(阴影权重·ShadowStrength)`），`r5.yzw = g_ShadowColor`；`r4 = r1.x ? r5 : 0`；`r3 = r0·r4.yzw − r0`；`r0 = r4.x·r3 + r0`，即 `c = c + sat(w)·(c·ShadowColor − c)`，受颜色校正开关门控（关时 `r4 = 0`，结果不变）。
8. **场景混合（行 63–64，COL-06）**：`r1.xyz = r1.yzw − r0`；`r0 = α·r1 + r0`（用 `r3.w` 即场景 α），得 `c = 地形色 + α·(阴影后场景色 − 地形色)`。
9. **距离雾（行 65–71）**：`r1.xy = (g_OptionDistanceFog≠0, g_OptionFog≠0)`（`cb0[2].x`、`cb0[2].z`）；`:66–70` `r0.w = 1 − v1.y`；`r3 = r0.w·g_DistanceFogColor`（`cb0[13].yzw`）；`r4 = r3·g_OptionDistanceFogIntensity`（`cb0[2].y`）；`r0.w = g_OptionDistanceFog · g_DistanceFogVisibleIntensity`（`cb0[13].x`）；`r4 = r0.w·r4 + r0`；`:71` 开关为真取 `r4`，否则原色。即加性距离雾：`c += (1−v)·DistanceFogColor·DistanceFogVisibleIntensity·OptionDistanceFogIntensity`，仅在 `OptionDistanceFog` 开时生效。
10. **视野雾/边界与噪声（行 72–550，FOG-03/04）**：`:72–74` `r1.zw = (g_OptionFogBorder≠0, g_OptionVignette≠0)`（`cb0[3].x`、`cb0[3].z`），`r0.w = r1.z | r1.y`（`r1.y` 为 `g_OptionFog≠0`）为真才进上支（`:74 if_nz`）。块内依次：屏幕坐标→世界格坐标→四层程序化梯度值噪声（无外部噪声纹理，`:76–498`，含 `g_fogCellSize`、`g_FogScreenULOffsets`、`g_zoom`、`g_SpriteResolution`、`g_Time`、`g_Res`、`g_fogFadeAmount`）；`:499–529` 两通道可见度权重分段线性（折点 0.5）并乘 `g_OptionFogBorderIntensity`（`cb0[3].y`）；`:530` 按 `g_OptionFogBorder` 在「边界处理后的权重」与「原始权重 r2.w/r2.x」之间选择，得 `r1.x`、`r1.z`；`:531–544` 三层颜色混合（雾色 `r5.xyz = g_OptionFogIntensity·0.1·噪声`，`g_fogFadeAmount` 斜坡与 `g_FogWeakness` `cb0[4].z` 调制，按 `g_OptionFog` 选择）；`:545–549` 为开关关时的 else 支：`c = r2.x·(c·FogWeakness + r2.w·c·(1−FogWeakness))`。雾色常量为 `g_FogTintColor`（`cb0[5].xyz`，§5.3）。
11. **晕影（行 551–565，COL-10）**：`:551` `d = 1 − g_VignetteRadius`（`cb0[15].w`）；`:552–557` `b = d·g_VignetteBorder`（`cb0[15].yyzz` 两分量），`s = (u, 1−u, v, 1−v)`（`v1.xxyy·(1,−1,1,−1)+(0,1,0,1)`），`g = Σ(b − min(b, max(s,0)))`；`:558–562` `w = clamp(max(可见度权重 r2.x, 0.5),0,1)·g_VignetteIntensity(cb0[15].x)·g_OptionVignetteIntensity(cb0[3].w)`；`:563–564` `c = c + weight·(g_OptionVignetteIntensity·g_VignetteColor − c)`（颜色 `cb0[16].yzw`）；`:565` 以 `g_OptionVignette`（`r1.w`）选择。
12. **五步颜色后处理（行 566–576，COL-07）**：`:566` 门控 `g_OptionColorCorrection = cb0[1].w`；
   - `:567–569` `luma = dot(c,(0.2126,0.7152,0.0722))`，`c1 = sat(gPostSaturation·(c−luma)+luma)`（`cb0[8].w`）；
   - `:570–571` `c2 = sat(gPostContrast·(c1−0.5)+0.5)`（`cb0[9].x`）；
   - `:572` `c3 = sat(c2·gPostBrightness)`（`cb0[9].y`）；
   - `:573–575` `c4 = sat((1−gPostTintFactor)·(c3−gPostTintColor)+gPostTintColor)`（`cb0[9].z`、`cb0[10].xyz`）；
   - `:576` 开关为真取 c4，否则原色。`gPostGamma` 存在于反射表但在程序中没有被读。
13. **伽马（行 577–580，COL-08）**：`log |c| × g_OptionGammaIntensity → exp`，`min(o,1)`；**不在开关内**（强度为 0 会漂白，运行值不可能为 0；界面显示 1.00 与指数值的换算未证，COL-U-02）。
14. **输出（行 581）**：RGB 为颜色，A 为雾段留下的可见度权重。

### 3.3 合成常量与写入来源（W-04，程序：帧函数 0x10290c6d4–0x10290ce4c；`work/p1-spec/p1-engine/evidence/combine-constants-map.txt`）
- 纹理类 5 个见 3.1；`g_Time`（写入地址 0x10290c784）、`g_Res`（0x10290c824）、`g_fogFadeAmount`（0x10290c844）、`g_fogCellSize`（0x10290c884）、`g_FogScreenULOffsets`（0x10290c8b8，2 分量）、`g_zoom`（0x10290cd44）、`g_SpriteResolution`（0x10290cd64）。
- 开关与强度：`g_OptionColorCorrection`(0x10290c8d8)、`g_OptionColorCorrectionIntensity`(0x10290c8f8)、`g_OptionBloom`(0x10290c918)、`g_OptionBloomIntensity`(0x10290c938)、`g_OptionVignette`(0x10290c958)、`g_OptionVignetteIntensity`(0x10290c978)、`g_OptionFog`(0x10290c998)、`g_OptionFogIntensity`(0x10290c9b8)、`g_OptionFogBorder`(0x10290c9d8)、`g_OptionFogBorderIntensity`(0x10290c9fc)、`g_FogWeakness`(0x10290ca24)、`g_OptionGammaIntensity`(0x10290ca44)、`g_OptionDamage`(0x10290ca64)、`g_TerrainTintColor`(0x10290cb44)、`g_BloomTerrainCorrection`(0x10290cb64)。
- 后处理：`gPostGamma`(0x10290ca84)、`gPostSaturation`(0x10290caa4)、`gPostContrast`(0x10290cac4)、`gPostBrightness`(0x10290cae4)、`gPostTintFactor`(0x10290cb04)、`gPostTintColor`(0x10290cb24，3 分量)、`g_ShadowStrength`(0x10290cb84)、`g_ShadowColor`(0x10290cba4，4 分量)、`g_CloudSize`/`g_CloudStrength`/`g_CloudVector`(0x10290cbc4/0x10290cbe4/0x10290cc14)、`g_OptionDistanceFog`(0x10290cc24)、`g_DistanceFogVisibleIntensity`(0x10290cc44)、`g_DistanceFogColor`(0x10290cc64)、`g_OptionDistanceFogIntensity`(0x10290cc84)、`g_VignetteBorder`(0x10290cca4)、`g_VignetteRadius`(0x10290ccc4)、`g_VignetteSmoothness`(0x10290cce4)、`g_VignetteIntensity`(0x10290cd04)、`g_VignetteColor`(0x10290cd24)、`g_smpUVoffset`(0x10290cd84)、`vLightColorDiffuse`(0x10290cdf4)、`vLightColorAmbient`(0x10290ce14)、`vLightColorBase`(0x10290ce34)。
- `g_ShadowStrength`/`g_ShadowColor` 受颜色校正总开关约束（COL-05 边界）。
- `g_VignetteSmoothness` 在反射表中有、程序未读（COL-10）；`gPostGamma` 同理（COL-08）。
- 选项→参数换算（COL-19，程序 0x102903814）：强度类 ÷100、颜色校正强度 ÷200、边缘模糊强度 ÷66、伽马取倒数、抗锯齿非零即真。
- 常量来源：Default 预设 43 字段值见 COL-16；19 套预设全量见 `work/p1-spec/p1-color/evidence/colorcorrection-19-presets.json`，游戏两份安装的 `colorcorrection.json` 摘要一致。地形色调默认白（1,1,1）、辉光地形修正默认 0.95（TER-12）。

### 3.4 阴影与场景混合（COL-05/06）
- `round(meta.w × 32)` 的奇偶得布尔（`:27–35`）；`r4.x = clamp(meta.w, 0, 0.375) × 2`（`:36–40`）；`r5.x = r4.x × g_ShadowStrength`；`r2.w = (g_OptionColorCorrection≠0) ? r5.x : r4.x`（`:41–43`）。
- `r1.yzw = lerp(场景色, 场景色 × g_ShadowColor, r2.w)`（`:44–46`），按奇偶在已阴影与场景原色之间二选一（`:46`）。
- 混合：`c = 地形色 + 场景α·(阴影后场景色 − 地形色)`（`:63–64`）。这一步之后才进入雾与后处理。
- 调制纹理（`g_ModulationTexture`，即 `+0x6a0`，A8）在 `:80–83` 还参与另一路计算：`cb0[17].y==1 ? 2 : 1` 作为倍率（W-U-03，待逐行翻译）。

---

## 4. 光照（COL-02/03/24/25/30）

### 4.1 地形与建筑（COL-02）
- 颜色 = 地形色 × (漫射·light.x + 环境 + 基底)。无逐光源、无方向光累加、无地形高光。
- 常量值（W-03）：漫射 (1.25, 1.10, 1.00)、环境 (0.30, 0.30, 0.35)、基底 (0.05, 0.10, 0.15)。第四分量分别为 1.0、0.35、0.15。
- 适用范围：合成程序覆盖的陆地地形与进入 Scene RGB 的场景对象；水面另算（§6.1）。

### 4.2 精灵（COL-03）
- `Sprites_ps` / `SpritesSLD_ps`：采样地形属性纹理 t11（SLD 为 t15）取第三分量 z：`k = 1 − 0.05·sat(light.z + 0.25)²`，`v3.x` 取整小于 2 时 k 取 1；乘入精灵颜色。系数范围 0.95–1。
- 精灵着色器不读任何可见度常量（FOG-3.5）。

### 4.3 光照贴图生成（COL-24/25/30；程序：0x10295fcfc、0x102960114）
1. 高度场：`+0x388` 为宽×高 float32；每格调用 `0x102fb16f0(terrain, x, y, 1)` 取值乘 `+0x370` 写入。
2. 法线：`+0x3a8` 宽×高×12 字节 float3；中心与上下左右四邻高度差，按单位轴向量固定次序组合，归一化（0x1028d0698）；邻域越界夹边界。
3. 三倍放大：`+0x320` 为 3W×3H 单通道 8 位；每输出像素取 3×3 邻域、固定权重四角 a=0.057118267、四边 b=0.12475775、中心 c=0.27249599（和=1）；×255+0.5 取整钳 [0,255]（COL-25）；放大后置 `+0x351=1` 表示需重传。
4. 逐像素权重分支（COL-30，`0x102960114`）：每格内 3×3 像素按地形类型（1..16）取 16 条公式之一得四角权重与标量 α；减 K·α（K=[x19+0x374]）得相对中心四角向量并归一化；加 MT19937 温度变换抖动点归一化后与 −dir 点积写入逐像素 float 数组（3W×3H 行主序）。16 条闭式见 COL-30 原文（144 组仿真一致）；**编号→地形名的对应、非 1..16 分支、输出标量的下游读取者未证**（COL-U-08）。
5. 生成的通道被属性着色器采到 `o0.zw`（`TerrainAttributes_ps:14–15 sample r0, v1.zw, t1; mov o0.zw, r0.xy`），合成程序用 `attr.z` 作漫射项系数（COL-02）。

### 4.4 物体对象明暗的另一个来源
- `g_ModulationTexture`（A8，`+0x6a0`，每帧清零）在合成程序 `:74–83` 参与云/距离类调制（`g_Cloud*`、`g_DistanceFog*`、`g_OptionFogBorder` 等）；`g_OptionDamage` 在 `:304–348` 附近决定受损着色路径（详见 p1-sprites 分册 SP 编号）。此处仅登记其在合成中的位置。

---

## 5. 可见度与雾（FOG-01..05、3.1–3.7、4.x）

### 5.1 数据结构与生成（FOG-01/03；程序 0x10295f0f8 / 0x10295eff8 / 0x102960114）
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

### 5.2 渲染阶段两条曲线（FOG-3.1/3.2；着色器 `TerrainAttributes_ps:10–15,22`）
- 采样坐标 = 地形顶点格坐标 ÷ 地图宽高（`TerrainSolid_vs_vs` 中 `div o1.zw, v0.xxxy, cb0[4].xxxy`）；`TerrainAttributes_ps` 用 `sample r1, v1.zw, t0, s1`（双线性）。
- 记采样可见度两分量为 (R, G)，输出权重 x、y：

| `g_OptionFogBorder` | 属性 R（x） | 属性 G（y） |
|---|---|---|
| 开 | sat((R−0.5)·1.5+0.5) | sat((G−0.5)·2.0+0.5) |
| 关 | sat((R−0.5)·2.0+0.5) | sat((G−0.5)·5.0+0.5) |

- 属性 z、w = 光照贴图第一、第二通道（`sample r0, v1.zw, t1; mov o0.zw, r0.xy`）。

### 5.3 合成程序中的使用（FOG-3.3/3.4）
- `r1.x` 距离雾开关（`cb0[2].x`），`r1.y` 视野雾开关（`cb0[2].y`），`r1.z` `g_OptionFogBorder`（`cb0[3].x`），`r1.w` 晕影开关（`cb0[3].z`）（`:65,72`）。
- `:530 movc r1.xz, r1.z, r8.xy, r2.wx` 选两个权重；`:535/538` 两次 mad 混合；`:544,558–564` 权重驱动晕影。
- 雾色 = `g_FogTintColor`（cb0[5].xyz，偏移 80），数值来自 `colorcorrection.json`（Default 0.25,0.25,0.25；Desert 0.30,0.15,0.075）。Default 其他：`g_DistanceFogColor`=0.25,0.25,0.25、`g_DistanceFogVisibleIntensity`=0.25、`g_fogCellSize`=2、`g_fogFadeAmount`=0.5（`fog_seen_land_mult`）、`fog_anim_speed`=7500、`g_Res`=1920×1080。
- 雾色噪声：2D 梯度值噪声 4 次求值三层频率 (0.5,0.5)/(4,4)/(8,8)，乘 `g_OptionFogIntensity`×0.1 后加到雾色。
- 可见度权重分段线性（斜率 2、折点 0.5），乘 `g_OptionFogBorderIntensity`（`:499–529`）。
- 输出的 A 通道 = 雾段留下的可见度权重（`:581`）。

### 5.4 状态→颜色 与 实体可见性（FOG-02/04/05、§4）
- 查询函数 `0x10340e100` 四返回码条件已穷举（FOG-02）：0xF / 0x80 / 0x40 / 0 的判定式见原文；0x40 唯一来源 `0x102fb2c04`（全局开关 `0x1033888d4`≠0 且 `[map+0x5fdc]` 位0）。
- 状态逐格归类别 0–6（`0x10323ab48`），在 `[x21+0xec]` 表按类别步长 0xc 取颜色字（块尾 `+0x18/+0x1c/+0x20`）→ 类别 0–6 语义未命名、调色表本体未静态读到（FOG-04/05、U-1/U-7）。
- 实体绘制筛选：`0x10295f0f8`→3W×3H 覆盖缓冲 `0x102961020`（按返回码+类型+掩码）→ 矩形拾取 `0x103316d10`（只认 0xF，少数豁免）→ 实体加入列表 `0x103406390`（0xF 放行，其余走掩码/玩家/特殊类型豁免）→ 绘制前逐实体过滤 `0x102fb27bc`。**禁止给精灵乘可见度系数**。

---

## 6. 世界其它 pass（归属本册范围外的分册，此处登记其与合成的关系）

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

## 7. 完整性核对（着色器全量枚举）

- 数据目录 `_common/shaders/d3d11/` 87 文件（46 ps + 41 vs），全部 DXBC；两端（Windows/Mac）86/87 同名逐字节相同，唯一差异 `HUDStatusBars_vs.so`（无关）。清单与每文件常量/资源绑定见 `work/p1-spec/p1-engine/evidence/shader-inventory.md / .json`、`work/p1-spec/p1-engine/evidence/shader-files.tsv`。
- 只能由本册（世界合成/光照/可见度/雾）解释的着色器：`CombineTerrainSpriteSMP_ps/vs`、`CombineCheapNoise_ps`、`TerrainAttributes_ps`（及各自配对 vs）、`TerrainSolid*/TerrainBlend*`、`Water*`、`antialias_ps/vs`、`downsample4`、`bloomfilterhorz/vert{4,8,12,16}`、`CopyDirect_ps/vs`、`Sprites*`、`SpriteShadows*`、`Particles*`、`ember*`、`TerrainLightmapDebug_ps`（调试，无正式路径）。
- 常量作用域：`gPost*`、`g_OptionGammaIntensity`、`g_Vignette*`、`g_TerrainTintColor`、`g_BloomTerrainCorrection`、`vLightColor*`、`g_OptionColorCorrection` 只出现在合成程序一对文件（COL-09）；水专属常量只在水面程序。界面着色器不读这些常量（COL-21）。
- 外部资源：地形 134 类型、85 张贴图、9 张混合纹理（0 WaterWater、1 WaterShore、2 LandLand、3 FarmLand、4 snowland、5 IceWater、6 RoadLand、7 ShallowsWater、8 Reserved），地形条目 +0x38 名字、+0x390 贴图缓存、+0x3d8 遮罩缓存（TER-04..06）；`colorcorrection.json` 19 套预设（COL-16/22）；地图高度场 `[map+0x110/+0x114]` 等。

---

## 8. 未解与取证边界（不得以推断补位）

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

## 9. 证据索引（本机只读，全部静态）

- 新证（r52-world-next）：`logs/f_10290c5c0.txt`（帧函数全文，本次逐段读 1–66、66–112、504–560、560–700 行）、`logs/f_102957910.txt`（世界入口）、`scripts/frame_names.py`（常量名字符串还原）、`scripts/read_va.py`。
- 旧分册（已证实条目，直接引用）：`work/p1-spec/p1-color/SPEC-FINAL.md`（COL-01..30）、`work/p1-spec/p1-fog/SPEC.md`+`CONTINUATION.md`+`FOURTH.md`（FOG-01..05、3.1–3.7、4.x）、`work/p1-spec/p1-terrain/SPEC-FINAL.md`（TER）、`work/p1-spec/p1-sprites/SPEC-FINAL.md`（SP）、`work/p1-spec/p1-fx/SPEC-FINAL.md`（FX）、`work/p1-spec/p1-engine/ENGINE-MAP.md`+`evidence/{frame-pipeline.md, shader-inventory.md, combine-constants-map.txt}`。
- 同名着色器汇编：`work/p1-spec/p1-fog/evidence/CombineTerrainSpriteSMP_ps.asm` 等。
- 本册与兄弟分册的分工：世界绘制的「步骤顺序/输入输出/数据来源/规则」在本册；界面与交互在 spec-ui；镜头与状态在 spec-state；精灵/特效细则在 spec-fx；全量枚举核对在 spec-inventory；全帧入口在 spec-flow。交叉处只做指针引用，不重复定义。

---

## 10. 第二轮静态闭合（r52-world-next，2026-12-29）

本节逐条处理 §8 未解项：能闭合的写入结论并给依据，读不到的写明静态边界与后续路径。

### 10.1 本册结论订正（W-U-02 闭合）

10.2 已证：`0x1029164c4` 与 `0x102915eb4` 不是世界后处理，而是 HUD/覆盖层顶点批次的提交。
- `0x1029164c4`（=0x1029164d4）入口判 `[hud+0x7b4]`（待画顶点计数）为零则直接返回；非零时：开一遍（vtable+0x38，参数 1,1）→ `0x1034372c0(r, r+0x698)` 绑定场景 RGB 表 → `0x1034376b4(r,1)`、`0x10343722c(r,2)` 设渲染状态 → `0x103437620(r,[hud+0x7d0],0)` → 视口取场景 RGB 表宽高（`0x10343a6d8`）→ `0x103437204` 按计数提交顶点 → `0x10343aa90(着色器=[hud+0x7d8])` → 复位 `0x10343722c(r,0)` → 关一遍 → 清零 `[hud+0x7b4]`。
- `0x102915eb4(hud,x1,x2)`：`x1==3` 支走 `0x10291612c`，用 `[hud+0x200]/[hud+0x208]` 缓冲与 `[hud+0x28]` 着色器画线框批次，计数 `[hud+0x1c0]`；其余走 `0x102915f38`，`[hud+0x1b8]`/`[hud+0x1bc]` 非零时以着色器 `[hud+0x20]` 画两组烟雾/覆盖批次，弹回场景 RGB 表后清零两计数。
- 结论：世界阶段结束后主帧调这两函数，只是把世界里的覆盖几何（线框、烟雾、提示）补画进场景 RGB 表；真正的全屏后处理只有 §3.2 的合成链和 §6 的抗锯齿、辉光。旧稿的「世界后处理」措辞作废。

### 10.2 §8 逐条判定

| 编号 | 第二轮判定 | 依据 / 边界与后续路径 |
|---|---|---|
| W-U-02 | **已闭合** | 见 10.1；证据 `logs/f_1029164c4.txt`、`logs/f_102915eb4.txt` 与 r52-spec-flow `evidence/hud-102915eb4.txt` |
| W-U-04 | **部分闭合** | `0x10290c360` 不写光照色。它取对象 `+0x1cd8` 的视图/投影缓存对象（`0x103dc2cbc` 分配 0x70 字节），若 `+0x5bc..+0x5c8` 与全局缓存 `0x104d2f000+0xb38..` 不一致则由 `0x103443f54` 重算并写回四组浮点（视图矩阵元素、`+0x5b4/+0x5b8` 缩放、`+0x5d4/+0x5d8` 宽高），`0x1034440dc` 提交；末尾回写全局缓存。即它是每帧视图/投影与画面尺寸常量的刷新，光照三常量不在此处写入。光照常量写入点仍待追（见 10.3 边界） |
| W-U-03 | **部分闭合** | 合成程序 `:72–74`：`r1.zw = (FogBorder≠0, Vignette≠0)`，`r0.w = r1.z | r1.y`（FogBorder 或辉光开关），为真才进该块；`:75` 当 `r1.x`（颜色校正开）时 `r3.xyz` 被按位与（地形色经遮罩清零）；`:76–83` 由屏幕坐标乘 `cb0[7].xy`、除 `cb0[7].zw` 与 `cb0[17].x`、加 `cb0[6].xy`，再按 `cb0[17].y==1 ? 2 : 1` 与 `cb0[8].y` 放大，得云/噪声采样坐标；`:84–119` 进三维梯度噪声（输入第三分量取 `cb0[4].w = g_fogFadeAmount`），不是纹理采样。**此段不读 `g_ModulationTexture`**；调制纹理何处被采样仍待查（见 10.3） |
| COL-U-09 | **未闭合（订正前轮）** | `lightMaps.dat` 确实存在：游戏数据目录 `resources/_common/dat/lightMaps.dat`，大小 73,800 字节（= 72 字节头部 + 18 块×4,096 字节）；文件头前 16 字节 `00 10 00 00 00 00 00 00 01 00 00 00 02 00 01 00`。正文 18 块均为 64×64 的字节矩阵，取值 0..16，块 17 为全 4，块 16 几乎全 8。二进制中搜 `lightMaps`/`lightmaps`/`LightMap` 字面加载串均无命中，加载入口与用途尚未定位。地形光照贴图是运行时 CPU 生成的另一张纹理（`Terrain lighting texture`，3W×3H），与本文件是否相关待查。后续路径：追数据目录遍历加载与块编号→地形分支对应 |
| FOG U-1/U-7 | **已闭合（改判）** | 旧「可见度调色表」实为水体类型记录：`0x103245a00` 返回 21 条、每条 0x120 字节的水体类型记录（索引 `[地形对象+0xec]`），`+0x18` 起是 7 档（land/walkable/shallow/normal/deep/ocean/shoreless）×3 个字段＝反射率、高度倍率、不透明度，表内无 RGB 颜色值（r39-fogcolor-evidence 已证）。迷雾颜色来自颜色校正预设的 `fog_tint_color` 等字段（本册 §5.3 的 g_FogTintColor 等），不是该表 |
| W-U-01 | **静态边界** | 可见度纹理 format 7 = 16bpp（每像素 2 字节），但上传走设备虚函数 `vtable+0x180`，该实现不在 Mach-O 可执行文件文本段内（设备层/图形后端），静态读不到。记录缓冲 4 字节、上传参数 pitch=4、设备按 16bpp 步长消费，故哪两个字节成为 R/G 由设备层决定（r49-fog-next 报告）。后续路径：读图形后端动态库或设备层实现（纯静态），否则不得用运行期取样替代规则 |
| COL-U-01 | **静态边界** | 呈现目标格式（是否 sRGB 视图）由呈现对象创建处的格式枚举决定；该枚举的生产点未在可执行文件文本段内定位，暂列边界。后续路径：追呈现对象构造与交换链创建参数（含驱动层） |
| COL-U-02 | **静态边界** | 界面不走合成链（COL-09），其 1.00 显示对应的伽马换算在界面绘制层，属 r52-spec-ui 范围；本册不补位 |
| COL-U-07 | **部分闭合** | 帧函数调 `0x102907008`，该函数为桩、返回 0（r52-spec-flow 逐指令核实），所以「每帧按预设编号选色」不存在于帧循环；颜色预设由数据文件 `colorcorrection.json` 装载并写入常量（见 §5.3 写入点）。帧内渐变触发者仍待查（属本册边界，需追常量写入调用者） |
| COL-U-08 | **静态边界** | 光照贴图 16 类分支的公式已闭合（r31 branch-decoder、p1-color 分册），分支编号到地形名的映射需地形枚举表；本轮未取得新证，维持原状。后续路径：取地形枚举常量并与分支编号表对齐 |
| FOG U-2 | **静态边界** | 四返回码业务命名与掩码归属需追写入者；本轮未新增。后续路径：读掩码写入函数与 `[map+0x32c]` 赋值点 |
| FOG U-4 | **静态边界** | 实体雾中显示/剔除的虚方法与列表插入点未取到；后续路径：跟虚表槽位与列表插入调用 |
| FOG U-8 | **静态边界** | 9 权重数组初始化时机与常量缓冲实际取值未取到；后续路径：读初始化函数与常量上传路径 |
| FOG U-9 | **静态边界** | 小地图迷雾的可见度读取路径未取到；后续路径：追小地图绘制函数对可见度缓冲的读取 |
| FOG U-10 | **静态边界** | 矩形拾取 w4 与返回值用途未取到；后续路径：读上层调用者 0x10331c4b4、0x103325f7c |

### 10.3 与兄弟线的交叉结论（spec-flow、spec-inventory）

- 世界入口调用方：全二进制唯一调用者 `0x10290c6a4`（帧函数内），世界对象取全局 `[0x105696010]`；调用前清三张表并绑 `r+0x698`。帧内顶层次序：`0x102906398`→`0x103437850`→`0x10290d2dc`→`0x10290c360`→`0x102907008`（桩）→清表→世界入口→`0x1029164c4`→`0x102915eb4`→绑场景表→合成→`0x103437944`→可选线框尾段。
- 世界入口内 `0x102957e94` 有 11 处调用，按 `code&7`（pass 0..3 与组 0/8/0x10/0x18）依次处理四组列表：(0x10,list1,0)、(0,list4)、(8,list6)；重复 (0x11,list1)、(1,list4)、(9,list6)；第三组 (0x12,list1)、(2,list4)、(0xa,list6)；尾组 (0x13,list2)、(3,list5)。
- 数据变体（r52-spec-inventory 补）：`modes/Pompeii` 下另有独立的 `water_json/water_def.json`、`colorcorrection_json/colorcorrection.json`、`palettes/b_pompeii_*.pal`、`P_ColorCorrection.inc`；主册只写 `_common` 根下 21 组水体与 19 套颜色预设，Pompeii 另有独立一份。
- 着色器归属（r52-spec-inventory）：合成仅 `CombineTerrainSpriteSMP`；世界阶段其它程序为地形类（TerrainBlend/Solid/SolidLayer/Attributes/LightmapDebug/Select/Wireframe）、水体类（Water/WaterBlend/WaveAnim）；抗锯齿 `antialias`；辉光 `bloomfilterhorz/vert 4/8/12/16` 与 `downsample4`（在 `0x10290bb08` 初始化、`0x10290e7b0` 段使用）；拷贝/呈现 `CopyDirect`。可见度上传无专用着色器。清单外者为 UI/字体/特效/测试类，不属世界。

### 10.4 仍未闭合清单（交总册）

仍然静态读不到或未追到的：FOG U-2/U-4/U-8/U-9/U-10、COL-U-01/U-02/U-08/U-09（文件已确认存在，加载入口未定位）、W-U-01（设备层）、W-U-04 光照常量写入点、W-U-03 调制纹理采样点、COL-U-07 渐变触发者。各条后续路径见 10.2。

---

## 11. 第三轮补录（r52-spec-inventory 点名的 M28 与 M48）

### 11.1 M28　地形混合层纹理生成（`0x10295cf20`，GenerateBlendTextureLayers）

**位置与调用方。** 全二进制唯一调用点 `0x102963034`（位于函数 `0x102961d18` 内、`0x102962cb0` 置位 `[对象+0x121]` 之后，调用后 `0x102963038` 清 `[层记录+0x10]`、`0x102963044` 清 `[对象+0x121]`）。调用参数：x0＝渲染对象（下称 renderer）、x1＝层描述结构体、w2＝`[renderer+0x121]`（由调用传入的标志，非零时走标记/调试路径 `0x10295d80c` 等）。函数内首条调试日志串为 `0x10417e3e4`「Generating blend texture layers」；创建两张顶点/索引缓冲时用的名字是 `0x10417e41f`「TerrainBlendVB」与 `0x10417e42e`「TerrainBlendIB」。

**输入数据。**
- x1 结构体：`+0x00/+0x04/+0x08/+0x0c` 为矩形与高度参数（循环上界取 `[x1+0x0c]` 与逐行累计），`+0x48/+0x50` 为 8 字节指针数组的首尾（层描述项列表），`+0x18/+0x20/+0x28` 为输出顶点数组首/尾/容量（函数写完回填）。
- renderer 侧：`[renderer+0x108]` 为地图/网格访问对象，经 `0x102fb1590`、`0x102fb1618` 两个查询函数（各以 x1=列、x2=行）取每格的两项值；`[renderer+0x108]->[+0x5fc0]` 为地形类型记录表，每条 `0x1f0` 字节，字段 `+0x60`（整数权重/代价）、`+0x64`（整数）、`+0xf8`（有符号 16 位，`-1` 表示不覆盖）。
- 每层描述项：`[x24+0]` 字节＝该层的地形类型编号，`[x24+4]` 字（32 位）＝第二类型编号或 `-1`。
- 常量表：`0x1046166a0`（按类型编号索引的 32 位值）、`0x104d38000+0x168`（按记录字段索引的 32 位表，`+0x60` 取出的下标）、0x104458000+0xb10 与 0x104617000+0x190（两个 16 字节常量）。

**生成流程（逐段）。**
1. 外层遍历层描述数组（`[x1+0x48]..[x1+0x50]`，步长 8）。项数为零时直接跳到收尾。
2. 对每一项，取类型 A＝`[x24]` 与 B＝`[x24+4]`；由 A 查记录得 `+0x60` 权重 wA、`+0x64` 表下标；B≠−1 时 `w = wB*1000 + wA`，B==−1 时 `w = wA*1000`（存 `sp+0x94`）；随后在层矩形内逐格扫描（x 自 `[x1+0]`，y 自 `[x1+0x04]`，逐行累计高度，越界按 `[x1+0x0c]` 与 `0x110/0x114` 的宽高界截断，见 `0x10295d1dc..d290`）。
3. 每格调 `0x102fb1590`、`0x102fb1618` 取该格类型与掩码；类型等于层类型 A 且掩码匹配 `[x24+4]` 时进入候选；否则继续。权重比较：`w格 > w层` 则跳过（`0x10295d1a8`、`0x10295d1c4` 的 `b.gt`）。
4. 对候选格检查四邻（左 `x−1`、右 `x+1`、上 `y−1`、下 `y+1`，越界用 `[renderer+0x110]/[renderer+0x114]` 判定），邻格的类型是否落在两张 64 位位图掩码中（编号 ≤0x39/0x3a，掩码常量按位测试，`0x10295d220..d2e8`、`0x10295d2bc..d31c`、`0x10295d468..d6a4` 等同类段），得到 `w21`（邻接存在）与 `w13`（同类型/同类邻接）两个布尔量。
5. 记录输出：每格生成一条 0x24 字节记录（`x8` 起：`stp w28,w26`＝行列，`strb w13`＝邻接标志；随后 `str w24` 等写数值），追加进 `sp+0x40..` 的数组（容量满时按 1.5～2 倍扩容，`0x10295db04..` 段）；另有按类型和表下标分组的临时数组（`sp+0xd0` 起始，每项 0x18 字节，元素步长 12，`0x10295d700..d728`），以及 0x20 字节的项数组（`0x10295da24..da30`）。
6. 收尾：把 `[x24+4]` 取 `[x1+0]` 对应记录的 `+0xf8`（有符号 16 位，非 −1 时覆盖为 B 的字段），计算最终顶点数与索引数（`w22/6` 等除法），分配并写回 `[x1+0x18]/[x1+0x20]/[x1+0x28]`（`0x10295e198..e1b4`）。
7. 创建两张缓冲：`0x103443cc4(name="TerrainBlendVB", 0x28, 大小, 2)` 返回对象存 `[记录+0x18]`；`0x10343f160(name="TerrainBlendIB", 大小, 0x41)` 返回对象存 `[记录+0x20]`；各自再经 `0x103444260` 与 `0x10343f594` 完成提交，并把 `[record+0x30]` 等回收列表等登记（`0x10295e18c..` 段）。
8. 结尾：若 w2（`[renderer+0x121]`）非零，对临时数组做一次 `0x100a34be4` 排序并计算统计量；最后按 `[x1+0x18]/[x1+0x20]` 等收尾并返回（`0x10295e25c..e30c`）。

**边界与未证。** 上面 1～8 为逐段从汇编读出（证据 `logs/m28_10295cf20.txt`，1252 行全函数）。仍有未定的语义细节：两张 64 位位图掩码的类别含义、`0x1046166a0` 表的用途、`+0x60` 整数权重与 `+0xf8` 覆盖字段的业务含义、`w2` 调试路径里的统计量。这些属「编号→语义」层，按原版流程规则整理时需与地形分册（p1-terrain TER 条目）合并确认；本册登记生成过程与数据流，不补语义。

### 11.2 M48　第二入口 `0x1035193d8`（登记与交叉引用）

本册只作登记：该入口的作用是**世界开关与缓冲开关双关时的一帧纯 2D 合成**——调用 `0x10290c5c0(renderer,0,0,0)` 后只走前置上传、最终拷贝与界面尾段，不走世界、合成、抗锯齿、泛光；随后自行画等宽缩放四边形与列表图块并呈现，返回 `[self+0x30]!=0`。它无任何直接调用者（全 `__text` 无 BL、无静态指针引用），调用方待定。完整语义与逐指令依据属**总流程分册 C 字（r52-spec-flow `PIPELINE.md` §5.3）**，本册不重复。

---

## 12. 第四轮补录（r52-spec-inventory 第二轮对照点名项）

### 12.1 地形四条着色程序的规则与入口

汇编：`playback/engine-spec/terrain/evidence/disasm/{TerrainSelect_ps,TerrainSolidLayer_ps,TerrainWireframe_ps,TerrainLightmapDebug_ps}.txt`（TerrainLightmapDebug 旧版同形汇编在 `work/p1-spec/p1-color/evidence/asm/`）。程序装载器 `0x103235b84` 建 10 个对象（约 `0x1d8` 字节），写出槽位：`+0x38` TerrainSolid、`+0x40` TerrainBlend、`+0x48` TerrainSolidLayer、`+0x50` WaveAnim、`+0x58` TerrainSelect、`+0x60` TerrainAttributes、`+0x68` TerrainWireframe、`+0x70` TerrainLightmapDebug、`+0x78` Water、`+0x80` WaterBlend；程序名串自 `0x10420c466` 起。装载器的调用者为 `0x103235b5c`、`0x103235f30`。

| 程序 | 规则（逐指令） | 绘制入口（本机） | 等级 |
|---|---|---|---|
| TerrainSelect_ps（17 行） | `mul o0.xyzw = cb0[1].xxxx × (0.5,0.2,0,0.8)`；不采样纹理；`cb0[1].x` = 选择强度（`g_SelectionIntensity`，由绘制侧换算后写入） | 帧段 `0x1032363c0` 尾跳 `0x103238ddc`；读槽 `+0x58`，绑 `g_mWorldViewProjection`（`0x10417c39a`）、`g_mapWidth`/`g_mapHeight`（`0x10420c52f`/`0x10420c53a`）、`g_SelectionIntensity`；对选择记录循环绘制（`0x103238c64` 之前） | 已证实（本机着色器＋本机程序） |
| TerrainSolidLayer_ps（29 行） | `r0=t0@v1.xy`、`r1=t1@v1.xy`、`r2=t2@v1.xy`（t2 单通道为遮罩）；`r1.xyz = r1·r2.x`；`r0.w = 1−r2.x`；`o0.xyz = r0.xyz·r0.w + r1.xyz`；`o0.w = 0`。即「底色·(1−遮罩) + 图层·遮罩」，不透明实心 | 帧段 `0x1032363c0` 内 `0x103238508` 起：逐记录取层/遮罩/底纹（取图 `0x10343a20c`、`0x10343b214` 等），读槽 `+0x48`；记录带图层（+4≠−1）置 `g_OverlayForEdges`=1.0，否则 0.0（旧 CONTINUATION 已证，本机帧段复核） | 已证实（本机着色器＋本机程序） |
| TerrainWireframe_ps（17 行） | `mov o0.xyzw = cb0[1].xyzw`；不采样；颜色来自常量 | 线框几何由 `0x10290c5c0` 尾段 `0x1029164c4`（§10.2 已证：补画进场景 RGB 表，不是全屏后处理）；`0x1032363c0` 内 `0x103239554`/`0x10323894c` 段设置状态 | 已证实（本机着色器）；入口为段内子程序，独立调用者未单列 |
| TerrainLightmapDebug_ps | `t0@v1.zw` 单通道采样；`o0.xy = t.xy`；`o0.zw = (0,0,0.5,0.5)` | `0x103238c64`：读槽 `+0x70`，`g_LightmapTexture = [x8+0x2f8]`；全二进制未找到调用者 → **入口未闭合**（调试程序，非正式路径） | 已证实（本机着色器）；入口未闭合 |

其余地形类程序（TerrainSolid、TerrainBlend、TerrainAttributes）见 §3、§4、§6 与旧 TER 条目。

### 12.2 世界各类绘制的入口地址（本机复证）

| 对象 | 入口 / 子程序（本机） | 说明 |
|---|---|---|
| 世界总入口 | `0x102957910`（唯一调用者 `0x10290c6a4`） | §10.1 已证；renderer=`[0x105695e20]`（`0x10290b374` 构造的单例对象 `+0xe20`） |
| 派发器 | `0x102957e94(ctx,renderer,code,count,offset)`，11 处调用 `0x102957c80..d74` | `code&7`=pass、`code&0x18`=group；四组列表见 §10.3，细则属 spec-fx `SPEC-WORLD-PASS.md` §3–§4 |
| 提交几何 / 程序 | `0x103437214(r,6·count,1,offset,0,0)`；`0x10343aa90(p)` | 前者转发设备虚表 `+0xa0`；后者 `strb wzr,[p+0x51]` 复位 |
| 地形帧段 | `0x1032363c0`；子段 `0x103239554`、`0x10323894c`、`0x10295c330`、`0x103236a2c`；尾跳 `0x103238ddc`、`0x103238c64` | 含水体+选择+调试段；瓦片绘制 `0x103236d78`（调用者 `0x103236464`） |
| 精灵 | `0x10295560c`（Sprites / SpritesSLD / SpriteShadows 三程序共用）；绘制循环 `0x102957004`；覆盖层 `0x1029200d4` | 旧 SP 条目，本机程序复核 |
| 粒子 | `0x10292da48` | 旧 FX 条目，本机程序复核 |
| 火星（ember） | `0x102f26830`、`0x103b15e68` | 旧 FX 条目，本机程序复核 |

### 12.3 small-trees 与 graphics_x1/x2.txt 的归属判定

- **small-trees（104 个 .sld）**：数据目录 `resources/_common/drs/small-trees/` 只有 104 个 `.sld`，无其它文件。二进制里出现串 `small-trees\` 于 `0x10417db85`（紧邻 `.sld`、`.smx`、`.smp`、`.slp`、`_x1`、`n_tree` 等串），但整条加载路径的引用未能定位（本机全量 ADRP 扫描无命中；已停用该方法）。**判定：属世界精灵资源，加载入口尚未闭合**（见 §12.6 新未解项）。旧 TER/SP 条目无此目录。
- **graphics_x1/x2.txt**：文件实际位于 `resources/_common/drs/graphics_x1.txt`（137 字节、6 行）与 `resources/_common/drs/graphics_x2.txt`（491 字节、22 行），不在 `drs/graphics/` 子目录下（该子目录只含 `sld/slp/smp` 文件），文件确实存在；内容为纯文本类别标题，二进制无 `graphics_x1`/`graphics_x2` 字面引用。**判定不变：属旧资源集索引的纯文本清单，不属渲染规则数据，也不属本机读取路径。**（位置依 r52/spec-inventory INVENTORY R45 重判订正；纠错记录见文末 §12.8）

### 12.4 shadow.col 与 g_ShadowColor 的关系：**未证**（新增 COL-U-10，保持未闭合）

本轮本机复核（证据 `logs/shadowcol_102cf1020.txt` 644 行、`logs/shadowcol_caller.txt` 194 行）：

- 读取函数 `0x102cf1a24` 尾跳进 `0x102cf1020`（inventory 的「0x102cf1020」即同一函数）。逐段读出：先把三个对象字段从传参里搬入（`+0x18`、`+0x20`、`+0x28`）；当 `[对象]`==0（`ldr w8,[x19]; cmp w8,#0xf` 为不等于则跳到 `0x102cf18f4` 清计数）时进入读表：仅当 `[对象+0x1c]==0xf`、且 `[对象+0x18]==0` 时才 `mov w0,#0x100` 分配 256 字节并清零 16 次 16 字节（`102cf17ec..1818`）；然后打开 `shadow.col`（串 `0x1041bcb53`，`0x102b9f4f0`，参数 7 与标志 1）并逐行读，读到每个整数后 `strb w8,[x9,x22]` 写入表，循环 `cmp x22,#0x100`，共 256 项（`102cf1890..18d8`）；读完 `[x19+8]=表`，再把 `[x19+0x34]=0`、`+0x2c` 清 0 后返回。
- 调用方 `0x1033713f8`（源文件串在 `0x104216a8f`：`.../Aoc/Source/Game/World/BaseWorld.cpp`）用 SRead 模板（源行号 `0x36a`，报错格式串 `0x104216d7c`）读一个名为 `&numColorTables` 的整数计数（`0x102934094`/`0x10285fbbc`，串 `0x104216d6c`），循环 `0x1033715a4` 为每个条目分配 `0x38` 字节对象（`0x103dc2cbc`）、调 `0x102cf1a24` 读入，再挂到 `[x21+0xe8]` 处指针数组并递增 `[x21+0xf8]`。所以 `shadow.col` 是 BaseWorld 的一个配置对象字段，按「对象类型 0xf」解析。
- `g_ShadowColor` 是合成程序常量，值来自当前颜色校正预设的 `shadow_color` 字段（写入点在 `0x10290cba4` 附近，§10.5 已证），是浮点 RGB。
- **两者关系未证**：现有路径中 `shadow.col` 的 256 字节表写入 `[对象+8]`，而该对象所在数组 `[BaseWorld+0xe8]` 的下游读取者尚未追到，且它与合成常量写入点无直接调用链。**判定：COL-U-10「shadow.col 表的消费者，与 g_ShadowColor 是否相关」未闭合。** 不据「名字相近」作推断。

### 12.5 旧 p1-color / p1-fog / p1-terrain 全量条目的本机复证与等级

等级口径：**本机复核**＝本轮或前几轮直接读本机可执行文件/着色器/数据表；**沿用旧分册**＝仅旧 EXE 版本查出，本机未重取（写作等级保留「旧分册（未本机复核）」）。本册前文已写内容的条目给本机条文位置，不重复。

**p1-color（COL-01..30）**

| 条目 | 内容一句 | 等级 | 本机/旧位置 |
|---|---|---|---|
| COL-01 | 全屏合成程序是颜色唯一出口 | 本机复核 | §3 |
| COL-02 | 光照色三项式（散射×贴图R + 环境 + 基础） | 本机复核 | §4 |
| COL-03 | 场景对象单光照系数 | 沿用旧分册（本机合成指令同形，§4 已引） | 旧 §4.3 |
| COL-04 | 已作废（保留编号） | — | 旧分册 |
| COL-05 | 阴影权重取元数据纹理、夹 0.375×2、按像素奇偶 | 本机复核 | §3 |
| COL-06 | 场景色按场景 α 掺进地形色 | 本机复核 | §3 |
| COL-07 | 五步固定后处理 | 本机复核 | §3 |
| COL-08 | 伽马段不在门控内，`exp(log|c|×强度)` 上限 1 | 本机复核 | §3 |
| COL-09 | 只有合成程序读后处理常量 | 本机复核 | §3.3、§7 |
| COL-10 | 晕影公式 | 本机复核 | §3 |
| COL-11 | 画面级辉光段 | 本机复核 | §6、§1 第 14 步 |
| COL-12 | 抗锯齿/锐化为独立条件段 | 本机复核 | §1 第 12 步（判据已订正） |
| COL-13 | 水面法线三次采样 | 沿用旧分册（本机着色器文件在） | 旧 §5 |
| COL-14 | 水面颜色公式 | 沿用旧分册 | 旧 §5 |
| COL-15 | 21 组水体定义 | 旧分册 + 数据核对（§10.4 注 Pompeii 独立一份） | §10.4 |
| COL-16 | Default 淡配置 43 字段 | 沿用旧分册（数据） | 旧 §6 |
| COL-17 | 参考采集机选项状态 | 沿用旧分册（数据） | 旧 §6 |
| COL-18 | 中间表面尺寸与格式 | 本机复核 | §2 |
| COL-19 | 选项到参数换算 | 沿用旧分册（本机选项函数已读，未逐条重核） | 旧 §7 |
| COL-20 | 选项字段与常量字段对齐 | 沿用旧分册 | 旧 §7 |
| COL-21 | 颜色校正只作用合成，HUD 与精灵不过 | 本机复核 | §7 |
| COL-22 | 19 套预设 | 沿用旧分册（数据） | 旧 §7 |
| COL-23 | 网页拟合色调参数作废（实验开关） | 沿用旧分册（原则条目） | 旧 §7 |
| COL-24 | 光照贴图三步生成 | 本机复核 | §4 |
| COL-25 | 光照贴图 3×3 固定权重 | 本机复核 | §4 |
| COL-26 | 辉光高斯核 | 本机复核 | §6 |
| COL-27 | 预设当前/目标两套、编号切换 | 本机复核（部分） | §10（COL-U-07 未闭） |
| COL-28 | 无第二段 sRGB 转换 | 本机复核（推断级，交换链格式未读） | §3 / COL-U-01 |
| COL-29 | 辉光四分量对齐 | 本机复核 | §6 |
| COL-30 | 光照贴图 16 类分支与 MT19937 抖动 | 沿用旧分册（公式）+ 语义未证 | §4 / COL-U-08 |

**p1-fog（FOG-01..05、3.1–3.7、4.x）**

| 条目 | 等级 | 本机/旧位置 |
|---|---|---|
| FOG-01 每格记录与四值编码写入 | 沿用旧分册 | 旧 §2 |
| FOG-02 查询函数四返回码条件式 | 沿用旧分册 | 旧 §2 / FOG U-2 |
| FOG-03 对象资源与字段 | 沿用旧分册 | 旧 §2 |
| FOG-04 状态→类别→调色表访问 | 本机复核（§10.3 订正：表实为水体类型记录） | §4、§5 |
| FOG-05 调色表本体 | 本机改判（改为水体类型记录，雾色来自预设字段） | §4、§5 |
| 3.1 可见度纹理坐标与采样 | 本机复核 | §4、§5 |
| 3.2 可见度曲线精确公式 | 本机复核 | §4、§5 |
| 3.3 合成内使用位置 | 本机复核（行号 530/535/538/544/558–564/581） | §5（合成 asm 595 行） |
| 3.4 迷雾噪声结构逐条 | 本机复核 | §5 |
| 3.5 精灵与可见度 | 沿用旧分册 | 旧 §3 |
| 3.6 小地图迷雾 | 未解（FOG U-9） | §8 |
| 3.7 九权重卷积 | 沿用旧分册 | 旧 §3 |
| 4.1–4.3 实体可见性筛选层 | 沿用旧分册 | 旧 §4 / FOG U-4 |

**p1-terrain（TER-01..20）**

| 条目 | 等级 | 本机/旧位置 |
|---|---|---|
| TER-01 三段结构 | 本机复核 | §1、§3、§4、§12.1 |
| TER-04..06 134 类型 / 85 贴图 / 9 混合纹理 | 旧分册 + 数据核对；9 张混合表名字与旧表一致 | §7、§12.1 |
| TER-07 单层各向异性原样输出 | 本机复核 | §12.1（TerrainSolidLayer 底层） |
| TER-08 叠层公式 | 本机复核 | §12.1（逐指令） |
| TER-09 混合纹理坐标与 `g_OverlayForEdges` | 本机复核（g_OverlayForEdges 逐记录 1.0/0.0） | §12.1、§10.1 |
| TER-10 混合纹理红通道为 α | 沿用旧分册 | 旧 §3 |
| TER-11..13 属性缓冲两通道与光照 | 本机复核 | §4 |
| TER-14 高度公式 0.4082483 | 沿用旧分册 | 旧 §5 |
| TER-15 实心 3×3、16 形状表、四角掩码 0.8426970 | 沿用旧分册 | 旧 §5 |
| TER-16 合成后处理常量 | 本机复核 | §3 |
| TER-17/18 贴图/遮罩入口与回落 blend_mask_01 | 沿用旧分册 | 旧 §2 |
| TER-19 崖壁 = 独立图形对象 type 10 | 沿用旧分册 | 旧 §6 |
| TER-20 UV=(fmod(格,10)+偏移)/10 | 沿用旧分册 | 旧 §5 |
| 未解 U1..U7 | 沿用旧分册，仍未闭合 | 旧 §11；§11.1 另加掩码类别/表语义四项未证 |

### 12.6 新增未解登记（并入 §8 口径）

| 编号 | 事项 | 状态 | 下一步 |
|---|---|---|---|
| COL-U-10 | `shadow.col` 256 字节表的下游消费者，与 `g_ShadowColor` 是否相关 | 未闭合（读取函数与调用方已证） | 追 `[BaseWorld+0xe8]` 数组的读取者 |
| W-U-05 | `small-trees` 目录的加载入口 | 未闭合（串已定位，引用未定位） | 从 `0x10417db85` 邻处串所属函数体查路径拼接 |
| W-U-06 | TerrainLightmapDebug 的调用者（调试程序，非正式路径） | 未闭合 | 扫 `+0x70` 槽位的读取者 |

### 12.7 本轮新证据

- `logs/shadowcol_102cf1020.txt`（644 行，含读表全段 102cf17c0–102cf18f8）
- `logs/shadowcol_caller.txt`（194 行，调用方 `0x1033713f8` 头段）
- `logs/terrain_shaderload.txt`、`logs/terrain_shaderload2.txt`（10 个程序对象与槽位）

### 12.8 更正记录

- `graphics_x1/x2.txt` 的位置：§12.3 初稿误写为「位于 `_common/drs/graphics/` 下、本机不含」；依 r52/spec-inventory INVENTORY R45 重判，实为 `resources/_common/drs/graphics_x1.txt`（137 字节、6 行）与 `graphics_x2.txt`（491 字节、22 行），纯文本类别标题、程序无字面引用。已改 §12.3 两句，结论（非渲染规则、不属本机读取路径）不变。
