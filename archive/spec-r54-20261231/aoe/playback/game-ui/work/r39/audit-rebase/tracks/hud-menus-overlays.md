# 界面·菜单·叠加层 · 逻辑一致性核对（R39 基线重定位）

- 口径：以当前正式默认（无 URL 开关）为准；ALIGNED/PARTIAL 默认生效，OPTIN 仅显式开关，ABSENT 缺失，CONFLICT 默认与规范相反或启用拟合项，UNPROVEN 规范未解/静态不可判。
- 方法：只读静态核对；未改 `public/`，未启动浏览器或游戏。
- 规则来源：`work/p1-spec/p1-hud/`、`work/p1-spec/p1-menus/`、`work/p1-spec/p1-overlays/`。

## 统计

| 一致 | 部分 | 未实现 | 冲突 | 未证 | 仅开关 | 合计 |
|---:|---:|---:|---:|---:|---:|---:|
| 16 | 32 | 13 | 6 | 8 | 0 | 75 |

## 冲突（默认与规范相反/启用拟合项）（6 条）

| 编号 | 规范陈述 | 实现位置 | 差距/未解 |
|---|---|---|---|
| HUD-F-04-03 | menu-civ-ico 文明圆徽在 menupanel.json 中不存在，属网页就地拟合、无引擎依据；应改为 Techtree 按钮材质。 | public/index.html:44 | 默认启用了规范明示无依据的拟合元素；应换 IconsMenuTechtree（按文明）。 |
| HUD-F-06-03 | 实拍事件框约 [20..318]×[152..267]、聊天 [20..318]×[303..543]，高度随行数伸缩；伸缩与条数规则未解；当前网页取最近 5/6 条、行高 21.4/22，属拟合。 | public/app.js:2766;public/app.js:2767;public/app.js:2769;public/app.js:2770 | 伸缩/条数规则规范未解；默认启用了规范明示的拟合常量。 |
| HUD-F-09-06 | Disabled 与 StateGroupActive 触发时机、四速度键倍率、按钮提示词义均无引擎依据；不得据实拍拟合补写。 | public/index.html:99;public/index.html:100;public/index.html:101;public/index.html:102;public/app.js:3074 | 规范未解；默认启用拟合倍率与自拟提示词，禁止据实拍补写却已补。 |
| HUD-F-11-01 | blanktoppanel 图像 1920×54 CivAsiaTopbar、blankbottompanel 1920×73 CivAsiaBottombar；普通对局不显示（状态由引擎控制）。 | public/index.html:14;public/index.html:15;public/app.js:62;public/app.css:216;public/app.css:217 | 默认显示规范说不显示的装饰条，且高度为 26/37（半幅 tiled）非图像 54/73。 |
| MEN-06 | 局内主菜单唯一入口是「菜单」按钮与 Esc（MENU 默认键 F10，Esc 为关闭键）；原版默认可用。 | public/app.js:4294;public/app.js:4485;public/app.js:3158-3161;public/app.js:4424 | 默认关闭原版功能；修复候选已备（?mainmenu=0 可回退），待下一轮晋升 |
| OV-04 | 填充与底槽取实体字段 [e+0x638]/[e+0x63c]（256 项运行时颜色表索引），外框透明。 | public/app.js:1480;public/app.js:1540;public/app.js:1535 | 运行时 256 色表未接入；默认用实拍拟合三色，违背「以原版为准」；其余玩家色跳过。 |

## 未实现（13 条）

| 编号 | 规范陈述 | 实现位置 | 差距/未解 |
|---|---|---|---|
| HUD-F-02-03 | 每个图标下 Workers 小数字（Font0/32 白描边 0.05 黑，偏移 16,55），人口下为村民数。 | 未找到（仅 public/app.js:2609 字段表） | Workers 计数与 IdleWorkers 文本全局未绘制。 |
| HUD-F-02-04 | PopulationFlash：FlatColorWithAlpha(1,1,0,0.7) 140×72，CentreLeft(900,60)；Population 两状态；触发条件未解。 | 未找到 | 规范未解（触发条件）；实现未画闪烁。 |
| HUD-F-03-02 | SpectatorsIcon TopLeft(0,64) 500×49 图像 {0,2,48,32}；SpectatorsLabel/GameIDLabel Font3/40 白，仅观战/游戏编号出现。 | 未找到 | 观战图标、观战文本、游戏编号全部未实现。 |
| HUD-F-07-03 | 行高 = max(0.1×s9,3.0)，行间距 = max(0.06×s9,2.0)；可用高由 s9 减行高/行间距得出。 | 未找到（public/app.js:2325 SB 仅有 top/pitch 常量；public/app.js:2375-2402 drawScoreList） | 公式未实现；仅固定 pitch |
| HUD-F-07-05 | 每条玩家记录 0x38 字节：玩家号 ≤1 或 ≥玩家总数跳过；分数为有符号 32 位；分数转字符串右对齐，文字宽+8 设计 px 自右缘起减。 | 未找到（public/app.js:2342-2353 scoreboardRows 无此过滤） | 跳过规则、右对齐偏移与记录结构未实现 |
| HUD-F-07-07 | 两支进度条（0x103636b40）x 取分数游标 −6/−4，y 取行内位置 +12/+8，参数取行高/行间距并各加 0.5×可用高/间距。 | 未找到（public/app.js:2375-2402 无进度条） | 进度条公式未实现（规范半解） |
| HUD-F-08-04 | 四张统计表锚点 ScoreStatsAnchor/Overview/Economy/Military：HeaderAnchor(33,84)+ListBox(33,116) 1190×262，linesize 30、li | 未找到（public/app.js:2294 只画得分表） | 四张统计表（概述/经济/军事及切换）未实现。 |
| HUD-F-08-10 | 其余按钮 CivEmblem TopLeft(403,93) 450×280；ButtonCollapse (1253,48) 38×51；ButtonExpand (1256,48) 38×50。 | 未找到 | 三个控件未实现。 |
| HUD-F-10-02 | 盾选择函数 0x10362cce8/0x10362c4a4：当前时代×3 取该时代三项写 state 1/2/3/5；升级进度 clamp [0,1] 写 +0x390→AgeBar 进度。 | 未找到（public/app.js:2786 ageBarState 仅返回标签与进度） | 盾随时代三态与 AgeBar 进度均未实现。 |
| HUD-F-10-03 | 五套皮肤（Greek/Macedonian/Persian/Puru/Thracian）时代名为 Archaic/Civic/Classical/PaphosImperial，不能拼 Shield<Age>Age，须按皮 | public/app.js:8;public/app.js:145 | 五套特殊皮肤时代名未实现。 |
| MEN-18 | 时间表页 TimeLine 是 CPU 自绘 RGBA 画布 1884×1096 设计，挂 Image (680,0)，实拍 942×548 @ (332.5,281)；含玩家人口带、世界人口曲线、事件（奇观/战斗/时代 | public/app.js:3733;public/app.js:3741;public/app.js:3751;public/app.js:3794 | 统计链数据缺失（规范未定写入方/采样步长）；时间表未实现。 |
| OV-07 | SpritesSLD_ps passID==2 时，元数据 2 位编码∈{0,2} 且描边门控放行，取四对角邻点 alpha≥0.5 的计数，0<count<4 则输出 OutlineColors[owner]。 | 未找到 | 无功能；触发门控本身规范未恢复（OV-08）。 |
| OV-09 | 受损层：passID==1 按顶点 v2.x 的受损强度三段权重采样受损图集三通道，加权 clamp 到 0.65 后乘色变暗。 | public/app.js:4146;public/app.js:4148;public/app.js:2027 | damage 层未实现（SP-13）。 |

## 部分实现（32 条）

| 编号 | 规范陈述 | 实现位置 | 差距/未解 |
|---|---|---|---|
| HUD-F-02-01 | 资源面板 875×138 于 (0,0)；五图标 42×42，左上 x=7.5/107.5/207.5/307.5/406.5、y=7.5；材质 ResourceWood/Food/Gold/Stone/Populati | public/index.html:18;public/index.html:20;public/index.html:24;public/app.css:20 | 人口图标 top 9 与规范 7.5 差 1.5px；title 用中文非 Help 编号 42011 等。 |
| HUD-F-02-05 | 闲置按钮 Idle 70×70→(522.5,11) 35×35，材质 IdleVillager{Normal,Hover,Active,Disabled}；IdleWorkers 计数未绘制。 | public/index.html:33;public/app.css:29 | 缺计数与四态；规范指出 IdleWorkers 未绘制。 |
| HUD-F-02-06 | AgeUp 141×122→(529,11) 70.5×61；AgeBar ProgressBar (625,14.5) 189×26；AgeTextLabel Font2/44→22px 白描边 0.05 黑。 | public/index.html:31;public/app.css:26;public/app.js:2753 | 缺 AgeUp 按钮与 AgeBar；top 15.5 vs 14.5；无 0.05 黑描边。 |
| HUD-F-04-01 | 菜单底板 CivAsiaMenuPanel 378×138 于 (1542,0)；六按钮：Techtree 52×52 于 (1599,2) 材质 IconsMenuTechtreeAztecs*，其余五个 32×32  | public/index.html:43;public/index.html:44;public/index.html:46;public/app.css:37 | Techtree 槽位材质错误（HUD-F-04-03）；五键无 Hover/Active/Disabled。 |
| HUD-F-04-02 | 上方六键提示键：完整科技树 / 任务(IDS_GAME_BUTTON_GOTO_GATHER_POINT) / 聊天 / 外交 / 设置 / 菜单。 | public/index.html:44;public/index.html:46;public/index.html:48;public/index.html:49;public/index.html:50 | 文案非原文（任务→目标，附「（装饰）」；无完整科技树）。 |
| HUD-F-06-01 | GameNotificationPanel TopLeft(1140,110) 520×100→(570,55) 260×50；DefeatAnchor 玩家色方块 PlayerCivIcon 37.5、ButtonPl | public/index.html:131;public/app.css:153;public/app.css:154;public/app.js:2875 | 缺 DefeatAnchor 图标与 ObjectiveText；显示窗口 120 帧为拟合（app.js:2645）。 |
| HUD-F-06-02 | 通知面板事件框 600×250→(20,152.5) 300×125、聊天框 600×500→(20,302.5) 300×250；文本框 inset 10→(25,157.5)/(25,307.5)；Font3/40→ | public/index.html:53;public/index.html:57;public/app.css:42;public/app.css:53;public/app.js:2766 | 行距 22 vs 20；字色未取默认 (57,28,27)；无自动滚动；同时显示自加时间戳。 |
| HUD-F-07-01 | scorepanel.json 只有 Background（BlackPanel 400×400，BottomRight(3840,1800)→[1720..1920]×[700..900]）与 FontsHolder（ | public/index.html:66;public/app.js:166-175;public/app.js:2361-2374;public/app.js:2774 | 底板实测 356×213@(1564,683) 拟合，非 JSON BottomRight 200×200；FontsHolder 字体未接入 |
| HUD-F-07-02 | 行由引擎函数 0x103636160 绘制，字体取 Font3/48→24px（s9 为行步进）。 | public/app.js:166-175;public/app.js:2375-2402 | 字体仍为拟合 bucket，非 Font3/48 24px；行步进非 s9 公式 |
| HUD-F-07-04 | 实拍 8 行行带 y 693–715/717–739/…/861–879，行带顶差 24px（s9=24）；暗底实测 [1564,685,354,188] 贴小地图上缘 873、右缘≈1909。 | public/app.js:174;public/app.js:2325;public/app.js:2369-2374 | 底板与行带仍为实拍测量值，非规范值 |
| HUD-F-07-06 | 行内顺序：年龄图标（age 夹 0..3，StatIconsAge1..4）→名字（"Icon" 替换）→分数→状态图标（EyeIcon/MPIcon*/ScorePanelRelic 与机制位）。 | public/app.js:2325-2330;public/app.js:2375-2402 | 行内顺序与规范不符；状态图标与玩家数上限函数未实现 |
| HUD-F-08-02 | BackgroundLeft 两态=CivAsiaCommandPanelCollapsed/Extended；BackgroundRight 两态=CivAsiaSingleSelectionPanel/CivAsia | public/index.html:82;public/index.html:121;public/index.html:118;public/app.js:145;public/app.js:4025;public/a | Extended 选中态未实现；14 套皮肤贴图缺失统一回落 afri。 |
| HUD-F-08-03 | 选中卡：ObjectName、ObjectImage (293,938) 60×60、HP/Charge 条、ObjectHealth、22 个 StatIcon、OwnerNameCulture/Stance、Stat | public/app.js:2520;public/app.js:2529;public/app.js:2542;public/app.js:2545;public/app.css:12 | 缺 22 状态图标、StatusLabel、Charge/Progress、Stance/Culture 等；选中卡默认为简化子集。 |
| HUD-F-08-05 | 表头 FontIndex 2/32 色 (57,28,27)；首列 Label 420×30 左对齐 TextOffset x=10；其余列宽 154（Military 110）居中；列宽数组 得分 [30,30,30, | public/app.js:2302;public/app.js:2306;public/app.css:185 | 列宽数组未接入；仅得分表表头存在；概述/经济/军事的列名与列宽无实现。 |
| HUD-F-08-06 | 四表中文列名：得分 得分总计/军事/经济/科技/社会；概述 人口/村民/闲置/军事/击杀数/死亡数；经济 食物/木材/黄金/石料/村民/圣物；军事 步兵/远程/骑兵/攻城/骑射手/船舰/僧侣。 | public/app.js:2303;public/app.js:2307 | 仅四张表的得分表列名存在。 |
| HUD-F-08-09 | 前四列各 30 设计 px（共 60px）承载文明、时代、玩家色号、心形状态四小图标；名字列起点 334.5，实拍墨迹 x≈355；名字列约 20px 左内边距与表头 16px 偏移未解。 | public/app.css:188;public/app.css:189;public/app.css:190;public/app.js:2312 | 缺第 4 个状态图标；名字列内边距与表头偏移规范未解。 |
| HUD-F-08-11 | 结论：记录表行距 16.5px 有引擎依据；drawRecordTable 的 RTFIT 组与默认组常量均按实拍拟合，应以 JSON 列宽+行距公式+已知列中心重算，不得继续沿用。 | public/app.js:2257-2264;public/app.js:2288;public/app.js:2308 | 除行距外的默认常量仍为拟合，应按 JSON 列宽+已知列中心重算 |
| HUD-F-09-02 | 逐控件 1080p 左上坐标、尺寸、素材基名、状态数见 REPLAY-CONTROLS-FINAL §1；StateGroupActive 与 Pressed 同图。 | public/index.html:87;public/index.html:92;public/index.html:95;public/index.html:97;public/index.html:104;publ | 缺 Disabled 与 StateGroupActive；状态时机规范未解（HUD-F-09-06）。 |
| HUD-F-09-03 | WatchPlayer：值区三片 DropDown{Left,Mid,Right}Value 三态；下箭头 Closed/Open 组；ValueBox 343×41→171.5×20.5 于 (22.5,922)；按钮 | public/index.html:83;public/app.css:86;public/app.css:94;public/app.css:96 | 无下拉子列表/ListBox/ScrollBar；三片与箭头仅 Normal；玩家名显示为自加标签。 |
| HUD-F-09-04 | 全部按钮 ClickSound=?button_ui（复选框无）；帮助键 300388(统计切换)/300321(全部可见)/300106/300107(上/下一章)/300108–300113(Restart/Paus | public/index.html:87;public/app.js:3111;public/index.html:92;public/audio-voice.js:116 | 帮助文本未由 300105–300113/300321/300388 原文表驱动。 |
| HUD-F-09-05 | 必须替换七项：Restart→PreviousChapter*；Slow→PlayChapter*；统计键→MinimapFilterAll*；复选框用 Checked/Unchecked×Normal/Hover；Pa | public/index.html:95;public/index.html:99;public/index.html:104;public/index.html:125;public/index.html:97;pub | 七项中六项已落实；默认皮肤按 hud_style 仅部分实现。 |
| HUD-F-10-01 | 63 文明 civilizations.json 全带 hud_style（16 套）；每套 21 张图集材质 + 12 张时代盾（4 时代×Active/Hover/Normal）。 | public/app.js:144;public/app.js:141;public/app.js:145;public/app.js:146 | 16 套皮肤与 12 张时代盾贴图只有 2 套可用；时代盾未绘制。 |
| HUD-F-11-03 | 九宫格 Surround 九片各 22×22→角 11×11；三组 BlackPanel_*（通知/事件/聊天/分数）、ListBox*、Objectives*。 | public/app.js:180;public/app.js:187;public/app.js:192;public/app.css:44 | 仅 BlackPanel_* 一组九宫格；ListBox*/Objectives* 未用；分数榜无九宫。 |
| MEN-08 | dialogingamemenu 按钮每次刷新由重建函数 0x1035893a8 按谓词选表 A（13 项）：退出/选项/取消无条件；统计 w22≠0；加载 w25≠0；重新开始 byte[A+0x91]==0 且 ob | public/app.js:4315;public/app.js:4329;public/app.js:4331;public/app.js:4452 | 条件字段无来源，谓词仅占位；CA 条件未定名（规范未定）。 |
| MEN-19 | 统计页逐列取值：军事 0/0x29/1/0x2a/0xa/3；经济 0x25..0x28/0x1c/0x2c 与 0x20；科技 7/0x11/研究百分比/时代时间；社会 12 或 34（模式==1 取 12 否则 34 | public/app.js:3556;public/app.js:3599;public/app.js:3606;public/app.js:3608 | 模式字段缺失，首列以 0 占位；表头未按模式改；概览五桶未闭环。 |
| MEN-20 | 研究百分比 = trunc(100×已完成研究数 ÷ C)，C=0x103228ee0(player+0x6a0)，C<1 用占位符；C 谓词未化简，数据等价 B−6（8/8 吻合），非逐字段推导。 | public/app.js:3599;public/app.js:3794;scripts/extract-hud-extra.mjs:51;scripts/extract-hud-extra.mjs:117 | 分母完整谓词规范未闭环；采用数据等价写法。 |
| MEN-22 | 选项屏：5 页签（界面30/图像28/音频33/游戏31/热键0，共 122 项）；复选框65/下拉24/滑杆19/标题14；页签 500×180 于 x=525/975/1425/1875/2325；底部 Confir | public/mainmenu/options/options-data.js:1;public/mainmenu/options/options.js:9;public/mainmenu/options/options | 51 项未定坐标按近似堆叠；未按 XAML 模板精确布局；热键页数据来自另取 hotkeys.json。 |
| OV-01 | 血条显示由设置键 0x50 的值 M∈{0,1,2,3}、敌我关系 rel、实体位域 flag、受伤显示窗口共同决定（完整真值表 FOURTH §2）；rel=0xF 不可见；M=0 不画。 | public/app.js:1471;public/app.js:1494;public/app.js:1500;public/app.js:4090 | M 数值→模式映射未证；flag/普通单位选中路未还原；实现真值表为语义近似。 |
| OV-02 | 血条为屏幕空间顶点叠加：HUDStatusBars 只做顶点色直通；每条由外框、内芯、按生命比例填充三段四顶点组成。 | public/app.js:1569;public/app.js:1572;public/app.js:1575 | 缺独立外框与底槽两段色；颜色/厚度取自近似。 |
| OV-03 | 条矩形取实体两组字段之一（M==3 用 [e+0x5c]/[e+0x54]/[e+0x58]，其余用 [e+0x108]/[e+0x100]/[e+0x104]），经四次投影与界面缩放得 1/32 与 1/4 像素固定点 | public/app.js:1482;public/app.js:1516;public/app.js:1519;public/app.js:1523 | 位置/高度为暂定；无 z 通道；未按 M 分支取两套 extent 字段；UI 缩放运行期读值未证。 |
| OV-05 | 受击闪条：[x19+0x198]∈[0,100] 且选中/本体一路为真时，在主条右端画比例×0.01 的条，颜色索引 [0x104d38000+0x160]，宽 w28+0xf、高 w26+0xe；受伤窗口约 3000  | public/app.js:1581;public/app.js:1583;public/app.js:1585;public/app.js:1560;public/app.js:4561 | 默认无闪光值来源→不绘制；颜色/几何暂定；规范 OV-05 的右端描述已被 R30-HP 修正。 |
| OV-13 | CA 参照：overlay 顺序 HealthBar → SelectionOutline → ConversionHint → RangeCircle → GatherPoint。 | public/app.js:2049;public/app.js:2054 | 仅有血条一层；其余四类叠加不存在，顺序无法体现。 |

## 未证（规范未解或静态不可判）（8 条）

| 编号 | 规范陈述 | 实现位置 | 差距/未解 |
|---|---|---|---|
| HUD-F-02-07 | 时代盾按 hud_style＋当前时代取三态材质，升级进度驱动 AgeBar（材质名拼接点、AgeBar 像素换算未解）。 | 未找到（public/app.css:27 注明已删除） | 规范未解；实现缺失。 |
| HUD-F-03-03 | 网页自加 #clock-state/#clock-frame/#clock-speed/#clock-interp 非原版，不计入 HUD 复刻；计时文本是否带速度后缀未解。 | public/index.html:39;public/app.css:175;public/app.js:2764;public/app.js:2335 | 规范未解（计时是否带速度后缀、更新节拍）；后缀来自实拍/原始选项，无引擎依据。 |
| HUD-F-10-04 | hud_style 字符串→材质名前缀的拼接点/运行时查表方式未定位（推断）。 | public/app.js:145 | 规范未解；实现查表为推断。 |
| HUD-F-11-05 | 提示文本 40 个数字 Help 与 33 个 IDS_ 文本已解（playback/ui/evidence/i18n-keys.json）。 | public/index.html:46;public/index.html:48;public/index.html:49;public/index.html:50 | 未核对全部 73 条原文；多处可见文案与原文不同。 |
| OV-06 | 原版有独立选中绘制函数（display_object_selection/draw_multi_object_outline/draw_object_outline 等），几何与触发未恢复；参考中只有血条级反馈；网页自造 | public/app.js:2018;public/app.js:1553 | 规范未解；原版选中轮廓/名字牌未实现（金环已删）。 |
| OV-08 | 描边触发（待验证）：OUTLINE_STATE 由 RGE_Sprites::draw 传入，调用者未找到；DAT occlusion_mode 多值语义未证实。 | 未找到 | 规范未解（触发条件）。 |
| OV-10 | 受损强度写入者未定位；建筑受损火焰来自 DAT damageSprites（25%/50%/75% 三档），触发待证。 | public/app.js:4068;public/app.js:4070;public/app.js:1953 | 规范未解；默认关闭，仅试验开关 ?flm=1。 |
| OV-12 | 原版有 DoDrawRangeIndicator、SetGatherPointForSelected 等符号，但函数体与几何未恢复；CA 的 RangeCircleDrawer/GatherPointDrawer 可参照 | 未找到 | 规范未解；默认无射程圈、集结点。 |

## 零风险（一致）清单（16 条）

HUD-F-01-01、HUD-F-01-02、HUD-F-01-03、HUD-F-02-02、HUD-F-03-01、HUD-F-05-01、HUD-F-05-02、HUD-F-05-03、HUD-F-07-08、HUD-F-08-01、HUD-F-08-07、HUD-F-08-08、HUD-F-09-01、HUD-F-11-02、HUD-F-11-04、OV-11

## 本轮改判说明（R38 → R39 正式默认 `b666a33d`）

- **HUD-F-07-01 → PARTIAL**：规范§1.7；R38-PLAYERLIST 默认开（SCORELIST）：#score-panel 取消 hidden，drawSclPanel 用原版 BlackPanel 九宫格片；FontsHolder(Font3/48) 仍未接入，行文字为拟合 bucket。
- **HUD-F-07-02 → PARTIAL**：规范§1.7；R38-PLAYERLIST 默认开：drawScoreList 画分数榜行；但字号用 SB 拟合 bucket（名 26/数 22/名次 20），非 Font3/48→24px，也无 s9 行步进。
- **HUD-F-07-04 → PARTIAL**：规范§1.7；默认 drawScoreList 已绘制底板与行带，但 SCL_PANEL=(1564,683,356,213) 与 SB.top=694/SB.pitch=24 均为实拍拟合，非 354×188 与 s9=24 公式。
- **HUD-F-07-06 → PARTIAL**：规范§1.7；默认 drawScoreList 依次画 名次色块（原版 player_<colour>.png）→名→分数→文明徽→时代徽；无年龄图标首位、无状态图标、无 Icon 替换与机制位映射。
- **HUD-F-07-08 → ALIGNED**：规范§1.7；默认 SCORELIST 开、OLDSB 关：drawScoreList 默认绘制玩家色块+玩家色名字与分数/上限+文明盾+时代盾；?oldsb=1 仅 A/B。
- **HUD-F-08-07 → ALIGNED**：规范§1.8；R38-HUD-RECORD：RT_PITCH=16.5（2×linespacer+linesize=33 设计 px→16.5），默认与 RTFIT 两组均用它，行 top=58+16.5i，基线=70+16.5i。
- **HUD-F-08-11 → PARTIAL**：规范§1.8；行距已按 16.5 公式改默认；但 rowTop0=58、baseline0=70、nameX=78.5、numX=23.5 仍为拟合常量，RTFIT 组同样保留。
- **MEN-06 → CONFLICT**：规范 p1-menus SPEC §3 MEN-06；当前 public 默认仍仅 ?mainmenu=1 才为真，mmBind 首个判断 return；Esc/F10 分支被门控。候选 work/r39/menus-default 已改为 homology 默认开但未并入 public。

全部 351 条逐行台账见 `tracks/*.tsv`；汇总见 `results/ledger-summary.md`、`FINDINGS.md`；主报告见 `LOGIC-ACCEPTANCE-R39.md`。
