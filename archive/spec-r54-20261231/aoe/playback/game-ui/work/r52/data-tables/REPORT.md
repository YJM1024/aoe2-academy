# REPORT：数据表静态回溯（r53-tables）

> 状态：进行中，逐条补写。纯静态：只读本机 macOS 版可执行文件（arm64，基址 `0x100000000`）与 `AgeOfEmpires2Data/` 下资源；未启动游戏、未做实机、未改 public、未删工作区文件、未提交 git。
> 交付目录：`playback/game-ui/work/r52/data-tables/`（本文件、`SPEC-DATA-TABLES.md`、`SUMMARY-TO-LEAD.md`、`evidence/`、`scripts/`、`data/`）。

## 1. 本轮做了什么

1. 读入 `spec-inventory/DATA-TABLES.md`、`spec-inventory/data/rodata_refs.tsv`、`fn_strings.tsv`、`world-next/WORLD-RENDER-SPEC.md` §4/§11/§12 的背景，确认 9 份表里 4 份已有读取入口（TileEdge.Dat、STemplet.dat、shadow.col、UiColors.txt）、6 份无文件名串、lightMaps.dat 有资源无入口。
2. 新写只读工具 `scripts/imports.py`：解析 Mach-O 的 `__got`/`__la_symbol_ptr` 槽位与 `__stubs` 的 adrp+ldr 指令，得到「导入符号名 → 本机 stub 地址」映射（2235 个 stub，7273 个槽位）。用于把 `opendir`/`readdir`/`directory_iterator` 等目录枚举调用点定位到本机函数。
3. 全文件检索：对可执行文件全文与安装目录 26,526 个文件（22,039,340,788 字节）做不区分大小写的子串扫描（含 UTF-16LE 与反向拼写）。
4. 追目录拼接点：定位全局目录表构造者 `0x1028a83f8` 与 `resources\\_common\\dat\\` 目录串（`0x1041774f3`）的引用。
5. 追 `.dat` 后缀/路径格式串的引用函数：`0x102f16718`（.dat 后缀拼装）、`0x103005690`（带 .dat 校验）、`0x1031b788c`（`%s.dat file Crc` 字符串相关）。三者均为日志/文件校核/其他用途，非数据表读入口。
6. 排查目录枚举调用点（`directory_iterator` 构造 17 个 caller、`opendir` 0 个 caller、`readdir` 1 个 caller 在 `0x1007ee6fc`（系统库区））、已知大数常量（.dat 文件大小字面量）在 `__text` 的 movz 命中。
7. 读 `lightMaps.dat` 相关的「lightmaps」唯一命中，确认是 C++ 修饰名片段 `LightmapsERKN3AOE8Matrix44E`（地形渲染器成员函数 `Lightmaps(Matrix44 const&)`），不是文件名。

## 2. 本轮结论

### 2.1 否定证据（已证）

- 6 份表的文件名在可执行文件与全部数据文件中**没有**任何可打印字面串（ASCII/UTF-16LE/反向拼写均 0）。`lightMaps` 仅 1 次命中，是符号串，不是文件名。→ 完整文件名打开路径不成立。
- `opendir` 无调用者（0 个 BL caller），`readdir` 仅 1 个 caller 且在 `0x1007ee6fc`（系统库区，非游戏逻辑）。→ 本机不是用 POSIX 目录枚举读表。
- `directory_iterator` 构造有 17 个 caller（`0x101ea91a4`、`0x101ea927c`、`0x101eb3e58`、`0x10207177c`、`0x1020dcae0`、`0x1020e39fc`、`0x1020f9794`、`0x102d07304`、`0x102d18de0`、`0x102d19640`、`0x103078b68`、`0x10307e0e8`、`0x1030862b0`、`0x10308d1e8`、`0x1030920dc`、`0x10311bbc8`、`0x10312c3b4`），其字符串与重构/网络/研究进度等界面或状态逻辑相关，未见与地形表相关字串。
- 以 8 份表文件大小为立即数的 movz 扫描：无一份表的大小以字面量出现在 `__text`（命中的只是巧合的 16 位常数，如 `0x1c28` 对应 7208 但出现在多处与 STemplet 无关的位置）。

### 2.2 目录拼接点（已证构造，未证关系）

- `0x1028a83f8` 在全局 `0x1055a0bf0` 构造目录表，项宽 0x20：`+0x10` 字符串指针、`+0x18` 长度；其中 `+0x110` 指向 `resources\\_common\\dat\\`（`0x1041774f3`，长度 0x14），另有 `logs\\`、`savegame\\`、`resources\\_common\\scenario\\`、`campaign\\`、`ai\\`、`credits\\`、`palettes\\`、`movies\\` 等。表中项按枚举编号（w9=1..）排列。
- 意义：引擎有「按目录号取目录 + 相对名」的枚举机制，可绕开完整路径串检索。但**未证** 6 份表用了它。`0x1028a83f8` 的调用方/引用点尚未逐条追完。
- 仍未能把某一份表对应到这个机制（例如读该表目录号项的下标，与 6 份表无直接可观察关联）。

### 2.3 lightMaps.dat

- 唯一 `lightmaps` 命中是符号名片段（`0x104f3239b` 附近，C++ 修饰名 `LightmapsERKN3AOE8Matrix44E`），是地形渲染器的成员函数，不是文件名。
- 数据形态（前轮已证）：73,800 字节 = 72 字节头 + 18 块 × 4,096 字节（64×64 字节矩阵，值 0..16，块 17 近全 4、块 16 近全 8）。无加载入口。
- 前轮 WORLD-RENDER-SPEC §4.3 已证地形光照贴图为运行时 CPU 生成的 3W×3H 单通道纹理（程序 `0x102960114` 等），与本文件是否相关仍**未证**。→ 维持 COL-U-09 未闭合。

### 2.4 TileEdge.Dat / STemplet.dat / shadow.col

- 沿用 spec-inventory 已证：TileEdge.Dat 与 STemplet.dat 由 HUD 构造器 `0x103312f0c` 装载（`0x103313254`→`0x1033134e4`、`0x1033132b8`→`0x103313a48`）；shadow.col 由 `0x102cf1020`（尾跳入口 `0x102cf1a24`）读成 256 字节表，调用方 `0x1033713f8`（BaseWorld.cpp）读 `&numColorTables` 计数、每项 0x38 字节对象、挂 `[BaseWorld+0xe8]`，消费者未闭合（COL-U-10）。
- 本轮未取得新的字段语义。`shadow.col` 读入后 `[对象+8]` 指向 256 字节表；该对象数组 `[BaseWorld+0xe8]` 的下游读取者未追到（本轮未做该追踪）。

## 3. 未闭合（找空）

| 项 | 状态 | 下一步 |
|---|---|---|
| FilterMaps.dat / PatternMasks.dat / LoQMaps.dat / BlkEdge.Dat / blendomatic_x1.dat / view_icm.dat | 未闭合 | 追目录枚举表的调用方；或全 `__text` 追「按编号取目录 + 相对名」的拼接点；或确认属旧版/他模块残留 |
| lightMaps.dat | 未闭合 | 追 18 块 × 64×64 的用途；与地形光照贴图 16 类分支（COL-U-08）对照 |
| TileEdge/STemplet 字段语义 | 未闭合 | 读 HUD 对象写回偏移的后续使用 |
| shadow.col 消费者 | 未闭合 | 追 `[BaseWorld+0xe8]` 的下游读取 |

## 4. 复现

- `scripts/dt.py`：读函数范围反汇编（`python3 scripts/dt.py 0xADDR [count]`），只落自身函数范围。
- `scripts/imports.py`：导入符号→stub 映射（`python3 scripts/imports.py <关键字>`）。
- 检索索引：`../spec-inventory/data/rodata_refs.tsv`、`fn_strings.tsv`。

## 5. 数据形态（字节直读，已证）

- view_icm.dat：327,680 B = 10 × 32,768，单字节值域 1..254，即 10 个 32×32×32 索引表（与旧版社区文档的「反查色表」描述同形）。本机读取入口未证。
- PatternMasks.dat：164,000 B = 40 × (4 + 4,096)，每块首 4 字节恒 0x1000，后接 64×64 字节矩阵（首块全 56）。
- BlkEdge.Dat：84,471 B；TileEdge.Dat：209,287 B。二者头部均为 17 个严格递增的 32 位层偏移，层内为块偏移表 + (y,x0,x1) 变长跨段。旧版社区文档称其为战争迷雾边沿位图掩码，本机用途未证。
- blendomatic_x1.dat：741,518 B，首 3 个字 9、31、2353，随后为连续 1 值字节段；与旧版 blendomatic.dat 同尺寸（过渡掩码库）。
- FilterMaps.dat：300,124 B，首字 11818、49；LoQMaps.dat：124,623 B，首字 7259、49；之后为变长记录。
- lightMaps.dat：73,800 B，首字 0x1000，18 块 64×64 字节矩阵，块 17 近全 4。
- 以上「社区文档解释」出自 SFTtech openage 的 doc/media/terrain.md 与 blendomatic.md，只适用于旧版游戏（AoK/HD 数据形态），不作为本机结论；只用于提示检索方向。

## 6. 进一步线索（待追）

- TileEdge.Dat 与 STEMPLET.DAT 的字符串在本机可执行文件的相邻地址（TileEdge.Dat @0x104214daf，距 0x1033134e4+0x40 引用；STEMPLET.DAT @0x104214dbc）。两字符串仅各 1 个引用（103313524 / 103313a8c），证实 HUD 构造器里的读取入口。其后续使用（写回对象哪个偏移、被谁读）未追。
- 目录枚举函数 0x102895c70（ADRP 到 0x1055a0c24，即 0x1055a0bf0 表项 +0x34）只是把目录为 'Age of Empires II: Definitive Edition'、且拼接了 .gpv 等字串的字符串写入全局对象；不是六表加载器。
