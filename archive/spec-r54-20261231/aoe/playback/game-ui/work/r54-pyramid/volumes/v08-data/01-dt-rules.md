<!-- r54:nav:start -->
# P09 数据表加载与语义（DT 规则册）

> r54 金字塔篇文件 · **V08-C01** · 所属卷：[V08　数据表：加载语义与静态定位](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L2456–L2534（79 行） |
| 原文字节 | 9,278 |
| 本篇原文 sha256 | `c1fbaa3f57be49300968562e708d828c4c07a500b2fdf94119d879d53d8c8103` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V07-C02](../v07-backend/02-state-tables-boundaries.md) · 下一篇：[V08-C02](02-unproven-tables.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L2456　P09 数据表加载与语义（DT 规则册）
- L2464　原文
- L2470　0. 本轮的检索边界（已证，否定）
- L2482　1. 逐表状态总览
- L2499　2. 文件结构（数据字节直读，已证）
- L2518　3. 未闭合项清单（续）

<!-- r54:nav:end -->
<!-- r54:src:start -->
## P09 数据表加载与语义（DT 规则册）

> 数据表最终稿：检索边界（已证否定）、逐表状态总览、文件结构（字节直读）、DT-00…DT-08 规则与 DT-U-01…05 未闭合项。结论：六份无文件名表在本机未找到加载入口，不得以社区旧版语义当本机依据；lightMaps 用途未证；TileEdge/STemplet 字段语义与 shadow.col 消费者未闭合。

- 来源分册：`data-tables/SPEC-DATA-TABLES.md`（原文标题：数据表加载与语义（DT 规则册））
- 来源指纹（sha256 前 16 位）：`f54e8153282d92c5`　行数：68　字节：8533　源文件时间：2026-12-29 09:27
- 本部分正文为来源分册原文逐字汇编，仅标题层级下移；未改写、未扩写任何结论。

### 原文
> 状态：进行中（逐表增量补写；本文件每闭合一份表立即更新）。
> 范围：`AgeOfEmpires2Data/resources/_common/dat/` 下的数据表——6 份无文件名串的未定位表（FilterMaps.dat、PatternMasks.dat、LoQMaps.dat、BlkEdge.Dat、blendomatic_x1.dat、view_icm.dat）、用途未定的 lightMaps.dat，以及已定位但字段语义未展开的 TileEdge.Dat、STemplet.dat、shadow.col。
> 证据等级：**已证（引擎）**＝本机 arm64 指令直接读出；**已证（数据）**＝文件字节直读；**未证**＝缺口径。
> 基址：本机可执行文件 arm64 基址 `0x100000000`；数据根 `.../AoE2DE/AgeOfEmpires2Data/`。

### 0. 本轮的检索边界（已证，否定）

DT-00　六份未定位表的文件名在程序与全部数据文件中都不存在可打印字面串。
- 依据：对可执行文件全文（89,088,304 字节）按 ASCII 与 UTF-16LE（不区分大小写）检索 `FilterMaps`、`PatternMasks`、`LoQMaps`、`BlkEdge`、`blendomatic`、`view_icm`，命中 0 次；同样检索整个安装目录的 26,526 个文件（22,039,340,788 字节）的文件内容，除可执行文件中的 `lightMaps`/`lightmaps` 两个子串（见下条）外，没有一次命中。反向拼写（`pmaMrotliF` 等）同样 0 次。
- 说明：`lightMaps` 的唯一命中位于可执行文件 `0x4f3239b` 附近，是符号串 `LightmapsERKN3AOE8Matrix44E`（地形渲染器成员函数 `Lightmaps(Matrix44 const&)` 的 C++ 修饰名片段），不是文件名，不能当作 lightMaps.dat 的加载入口。
- 边界：这是「没有以完整文件名打开」的否定证据；不能据此断定表未被读取，可能存在按目录枚举、按序号、拼接字符、或经压缩包索引的读取方式，见下文各节。

DT-00a　数据目录枚举表（可能用于「目录编号 + 相对名」的拼接）。
- 依据：函数 `0x1028a83f8`（1,812 字节）在全局 `0x1055a0bf0` 构造一张目录表：每项 0x20 字节，`+0x10` 是字符串指针、`+0x18` 是长度（例如 `+0x30` 指向 `0x10417746a`「logs\\」、长度 6；`+0x50` 指向「savegame\\」长度 18；`+0x110` 指向 `0x1041774f3`「resources\\_common\\dat\\」长度 0x14）。同一函数被 `0x1028a84c0` 一带以 `0x1029a0644` 等日志/格式化辅助函数引用。
- 意义：引擎确实存在按“目录枚举号”引用目录的机制，“目录号 + 文件名”拼接可能绕开完整路径串检索。**尚未**把 6 份表与这枚举关联（该表的调用方未逐条追完）。
- 边界：已证构造与目录项；**未证**该表与六份表的关系。

### 1. 逐表状态总览

| 表 | 本机状态 | 关键证据 |
|---|---|---|
| FilterMaps.dat | 加载入口未闭合 | 无文件名串；见 §4 的字节结构与否定证据 |
| PatternMasks.dat | 加载入口未闭合 | 同上 |
| LoQMaps.dat | 加载入口未闭合 | 同上 |
| BlkEdge.Dat | 加载入口未闭合 | 与 TileEdge.Dat 同构的偏移表（数据） |
| blendomatic_x1.dat | 加载入口未闭合 | 无文件名串 |
| view_icm.dat | 加载入口未闭合 | 无文件名串、无头字节表 |
| lightMaps.dat | 用途未闭合 | 无文件名串；唯一「lightMaps」命中是符号名片段 |
| TileEdge.Dat | 读取入口已证，字段语义部分 | §2 |
| STemplet.dat | 读取入口已证，字段语义部分 | §2 |
| shadow.col | 读取入口已证，消费者未闭合 | §3 |

（以下章节逐步补写。）

### 2. 文件结构（数据字节直读，已证）

DT-01　**view_icm.dat**：327,680 字节 = 10 × 32,768；即 10 个 32×32×32 的 8 位索引表，表内取值 1..254（无 0、无 255）。与开放社区对旧版（AoK/HD）的文档描述一致：这是「反查色表」，按 R、G、B 各取高 5 位查到调色板索引，第 i 层（i=0..9）对应亮度档。→ 本机 10 层的生成规则与消费者**未证**（见 §3 DT-U-03）。
- 依据：文件长度、字节直方图（min 1, max 254）；结构解释为社区文档（SFTtech openage `doc/media/terrain.md`「view_icm.dat」一节，旧版游戏），不是本机引擎证据。本机是否读取尚未证。

DT-02　**PatternMasks.dat**：164,000 字节 = 40 块 × (4 字节 + 4,096 字节) 的记录：每块首 4 字节恒为 0x1000，随后 64×64 字节矩阵（本机全部 40 块首部均为 0x1000）。含义**未证**。
- 依据：文件长度与逐块首部读取；首块矩阵全为 56（0x38）。

DT-03　**BlkEdge.Dat / TileEdge.Dat**：两者同构的「偏移表 + 变长行跨段」格式。头部 17 个 32 位偏移（单调递增），指向 17 层；每层内是若干 32 位偏移指向各块的 (y, x0, x1) 三元组跨段列表（以 y=255 终止）。BlkEdge 共 84,471 字节、TileEdge 209,287 字节。开放社区对旧版的描述：这是给战争迷雾/未探索区域画边沿的位图掩码；本机**未证**用途与消费者。
- 依据：两文件 17 个偏移均严格递增（偏移数组直读）；结构解释为社区文档（openage `doc/media/terrain.md`「tileedge.dat / blkedge.dat format」），旧版游戏。

DT-04　**blendomatic_x1.dat**（741,518 字节；与旧版 blendomatic.dat 同尺寸）：首 3 个 32 位字段为 9、31、2353；随后从偏移 12 起是连续的 1 值字节段。开放社区对旧版的描述：这是地形混排（过渡）掩码库。本机**未证**读取入口与掩码语义。
- 依据：文件大小与首部直读；结构解释为社区文档（openage `doc/media/blendomatic.md`），旧版游戏。

DT-05　**FilterMaps.dat**（300,124 字节）与 **LoQMaps.dat**（124,623 字节）：首部为两个 32 位计数（FilterMaps：11818、49；LoQMaps：7259、49），其后为变长记录。社区文档记旧版 filtermaps.dat 用于把平地贴图做加权双线性采样到斜坡；本机**未证**用途与读取入口。
- 依据：首部直读、文件长度；社区文档（openage `doc/media/terrain.md`「view_icm.dat」节内述及 filtermaps.dat），旧版游戏。LoQMaps 在社区文档中无说明。

DT-06　**lightMaps.dat**（73,800 字节）：4 字节值 0x1000，随后为 18 块 × 4,096 字节（64×64）的字节矩阵；块 0..16 含 0..16 值，块 17 最大值 4（近全 4）。**用途未证**。

### 3. 未闭合项清单（续）

DT-U-01　view_icm.dat / PatternMasks.dat / FilterMaps.dat / LoQMaps.dat / BlkEdge.Dat / blendomatic_x1.dat 的加载入口。
DT-U-02　上述六表的语义（社区文档只覆盖旧版，不作本机结论）。
DT-U-03　TileEdge.Dat / STemplet.dat 字段语义与消费者。
DT-U-04　shadow.col 的消费者（COL-U-10）。
DT-U-05　lightMaps.dat 的用途（COL-U-09）。

DT-07　**六份无名表未见加载入口，且本机地形资源路径指向替代素材（已证，否定 + 方向）**。
- 依据：程序对 `resources\_common\terrain\`（`0x104177683`，目录表项 0x1e）、`masks`（`0x10420c9ae`）、`blends`（`0x10420c9a7`）、`blend_mask_01.png`（`0x10420c98d` 邻域）有字面引用；调用方包括 `0x10323af4c`/`0x10323b1b0`（各自 thunk 把 `blends` / `masks` 串传给函数 `0x10323a584`，该函数内用 `resources\_common\terrain\` 根路径做路径拼接）与地形纹理观察器 `0x10323a168`（TerrainBlendTextureWatcher / TerrainMaskTextureWatcher，`0x10323a1a4`/`0x10323a348` 引用）、`0x103241684`（Loading tile textures）。当前版本地形过渡以 PNG 掩码（`resources/_common/terrain/masks/` 26 个、`blends/` 10 个，其中 9 个 blends 与 3 个 masks 的完整文件名直接出现在程序中）读取，而不是 `blendomatic_x1.dat`。
- 边界：这只证明「当前版本用 PNG 掩码路径」和「六份表没有文件名引用」；**不能**证明六份表在本机任何时候都不被读取（可能经目录编号 + 相对名或外部工具读取）。结论：六表在**代码路径上无入口证据**，按“未证、疑似旧版遗留数据”登记，不得作为渲染依据。

DT-08　本机数据目录 `resources/_common/dat/` 共 46 项，其中 27 项含文件名字的面字串（TileEdge.Dat、STemplet.dat、shadow.col、UiColors.txt、3 个 .pbin、empi…、json 等），18 项无（含 6 份无名表、lightMaps.dat、5 个 .pal、2 个 selection_group json、adapterblacklist.json、custome_palette_list.txt）。无名字串的 18 项里只有 6 表 + lightMaps 属未定位项，其余为可见但未追的界面/调色板资源。


---

<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V07-C02](../v07-backend/02-state-tables-boundaries.md) · 下一篇：[V08-C02](02-unproven-tables.md)
<!-- r54:nav:end -->
