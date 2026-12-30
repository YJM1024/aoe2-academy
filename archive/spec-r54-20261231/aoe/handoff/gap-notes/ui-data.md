# HUD / 统计页 / UI 与数据正确性：现状、缺口、获取途径（只读调研）

> 2026-12-20，只读调研员 gap-ui。只读；**未启动游戏 / Capture Age / 浏览器 / 测试**，未改任何既有文件，唯一写入本文件。所有数字取自既有报告与数据文件，未现场重测。
> 主要依据：`playback/game-ui/README.md`（§9–§10.21）、`evidence/run29-hud-verification.json`、`evidence/run29-hud-metrics.json`、`NOTES.md`、`playback/ui-review/round2.md` + `end-implementation.md` + `stats-implementation.md`、`playback/stats-research/README.md` + `RESEARCH-PERCENT-INVESTIGATION.md`、`playback/ui/README.md`、`playback/reference/README.md` + `supplement/README.md` + `index.json`、`handoff/MAC-SETUP-NOTES.md`、`handoff/gap-notes/windows-inventory.md`、`public/app.js`。
> 口径提醒：本批参考是 Windows 机 1920×1080 中文、短录像 `SP-Replay-20261217-223536.aoe2record`（9487 帧、末帧 world 773,272 ms），采集时模组 0/16。全文「参考 04–09」指 `playback/reference/supplement/game/`。

## 0. 结论摘要

1. **UI 层尚未 1:1 签收。** 自动检查（46/46）只证明 DOM/状态/交互符合实现约定，不等于像素达标；所有 SSIM 记录的 `anchor.eligible` 均为 false。统计页是唯一接近门槛的区域：得分 0.980826、社会 0.980238 整屏 ≥0.98 且四区 ≥0.95（仅数值过线）；军事 0.979297、经济 0.976188、科技 0.973850 未过 0.98，科技页因研究百分比缺数据**明确不可签收**。HUD 整屏只有 0.16–0.23，选中卡 0.5995 / 0.6621，终局结束提示整屏 0.613845、UI 局部 0.45–0.80，全部远低于 0.98/0.95。
2. **大部分 HUD 差距不是「缺数据」，而是实现/素材/校准缺口**：HUD 整屏低分主要被世界层（地形/贴图/光照/相机）拖累；纯 UI 侧仍缺系统字体替换、顶栏副元素、小地图真实绘制、选中卡统计列/进度条/指令图标、终局提示精修、终局 HUD 状态清理、终局主菜单、中局统计入口。这些多数可在 Mac 用现有解包素材与参考图离线继续改。
3. **真正缺数据/规则的只有少数几项**：研究百分比、Workers/IdleWorkers/AgeBar、选中卡属性数值与生产百分比、产兵图标带身份映射、小地图真实归属图、时间表页、奇观正例、相机真值。前四项需要运行时导出或 hook（重读已采集数据不够）；研究百分比缺的是**口径/规则**而非原始字段。
4. **参考锚点缺口**：没有时间表页、没有确认的废墟/消失、没有单独确认的单位死亡/尸体、没有非 TC 的己方单位/建筑选中、没有 AgeBar 升时代过程、没有空闲村民>0、没有胜利/失败横幅、没有终局菜单之外的其他交互态；`work/shots` 528 张 1920×1080 连拍尚未按 UI 状态编目，是零成本可挖的候选锚点。

## 1. 已实现什么、验证到什么程度

### 1.1 最近一次默认路径运行

- **t90 音乐预览轮**：`run29-hud-verification.json`，generated 2026-12-19T06:23:50Z（Windows Chrome；shots 13；consoleErrors 0；cleanup 后残留 0、server 退出；memoryMid 10 点，总 1578 MB / 最大单 renderer 1019.9 MB），**46/46 项 PASS**。证据落盘时检查项 1–28 覆盖 HUD、终局提示、统计；29–37 为 t79 插值（默认 ON）；37–45 为 t90 音乐预览（PREVIEW，非 1:1）；46 为 `?interp=0`。
- **t89 终局提示**：独立 fresh 验证 28/28 PASS、11 图、0 console error（`statsDrawMs 36`）；t89 后统计六图 sha 与 t88 相同。
- **t94（2026-12-20，decay-lite-tight）**：只在 Mac 跑 `verify-decay-tight.mjs` 的 A/B（off 8/8、on 7/7 PASS、console error 0、admissionViolations 0）、6 全幅 + 9 裁切；**默认仍 OFF，未重跑 verify-run29-hud 的 46 项**，HUD 截图未重拍。t94 的页面级截图是项目自己的旧版回放，不是原生真值。

### 1.2 已实现并被检查覆盖的 UI

- **顶栏/时钟**：资源数值（Math.floor、无千分位）、人口、时代盾（CivAfri 默认 8 文明）、单行时钟 `00:07:01 (快 - 2.0) (极限)`；隐藏 native 副行/徽标/定位器。9486 终局画面资源 14755/1729/134/6034、人口 153/220、帝王 IV 与参考 02 一致；6780 时钟含分钟/小时补零与后缀。
- **比分榜**：8 行 DOM 排序（6780：4,3,2,1,8,7,6,5；9486：3,4,2,1,8,7,5,6）、每行双分（总/军/经）、删除线（P5@6780；队 2 四行@9486）、玩家色块、文明徽 `sb-civ-<slug>`、时代盾、团队来源 `hud-extra.teams`；9486 P3 29456/25686、P6 5383/7158、分母 25686/7158。
- **小地图**：简化地形底 + 单位点阵 + 相机框 + 右下 2 个角按键；`state.minimap` 可读。**不是**原生小地图渲染。
- **日志/聊天/回放控制条**：DOM 行由 `logs.json`/`chat.json` 驱动；6 个传输键（播放/暂停、速度、循环等）、历史行颜色/双连字符/聊天前缀已按模板修过；底部记录表（RecordPanelTableFull）8 行。
- **选中卡**：TC（m109，实体 2751，HP 4693/4800，q 村民 293，AFRI 面板）与敌方兵营（m12，3740，HP 1800/1800，P8 橙色条+「敌对」）；标题/所有者/文明/玩家色/HF 数值；仅 TC、兵营两种头像；`select→clearSelection` 记录表恢复；顶栏资源/人口与参考 02/10 主值一致。
- **终局**：9486 自动弹 `#end-screen`（t89 28/28）；拦截 Space/方向/Home/End/wheel；「返回地图」关提示留 9486 HUD，「离开地图」disabled+中文说明；统计 overlay z40 可叠在提示上；关闭统计回提示。
- **统计页**：六 tab（得分/军事/经济/科技/社会/时间表），时间 00:12:53；得分 40/40 格、8 玩家、队伍横幅、皇冠（P1–P4）、MVP 绶带（P3/P8）、星标（P3 军事/总分、P4 经济/科技/社会）；军事 48/48；经济 48/48（含 P1/P2 贡品星）；科技：封建/城堡/帝王时间、已探索地图百分比、研究数量 8 行来自 VPM[17]（49/66/59/65/4/29/43/30，8/8）；**研究百分比 8 行留「—」**；社会 48/48（存活至结束 8/8，最多村民 48/48）；**世界奇观总数 8 人全 0，候选 VPM[36]，无正例**；时间表页仅空态；其余 page 数据 48/48 取自 VPM 候选并已对照；tab 切换保持数据、关闭后回 HUD。
- 这些是「功能/数据正确性已对齐到可验证范围」，**不是像素签收**。

## 2. 最近 SSIM 与门槛（不重算，原样抄录）

门槛：整屏 SSIM ≥0.98，且卡片/分区 ≥0.95（用户固定门）。`run29-hud-metrics.json`（2026-12-19T14:25:49Z，`measure_ssim.py` 单对）备注：全部 `anchor.eligible=false`，`metric_pass` 只表示数值门槛，HUD 整屏被世界层主导不得当验收。

| 统计页 | 整屏 SSIM | MAE_RGB | tabs | title | table | footer | 数值门槛 |
|---|---:|---:|---:|---:|---:|---:|---|
| 得分 04 | **0.980826** | 1.46629 | .9588 | .9601 | .9700 | .9551 | 过（仅数值） |
| 军事 05 | 0.979297 | 1.566962 | .9590 | .9601 | .9690 | .9551 | 整屏差 0.000703 |
| 经济 06 | 0.976188 | 1.752679 | .9589 | .9601 | .9605 | .9551 | 整屏差 0.003812 |
| 科技 07 | 0.973850 | 1.835195 | .9588 | .9601 | .9540 | .9551 | 未过且缺研究% → 不可签收 |
| 社会 09 | **0.980238** | 1.516874 | .9589 | .9602 | .9716 | .9551 | 过（仅数值） |

- 五页四区全部 ≥0.95；整屏离 0.98 的差距全在 table/footer 等区域（footer .9551 是五页共同短板；table_player_area 曾测 .9021）。历史：军事 .979010→.979154→.979297，经济 .976047→.976007→.976188，科技 .973601→.973767→.973850，社会 .979991→.980096→.980238。
- **HUD 对拍（诊断，anchor=false）**：世界层不同相机/不同渲染导致整屏不可比，看分区。

| 快照 vs 参考 | 整屏 | 资源栏 | 时钟 | 比分榜 | 小地图 | 回放控制 | 选中区 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 6780 vs 补充 10（422.1 s） | .169526 | .3423 | .1684 | .2170 | .1427 | .5215 | .3449（日志 .2602/聊天 .1539/菜单 .5527） |
| 9486 vs 补充 02 | .158263 | .3249 | .1332 | .2115 | .1367 | .4983 | .6118（日志 .1101/聊天 .1019/菜单 .4223） |
| 5745 选 TC vs 补充 14 | .228270 | .4158 | .2238 | .2171 | .1496 | .5170 | **.5995**（MAE 26.60） |
| 7412 选兵营 vs 旧 18 | .160214 | — | — | — | — | — | **.6621**（MAE 18.02） |

- **终局结束提示 vs 补充 01**：整屏 .613845（MAE 10.184）；UI 局部 title .4500 / crest .7286 / top line .7977 / band middle .7352 / divider .7624 / buttons .4662 / bottom ornament .6017 / bottom line .7472。无一区 ≥0.95。

## 3. 已知视觉差异：实现缺口 vs 数据缺口

### 3.1 实现/校准缺口（素材、数据已具备，Mac 离线可改）

| 缺口 | 事实/数字 | 建议入口 |
|---|---|---|
| 统计页像素残差 | 星标 25 格中 19 格下移 1px 更优；参考星标数值更粗（需真正加粗/膨胀，gamma/gain 仅 +.000025）；经济贡品 P1 文字左移约 19 px + 左裁 x1408，cell .851→.871、full +.000089；tabs/title/table/footer 均 .95–.97；footer .9551、table_player_area .9021、legend .9664、team .9764 | `public/app.js` `ST_*` 常量（1541–1583）、`drawStatsDetail` 1818–1890、`drawStats` 1891；脚本 `bake-font.py`；回归用 `work/run29-hud-metrics.json` 同款口径 |
| 字体不是原生 MSDF | MSDF 桶 10/13/14/16/20/22/26/30 各 1,328 字、100 桶 8 字，共 10,632 条目；`missingFromAtlas=['缆']`；`combined` 有 5,559 CJK；选中卡/日志/聊天/比分榜标题/小地图辅助仍用系统 CJK（非游戏字形）；MSDF 只有 1.1px 影子无描边；FontIndex 2（combined_sansserif）未接入 | `scripts/bake-font.py` → `data/font-msdf-mini.json/.png`；`app.js` `fontBucket/tintedGlyph/drawText` 903–960、`drawSelectionCard/drawHudText` |
| 日志/聊天框 | CSS 近似 BlackPanel，不是真正 9-slice；行高/宽度随参考裁剪；历史行保留策略（9486 有 5 行日志+多行聊天 vs 参考 02 仅 1 条聊天） | `index.html` DOM+`app.css`；`updateHUD`/`drawHudText` 1171–1250；时点清理规则需状态机 |
| 小地图 | 简化橄榄底+点阵；4 个角按键只做了 2 个，缺金色相机环、缺「战雾」勾选态、缺 **WatchPlayer 下拉** 动态；参考是彩色地形+玩家占领区+金色相机框 | `drawMinimap` 877–933；素材 `/ui/CivAfriMinimap*` 已提取；真实底图见 3.2 |
| 回放控制条 | 6 个传输键 vs 参考整排；第一键疑不是 `PlayChapter`（参考像 `|◀`）；第三键用镜像 `DefaultSpeed`；0.5× 也是镜像（未找到 Slow 独立源）；`DefaultSpeed` 与 `1×` 金色高亮重叠；两个复选框（Fog of War/战雾应为勾选态）是手绘图标非原素材；WatchPlayer 静态 | `app.js` `drawHudText` 的 controls 段、`index.html`、`app.css`；素材 `DefaultSpeed/PlayChapter/...` 已在 `public/ui` 或 `/ui-afri` 路由 |
| 比分榜细节 | 标题/标题双标题已清；剩余是逐像素字重/间距与 9486 行序目视未最终确认；旧参考含结束横幅字样 | `drawScoreboard` 1048–1079、`SB_*` 1021–1046；已有 DOM 验证 13/15 |
| 选中卡 | 只支持 2 种头像；**无统计列**（驻留 15/15、攻击 5+5 等全未画）；**无生产百分比与条填充**（只有空的红条 462,975,142×8）；无右侧指令/生产图标网格、无右下「+」；生产名仅 `r.t===80` 且只在队列/`MakeObjectAction` 中取第一个名字 | `drawSelectionCard` 1099–1140；`updateSelection` 1280；`index.html #selection`；素材来源 `commandpanel.json`（Windows） |
| 终局提示精修 | 中央小盾是 `END_SHIELD.src=[450,86,130,162]` 从大盾裁切（参考是平面银灰剪影+细剑）；按钮用 `ButtonRedNormal` 非等比铺 310×50，实测颜色≈131/8/14 vs 参考中位 107/5/11，边角不同，精确源未证；标题 bucket100 非等比 sx1.365/sy1.174 近似；暗带 alpha 为反推；结束提示的独立分隔饰未找到 | `app.js` `drawEndScreen` 1967–1991、`END_*` 1940–1970；资产 `data/end/`、`public/end-assets/`；`index.html #end-screen` 128 |
| 9486 终局 HUD 状态 | 参考 02 无 `#btnStats`（原型入口）、无「乐进 已投降」横幅、左侧只留 1 条聊天且无事件日志；run29 9486 三样都在；相机 `fitCamera` fit 的是 P1 TC 均值而非参考城市构图 | `showFrame` 1343、`updateHUD`、`openEndPrompt`；`index.html #btnStats` 122（应仅 debug/菜单可见）；相机属世界层 |
| 未实现的界面 | 旧参考 03 终局主菜单（退出当前游戏/统计/加载游戏/使用 CA 旁观/选项/重新开始/取消）、旧参考 20 中局统计入口（当前 `#btnStats` 只终局显示）、统计 tab hover 提示条行为、重玩/CA/返回地图按钮真实行为（现为静态/占位）；终局「离开地图」无浏览器目的地 | `index.html`、`app.js` `bindEvents`、`openStats/closeStats` 1927–1940 |
| 顶栏静态件 | 资源主值/盾已做；资源与人口下的 Workers 副计数、产兵带、AgeBar 未做（属 3.2 数据问题）；`CivAfri` 外观路已走通但 9486 参考是 asia 默认，当前没有 Afri 原生参考对拍 | `updateHUD` 1171、`drawHudText` 1143；`updateRecordTableDom` 962–1000 |

### 3.2 缺数据/缺规则（UI 只能留空或占位）

- **研究百分比**：见 §4；科技页不能签收不管像素多高。
- **Workers / IdleWorkers / AgeBar**：见 §5。
- **选中卡统计**：驻留 15/15、攻击 5(10)、护甲 5/7、射程 6、箭数 2、人口 5 等参考可读，但 `masters-mini.json`/scene row 只有 id、hp、mh、o、t、q、pa 等，没有 garrison/armor/attack/range；需要 **DAT + 运行时研究加成** 才可能算，且 `15/15`、`5/7` 的当前/上限语义需引擎确认。生产百分比：只有一个 `workDone` 样本 2.345→参考 4%、51.405→参考 83%，无总工时字段，`2.345/0.04≈58.6`、`51.405/0.83≈61.9` 不等于 `25×2.2=55`，疑工时基数/前摇/多段队列；不能反推通用公式。产兵带图标身份/数量映射（参考 10 约 13 枚、参考 14 为 9 枚、旧参考 18 为 3 枚、参考 02 两行）没有找到布局/数据源。
- **小地图真实底图**：需要地形/归属渲染（地图数据在回放/派生，渲染引擎或预先烘焙的小地图位图不在工作区）。
- **时间表页**：无参考 + 无数据结构；VPM 的 21 个 timeline 素材只是图标，不构成页面。
- **世界奇观总数**：VPM[36].attribute=174（VPM[36] 是唯一 attribute 174；与 PlayerAttributes.totalWondersBuilt=164 的 +10 规律一致），但本场 8 人全 0；`totalWondersBuilt` 在短/长录像 validate 中都没见非零；无正例就不能确认真通用口径/星标规则。
- **队伍盾/名条规则**：素材仅 team_shield_01/02，只验证过 2 队；同分并列/星标归属/MVP 规则部分为推断；参考只一场比赛。
- **相机/构图真值**：回放无相机字段，fitCamera 是启发式；终局整屏永远不可比（属世界层，但决定 HUD 对拍分母）。
- **事件文本**：`playerchat.channel` 未落线；`entitykilled/notificationfarmorfishtrapdied/notificationwonder` 在 Event 流未观察到；受击警告/市场交易无文本模板；日志系统行（建造/摧毁/升级）部分靠差分推断。
- `t94 decay-lite` 只是世界层：默认 OFF；不改变上面任何 UI 数字（run29 截图未受影响也未重跑）。

## 4. 研究百分比（科技页第 6 行）为什么是「—」

- **参考值**：8 名玩家 59 / 72 / 70 / 73 / 25 / 38 / 56 / 55（`stats-research/work/crops/07-research-count-percent-3x.png`，高倍裁切复核过，与上一轮一致）。**分子已有 8/8**：研究数量 49 / 66 / 59 / 65 / 4 / 29 / 43 / 30 = `VPM[17].currAttributeAmount` = `PlayerAttributes.technology`（VPM[17] group 3、attribute 21）。
- **若按 round(100×已研究/可用) 反推整数分母**：83 / 92 / 84 / 89 / 16 / 76 或 77 / 77 / 55；即还差未研究但计入「可用」的科技 34 / 26 / 25 / 24 / 12 / 47 或 48 / 34 / 25。找不到这组数或任何直接向量。
- **已排除**：153 个 `PlayerAttributes` 数值、18 个 `Player` 标量、530 个 VPM 数值向量、4 个 `scoreItems`、6 个 `scoreGroups`，无任何单向量/两字段比值能复现；`allTechAchieved` 恒 178 → 28/37/33/37/2/16/24/17（0/8）；按 `ResearchState.state` 的 10 集合×16 过滤、成本加权、`futuravailableunits.json` 文明科技树节点计数等组合搜索，最好只有 **6/8**。
- **最佳候选仍不合格**：`ResearchState.state∈{1,2,3}` 且 `Technology.buildObjId≥0` 并排除 5 个 Trade 伪科技（1216/1217/1264/1359/1373）→ 分母 83/92/85/89/17/76/77/55 → 59/72/69/73/24/38/56/55（P3、P5 各多 1）；逐人再剔一条无法证明是规则，不能交付。`allTechAchieved` 不是分母，`分` 也不是。
- **缺的是什么**：不是「没采集 raw」——`state-last.json` 已有 `ResearchState.state` 和完整 `World.technologies`；缺的是**引擎/统计页对每玩家 availableTechCount 的判定规则或该汇总值本身**（例如 by-civ 科技树、建筑可用性、贸易伪科技、是否按队共享、四舍五入/截断）。单个终局样本无法区分竞争口径。
- **最小后续求证**：(1) 引擎/统计界面每玩家 `availableTechCount` 或可用科技 ID 列表/位图，拿到终局 8 个整数直接验 round(100×technology/availableTechCount)；若成立再决定 viewer 读字段还是 derive 转发（只改 state 导出，不需重录整场）。(2) UI/引擎公式说明。(3) 多一个结果不同的参考样本。外部文本（英文「Percentage of technologies researched of the total possible for each player's civilization」；Hotfix 85208 只统计 actually available）只校准语义，不给可算分母。
- **当前处理正确**：viewer 保持「—」；**禁止**用研究数量/研究分数/allTechAchieved/猜测分母填数。

## 5. R2-03「Workers / idle / AgeBar」等「数据源未证」具体所指

`round2.md` R2-03（P0，顶栏与计时）列出的未证项，现在逐一对应到事实：

| 项 | 参考里长什么样 | 现有数据/代码状态 | 缺的具体是什么 |
|---|---|---|---|
| 四个资源图标内 `Workers` 副计数 | 参考 10 可见木0/食0/金1/石0、人口18、空闲0 等小字（按资源分别计数） | `hud-players` 行只有 `f,civ,c,f,w,s,g,pop,cap,age,score,st,res,sg`，无人数；`resourcepanel.json` 只有 5 个名为 `Workers` 的 Label（Help 42011/42010/42012/42013/300322，FontIndex 0、32px、白字黑描边） | 每玩家按资源的当前采集者人数。需要按村民当前任务/资源点的运行时统计；derive/raw 未导出。控件名不等于字段 |
| `IdleWorkers` 空闲数 | 参考 10 等显示空闲 0；位置 (522,28) 30×16 | `hud-players` 无；`PlayerAttributes` 只有累计量 `villagerIdleSecondsTotal`/`villagerIdlePeriodsTotal`，**不是当前闲置人数** | 当前闲置村民数（或能算出它的每村民状态）。用累计秒数替代是错误口径 |
| `AgeBar` 升时代进度 | 静止期只显示时代盾；升时代时顶栏红色进度条 + `AgeTextLabel`（ProgressBar 625,15.5,189×26，材质 AgeBar） | 现有数据只有 `age` 整数值 0..3（9486 P1 age=3）；无进度字段；当前静态时代盾 | 当前时代升级的进度 0..1（或开始/总时长）。`widgetui` 只给条的位置/材质，不给绑定字段；不能凭 `age` 画 |
| 资源栏下产兵/状态图标带（带数量角标） | 参考 10 约 13 枚、14 为 9 枚、旧 18 为 3 枚、终局 02 两行 | commandpanel.json 有 171 controls/109 materials，但未定位产兵带布局/图标身份/数量语义；run29 未做 | 图标身份、顺序、数量、角标来源；需查 UI 布局 + 运行时队列/生产状态 |
| 时代盾 | 已实现（CivAfri 默认 8 文明） | t84 补齐；参考 10/14/18 与 02 为 asia 皮肤，run29 走 Afri，无 Afri 原生对拍 | 仅缺另场景的 Afri 原生参考；不是数据缺 |
| 资源/时钟格式 | 已实现（floor 无千分位、单行时钟） | 见 §1.2 | 无 |

- 这些不是「有个字段没转发」：`prepare-data.mjs`/`derive` 都没有采集人数、闲置数、时代进度。`round2` 的建议是「留空或只显示时代名；需新增派生」；HANDOFF 也写明 R2-03 的 Workers/idle/产兵带/AgeBar 数据源「未证实可用」。
- 补充：`state-last.json` 的 `victoryPointMap`/`PlayerAttributes` 里未见现成的 workers/idle/agebar 百分比汇总；`villagerIdleSecondsTotal` 的语义是累计。

## 6. 获取途径分类（每种缺口怎么补、怎么验）

### 6.1 Mac 离线（现有数据/参考/已提取素材即可，不需 Windows、不需运行游戏）

| 可做的事 | 改哪里 | 验证方法 |
|---|---|---|
| 统计页继续压 SSIM：星标 1px/加粗、贡品左移+裁切、footer/table_player_area/legend/team 残差、tabs/title 字距 | `public/app.js` `ST_*` 1541–1583、`ST_DETAIL_CAL` 1812、`drawStatsDetail` 1818、`drawStats` 1891；`ST_CELL_DX/DY/SX` 1551–1554 | Mac 跑 headless Chrome（Chrome 159 已装；`work/verify-decay-tight.mjs` 是 Mac 适配范本，`verify-run29-hud.mjs` 含 Windows 路径需改 `SMOKE_CHROME`/freeMB/rss）重拍，再用 `measure_ssim.py` 同口径算整屏/四区；目标是军事 .979297→≥.98、经济 .976188→≥.98，同时不破坏已过线两页 |
| 烤更多字形、用 MSDF 替换选中卡/日志/标题/小地图的系统 CJK；补描边；接入 FontIndex 2 | `scripts/bake-font.py` 的字符集/桶 → `data/font-msdf-mini.json/.png`；`app.js` 字体调用点（903–960 等）、`app.css` | `node --check app.js`；Mac 截图对照参考 04/10/14 的字体区域；检查 `missingFromAtlas` 与缺字回退 |
| 选中卡布局/头像/字体/HF 细节（不依赖缺的数据） | `drawSelectionCard` 1099–1140、`updateSelection` 1280、`#selection` | 用 5745（TC）与 7412（兵营）现成 DOM 断言 + 对参考 14/18 的局部 SSIM（现 .5995/.6621） |
| 顶栏静态补全：4 角按键、金色相机环、战雾勾选、WatchPlayer 外观、控制键态/图标（用已有素材换真 Slow/PlayChapter 若有） | `drawHudText` 1143、`drawMinimap` 877、`index.html`/`app.css`；素材路径在 `/ui/`、`/ui-afri/` | 对参考 10/14/02 的 controls/minimap 分区 SSIM；检查 DOM/键盘行为回归 |
| 终局提示：标题/按钮/小盾/底饰精修（颜色、圆角、宽度、来源素材匹配） | `app.js` `drawEndScreen`/`END_*` 1940–1991、`data/end/`、`public/end-assets/`、`server.mjs /end-assets/` | 复用 `work/r7/end-diag.py` 的 UI 局部 SSIM（title .4500、buttons .4662、crest .7286 等） |
| 终局 HUD 状态清理：9486 隐藏 `#btnStats`、「乐进 已投降」横幅、历史日志/旧聊天，只留最后一条聊天；`?stats` 打开统计的路径保留 | `showFrame` 1343、`updateHUD`、`index.html`、`app.js` 事件状态 | 用 `openEndPrompt`/`closeEndPrompt` 流程断言 + 9486 对参考 02 的日志/聊天/选区局部 |
| 日志/聊天 9-slice、行高、字体、聊天前缀/颜色/系统行（数据已有部分） | `app.css`、`drawHudText`/`updateHUD` DOM 模板、`logs.json`/`chat.json` | 对参考 10/14 的 event_log/chat 分区；DOM 行数/文本断言 |
| 旧参考 20 的中局统计入口、旧参考 03 终局菜单、tab hover 提示：按静态参考实现 | `index.html`、`app.js` `openStats/closeStats` 1927–1940、`bindEvents` | 对照旧参考 19/20、补充 03 的局部截图；交互断言 |
| 旧参考 03（world 78 s「early-feudal-upgrade」）与 08（「early-queue」120 s）：在 Mac 上打开原图，确认是否真含升时代 AgeBar/产兵带，若是则成为零成本锚点 | 只读参考，不改 | 人工/OCR 读图并把发现写回 notes |
| `work/shots/` 528 张 1080p 连拍做状态编目（找空闲村民>0、单位选中、AgeBar、其他通知等） | 只读 `playback/reference/supplement/work/shots/`；索引写到本 notes 目录 | 先按 mtime/时钟分组生成缩略 contact sheet 人工筛；选中的另存引用，不改原图 |
| 修正笔记/口径（参考 08/09 文件名误标、13 非「aftermath」、时间对齐 ±1 s） | 引用这些图时 | 避免把 08 当社会页、把 13 当摧毁后 |

> 注意：**t94 默认 OFF**，任何 UI 改动后仍应按默认路径跑回归；Mac 跑 Chrome 前沿用 preflight free≥1800 MB 门限（t94 时 Mac 14 GB 可用）。像素精修属收益递减的「chasing」，建议按门槛缺口排序（军事 0.000703 < 经济 0.003812），不要为统计页唯一两个过线页反复重拍。

### 6.2 需要 Windows 游戏安装文件（只读，不启动游戏、不需要 CA）

安装路径 `E:\Steam\steamapps\common\AoE2DE`（`widgetui` 7,532 文件 / 3,383.9 MB；`resources/_common/fonts` 51 文件；`resources/_common/dat` 104 文件 20.1 MB；`resources/zh` 121 文件；可通过 `ssh aoe-win` 或复制到 Mac 只读使用；来源见 `handoff/gap-notes/windows-inventory.md`）。

| 可做的事 | 需要的 Windows 文件 | 产出去向 | 验证/边界 |
|---|---|---|---|
| 顶栏 `Workers/IdleWorkers/AgeBar` 的**布局与语义线索**：控件名、Help ID 对应的文案、FontIndex/字号、绑定说明 | `widgetui/resourcepanel.json`（已在 `playback/ui/work/`）、`widgetui/*.json`、`resources/zh/strings` 的 Help 42011/42010/42012/42013/300322 等文案 | 文字模板/布局补到 `playback/ui/work` 与 `app.js` | 只证明「控件存在、文案是什么、在哪」；**不能**给出每帧数值。文案可解释 Workers 是采集者计数、IdleWorkers 是闲置数，但数值仍须 §6.3 |
| 选中卡统计列/指令网格/产兵带布局：`StatIcons`、`ObjectImage`、`commandpanel.json`（171 controls/109 materials）、`icons.json`、`materials.json` | `widgetui/commandpanel.json`、`widgetui/textures/**`、`resources/_common/dat/*.dat`、`resources/_common/dat/futuravailableunits.json`、`widgetui/icons.json` | 提取到 `playback/game-ui/data/sel-assets` 或 `stats-assets`，补 `drawSelectionCard` | 布局/图标可做；数值（驻留/护甲/射程）来自 DAT，**当前值/上限/升级后值**需回放状态里的 research + 引擎算则；单靠 DAT 只能得基础值。生产百分比仍需公式/总工时 |
| 统计页/终局字体：`combined` 完整字形（5,559 CJK）、`combined.box/.txt`、`combined_sansserif`、`basic_bold_16`；FontIndex→文件的注册表/说明 | `resources/_common/fonts/*`、`widgetui` 的字体定义、`AoE2DE_s.exe` 字符串（静态） | `bake-font.py` 扩桶/扩字；尝试 FontIndex 2 | 字形可用 HTML 回退实验确认；仍有「引擎实际用哪个字体」的未证点 |
| 终局提示/小盾/按钮的精确素材：在 `resources/_common/wpfg/resources/dialog/`、`widgetui/textures/menu/buttons/`、`widgetui/*.json` 中搜与参考更匹配的原图；`dialogendgame.json`、`dialog_defeat2.png`、`dialog_victory2.png`、`*_blurmask2.png` | 同左 + `resources/_common/wpfg/resources/**` | 替换 `END_SHIELD` 裁切与 `ButtonRed*`；写清哪些仍是推断 | 用参考 01 局部分数（title/crest/buttons）验收；找不到独立小盾就保留「临时裁切」标记 |
| 时间表页：UI 布局、图标、文案（目前只有 `timeline` 21 个图标素材） | `widgetui` 中时间表/统计页相关 JSON 与字符串（注意 `widgetui` 里 `dialogendgame.json` 的 ButtonLeave=9271 实为「统计」） | 先做静态布局，数据仍需另行确认 | **没有参考图**，静态布局无法验 1:1；只能标未证 |
| 世界奇观/队伍/多 tab 的语义：核对 `PlayerAttributes`/VPM schema | `resources/_common/dat` JSON、`aoestats` 类定义（如有）、`resources/en/strings` | 结论写回 `stats-research` | 8 人全 0 无正例；schema 只能加结构证据，不能替代正例 |

### 6.3 必须运行时采集或 hook（读安装文件/现有 state 不够）

| 缺口 | 为什么必须运行时 | 最小获取途径 | 验证 |
|---|---|---|---|
| 研究百分比 | 分母是引擎/统计 UI 的 per-player「可用科技」判定结果；同一 state 无法区分竞争口径 | 扩展 gocade state 导出：每玩家 `availableTechCount`（或可用科技 ID 列表/位图）/直接导出该百分比；或 hook 统计页 UI 的取值函数；或另录一场结果不同的参考 | 终局 8 个整数代入 round(100×technology/avail) 对 59/72/70/73/25/38/56/55，8/8；再回放其它录像 |
| Workers（4 资源+人口副计数） | 需要每玩家此刻按资源/任务的村民数；现有派生未采集，Static 文件无「此刻」 | 运行时 state/每帧快照导出（村民任务/资源点统计），或 hook 引擎 HUD 填数；把字段加进 hud-players 行 | 与参考 10 等小字逐人逐资源比对；至少多帧（含村民转岗） |
| IdleWorkers | 需要每帧当前闲置村民数；累计秒数不可替代 | 同上：运行时导出 idle 数或可算出它的每村民状态 | 参考中空闲 0 的帧一致；另找/录 idle>0 的帧才能证明非零 |
| AgeBar 进度 | 需要升时代开始时间/进度；只有 age 整数 | 运行时导出升级进度 0..1 或开始/总时长；或 hook 进度条 | 找到升时代相位的参考帧（旧参考 03 待看）或新录；整段 0→100% 连续帧 |
| 产兵带图标/角标 | 是当前队列/生产状态的运行时聚合，布局与身份映射均未证 | 运行时导出 UI 绑定/队列；同时查 `commandpanel.json` 布局 | 参考 10/14/18/02 的图标数（13/9/3/两行）与身份逐项 |
| 选中卡属性与生产 % | 驻留当前值、升级后护甲/攻击、当前 workDone 占总工时比 | 运行时导出实体的驻留/属性汇总或 hook UI；另采带 workDone 与参考百分比的多时刻样本 | 参考 14/10/13（TC 83%、12%、HP 4690/4800、15/15、5/7、5(10)）；先解出总工时基数 |
| 小地图真实底图 | 引擎/地图渲染出的地形+归属位图，安装文件里是原始图形不是该局派生图 | 运行时抓取小地图纹理/由地图+归属离线渲染后对拍 | 参考 10/02 小地图区；当前 .1427/.1367 |
| 世界奇观/其它 VPM 正例 | 需要一场有奇观/有并列/多队的对局 | 新参考采集（录到终局统计）或引擎确认 | 正例数值+星标；VPM[36] 结构证据已有 |
| 相机/变焦/光照/粒子/伤害闪红 | 逐帧运行时状态/着色分支，回放无相机真值、damage 掩码无标量 | gocade 运行时相机/伤害数据导出或 hook；否则只能按参考像素目视校准 | 同机位参考帧（15/16 两个 zoom 档）；不能从安装文件推 |
| 新参考锚点（见 §7） | 只有再跑一次游戏/CA 才有 | 新采集（记录 world 时间、避免 ESC 提前断流；按状态清单抓图） | 图片入 `playback/reference` 并标 world 精度；再谈 SSIM |

## 7. 对 1:1 还缺哪些参考锚点

**已有但尚未用尽的**：旧 20 张（01–20，含 03 early-feudal-upgrade 78 s、08 early-queue 120 s、17 受击、18 选兵营、19 暂停菜单、20 中局统计）；补充 16 张实际 15 内容（01 结束提示、02 终局 HUD、03 终局主菜单、04 得分、05 军事、06 经济、07 科技、08=07 重复、09 社会、10–13 燃烧/混战、14 选 TC、15/16 zoom）；**`supplement/work/shots/` 528 张 1920×1080 连拍（0.9 s 间隔）未编目**；旧 `work/` 也有中间截图。建议先在 Mac 离线做状态编目，不要先花一次新采集。

**仍完全没有任何原生参考的状态/时刻（必须新采集，且要明确标 world 时间）**：
1. **时间表（timeline）标签页**：全缺；现有 08/09 是误标（08 科技、09 社会）。
2. **升时代过程**：AgeBar 可见且有非零进度的帧（旧 03 待核）；AgeTextLabel 文案（如「封建时代」倒计时）。
3. **空闲村民 >0** 的顶栏 IdleWorkers 与对应图标；以及不同资源配比的 Workers 副计数（当前参考只证了一帧的固定值）。
4. **己方非 TC 单位/建筑选中**：步兵/骑弓/斥候/村民/城堡/城镇中心以外的经济建筑等；参考 18 是敌方兵营、14/10 是己方 TC，仅 2 类。
5. **己方集结点/多选/编队/建筑生命值渐变**（HP 4676/4800 与 4690/4800 两个点）；选中的村民带「建造/修理/采集」状态；空血/死亡瞬间。
6. **确认的废墟/消失后画面**（参考 13 只是燃烧，world≈428.7 s 建筑仍在）；**单独确认的单位死亡/尸体**。
7. **胜利/失败横幅**：本场是回放「游戏回放已完成。」；未观察到传统 Victory/Defeat，不能拿现有图代表。
8. **终局后其它入口/状态**：终局统计「时间表」之外的按钮 hover/按下、重玩/CA 功能态；暂停菜单中的选项页；不同 UI 缩放档位（参考是默认档，0.5/100% 未证）。
9. **其它标签组合/结果分布**：只有一场比赛（8 人、2 队、同文明/固定奇观全 0）；缺奇观正例、更多队伍、平局/并列/投降后数据、不同文明科技分母样本；这些直接卡研究% 与世界奇观口径。
10. **中局统计页（旧 20，暂停时）与当前实现的对照**：参考有但实现入口未做；hover 提示条的变化态（05–09 是静态可读，hover 行为未录）。
11. **非 1920×1080 / 非中文 / 模组启用**的参考：本轮全部是 1080p 中文、模组 0/16；UI 缩放档位与用户「平时画面」口径未定义。
12. **相机/视角真值**：参考 15/16 只证两个缩放档，无相机坐标/缩放数值；终局 02 的城市构图与 `fitCamera` 不同且无真值可比 → 终局整屏 SSIM 永远不能当 1:1 证据（除非新采集带相机状态）。

## 8. 建议的最小行动顺序（只建议，未执行）

1. **零成本先收紧**：统计页军事/经济两页（差 0.000703 / 0.003812）做星标加粗/1px/贡品位移；补 footer 等共同区域；每步用分区 SSIM 回归，防止得分/社会回退。这是 Mac 离线、可立即做的最大确定性收益。
2. **修终局 HUD 状态与 `#btnStats` 泄漏**（不需要新数据）：9486 的日志/聊天/横幅/统计按钮与参考 02 的差异是确定分；结束提示继续用现有参考做局部精修。
3. **补静态与字体**（Mac 已有素材）：小地图四角/相机环/控制条真实素材、MSDF 扩字替换系统 CJK、选中卡布局与日志 9-slice；同步用旧 03/08 与 `work/shots` 编目找新锚点。
4. **向 Windows 静态文件要答案**（只读）：`commandpanel.json`/`resourcepanel` 语义、`StatIcons` 图标、DAT 基础属性、字体注册；分清「布局可得」与「数值仍需运行时」。
5. **为运行时三件套开最小采集/导出**：availableTechCount、每资源 Workers+IdleWorkers、AgeBar 进度、选中卡属性/生产工时 + 新参考状态（时间表、AgeBar、单位选中、废墟、奇观正例、多队样本）。在此之前，这些字段保持「—」/留空，并在任何 1:1 报告里标「未证」，不要用候选/镜像/累计量冒充实测。
