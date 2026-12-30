# R39 证据纠偏：颜色后处理对精灵的作用范围（COL-09 / COL-21 改判）

> 日期：2026-12-27（CST）· 轨道：`r39-color-scope`（父：`lead`，树 `tree-6ea798a7a5b603dd`）· 性质：只读证据复核，不改交付代码（`playback/game-ui/public/` 未改动）。
> 起因：R38 逻辑一致性审计世界轨把 COL-09 / COL-21 记为硬冲突，要求「默认 applyPost 把含精灵的整幅世界画布一起套五步后处理链，而规范规定颜色校正只作用于统一合成程序，界面与单位/精灵不经过后处理」。
> 结论：**该冲突不成立。** 规范自己已写明后处理在合成程序内、位于「场景色（精灵）混合」之后；再以逐指令证据补齐「世界绘制期间渲染目标就是 Scene RGB Surface」这条链路，精灵像素确实经过五步后处理。原审计所依据的「87 个着色器常量名扫描」只能说明精灵程序不读后处理常量，不能推出精灵像素不过后处理；扫描本身还漏了大小写两种拼写。因此当前默认把地形+精灵+阴影的整幅世界画布一起过五步、之后才画血条/小地图/DOM 界面，在像素作用范围上与引擎一致，**不需要改默认行为，也不要把精灵移出后处理**。

---

## 1. 规范原文（`work/p1-spec/p1-color/SPEC-FINAL.md`）

### COL-01（第 37 行起，§6）

- 陈述：原版世界画面最后经过一个全屏合成程序。它读地形颜色、地形属性、场景颜色、调制与元数据五张纹理，按固定次序做：地形预修正 → 光照 → 场景色混合（含阴影）→ 距离雾 → 视野雾与边界 → 晕影 → 五步后处理 → 伽马 → 截断输出。
- 机制（程序行号）：
  1. `:12–19` 地形色预修正。
  2. `:20` 采地形属性；`:24–26` 采场景色、调制、元数据（采样坐标由 `:21–23` 换算）。
  3. `:47–56` 光照；`:57–64` 阴影与场景色混合；`:65–71` 距离雾；`:72–550` 视野雾/边界块；`:551–565` 晕影；`:566–576` 后处理；`:577–580` 伽马；`:581` 输出透明度。
  4. 纹理与常量绑定：t0 地形色、t1 地形属性、t2 场景色、t3 调制、t4 元数据；s1 双线性用于 t0–t3，s0 点采样用于 t4（`evidence/disasm/CombineTerrainSpriteSMP_ps.refl.txt`）。

要点：**同一个着色程序、同一段代码顺序**：先采 t2 场景色，再按场景 α 混入地形色，最后才在 `:566–576` 做五步后处理。后处理不是另一个「只作用于地形」的 pass。

### COL-06（第 84 行起，§3）

- 陈述：光照后的地形色与阴影后的场景色按场景色自己的透明分量混合，得到进入雾与后处理之前的颜色。
- 机制：`:63–64` `r0 = r0 + 场景α × (r1.yzw − r0)`，其中 `r0` 是 COL-02 的地形色、`r1.yzw` 是 COL-05 的场景色。场景透明度还决定 `:47–53` 的通道选择分支（`r3.w > 0` 时取顶点的另一组属性）。
- 与当前实现的关系：未实现（网页的地形与单位是分层叠加，不是一次合成）。
- 备注：这一步之后才进入距离雾与视野雾，说明雾与边界同样作用在合成后的颜色上。

要点：「场景色」就是单位、建筑等精灵写入的 Scene RGB Surface（COL-01 的 t2）；COL-06 明说混合结果是「进入雾与后处理**之前**的颜色」，即下一段五步作用于混合后的整帧。

### COL-09（第 115 行起，§4）与 COL-21（第 277 行起，§9）

COL-09 原文：

- 陈述：在全量 87 个着色器文件里，`gPostSaturation`、`gPostContrast`、`gPostBrightness`、`gPostTintFactor`、`g_OptionGammaIntensity`、`g_VignetteIntensity`、`g_VignetteColor`、`g_TerrainTintColor`、`g_BloomTerrainCorrection`、三个 `vLightColor*`、`g_OptionColorCorrection` 只出现在合成程序一对文件（`CombineTerrainSpriteSMP_ps.so` 与它的顶点程序）里。
- 机制：对这 87 个 `.so` 做字符串扫描。
- 适用范围：世界合成结果。界面、血条、文字、鼠标图标各自有自己的着色程序，不读这些常量。
- 备注：**「这只说明这些程序不读，不能排除界面在别处被单独处理；本册未读界面着色程序。」**

COL-21 原文：

- 陈述：颜色校正总开关与五步后处理常量只被世界合成这一对程序读取；界面各程序、精灵程序、粒子程序都不读这些常量，因此界面不使用颜色校正。小地图属于界面程序，同样不经合成。
- 机制：对安装目录 87 个着色器 `.so` 扫描这些常量名的字符串可见，命中只在 `CombineTerrainSpriteSMP_ps` 与其顶点程序（E-15）。帧顺序上，颜色合成在世界绘制之后、抗锯齿之前，界面尾段在其后（E-12 §3）。
- 与当前实现的关系：冲突。网页把色调预设套在包含全部图层在内的整张画布上，再画血条与文字，作用范围与引擎相反。
- 未解：界面程序是否各自有独立的亮度/伽马处理（例如随透明度淡入），本轮未读界面着色程序的常量表。小地图的具体着色程序本轮未逐一核对其常量表，只据「全部界面程序都不读合成常量」这一扫描结果推断它同样不受颜色校正影响。

要点：COL-09 的「适用范围：世界合成结果」和备注本身限定了该条只是「谁读这些常量」；「界面与单位不经过后处理」是标题与 COL-21 陈述里从「不读」跨到「像素不过」的推论，与同一册 COL-01/COL-06 的机制冲突。另外这两条引用的「与当前实现的关系：冲突」写的是「把色调预设套在包含全部图层在内的整张画布上」——那描述的是 R38 当时代码里的拟合色调（`GRADE_PRESETS`，COL-23 已定为实验开关、默认关），不是默认的五步颜色校正链（该链是在 R33 之后才接入 `applyPost` 的，规范该条未随 2026-12-27 的实现更新）。

---

## 2. 引擎证据链：精灵写入 Scene RGB Surface，再被合成程序当作场景色采样

### 2.1 世界绘制期间渲染目标就是 Scene RGB Surface

`work/p1-spec/p1-engine/evidence/disasm-0x10290c5c0.txt`（帧函数 `0x10290c5c0`）：

| 行号 | 地址 | 指令 | 含义 |
|---|---|---|---|
| 54 | `10290c694` | `ldr x1, [x20, #0x698]` | 取全局渲染单例的 `+0x698` |
| 56 | `10290c69c` | `bl #0x1034372c0` | 设渲染目标（改为 `+0x698`） |
| 58 | `10290c6a4` | `bl #0x102957910` | 调世界入口：地形、精灵、粒子等全部世界绘制 |
| 67 | `10290c6c8` | `ldr x1, [x20, #0x6b0]` | 取 `+0x6b0` |
| 69 | `10290c6d0` | `bl #0x1034372c0` | 再设渲染目标（改为 `+0x6b0`）→ 随后合成绘制 |

同一函数 `10290c724/734`、`10290c744/754`、`10290c764/774` 把 `[x20+0x698]`、`[x20+0x6a0]`、`[x20+0x6a8]` 依次绑为 `g_SceneRGBTexture`（串地址 `0x10417c000+0x2b6`）、`g_ModulationTexture`（`+0x2c8`）、`g_MetaTexture`（`+0x2dc`）。

### 2.2 三个偏移就是哪张表面

`work/p1-spec/p1-color/evidence/surface-create-0x10290ad10.txt` 与 `SPEC-FINAL.md` COL-18 表（第 213–222 行）：

| 地址 | 指令/名称 | 表面 |
|---|---|---|
| `10290ae20` + `10290ae2c` | `add x1,#0x1b1` → `str x20,[x19,#0x698]` | Scene RGB Surface，屏幕尺寸，B8G8R8A8_UNORM（87） |
| `10290ae60` + `10290ae6c` | `add x1,#0x1c3` → `str x20,[x19,#0x6a0]` | Shadow Surface（A8，65） |
| `10290ad40` + `10290ad4c` | `add x1,#0x13e` → `str x20,[x19,#0x6b0]` | Scene Surface（合成/抗锯齿用） |

即：帧函数先设 RT = `+0x698`（Scene RGB），再调世界入口；世界入口把 `+0x698` 交给精灵渲染器（`work/p1-spec/p1-sprites/SPEC.md` SP-28 第 333–334 行；`evidence/round2/sprite-uniform-sites-0x102957e94.txt` 第 446–461 行：`0x102957940 str x8,[x0,#0x1f8]`、`0x102957944 ldr q0,[x20,#0x6a0]; 0x102957948 str q0,[x0,#0x200]`），精灵常量从 `[x24+0x1f8]` 读取（同文件第 338、341 行：`ldr s1,[x24,#0x1f8]`、`ldr s0,[x24,#0x200]`）；随后帧函数再设 RT = `+0x6b0`（Scene Surface）做合成，合成着色器把 `+0x698` 当 t2 采样（COL-01 第 2 点、`CombineTerrainSpriteSMP_ps.asm` 第 37 行 `24: sample r3.xyzw, r1.yzyy, t2.xyzw, s1`）。

### 2.3 合成程序里五步位于场景混合之后

`work/p1-spec/p1-color/evidence/asm/CombineTerrainSpriteSMP_ps.asm`：

- 第 37 行 `24: sample r3, r1.yzyy, t2.xyzw, s1`（场景色 = 精灵写入的 Scene RGB）；
- 第 76–77 行 `63: add r1.xyz,-r0.xyzx,r1.yzwy`、`64: mad r0.xyz,r3.wwww,r1.xyzx,r0.xyzx`（按场景 α 混合，COL-06）；
- 第 579–589 行 `566–576`：`ne r0.w, cb0[1].w, 0` / 饱和度 / 对比度 / 亮度 / 色调 / `576: movc r0.xyz,r0.wwww,r1.xyzx,r0.xyzx`（五步作用于 `r0`——已含场景色）；
- 第 590–593 行 `577–580`：伽马与 `min` 截断；第 594 行 `581: mov o0.w, r2.y`。

结论：精灵像素在合成时已经成为 `r0`，五步后处理对其执行，与地形同一条路径。COL-21「精灵不经过它」与引擎不符。

---

## 3. 反证：原审计的「常量名扫描」不完备且推不出「像素不过后处理」

### 3.1 精灵着色器确实有自己的「地形色调/颜色校正」常量（小写拼写）

`work/p1-spec/p1-color/evidence/disasm/SpritesSLD_ps.refl.txt` 第 12–13 行：

```
g_terrainTintColor      off=452  size=12
g_optionColorCorrection off=464  size=4
```

`Sprites_ps.refl.txt` 第 10–11 行同样存在（off=164 / 176）。

字节码里它们被真正使用（`SpritesSLD_ps.asm` 第 201–205 行，指令号 183–187）：

```
183: lt r0.w, 0.0, cb0[29].x        ; g_optionColorCorrection（464 = 29×16+0 → x）
184: ne r2.x, v6.w, 0.0
185: and r0.w, r0.w, r2.x
186: mul r2.xyz, r1.xyzx, cb0[28].yzwy ; g_terrainTintColor（452 = 28×16+4 → yzw）
187: movc r1.xyz, r0.wwww, r2.xyzx, r1.xyzx
```

`Sprites_ps.asm` 也有同一段（第 191–197 行，指令号 173–177：`173: lt r0.w,0.0,cb0[11].x`、`176: mul r2.xyz,r1.xyzx,cb0[10].yzwy`、`177: movc o0.xyz,r0.wwww,r2.xyzx,r1.xyzx`；其反射表见 `Sprites_ps.refl.txt` 第 10–11 行）。两个顶点程序只在字符串扫描里命中（`evidence/shader-constant-scan.json`），本轨未拆其反射表。这说明：精灵程序有**自己的、在精灵着色阶段执行的**地形色调与颜色校正开关（COL-03 精灵自光照之外的另一处），与合成程序里的五步 `gPost*` 是两套东西。原审计对 `gPost*` 做「大小写敏感的全量字符串扫描」得到「只命中合成程序」，推不出「精灵像素不经过合成后的五步」；且该扫描名单漏了 `g_terrainTintColor` / `g_optionColorCorrection` 两个在精灵程序里真实存在的小写拼写，可见「只命中合成程序」的名单本身不完备。

### 3.2 扫描结果本身（复现记录）

本轨用 `scripts/scan-shader-constants.py` 对本机 D3D11 着色器缓存（`work/p1-spec/p1-tools/cache/win-shaders-d3d11/`，89 个 `.so`）按精确字节扫描，结果存 `evidence/shader-constant-scan.json`：

- `gPostSaturation/Contrast/Brightness/TintFactor/TintColor`、`g_OptionGammaIntensity`、`g_VignetteIntensity/Color`、`g_BloomTerrainCorrection`、`g_OptionColorCorrection`、`g_TerrainTintColor`（大写 T）→ 只命中 `CombineTerrainSpriteSMP_ps.so` 与 `_vs.so`；
- `g_terrainTintColor`、`g_optionColorCorrection`（小写）→ 命中 `SpritesSLD_ps.so`、`SpritesSLD_vs.so`、`Sprites_ps.so`、`Sprites_vs.so`；
- `vLightColor*` → 只命中合成程序。

即原审计数字可复现，但其推论被 §2 的 RT 链路与 §3.1 的反射表反证。

---

## 4. 对当前实现的逐项判定

| 项 | 引擎（COL-01/06 + 本报告 §2） | 当前 `public/app.js`（哈希 `b666a33d…`，未改） | 判定 |
|---|---|---|---|
| 五步后处理作用对象 | 合成程序输出 = 地形+场景色混合后的整帧世界，雾/晕影之后 | `app.js:2031–2036`：`R33_LIGHT_ON && window.R33_LIGHT.applyPost` 对 `ctx`（已画完地形+精灵+阴影的世界画布）执行 `colorlight.js:468` 的 `applyPost` | **一致（作用范围）** |
| 精灵位置 | 场景色在 `:63–64` 混入，位于 `:566–576` 之前 | 精灵在 `app.js` 世界绘制段画到同一 `ctx`，`applyPost` 在其后 | 一致 |
| 血条 / 小地图 / DOM 界面 | 界面尾段在合成之后、不读合成常量 | `app.js:2049` `drawHpBars`、`2054` `drawMinimap` 在 `applyPost` 之后；DOM HUD 不在画布 | 一致 |
| 统一合成结构（单一着色器、五张纹理、双线性/点采样） | COL-01/TER-01 完整实现 | Canvas 2D 分层绘制 + 一次后处理上传整幅画布 | **仍有差距**：属结构项，见 §5，不是「作用范围」错误 |
| 雾、晕影、泛光、抗锯齿段 | COL-10/11、ENG-06/07 | 未实现（各自独立条目） | 属其他规范项 |

**判定：COL-09 / COL-21 的「硬冲突」应撤销（改判为「作用范围一致；结构差距另记」）。当前默认行为正确，不应把精灵移出 `applyPost`，不应改为「只处理地形层再叠精灵」。** 那样做会让精灵像素躲过五步，与 COL-01/COL-06 和 DM 帧函数的 RT 链路相悖。

---

## 5. 剩余结构差距（不在本轨改动范围，如实登记）

1. **统一合成缺失（COL-01/TER-01）**：引擎是在一个合成着色器里按「地形预修正 → 光照 → 场景混合 → 雾 → 晕影 → 五步 → 伽马」一次输出；网页仍是 Canvas 2D 逐层叠加（地形、精灵、HP 条、小地图）后再整幅 `applyPost`。像素作用范围相同，但阶段次序（雾/晕影位置、精灵自身光照 COL-03、逐纹理采样方式）尚未对齐。这一差距在 R38 审计与 p1-engine ENG-10 已登记，应归入「统一合成结构」条目继续跟进，不靠本次「颜色范围」补丁解决。
2. **精灵自己的 `g_optionColorCorrection` / `g_terrainTintColor`（§3.1）**：这是精灵着色阶段独立的一套开关和色调乘，网页目前只实现了 `r34SpriteLight`（COL-03 系数），未实现这一对。属精灵着色条目。
3. **界面程序的独立处理**：COL-09/COL-21 原文已注明未读界面着色程序常量表，本轨未新增结论；当前「界面不经过颜色校正」仍按该扫描与帧顺序成立，但界面内部是否有独立处理仍属未解。
4. **本轨未运行原版游戏**：以上均为静态证据（规范原文、着色器字节码、可执行文件反汇编、着色器反射表）+ 网页默认抓帧回归，未做原版动态对照。

## 6. 复核入口

- 帧函数反汇编：`work/p1-spec/p1-engine/evidence/disasm-0x10290c5c0.txt` 第 52–69 行、第 62–90 行（绑定常量名）。
- 表面创建：`work/p1-spec/p1-color/evidence/surface-create-0x10290ad10.txt` 第 69/72 行（+0x698）、第 85/88 行（+0x6a0）。
- 合成字节码：`work/p1-spec/p1-color/evidence/asm/CombineTerrainSpriteSMP_ps.asm` 第 37、76–77、579–594 行。
- 精灵反射表与字节码：`work/p1-spec/p1-color/evidence/disasm/SpritesSLD_ps.refl.txt` 第 12–13 行；`asm/SpritesSLD_ps.asm` 第 201–205 行。
- 重新扫描：`python3 work/r39/color-scope/scripts/scan-shader-constants.py`（输出同 `evidence/shader-constant-scan.json`）。
- 网页默认抓帧回归：`work/r39/color-scope/results/capture-base-cand.json`、`compare-summary.json`、`REPORT.md`。
