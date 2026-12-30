# fx-align 交回摘要（r52-spec-fx/fx-align → r52-spec-fx / lead）

日期：2026-12-29。只读静态分析；未改 SPEC-WORLD-PASS.md、public，未删文件。
产出：`evidence/ALIGN-LEGACY-FINDINGS.md`（完整表与地址）。

## 一、槽名对齐（已闭合，逐指令）

- ctx 构造 `0x102955558`（0x2a0 字节；全局 `0x105696010`）→ `0x10295560c` 注册 3 个程序：
  - ctx+0x10 = `Sprites_Default` → Sprites（HDN）
  - ctx+0x18 = `SpritesSLD_Default` → SpritesSLD
  - ctx+0x20 = `SpriteShadows_Default` → SpriteShadows
- 句柄按 `0x10343a20c(program, name)` 在程序内按名表（`prog+0x1a8..0x1b0`，项 0x38）查得；句柄 `+0x20` = 该程序常量槽偏移。**同名变量对不同程序是两个句柄；查不到返回 0，写入 `cbz x1` 跳过。**
- **`h = ctx+8·w27` 的真实含义 = HDN 槽块(+0) / SLD 槽块(+8)**，不是任意两块。逐槽（HDN 槽/SLD 槽 → 变量名 → HDN 偏移；SLD 偏移）：
  - 0x68/0x70 `g_viewSizes` @144 / @432（16）；0x78/0x80 `g_passID` @160 / @448；0x88/0x90 `g_terrainTintColor` @164 / @452；0x98/0xa0 `g_optionColorCorrection` @176 / @464
  - 0xa8/0xb0 `g_timeMillis` @180 / @468；0xb8/0xc0 `g_tintPulseFreq` @184 / @472；0xc8/0xd0 `g_spriteTintColors` @16 / @16（128）
  - 0xd8 → `g_spriteTeamColors` @144:144（仅 SLD 注册，HDN 槽为 0）；0xe8 → `g_spriteOutlineColors` @288:144；0xf8 → `gTeamLuminance` @484（`renderer+0x178`）；0x108 → `gTeamColorMode` @488（`renderer+0x17c`）
  - 纹理：0x28 `g_HDNPaletteTexture`（仅 HDN 注册，SLD=0）；0x40/0x48 `g_metaTexture`（HDN t9 / SLD t14）；0x58/0x60 `g_terrainAttrSurface`（t11/t15）；0x118/0x120 `g_diffuseAtlases`；0x130/0x138 `g_damageAtlases`
  - 阴影程序（ctx+0x20）槽：ctx+0x50 `g_metaTexture`（t8，pass3 直取）、ctx+0x158 `g_shadowAtlases`（t0，pass3 经 `0x102958394: mov w27,#2; w9=0x148; ldr x1,[x9+x27*8]`）
  - SLD 独有：ctx+0x168 `g_teamAtlases`（t9，第二绑 `ctx+0x160+8·w27`）
- 由反射表确认 pass 分支：SLD_ps cb0[28].x（g_passID）1=主色、2=描边（`div 1/cb0[27].w` 邻域、`o0.xyz=cb0[18+r0.z]` 描边色）、0/3=同支采样 t0..t4 主图、alpha≥0.5 硬切、`o0=v6`；SLD_vs cb0[28].x==3 → `o6 = v5:v4`。HDN 对应 cb0[10].x。
- **U-03 闭合**：g_viewSizes.w = 视口宽（第 4 项来自 listObj+0x28，构造默认 0x800；SLD_ps 用 1/w 作描边步长）。A/B 两项来自 `renderer+0x5d4/+0x5d8`（`0x102a49bf4`=`stp w1,w2,[x0]`，c24/c2c 取两 int），为视口两整数。
- **SP-36 / R3-U-02 闭合（静态）**：`0x102905dbc(ctx, name=null)` 读 `"spritecolors"`（0x10417bfe3）→ TeamColors（Player 1..8/Gaia）写 `ctx+0x17c` 起 9×0x10、OutlineColors（0x10417c048）写 `ctx+0x20c` 起；调用链 `0x102903a64→0x102905dbc`（`0x1029090ac` 内，base ctor 链）与 `0x103314480→0x103315608`。**写同一 ctx → JSON 会覆盖内置表**。资源在 `resources/_common/palettes/spritecolors.json`（含 3 色盲变体）。

## 二、旧规范逐条复核结论

- **p1-fx 运行时地址全部成立（无失效/无矛盾）**：FX-15（VA 0x10292dcb0，步长 0x140）、FX-16（0x10292f3c4：`ldrb [x20,#0x24]; cmp #1`、`#0x25`）、FX-17（0x10292f328 函数，步 0x14、`[+0x8c]`帧号、`[+0xa8]`毫秒、`[+0x84]`进度）、FX-19（0x10292ee20，`[+0x1d0]`活动表、+4 引用计数）、FX-20（0x10292e440 边界 `x<[x8+0x30]`、`y<[x8+0x34]`；0x10292b710 初始化 `[x1+0x78]→[x0+0x2c]`）、FX-21（0x102922730，0x78=0/1/2 三写点 0x102922bbc/9b0/c24）、FX-22（0x102f26288 `bl 0x10292e440`）、FX-23（10 处 bl 全在，旧文把函数起点当调用点，属表述混用）、FX-12（0x10292d06c：#0x4000、#0x1000 图集、#0x30/#0x10000、#0x18000/#0x40）、FX-13（0x103236a2c：`[+0x508]/[+0x4f8]/[+0xf0]/[+0xf4]` 短路）。
- **p1-sprites 着色器条目**：SP-27/18/19/21 复证；SP-19 补「还需 `v1.w!=0`」；SP-20 修正（HDN 程序确在 ctx+0x10 且无 team/outline 表；「本机只有 SLD」措辞不准，选择端未追）；SP-17/13 部分复证（常量点对上）；SP-30/35 使用端复证；SP-34 补充：**另有独立 ctx（0x2a0 字节，0x102955558 分配，全局 0x105696010）**，与 renderer（0x105695e20）不是同一对象；SP-28/29/31 未复核；SP-12/22..26/32/33 数据类未复核。
- **U 项**：U-A/U-B/U-C/U-D、FX-U-01..07 全部仍未闭合；R3-U-01 部分；U-03、R3-U-02 闭合；U-04 未做。

## 三、未解/未复核（仍需的）

1. ~~pass0 `[h+0x48]` 清槽~~ **已消解**：派发器从不读 `[h+0x48]`；pass0 清的是 `[h+0x40]`（meta），而 ctx+0x48 作为 SLD 的 meta 句柄在 w27=1 时以 `[h+0x40]` 被取到。仍待核：HDN/SLD 两程序同名变量槽偏移是否一致（未解析程序常量表）、pass1 未绑 meta（0x1029581e0 处已清槽）待运行时确认。
2. SP-01..11、FX-03..06 数据复核未做；SP-13 逐指令、SP-22..26/28/29/31/32/33 沿用旧文。
3. HDN/SLD 运行期选择条件（上层列表写入者）未追；spritecolors 色盲变体选择子未追；`0x102955558` 的调用点（函数指针/vtable）未定位；g_viewSizes.x/y 语义未在 shader 全用点核对。
