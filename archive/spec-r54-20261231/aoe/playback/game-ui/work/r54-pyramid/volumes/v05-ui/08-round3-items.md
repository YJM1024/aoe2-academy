<!-- r54:nav:start -->
# P06 UI-28–UI-30 第三轮改判与闭合条目

> r54 金字塔篇文件 · **V05-C08** · 所属卷：[V05　界面与交互](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L1828–L1856（29 行） |
| 原文字节 | 7,448 |
| 本篇原文 sha256 | `7ca28c3437f16262f967cedd688ee5ce9fba93b6a6749cd293c550eac3c9aa67` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V05-C07](07-boundaries-round3.md) · 下一篇：[V06-C01](../v06-audio/01-overview-flow.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L1828　UI-28 旧称「线框对象」[0x105695e48] 实为粒子系统（ParticleManager）｜已证（引擎，第三轮改判）
- L1838　UI-29 `InterfaceData.pbin` 字段（第三轮，闭合）｜已证（数据 + 引擎）
- L1845　UI-30 `hud_style` 皮肤命名与时代盾拼接点（第三轮，闭合并取代 UI-11 的未闭合注记）｜已证（引擎 + 数据）

<!-- r54:nav:end -->
<!-- r54:src:start -->
#### UI-28 旧称「线框对象」[0x105695e48] 实为粒子系统（ParticleManager）｜已证（引擎，第三轮改判）
- **改判**：`[0x105695e48]` 指向的对象是**粒子发射器管理器**（源码路径串 `.../Engine/Render/ParticleManager.cpp`，函数组内串 `Default particle atlas`、`ParticleVB`、`ParticleQuadIB`、`Particles_Default`）。它不是界面线框对象，§5 的 M、O 两处提交属于**世界粒子**，不是界面提交点；§5 相应段落与 §10 的「界面五个提交点」不应再把它计入界面。上一轮写的「线框对象构造方未闭合」应据此关闭并更正。
- 构造：全局指针只在 `0x10292ca80` 写入（`0x10292cb34` `str x19,[x8,#0xe48]`），该函数 0x220 字节，初始化 `+0x20` 起的缓冲、`+0x144` 置 −1、`+0x150` 等；由 thunk `0x10292cd64` 转出，唯一调用点是 `0x102f67160`（位于 `0x102f66cc8`，0x6d4 字节）：先 `alloc 0x240` 再调 thunk、把指针存入 `[ctx+0xda0]`，替换旧值时调 `0x10292d068` 析构（`0x10292ce90` 把 `[+0xe48]` 清 0 并释放 `+0x88/+0x90` 缓冲）。同一处另建两个对象：`0x288` 字节 → `[ctx+0xe00]`，`0xa50` 字节 → `[ctx+0xd50]`。
- 初始化：构造后调 `0x10292d06c`（唯此一处调用）：把 `+0x20` 向量容量设为 `0x4000`、`+0x40=+0x38`、`+0x58=+0x50`，并用串 `Default particle atlas`（`0x10417d339`）调 `0x10292d424(obj, str, 0x1000, 0x1000)` 装载默认粒子图集。
- 程序：`0x10292da48`（0x200）按 `0x102ca2680` 的返回值（0→1、非 0→2）写入 `+0x144` 并与旧值比较，变化时以名 `Particles_Default` 调 `0x1034387e4` 通用着色程序构造器（另带 0x10417af90），程序对象存 `[+0x190]`，随后按名取常量：`0x10417d37c`、`0x10417d38b`、`0x10417d39a`、`0x10417c5e8` … 分别存 `+0x198/+0x1a0/+0x1a8/+0x1b0/+0x1b8/+0x1c0/+0x1c8`（与 `g_AtlasTexture`、`g_DepthTexture` 等一一对应，未逐名核）。
- 两项「索引组」的语义：`0x102931198` 以 `x22 = obj + 0xd0 + idx*0x18` 取一个 `std::vector`（`+0xd0` 组 = idx 0，`+0xe8` 组 = idx 1），空则直接返回；逐元素读编号 → 经 `[obj+0x70]` 的表查对象 → 取该对象 `+0x88` 纹理，若空跳过，否则以 `0x10343b214(program, tex)` 绑定并 `0x103437214(rt, 6×条数, 1, 0, 起始索引, 0)` 提交；起始索引先读 `[obj+0x118 + idx*4]`（两组各一个基数），每遇到有纹理的条目把 `[entry+4]` 累加（`w21 += w8*4`，顶点数以 6×计）。故两组是**两批粒子发射器列表**（对应帧内 M、O 两次提交的顺序），不是界面线框的两个索引缓冲。
- 其余：`+0x88`/`+0x90` 分别是顶点缓冲/索引缓冲，提交前 `0x103437620/0x10343767c` 绑定；`0x1034372a8` 处绑纹理 `[rt+0x6a8]`，深度/视口常量取自 `rt+0x65c`、`rt+0x16c`、`rt+0x5d4/0x5d8`（与粒子像素的 `g_XYRes/g_Zoom` 对应）。帧内调用：`0x10290cecc` 调 `0x102931194(obj,0)`，`0x10290d12c` 调 `(obj,1)`，后者之后紧跟 `0x1029313c4`（空函数），期间 `0x10290ced8`–`0x10290ceec` 可分叉跳过。
- 依据：`0x10292ca80`、`0x10292cd68`、`0x10292d06c`、`0x10292d424`、`0x10292da48`、`0x102931198` 与 `0x102f66cc8`（0x102f67160–0x102f671b8）、`0x10290cebc–0x10290d134` 反汇编；串 `0x10417d339/0x10417d350/0x10417d36a`。
- 边界：两组发射器列表（`+0xd0`/`+0xe8`）各自对应哪一渲染阶段、在帧内 M/O 之间的分工（前/后景或两种混合态）未命名；粒子像素规则不在本册范围。

#### UI-29 `InterfaceData.pbin` 字段（第三轮，闭合）｜已证（数据 + 引擎）
- **结论**：`InterfaceData.pbin` 是 FlatBuffers 空表。文件 16 字节：`0c000000 494e5444 0400 0400 0400 0000`，根偏移 12、标识 `INTD`、根表 vtable 位于 8、vtable 长 4、表长 4、**字段数 0**。即该文件不含任何字段（没有物品、开关或字符串），读取方拿到的是一片空数据。
- 对照：`CampaignData.pbin`（13,532 字节，标识 `CAMD`，根表 vtable 12、表 12、2 个字段）与 `EntitlementData.pbin`（20,612 字节，标识 `ENTD`，vtable 20、表 20、4 个字段）都有实际内容，不是空表。
- 读取路径：`0x103bf2b1c` 取串 `InterfaceData.pbin`（`0x104273149`，18 字节含空）→ `0x103bf3774` 装载（读文件、返回 FlatBuffers 缓冲）→ 以 `0x103bf2afc` 取得根表；随后在全局 `0x105645178` 处建 1 字节对象并挂 vtable `0x104ace958`（+8）与自身引用（+0x20），再把根表的对应结构移动到该全局对象中。因根表无字段，这一搬运没有产生任何 UI 配置项。
- 依据：`InterfaceData.pbin` 字节逐位解码（字段 0）；`0x103bf2afc`（vtable 读取 + 全局挂载）；`0x103bf3774`（文件读入）；`0x103bf2aac`（调用上方并复制）。数据文件位于 `resources/_common/dat/`。
- 边界：读取方 `0x103bf2afc` 只是装载与挂载，未逐指令查全局 `0x105645178` 的消费者；但对象无字段，消费者不会因此得到数据。

#### UI-30 `hud_style` 皮肤命名与时代盾拼接点（第三轮，闭合并取代 UI-11 的未闭合注记）｜已证（引擎 + 数据）
- **规则**：HUD 皮肤材质名 = 文明 `hud_style` 前缀 + 固定后缀，全部在消息回调里以 `std::string` 追加拼接（不是格式串），再经 `0x102a6e2b8(widget, slot, name)` 写进控件材质槽。可核对清单：`widgetui/materials.json` 每个前缀下 21 个面板/底栏材质 + 12 个时代盾材质；62 个非 Gaia 文明的 `CivEmblem<internal_name>` 全部存在。
- **面板与徽章**：`0x103553e08`（0x4bbc）在 tag `CPGI` 分支强转 `widgetuiutils::CollectionMessageIngamePlayerCiv` 后串取 `+0x30`，生成 `CommandPanelCollapsed`/`CommandPanelExtended`（`[hud+0x1c8]` slot 0/1）、`SingleSelectionPanel`/`RecordPanelTableFull`（`[hud+0x1d0]` slot 0/1）；随后串取 `+0x18`，前加 `CivEmblem`（`0x104241e81`）写 `[hud+0x1d8]` slot 0。
- **底栏**：`0x103542c18`（0x1b4，tag 常量 `0x49475043`=`CPGI` 小端）强转同型消息、串取 `+0x30`、追加 `Bottombar`（`0x1042414be`）写控件 slot 0。
- **时代盾**：`0x10362b814`（0x1098，另一条IngamePlayerCiv 回调，入口比较 `[x19+0x108]` 为 5/6/7 时进入）遍历 `[x19+0x110]` 的 0x50 字节项，对每项取盾基名（`eras.json` 的 `ShieldMaterialName`）拼上前缀，再分别追加 `Active`（`0x1040dfb01`）、`Hover`（`0x104242a8a`）、`Normal`（`0x104164306`）写入全局材质名表 `0x105616ab0`（每项 0x18 字节）。同一表在 `0x10362cce8` 启动时用字面量预填 12 条（`ShieldDarkAgeFeudalAgeCastleAgeImperialAge` ×3 状态）。
- **与数据对齐**：`eras.json` 两组：`base`（四个标准时代）与 `antiquity`（Archaic/Civic/Classical/PaphosImperial，对应五套特殊皮肤）；`NameId` 407084–407087 的中文串在 `zh/strings/key-value/key-value-paphos-strings-utf8.txt`（407084 远古时代、407085 市政时代、407086 古典时代、407087 帝王时代）。
- **依据**：`0x103553e08`、`0x103542c18`、`0x10362b814`、`0x10362cce8`、`0x102a6e2b8` 反汇编；`materials.json`、`civilizations.json`、`eras.json`、zh 串文件。
- **边界**：`0x103553e08` 的调用方不在直接 call（经消息派发），未追派发器；`BlankTop/BlankBottom` 由 `0x10354318c` 族处理，未逐条列全。


---

<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V05-C07](07-boundaries-round3.md) · 下一篇：[V06-C01](../v06-audio/01-overview-flow.md)
<!-- r54:nav:end -->
