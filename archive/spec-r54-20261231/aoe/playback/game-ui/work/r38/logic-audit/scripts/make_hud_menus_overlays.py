# -*- coding: utf-8 -*-
import os, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'tracks', 'hud-menus-overlays.tsv')

R = []
def add(rid, stmt, status, ref, ev, gap, note=''):
    R.append([rid, stmt, status, ref, ev, gap, note])

# ---------------- HUD ----------------
add('HUD-F-01-01','设计空间 3840×2160；1080p 倍率 ×0.5（小地图 430、记录表 684、资源栏 875×138）。','ALIGNED',
    'public/app.css:9;public/app.css:20;public/app.css:73;public/app.css:182',
    '规范 §1.1；#stage 固定 1920×1080；资源栏 875×138、小地图 430×206.5、记录表 684×206.5 均为设计值×0.5。','CSS 固定 1920×1080，fitStage 仅按窗口等比缩放显示。')
add('HUD-F-01-02','选项滑杆默认缩放 50%；renderscale 不是 UI 缩放；非 1080p、非默认档位未验证。','ALIGNED',
    'public/app.js:2974;public/app.css:9',
    '规范 §1.1；全部 HUD 以 1080p 0.5 倍固定坐标绘制，无渲染倍率读取。','非 1080p/非默认档位未验证（规范未验证）；fitStage 的窗口适配不是 UI 缩放。')
add('HUD-F-01-03','1080p 坐标＝锚点×0.5 加底栏原点：BackgroundLeft 原点 (0,873)，BackgroundRight x=258，小地图右缘 1919.5。','ALIGNED',
    'public/app.css:83;public/app.css:129;public/app.css:73',
    '规范 §1.1；#rg-art (0,873)、.sel-bg (258,873)、.map-bg 1489.5+430=1919.5。','—')
add('HUD-F-02-01','资源面板 875×138 于 (0,0)；五图标 42×42，左上 x=7.5/107.5/207.5/307.5/406.5、y=7.5；材质 ResourceWood/Food/Gold/Stone/Population。','PARTIAL',
    'public/index.html:18;public/index.html:20;public/index.html:24;public/app.css:20',
    '规范 §1.2；面板与五图标坐标基本一致，材质名相同；人口图标 top=9px 非 7.5px。','人口图标 top 9 与规范 7.5 差 1.5px；title 用中文非 Help 编号 42011 等。')
add('HUD-F-02-02','五个主数值 Font0/34→17px 白色无描边；起点 x=54/154/254/355/455、y=21.5；人口格式 当前/上限。','ALIGNED',
    'public/app.css:24;public/index.html:25;public/app.css:23;public/app.js:2576',
    '规范 §1.2；.res-val top21.5 17px #fff 无 shadow；x 值一致；app.js:2576 `${p1.pop}/${p1.cap ?? "—"}`。','—')
add('HUD-F-02-03','每个图标下 Workers 小数字（Font0/32 白描边 0.05 黑，偏移 16,55），人口下为村民数。','ABSENT',
    '未找到（仅 public/app.js:2378 字段表）',
    '规范 §1.2；默认 DOM/canvas 只画主数值（app.js:2519、2570-2576），无 Workers 小数字；2378 仅为未使用的字段映射。','Workers 计数与 IdleWorkers 文本全局未绘制。')
add('HUD-F-02-04','PopulationFlash：FlatColorWithAlpha(1,1,0,0.7) 140×72，CentreLeft(900,60)；Population 两状态；触发条件未解。','ABSENT',
    '未找到',
    '规范 §1.2；默认无 PopulationFlash 绘制；Population 仅单态（index.html:24 单一图片）。','规范未解（触发条件）；实现未画闪烁。')
add('HUD-F-02-05','闲置按钮 Idle 70×70→(522.5,11) 35×35，材质 IdleVillager{Normal,Hover,Active,Disabled}；IdleWorkers 计数未绘制。','PARTIAL',
    'public/index.html:33;public/app.css:29',
    '规范 §1.2；仅 Normal 态 35×35 静态图，title「未绑定」；没有计数文本、无 Hover/Active/Disabled。','缺计数与四态；规范指出 IdleWorkers 未绘制。')
add('HUD-F-02-06','AgeUp 141×122→(529,11) 70.5×61；AgeBar ProgressBar (625,14.5) 189×26；AgeTextLabel Font2/44→22px 白描边 0.05 黑。','PARTIAL',
    'public/index.html:31;public/app.css:26;public/app.js:2522',
    '规范 §1.2；仅 #hud-age 文本：left625 top15.5 190×25 22px 白（无描边），无 AgeUp 盾、无 AgeBar 进度。','缺 AgeUp 按钮与 AgeBar；top 15.5 vs 14.5；无 0.05 黑描边。')
add('HUD-F-02-07','时代盾按 hud_style＋当前时代取三态材质，升级进度驱动 AgeBar（材质名拼接点、AgeBar 像素换算未解）。','UNPROVEN',
    '未找到（public/app.css:27 注明已删除）',
    '规范 §1.2 本级标未解；默认无时代盾、无 AgeBar 绘制（app.css:27、index.html:35 注释）。','规范未解；实现缺失。')
add('HUD-F-03-01','WorldTimer 锚点 (850,0)；标签 TopLeft(0,12) 1000×40→(850,6) 500×20，Font3/40→20px 白，实拍起点 x≈850。','ALIGNED',
    'public/app.css:32;public/app.css:33;public/app.js:2533',
    '规范 §1.3；#clock left850 top0；.clock-main 20px 白，canvas drawText 于 x850、基线 22（=6+16）。','—')
add('HUD-F-03-02','SpectatorsIcon TopLeft(0,64) 500×49 图像 {0,2,48,32}；SpectatorsLabel/GameIDLabel Font3/40 白，仅观战/游戏编号出现。','ABSENT',
    '未找到',
    '规范 §1.3；grep Spectator/GameID 无绘制与数据绑定。','观战图标、观战文本、游戏编号全部未实现。')
add('HUD-F-03-03','网页自加 #clock-state/#clock-frame/#clock-speed/#clock-interp 非原版，不计入 HUD 复刻；计时文本是否带速度后缀未解。','UNPROVEN',
    'public/index.html:39;public/app.css:175;public/app.js:2533;public/app.js:2172',
    '规范 §1.3；native 预设隐藏 .clock-sub（app.css:175），clock-interp 恒 hidden；但 2533 行在计时文本后附 clockSpeedSuffix()（gameSpeed=2→「(快 - 2.0)」、turbo→「(极限)」）。','规范未解（计时是否带速度后缀、更新节拍）；后缀来自实拍/原始选项，无引擎依据。')
add('HUD-F-04-01','菜单底板 CivAsiaMenuPanel 378×138 于 (1542,0)；六按钮：Techtree 52×52 于 (1599,2) 材质 IconsMenuTechtreeAztecs*，其余五个 32×32 于 x=1688.5/1732.5/1776/1819/1862.5、y=12。','PARTIAL',
    'public/index.html:43;public/index.html:44;public/index.html:46;public/app.css:37',
    '规范 §1.4；底板与五个菜单图标坐标/材质对应；最左 52×52 槽是 #menu-civ-ico 文明圆徽（/ui-afri/civ/ethiopians.png），非 Techtree 材质；五键仅 Normal 图。','Techtree 槽位材质错误（HUD-F-04-03）；五键无 Hover/Active/Disabled。')
add('HUD-F-04-02','上方六键提示键：完整科技树 / 任务(IDS_GAME_BUTTON_GOTO_GATHER_POINT) / 聊天 / 外交 / 设置 / 菜单。','PARTIAL',
    'public/index.html:44;public/index.html:46;public/index.html:48;public/index.html:49;public/index.html:50',
    '规范 §1.4；现有 title 为「目标（装饰）」「聊天」「外交（装饰）」「设置（装饰）」「菜单（装饰）」与文明圆徽，未取 Help 原文，无科技树提示。','文案非原文（任务→目标，附「（装饰）」；无完整科技树）。')
add('HUD-F-04-03','menu-civ-ico 文明圆徽在 menupanel.json 中不存在，属网页就地拟合、无引擎依据；应改为 Techtree 按钮材质。','CONFLICT',
    'public/index.html:44',
    '规范 §1.4；默认（无 URL 开关）在 (1599,2) 52×52 渲染 /ui-afri/civ/ethiopians.png 文明圆徽并标注「P1 文明圆徽」。','默认启用了规范明示无依据的拟合元素；应换 IconsMenuTechtree（按文明）。')
add('HUD-F-05-01','小地图底板 (1489.5,873) 430×206.5；MapView CentreCentre(472,216) 720×400→(1555.5,891) 360×200；图像区 348×187.5 于 (1555.5,891)。','ALIGNED',
    'public/app.css:73;public/app.css:75;public/index.html:70',
    '规范 §1.5；.map-bg 1489.5,873 430×206.5；#minimap left1555.5 top891 348×187.5（canvas attr 348×188）。','默认 MINIMAP_MODE=false 走 legacy 分支（app.js:1925），canvas 高 188 与 187.5 差 0.5px。')
add('HUD-F-05-02','四功能键 34.5×34.5：Flare (1564.75,920.25) MinimapFlare*；Player (1860.25,920.25) MinimapPlayerStats*；Color (1564.75,1014.75)、Filter (1860.25,1014.75) 均 MinimapFilterEconomy*。','ALIGNED',
    'public/index.html:73;public/index.html:74;public/index.html:75;public/index.html:76',
    '规范 §1.5；四张 34.5×34.5 img 位置与材质名（Flare/PlayerStats/FilterEconomy×2）一致。','仅 Normal 一态、pointer-events:none 装饰；ButtonColor 复 Economy 是 JSON 原文，未解。')
add('HUD-F-05-03','旧规范记载网页未渲染四个功能键、只有 .map-bg 与 #minimap canvas；现应渲染四键。','ALIGNED',
    'public/index.html:73;public/index.html:76',
    '规范 §1.5 原文为缺口陈述；当前默认 DOM 已有四枚 .mini-btn 静态图，位于 JSON 推算坐标。','仍无 Hover/Active 与点击逻辑（规范未要求行为）。','规范 §1.5 的「未渲染」已过时，按规范意图（四键存在）判定。')
add('HUD-F-06-01','GameNotificationPanel TopLeft(1140,110) 520×100→(570,55) 260×50；DefeatAnchor 玩家色方块 PlayerCivIcon 37.5、ButtonPlayerNumberIcon 21、PlayerName 20px；ObjectiveText 分支；中文「%s 已投降/被打败」。','PARTIAL',
    'public/index.html:131;public/app.css:153;public/app.css:154;public/app.js:2643',
    '规范 §1.6；#banner (570,55) 260×50 + BlackPanel 九宫片已建；仅显示 logs.banners 最近一条的纯文本（#banner-text），无玩家色方块、编号图标、ObjectiveText 分支。','缺 DefeatAnchor 图标与 ObjectiveText；显示窗口 120 帧为拟合（app.js:2645）。')
add('HUD-F-06-02','通知面板事件框 600×250→(20,152.5) 300×125、聊天框 600×500→(20,302.5) 300×250；文本框 inset 10→(25,157.5)/(25,307.5)；Font3/40→20px、linesize 40→20px、autoscroll、默认字色 (57,28,27)。','PARTIAL',
    'public/index.html:53;public/index.html:57;public/app.css:42;public/app.css:53;public/app.js:2535',
    '规范 §1.6；两框位置尺寸与文本 inset 5px（×2 后 =10 设计）正确，字号 20px；但行高用 22px（非 20px），文字色为玩家色/米白（非 (57,28,27)），无 autoscroll。','行距 22 vs 20；字色未取默认 (57,28,27)；无自动滚动；同时显示自加时间戳。')
add('HUD-F-06-03','实拍事件框约 [20..318]×[152..267]、聊天 [20..318]×[303..543]，高度随行数伸缩；伸缩与条数规则未解；当前网页取最近 5/6 条、行高 21.4/22，属拟合。','CONFLICT',
    'public/app.js:2535;public/app.js:2536;public/app.js:2538;public/app.js:2539',
    '规范 §1.6；默认仍用最近 5 条事件（slice(-5)）、最近 6 条聊天（slice(-6)）、事件 y+=21.4、聊天 lineH=22 的拟合常量，框高固定 125/250 不随行数伸缩。','伸缩/条数规则规范未解；默认启用了规范明示的拟合常量。')
add('HUD-F-07-01','scorepanel.json 只有 Background（BlackPanel 400×400，BottomRight(3840,1800)→[1720..1920]×[700..900]）与 FontsHolder（Font3/48 白，描边 0.1 白）；无行控件。','PARTIAL',
    'public/index.html:66;public/app.js:158;public/app.css:61',
    '规范 §1.7；默认 #score-panel hidden 且无背景/FontsHolder 绘制；旧分数榜只在 ?oldsb=1 由 HTML 渐变底与 canvas 文本重建，并非该 JSON 底板/字体。','默认完全不画分数榜；原件底板与 FontsHolder 未接入。')
add('HUD-F-07-02','行由引擎函数 0x103636160 绘制，字体取 Font3/48→24px（s9 为行步进）。','OPTIN',
    'public/app.js:1877;public/app.js:2196;public/app.js:2169;public/app.js:158',
    '规范 §1.7；默认不画分数榜；?oldsb=1 时 drawScoreboard 用 SB.name.bucket 26 / num.bucket 22 / blockNum 20，非 Font3/48 24px。','仅显式开关后存在，且字号为拟合 bucket，非 24px 字体。')
add('HUD-F-07-03','行高 = max(0.1×s9,3.0)，行间距 = max(0.06×s9,2.0)；可用高由 s9 减行高/行间距得出。','ABSENT',
    '未找到（public/app.js:2162 SB 仅有 top/pitch 常量）',
    '规范 §1.7；drawScoreboard 仅有 SB.top=694、SB.pitch=24（2162 行），无行高/行间距公式与可用高计算。','公式未实现；仅固定 pitch。')
add('HUD-F-07-04','实拍 8 行行带 y 693–715/717–739/…/861–879，行带顶差 24px（s9=24）；暗底实测 [1564,685,354,188] 贴小地图上缘 873、右缘≈1909。','OPTIN',
    'public/app.js:2162;public/app.css:61;public/app.js:158',
    '规范 §1.7；默认不画；?oldsb=1 时 SB.top=694、pitch=24（与实拍行带 693+/24 近），.oldsb #score-panel [1564,685] 356×214（非 354×188）。','仅 ?oldsb=1；底框 356×214 为实拍拟合，非 354×188。')
add('HUD-F-07-05','每条玩家记录 0x38 字节：玩家号 ≤1 或 ≥玩家总数跳过；分数为有符号 32 位；分数转字符串右对齐，文字宽+8 设计 px 自右缘起减。','ABSENT',
    '未找到（public/app.js:2180 scoreboardRows 无此过滤）',
    '规范 §1.7；scoreboardRows 仅 filter p.k>=1，不判 ≥玩家总数；无「文字宽+8 设计 px」右对齐计算；oldsb 用固定 SB.right=1857。','跳过规则、右对齐偏移与记录结构未实现。')
add('HUD-F-07-06','行内顺序：年龄图标（age 夹 0..3，StatIconsAge1..4）→名字（"Icon" 替换）→分数→状态图标（EyeIcon/MPIcon*/ScorePanelRelic 与机制位）。','OPTIN',
    'public/app.js:2200;public/app.js:2226;public/app.js:2189',
    '规范 §1.7；仅 ?oldsb=1：drawScoreboard 依次画名次块→名→分数→文明圆徽→age-N 徽，无年龄图标首位、无状态图标、无 "Icon" 替换与机制位映射。','仅旧实现，顺序/图标与规范不符；玩家数上限函数规范未解。')
add('HUD-F-07-07','两支进度条（0x103636b40）x 取分数游标 −6/−4，y 取行内位置 +12/+8，参数取行高/行间距并各加 0.5×可用高/间距。','ABSENT',
    '未找到',
    '规范 §1.7；drawScoreboard 无任何进度条绘制代码。','进度条公式未实现（规范半解）。')
add('HUD-F-07-08','每行由玩家色方块、玩家色名字与「分数/上限」、文明盾、时代盾组成；未解：s9 赋值、玩家色取用点、"Icon" 替换、玩家数上限、8 行 192 与底 188 差；正式版不得启用 ?oldsb=1。','ALIGNED',
    'public/app.js:158;public/app.js:159;public/app.js:159;public/app.css:61',
    '规范 §1.7；默认 OLDSB=false，#score-panel hidden，drawScoreboard 不调用（app.js:2542）；?oldsb=1 只作 A/B 且底色为实拍取样。','规范列出的未解项仍在；?oldsb=1 仍可用但默认关。')
add('HUD-F-08-01','CommandPanel BottomLeft(0,2159) 2246×413；BackgroundRight 1920 图像 1368×413、设计 x=516→屏 258，图像 [258..942]×[873..1079.5]；BackgroundLeft 660×413 原点 (0,873)。','ALIGNED',
    'public/app.css:83;public/app.css:129;public/app.css:182;public/index.html:82',
    '规范 §1.8；#rg-art (0,873,330×206.5) ／ .sel-bg (258,873,684×206.5)；对应设计 660×413、1368×413。','按钮材质与字体（ButtonCmdIcon*/ActionButtonFont）未统一接入。')
add('HUD-F-08-02','BackgroundLeft 两态=CivAsiaCommandPanelCollapsed/Extended；BackgroundRight 两态=CivAsiaSingleSelectionPanel/CivAsiaRecordPanelTableFull；皮肤按 hud_style 选。','PARTIAL',
    'public/index.html:82;public/index.html:121;public/index.html:118;public/app.js:145;public/app.js:3793;public/app.js:3827',
    '规范 §1.8；默认显 Collapsed（无 Extended 态）＋SingleSelectionPanel/RecordPanelTableFull；皮肤由 p1 civ 的 hudStyle 经 r30SkinForStyle 决定，但只有 CivAsia→asia、其余 15 套全部→afri。','Extended 选中态未实现；14 套皮肤贴图缺失统一回落 afri。')
add('HUD-F-08-03','选中卡：ObjectName、ObjectImage (293,938) 60×60、HP/Charge 条、ObjectHealth、22 个 StatIcon、OwnerNameCulture/Stance、StatusLabel、ProgressBack/Progress。','PARTIAL',
    'public/app.js:2298;public/app.js:2307;public/app.js:2311;public/app.js:2314;public/app.css:12',
    '规范 §1.8；CTL_CARD_MODE 默认 on：仅画 icon 60×60 at (293,938)、名字 20px at (292,930)、所属名、HP 背/条 (293,999,60×7)/(294,1000,58×5)、HP 文本；无 StatIcon×22、StatusLabel、充能/进度条。','缺 22 状态图标、StatusLabel、Charge/Progress、Stance/Culture 等；选中卡默认为简化子集。')
add('HUD-F-08-04','四张统计表锚点 ScoreStatsAnchor/Overview/Economy/Military：HeaderAnchor(33,84)+ListBox(33,116) 1190×262，linesize 30、linespacer 1.5、gridstep 0、edgespacer 0；字体 Font0/30 与多组状态色。','ABSENT',
    '未找到（public/app.js:2131 只画得分表）',
    '规范 §1.8；默认记录表只画得分列（得分/得分总计/军事/经济/科技/社会），无 Overview/Economy/Military 三表也无 anchor/ListBox 结构。','四张统计表（概述/经济/军事及切换）未实现。')
add('HUD-F-08-05','表头 FontIndex 2/32 色 (57,28,27)；首列 Label 420×30 左对齐 TextOffset x=10；其余列宽 154（Military 110）居中；列宽数组 得分 [30,30,30,30,330,154×5] 等。','PARTIAL',
    'public/app.js:2139;public/app.js:2143;public/app.css:185',
    '规范 §1.8；得分表落字「得分」x=L+21.5 16px（色 #391c1b）与五列居中 x=248.5..556.5；但无 30/330/154 列宽数组接入，其余三表缺失。','列宽数组未接入；仅得分表表头存在；概述/经济/军事的列名与列宽无实现。')
add('HUD-F-08-06','四表中文列名：得分 得分总计/军事/经济/科技/社会；概述 人口/村民/闲置/军事/击杀数/死亡数；经济 食物/木材/黄金/石料/村民/圣物；军事 步兵/远程/骑兵/攻城/骑射手/船舰/僧侣。','PARTIAL',
    'public/app.js:2140;public/app.js:2144',
    '规范 §1.8；默认仅得分表标签「得分总计/军事/经济/科技/社会」；概述/经济/军事 18 个列名未实现。','仅四张表的得分表列名存在。')
add('HUD-F-08-07','行距 = 2×linespacer + linesize（0x102ab164c）→四表设计 33px→16.5px；实拍交替行带步进 16–17px（均值 16.5）。','CONFLICT',
    'public/app.js:2101;public/app.js:2145;public/app.js:2125',
    '规范 §1.8；默认 RT.rowPitch=15.75（.rt-row height 15px，app.css:186），每行 top = 58+15.75i；规范要求 16.5px。','默认行距 15.75 与规范 16.5 不符（差 0.75px，8 行累计 5.25px）；另 rowTop0=58/baseline=70 仍为拟合。')
add('HUD-F-08-08','数值列中心（设计 560/714/868/1022/1176）→屏 538/615/692/769/846，实拍 537.5/615/692/769/846.5，逐列吻合。','ALIGNED',
    'public/app.js:2143',
    '规范 §1.8；colCx = [280,357,434,511,588] + L(258) = 538/615/692/769/846，与规范屏值逐列一致。','—')
add('HUD-F-08-09','前四列各 30 设计 px（共 60px）承载文明、时代、玩家色号、心形状态四小图标；名字列起点 334.5，实拍墨迹 x≈355；名字列约 20px 左内边距与表头 16px 偏移未解。','PARTIAL',
    'public/app.css:188;public/app.css:189;public/app.css:190;public/app.js:2149',
    '规范 §1.8；默认 DOM 仅 age 16.5、civ 31.5、num 46.5 三个 15×15 槽（缺第 4 个心形状态），名字 x=L+78.5=336.5（规范 334.5，差 2px）。','缺第 4 个状态图标；名字列内边距与表头偏移规范未解。')
add('HUD-F-08-10','其余按钮 CivEmblem TopLeft(403,93) 450×280；ButtonCollapse (1253,48) 38×51；ButtonExpand (1256,48) 38×50。','ABSENT',
    '未找到',
    '规范 §1.8；grep CivEmblem/ButtonCollapse/ButtonExpand 在 app.js/app.css/index.html 无实现。','三个控件未实现。')
add('HUD-F-08-11','结论：记录表行距 16.5px 有引擎依据；drawRecordTable 的 RTFIT 组与默认组常量均按实拍拟合，应以 JSON 列宽+行距公式+已知列中心重算，不得继续沿用。','CONFLICT',
    'public/app.js:2099;public/app.js:2100;public/app.js:2101;public/app.js:2143;public/app.js:2149',
    '规范 §1.8；默认（RTFIT 未开）RT = {rowTop0:58,rowPitch:15.75,baseline0:70,nameX:78.5,numX:23.5}，仍沿用拟合常量且行距非 16.5；?rtfit=1 为旧拟合组。','默认与 RTFIT 两组都仍为拟合；应按 16.5 公式重算，另列中心已正确。')
add('HUD-F-09-01','ReplayButtons 锚点设计 (45,92)→1080p (22.5,919)；14 个子控件 = 13 个 Button/CheckBox + 1 个 DropDown(WatchPlayer)。','ALIGNED',
    'public/index.html:83;public/index.html:87;public/index.html:92;public/index.html:104',
    '规范 §1.9；DOM 共 13 个按钮/复选（4 checkbox + prev/next + restart + pause + 4 speed + statview）加 WatchPlayer = 14；首控件从 919+25=944 起（设计 50）。','—')
add('HUD-F-09-02','逐控件 1080p 左上坐标、尺寸、素材基名、状态数见 REPLAY-CONTROLS-FINAL §1；StateGroupActive 与 Pressed 同图。','PARTIAL',
    'public/index.html:87;public/index.html:92;public/index.html:95;public/index.html:97;public/index.html:104;public/app.js:116',
    '规范 §1.9；14 控件坐标/尺寸/基名与终版表一致；r30ApplyFaces 仅 Normal/Hover/Active 三态（按下 Active，StateGroupActive 无），Disabled 从未显示；Checkbox 为 Checked/Unchecked×Normal/Hover。','缺 Disabled 与 StateGroupActive；状态时机规范未解（HUD-F-09-06）。')
add('HUD-F-09-03','WatchPlayer：值区三片 DropDown{Left,Mid,Right}Value 三态；下箭头 Closed/Open 组；ValueBox 343×41→171.5×20.5 于 (22.5,922)；按钮 15.5×11.5 于 (171.5,928)；子列表 343×221、linesize 32、列宽 [64,285]。','PARTIAL',
    'public/index.html:83;public/app.css:86;public/app.css:94;public/app.css:96',
    '规范 §1.9；#watch-player (22.5,922) 171.5×20.5、三片 Value 图 Normal、wp-b left149 top6 15.5×11.5 与坐标表（22.5+149=171.5）吻合；文本用自加玩家名/色块；未实现下拉列表、16 张状态图。','无下拉子列表/ListBox/ScrollBar；三片与箭头仅 Normal；玩家名显示为自加标签。')
add('HUD-F-09-04','全部按钮 ClickSound=?button_ui（复选框无）；帮助键 300388(统计切换)/300321(全部可见)/300106/300107(上/下一章)/300108–300113(Restart/Pause/Slow/Normal/Fast/Faster)/300105(WatchPlayer)。','PARTIAL',
    'public/index.html:87;public/app.js:2879;public/index.html:92;public/audio-voice.js:116',
    '规范 §1.9；audio-voice.js:116-118 把 #replay-chrome .rg-btn 与 #speed-group、#btnStats 映射 ?button_ui（复选框无）；但帮助文案是手写中文 title（如「循环查看不同的统计表。」），未按 Help 键编号取原文。','帮助文本未由 300105–300113/300321/300388 原文表驱动。')
add('HUD-F-09-05','必须替换七项：Restart→PreviousChapter*；Slow→PlayChapter*；统计键→MinimapFilterAll*；复选框用 Checked/Unchecked×Normal/Hover；Pause 与 Normal 拆两键；删 R19 0.5×改播放与强禁 prev/next；默认皮肤按 hud_style。','PARTIAL',
    'public/index.html:95;public/index.html:99;public/index.html:104;public/index.html:125;public/index.html:97;public/index.html:100;public/app.js:90;public/app.js:2873',
    '规范 §1.9；Restart/Slow/统计键材质与暂停/常规两键已按表；复选框 4 图与 R19 强禁 prev/next 已删；但皮肤只支持 asia/afri 两套（见 08-02/10-01），hud_style 14 套未落实。','七项中六项已落实；默认皮肤按 hud_style 仅部分实现。')
add('HUD-F-09-06','Disabled 与 StateGroupActive 触发时机、四速度键倍率、按钮提示词义均无引擎依据；不得据实拍拟合补写。','CONFLICT',
    'public/index.html:99;public/index.html:100;public/index.html:101;public/index.html:102;public/app.js:2842',
    '规范 §1.9；默认四个速度键 data-speed=0.5/1/2/8，setSpeed 白名单 [0.5,1,2,4,8]，倍率为原型拟合；提示文案为手写近似（非 Help 原文）。','规范未解；默认启用拟合倍率与自拟提示词，禁止据实拍补写却已补。')
add('HUD-F-10-01','63 文明 civilizations.json 全带 hud_style（16 套）；每套 21 张图集材质 + 12 张时代盾（4 时代×Active/Hover/Normal）。','PARTIAL',
    'public/app.js:144;public/app.js:141;public/app.js:145;public/app.js:146',
    '规范 §1.10；R30_CIV_HUD_STYLE 63 项完整拷贝；但注释 141-143 自述工作区只有 CivAsia 与 CivAfri 两套贴图，其余 14 套统一映射 afri。','16 套皮肤与 12 张时代盾贴图只有 2 套可用；时代盾未绘制。')
add('HUD-F-10-02','盾选择函数 0x10362cce8/0x10362c4a4：当前时代×3 取该时代三项写 state 1/2/3/5；升级进度 clamp [0,1] 写 +0x390→AgeBar 进度。','ABSENT',
    '未找到（public/app.js:2554 ageBarState 仅返回标签与进度）',
    '规范 §1.10；默认无时代盾（app.css:27 已删），ageBarState 的 progress 只用于取目标时代文字；无 +0x390 进度条绘制、无三态材质选择。','盾随时代三态与 AgeBar 进度均未实现。')
add('HUD-F-10-03','五套皮肤（Greek/Macedonian/Persian/Puru/Thracian）时代名为 Archaic/Civic/Classical/PaphosImperial，不能拼 Shield<Age>Age，须按皮肤时段名取表。','ABSENT',
    'public/app.js:8;public/app.js:145',
    '规范 §1.10；AGE 常量固定「黑暗/封建/城堡/帝王」四名；r30SkinForStyle 仅 CivAsia/else afri，无五套特殊时代名表。','五套特殊皮肤时代名未实现。')
add('HUD-F-10-04','hud_style 字符串→材质名前缀的拼接点/运行时查表方式未定位（推断）。','UNPROVEN',
    'public/app.js:145',
    '规范 §1.10；实现以 r30SkinForStyle(style) 表查，仅 CivAsia→asia 其余→afri，并非引擎查表机制。','规范未解；实现查表为推断。')
add('HUD-F-11-01','blanktoppanel 图像 1920×54 CivAsiaTopbar、blankbottompanel 1920×73 CivAsiaBottombar；普通对局不显示（状态由引擎控制）。','CONFLICT',
    'public/index.html:14;public/index.html:15;public/app.js:62;public/app.css:216;public/app.css:217',
    '规范 §1.11 称普通对局不显示；默认 HUDFIX 未带参数时 {on:true,top:true,bottom:true}，渲染顶 26px 与底 37px 的 CivAfri 条（NEAREST 平铺）。','默认显示规范说不显示的装饰条，且高度为 26/37（半幅 tiled）非图像 54/73。')
add('HUD-F-11-02','字号换算 k=PointsSize/64（设计 px），1080p ×0.5→字号=PointSize×0.5（48→24、32→16、40→20、30→15、34→17）；FontIndex→字体文件绑定未解；中文 combined MSDF。','ALIGNED',
    'public/app.js:2521;public/app.js:2533;public/app.css:24;public/app.css:33',
    '规范 §1.11；资源值 17（34×0.5）、计时 20（40×0.5）、时代名 22（44×0.5）、记录表主文 15（30×0.5）、表头 16（32×0.5）均按 k 换算；字形来自 combined MSDF 预烘焙。','FontIndex→字体文件绑定规范未解；实现单一 combined 字体。')
add('HUD-F-11-03','九宫格 Surround 九片各 22×22→角 11×11；三组 BlackPanel_*（通知/事件/聊天/分数）、ListBox*、Objectives*。','PARTIAL',
    'public/app.js:165;public/app.js:172;public/app.js:177;public/app.css:44',
    '规范 §1.11；r28NineSlice 对 [data-bp9] 插入 9 片 BlackPanel_*，各 22px 源→角 11px（app.js:168-171）；事件/聊天/通知三处使用（index.html:53/57/131），分数榜默认隐藏。','仅 BlackPanel_* 一组九宫格；ListBox*/Objectives* 未用；分数榜无九宫。')
add('HUD-F-11-04','UIColors.json ColorTables 九组（例 Blue Text [110,166,235,255]）、ScoreInfoText [213,213,213,255]；R19_RTCOL 八色为实拍取样、属拟合，不得进正式版。','ALIGNED',
    'public/app.js:2095;public/app.js:2128;public/app.js:94;public/app.js:10',
    '规范 §1.11；R19_RTCOL 常存在但仅在 R19.rt（?r19=rt）时用于数值块底色（2128），默认用 PCOL；UIColors 未直接接入，默认玩家色为 PCOL。','R19_RTCOL 仍可由 ?r19=rt 启用（试验开关）；UIColors ColorTables 未接入默认。')
add('HUD-F-11-05','提示文本 40 个数字 Help 与 33 个 IDS_ 文本已解（playback/ui/evidence/i18n-keys.json）。','UNPROVEN',
    'public/index.html:46;public/index.html:48;public/index.html:49;public/index.html:50',
    '规范 §1.11；界面 title/aria-label 为手写中文（「目标（装饰）」等），未见对 i18n-keys.json 的 40 Help/33 IDS 的批量取用；未逐一比对全部 73 条。','未核对全部 73 条原文；多处可见文案与原文不同。')

# ---------------- MEN ----------------
add('MEN-06','局内主菜单唯一入口是「菜单」按钮与 Esc（MENU 默认键 F10，Esc 为关闭键）；原版默认可用。','CONFLICT',
    'public/app.js:4058;public/app.js:4250;public/app.js:2926;public/app.js:2929',
    '规范 p1-menus/SPEC.md §3 MEN-06；默认（无 URL 开关）MM_ENABLED 仅在 ?mainmenu=1 为真（4058 行），mmBind() 首个判断即 return（4250 行），Esc/F10 分支同时被门控（2926、2929）。','默认关闭原版功能：必须带 ?mainmenu=1 才能打开菜单；F10 已接但同样被门控。','规范 FINAL 未列 MEN-06，但主任务点名该候选，按 p1-menus/SPEC.md §3 单列一行。')
add('MEN-08','dialogingamemenu 按钮每次刷新由重建函数 0x1035893a8 按谓词选表 A（13 项）：退出/选项/取消无条件；统计 w22≠0；加载 w25≠0；重新开始 byte[A+0x91]==0 且 obj+0x24!=1；CA 旁观为独立控件、条件未找到。','PARTIAL',
    'public/app.js:4079;public/app.js:4093;public/app.js:4095;public/app.js:4216',
    '规范 FINAL §2；默认 mmAvailability 返回 exit/options/cancel 恒真，stats/load 默认 true，restart 需 restartLockedA91/restartIsReplay24 均非真，ca 默认 true；字段语义未定名、CA 条件缺失，七项默认全显。','条件字段无来源，谓词仅占位；CA 条件未定名（规范未定）。')
add('MEN-18','时间表页 TimeLine 是 CPU 自绘 RGBA 画布 1884×1096 设计，挂 Image (680,0)，实拍 942×548 @ (332.5,281)；含玩家人口带、世界人口曲线、事件（奇观/战斗/时代升级）、最多 12 刻度与图例；数据来自统计链，网页拿不到时整块透明只留外标签。','ABSENT',
    'public/app.js:3501;public/app.js:3509;public/app.js:3519;public/app.js:3562',
    '规范 FINAL §3；drawStatsTimeline 只画三个静态标签与提示条，无 942×548 画布、无人口带/曲线/事件/刻度绘制（3562 note 自述透明）。','统计链数据缺失（规范未定写入方/采样步长）；时间表未实现。')
add('MEN-19','统计页逐列取值：军事 0/0x29/1/0x2a/0xa/3；经济 0x25..0x28/0x1c/0x2c 与 0x20；科技 7/0x11/研究百分比/时代时间；社会 12 或 34（模式==1 取 12 否则 34）、0xd、0x1b、5、0x16；从不读 36。','PARTIAL',
    'public/app.js:3324;public/app.js:3367;public/app.js:3374;public/app.js:3376',
    '规范 FINAL §5；页 2–5 由 hud-extra 的 mil/eco/tech/soc 字段供给：军事/经济/科技列均有值；社会首列 socFirst 无数据时填 0，第二列 castles、relicsTaken/relicGold/maxVillagers/survived；表头仍「世界奇观总数」，不读 36。','模式字段缺失，首列以 0 占位；表头未按模式改；概览五桶未闭环。')
add('MEN-20','研究百分比 = trunc(100×已完成研究数 ÷ C)，C=0x103228ee0(player+0x6a0)，C<1 用占位符；C 谓词未化简，数据等价 B−6（8/8 吻合），非逐字段推导。','PARTIAL',
    'public/app.js:3367;public/app.js:3562;scripts/extract-hud-extra.mjs:51;scripts/extract-hud-extra.mjs:117',
    '规范 FINAL §5；页面读 hud-extra 预计算 researchPct（extract-hud-extra.mjs:51 researchPct、117 注明 H1 floor(100*VPM[17]/(B−6)) 推断 8/8），未在运行期按 C 函数计算；8 人值 59/72/70/73/25/38/56/55 与参考一致。','分母完整谓词规范未闭环；采用数据等价写法。')
add('MEN-22','选项屏：5 页签（界面30/图像28/音频33/游戏31/热键0，共 122 项）；复选框65/下拉24/滑杆19/标题14；页签 500×180 于 x=525/975/1425/1875/2325；底部 Confirm/Cancel/Reset 各 500×70；122 项中 71 项坐标已推、51 未定。','PARTIAL',
    'public/mainmenu/options/options-data.js:1;public/mainmenu/options/options.js:9;public/mainmenu/options/options.js:13;public/mainmenu/options/options.js:296',
    '规范 FINAL §4；options-data.js 实载 5 页 122 项（30/28/33/31/0，Heading14/DropDown24/CheckBox65/Slider19），类型与数量一致；但界面/图像/音频/游戏页只有图像页按 1366 实拍换算，其余按同一面板样式近似纵向堆叠（options.js:9-13 注 approx）；坐标表载 71 定/51 未定。','51 项未定坐标按近似堆叠；未按 XAML 模板精确布局；热键页数据来自另取 hotkeys.json。')

# ---------------- OV ----------------
add('OV-01','血条显示由设置键 0x50 的值 M∈{0,1,2,3}、敌我关系 rel、实体位域 flag、受伤显示窗口共同决定（完整真值表 FOURTH §2）；rel=0xF 不可见；M=0 不画。','PARTIAL',
    'public/app.js:1322;public/app.js:1345;public/app.js:1351;public/app.js:3858',
    '规范 §2.1 已证实（引擎）；实现 hpR30Visible 用名称 classic/default/always/none（1332 MODES），R30-HP 报告自述真值表不能由指令直接推出（用帮助文本），M 数值映射未证；有 selected 即画、default 己/盟仅受伤窗、enemy 非 classic 受伤窗、none 不画。','M 数值→模式映射未证；flag/普通单位选中路未还原；实现真值表为语义近似。')
add('OV-02','血条为屏幕空间顶点叠加：HUDStatusBars 只做顶点色直通；每条由外框、内芯、按生命比例填充三段四顶点组成。','PARTIAL',
    'public/app.js:1420;public/app.js:1423;public/app.js:1426',
    '规范 §2.1 已证实（引擎）；drawHpBars 在 2D canvas 用黑底矩形（框+槽合一）加一个按比例的内芯 fillRect，不是三段顶点四顶点提交，也非着色器直通。','缺独立外框与底槽两段色；颜色/厚度取自近似。')
add('OV-03','条矩形取实体两组字段之一（M==3 用 [e+0x5c]/[e+0x54]/[e+0x58]，其余用 [e+0x108]/[e+0x100]/[e+0x104]），经四次投影与界面缩放得 1/32 与 1/4 像素固定点厚度，乘界面放大系数 [设置+0x16c]。','PARTIAL',
    'public/app.js:1333;public/app.js:1367;public/app.js:1370;public/app.js:1374',
    '规范 §2.1；hpR30Thickness 按 t=((s11−1)*2)*(2.5−s13)+s13，w24=trunc(t*32)、w8=trunc(t*4)，h=w8+3；实体 extent 字段不在行数据，取 s9=s10=0.5、s8=1.0，py=24*scam；UI sUi/s13/mag 取中性值。','位置/高度为暂定；无 z 通道；未按 M 分支取两套 extent 字段；UI 缩放运行期读值未证。')
add('OV-04','填充与底槽取实体字段 [e+0x638]/[e+0x63c]（256 项运行时颜色表索引），外框透明。','CONFLICT',
    'public/app.js:1331;public/app.js:1391;public/app.js:1386',
    '规范 §2.1；默认 HP_R30.COLORS = {0:"#4a79d0",1:"#ff0000",7:"#ffb415"} 为旧实拍拟合；仅索引 0/1/7 有值，其余回退 PCOL 且 inferred 时跳过不画（1386）。','运行时 256 色表未接入；默认用实拍拟合三色，违背「以原版为准」；其余玩家色跳过。')
add('OV-05','受击闪条：[x19+0x198]∈[0,100] 且选中/本体一路为真时，在主条右端画比例×0.01 的条，颜色索引 [0x104d38000+0x160]，宽 w28+0xf、高 w26+0xe；受伤窗口约 3000 单位（3 秒）。','PARTIAL',
    'public/app.js:1432;public/app.js:1434;public/app.js:1436;public/app.js:1411;public/app.js:4325',
    '规范 §2.1；有 ST.hpFlash/r.fl 且选中时画，宽 w24−1、高 h、y=主条顶+14（R30-HP 修正：实际在主条下方非右端）、比例 min(1,flv/100)；默认行数据无 fl 字段，仅 api.setHpFlash 可注入，默认不出现；颜色白为暂定；受伤窗 3000ms 有。','默认无闪光值来源→不绘制；颜色/几何暂定；规范 OV-05 的右端描述已被 R30-HP 修正。')
add('OV-06','原版有独立选中绘制函数（display_object_selection/draw_multi_object_outline/draw_object_outline 等），几何与触发未恢复；参考中只有血条级反馈；网页自造金环与名字牌无原版依据。','UNPROVEN',
    'public/app.js:1860;public/app.js:1404',
    '规范 §2.2；规范称几何/触发未恢复（待验证）；实现已在 1860 行删除自造选中椭圆金环；selectedId 来自点击/API，并驱动血条 selected 与选中卡。','规范未解；原版选中轮廓/名字牌未实现（金环已删）。')
add('OV-07','SpritesSLD_ps passID==2 时，元数据 2 位编码∈{0,2} 且描边门控放行，取四对角邻点 alpha≥0.5 的计数，0<count<4 则输出 OutlineColors[owner]。','ABSENT',
    '未找到',
    '规范 §2.3 已证实（引擎/着色器）；app.js 全局无 outline/occlusion 绘制代码（grep 仅注释）；默认无遮挡描边。','无功能；触发门控本身规范未恢复（OV-08）。')
add('OV-08','描边触发（待验证）：OUTLINE_STATE 由 RGE_Sprites::draw 传入，调用者未找到；DAT occlusion_mode 多值语义未证实。','UNPROVEN',
    '未找到',
    '规范 §2.3 等待验证；实现无描边门控；occlusion_mode 未读取。','规范未解（触发条件）。')
add('OV-09','受损层：passID==1 按顶点 v2.x 的受损强度三段权重采样受损图集三通道，加权 clamp 到 0.65 后乘色变暗。','ABSENT',
    'public/app.js:3910;public/app.js:3912;public/app.js:1869',
    '规范 §2.4 已证实（引擎/着色器）；ST.layers.damage 恒 false（1869 layerMode damage:false），3910 注释 SP-13 damage layer 不画；默认只叠加 player/shadow 近似层。','damage 层未实现（SP-13）。')
add('OV-10','受损强度写入者未定位；建筑受损火焰来自 DAT damageSprites（25%/50%/75% 三档），触发待证。','UNPROVEN',
    'public/app.js:3836;public/app.js:3838;public/app.js:1795',
    '规范 §2.4 未解；默认 ST.flmEnabled=false（仅 ?flm=1 开），FLM 叠层按 damagePercent 选 damageSprites 一项（第 427-465 行注释与 drawFlmOverlay）。','规范未解；默认关闭，仅试验开关 ?flm=1。')
add('OV-11','废墟是独立 _rubble_ 精灵（drawLevel 6），不是叠加物；_destruction_ 为 drawLevel 20。','ALIGNED',
    'public/app.js:1591;public/app.js:1597;public/app.js:1614;data/world-sprites.json',
    '规范 §2.5 已确认；实现按 ws[5] 取 drawLevel（data 中 _rubble_ 示例 dl=6、_destruction_ dl=20）并随绘制列表按 dl 排序，作为独立 0x30 实体精灵而非叠加。','—')
add('OV-12','原版有 DoDrawRangeIndicator、SetGatherPointForSelected 等符号，但函数体与几何未恢复；CA 的 RangeCircleDrawer/GatherPointDrawer 可参照。','UNPROVEN',
    '未找到',
    '规范 §2.5 待验证；app.js 无射手圈/集结点绘制代码（grep RangeCircle/GatherPoint 仅注释命中）。','规范未解；默认无射程圈、集结点。')
add('OV-13','CA 参照：overlay 顺序 HealthBar → SelectionOutline → ConversionHint → RangeCircle → GatherPoint。','PARTIAL',
    'public/app.js:1891;public/app.js:1896',
    '规范 §2.5（CA 参照）；默认只画 HealthBar（drawHpBars 于世界后处理之后、小地图之前），无 SelectionOutline/ConversionHint/RangeCircle/GatherPoint。','仅有血条一层；其余四类叠加不存在，顺序无法体现。')

def clean(v):
    return str(v).replace('\t',' ').replace('\r',' ').replace('\n',' ').strip()

header = ['rule_id','statement','status','impl_ref','evidence','gap','note']
lines = ['\t'.join(header)]
for row in R:
    row = [clean(c) for c in row]
    assert len(row) == 7, row
    lines.append('\t'.join(row))
open(OUT,'w',encoding='utf-8').write('\n'.join(lines)+'\n')
print('rows', len(R))
print(collections.Counter(r[2] for r in R))
ids = [r[0] for r in R]
print('dups', [k for k,v in collections.Counter(ids).items() if v>1])
for r in R:
    for i,name in [(1,180),(4,200),(5,120)]:
        if len(r[i])>name: print('TOO LONG', r[0], i, len(r[i]), r[i][:60])
