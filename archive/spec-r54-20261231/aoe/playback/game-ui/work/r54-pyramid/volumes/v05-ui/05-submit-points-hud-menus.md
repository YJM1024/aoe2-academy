<!-- r54:nav:start -->
# P06 §5–§8 五个提交点、常驻 HUD、菜单与叠加层

> r54 金字塔篇文件 · **V05-C05** · 所属卷：[V05　界面与交互](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L1641–L1710（70 行） |
| 原文字节 | 12,731 |
| 本篇原文 sha256 | `73730967d3c0314af24265649ce0ae0c87ddd924dd7d4dc9349f00bc974fbef4` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V05-C04](04-hud-overlays-text.md) · 下一篇：[V05-C06](06-open-items-completeness.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L1641　5. 界面在渲染管线中的五个提交点（与 spec-flow 对齐）
- L1659　6. 对局中常驻界面（HUD），沿用旧终版并逐条保留
- L1683　7. 外围菜单、结算与统计页面（沿用旧 `p1-menus/SPEC-FINAL.md`）
- L1693　8. 状态标记与叠加层（沿用旧 `p1-overlays/SPEC-FINAL.md`，OV-01..13）

<!-- r54:nav:end -->
<!-- r54:src:start -->
### 5. 界面在渲染管线中的五个提交点（与 spec-flow 对齐）

> 本节为对 lead 交叉更正（m00702）的落实：**界面不是「不进后处理链」**。合成前两批画进世界颜色表 SceneRGB（`r+0x698`），随后被合成段采样；只有最终拷贝之后的三批不受雾、色彩、抗锯齿与泛光影响。

| 次序 | 调用点 | 函数 | 写进 | 内容 | 计数清零点 |
|---|---|---|---|---|---|
| 帧内·世界之后·合成之前（I） | `0x1029164c4(hud)`（thunk 取 `[0x105695e20]` 后尾跳 `0x1029164d4`） | 持久覆盖层 | SceneRGB | 顶点缓冲 `[hud+0x7d0]`、计数 `[hud+0x7b4]`、着色程序 `[hud+0x7d8]`=**HUDStatusBars（第二个同名对象）** | 画完立即 |
| 帧内·合成之前（J） | `0x102915eb4(hud,2,0)` → `0x102915f38` | 待画批次两组 | SceneRGB | 计数 `[hud+0x1b8]`/`[hud+0x1bc]`，顶点 `[hud+0x1e0]`/`[hud+0x1e8]`，索引 `[hud+0x1f0]`/`[hud+0x1f8]`，着色程序 `[hud+0x20]`=**HUDTerrainWires**，常量 `[hud+8]`=RGB 表宽高、纹理 `[r+0x6a8]`，各 6×([cnt]>>2) 顶点 | 画完清 `+0x1b8`/`+0x1bc` |
| 拷贝之后（R1） | `0x102915eb4(hud,3,源)` → `0x10291612c` | 线框/线批次 | 当前最终目标 | 计数 `[hud+0x1c0]`，顶点 `[hud+0x200]`，索引 `[hud+0x208]`，着色程序 `[hud+0x28]`=**HUDOverlayWires**，常量 `[hud]`=视口宽高（float），纹理 `[r+0x6a8]` | 画完清 `+0x1c0` |
| 拷贝之后（R2） | `0x102916350` → `0x102916398` | 顶点批次 | 当前最终目标 | 若 `[hud+0x198]≠0`：先把写入量封档（`0x103444130([hud+0x1a8],[hud+0x1a0],[hud+0x198])`），再绑 `[hud+0x1a8]`/`[hud+0x1b0]`、着色程序 `[hud+0x18]`=**HUDStatusBars**、纹理 `[r+0x6a8]`，6×([0x198]>>2) | 画完清 `+0x198` |
| 拷贝之后（R3） | `0x102916240(hud)` | 文字/小部件块落盘 | 不直接画像素 | 44 组，锁定映射缓冲后逐条拷贝 0x30→0x28 字节并提交；本步只把数据写入映射缓冲并提交，真正的绘制由软件端/后续阶段消费 | 成功清 `+0x210` |

- 此外，帧内 M、O 两处由**粒子系统对象** `[0x105695e48]` 提交（`0x102931194(obj,0/1)`，两组索引 `+0xd0+idx*0x18`、顶点 `+0x88/+0x90`、着色程序 `+0x190`）。**第三轮已改判**：该对象不是界面线框，而是**粒子发射器管理器**（见 UI-28）。它画到「当时绑定的目标」：世界开且 AA 未跑时进 Scene/最终目标，AA 跑后绑定 AntiAlias 表。
- 帧开始前的封档：`0x10290c570(r)` 在呈现计数变化时调 `0x10291645c(hud)`，对四处（`+0x1e0/+0x1c8/+0x1b8` → `+0x1e8/+0x1d0/+0x1bc`、`+0x200/+0x1b8/…`、`+0x7d0/+0x7b8/+0x7b4`）各调 `0x103444130` 封档上一帧攒下的几何。
- 依据：`r52-spec-flow/PIPELINE.md` §3.10、§4；`evidence/hud-102915eb4.txt`、`fn-10291612c.txt`、`task2-hud240.txt`。

---

### 6. 对局中常驻界面（HUD），沿用旧终版并逐条保留

以下规则见 `work/p1-spec/p1-hud/SPEC-FINAL.md`（HUD-F-01-01 … HUD-F-11-05），本册全部收录为现行规则，编号不变，证据等级按旧终版标注（数据/反汇编/实拍）。要点复录如下，明细以旧终版与 `REPLAY-CONTROLS-FINAL.md` 为准：

- **坐标与缩放**（HUD-F-01-01..03）：设计空间 3840×2160；1080p 实测倍率 ×0.5；绝对坐标 = 锚点×0.5 + 所属底栏原点（左底栏 (0,873)，右底栏设计 x=516→屏 258，非 JSON 字面 358）。非 1080p、非默认档位未验证。
- **顶栏资源与人口**（HUD-F-02-01..07，resourcepanel.json）：底板 CivAsiaResourcePanel 875×138；五图标 42×42 位于 (7.5,7.5)…(406.5,7.5)；主数值 Font0/34 白 → 17px；Workers 小数字 Font0/32 描边 0.05 黑偏 (16,55)；人口闪烁 PopulationFlash 140×72；Idle 按钮 70×70；AgeUp 141×122、AgeBar ProgressBar 378×52 拉伸、AgeTextLabel Font2/44 四时代串。
- **世界计时与观战信息**（HUD-F-03-01..03，worldtimerpanel.json）：WorldTimer TopLeft(1700,0)；标签 Font3/40 白 描边白；SpectatorsIcon/SpectatorsLabel/GameIDLabel 仅观战或编号出现。
- **上方菜单**（HUD-F-04-01..03，menupanel.json）：CivAsiaMenuPanel 756×276；Techtree 104×104 中心 (166,56)；其余 64×64 中心 x=325/413/500/586/673；文明圆徽 `menu-civ-ico` 无 JSON 依据。
- **小地图**（HUD-F-05-01..03，mappanel.json）：底板 430×206.5；MapView 720×400 中心 (472,216)；图像区 {20,20,696,375}；四功能键 69×69 → 34.5×34.5。
- **通知横幅与事件/聊天框**（HUD-F-06-01..02，notificationpanel.json）：GameNotificationPanel 520×100 @ (1140,110)；event 600×250、chat 600×500、MultiColorTextBox Font3/40 linesize 40 autoscroll。
- **分数榜**（HUD-F-07-01..08，scorepanel.json + 引擎 `0x103636160`）：见 §4 UI-14；行高 max(0.1×s9,3.0)、行间距 max(0.06×s9,2.0)、s9=24@1080p。
- **底部操作栏**（HUD-F-08-01..11，commandpanel.json）：CommandPanel BottomLeft(0,2159) 2246×413；BackgroundRight 设计 x=516；选中卡与四张统计表（`ScoreStatsAnchor`…）；表行距 = 2×linespacer + linesize（`0x102ab164c`）→16.5px；列中心 538/615/692/769/846。
- **回放控件十四个子控件**（HUD-F-09-01..06，replaybuttons.json 与 `REPLAY-CONTROLS-FINAL.md` 第一节）：14 子控件 = 13 Button/CheckBox + 1 DropDown；ClickSound `?button_ui`；七项须替换的材质/拆分键清单见旧终版。
- **皮肤、时代盾与文明**（HUD-F-10-01..04）：见 §3 UI-11/UI-12。
- **装饰条、字体、颜色、文本**（HUD-F-11-01..05）：blanktoppanel/CivAsiaTopbar 1920×54、blankbottompanel/CivAsiaBottombar 1920×73；字号=PointSize×0.5；九宫格 Surround；UIColors.json ColorTables 九组；R19_RTCOL 为拟合取样，不得进正式版。

> 本册新增与旧 HUD 终版的差异：旧终版未给「HUD 对象缓冲与批次」的偏移，本册在 §5 用 spec-flow 的已证偏移补齐；其余结论本轮未逐条复核，保留旧等级。

**旧终版 56 条编号逐条收录清单**（全部按原编号保留，正文见 `work/p1-spec/p1-hud/SPEC-FINAL.md` §1）：坐标与缩放 HUD-F-01-01、HUD-F-01-02、HUD-F-01-03；顶栏资源与人口 HUD-F-02-01、HUD-F-02-02、HUD-F-02-03、HUD-F-02-04、HUD-F-02-05、HUD-F-02-06、HUD-F-02-07；世界计时与观战 HUD-F-03-01、HUD-F-03-02、HUD-F-03-03；上方菜单 HUD-F-04-01、HUD-F-04-02、HUD-F-04-03；小地图 HUD-F-05-01、HUD-F-05-02、HUD-F-05-03；通知与聊天 HUD-F-06-01、HUD-F-06-02、HUD-F-06-03；分数榜 HUD-F-07-01、HUD-F-07-02、HUD-F-07-03、HUD-F-07-04、HUD-F-07-05、HUD-F-07-06、HUD-F-07-07、HUD-F-07-08；底部操作栏与四张统计表 HUD-F-08-01、HUD-F-08-02、HUD-F-08-03、HUD-F-08-04、HUD-F-08-05、HUD-F-08-06、HUD-F-08-07、HUD-F-08-08、HUD-F-08-09、HUD-F-08-10、HUD-F-08-11；回放控件十四个子控件 HUD-F-09-01、HUD-F-09-02、HUD-F-09-03、HUD-F-09-04、HUD-F-09-05、HUD-F-09-06；皮肤、时代盾与文明 HUD-F-10-01、HUD-F-10-02、HUD-F-10-03、HUD-F-10-04；装饰条、字体、颜色、文本 HUD-F-11-01、HUD-F-11-02、HUD-F-11-03、HUD-F-11-04、HUD-F-11-05。

**本机静态复核程度**：对旧终版中出现过的可执行地址对照本机函数起点表，HUD 终版 10 处仅 2 处在本机地址空间命中，菜单终版 21/30、叠加层 3/4 命中——旧终版记的是 Windows 版地址，**不能在本机按地址逐条复证**；分数榜绘制函数 `0x103636160` 本机同址命中，故 HUD-F-07-02..08 的指令级依据有效。其余 HUD 规则保留旧「数据 / 反汇编 / 实拍」等级，标注「未在本机指令级复验」。旧终版 §2 的 9 条更正（分数榜旧行高 0.2×s9 与 0.03×s9 等）仍作废，不得引用。

---

### 7. 外围菜单、结算与统计页面（沿用旧 `p1-menus/SPEC-FINAL.md`）

- **MEN-08（局内主菜单按钮由重建函数按谓词构造）**：`0x1035893a8` 每次刷新先摘掉 `this+0x1c8` 的 13 个旧按钮并销毁，再按谓词从表 A（`0x1059f1258`，步长 0x30，13 项）选下标，经构造器 `0x103589ec8` 建新控件写回。七项实拍对应：退出当前游戏=0（无条件）、统计=2（obj+0x88≠0 或 A+0x89≠0 或 `0x1033888d4()≠0`）、加载游戏=5（`0x102ca2854()`、global+0xd98、obj+0x24==0 组合）、使用 CA 旁观=独立控件 `Background/ButtonSpectateCA`（setter `0x10358a904`，条件未找到）、选项=7（无条件）、重新开始=9（`byte[A+0x91]==0 且 obj+0x24!=1`）、取消=10（无条件）。其余下标（投降、邀请、暂停/恢复、保存、章节、保存并退出）条件见旧终版 §2。
- **MEN-18（统计时间表页自绘画布）**：见 §4 UI-15。
- **MEN-19 / MEN-20（统计页逐列取值器 `0x10334fdb4` 与研究百分比）**：取值索引（军事 0/0x29/1/0x2a/0xa/3；经济 0x25..0x28/0x1c/0x2c/0x20；科技 7/0x11/研究百分比/时代时间；社会 12 或 34、0xd、0x1b、5、0x16）已证；研究百分比 = trunc(100×已完成研究数÷C)，C=`0x103228ee0(player+0x6a0)`，C<1 用占位符；C 的谓词未化简（数据等价 C=B−6），不得当逐字段规范。概览五桶与汇总取值器 `0x10334fd28` 消费端未闭环。
- **MEN-22（选项屏）**：`screenoptions.json` 41 节点、9 OptionsPanel、122 选项条目；类型 65 复选、24 下拉、19 滑杆、14 标题；71 条坐标已推（设计画布 3840×2160），51 条未定；壳层 31 个材质名均有定义；JSON 与 XAML 两套几何，PC 以 XAML 模板为当前；热键页 27 控件由 XAML，坐标未定。
- 旧终版其余数据层结论（主菜单/统计页/选项屏贴图：102 材质串，101 有定义，唯一未定义是占位 None，源缺失 0）沿用。

---

### 8. 状态标记与叠加层（沿用旧 `p1-overlays/SPEC-FINAL.md`，OV-01..13）

- **OV-01 血条显示条件**：设置键 0x50 值 M∈{0,1,2,3}、敌我关系 rel、实体位域 flag、受伤显示窗口共同决定；M=0 不画；M=1 只走选中/本体一路；M=2（默认）己方与盟友受损时、敌方受伤时显示；M=3（总是）己方与盟友始终显示、敌方受伤窗口内显示；rel=0xF 视为不可见。真值表见旧 `FOURTH.md` §2。
- **OV-02 绘制介质**：屏幕空间顶点叠加，着色程序 `HUDStatusBars` 只做顶点色直通（`mov o0,v1`），每条由外框、内芯、按生命比例填充三段四顶点组成。
- **OV-03 几何**：条矩形取实体两组字段之一（M==3 用 `[e+0x5c]/[e+0x54]/[e+0x58]`，其余用 `[e+0x108]/[e+0x100]/[e+0x104]`），经四次 `0x102fb16a4` 投影与界面缩放 `0x102ca1954`/`0x102ca2680` 得 1/32 与 1/4 像素固定点厚度，乘界面放大系数 `[设置+0x16c]` 提交。
- **OV-04 颜色**：填充与底槽取实体字段 `[e+0x638]`、`[e+0x63c]`（256 项运行时颜色表索引），外框透明。
- **OV-05 受击闪条**：`[x19+0x198]∈[0,100]` 且选中/本体一路为真时，在主条右端画比例为其值×0.01 的条，颜色索引 `[0x104d38000+0x160]`，宽 `w28+0xf`、高 `w26+0xe`；受伤显示窗口约 3000 单位（3 秒），字段 `[x19+0x250/0x254/0x258/0x25c]`。
- **OV-06 选中反馈**：原版有独立选中绘制函数（`display_object_selection`、`draw_multi_object_outline`、`draw_object_outline`），几何与触发未恢复（待证）。
- **OV-07 遮挡描边像素公式**：`SpritesSLD_ps` 在 passID==2 时，元数据 2 位编码 ∈{0,2} 且描边模式放行时，取四个对角邻点 alpha≥0.5 的计数，0<count<4 则输出 `OutlineColors[owner]`。
- **OV-08 触发**：`OUTLINE_STATE` 是 `RGE_Sprites::draw` 与 `cacheOutlineState` 的形参，调用者与 DAT `occlusion_mode` 语义未闭合。
- **OV-09 受损层**：`passID==1` 按顶点属性 `v2.x` 受损强度三段权重采样受损图集三通道，加权 clamp 到 0.65 后乘色变暗。
- **OV-10**：受损强度写入者未定位；建筑受损火焰来自 DAT `damageSprites`（25%/50%/75% 三档），触发待证。
- **OV-11**：废墟是独立 `_rubble_` 精灵（drawLevel 6），`_destruction_` 为 drawLevel 20。
- **OV-12/13**：原版 `DoDrawRangeIndicator`、`SetGatherPointForSelected` 存在但体与几何未恢复；CA overlay 顺序 HealthBar → SelectionOutline → ConversionHint → RangeCircle → GatherPoint（仅参考）。
- **OV-01..OV-13 逐条编号**：OV-01、OV-02、OV-03、OV-04、OV-05、OV-06、OV-07、OV-08、OV-09、OV-10、OV-11、OV-12、OV-13（前者为原编号，未增删）。OV-02 的程序（`HUDStatusBars`）常量与顶点着色器已在 §4 UI-19 补全；界面侧另两条线（`HUDOverlayWires`、`HUDTerrainWires`）与 `HUDIcons`、`MouseIcon` 同在 UI-18/UI-19 补齐。

---

<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V05-C04](04-hud-overlays-text.md) · 下一篇：[V05-C06](06-open-items-completeness.md)
<!-- r54:nav:end -->
