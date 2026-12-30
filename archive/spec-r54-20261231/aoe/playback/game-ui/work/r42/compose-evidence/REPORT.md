# R42-compose-evidence 报告：统一合成候选三项未证输入取证

日期：2026-12-28。工作目录：`playback/game-ui/work/r42/compose-evidence/`。
性质：只读取证，不改产品代码（`public/`、`work/r42/compose/` 均未动），不提交 git，未启动原版游戏或 Capture Age，未开浏览器。
证据原始数据：`results/evidence.json`（每条含 VA、文件偏移、原始字节、所引规范行）。工具：`scripts/disasm.py`（capstone 5.0.7，arm64 主程序，VA→文件偏移经 Mach-O 段表校验）、`scripts/collect_evidence.py`（汇总证据）。

## 0. 结论

本轮把 R42 候选（`?compose=1`）三项未证输入各推进了一步：阴影元数据布局与奇偶规则确认了两条**新指令级发现**（地形路径也被阴影权重压暗、阴影权重对地形先饱和而对场景不饱和），并确认伽马界面值到指数的完整算式；场景缓冲的身份、生命周期、alpha 算术来源已证实，但**写入端混合状态仍缺**；选项表的行与类型已读出，但**出厂默认值未取到**。因此三项都还不能标为 CLOSED。

## 1. 问题清单（开工时写定）

| 项 | 需要什么数值/语义 | 影响规则 | 开工时已有证据 |
|---|---|---|---|
| Q-A 场景色缓冲 alpha | t2 `g_SceneRGBTexture` 的 alpha 是什么（覆盖率/不透明度/预乘？怎么算出来），网页 2D straight alpha 是否同义 | COL-06（`c + s.a*(s.rgb−c)`）、COL-05 的通道分支 | 规范有公式；alpha 来源无 |
| Q-B 阴影元数据 | t4 `g_MetaTexture` 的通道/位域布局；t3 `g_ModulationTexture` 各分量；奇偶抖动规则由谁写、谁读；阴影作用到哪些像素 | COL-05、COL-06 | 规范有 `round(w×32)` 奇偶、clamp 0.375×2、强度/颜色；写入端、元数据内容缺 |
| Q-C 选项/预设 → 常量 | 各选项默认值与宿主位置；AO 选项到常量换算；预设默认（Default）；Gamma 界面值→指数 | COL-10、COL-07、COL-08、TER-12、COL-16、COL-19、COL-20 | 换算表有；参考机快照有；出厂默认无；gamma 映射只到「取倒数」 |

## 2. Q-A 场景色缓冲 alpha

### 2.1 已证

1. **缓冲身份**：t2 = `g_SceneRGBTexture` = 渲染对象 `+0x698`「Scene RGB Surface」，屏幕尺寸、`B8G8R8A8_UNORM`（DXGI 87）、非 sRGB（COL-18；主程序 `0x10290c72c ldr x2,[x20,#0x698]` 绑到名字 `0x10417c2b6`）。
2. **每帧清零**：一帧函数 `0x10290c5c0` 在 `0x10290c63c–0x10290c680` 把 `+0x698`（Scene RGB）、`+0x6a8`（meta）、`+0x6a0`（shadow）三张表全部清成 0（`ldr x0,[x20,#0x698]; movi v0..v3=0; bl 0x103434bcc`，后两张同）。网页候选「每次清空场景画布」这一结构与引擎一致。
3. **交接**：世界入口 `0x102957910` 把 `+0x698` 装进精灵渲染器的 `+0x1f8`，把 `+0x6a0/+0x6a8` 成对装进 `+0x200`（`0x10295793c–0x102957948`）。
4. **alpha 的算术来源（新）**：`SpritesSLD_ps` 主通道（pass 1）的 alpha：IL 89–93 `lt r0.w, r1.w, 0.5; discard_nz; ge r0.w, r1.w, 0.5; and 0x3f800000; mul r1.w, r0.w, v1.w`；IL 159–167 光照系数 `1−0.05·sat(attr.b+0.25)²` 同时乘进 RGBA；IL 221 `mov o0.xyzw, r1.xyzw`。
   - 即：**alpha 先做 0.5 硬切（非透即实，没有半透明覆盖率），存活像素的 alpha = 顶点透明度系数 `v1.w` × 精灵光照系数（0.95–1）**。
   - 对比网页：2D canvas 的 alpha 来自 PNG 抗锯齿边缘，是连续值、straight alpha。「连续抗锯齿 alpha」与「0/1 硬切 × 顶点系数 × 光照系数」不是同一个量。这是本轮对候选 §4-1 的直接回答：**候选把 PNG 的边缘 alpha 当引擎场景 alpha 用，语义不同；引擎在 0.5 处硬切。**
   - 该结论同时意味着：被 discard 的像素不写场景缓冲；存活像素在场景缓冲里的 alpha 至少 0.95（除非 `v1.w` 本身 <1）。

### 2.2 未证与下一步

- **写入端混合状态**：pass 1 输出与 Scene RGB 表面之间是「源 alpha / 1−源 alpha」「one / 1−src-alpha」「one / one」还是替换，着色器文本里没有；`p1-sprites` U-02/R2-U-02/R3-U-03 一直未解。这一步决定 `s.rgb` 是直通颜色还是已预乘、alpha 是覆盖还是不透明。
- 下一步：(a) RenderDoc 或 Xcode「Capture GPU Frame」抓一帧，在 `CombineTerrainSpriteSMP` 的 draw 处导出 `g_SceneRGBTexture`/`g_ModulationTexture`/`g_MetaTexture`，同时读精灵 draw 的 blend state；(b) 纯静态：读 D3D11→Metal 状态工厂里精灵提交（`0x1029561dc` 构造顶点 128 B；`0x102957e94` 写常量）所用的 blend 描述。
- 另：pass 0/3 写的元数据（`o0 = v6.xyzw`，`v6 = pass==3 ? v5 : v4`）的**内容**仍未解（R2-U-05）。

## 3. Q-B 阴影元数据（新发现两条）

### 3.1 布局（已证）

| 纹理 | 绑定 | 对象字段 | 格式 | 复合时用法 |
|---|---|---|---|---|
| t2 | `g_SceneRGBTexture` | +0x698 | BGRA8 | `r3.w` 场景 alpha |
| t3 | `g_ModulationTexture` | +0x6a0 | A8（采样宽 w） | `r4.w` 阴影权重源 |
| t4 | `g_MetaTexture` | +0x6a8 | BGRA8，s0 点采样 | `r5.w` → `round(w×32)` 奇偶 |

- 阴影 pass `SpriteShadows_ps`：`t8 = g_metaTexture`（bindPoint 8，count 1；`g_shadowAtlases` bindPoint 0 count 8）、`metaUV=(0.5·v2.x+0.5, −0.5·v2.y+0.5)`、`q=round(meta.a×32)`、`odd = (2·frac(q/2) > 0)`、`if (v1.w ≠ 0 && odd) discard_nz`（IL 15–28）；输出 `sample(shadow slice).x` 复制到 RGBA（IL 70）。

### 3.2 新发现 1：地形也被阴影权重压暗（COL-05 现文未写）

`CombineTerrainSpriteSMP_ps` IL 25–62：

```
r4 = sample(t3)                         // shadow/modulation, r4.w 权重源
r5 = sample(t4)                         // meta
w  = (r4.w <= 0) ? 0 : clamp(r4.w, 0, 0.375) * 2      // IL 37–40
t  = CC ? sat(w * g_ShadowStrength) : 0                 // IL 41,57–60（地形路径：mov_sat 后）
terrainLit := terrainLit + t * (terrainLit * g_ShadowColor − terrainLit)   // IL 61–62
```

然后才做 IL 63–64 的场景 alpha 混合。**也就是说：调制纹理的阴影权重不只作用于场景层，也作用于光照后的地形层；且地形路径的权重先被 `mov_sat` 饱和到 [0,1]，场景路径的权重（IL 43 `r2.w`）不饱和。** 场景路径还按奇偶二选一（IL 46），地形路径没有奇偶门控。

**对候选的影响**：R42 候选现在把阴影权重写成 `alpha=w` 的黑色只画进场景层（`r38ShadowDraw` → 场景缓冲），地形不受影响；按本条，引擎在地形层上也会乘同样的权重（CC 开时）。这是一条可从现有反汇编直接核对的公式差距，不是拟合参数。

### 3.3 新发现 2：奇偶在阴影 pass 与合成里是两处不同判据，净语义未证

- 阴影 pass：`odd && v1.w≠0 → discard`（不写调制表面）。
- 合成：`odd → 选「已阴影」色`（IL 46）。
- 两处对「odd」的处置方向相反：如果同一帧 meta 不变，一笔像素要么被阴影 pass 丢弃（调制表面为 0 → 合成里 w=0 无效果），要么被合成选中「已阴影」但权重为 0。要让二者同时有可见效果，meta 在两次使用之间必须变化（双缓冲/逐帧翻奇偶）或者 `v1.w` 另有含义。**规范 COL-05 只写了合成一侧，没有把阴影 pass 的丢弃与合并起来解释。** 本轮不猜结论：列为 UNPROVEN，必须运行期取一帧的 meta + modulation + scene RGB 三张表对照。
- 另：调制表面由谁写、写什么（`SpriteShadows_ps` 输出 s 到哪个格式/混合）也未证。

### 3.4 下一步

- 运行期：抓一帧的 `+0x6a0`（A8）与 `+0x6a8`（BGRA8）原图（连同一帧 `+0x698`），检查 meta.a 的取值分布是否落在 `k/32` 附近、奇偶是否随像素交错、mod.w 是否在 0–0.375 一带。
- 静态：追 `+0x6a8` 的写端（pass 0/3 的 RT 绑定与 blend/写掩码）和 `0x1029561dc` 顶点构造里 meta 顶点属性的初值。

## 4. Q-C 选项与预设 → 常量

### 4.1 已证

1. **选项名表**（新）：`0x1049c7300` 起 16 字节/行：`[0..7]` 名字指针、`[8..11]` 整数选项号、`[12..15]` 0。逐行读回（示例）：AntiAlias id 8、Fog 10、Bloom 11、EdgeBlur 15、FogBorder 17、FogIntensity 30、BloomIntensity 32、EdgeBlurIntensity 33、FogBorderIntensity 34、ColorCorrection 35、ColorCorrectionIntensity 36、DistanceFog 37、DistanceFogIntensity 38、Vignette 39、VignetteIntensity 40、Unsharp 41、UnsharpIntensity 42、GammaIntensity 43、GameResolutionScale 7。
2. **扫描全二进制 54 个 `AO_*` 名：没有 `AO_Brightness`、没有 `AO_ColorMod`、没有 `AO_Shadow*` 选项**。也就是说亮度、对比度、饱和度等来自颜色预设（`colorcorrection.json` → `gPostSaturation/Contrast/Brightness/TintFactor/TintColor`，帧函数从预设对象 `+0x30..+0x44` 写），不是用户选项；阴影强度/颜色来自预设（`+0xa8`/`+0xac`；`+0x78` 是 `bloom_terrain_correction`、`+0x7c` 是 `terrain_tint_color`）。预设对象字段到常量的对应已核对 6 个（见 `evidence.json` C3）。
3. **Gamma 完整算式（新）**：`0x102903814` 在 `0x102903968` 用浮点读选项 43（`0x1028ed474`），`0x102903974` 存 `1.0 / value` 到 `[x20,#0x140]`。而 `0x1028ed474` 对选项 `0x2b`（43）的取值：
   `s1 = raw/100.0; s0 = powf(2.5, s1); if s0>2.5 → 2.5; if s0<0.4 → 0.4; return s0`（`0x1028ed50c` 100.0、`0x1028ed514` fdiv、`0x1028ed518/0x1028ed51c` 2.5、`0x1028ed520 bl 0x102a4fe8c`、`0x1028ed524–0x1028ed53c` 夹到 `0x3ecccd..`=0.4 与 2.5）。
   - 故 `g_OptionGammaIntensity = 1 / clamp(powf(2.5, raw/100), 0.4, 2.5)`。`raw=0`（参考机）→ `powf(2.5,0)=1` → 指数恰为 1（恒等）。**候选取 1.0 恒等对参考机是正确的**；界面 1.00 与 raw 0 的对应与 COL-17 一致。
   - `0x102a4fe8c` 经结构识别为 powf（y==0 → 1.0、x==1 → 1.0、以 `0x104619fa8`/`0x104619d40` 两表做 2^fraction 与 exp 的展开）；由 14 个调用点共用，非符号名，置信度高。
4. **ColorCorrectionIntensity 不参与合成**：合成程序对 `cb0[1]` 只读 `.w`（CC 开关 IL 566/13）、`.x`（Bloom 开关 IL 13）、`.y`（BloomIntensity IL 17）；`.z`（`g_OptionColorCorrectionIntensity`，偏移 24，选项 36 ÷200）在着色器文本里无任何读。即五步链不受颜色校正强度缩放。候选已如此，正确。
5. **地形预修正的实际算式（COL-01 有两处输入此前未写数值）**：IL 12–19：`c = t0.rgb; if (CC) c *= g_TerrainTintColor; if (Bloom≠0) c *= 1 − (1 − g_BloomTerrainCorrection)·g_OptionBloomIntensity`。参考机 `AO_Bloom=0`，且 Default 的 `terrain_tint_color=[1,1,1]`，两项都是恒等 → 候选取恒等对参考机成立；对开 Bloom 的用户则不是恒等（Default 下 0.95 倍）。
6. **参考机常量换算值**（据 COL-19 与 crash report）：CC=1、CCIntensity=0.5（未用）、Bloom=0、Fog=0、FogIntensity=2.55、FogBorderIntensity=1.0、Vignette=0、VignetteIntensity=1.0、Gamma=1.0、AntiAlias=1、EdgeBlur=0、Unsharp=0、DistanceFog=0。列表在 `evidence.json` C5。
7. **默认预设**：`colorcorrection.json`（sha256 见 evidence）19 套；Default 各项与 SPEC COL-16 一致（本轮重读核对）。`gPostGamma` 由帧函数读取（+0x30）但合成程序不读它做指数（IL 578 用 `cb0[4].x` = `g_OptionGammaIntensity`）——与 COL-U-02 的提醒一致。

### 4.2 未证与下一步

- **出厂默认值**：选项表行只有名字+编号+0，无默认值列；`0x1028ebf54`/`0x1028ed474` 的路径是「表里查 → 没找到返回 0」类逻辑，默认值应在注册/构造处。本轮未继续追。参考机快照（crash report L114–161）不是出厂默认，只能作为「参考帧对应常量」。
- **用户当前值文件**：Mac 的用户选项在 `~/Library/Application Support/Feral Interactive/Age Of Empires II/VFS/User/Games/Age of Empires 2 DE/76561198866294449/profile/AdditionalOptions.aop`（2078 字节），非明文（压缩/加密），本轮未解码。同文件在 Steam userdata `906028721/813780/remote/` 下也有一份。
- **预设选择（COL-U-07）**：本轮未追 `colorCorrectionType` 的来源；不动。
- 下一步：在二进制里找选项注册/默认值写入（`AO_` 名字表的引用方，按名写默认值处）；或运行期在 `0x102903814` 下断点/读对象 `+0x124..+0x154` 的实值。

## 5. 给 r42-compose 下一轮可直接用的结论

1. **场景 alpha 语义（必须改认知）**：引擎场景 alpha 是「0.5 硬切后 × 顶点透明度系数 × 精灵光照系数」；不是 PNG 抗锯齿边缘。候选的 `s.a*(s.rgb−c)` 公式位置正确，但输入 `s.a` 若取 2D canvas 的 PNG alpha，语义不同。在 blend state 未取到之前，不应把 2D 精灵画到透明画布的直通 alpha 当成引擎 t2。
2. **阴影**：现有候选只把权重写到场景层；按 IL 25–62，**光照后的地形同样要乘** `t = CC ? sat(w·ShadowStrength) : 0` 的 `lerp(terrain, terrain·ShadowColor, t)`，且**地形路径不按奇偶门控**、权重先饱和；场景路径按奇偶、不饱和。奇偶净语义（pass 丢弃 vs 合成选中）与 meta 写端未证，不要用「固定奇数=暗」类猜测实现。
3. **Gamma**：对参考机（raw=0）指数 =1，候选正确；若要支持界面其它值，映射为 `1/clamp(powf(2.5, raw/100), 0.4, 2.5)`。
4. **ColorCorrectionIntensity 不缩放五步链**，候选无需乘它。
5. **地形预修正**：参考机（Bloom=0、Default tint=1）恒等；开 Bloom 时地形色乘 `1−(1−0.95)·AO_BloomIntensity`（Default 预设）。
6. **没有 AO_Brightness / AO_ColorMod 选项**：若台账/前轮曾把它们列为来源映射项，应改为「亮度/对比度/饱和度来自预设 JSON」；`AO_Bloom=0` 在参考机上使 Bloom 相关常量无贡献，但 `g_OptionAntiAlias=1` 在参考机上有效（其常量由 antialias 段写入，非本候选合成程序，属 COL-12）。

## 6. 局限

- 未运行游戏、未开图形调试器；blend 状态、meta 写入端、出厂默认值的结论只能来自静态文本。本轮未给出这些，如实标 UNPROVEN。
- `0x102a4fe8c` 判为 powf 属结构识别，无符号名；算式结论基于调用约定（s0=base, s1=exp）与返回值写入路径。
- 证据文件的原始字节可由 `scripts/disasm.py <hexVA> <nbytes>` 独立复核。

## 7. 产物

- `results/evidence.json`（19 KB）：全部条目（含 VA、偏移、字节、引文）。
- `scripts/disasm.py`、`scripts/collect_evidence.py`。
- 本报告、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`。
