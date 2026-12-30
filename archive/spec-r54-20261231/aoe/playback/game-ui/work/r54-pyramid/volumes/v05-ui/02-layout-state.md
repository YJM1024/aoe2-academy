<!-- r54:nav:start -->
# P06 §2 布局数学与 §3 状态、材质

> r54 金字塔篇文件 · **V05-C02** · 所属卷：[V05　界面与交互](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L1503–L1549（47 行） |
| 原文字节 | 8,335 |
| 本篇原文 sha256 | `f482b91ef34416f468292b267baace07e2f23d8fe8c259a0713e6128cec5fc5b` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V05-C01](01-overview-parser.md) · 下一篇：[V05-C03](03-text-widgets.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L1503　2. 布局数学（已证：引擎）
- L1505　UI-06 对齐枚举与换算｜已证（引擎）
- L1511　UI-07 运行时位置与尺寸副本｜已证（引擎）
- L1515　UI-08 视口与绘制前准备｜已证（引擎）
- L1519　UI-09 裁剪｜已证（引擎，部分）
- L1525　3. 状态与材质
- L1527　UI-10 状态材质表｜已证（数据 + 引擎）
- L1532　UI-11 文明皮肤 `hud_style`｜已证（数据 + 引擎），拼接点**第三轮闭合**
- L1542　UI-12 五套特殊时代名皮肤｜已证（数据 + 引擎）

<!-- r54:nav:end -->
<!-- r54:src:start -->
### 2. 布局数学（已证：引擎）

#### UI-06 对齐枚举与换算｜已证（引擎）
- 规则：控件锚点对齐枚举存控件记录 `+0x28`，由解析器 `0x102a8e3a0–0x102a8e5a0` 把字符串字面量转成枚举、`0x102a8e800` 可读回：1=TopLeft、2=TopCentre、3=TopRight、4=CentreLeft、5=CentreCentre、6=CentreRight、7=BottomLeft、8=BottomCentre、9=BottomRight。同段读取 `+0x2c`=x、`+0x30`=y、`+0x34`=w、`+0x38`=h（float）。对照 `widgetui/*.json` 见同名 `alignment` 字段（旧规范 HTML-F-01-03 记录的 `BottomLeft`/`TopRight` 等即此枚举）。
- 换算函数 `0x102a9028c–0x102a90390` 输入锚点 (x,y)、尺寸 (w,h)、枚举，输出左上角偏移：1=(x,y)；2=(x−w/2,y)；3=(x−w,y)；4=(x,y−h/2)；5=(x−w/2,y−h/2)；6=(x−w,y−h/2)；7=(x,y−h)；8=(x−w/2,y−h)；9=(x−w,y−h)。
- 调用方 `0x102a6a760`（位于 Anchor 类 vtable `0x1049cfa90` 槽 11）：先读控件局部偏移 `+0x380/+0x384` 与枚举 `+0x388`，再经虚表 `+0x58` 取父矩形，把「对齐偏移 + 局部偏移」加到父左上角上。另一分支 `0x102a6a6e0` 同样按 1..9 分类，输入带父尺寸。
- 依据：R47 `r47/hud-next/REPORT.md` §2.1–2.2；`0x102a8e3a0`、`0x102a9028c`、`0x102a6a760` 反汇编。

#### UI-07 运行时位置与尺寸副本｜已证（引擎）
- 规则：控件 `+0x38/+0x3c` 是运行时位置（float 对 x、y），由布局函数 `0x102a836b0–0x102a8378c` 写入 `+0x38/+0x40/+0x44` 并置脏标志 `+0x2e8=1`；`+0x54/+0x58` 是尺寸副本。对齐换算以 `+0x38` 为输入输出的位置字段，两者在 §2 的链路中互为「算好的屏幕位置 / 供绘制用的当前矩形」。
- 依据：R47/R48 已证结论（`r48/hud-next2/SUMMARY-TO-LEAD.md`）；`0x102a836b0`、`0x102a6e73c`（vtable `+0x58` 的 setter，写 `+0x54/+0x58`）反汇编。

#### UI-08 视口与绘制前准备｜已证（引擎）
- 规则：通用绘制入口 `0x102a781d8`（基类 vtable 槽 32，另见 Button 的 `0x102a7e6b8`）在每帧对每个控件先写脏/已绘制标志 `+0x2e8=1`，再依次调 `0x102a713a8`（读 ViewPort 的 xorigin/yorigin/width/height/alignment，调 `0x102a6fdf4` 把矩形写入 `+0x38` 等，并把子控件外框算好）、`0x102a72ae8`（KeyFocusBoundsOffset）、`0x102a72344`（Image、noclip、imageNoClip 读取）。随后按 `ZPlaneLocalOffset`、`ZPlane` 等键做排序与裁剪判定，再绘制自身图像与子控件。
- 依据：`0x102a781d8` 反汇编（b31 记录）、`fn_str_widgetui.pkl`（该函数引用 ZPlane、ZPlaneLocalOffset、ClickSound、BlockFocus、DisableFocus、MouseoverSound 等串）。

#### UI-09 裁剪｜已证（引擎，部分）
- 规则：控件有裁剪区域概念（键 `Clipped`、`ClippingOverride`、`noclip`/`imageNoClip`、`RenderNoClip`）。命令面板的 `Clipped` 计算 `0x103554328`：`s0 = rect.x + rect.w − [obj+0x73c]`（`xclip`，构造时从 JSON 读入存 `+0x73c`），写入 `Clipped[+0x54]` 与 `[+0x58]`。绘制期该裁剪值如何参与像素裁切尚未闭合（[U]）。
- 依据：R47 报告 §2.4；`0x103554328–0x103554360`。

---

### 3. 状态与材质

#### UI-10 状态材质表｜已证（数据 + 引擎）
- 规则：控件用 `StateMaterials` 映射「用户状态/交互状态」到材质名，键形如 `StateNormal`、`StateHover`、`StatePressed`、`StateDisabled`、`StateChecked*`、`StateUnchecked*`、`StateSemichecked*`、`StateActive` 与 `UserStates`/`UserState%d`（字符串 `0x1041896ce`、`0x1041896d9`）。`0x102a6dbf4` 负责按 UserState 索引取对应材质（变体索引写控件记录）。
- 数据：`StateMaterials` 在全部文件中出现 5620 次，`StateNormal` 4115、`StateDisabled` 1999、`StateHover` 926、`StatePressed` 909 等；`UserStates`/`UserState%d` 见 `0x1041896ce`。
- 依据：`data/widgetui-json-inventory.json` `keys`；`fn_str_widgetui.pkl`；`0x102a6dbf4`。

#### UI-11 文明皮肤 `hud_style`｜已证（数据 + 引擎），拼接点**第三轮闭合**
- 规则：63 个文明的 `civilizations.json` 全带 `hud_style`，共 **16 套**（CivWest、CivAsia、CivMedi、CivOrie、CivNord、CivNomad、CivMeso、CivAnde、CivSlav、CivAfri、CivSeas、CivGreek、CivPersian、CivMacedonian、CivPuru、CivThracian）。每套 21 张同名图集材质 + 12 张时代盾（4 时代 × Active/Hover/Normal）。
- **拼接点（第三轮新证）**：材质名不是格式串拼出，而是「`hud_style` 串 + 固定后缀」逐段拷贝：
  - **面板名**：`0x103553e08`（HUD 的 IngamePlayerCiv 消息回调，0x4bbc 字节）把消息对象（RTTI `widgetuiutils::CollectionMessageIngamePlayerCiv`）强转后，取 `+0x30` 的字符串（皮肤前缀）后追加固定后缀、经 `0x102a6e2b8(widget, slot, name)` 写入控件：`CommandPanelCollapsed`（slot 0，`[hud+0x1c8]`）、`CommandPanelExtended`（slot 1，同控件）、`SingleSelectionPanel`（slot 0，`[hud+0x1d0]`）、`RecordPanelTableFull`（slot 1，同控件）；同一函数再取消息 `+0x18` 的字符串（文明内部名）前加 `CivEmblem` 写入 `[hud+0x1d8]`（即 `CivEmblem<文明名>`）。
  - **底栏名**：`0x103542c18`（另一消息回调，tag `CPGI`）同样强转该消息、取 `+0x30` 前缀并追加 `Bottombar`，写控件 slot 0。`BlankTop`/`BlankBottom` 由 `0x10354318c` 族在菜单/顶栏控件上作同类处理。
  - **时代盾名**：`0x10362b814`（0x1098 字节，IngamePlayerCiv 消息回调）取消息 `+0x30` 前缀，与 `+0x10`（面板标签串）和 `[控件+0x110]` 列表中每个时代项的盾基名（来自 `eras.json` 的 `ShieldMaterialName`，如 `ShieldDarkAge`）拼接，再分别追加 `Active`（`0x1040dfb01`）、`Hover`（`0x104242a8a`）、`Normal`（`0x104164306`）三种状态后缀，结果写入全局表 `0x105616ab0`（每项 0x18 字节、每时代三项）；该表由 `0x10362cce8` 在初始化时以同一批字面串预填（`ShieldDarkAge/FeudalAge/CastleAge/ImperialAge` × Active/Hover/Normal 共 12 条），供无文明消息时兜底。
  - **数据侧核对**：`widgetui/materials.json` 中 16 个前缀各有 12 张 `…Shield…` 材质与 21 张面板/底栏材质；62 个非 Gaia 文明的 `internal_name` 与 `CivEmblem<名>` 一一对应（Gaia 无徽章）。`icon` 等引用里只直接出现 `CivAsia…` 是编辑器默认皮肤，其余皮肤都由运行期前缀拼接得到。
- 时代盾选择函数 `0x10362cce8` / `0x10362c4a4`：`[x19+0x294]`（当前时代 float）×3 取整选该时代三项，分别以 state 1/2/3/5 写入控件；`[x19+0x298]`（升级进度）clamp [0,1] 写入控件 `+0x390` → AgeBar 进度。
- 依据：`0x103553e08`（`0x103554ba4` 强转、`0x103554d0c`/`0x103554e60`/`0x103554f4c`/`0x103554fd0`/`0x103555038` 五处拼名）、`0x103542c18`（`0x103542c88` 起）、`0x10362b814`（`0x10362ba98`、`0x10362bb40`、`0x10362bcdc`、`0x10362bd00`、`0x10362be34`、`0x10362bfa4`）、`0x10362cce8`（预填表）、`0x102a6e2b8`（材质槽写入）；`materials.json`、`civilizations.json`、`eras.json`。

#### UI-12 五套特殊时代名皮肤｜已证（数据 + 引擎）
- 规则：Greek/Macedonian/Persian/Puru/Thracian 五套皮肤的时代名不是标准四时代，而是 `Archaic`/`Civic`/`Classical`/`PaphosImperial`（材质名 `CivGreekShieldArchaicAgeActive` 等，4 时代 ×3 状态）；其余 11 套为标准 `DarkAge/FeudalAge/CastleAge/ImperialAge`。
- 取法（第三轮闭合）：盾基名不在代码里写死，按时代编号从 `eras.json` 的年龄表取 `ShieldMaterialName`（`base` 组：ShieldDarkAge/FeudalAge/CastleAge/ImperialAge；`antiquity` 组：ShieldArchaicAge/ShieldCivicAge/ShieldClassicalAge/ShieldPaphosImperialAge），运行时由 `0x10362b814` 把文明 `hud_style` 前缀 + 该基名 + 状态后缀拼成完整材质名（见 UI-11 拼接点）。
- 中文显示（第三轮闭合）：`zh/strings/key-value/key-value-paphos-strings-utf8.txt` 有对应串：407084 远古时代、407085 市政时代、407086 古典时代、407087 帝王时代（`eras.json` 的 `NameId` 字段与之一一对应）。
- 依据：`eras.json`（`Ages[].NameId` / `ShieldMaterialName` / `TechTreeIconMaterialName`）、`materials.json` 的 5 套特殊盾名 60 个、`zh` 的 key-value 串。

---

<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V05-C01](01-overview-parser.md) · 下一篇：[V05-C03](03-text-widgets.md)
<!-- r54:nav:end -->
