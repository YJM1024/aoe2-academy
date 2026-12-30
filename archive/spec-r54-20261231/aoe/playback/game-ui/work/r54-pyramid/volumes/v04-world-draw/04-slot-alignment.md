<!-- r54:nav:start -->
# P05 槽名对齐：名字句柄表与逐槽对齐

> r54 金字塔篇文件 · **V04-C04** · 所属卷：[V04　世界绘制与槽名复核](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L1245–L1344（100 行） |
| 原文字节 | 14,070 |
| 本篇原文 sha256 | `26b17f0a3fdf6a990e0f4a0d480809b73f1724eb6b6e1b9c8d307aebac48182d` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V04-C03](03-legacy-comparison-evidence.md) · 下一篇：[V04-C05](05-review-legacy-items.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L1245　P05 槽名对齐与旧精灵/特效规范复核（证据）
- L1253　原文
- L1257　1. 名字句柄 → 着色器变量（槽名对齐）
- L1259　1.1 构造者、程序对象、名字句柄表
- L1274　1.2 注册结果：ctx 槽 → (程序, 变量名)
- L1302　1.3 派发器 `h` 的语义（用注册表验证）与逐槽对齐

<!-- r54:nav:end -->
<!-- r54:src:start -->
## P05 槽名对齐与旧精灵/特效规范复核（证据）

> 为 P04 提供槽名对齐与旧条目复核的证据文本；结论已并入 P04 §4/§6，原文在此保留以便逐条追溯。

- 来源分册：`spec-fx/evidence/ALIGN-LEGACY-FINDINGS.md`（原文标题：槽名对齐与旧精灵/特效规范复核 · 证据（r52-spec-fx/fx-align））
- 来源指纹（sha256 前 16 位）：`8c980d2f1f570011`　行数：185　字节：25771　源文件时间：2026-12-29 09:10
- 本部分正文为来源分册原文逐字汇编，仅标题层级下移；未改写、未扩写任何结论。

### 原文
日期：2026-12-29（CST）。只读静态分析（macOS arm64 原版可执行文件、`resources/_common/shaders/d3d11/` 字节码、`spec-inventory/data/shader-reflection.tsv`、旧 p1 分册）。未启动游戏/Capture Age，未改 `SPEC-WORLD-PASS.md`，未改 public，未删文件。
完成度：**§1 槽名对齐已逐指令闭合**；**§2.1/2.2 引擎类旧条目复核完成（地址全成立）**；**§2.3 U 项**部分闭合（U-03、R3-U-02 闭合）；**§3（SP-01..11、FX-03..06 数据/寻址）未做**，列 §5。

### 1. 名字句柄 → 着色器变量（槽名对齐）

#### 1.1 构造者、程序对象、名字句柄表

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

#### 1.2 注册结果：ctx 槽 → (程序, 变量名)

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

#### 1.3 派发器 `h` 的语义（用注册表验证）与逐槽对齐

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

<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V04-C03](03-legacy-comparison-evidence.md) · 下一篇：[V04-C05](05-review-legacy-items.md)
<!-- r54:nav:end -->
