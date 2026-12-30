# SUMMARY-TO-LEAD（r53-tables）

日期：2026-12-29。任务：数据表静态回溯（`resources/_common/dat/` 六份无文件名表 + lightMaps.dat + TileEdge/STemplet/shadow.col 字段语义）。纯静态，只读本机 macOS 版可执行文件与资源；未启动游戏/Capture Age，未改 public，未删文件，未 git。

## 已落盘

- `SPEC-DATA-TABLES.md`：DT-00…DT-08 规则与未闭合项表（DT-U-01…05）。
- `REPORT.md`：全程记录（检索边界、目录表、数据形态、线索）。
- `evidence/structures.py` + `structures.out`：六表 + lightMaps 的字节结构读数（可复现）。
- `scripts/`：`dt.py`（函数范围反汇编）、`imports.py`（导入 stub 映射）、`openscan.py`（调用点 + 字符串字面量）。

## 结论（给总册）

1. **六份无文件名表（FilterMaps、PatternMasks、LoQMaps、BlkEdge、blendomatic_x1、view_icm）在本机找不到加载入口。** 文件名在可执行文件（89MB，ASCII/UTF-16/反向）和安装目录 26,526 个文件（22GB）里 0 命中；`opendir` 无调用者、`readdir` 只有系统库 1 处；17 个 `directory_iterator` 调用点都是网络/聊天/模组列表用途；以文件大小为立即数的扫描无命中。→ 结论按「未证加载入口、疑似旧版遗留数据」登记；**不得**把它们的社区版语义当本机依据。**六表语义唯一线索是 SFTtech openage 对旧版游戏的文档（AoK/HD）：只作方向，不作结论**；本机 `lightMaps.dat`（73,800 字节）无入口，维持 COL-U-09 未闭合。
2. **当前版本地形过渡走 PNG 掩码，帮助判断六表被替代（已证，方向）。** 程序直接引用 `resources\_common\terrain\`、`masks`、`blends`、`blend_mask_01.png`，并含 TerrainBlendTextureWatcher / TerrainMaskTextureWatcher（函数 0x10323a168）；`blends`/`masks` 串由 0x10323af4c / 0x10323b1b0 传给路径拼接函数 0x10323a584；`resources/_common/terrain/masks` 26 个 PNG 中 3 个完整名（blend_mask_01、ice、water）在程序中，blends 10 个中 9 个完整名在程序中。→ 说明 `blendomatic_x1.dat` 的过渡掩码已被 PNG 掩码表取代，与「六表未读」互洽。
3. **数据形态（已证，字节直读）**：
   - view_icm.dat 327,680 B = 10 × 32,768 单字节表（值域 1..254），同形于旧版「反查色表」；
   - PatternMasks.dat 164,000 B = 40 × (4 + 4,096)，40 块首字均 0x1000；
   - TileEdge.Dat 209,287 B / BlkEdge.Dat 84,471 B：17 个严格递增的 32 位层偏移 + 变长 (y,x0,x1) 跨段；
   - blendomatic_x1.dat 741,518 B，首三字 9、31、2353；FilterMaps.dat 300,124 B 首两字 11818、49；LoQMaps.dat 124,623 B 首两字 7259、49；lightMaps.dat 73,800 B 首字 0x1000 后 18 块 64×64（块 17 近全 4）。
4. **目录表机制（已证构造，未证关系）**：0x1028a83f8 在全局 0x1055a0bf0 建 44 项目录表（项宽 0x20：+0x10 字符串指针、+0x18 长度；+0x30 起按编号），含 `resources\_common\dat\`（0x1041774f3）。表中的「编号 + 相对名」拼接是唯一可能绕开文件名检索的路径，但**未证**六表用了它；其消费者 0x102895c70 在 0x102895dac 引用 0x1055a0c24（表内偏移 0x34），用途是拼 'Age of Empires II: Definitive Edition' 等与 .gpv 等字符串，不是数据表读取器。
5. **lightMaps.dat**：`lightmaps` 的唯一命中是地形渲染器成员函数符号名 `LightmapsERKN3AOE8Matrix44E`（0x4f3239b 附近），不是文件名档；无入口，维持 COL-U-09 未闭合；与 WORLD-RENDER-SPEC §4.3 的运行时 3W×3H 光照贴图是否相关未证。
6. **TileEdge.Dat / STemplet.dat**：读取入口沿用已证（0x1033134e4 / 0x103313a48，在 HUD 构造器 0x103312f0c 内）；本轮补证字符串分别仅 1 引用（0x103313524 / 0x103313a8c）且为相邻地址 0x104214daf / 0x104214dbc。**字段语义与消费者未闭合**（DT-U-03），留给界面/世界线。
7. **shadow.col**：沿用已证（0x102cf1020 读 256 个十进制整数成单字节表）；消费者未闭合（COL-U-10）。
8. **UiColors.txt**：读取入口 0x102a41d8c（引用 0x102a41ddc/0x102a41fb0 两处，内含 151 项对照），本轮未深追。

## 未闭合（供下一轮/其他线接）

| 项 | 下一步 |
|---|---|
| 六表加载入口 | 仅剩目录编号拼接/外部工具两途；本轮否定证据已足，建议不再投入（按“未证”结项） |
| TileEdge.Dat / STemplet.dat 字段语义与消费者 | spec-ui 线接：0x1033134e4 写回对象 +0x88 起 8 个指针、0x103313a48 写全局 0x1059ef1d8 的 17 指针 + 112 B 对象 |
| shadow.col 消费者 | world-next：追 [BaseWorld+0xe8] 下游 |
| lightMaps.dat 用途 | 与 §4.3 光照贴图生成对照（18 块 × 64×64 与 16 类分支） |

## 说明

- 本机无 C++ RTTI 符号名可辅助（符号表已被剥离，只有 C++ 修饰名字符串）；本轮以静态指令与数据字节为准。
- DT-00 里原先写「lightMaps 两次命中」更正为：全文件 `lightMaps` 1 次 + `lightmaps` 1 次，二者都在 0x4f3239b 的同一符号名片段内（大小写各一）；无文件名。
