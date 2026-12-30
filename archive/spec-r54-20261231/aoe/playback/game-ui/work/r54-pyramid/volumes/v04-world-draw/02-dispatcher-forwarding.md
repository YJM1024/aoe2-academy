<!-- r54:nav:start -->
# P04 §4 派发器与 §5 渲染系统转发函数

> r54 金字塔篇文件 · **V04-C02** · 所属卷：[V04　世界绘制与槽名复核](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L1150–L1204（55 行） |
| 原文字节 | 11,123 |
| 本篇原文 sha256 | `edce1589e504b79209fe4741f6c79710916b1795ede487cf5fbd39307f10c411` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V04-C01](01-overview-passes.md) · 下一篇：[V04-C03](03-legacy-comparison-evidence.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L1150　4. 派发器 0x102957e94（一次提交的全部规则）
- L1182　5. 渲染系统转发函数（状态语义，已逐指令读出）

<!-- r54:nav:end -->
<!-- r54:src:start -->
### 4. 派发器 0x102957e94（一次提交的全部规则）

入口：`ctx=x0, renderer=x1, code=w2, count=w3, offset=x4`。`count==0` 直接返回（`0x102957e94` 首条 `cbz w3`）。全文见 `evidence/dispatcher-102957e94-full.txt`（784 行）。

1. **字段拆解与命名**（`0x102957ed0`）：`w23 = code&7 = pass`；`w19 = code&0x18 = group`；`w27 = (group != 0x10)`，取 0/1；`x28 = h = ctx + 8·w27`（两个并列的常量/句柄块：组 0x10 用 `ctx+0`，组 8/0 用 `ctx+8`；组 0x18 归入 w27=0 侧）。`x22 = p = [ctx+0x10 + 8·progIndex]`，其中 `progIndex = pass==3 ? 2 : w27`（故 pass≤2 时组 0x10/0x18→`ctx+0x10` 程序、组 0/8→`ctx+0x18` 程序；pass 3 恒取 `ctx+0x20`）。
2. **采样器状态**：先 `0x103437904(renderer,0)` 得能力级别存 `[sp+4]`；按 `pass==3` 选 `ctx+0x270`（是）或 `ctx+0x268`（否）作对象，调 `0x103437620(renderer, obj, 0)`（设备虚表 +0x90，描述取 `obj+0x40` 与 `obj+0x1c`）。
3. **遍级常量（仅 pass ≤ 2，`0x102957f30…0x102958040`）**：
   - `[h+0x68]` 4 个四字节：A、B 为 `0x102a49bf4(sp+0x38, renderer+0x5d4, renderer+0x5d8)`（用 renderer 的两个视口整数）后经 `0x102a49c24`、`0x102a49c2c` 取回的两个 int 再 `scvtf` 成浮点；第三槽 `renderer+0x16c`（float 缩放）；第四槽 `[listObj+0x28]` 经 `ucvtf` 成浮点。`listObj` 依组取 `ctx+0x1a8`（0x10）、`ctx+0x1c0`（0）、`ctx+0x1c8`（8）。
   - `[h+0x78]` = `pass`（`0x10343b2f4` 写整数）；`[h+0x88]` = `0x102906f98(renderer+0x10)` 返回的 16 字节二元组；`[h+0x98]` = 该二元组 `x1` 的 bit32（`tst x1,#0x100000000`）为真则 `1.0` 否则 `0.0`；`[h+0xa8]` = `float(0x102a32d84())`（引擎时钟）；`[h+0xb8]` = `0x3b23d70a`（≈0.0025f）；`[h+0xf8]` = `[renderer+0x178]`（float）；`[h+0x108]` = `[renderer+0x17c]` 字节非零则 `1.0` 否则 `0.0`。
4. **公共常量（每次派发都写，`0x10295804c…0x1029581b0`）**：
   - `[h+0xc8]`：8 个四分量浮点，源指针 = `0x10290a71c(renderer, 0)`（全局 `0x104d2fab8` 起），`0x10343b460(p, handle, ptr, 8)`。
   - 先就地重写 `renderer+0x180` 起 8 个四分量浮点的第 4 槽（`+0x18c, +0x19c, …, +0x20c`，步长 16）为亮度 `0.299·r + 0.587·g + 0.114·b`（系数 `0x3e991687`、`0x3f1645a2`、`0x3de978d5`；`fmadd` 次序 r·0.299 + g·0.587 再加 b·0.114），RGB 不变；第 9 项（`+0x210` 起）不写。随后把整段复制到 `[h+0xd8]`（9 项，`0x10343b460(...,9)`），把 `renderer+0x210` 的 9 项复制到 `[h+0xe8]`（`0x10343b460(...,9)`）。
5. **pass ≤ 2 的纹理与目标（`0x1029581b4…0x10295829c`）**：
   - `k = w27`（0 或 1）。`0x10343b214(p, [h+0x28], renderer+0x1cc0)` 绑表面（b214 为「表面→视图→写槽」）；`0x10343b214(p, [h+0x40], 0)` 解绑。
   - **pass 0**（`0x102958244`）：`0x10343af8c(p, [h+0x40], 0)` 清 meta 槽；`0x10343b2a8(p, [h+0x40], ctx+0x208)` 绑表面；`target = ctx+0x208`；`beginMode w2 = 2`。（`0x102958244` 的 `ldr x1,[x25,x27,lsl #3]` 中 x25 已指向 `ctx+0x40`，故即 `[ctx+0x40+8·w27]`=`[h+0x40]`。旧稿误写为 `[h+0x48]`，此处按对齐证据更正。）
   - **pass 1**（`0x1029581fc`→`0x102958280`）：`0x10343af8c(p, [h+0x58], 0)` 清槽（h+0x58 = ctx+0x58+8·w27）；`0x10343b2a8(p, [ctx+0x40+8·w27], renderer+0x6c8)` 绑表面——注意是 `renderer+0x6c8` 而非 `ctx+0x208`；`target = ctx+0x1f8`；`beginMode` 经 `csinc w2, #3, wzr, eq(pass==2)` 得 `1`。
   - **pass 2**（`0x102958264`）：`0x10343af8c(p, [h+0x58], 0)` 清槽；`0x10343b2a8(p, [ctx+0x40+8·w27], ctx+0x208)`；`target = ctx+0x1f8`；`beginMode = 3`。（与 pass 1 共用同一代码段，只有表面来源和 beginMode 不同。）
   - **pass 3**（`0x102958210`）：`0x10343722c(renderer, 5)`（状态库 A 索引 5）；`0x10343b2a8(p, [ctx+0x50], ctx+0x208)`（注意此处槽句柄直接取自 `ctx+0x50`，不经 h）；`target = ctx+0x200`；`beginMode = 1`。
   - `pass>3`：`target = 0`、`beginMode = 0`（世界入口不传这类 code）。
6. **开启遍、绑目标、重置**：`[renderer]->vt[0x38](renderer, 1, beginMode)`；`0x1034372c0(renderer, target)`（设并缓存渲染目标）；`0x1034376b4(renderer, 0)`。
7. **附加纹理**（`0x1029582cc…0x1029583b0`，三组，各自先判存在再绑）：
   - **pass ≤ 2 第一绑**：仅当 `group==0x10` 或 `group` 的 bit3 置位（`tst w19,#0xfffffff7` 为 0，即组 0 与组 8）才进此段（`0x1029582d4…0x1029582e0`）；对象索引：组 0x10→`ctx+0x1a8`、组 0→`ctx+0x1c0`、组 8→`ctx+0x1c8`（`0x1029582e4…0x1029582fc`，即 `ctx+0x1a8 + 8·(group==0?3:group==0x10?0:4)`）；对象非空则 `0x10343b24c(p, [h+0x118], [obj+0x1d0])`。
   - **pass ≤ 2 第二绑**：若 `group != 0x10` 且 `ctx+0x1f0 != 0`，则 `0x10343b24c(p, [ctx+0x160 + 8·w27], [ctx+0x1f0 + 0x1d0])`。
   - **pass ≤ 2 第三绑**：对象索引 = 组 0x10→`ctx+0x1b8`、组 0→`ctx+0x1e0`、组 8→`ctx+0x1e8`（`0x102958340…0x10295835c`：`ctx+0x1a8 + 8·(group==0?7:group==0x10?2:8)`）；非空则 `0x10343b24c(p, [ctx+0x130 + 8·(1 if group==0x10 else 2)], [obj+0x1d0])`——槽句柄：组 0x10 取 `ctx+0x130`，组 0/8 取 `ctx+0x138`。
   - **pass 3 第四绑**：对象索引 = 组 0x10→`ctx+0x1b0`；其余组：能力级别 `[sp+4] != 0` → `ctx+0x1d0`，`== 0` → `ctx+0x1d8`（即 `5 + (cap==0)`，组 0x10 时改取 1）；对象非空则 `0x10343b24c(p, [ctx+0x158], [obj+0x1d0])`。
   - 说明：`0x10343b24c` 取 `obj+0x1d0` 的纹理句柄→`0x1034417c4`/`0x1029809bc` 求视图与计数→`0x10343b09c` 写入 `p+0x1c0` 常量块中句柄 `+0x20` 的槽。
8. **提交**：`0x10343a6d8(p, 0, 0, 0)`（重置视口/投影派生）；`0x103437214(renderer, 6·count, 1, offset, 0, 0)`——`0x1029583d4` 算 `w1 = ((count + count*2) << 1) = 6·count`，`w2=1`，`x3=offset`（起始索引），转发设备虚表 +0xa0；`0x10343aa90(p)`（`strb wzr,[p+0x51]`）。

> 说明：以上「槽」「句柄」均指引擎内的名字句柄对象（含 `+0x20` 常量/槽偏移与 `+0x24` 长度）。**槽名对齐已闭合**（`evidence/ALIGN-LEGACY-FINDINGS.md` §1，依据程序内按名表 `0x10343a20c(prog, name)` 与反射表 `data/shader-reflection.tsv`）：`h+0x68`/`0x70`=g_viewSizes（HDN/SLD 各一）；`h+0x78`/`0x80`=g_passID；`h+0x88`/`0x90`=g_terrainTintColor；`h+0x98`/`0xa0`=g_optionColorCorrection；`h+0xa8`/`0xb0`=g_timeMillis；`h+0xb8`/`0xc0`=g_tintPulseFreq；`h+0xc8`/`0xd0`=g_spriteTintColors（8×float4）；`h+0xd8`=g_spriteTeamColors（仅 SLD 注册，HDN 为 0 跳过）；`h+0xe8`=g_spriteOutlineColors（仅 SLD）；`h+0xf8`=gTeamLuminance；`h+0x108`=gTeamColorMode。纹理：`h+0x28`=g_HDNPaletteTexture（仅 HDN）、`h+0x40`=g_metaTexture（HDN t9 / SLD t14）、`h+0x58`=g_terrainAttrSurface（HDN t11 / SLD t15）、`h+0x118`=g_diffuseAtlases（t0）、`h+0x130`=g_damageAtlases（t5）、`h+0x158`=g_shadowAtlases（阴影程序 t0）、`ctx+0x160+8·w27`=g_teamAtlases（SLD t9）、`ctx+0x50`=g_metaTexture（阴影程序 t8）。**`h = ctx+8·w27` 的真实含义是同一变量的 HDN 槽块（+0）与 SLD 槽块（+8），不是任意两块。** HDN/SLD 两程序同名变量的常量槽偏移是否一致未解析程序常量表，仍待核。

**U-03 闭合**：`g_viewSizes` 四分量中 `.w` 为视口宽（来自列表对象 `+0x28`，构造默认 0x800；SLD 像素着色器用 `1/w` 作描边邻域步长），`.x/.y` 来自 `renderer+0x5d4/+0x5d8` 两个视口整数。

### 5. 渲染系统转发函数（状态语义，已逐指令读出）

| 函数 | 行为 | 证据 |
|---|---|---|
| `0x10343722c(r, idx)` | 状态库 A（`r+0x1c10` 表，`r+0x1c28` 缓存）。相同索引跳过；否则 `设备+0x118(device, 表[idx], 0, -1)` | `state-helpers3.txt` |
| `0x103437264(r, idx)` | 状态库 B（`r+0x1bf8` 表，`r+0x1c2c` 缓存），`设备+0x158(device, 表[idx])` | 同上 |
| `0x103437850(r)` | 帧首：`设备+0x50(device,0,5,&r+0x1bd0)`；再重放 B 当前态 `+0x158` 与 A 当前态 `+0x118`；`0x1028f79b0(0)→ 槽 4`，`设备+0xc0(device, 槽)` 绑资源；`设备+0x88(device,0)` | `helpers-state.txt` |
| `0x103437620(r, obj, w2)` | 采样器状态：取 `obj+0x40`、`obj+0x1c` 组参 → `设备+0x90(device, w2, 1, &desc, …, &zero)` | `state-helpers3.txt` |
| `0x10343767c(r, buf)` | `buf` 非空：`设备+0x98(device, buf+0x68, buf+0x70, 0)`（缓冲/顶点输入）；空则解绑 | 同上 |
| `0x1034376b4(r, idx)` | `idx → 0x1028f79b0` 映射（0→4、1→5、其余→0），`设备+0xc0(device, 槽)` 绑资源视图 | 同上 + `1028f79b0` 反汇编 |
| `0x10343b308 / 0x10343b2f4` | 写常量：`r+0x1c0` 常量基址 + 句柄 `+0x20` 偏移（浮点/整型） | `sprite-setter-helpers.txt` |
| `0x10343a9a4 / 0x10343b31c / 0x10343b440 / 0x10343b460` | 写常量数组：句柄 `+0x20` 偏移，长度取 `+0x24` 或 16×count（字节数）→ `0x103dc415c` 内存拷贝 | 同上 |
| `0x10343af8c(r, handle, ptr)` | 纹理/资源槽写指针；若 `r+0x51==1` 同时登记脏槽（另有压缩/引用分支） | 同上 |
| `0x10343b214 / 0x10343b2a8 / 0x10343b24c` | 按对象/表面/句柄绑定纹理（内部取视图指针后转 `0x10343af8c`） | 同上 |
| `0x1034372c0(r, surface)` | 设渲染目标并缓存：先弹旧目标 `设备+0x120(device, 槽, 0)`；若 `surface` 的 RTV 与缓存一致则只更新视口？不：比对 RTV/深度/宽/高，全同直接返回，否则写缓存；`设备+0x108` 设目标、`设备+0x160` 设视口；退出时恢复 `设备+0x120` 弹栈 | `state-helpers2.txt` |
| `0x103437204(r, 图元数, …)` / `0x103437214(r, 图元数, …)` | 直接转发设备虚表 `+0xa8` / `+0xa0`（各 6 个参数原样） | 反汇编 `103437204/214` |
| `0x103437944(r, a, b)` | `b≠0` 时 `0x10081b3e4` 构造局部数组；`设备+0x40(device, a, b, 局部数组或 0)`；与帧函数 `(r,3,1)`、世界入口 `(r,0,0x20)` 的调用对应为「选择/应用一组渲染预设状态」 | `helpers-state.txt`、反汇编 |
| `0x103437e64(r)` | `设备+0x1a8(device, r+0x1c30, 3, 0, zero)`：以三参初始化某资源/状态（世界阶段调一次） | 反汇编 |
| `0x103437904(r, idx)` | 特性级别判定：`idx≤5` 时取常量表 `0x10465aa4+4·idx` 的阈值与 `r+0x1a88` 比较（`gt`） | 反汇编 |
| `0x10343a6d8 / 0x10343aa90` | 视口派生/重置与绘制后复位（`0x10343aa90` 为 `strb wzr,[p+0x51]`） | `helpers-state.txt` |

**已证与未证**：状态对象（库 A/B 索引、采样器描述、设备虚表 +0x40/+0x88/+0x90/+0x98/+0xa0/+0xa8/+0x108/+0x118/+0x120/+0x158/+0x160/+0x1a8）的**数据流与选择次序**已逐指令读出；其背后混合方程、深度测试、着色器资源绑定表在设备层实现，代码位于动态库/Metal 后端，**不在本机主程序文本段**，属静态边界。世界绘制入口内部也没有任何每帧修改状态库 A/B 表内容的指令（只读索引调用）；库 A/B 表在初始化阶段建立（后续可追构造者，本轮未做）。

<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V04-C01](01-overview-passes.md) · 下一篇：[V04-C03](03-legacy-comparison-evidence.md)
<!-- r54:nav:end -->
