<!-- r54:nav:start -->
# P03 §3 合成程序 CombineTerrainSpriteSMP

> r54 金字塔篇文件 · **V03-C02** · 所属卷：[V03　世界渲染：合成、光照、可见度与雾](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L683–L744（62 行） |
| 原文字节 | 10,044 |
| 本篇原文 sha256 | `d42d0854e818d73a96245a54de27e381784d2b0f8635f1c45081adb1f15ac313` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V03-C01](01-overview-surfaces.md) · 下一篇：[V03-C03](03-lighting-fog-evidence.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L683　3. 合成程序 CombineTerrainSpriteSMP（COL-01/02/05/06/07/08/10/28）
- L685　3.1 输入与采样器（W-02，程序：帧函数常量绑定段）
- L698　3.2 固定次序与公式（着色器：`CombineTerrainSpriteSMP_ps`，指令行 12–581；逐行对照 `work/p1-spec/p1-fog/evidence/CombineTerrainSpriteSMP_ps.asm`）
- L728　3.3 合成常量与写入来源（W-04，程序：帧函数 0x10290c6d4–0x10290ce4c；`work/p1-spec/p1-engine/evidence/combine-constants-map.txt`）
- L737　3.4 阴影与场景混合（COL-05/06）

<!-- r54:nav:end -->
<!-- r54:src:start -->
### 3. 合成程序 CombineTerrainSpriteSMP（COL-01/02/05/06/07/08/10/28）

#### 3.1 输入与采样器（W-02，程序：帧函数常量绑定段）
合成程序对象 `+0x1cf0`（另一路 `CombineCheapNoise` 依能力分支）。逐帧按名字绑定五张纹理：

| 采样寄存器 | 常量名 | 来源字段 |
|---|---|---|
| t0 双线性 s1 | `g_TerrainTexture` | `[this+0x6c0]` |
| t1 双线性 s1 | `g_TerrainAttributeTexture` | `[this+0x6c8]` |
| t2 双线性 s1 | `g_SceneRGBTexture` | `[this+0x698]` |
| t3 双线性 s1 | `g_ModulationTexture` | `[this+0x6a0]` |
| t4 点采样 s0 | `g_MetaTexture` | `[this+0x6a8]` |

（`0x10343b2a8` = 按名设纹理，`0x10343a20c` = 按名取常量地址。）

#### 3.2 固定次序与公式（着色器：`CombineTerrainSpriteSMP_ps`，指令行 12–581；逐行对照 `work/p1-spec/p1-fog/evidence/CombineTerrainSpriteSMP_ps.asm`）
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

#### 3.3 合成常量与写入来源（W-04，程序：帧函数 0x10290c6d4–0x10290ce4c；`work/p1-spec/p1-engine/evidence/combine-constants-map.txt`）
- 纹理类 5 个见 3.1；`g_Time`（写入地址 0x10290c784）、`g_Res`（0x10290c824）、`g_fogFadeAmount`（0x10290c844）、`g_fogCellSize`（0x10290c884）、`g_FogScreenULOffsets`（0x10290c8b8，2 分量）、`g_zoom`（0x10290cd44）、`g_SpriteResolution`（0x10290cd64）。
- 开关与强度：`g_OptionColorCorrection`(0x10290c8d8)、`g_OptionColorCorrectionIntensity`(0x10290c8f8)、`g_OptionBloom`(0x10290c918)、`g_OptionBloomIntensity`(0x10290c938)、`g_OptionVignette`(0x10290c958)、`g_OptionVignetteIntensity`(0x10290c978)、`g_OptionFog`(0x10290c998)、`g_OptionFogIntensity`(0x10290c9b8)、`g_OptionFogBorder`(0x10290c9d8)、`g_OptionFogBorderIntensity`(0x10290c9fc)、`g_FogWeakness`(0x10290ca24)、`g_OptionGammaIntensity`(0x10290ca44)、`g_OptionDamage`(0x10290ca64)、`g_TerrainTintColor`(0x10290cb44)、`g_BloomTerrainCorrection`(0x10290cb64)。
- 后处理：`gPostGamma`(0x10290ca84)、`gPostSaturation`(0x10290caa4)、`gPostContrast`(0x10290cac4)、`gPostBrightness`(0x10290cae4)、`gPostTintFactor`(0x10290cb04)、`gPostTintColor`(0x10290cb24，3 分量)、`g_ShadowStrength`(0x10290cb84)、`g_ShadowColor`(0x10290cba4，4 分量)、`g_CloudSize`/`g_CloudStrength`/`g_CloudVector`(0x10290cbc4/0x10290cbe4/0x10290cc14)、`g_OptionDistanceFog`(0x10290cc24)、`g_DistanceFogVisibleIntensity`(0x10290cc44)、`g_DistanceFogColor`(0x10290cc64)、`g_OptionDistanceFogIntensity`(0x10290cc84)、`g_VignetteBorder`(0x10290cca4)、`g_VignetteRadius`(0x10290ccc4)、`g_VignetteSmoothness`(0x10290cce4)、`g_VignetteIntensity`(0x10290cd04)、`g_VignetteColor`(0x10290cd24)、`g_smpUVoffset`(0x10290cd84)、`vLightColorDiffuse`(0x10290cdf4)、`vLightColorAmbient`(0x10290ce14)、`vLightColorBase`(0x10290ce34)。
- `g_ShadowStrength`/`g_ShadowColor` 受颜色校正总开关约束（COL-05 边界）。
- `g_VignetteSmoothness` 在反射表中有、程序未读（COL-10）；`gPostGamma` 同理（COL-08）。
- 选项→参数换算（COL-19，程序 0x102903814）：强度类 ÷100、颜色校正强度 ÷200、边缘模糊强度 ÷66、伽马取倒数、抗锯齿非零即真。
- 常量来源：Default 预设 43 字段值见 COL-16；19 套预设全量见 `work/p1-spec/p1-color/evidence/colorcorrection-19-presets.json`，游戏两份安装的 `colorcorrection.json` 摘要一致。地形色调默认白（1,1,1）、辉光地形修正默认 0.95（TER-12）。

#### 3.4 阴影与场景混合（COL-05/06）
- `round(meta.w × 32)` 的奇偶得布尔（`:27–35`）；`r4.x = clamp(meta.w, 0, 0.375) × 2`（`:36–40`）；`r5.x = r4.x × g_ShadowStrength`；`r2.w = (g_OptionColorCorrection≠0) ? r5.x : r4.x`（`:41–43`）。
- `r1.yzw = lerp(场景色, 场景色 × g_ShadowColor, r2.w)`（`:44–46`），按奇偶在已阴影与场景原色之间二选一（`:46`）。
- 混合：`c = 地形色 + 场景α·(阴影后场景色 − 地形色)`（`:63–64`）。这一步之后才进入雾与后处理。
- 调制纹理（`g_ModulationTexture`，即 `+0x6a0`，A8）在 `:80–83` 还参与另一路计算：`cb0[17].y==1 ? 2 : 1` 作为倍率（W-U-03，待逐行翻译）。

---

<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V03-C01](01-overview-surfaces.md) · 下一篇：[V03-C03](03-lighting-fog-evidence.md)
<!-- r54:nav:end -->
