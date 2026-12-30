# 槽名对齐与旧精灵/特效规范复核 · 证据（r52-spec-fx/fx-align）

日期：2026-12-29（CST）。只读静态分析（macOS arm64 原版可执行文件、`resources/_common/shaders/d3d11/` 字节码、`spec-inventory/data/shader-reflection.tsv`、旧 p1 分册）。未启动游戏/Capture Age，未改 `SPEC-WORLD-PASS.md`，未改 public，未删文件。
完成度：**§1 槽名对齐已逐指令闭合**；**§2.1/2.2 引擎类旧条目复核完成（地址全成立）**；**§2.3 U 项**部分闭合（U-03、R3-U-02 闭合）；**§3（SP-01..11、FX-03..06 数据/寻址）未做**，列 §5。

## 1. 名字句柄 → 着色器变量（槽名对齐）

### 1.1 构造者、程序对象、名字句柄表

- **精灵渲染器上下文 `ctx` 的构造** `0x102955558`：`mov w0,#0x2a0; bl 0x103dc2cbc`（alloc 0x2a0 字节）→ 写 vtable `0x1049cb000+0xb20+0x10` → 把 `ctx+0x18` 处的 0x211 字节区先做清零/初始化（`0x103dc3328`）→ `[0x105696010] = ctx+0x18` → **调用 `0x10295560c(ctx)` 做名字注册**（`0x1029555e0`）。无直接 `bl` 调用者（全程序扫描为 0，应为函数指针/vtable 调用，未追到调用点）。
- **`0x10295560c`** 是名字注册函数（x19=ctx）。它做三件事：
  1. 分配 0x200000 字节的两块顶点缓冲（`ctx+0x178..0x1a0`）；
  2. 用 `0x103443cc4` 建两个采样器对象 `ctx+0x268`（名 `SpriteVB` 同址? 实为 `0x10417e055`="SpriteVB"、`0x10417e05e`="SpriteModVB"）与 `ctx+0x270`；
  3. 调用 **`0x1034387e4(obj, name, name2, x3, x4)`** 建 3 个程序对象，并存：
     - `0x102955884(..., "Sprites_Default" @0x10417e073, ...)` → **`ctx+0x10`**
     - `0x1029558cc(..., "SpritesSLD_Default" @0x10417e083, ...)` → **`ctx+0x18`**
     - `0x102955914(..., "SpriteShadows_Default" @0x10417e0a1, ...)` → **`ctx+0x20`**
  4. 对每个程序对象用 **`0x10343a20c(program, name_cstr)`** 查名字句柄并存到 `ctx+槽`。
- **`0x10343a20c(prog, name)`** 的名字句柄查找（本轮反汇编）：遍历 `prog+0x1a8..prog+0x1b0` 的 0x38 步长项（项数除以 0x38 的魔数乘法），逐项 `strcmp`（`0x103dc4be8`），返回项指针或 0。句柄对象 `+0x20`=该程序常量池里的槽偏移（字节），`+0x24`=长度，`+0x30` 等为其它字段。**因此句柄与「程序」绑定：同名变量对不同程序是两个不同句柄、不同槽偏移；若程序里没有该名字则返回 0，后续写入函数 `cbz x1` 静默跳过。**
- 名字常量在 `.rodata` 0x10417c000–0x10417e300；adrp/add 引用地址如下（可 `xref.py refs(va)` 复核）：
  `g_HDNPaletteTexture` 0x10417e0c5、`g_metaTexture` 0x10417c9ca、`g_terrainAttrSurface` 0x10417e0d9、`g_viewSizes` 0x10417c9b2、`g_passID` 0x10417e0ee、`g_terrainTintColor` 0x10417e0f7、`g_optionColorCorrection` 0x10417e10a、`g_timeMillis` 0x10417e122、`g_tintPulseFreq` 0x10417e12f、`g_spriteTintColors` 0x10417e13f、`gTeamLuminance` 0x10417e152、`gTeamColorMode` 0x10417e161、`g_spriteTeamColors` 0x10417e170、`g_spriteOutlineColors` 0x10417e183、`g_diffuseAtlases` 0x10417e199、`g_damageAtlases` 0x10417e1aa、`g_shadowAtlases` 0x10417e1ba、`g_teamAtlases` 0x10417e1ca。

### 1.2 注册结果：ctx 槽 → (程序, 变量名)

注册点 `0x102955924..0x102955b8c`，每次 `ldr x0,[x19,#0x10/0x18/0x20]`（取程序）→ `adrp/add x1, 名字` → `bl 0x10343a20c` → `str x0,[x19,#槽]`。下表**每个变量名在两个程序块各有一个槽（相差 8 字节）**：

| ctx 槽（HDN 块 / SLD 块） | 变量名 | HDN 程序(Sprites) 槽 | SLD 程序(SpritesSLD) 槽 | 说明 |
|---|---|---|---|---|
| 0x28 / 0x30 | `g_HDNPaletteTexture` | 有（HDN t10） | 查不到→0（SLD 反射表无此 SRV） | 调色板纹理 |
| 0x40 / 0x48 | `g_metaTexture` | 有（HDN t9） | 有（SLD t14） | 元数据纹理 |
| 0x50 | `g_metaTexture` | — | — | **SpriteShadows 程序（ctx+0x20）的 g_metaTexture（t8）** |
| 0x58 / 0x60 | `g_terrainAttrSurface` | 有（t11） | 有（t15） | 地形属性表面 |
| 0x68 / 0x70 | `g_viewSizes` | 有 | 有 | 视口尺寸 |
| 0x78 / 0x80 | `g_passID` | 有 | 有 | 遍号 |
| 0x88 / 0x90 | `g_terrainTintColor` | 有 | 有 | 地形色调 |
| 0x98 / 0xa0 | `g_optionColorCorrection` | 有 | 有 | 颜色校正开关 |
| 0xa8 / 0xb0 | `g_timeMillis` | 有（cb0[11].y） | 有（cb0[29].y） | 毫秒时钟 |
| 0xb8 / 0xc0 | `g_tintPulseFreq` | 有（cb0[11].z） | 有（cb0[29].z） | 0.0025 |
| 0xc8 / 0xd0 | `g_spriteTintColors` | 有 | 有 | 16 色 tint 表 |
| 0xe0 | `g_spriteTeamColors` | — | 仅 SLD | 队伍色 9×float4（HDN 无此表） |
| 0xf0 | `g_spriteOutlineColors` | — | 仅 SLD | 描边色 9×float4 |
| 0x100 | `gTeamLuminance` | — | 仅 SLD（`ctx+0x100`） | 源 renderer+0x178 |
| 0x110 | `gTeamColorMode` | — | 仅 SLD（`ctx+0x110`） | 源 renderer+0x17c（字节→0/1） |
| 0x118 / 0x120 | `g_diffuseAtlases` | 有（t0） | 有（t0） | 主图图集数组 |
| 0x130 / 0x138 | `g_damageAtlases` | 有（t5） | 有（t5） | 受损图集数组 |
| 0x158 | `g_shadowAtlases` | — | — | **SpriteShadows 程序（ctx+0x20）的 g_shadowAtlases（t0）** |
| 0x168 | `g_teamAtlases` | — | 仅 SLD（t9） | 队伍色图集 |

无成员写入的槽：`ctx+0x30`（SLD 的 g_HDNPaletteTexture 查不到=0）、`ctx+0xf8/0x108/0xd8/0xe8`（HDN 块没有 team 系列变量 → 写 0）。`ctx+0x148/0x150` 从未由本派发器写入（见 §1.3）。

### 1.3 派发器 `h` 的语义（用注册表验证）与逐槽对齐

`h = ctx + 8·w27`，`w27 = (group != 0x10)`（0x102957ed8/edc）。由上表可知：**h 不是「两组任意常量块」，而是「同一变量的 HDN 槽块（+0）与 SLD 槽块（+8）」**：`h+off` 在 group 0x10 时取 HDN 程序（ctx+0x10）的槽，group 0/8 时取 SLD 程序（ctx+0x18）的槽。验证：`h+0x68`→ctx+0x68/0x70；`h+0x78`→0x78/0x80；`h+0xc8`→0xc8/0xd0；`h+0x118`→0x118/0x120；`h+0x130`→0x130/0x138；`h+0xf8`→ctx+0xf8(0)/ctx+0x100；`h+0xd8`→ctx+0xd8(0)/ctx+0xe0 等全部一一对应。
`progIndex = (pass==3) ? 2 : w27`，`p = [ctx+0x10 + 8·progIndex]`（0x102957f08/1c/20）：

| 派发 | 程序 p | 句柄块 h | 说明 |
|---|---|---|---|
| pass≤2, group 0x10 | ctx+0x10（**Sprites / HDN**） | ctx+0（HDN 块） | `g_passID@160` → cb0[10]；`g_viewSizes@144` → cb0[9] |
| pass≤2, group 0 / 0x18 | ctx+0x18（**SpritesSLD / SLD**） | ctx+8（SLD 块） | `g_passID@448` → cb0[28]；`g_viewSizes@432` → cb0[27] |
| pass 3（group 0x10 / 0） | ctx+0x20（**SpriteShadows**） | ctx+0（group 0x10）/ ctx+8（group 0） | pass3 用 `mov w27,#2` 取 `ctx+0x148+16=ctx+0x158`（g_shadowAtlases）；用 `[ctx+0x50]`（shadow 的 g_metaTexture）；用 `[ctx+0x40+8·w27]` 的 meta 槽等（见行末注） |

**逐槽对齐表（槽偏移均为 `h+槽`；「反射偏移」为 `shader-reflection.tsv` 中该程序 $Globals 的字节偏移，=`cb0[N]`；size 为字节）**：

| 槽（h+） | 变量名 | 程序（阶段） | HDN 反射偏移/size | SLD 反射偏移/size | 含义 / 派发器写入（地址） |
|---|---|---|---|---|---|
| 0x68 | `g_viewSizes` | Sprites vs+ps / SpritesSLD vs+ps | 144 / 16 | 432 / 16 | 4×float：`0x102a49bf4(renderer+0x5d4,+0x5d8)` 打包后 `0x102a49c24/c2c` 取出两个 int→float（**= viewport W,H 两整数**，函数体为 `stp w1,w2,[x0]`、`ldr w0,[x0]`、`ldr w0,[x0,#4]`）；第 3 项 `renderer+0x16c`(float)；第 4 项 `[listObj+0x28]` ucvtf（列表对象构造默认 `0x800`，`0x102942f04: mov w8,#0x800; str w8,[x0,#0x28]`）。SLD_ps 只用 `.w` 作 `1/cb0[27].w` 描边邻域步长 → **g_viewSizes.w = 视口宽**（U-03 闭合） |
| 0x78 | `g_passID` | 同上 | 160 / 4 | 448 / 4 | `w2`=pass（整数，`0x10343b2f4` @0x102957fa8）；SLD_ps 用 `cb0[28].x` 分支：1=主着色、2=描边、0/3=采样主图并输出 `v6`；SLD_vs 用 `cb0[28].x==3` 选 `o6=v5:v4` |
| 0x88 | `g_terrainTintColor` | 同上 | 164 / 12（句柄长度 16，写满 4 float） | 452 / 12 | 来自 `0x102906f98(renderer+0x10)` 的 16 字节二元组（`0x102957fe4` 写 `g_terrainTintColor`）。SLD_ps 在 `cb0[29].x>0`（颜色校正开）且 `v6.w!=0` 时乘 `cb0[28].yzw` |
| 0x98 | `g_optionColorCorrection` | 同上 | 176 / 4 | 464 / 4 | 二元组 `x1` 的 bit32（`tst x1,#0x100000000`）为真→1.0，否则 0.0（`0x102957fbc..fd4`）。SLD_ps `cb0[29].x` |
| 0xa8 | `g_timeMillis` | 同上 | 180 / 4 | 468 / 4 | `float(0x102a32d84())`（ucvtf w0），`0x102957fec..ffc`。SLD_ps `cb0[29].y`（与 .z 相乘进 sincos，tint 脉冲） |
| 0xb8 | `g_tintPulseFreq` | 同上 | 184 / 4 | 472 / 4 | 常量 `0x3b23d70a`≈0.0025（`0x102958000..014`） |
| 0xc8 | `g_spriteTintColors` | 同上 | 16 / 128 | 16 / 128 | 8×float4；源 `0x10290a71c(renderer,0)`（全局 0x104d2fab8），`0x10343b460(...,8)`；SLD_ps `cb0[1+r0.w]`（按顶点 tint 索引选择，20 项？实际只有 8 项，索引 `v1.x`） |
| 0xd8 | `g_spriteTeamColors` | 仅 SLD | — | 144 / 144 | `renderer+0x180` 9×float4，前 8 项第 4 分量被就地改成亮度 `0.299r+0.587g+0.114b`（`0x10295806c..188`）；SLD_ps `cb0[9+r0.w]`（`r0.w=ftoi(v1.x)`，9 项索引）。HDN 块 h+0xd8=ctx+0xd8 未注册→写被跳过 |
| 0xe8 | `g_spriteOutlineColors` | 仅 SLD | — | 288 / 144 | `renderer+0x210` 9×float4（`0x1029581a0..1b0`）；SLD_ps pass2 `mov o0.xyz, cb0[18+r0.z]`（18*16=288） |
| 0xf8 | `gTeamLuminance` | 仅 SLD | — | 484 / 4 | `[renderer+0x178]`（float），`0x102958018..024`；SLD_ps `cb0[30].y` |
| 0x108 | `gTeamColorMode` | 仅 SLD | — | 488 / 4 | `[renderer+0x17c]` 字节≠0→1.0 否则 0.0（`0x102958028..03c`）；SLD_ps `cb0[30].z`（`lt 0.0, cb0[30].z`） |
| 0x28 | `g_HDNPaletteTexture` | 仅 HDN（SLD 查不到=0） | 反射表 SRV `@t10`（非 cb 变量） | — | `0x10343b214(p,[h+0x28], renderer+0x1cc0)`（`0x1029581d8`）：绑调色板表面到纹理槽；HDN_ps `sample t10` |
| 0x40 | `g_metaTexture` | HDN / SLD | SRV `@t9` | SRV `@t14` | 每次派发先 `0x10343b214(p,[h+0x40],0)` 解绑（0x1029581dc..1ec，x25=ctx+0x40，取 `ctx+0x40+8·w27`=h+0x40）。**pass0 随后清该槽（`0x10343af8c(p,[h+0x40],0)`，0x102958244..250），目标 ctx+0x208，不再绑**；**pass2 在清 terrainAttr 槽后把 `[h+0x40]` 绑到 ctx+0x208（`0x10343b2a8`，0x102958274..284）**；pass1 不绑 meta（绑 terrainAttr）。ctx+0x48 是同一变量在 SLD 程序里的句柄，w27=1 时 h+0x40=ctx+0x48 取到 |
| （0x48 无） | — | — | — | 派发器不读 `[h+0x48]`；`ctx+0x48` 是 SLD 的 g_metaTexture 句柄，它作为 `[h+0x40]` 在 w27=1（SLD 组）时被取到（`h=ctx+8`→h+0x40=ctx+0x48）。任务清单里的「h+0x48」应理解为「ctx+0x48（SLD 的 meta 槽）」 |
| 0x58 | `g_terrainAttrSurface` | HDN / SLD | SRV `@t11` | SRV `@t15` | pass1：`ldr x1,[x28,#0x58]` → `0x10343b2a8(p,handle,renderer+0x6c8)`（`0x1029581fc→280`），不清槽；pass2：`add x8,x21,x26; ldr x1,[x8,#0x58]` → `0x10343af8c(p,handle,0)` 清槽（`0x102958264..274`），随后绑 `[h+0x40]`(meta)→ctx+0x208。pass0 不碰 0x58 |
| 0x118 | `g_diffuseAtlases` | HDN / SLD | SRV `@t0` | SRV `@t0` | 第一绑：`0x10343b24c(p,[h+0x118],[obj+0x1d0])`，obj 依组取 ctx+0x1a8(0x10)/0x1c0(0)/0x1c8(8)（`0x1029582e4..314`） |
| 0x130 | `g_damageAtlases` | HDN / SLD | SRV `@t5` | SRV `@t5` | 第三绑：`mov w9,#0x130` → `ldr x1,[ctx+0x130 + 8·w27]`（=`h+0x130`）；obj ctx+0x1b8(0x10)/0x1e0(0)/0x1e8(8)（`0x102958340..3b0`） |
| 0x158（ctx 直取） | `g_shadowAtlases` | SpriteShadows | SRV `@t0` | — | pass3：`0x102958394: mov w27,#2; mov w9,#0x148; ... ldr x1,[ctx+0x148 + 2*8]` = ctx+0x158；obj ctx+0x1b0（组 0x10）/ctx+0x1d0（cap≠0）/ctx+0x1d8（cap==0） |
| 0x160（ctx 直取） | `g_teamAtlases` | SLD | — | SRV `@t9` | 第二绑：`ctx+0x160 + 8·w27`（group 0/8 时 w27=1 → ctx+0x168；group 0x10 跳过），对象 ctx+0x1f0（`0x102958318..33c`） |
| ctx+0x50（不经 h） | `g_metaTexture` | SpriteShadows（t8） | — | — | pass3：`ldr x1,[ctx+0x50]; 0x10343b2a8(p,handle,ctx+0x208)`（`0x10295821c..228`） |


**由反射表复核的读点（旧 SP「四遍」的常量依据）**：
- SLD_ps：`ieq r0.xy, cb0[28].xxxx, (0,3)` → `or` → 若真：按 `v5.z<0.99/1.99/…/4.99` 选 `t0..t4` 采样，`ge 0.5 ≥ r0.x` 二值化，`o0 = v6`（整条 `v6`）；`ieq cb0[28].x,1` → 主着色（读 `t14` meta、`cb0[9+r0.w]`=team、`cb0[30].y/y`=luminance、`cb0[28].yzw`=terrainTint 等）；`ieq cb0[28].x,2` → 描边（`div 1/cb0[27].w`、meta 奇偶、邻域采样、写 `o0.xyz = cb0[18+r0.z]`=outline、`o0.w=1`）；否则 `o0=0, discard`（`0x102958...` 见 `work/p1-spec/p1-sprites/evidence/shader/SpritesSLD_ps.asm` 行 28/61/224/243/363/366-375）。
- SLD_vs：`ieq r0.x, cb0[28].x, 3` → `o6 = (pass3 ? v5 : v4)`（第 29-30 行）；`o0 = (v0.x*cb0[0].x-1, v0.y*cb0[0].y+1, v7.z, 1)`。
- HDN_ps：`ieq cb0[10].x` 同四支；`cb0[9].w`=g_viewSizes.w；`cb0[11].x`=optionColorCorrection、`.y`=timeMillis、`.z`=tintPulseFreq；`cb0[1+r0.w]`=tint；`cb0[10].yzw`=terrainTint；无 team/outline 表（`cb0[10]`=g_passID 之后 164=terrainTint、176=optionColorCorrection…）。
- `SpriteShadows_ps`：`mad r0.xy, v2.xy, (0.5,-0.5),(0.5,0.5)` → 采 `t8` meta → `round(a*32)` 奇偶 → `discard_nz`；按 `v1.z<0.99..<7.99` 选 `t0..t7`；`mov o0.xyzw, r0.xxxx`（RGB=alpha=强度）；另有 `ne r0.y, 0, v1.w` → **保留还要求顶点 alpha 非 0**。

### 1.4 派发器读取表面（与着色器槽对照）

- 世界入口 `0x10295793c..948`：`[ctx+0x1f8] = renderer+0x698`；**`ldr q0,[renderer+0x6a0]; str q0,[ctx+0x200]`** → 16 字节写，**ctx+0x200 = renderer+0x6a0（Shadow Surface）、ctx+0x208 = renderer+0x6a8（Sprite depth/metadata buffer）**。所以 pass0 目标 = `ctx+0x208`（深度/元数据表面）、pass3 目标 = `ctx+0x200`（阴影表面）、pass1/2 目标 = `ctx+0x1f8`（SceneRGB）——与 SPEC §4 一致。
- 表面绑定小结：pass0 → ctx+0x208（先清 meta 槽，目标=元数据缓冲）；pass1 → ctx+0x1f8，绑 terrainAttrSurface→renderer+0x6c8；pass2 → ctx+0x1f8，清 terrainAttr 槽后绑 meta→ctx+0x208；pass3 → ctx+0x200，绑 shadow 程序的 meta(ctx+0x50)→ctx+0x208 与 g_shadowAtlases→obj+0x1d0。

### 1.5 程序对象 p 的来源（ctx+0x10/0x18/0x20）与粒子程序（对照）

- 见 §1.1：`ctx+0x10`=Sprites(HDN)、`ctx+0x18`=SpritesSLD、`ctx+0x20`=SpriteShadows，全部在 `0x10295560c` 用 `0x1034387e4` + 资源名 `*_Default` 构造。程序名与反射表 `Sprites` / `SpritesSLD` / `SpriteShadows` 对应（资源名带 `_Default` 后缀）。
- 粒子程序（不在世界派发器内，供对照）：`0x10292da48` 调 `0x1034387e4` 用 `0x10417d36a`=`Particles_Default` 建对象存 `[renderer+0x190]`，按名注册 `g_AtlasTexture`/`g_DepthTexture`/`g_mWorldViewProjection`/`g_smpUVoffset`/`g_DepthTransform`/`g_XYRes`/`g_Zoom` 到 `+0x198..+0x1c8`（`0x10292db08..84`）；`ember` 程序在 `0x10292f26830` 用 `0x1041d6e1b`=`ember` 构造（`0x102f26890`），`Aspect`（0x1041d6e4a）在 `0x102f2768c`/`0x102f27774` 按名查并 `0x10343b308` 写 float（`w/x` 整数比，`fdiv`）——即旧 FX-11 的 Aspect 常量写入点。

### 1.6 对 `SPEC-WORLD-PASS.md` 的补充（不改正文）

- §4「`h` 的两个常量/句柄块（ctx+0 或 ctx+8）」：本轮证为 **HDN/SLD 两个程序的同名槽块**，不是任意两块（§1.3 全表验证）。
- §4.3「`[h+0x68]` 4 个四字节：A、B…」：A/B 即 `renderer+0x5d4/+0x5d8` 两个**视口整数**（`g_viewSizes` 的 x/y），第 4 项是 `[listObj+0x28]`（列表对象构造默认 0x800、实际为这次 drawing 的 viewport 宽），SLD_ps 用 `1/w` 作描边邻域步长。
- §4.2 采样器：`ctx+0x268/0x270` 实为 `0x103443cc4` 构造的两采样器对象，不是程序对象；与 `ctx+0x10+8·progIndex` 无关。

## 2. 旧规范逐条复核（本机 v.s. 旧文）

口径：旧文 `work/p1-spec/p1-sprites/SPEC-FINAL.md`（SP-01..SP-36，缺 SP-14）与 `work/p1-spec/p1-fx/SPEC-FINAL.md`（FX-01..FX-23，部分编号为 CA 参考）。本机=同一可执行文件（地址基址 0x100000000）。**旧 FX 文档用文件偏移，VA=0x100000000+偏移**（THIRD.md 首行明确）。

### 2.1 精灵着色条目（本轮复证）

| 条目 | 本轮结论 | 依据 |
|---|---|---|
| SP-27（四支四遍） | **复证** | SLD_ps/SLD_vs/HDN_ps 的 `g_passID` 分支（§1.3 读点）；`g_passID` 句柄已对齐（HL SLD cb0[28]、HDN cb0[10]） |
| SP-17（主通道 pass1 公式） | **部分复证** | SLD_ps pass1 支：tint 表 `cb0[1+r0.w]`、team `cb0[9+r0.w]`、luminance `cb0[30].y`、terrainTint `cb0[28].yzw`、optionColorCorrection `cb0[29].x`、时间脉冲 `cb0[29].y*z` 的 sincos；公式逐指令未再核 |
| SP-18（描边 pass2 邻域） | **复证** | SLD_ps `div 1/cb0[27].w`（g_viewSizes.w）、meta `t14` 奇偶 `round(a*32)`、`t0..t4` 四邻域、写 `cb0[18+r0.z]` |
| SP-19（阴影输出 s,s,s,s） | **复证+补充** | `SpriteShadows_ps` `mov o0.xyzw, r0.xxxx`；discard 需 meta 奇偶 AND `v1.w!=0` |
| SP-20（HDN 不用队伍色） | **修正** | HDN 程序/槽齐全（`ctx+0x10`），且无 team/outline 表；「本机只有 SLD 走 SLD 路径」措辞不准（两套程序都注册在 ctx；运行期选择未追） |
| SP-21（alpha 硬切 0.5） | **复证** | SLD_ps pass0/3 `ge 0.5,r0.x`→pack→`discard_nz r0.x`（§1.3） |
| SP-28/29（每帧清 Shadow/metadata；元数据来自屏幕缓冲） | **未复核**（引 p1-color 旧文；本机字符串 "Shadow Surface"/"Sprite depth/metadata buffer"/"Scene RGB Surface" 在 0x10417c1b1..1d2 仍可读） |
| SP-30（每精灵层调派发器；常数 0.0025） | **复证（常量）** | `g_tintPulseFreq` 句柄→0x3b23d70a 写点 `0x102958000..014`；构造→注册链见 §1.1 |
| SP-31（阴影最终合成在 CombineTerrainSpriteSMP） | **未复核**（旧文 p1-color） |
| SP-34（全局绘制对象 0x1d68，槽 0x105695000+0xe20） | **补充发现** | 0x105695e20 是 renderer（派发器 x1）；**另有独立对象 `ctx`（0x2a0 字节，由 `0x102955558` 分配，全局 `0x105696010` 指向）** = 精灵渲染器句柄/程序容器（含 ctx+0x10/18/20 程序对象与句柄）。旧文「绘制描述对象=全局对象」只对 renderer，不应与 ctx 混同。**
| SP-35（+0x178=1.0、+0x17c=1、+0x16c=1.0 默认） | **复证（使用端）** | `0x102958018/028` 读 `renderer+0x178/0x17c`；构造默认值沿用旧文（未重证） |
| SP-36（两套队伍色表） | **复证+闭合** | 写入：renderer+0x180→g_spriteTeamColors（h+0xd8）、renderer+0x210→g_spriteOutlineColors（h+0xe8）；**JSON 覆盖**：`0x102905dbc(ctx,name=null)` 读 `"spritecolors"`（0x10417bfe3）→`TeamColors`（0x10417bff0，键 Player 1..8/Gaia 在 0x10417bffb..0x43）写 `ctx+0x17c` 起 9×0x10；`OutlineColors`（0x10417c048）写 `ctx+0x20c` 起 9×0x10；调用链 `0x102903a64→0x102905dbc`（在 base ctor 内 `0x1029090ac` 调用）、`0x103314480→0x103315608` 也调同一加载器；资源 `resources/_common/palettes/spritecolors.json`（另有 protanopia/deuteranopia/tritanopia 三变体）。**写同一 ctx → JSON 在构造后覆盖内置表**；色盲变体选择子未追 |
| SP-13（受损层 clamp 0.65） | **复证（常量）** | SLD_ps `min r0.w, r0.w, 0.650000f`（行 218）；其余逐指令未核 |
| SP-12/22..26/32/33（数据/状态） | **未复核**（沿用旧文） |

### 2.2 特效（FX）运行期地址复核（现行二进制，全成立）

| 条目 | 旧地址（文件偏移） | 现行 VA / 函数 | 结论与指令 |
|---|---|---|---|
| FX-15 分配 | 0x292dcb0 | 0x10292dcb0（..0x10292ddd0） | **成立**：`ldr x9,[x19,#0x20]`(池基) + `mov w10,#0x140; madd x20,x21,x10,x9`（步长 0x140）；池栈 `[+0x38]/[+0x40]` |
| FX-15 回收 | 0x292bab0 | 0x10292bab0（..0x10292bb40） | 成立（69 个 bl 调用点） |
| FX-16 更新循环 | 0x292f3c4 | 0x10292f3c4（函数 0x10292f328..0x10292fc74） | **成立**：`ldrb w8,[x20,#0x24]; cmp #1; b.ne`；`ldrb #0x25; cmp #1` |
| FX-17 轨迹步 | 0x292f3c4 区间 | 0x10292f328 函数内 | **成立**：`add x24,x24,#0x14`@0x10292f45c；`[+0x8c]`@53c/5cc/8d8、`[+0x78]`活动、`[+0xa8]`毫秒@68c、`[+0x84]`@6b0/6e8、`[+0x9c]`速度/`[+0xa4]`方向@788/79c/858/868、`[+0x14]`总时长@690 |
| FX-19 定义实例表 | 0x292ee20 | 0x10292ee20（..0x10292eed4） | **成立**：`ldp x20,x21,[x19,#0x1d0]`(活动表)；命中 `ldr w8,[x19,#4]; add #1; str w8,[x19,#4]`（引用计数+1）；未复核摘除（0x292ee1c） |
| FX-20 Spawn | 0x292e440 | 0x10292e440（..0x10292e534） | **成立**：`fcmp s1,#0.0; b.mi`；`ldr s2,[x8,#0x30]; scvtf`；`ldr s1,[x8,#0x34]`；`0x10292dcb0` 取槽 @e4dc；`0x10292b710` @e4f0 |
| FX-20 初始化 | 0x292b710 | 0x10292b710（..0x10292b730） | **成立**：`ldr w8,[x1,#0x78]; str w8,[x0,#0x2c]`（定义计时器选择子→实例+0x2c） |
| FX-20 存档分支 | 0x292e534 | 0x10292e534（..0x10292e5e0） | 成立（函数起点） |
| FX-21 Timer 解析 | 0x2922730 | 0x102922730（函数 0x1029200d4..0x102922e20） | **成立**：`str w8,[x19,#0x78]`@1029229b4（Pausable→2）、`str wzr,[x19,#0x78]`@bbc（默认 0）、`str w9,[x19,#0x78]`@c24（1） |
| FX-22 火星 | 0x2f25608 / 0x2f26288 | 0x102f25608（函数 0x102f252f0..0x102f2584c）/ 0x102f26288 | **成立**：`bl 0x10292e440` @0x102f26288，`w4=0`（@0x102f26284） |
| FX-23 调用点 | 10 处 | `find_bl_callers(0x10292e440)` = **10**：0x10293170c、0x102931d3c、0x10292f26288（=0x102f26288）、0x1030d3ce8、0x1030d93ec、0x103215d24、0x10331c038、0x10332a87c、0x10332b73c、0x10332c1ac | **成立**（与旧文 10 处一一对应：读入 2、火星 1、删除/同步 1、未归类 6；旧文写「7 处未归类」但只列了 6 个函数名 `30d91cc、3215770、331bfbc、332a3cc、332b5f0、332b900`；实际第 7 个 bl 在 `0x1030d93ec`，位于旧文列的 `0x30d91cc` 同函数族里未被单列）。**旧文把「函数起点」当「bl 调用点」列，是表述混用而非地址失效** |
| FX-12 启动建资源 | 0x292d06c | 0x10292d06c（..0x10292d310） | **成立**：`mov w1,#0x4000`（池容量）、`#0x1000`+`#0x1000`（图集 4096×4096）、`#0x30`/`#0x10000`（ParticleVB）、`#0x18000`/`#0x40`（ParticleQuadIB） |
| FX-13 每帧短路 | 0x3236a2c | 0x103236a2c（..0x103236d78） | **成立**：`ldr x8,[x0,#0x18]`→`ldr x22,[x8,#0x508]`；`ldr x20,[x8,#0x4f8]`；`ldr w27,[x8,#0xf4]`；`ldr w26,[x8,#0xf0]`；`cbz` 走 0x103236d58 返回 |

**结论**：FX-12/13/15/16/17/19/20/21/22/23 的旧运行时地址在本机 v.s. **全部仍成立**（旧文件偏移+0x100000000=现行 VA）；无失效、无矛盾。未复核：FX-01/02/11（着色器公式，旧文）、FX-03..06（数据）。

### 2.3 旧 U 项 / FX-U 状态

| 项 | 本轮状态 |
|---|---|
| U-A 混合/深度/光栅状态 | **仍未解**（设备层边界，同 SPEC §5） |
| U-B 阴影 pass 写 A8 混合 | **仍未解** |
| U-C COLOR1.x damage 强度来源 | **仍未解**（本轮未追顶点组装者；SLD_ps 只读到 `v2.x>0` 的用法按旧文） |
| U-D 火焰 flag | **仍未解**（数据类，本轮未做） |
| FX-U-01..07 | **未复核**（本轮未做粒子/实体触发线） |
| R3-U-01 运行期改写 +0x178/+0x17c/+0x16c/+0x16c | **部分**：读到写入源（0x102958018/028）；运行期是否另有写点未穷举 |
| R3-U-02 JSON 覆盖内置表 | **闭合（静态）**：`0x102905dbc` 写 `ctx+0x17c` 起（TeamColors）与 `ctx+0x20c` 起（OutlineColors），`ctx` = 渲染器上下文；两处调用者 `0x102903a64`(base ctor 链) 与 `0x103314480→0x103315608` |
| U-03 g_viewSizes.w | **闭合**：`1/cb0[27].w` 描边步长；.w=视口宽（列表对象 +0x28 默认 0x800=2048） |
| U-04 unitTexScale 常数 | **未复核** |

## 3. SP-01..11 / FX-03..06（未做）

时间不足，未重证；保留旧文口径，标「未复核」。

## 4. 复核方法与可复跑

- `.venv-mac/bin/python`（capstone） + `playback/game-ui/work/r52/spec-flow/scripts/lib.py` 的 `read/dis/find_bl_callers`、`macho.func_containing`；`xref.py::refs(va)` 查 adrp 引用；`shader-reflection.tsv` 为变量偏移/size 底账。
- 关键反汇编：`dx.py dis 0x10295560c`（构造+注册）、`dx.py dis 0x102957e94`（派发器）、`dx.py dis 0x102958018 --full` 等；`dx.py dis 0x10292f328`（FX-16/17）、`dx.py dis 0x10292e440`（Spawn）、`dx.py dis 0x103236a2c`（FX-13）。
- 旧着色器字节码反汇编：`work/p1-spec/p1-sprites/evidence/shader/Sprites*_*.asm`（PS 文件 394 行等，含 ISGN/OSGN 与指令行号）。

## 5. 未解 / 待核

1. （已消解，原「pass0 清 h+0x48」系误读：实际是 `[h+0x40]`；ctx+0x48 作为 h+0x40 在 SLD 组被取到，无跨程序槽问题。）仍旧未解：HDN/SLD 两程序同名 meta 变量的槽偏移是否一致未解析程序常量表；pass1 是否还绑 meta（在 0x1029581e0 已清槽，pass1 未再绑）待运行时确认。
2. U-A/U-B/U-C/U-D、FX-U-01..07 全部未闭合（同旧文）。
3. SP-01..11、FX-03..06 未复核；SP-12/13 逐指令、SP-22..26/28/29/32/33 沿用旧文。
4. HDN/SLD 运行期选择条件未追（哪个组/条件用 ctx+0x10 与 ctx+0x18——由派发器 `group==0x10` 选，但上层列表写入者归类未证）。
5. `spritecolors` 色盲变体选择子未追；`0x1029090ac` 上下文未深追。
6. `0x102955558` 构造入口无 bl 调用者（应为函数指针/vtable），未定位调用点。
7. `g_viewSizes.x/y` 的 A/B 两项语义未在 shader 所有用点核对（SLD_ps 只用 w）。
