# 界面·菜单·叠加层 · 逻辑一致性核对（R40 重基）

- 被测：`playback/game-ui/public`（R39 晋升后正式默认；app.js sha256 0e12652b…、index.html cda778cb…、app.css 097e7f91…）。
- 口径：以当前正式默认（无 URL 开关）为准；ALIGNED/PARTIAL 默认生效，OPTIN 仅显式开关，ABSENT 缺失，CONFLICT 默认与规范相反或启用拟合项，UNPROVEN 规范未解/静态不可判。
- 方法：只读静态核对；未改 `public/`，未启动浏览器或游戏。台账由 R39 行号映射后逐条实读新默认复核。
- 规则来源：`work/p1-spec/p1-hud/`、`work/p1-spec/p1-menus/`、`work/p1-spec/p1-overlays/`。

## 统计

| 一致 | 部分 | 未实现 | 冲突 | 未证 | 仅开关 | 合计 |
|---:|---:|---:|---:|---:|---:|---:|
| 21 | 34 | 12 | 0 | 8 | 0 | 75 |

## 未实现（12 条）

| 编号 | 规范陈述 | 实现位置 | 差距/未解 |
|---|---|---|---|
| HUD-F-02-03 | 每个图标下 Workers 小数字（Font0/32 白描边 0.05 黑，偏移 16,55），人口下为村民数。 | 未找到（仅 public/app.js:2871 字段表） | Workers 计数与 IdleWorkers 文本全局未绘制。 |
| HUD-F-02-04 | PopulationFlash：FlatColorWithAlpha(1,1,0,0.7) 140×72，CentreLeft(900,60)；Population 两状态；触发条件未解。 | 未找到 | 规范未解（触发条件）；实现未画闪烁。 |
| HUD-F-03-02 | SpectatorsIcon TopLeft(0,64) 500×49 图像 {0,2,48,32}；SpectatorsLabel/GameIDLabel Font3/40 白，仅观战/游戏编号出现。 | 未找到 | 观战图标、观战文本、游戏编号全部未实现。 |
| HUD-F-07-03 | 行高 = max(0.1×s9,3.0)，行间距 = max(0.06×s9,2.0)；可用高由 s9 减行高/行间距得出。 | 未找到（public/app.js:2582 SB 仅有 top/pitch 常量；public/app.js:2637-2664 drawScoreList） | 公式未实现；仅固定 pitch |
| HUD-F-07-05 | 每条玩家记录 0x38 字节：玩家号 ≤1 或 ≥玩家总数跳过；分数为有符号 32 位；分数转字符串右对齐，文字宽+8 设计 px 自右缘起减。 | 未找到（public/app.js:2604-2615 scoreboardRows 无此过滤） | 跳过规则、右对齐偏移与记录结构未实现 |
| HUD-F-07-07 | 两支进度条（0x103636b40）x 取分数游标 −6/−4，y 取行内位置 +12/+8，参数取行高/行间距并各加 0.5×可用高/间距。 | 未找到（public/app.js:2637-2664 无进度条） | 进度条公式未实现（规范半解） |
| HUD-F-08-04 | 四张统计表锚点 ScoreStatsAnchor/Overview/Economy/Military：HeaderAnchor(33,84)+ListBox(33,116) 1190×262，linesize 30、li | 未找到（public/app.js:2551 只画得分表） | 四张统计表（概述/经济/军事及切换）未实现。 |
| HUD-F-08-10 | 其余按钮 CivEmblem TopLeft(403,93) 450×280；ButtonCollapse (1253,48) 38×51；ButtonExpand (1256,48) 38×50。 | 未找到 | 三个控件未实现。 |
| HUD-F-10-03 | 五套皮肤（Greek/Macedonian/Persian/Puru/Thracian）时代名为 Archaic/Civic/Classical/PaphosImperial，不能拼 Shield<Age>Age，须按皮 | public/app.js:8;public/app.js:146 | 五套特殊皮肤时代名未实现。 |
| MEN-18 | 时间表页 TimeLine 是 CPU 自绘 RGBA 画布 1884×1096 设计，挂 Image (680,0)，实拍 942×548 @ (332.5,281)；含玩家人口带、世界人口曲线、事件（奇观/战斗/时代 | public/app.js:4033;public/app.js:4041;public/app.js:4051;public/app.js:4094 | 统计链数据缺失（规范未定写入方/采样步长）；时间表未实现。 |
| OV-07 | SpritesSLD_ps passID==2 时，元数据 2 位编码∈{0,2} 且描边门控放行，取四对角邻点 alpha≥0.5 的计数，0<count<4 则输出 OutlineColors[owner]。 | 未找到 | 无功能；触发门控本身规范未恢复（OV-08）。 |
| OV-09 | 受损层：passID==1 按顶点 v2.x 的受损强度三段权重采样受损图集三通道，加权 clamp 到 0.65 后乘色变暗。 | public/app.js:4450;public/app.js:4452;public/app.js:2276 | damage 层未实现（SP-13）。 |

## 部分实现（34 条）

| 编号 | 规范陈述 | 实现位置 | 差距/未解 |
|---|---|---|---|
| HUD-F-02-01 | 资源面板 875×138 于 (0,0)；五图标 42×42，左上 x=7.5/107.5/207.5/307.5/406.5、y=7.5；材质 ResourceWood/Food/Gold/Stone/Populati | public/index.html:18-24;public/app.css:20-21 | 人口图标 top 9 与规范 7.5 差 1.5px；title 仍为中文自拟，未取 Help 编号 42011 等。 |
| HUD-F-02-05 | 闲置按钮 Idle 70×70→(522.5,11) 35×35，材质 IdleVillager{Normal,Hover,Active,Disabled}；IdleWorkers 计数未绘制。 | public/index.html:35;public/app.css:33 | 缺计数与四态；规范指出 IdleWorkers 未绘制。 |
| HUD-F-02-06 | AgeUp 141×122→(529,11) 70.5×61；AgeBar ProgressBar (625,14.5) 189×26；AgeTextLabel Font2/44→22px 白描边 0.05 黑。 | public/app.js:3015;public/app.js:3058-3081;public/app.js:3094-3103;public/index.html:31-33;public/app.css:26-3 | AgeTextLabel 无 0.05 黑描边；AgeBar top 15.5 vs 14.5；无 AgeUp 按钮四态。 |
| HUD-F-04-01 | 菜单底板 CivAsiaMenuPanel 378×138 于 (1542,0)；六按钮：Techtree 52×52 于 (1599,2) 材质 IconsMenuTechtreeAztecs*，其余五个 32×32  | public/index.html:45;public/index.html:47;public/index.html:49-53;public/app.css:37 | 五键无 Hover/Active/Disabled 态；Techtree 仅 Normal 静态图。 |
| HUD-F-04-02 | 上方六键提示键：完整科技树 / 任务(IDS_GAME_BUTTON_GOTO_GATHER_POINT) / 聊天 / 外交 / 设置 / 菜单。 | public/index.html:47;public/index.html:49;public/index.html:50;public/index.html:51;public/index.html:52;publi | 五键提示为自拟中文（任务→目标，带「（装饰）」），未按 Help 键编号取原文。 |
| HUD-F-06-01 | GameNotificationPanel TopLeft(1140,110) 520×100→(570,55) 260×50；DefeatAnchor 玩家色方块 PlayerCivIcon 37.5、ButtonPl | public/index.html:134;public/app.css:157;public/app.css:158;public/app.js:3167 | 缺 DefeatAnchor 图标与 ObjectiveText；显示窗口 120 帧为拟合（app.js:2645）。 |
| HUD-F-06-02 | 通知面板事件框 600×250→(20,152.5) 300×125、聊天框 600×500→(20,302.5) 300×250；文本框 inset 10→(25,157.5)/(25,307.5)；Font3/40→ | public/index.html:56;public/index.html:60;public/app.css:46;public/app.css:53;public/app.js:3032-3035 | 无自动滚动（按框高容量截断）；框高固定不随行数伸缩；事件首行 y=lr.y+1 自定偏移。 |
| HUD-F-07-01 | scorepanel.json 只有 Background（BlackPanel 400×400，BottomRight(3840,1800)→[1720..1920]×[700..900]）与 FontsHolder（ | public/index.html:69;public/app.js:167-176;public/app.js:2623-2636;public/app.js:3040 | 底板实测 356×213@(1564,683) 拟合，非 JSON BottomRight 200×200；FontsHolder 字体未接入 |
| HUD-F-07-02 | 行由引擎函数 0x103636160 绘制，字体取 Font3/48→24px（s9 为行步进）。 | public/app.js:167-176;public/app.js:2637-2664 | 字体仍为拟合 bucket，非 Font3/48 24px；行步进非 s9 公式 |
| HUD-F-07-04 | 实拍 8 行行带 y 693–715/717–739/…/861–879，行带顶差 24px（s9=24）；暗底实测 [1564,685,354,188] 贴小地图上缘 873、右缘≈1909。 | public/app.js:175;public/app.js:2582;public/app.js:2631-2636 | 底板与行带仍为实拍测量值，非规范值 |
| HUD-F-07-06 | 行内顺序：年龄图标（age 夹 0..3，StatIconsAge1..4）→名字（"Icon" 替换）→分数→状态图标（EyeIcon/MPIcon*/ScorePanelRelic 与机制位）。 | public/app.js:2582-2587;public/app.js:2637-2664 | 行内顺序与规范不符；状态图标与玩家数上限函数未实现 |
| HUD-F-08-02 | BackgroundLeft 两态=CivAsiaCommandPanelCollapsed/Extended；BackgroundRight 两态=CivAsiaSingleSelectionPanel/CivAsia | public/index.html:85;public/index.html:124;public/index.html:121;public/app.js:146;public/app.js:4325;public/a | Extended 选中态未实现；14 套皮肤贴图缺失统一回落 afri。 |
| HUD-F-08-03 | 选中卡：ObjectName、ObjectImage (293,938) 60×60、HP/Charge 条、ObjectHealth、22 个 StatIcon、OwnerNameCulture/Stance、Stat | public/app.js:2782;public/app.js:2791;public/app.js:2804;public/app.js:2807;public/app.css:12 | 缺 22 状态图标、StatusLabel、Charge/Progress、Stance/Culture 等；选中卡默认为简化子集。 |
| HUD-F-08-05 | 表头 FontIndex 2/32 色 (57,28,27)；首列 Label 420×30 左对齐 TextOffset x=10；其余列宽 154（Military 110）居中；列宽数组 得分 [30,30,30, | public/app.js:2559;public/app.js:2563;public/app.css:189 | 列宽数组未接入；仅得分表表头存在；概述/经济/军事的列名与列宽无实现。 |
| HUD-F-08-06 | 四表中文列名：得分 得分总计/军事/经济/科技/社会；概述 人口/村民/闲置/军事/击杀数/死亡数；经济 食物/木材/黄金/石料/村民/圣物；军事 步兵/远程/骑兵/攻城/骑射手/船舰/僧侣。 | public/app.js:2560;public/app.js:2564 | 仅四张表的得分表列名存在。 |
| HUD-F-08-09 | 前四列各 30 设计 px（共 60px）承载文明、时代、玩家色号、心形状态四小图标；名字列起点 334.5，实拍墨迹 x≈355；名字列约 20px 左内边距与表头 16px 偏移未解。 | public/app.css:192-194;public/app.js:2565-2569 | 缺第 4 心形状态图标；名字内边距与表头偏移规范未解（实现取统一规则）。 |
| HUD-F-08-11 | 结论：记录表行距 16.5px 有引擎依据；drawRecordTable 的 RTFIT 组与默认组常量均按实拍拟合，应以 JSON 列宽+行距公式+已知列中心重算，不得继续沿用。 | public/app.js:2512-2520;public/app.js:2565-2569 | 基线=行框顶+半行高、名字列 +60、表头 +11 仍是统一声明规则而非引擎度量（规范标未解）。 |
| HUD-F-09-02 | 逐控件 1080p 左上坐标、尺寸、素材基名、状态数见 REPLAY-CONTROLS-FINAL §1；StateGroupActive 与 Pressed 同图。 | public/index.html:90;public/index.html:95;public/index.html:98;public/index.html:100;public/index.html:107;pub | 缺 Disabled 与 StateGroupActive；状态时机规范未解（HUD-F-09-06）。 |
| HUD-F-09-03 | WatchPlayer：值区三片 DropDown{Left,Mid,Right}Value 三态；下箭头 Closed/Open 组；ValueBox 343×41→171.5×20.5 于 (22.5,922)；按钮 | public/index.html:86;public/app.css:90;public/app.css:98;public/app.css:100 | 无下拉子列表/ListBox/ScrollBar；三片与箭头仅 Normal；玩家名显示为自加标签。 |
| HUD-F-09-04 | 全部按钮 ClickSound=?button_ui（复选框无）；帮助键 300388(统计切换)/300321(全部可见)/300106/300107(上/下一章)/300108–300113(Restart/Paus | public/index.html:90;public/app.js:3411;public/index.html:95;public/audio-voice.js:116 | 帮助文本未由 300105–300113/300321/300388 原文表驱动。 |
| HUD-F-09-05 | 必须替换七项：Restart→PreviousChapter*；Slow→PlayChapter*；统计键→MinimapFilterAll*；复选框用 Checked/Unchecked×Normal/Hover；Pa | public/index.html:95;public/index.html:102-105;public/index.html:125;public/app.js:90;public/app.js:3105 | 七项中六项已落实；默认皮肤按 hud_style 仅部分实现。 |
| HUD-F-09-06 | Disabled 与 StateGroupActive 触发时机、四速度键倍率、按钮提示词义均无引擎依据；不得据实拍拟合补写。 | public/index.html:102-105;public/app.js:3367-3374 | 三槽真实语义/倍率未解（默认点击无效）；提示词仍手写；Disabled/GroupActive 时机未解。 |
| HUD-F-10-01 | 63 文明 civilizations.json 全带 hud_style（16 套）；每套 21 张图集材质 + 12 张时代盾（4 时代×Active/Hover/Normal）。 | public/app.js:145;public/app.js:142;public/app.js:146;public/app.js:147 | 16 套皮肤与 12 张时代盾贴图只有 2 套可用；时代盾未绘制。 |
| HUD-F-10-02 | 盾选择函数 0x10362cce8/0x10362c4a4：当前时代×3 取该时代三项写 state 1/2/3/5；升级进度 clamp [0,1] 写 +0x390→AgeBar 进度。 | public/app.js:3058-3081;public/app.js:3094-3103 | 盾三态/StateGroup 未实现；+0x294/+0x298 非直读（研究进度还原）；`hud_style` 14 套未接。 |
| HUD-F-11-03 | 九宫格 Surround 九片各 22×22→角 11×11；三组 BlackPanel_*（通知/事件/聊天/分数）、ListBox*、Objectives*。 | public/app.js:181;public/app.js:188;public/app.js:193;public/app.css:48 | 仅 BlackPanel_* 一组九宫格；ListBox*/Objectives* 未用；分数榜无九宫。 |
| MEN-08 | dialogingamemenu 按钮每次刷新由重建函数 0x1035893a8 按谓词选表 A（13 项）：退出/选项/取消无条件；统计 w22≠0；加载 w25≠0；重新开始 byte[A+0x91]==0 且 ob | public/app.js:4623;public/app.js:4637;public/app.js:4639;public/app.js:4760 | 条件字段无来源，谓词仅占位；CA 条件未定名（规范未定）。 |
| MEN-19 | 统计页逐列取值：军事 0/0x29/1/0x2a/0xa/3；经济 0x25..0x28/0x1c/0x2c 与 0x20；科技 7/0x11/研究百分比/时代时间；社会 12 或 34（模式==1 取 12 否则 34 | public/app.js:3856;public/app.js:3899;public/app.js:3906;public/app.js:3908 | 模式字段缺失，首列以 0 占位；表头未按模式改；概览五桶未闭环。 |
| MEN-20 | 研究百分比 = trunc(100×已完成研究数 ÷ C)，C=0x103228ee0(player+0x6a0)，C<1 用占位符；C 谓词未化简，数据等价 B−6（8/8 吻合），非逐字段推导。 | public/app.js:3899;public/app.js:4094;scripts/extract-hud-extra.mjs:51;scripts/extract-hud-extra.mjs:117 | 分母完整谓词规范未闭环；采用数据等价写法。 |
| MEN-22 | 选项屏：5 页签（界面30/图像28/音频33/游戏31/热键0，共 122 项）；复选框65/下拉24/滑杆19/标题14；页签 500×180 于 x=525/975/1425/1875/2325；底部 Confir | public/mainmenu/options/options-data.js:1;public/mainmenu/options/options.js:9;public/mainmenu/options/options | 51 项未定坐标按近似堆叠；未按 XAML 模板精确布局；热键页数据来自另取 hotkeys.json。 |
| OV-01 | 血条显示由设置键 0x50 的值 M∈{0,1,2,3}、敌我关系 rel、实体位域 flag、受伤显示窗口共同决定（完整真值表 FOURTH §2）；rel=0xF 不可见；M=0 不画。 | public/app.js:1661;public/app.js:1704;public/app.js:1710;public/app.js:4394 | M 数值→模式映射未证；flag/普通单位选中路未还原；实现真值表为语义近似。 |
| OV-02 | 血条为屏幕空间顶点叠加：HUDStatusBars 只做顶点色直通；每条由外框、内芯、按生命比例填充三段四顶点组成。 | public/app.js:1797-1816 | 非顶点级同序提交（canvas 三段填充近似）；厚度仍用 R30 公式（s9/s11）。 |
| OV-03 | 条矩形取实体两组字段之一（M==3 用 [e+0x5c]/[e+0x54]/[e+0x58]，其余用 [e+0x108]/[e+0x100]/[e+0x104]），经四次投影与界面缩放得 1/32 与 1/4 像素固定点 | public/app.js:1692;public/app.js:1726;public/app.js:1729;public/app.js:1733 | 位置/高度为暂定；无 z 通道；未按 M 分支取两套 extent 字段；UI 缩放运行期读值未证。 |
| OV-05 | 受击闪条：[x19+0x198]∈[0,100] 且选中/本体一路为真时，在主条右端画比例×0.01 的条，颜色索引 [0x104d38000+0x160]，宽 w28+0xf、高 w26+0xe；受伤窗口约 3000  | public/app.js:1822;public/app.js:1824;public/app.js:1826;public/app.js:1791;public/app.js:4869 | 默认无闪光值来源→不绘制；颜色仍暂定白（未接 0x104d38160 索引）；几何为 R30 修正值。 |
| OV-13 | CA 参照：overlay 顺序 HealthBar → SelectionOutline → ConversionHint → RangeCircle → GatherPoint。 | public/app.js:2298;public/app.js:2303 | 仅有血条一层；其余四类叠加不存在，顺序无法体现。 |

## 未证（规范未解或静态不可判）（8 条）

| 编号 | 规范陈述 | 实现位置 | 差距/未解 |
|---|---|---|---|
| HUD-F-02-07 | 时代盾按 hud_style＋当前时代取三态材质，升级进度驱动 AgeBar（材质名拼接点、AgeBar 像素换算未解）。 | public/index.html:31-32;public/app.css:27-32;public/app.js:3094-3103 | 规范未解：hud_style 皮肤前缀与三态材质；实现仅 Normal 静态图。 |
| HUD-F-03-03 | 网页自加 #clock-state/#clock-frame/#clock-speed/#clock-interp 非原版，不计入 HUD 复刻；计时文本是否带速度后缀未解。 | public/index.html:39;public/app.css:175;public/app.js:2595-2603;public/app.js:3027 | 规范未解：计时文本是否带速度后缀、更新节拍。默认已不追加无依据后缀。 |
| HUD-F-10-04 | hud_style 字符串→材质名前缀的拼接点/运行时查表方式未定位（推断）。 | public/app.js:146 | 规范未解；实现查表为推断。 |
| HUD-F-11-05 | 提示文本 40 个数字 Help 与 33 个 IDS_ 文本已解（playback/ui/evidence/i18n-keys.json）。 | public/index.html:49;public/index.html:51;public/index.html:52;public/index.html:53 | 未核对全部 73 条原文；多处可见文案与原文不同。 |
| OV-06 | 原版有独立选中绘制函数（display_object_selection/draw_multi_object_outline/draw_object_outline 等），几何与触发未恢复；参考中只有血条级反馈；网页自造 | public/app.js:2267;public/app.js:1784 | 规范未解；原版选中轮廓/名字牌未实现（金环已删）。 |
| OV-08 | 描边触发（待验证）：OUTLINE_STATE 由 RGE_Sprites::draw 传入，调用者未找到；DAT occlusion_mode 多值语义未证实。 | 未找到 | 规范未解（触发条件）。 |
| OV-10 | 受损强度写入者未定位；建筑受损火焰来自 DAT damageSprites（25%/50%/75% 三档），触发待证。 | public/app.js:4372;public/app.js:4374;public/app.js:2202 | 规范未解；默认关闭，仅试验开关 ?flm=1。 |
| OV-12 | 原版有 DoDrawRangeIndicator、SetGatherPointForSelected 等符号，但函数体与几何未恢复；CA 的 RangeCircleDrawer/GatherPointDrawer 可参照 | 未找到 | 规范未解；默认无射程圈、集结点。 |

## 零风险（一致）清单（21 条）

HUD-F-01-01、HUD-F-01-02、HUD-F-01-03、HUD-F-02-02、HUD-F-03-01、HUD-F-04-03、HUD-F-05-01、HUD-F-05-02、HUD-F-05-03、HUD-F-06-03、HUD-F-07-08、HUD-F-08-01、HUD-F-08-07、HUD-F-08-08、HUD-F-09-01、HUD-F-11-01、HUD-F-11-02、HUD-F-11-04、MEN-06、OV-04、OV-11

## 本轮改判/重写的条目（R39 → R40）

- **HUD-F-02-06 → PARTIAL**：规范§1.2；R39 已加 AgeBar(625,15.5,189×26,AgeBar 拉伸) 与 AgeUp 盾槽(564.75,0.5,70.5×61,当前时代 Normal)；AgeTextLabel 22px 白但 text-shadow:none；bar top 15.5 vs 规范 14.5。。
- **HUD-F-02-07 → UNPROVEN**：规范§1.2 本级标未解（hud_style 材质名拼接点、AgeBar 像素换算）；R39 已呈现当前时代盾 Normal 图与 AgeBar 进度条，但只 afri/asia 两套、仅 Normal 态。。
- **HUD-F-03-03 → UNPROVEN**：规范§1.3；native 预设隐藏 .clock-sub、clock-interp 恒 hidden；R39：CLOCKFIT 仅 ?clockfit=1 才追加速度后缀，默认只显示 HH:MM:SS（2597 首句返回 ''）。。
- **HUD-F-04-01 → PARTIAL**：规范§1.4；底板与五键 32×32 位置材质一致；最左 52×52 槽已换 Techtree 材质（index.html:47，HUD-F-04-03 消解）；五键仍仅 Normal 图。。
- **HUD-F-04-02 → PARTIAL**：规范§1.4；科技树键 title 已为「完整科技树」；其余五键仍为「目标（装饰）/聊天/外交（装饰）/设置（装饰）/菜单（装饰）」，未取 Help 原文。。
- **HUD-F-04-03 → ALIGNED**：规范§1.4；index.html:47 的 52×52 @(1599,2) 已改 src=/ui/IconsMenuTechtreeAztecs.png、alt/title=完整科技树；原文明圆徽与拟合标注已删。。
- **HUD-F-06-02 → PARTIAL**：规范§1.6；两框位置/尺寸与 inset 正确，字号 20px；R39 起行距 20（非 22）、默认字色 #391c1b、事件与聊天统一按框高容量；仍无 autoscroll。。
- **HUD-F-06-03 → ALIGNED**：规范§1.6；R39 改默认：事件行距 20、色 #391c1b(57,28,27)、y+=20；条数不再取 5/6，改按框高 floor(h/20)；聊天 lineH 20。默认已无 21.4/22 与玩家色拟合。。
- **HUD-F-08-09 → PARTIAL**：规范§1.8；默认 DOM 三槽 age 16.5 / civ 31.5 / num 46.5（各 15×15），缺第 4 心形状态图标；nameX=16.5+60=76.5 → 名起点 x=334.5，与规范 334.5 一致。。
- **HUD-F-08-11 → PARTIAL**：规范§1.8；R39-hud-conflicts 已把默认组改 RT_JSON：rowTop0=58、baseline0=58+8.25=66.25、nameX=76.5、numX=24 均由 JSON 派生；旧拟合值只在 ?rtfit=1 对照。。
- **HUD-F-09-06 → PARTIAL**：规范§1.9；R39 改默认：慢/快/最快三槽去掉 data-speed（data-slot），仅正常槽 data-speed=1；setSpeed 默认只接受 1（SPEEDFIT 才恢复 0.5/1/2/4/8）。拟合倍率已退出默认。。
- **HUD-F-10-02 → PARTIAL**：规范§1.10；R39：AgeBar 进度=clamp(研究进度/升级时长,0,1)，盾按当前时代 RT_AGE_FILE 取 Normal 图（afri/asia）；未做 0x10362cce8 的 state 1/2/3/5 三态选择。。
- **HUD-F-11-01 → ALIGNED**：规范§1.11；R39 改默认：HUDFIX 无参数时 {on:false,bottom:false,top:false,score:false}，两 div 保持 hidden；?hudfix=all/bottom/top/score 仅作对照开关。默认不再显示装饰条。。
- **MEN-06 → ALIGNED**：规范 p1-menus SPEC §3；R39：MM_ENABLED 默认 true（仅 ?mainmenu=0 为关，4602），Esc 开菜单(3458)、F10 开关(3461)、图标绑定(4797) 默认生效；boot 不展开面板。。
- **OV-02 → PARTIAL**：规范§2.1；默认 drawHpBars 现按 SubmitStatusBar 次序画三段：外框整矩形(pal0,α0x80)→内缩底槽→按血量比填充；仍为 2D canvas 矩形而非顶点四顶点提交/着色器直通。。
- **OV-04 → ALIGNED**：规范§2.1；R39-hpcolor 已晋升：默认按玩家号查 table A(16 槽)→original.pal 取填充/底槽/外框索引（0x10340b2a4/0x1029145c4），alpha 0x80；?hpcolor=fit 旧拟合仅对照，?hpclassic=1 为经典模式。。
- **OV-05 → PARTIAL**：规范§2.1；有 ST.hpFlash/r.fl 且选中时画，宽 w24−1、高 h、y=主条顶+14，比例 min(1,flv/100)；默认行数据无 fl 字段，仅 api.setHpFlash 可注入；填充色仍为白色暂定，未接 FLASH 索引。。

全部 351 条逐行台账见 `tracks/*.tsv`；汇总见 `results/ledger-summary.md`；主报告见 `LOGIC-ACCEPTANCE-R40.md`。
