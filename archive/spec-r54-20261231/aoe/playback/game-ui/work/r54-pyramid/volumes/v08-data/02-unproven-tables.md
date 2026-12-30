<!-- r54:nav:start -->
# P10 未证数据表的静态定位（子报告）

> r54 金字塔篇文件 · **V08-C02** · 所属卷：[V08　数据表：加载语义与静态定位](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L2535–L2632（98 行） |
| 原文字节 | 12,943 |
| 本篇原文 sha256 | `1a267998e3a3f1ecf4a6639f55892f6ad111b5a8cb8ac057ffee106df5e8dad5` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V08-C01](01-dt-rules.md) · 下一篇：[V09-C01](../v09-ledger/01-overview-enumeration.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L2535　P10 未证数据表的静态定位（子报告）
- L2543　原文
- L2546　0. 一句话结论
- L2552　1. 方法
- L2560　2. 已定位的四份（已证，引擎 + 数据）
- L2577　3. 已定位的打包数据（非渲染规则，供界面线）
- L2587　4. 未定位的六份（无文件名串，边界面）
- L2589　4.1 字节结构线索（已证，数据）
- L2600　4.2 为什么没定位到
- L2606　4.3 建议
- L2612　5. 给各分册的归属与建议
- L2623　6. 复现

<!-- r54:nav:end -->
<!-- r54:src:start -->
## P10 未证数据表的静态定位（子报告）

> 上一轮对未证数据表的定位记录，作为 P09 的前置证据保留。

- 来源分册：`spec-inventory/DATA-TABLES.md`（原文标题：未证数据表的静态定位（data-tables 子报告））
- 来源指纹（sha256 前 16 位）：`46e5fdf3729cc9f2`　行数：87　字节：12469　源文件时间：2026-12-29 07:03
- 本部分正文为来源分册原文逐字汇编，仅标题层级下移；未改写、未扩写任何结论。

### 原文
轨道 `r52-spec-inventory`，2026-12-29 07:00（CST）。纯静态：读本机 macOS 版《帝国时代 II：决定版》程序（arm64，基址 `0x100000000`）与 `AgeOfEmpires2Data/resources/_common/dat/` 的资源文件；未启动游戏或 Capture Age、未改交付代码、未删文件。

### 0. 一句话结论

9 份未证数据表里 **3 份已找到读取函数与调用方**：`TileEdge.Dat` 与 `STEMPLET.DAT` 由 HUD 对象构造器 `0x103312f0c` 在构造时装载（`0x1033134e4`、`0x103313a48`）；`shadow.col` 由函数 `0x102cf1020` 读成 256 项字节表（经 `0x1033713f8` 调用）。另有一份同族文件 `UiColors.txt` 也已定位：由 `0x102a41d8c` 读入界面颜色表（由 `0x102f4f590` 调用，程序内有「颜色数 151 与内置表不一致」的报错串）。**剩下 6 份**（`FilterMaps.dat`、`PatternMasks.dat`、`LoQMaps.dat`、`BlkEdge.Dat`、`blendomatic_x1.dat`、`view_icm.dat`）**没有任何可打印文件名串**（ASCII 与 UTF-16 均为 0 次），加载入口仍未定位；本报告给出它们的字节结构线索与边界。此外 3 份打包数据 `.pbin` 找到读取函数与调用点，属界面/战役数据而非渲染规则。

> 证据等级：**已证（引擎）**＝本机 arm64 指令直接读出；**已证（数据）**＝文件字节直读；**未证**＝缺口径。本报告只给「谁读它、读成什么」，不把内容含义写成游戏规则；凡要写成规范规则的，须由归属分册复核后再写入。

### 1. 方法

1. 可执行文件全文按 ASCII 与 UTF-16 搜文件名：只有 `TileEdge.Dat`、`STEMPLET.DAT`、`shadow.col`、`UiColors.txt`、3 个 `.pbin` 有字面串；其余 6 份为 0 次（两套编码均无）。
2. 已建索引 `data/rodata_refs.tsv`（ADRP+ADD/LDR 目标 → 引用地址 → 字符串）、`data/fn_strings.tsv`（引用地址归到所在函数）。
3. 对 7 个读取函数全 `__text` 扫描 BL 调用者（`0x94000000`）与 B 尾跳（`0x14000000`），并扫描数据段是否有函数指针。
4. 对 HUD 构造器 `0x103312f0c` 与其被调用点逐段读参数；对 `shadow.col`、`UiColors.txt` 读取函数读关键段（文件打开参数、数组大小、报错串）。
5. 反向验证：`data/fn_strings.tsv` 的 45,136 个带串函数里没有任何其他函数引用这 4 个文件名；全 `__text` 扫描显示读取函数各只有 1–4 个直接调用者（见 §2 表）。

### 2. 已定位的四份（已证，引擎 + 数据）

| 数据表 | 读取函数（本机） | 直接调用者 | 读成什么 | 状态 |
|---|---|---|---|---|
| `resources/_common/dat/TileEdge.Dat`（209,287 B） | `0x1033134e4`（函数长 `0x564`；字符串 `"TileEdge.Dat"` 在 `0x104214daf`，引用 `0x103313524`） | 唯一 BL 调用点 `0x103313254`，在 `0x103312f0c` 内 | 读入文件后分配 `0x12920+len` 字节，把文件头与表挂在对象 `+0x290`（`[x19+0x290]`），并把若干表内偏移换算成指针写回对象 `+0x88` 起 | 已证：读、存放偏移、调用点 |
| `resources/_common/dat/STEMPLET.DAT`（7,208 B，实际文件名大小写与资源一致为 `STemplet.dat`） | `0x103313a48`（函数长 `0x3d8`；字符串 `"STEMPLET.DAT"` 在 `0x104214dbc`，引用 `0x103313a8c`） | 唯一 BL 调用点 `0x1033132b8`，同在 `0x103312f0c` 内 | 读出 17 个指针挂到全局 `0x1059ef1d8`；再分配 112 字节对象写到同一全局 | 已证：读、17 项、写回偏移 |
| `resources/_common/dat/shadow.col`（1,167 B） | `0x102cf1020`（函数长 `0xa04`；字符串在 `0x1041bcb53`，引用 `0x102cf182c`） | 无直接 BL；以尾跳 `0x102cf1a24` 被 `0x1033715a4`（在 `0x1033713f8` 内）调用 | 分配 256 字节、清零；仅当对象 `+0x1c` 字段 `== 0xf` 时打开 `shadow.col`（打开参数 `0x20001204`），逐行读 256 个整数，每个以字节写入表 `[x19+8]`；读完整表挂 `[x19+8]` | 已证：长度 256、逐行解析、写入字节表 |
| `resources/_common/dat/UiColors.txt`（3,524 B） | `0x102a41d8c`（函数长 `0x730`；字符串 `"UiColors.txt"` 在 `0x104188a8e`，引用 `0x102a41ddc`、`0x102a41fb0`） | 唯一 BL 调用点 `0x102f4f768`，在 `0x102f4f590` 内（该函数另引 `interface`、`uicolors`、`graphics`、`.webm`、`ScreenMainMenu` 等串） | 解析文本文件；程序内有报错串 **`ERROR: sColor map with %zu entries mismatches ColorPreset::NumColors of %d. Did you add a new color definition but forgot to add it to sColor map?`**；函数读全局 `0x1055ae000+3064` 并与 `151` 比较（颜色总数） | 已证：解析、颜色总数 151、调用点 |

数据格式（已证，数据）：

- `UiColors.txt`：首两行注释 `//Format: ColorTagName Red Green Blue Alpha (RBGA) - valid ranges from 0-255` 与 `//ColorTagNames are hard-coded.`；随后每行 `名称 R G B A`（如 `Black 0 0 0 255`、`Black75 0 0 0 191`）；共 120 行（含 2 行注释）。**颜色名是硬编码在程序里的**（注释原文），所以数据文件与内置颜色表必须一一对上（即上述报错串）。
- `shadow.col`：纯文本十进制整数，每行一个，CRLF 换行，共 256 个值（0..255）；前几个值 `0 204 201 204 204 204 202 204 204 193 204 0 128 130 11 206 144 200 211 210…`。程序逐行读 256 个整数写进 256 字节表，所以是**单字节索引表**，不是直接颜色。
- `TileEdge.Dat`：文件头是两组 32 位偏移表（`0x44`、`0x2e8f`、`0x4a20`、`0x8e52`… 与 `0x44`、`0x1bc`、`0x252`、`0x255`…），后接数据；读取函数把多张表从文件内偏移改写成对象内指针（`+0x88` 起 8 个 64 位指针）。
- `STemplet.dat`：头 12 字节 `0x1a4 0x61 0x31`（表项数/宽度类字段），随后是 16 位成对值（`0x30 0x30 0x2e 0x2e 0x2c 0x2c…` 递减）；读取函数读 17 个指针并分配 112 字节对象。
- `TileEdge.Dat` 里的 `TileEdge` 另在二进制里出现一次（`0x4f323f6`，为 TLS/其他串），与读取无关。

### 3. 已定位的打包数据（非渲染规则，供界面线）

| 文件（`resources/_common/dat/`） | 长度 | 读取函数 | 直接调用点（函数） |
|---|---|---|---|
| `InterfaceData.pbin` | 16 B | `0x103bf2afc`（串在 `0x104273149`，引用 `0x103bf2b20`） | `0x103bf2aac`（`0x103bf2a68`） |
| `CampaignData.pbin` | 13,532 B | `0x103bf2d34`（串在 `0x10427315c`，引用 `0x103bf2d58`） | `0x103bf2ce4`（`0x103bf2ca0`） |
| `EntitlementData.pbin` | 20,612 B | `0x103bf2868`（串在 `0x104273134`，引用 `0x103bf288c`） | `0x103bf2818`（`0x103bf27d4`）、`0x103bf31a0`（`0x103bf3090`）、`0x103bf34ec`（`0x103bf3428`）、`0x103bf369c`（`0x103bf3618`） |

这三个读取函数紧挨着、结构相同，都是「按名取文件→解析打包记录」；同段函数引用 `FbsSchema::InterfaceDataT`、`FbsSchema::CampaignDataT`、`FbsSchema::EntitlementDataT` 的类型名（RTTI / 智能指针删除器），所以是 FlatBuffers 类打包数据。**用途属界面与权益，不是画面渲染规则**；本报告只登记入口。

### 4. 未定位的六份（无文件名串，边界面）

#### 4.1 字节结构线索（已证，数据）

| 文件 | 长度 | 头 16 字节 | 可读结构 |
|---|---|---|---|
| `FilterMaps.dat` | 300,124 B | `2a2e0000 31000000 01f10300 030005c1` | 头两字似表项数/子项数（`0x2e2a=11818`、`0x31=49`）；之后为 16 位成对记录（`01f1 0300 0300 05c1 …`），末列数值随记录步增，象「偏移表 + 数据」 |
| `PatternMasks.dat` | 164,000 B | `00100000 38383838 38383838 38383838` | 首字 `0x1000`（4096）；其后是定长记录，头几条为字节 `0x38` 填充（ASCII 字符 `8`）——量化/采样表的填充值 |
| `LoQMaps.dat` | 124,623 B | `5b1c0000 31000000 01000000 01000405` | 首字 `0x1c5b=7259`、第二字 `0x31=49`；随后 16 位成对记录（`0100 0000 0100 0405 …`），形态与 FilterMaps 同类（「行 0..48、列…」） |
| `BlkEdge.Dat` | 84,471 B | `44000000 57130000 4e1e0000 aa390000` | 与 TileEdge 同构的 32 位偏移表（`0x44 0x1357 0x1e4e 0x39aa …`），块版边缘表 |
| `blendomatic_x1.dat` | 741,518 B | `09000000 1f000000 31090000 01010101` | 头 `9`、`31`、`0x931=2353`；紧接着 4×4 字节全 `1` 的权重矩阵；后随 8 个 float（`0x40b076e0` 等，值约 5.7、3.9、3.8…）——地形混叠权重表（旧版格式） |
| `view_icm.dat` | 327,680 B | `0ace cece ce60 6060 c8c8 c8c8 d3d3 d3d2` | 无头，纯字节表；`0x50000` 字节可被 `0x800=2048` 或 `0x400=1024` 整除（320×1024、160×2048 等），数据呈平滑渐变（似调色/色彩映射表） |

#### 4.2 为什么没定位到

- 文件名串在程序里 **0 次**（ASCII 与 UTF-16 都查过）；也 **不在** 任何数据段指针表里（7 个读取函数地址在数据段无指针命中）。
- 说明它们的路径不是「按完整文件名打开」：可能由 (a) 程序内拼出文件名（前缀/后缀分段构造），(b) 通过压缩包资源索引读取，(c) 该表属于**旧版 Windows 引擎或文件格式残留**，当前 Mac 版引擎不再读取（资源文件齐全但无调用方时就会出现这种情况）。
- 对照：已定位的 4 份都直接有字面串文件名 + 明确读取函数，所以 (a)(b) 两条在本机不成立时，(c) 的可能最大，但**尚未取得「不读」的证据**，不能写成结论。

#### 4.3 建议

1. 若要继续闭合：在 `0x1028f0000–0x102a00000`（资源打开函数区）对 `open/read` 包装（`0x10289185c`、`0x10288241c`、`0x1028f6834` 等）做调用者回溯，或全 `__text` 搜对 `.dat` 后缀（`0x104108940` 附近）的构造——本线时间所限未做全量回溯。
2. 若分册不需要这些表（地形混合实际走 `TerrainBlend` 程序的 10 张混合图与 `water_def.json`，世界分册已写），可在总册标明「文件存在、引擎当前版未发现读取路径」，不硬编规则。
3. `blendomatic_x1.dat` 的权重矩阵与 `PatternMasks`/`FilterMaps`/`LoQMaps` 的成对记录，都与旧版地形混合算法相符，值得地形线看一眼；本报告只给字节，不写成规则。

### 5. 给各分册的归属与建议

| 对象 | 归属 | 建议 |
|---|---|---|
| `UiColors.txt` + `0x102a41d8c` + 调用 `0x102f4f590` | **界面（spec-ui）** | 写入界面颜色表规则：文件格式、151 色硬编码名、与 `UIColors.json`（widgetui 下）的区别；spec-ui §5 目前只写 `UIColors.json`，应补此文件 |
| 3 个 `.pbin` 读取入口 | **界面（spec-ui）** | 只登记入口与类型（FlatBuffers），不写渲染规则；可标「非渲染」 |
| `STemplet.dat` + `0x103313a48`、17 指针、全局 `0x1059ef1d8` | **界面（spec-ui）**：与 HUD 对象构造器 `0x103312f0c` 同处（spec-ui §9 已引该构造器） | 需要界面线确认 17 项模板的语义；本线只证读取与存放 |
| `TileEdge.Dat` + `0x1033134e4` + 构造器 `0x103312f0c` | **界面（spec-ui）**（同为 HUD 对象构造器装载） | 同上；其 8 个表指针 `+0x88` 起在 HUD 对象里，界面线可直接接 |
| `shadow.col` + `0x102cf1020`（调用 `0x1033713f8`→`0x1033715a4`） | **世界/光影（world-next）** 或界面（取决于 `0x1033713f8` 所属） | 256 项单字节表；世界分册把 `g_ShadowColor` 记为合成常量，与此表关系待世界线确认 |
| `FilterMaps`、`PatternMasks`、`LoQMaps`、`BlkEdge.Dat`、`blendomatic_x1.dat`、`view_icm.dat` | **地形（world-next）**（前 5 个）／**色彩（world-next）**（`view_icm.dat`） | 尚未定位加载入口；建议总册标未解并给字节线索，或另派静态回溯 |

### 6. 复现

- 字符串与引用：`data/rodata_refs.tsv`（按文件名 grep）、`data/cstrings_refs.tsv`、`data/fn_strings.tsv`。
- 调用点：BL/B 扫描（`0x94000000`/`0x14000000` 立即数解算），结果见 §2–§3 表。
- 反汇编片段未落盘在本目录之外；复现命令示例：`/Library/Developer/CommandLineTools/usr/bin/llvm-objdump -d --no-show-raw-insn --start-address=0x1033134e4 --stop-address=0x103313a48 "<BIN>"`（其余函数同理）。`<BIN>` = `/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II`。
- 数据文件根：`/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/AgeOfEmpires2Data/`。


---

<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V08-C01](01-dt-rules.md) · 下一篇：[V09-C01](../v09-ledger/01-overview-enumeration.md)
<!-- r54:nav:end -->
