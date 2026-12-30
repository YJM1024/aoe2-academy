# 逻辑一致性台账 · 界面 / 菜单 / 叠加层轨（HUD、MEN、OV）

- 日期：2026-12-27（CST）·轨道 `r38-logic-audit/la-hud-menus`（父 `r38-logic-audit`）
- 性质：只读静态核对；未启动浏览器/游戏，未修改 `playback/game-ui/public/` 任何文件。
- 判定口径：**以当前默认启动、无 URL 开关为准**；只有显式开关才生效的写 OPTIN；默认启用了规范标为拟合/无依据的常量，或默认行为与规范相反，写 CONFLICT。

## 1. 范围与被测版本

| 项 | 值 |
|---|---|
| 规范 | `work/p1-spec/p1-hud/SPEC-FINAL.md`（HUD-F-01-01..11-05，56 条）+ `REPLAY-CONTROLS-FINAL.md`（HUD-F-09-02/03/05 的逐控件表）；`work/p1-spec/p1-menus/SPEC-FINAL.md`（MEN-08/18/19/20/22 及摘要里的 MEN-06/22 相关结论）；`work/p1-spec/p1-overlays/SPEC-FINAL.md`（OV-01..OV-13） |
| 被测实现 | `playback/game-ui/public/app.js`（4387 行，sha256 `b4812c6d6bc71f0c` = R37-MERGE2 默认版）；`public/app.css`（sha256 `8c4cb97c2218f3e5`）；`public/index.html`（sha256 `d4cf14ca4a59bcc5`）；`public/mainmenu/options/options.js`（`36510189db86b058`）；`public/mainmenu/options/options-data.js`（`0d6b09b27b9672a4`） |
| 参考报告（只作线索，判定以代码为准） | `work/r30/wave1/r30-hud/REPORT.md`、`r30-menus/REPORT.md`、`r30-hp/REPORT.md` |
| 行数 | 表头 + 75 行（HUD-F 56、MEN 6、OV 13） |

## 2. 覆盖统计

总计 75 条：

| 状态 | 条数 | 占比 |
|---|---|---|
| ALIGNED | 15 | 20.0% |
| PARTIAL | 28 | 37.3% |
| ABSENT | 13 | 17.3% |
| CONFLICT | 8 | 10.7% |
| UNPROVEN | 8 | 10.7% |
| OPTIN | 3 | 4.0% |

按轨分解：

| 轨 | 条数 | ALIGNED | PARTIAL | ABSENT | CONFLICT | UNPROVEN | OPTIN |
|---|---|---|---|---|---|---|---|
| HUD-F | 56 | 14 | 19 | 10 | 6 | 4 | 3 |
| MEN | 6 | 0 | 4 | 1 | 1 | 0 | 0 |
| OV | 13 | 1 | 5 | 2 | 1 | 4 | 0 |

> 说明：任务点名 MEN-06「默认可用」冲突，而 `p1-menus/SPEC-FINAL.md` 正文只重整了 MEN-08/18/19/20/22，MEN-06 规则原文在 `p1-menus/SPEC.md` §3（且被 SPEC-FINAL 声明为证据详文、仍可查阅）。故单列 MEN-06 一行，共 6 条 MEN。

## 3. CONFLICT 清单（优先，按严重度）

| rule_id | 结论 | 依据与代码位 |
|---|---|---|
| **HUD-F-08-11 / HUD-F-08-07** | **记录表行距默认 15.75px，规范为 16.5px（2×linespacer+linesize）**；且默认组与 ?rtfit=1 组均仍是实拍拟合常量（rowTop0 58、baseline0 70、nameX 78.5、numX 23.5），未按 JSON 列宽+行距公式重算。 | 规范 §1.8 HUD-F-08-07/11；`app.js:2100-2101`（RT 默认组 rowPitch 15.75 / 行顶 58 / 基线 70 / nameX 78.5）；`app.js:2145` 行基线 = T+70+15.75i；`app.js:2125` 行 top = 58+15.75i；`app.css:186` `.rt-row{height:15px}`。8 行累计偏差 5.25px。列中心 [280,357,434,511,588]+258 与规范 538..846 已一致（`app.js:2143`）。 |
| **HUD-F-11-01** | **默认显示了规范说「普通对局不显示」的顶/底装饰条**（CivAfriTopbar/Bottombar，26px/37px 半幅 NEAREST 平铺）。 | 规范 §1.11；`app.js:62`（无 `?hudfix` 时 `{on:true,bottom:true,top:true}`）；`app.css:216-217`；`index.html:14-15`。 |
| **HUD-F-04-03** | **默认渲染文明圆徽 `menu-civ-ico`（ethiopians.png 52×52 @1599,2）**，规范指明 menupanel.json 中不存在、属无依据拟合，应换 Techtree 材质。 | 规范 §1.4；`index.html:44`。 |
| **HUD-F-06-03** | **事件/聊天框默认用拟合常数**：最近 5 条事件、6 条聊天、事件行高 21.4、聊天行高 22、框高固定 125/250 不随行数伸缩；伸缩与条数规则规范标未解。 | 规范 §1.6；`app.js:2535-2536`（slice(-5)、y+=21.4）、`app.js:2538-2539`（slice(-6)、lineH=22）；`index.html:53/57` 固定高度。 |
| **HUD-F-09-06** | **默认启用了无引擎依据的四速度倍率 0.5/1/2/8 与自拟提示词**（规范要求不得据实拍补写）。 | 规范 §1.9；`index.html:99-102` data-speed；`app.js:2842` 白名单 [0.5,1,2,4,8]；`app.js:2893` click 用 data-speed。 |
| **MEN-06** | **主菜单默认关闭**：`MM_ENABLED` 只在 `?mainmenu=1` 为真，`mmBind()` 首句 return，Esc/F10 同步被门控；与「默认可用」相反。 | `p1-menus/SPEC.md` §3 MEN-06；`app.js:4058`（`get('mainmenu') === '1'`）、`app.js:4250`、`app.js:2926/2929`；F10 已接（2929）但同样被门控。 |
| **OV-04** | **血条配色默认用实拍拟合三色**（`#4a79d0/#ff0000/#ffb415`），仅索引 0/1/7 有值，其余玩家色回退 PCOL 且 `inferred` 时整条跳过不画；未接 256 项运行时色表。 | 规范 §2.1 OV-04；`app.js:1331` HP_R30.COLORS 注释「legacy reference-measured」；`app.js:1391-1395`、`app.js:1386` `if (col.inferred) return { skip: 'colorUnverified' }`。 |

## 4. 重点 PARTIAL / ABSENT 清单

### 4.1 回放控件与菜单

| rule_id | 状态 | 结论与代码位 |
|---|---|---|
| HUD-F-09-05 | PARTIAL | 七项替换里六项已落实：Restart 用 PreviousChapter*（`index.html:95`）、Slow 用 PlayChapter*（99）、统计键 MinimapFilterAll*（104）、复选框 4 图（125 与 `app.js:123-125`）、Pause 与 Normal 拆成 60.5/136.5 两键（97/100）、R19 的 0.5×→play 与强禁 prev/next 已删（`app.js:90-93` 注释）；唯一未落实是「默认皮肤按 hud_style」——`app.js:145` `r30SkinForStyle` 只分 CivAsia→asia，其余 15 套皮肤全映射 afri（`app.js:141-143` 自述只有 2 套贴图）。 |
| HUD-F-09-02 | PARTIAL | 14 控件坐标/尺寸/基名与 `REPLAY-CONTROLS-FINAL` 表一致；`r30ApplyFaces` 只有 Normal/Hover/Active、按下转 Active；无 Disabled 态、无 StateGroupActive（`app.js:116-138`）。 |
| HUD-F-09-03 | PARTIAL | WatchPlayer (22.5,922) 171.5×20.5、三片 Value 图 Normal、wp-b 15.5×11.5 吻合；无下拉子列表/ListBox/ScrollBar/16 张状态图；`app.css:94` 的 `#watch-rank` 与 `app.css:95` 隐藏白色标签是按实拍重绘（R36-HUD CAND-B 注，无引擎依据）。 |
| HUD-F-09-04 | PARTIAL | `audio-voice.js:116-118` 已把 `.rg-btn` 绑 `?button_ui`（复选框无）；但 title/aria 是手写中文（如 `index.html:104`「循环查看不同的统计表。」），未按 300105–300113/300321/300388 Help 原文取。 |
| HUD-F-10-01/02/03 | PARTIAL/ABSENT | 63 文明 hud_style 表 `app.js:144` 完整，但 16 套只 2 套有贴图；时代盾已删（`app.css:27`）、AgeBar 进度不画（`app.js:2554` ageBarState 仅返回文字）；五套特殊皮肤时代名无表（`app.js:8` AGE 固定四名）。 |
| MEN-08 | PARTIAL | `mmAvailability`（`app.js:4093-4095`）把谓词做成占位：exit/options/cancel 恒真、stats/load 默认 true、restart 需两个标记非真、ca 默认 true；字段无数据来源（ST.mmFlags 默认空 → 永远七项）；CA 旁观独立控件条件规范未找到（`SPEC-FINAL` §2）。 |
| MEN-19 | PARTIAL | 军事/经济/科技列已由 hud-extra 字段接入（`app.js:3324-3376`）；社会首列 `socFirst` 在无数据时以 0 占位、表头仍「世界奇观总数」（3362 行附近）；模式字段缺失，12/34 分支按参考实拍选 12 分支（`app.js:3371-3374` 注释自述）。概览五桶规范未闭环。 |
| MEN-20 | PARTIAL | 页面读 hud-extra 预计算 `researchPct`（`app.js:3367`），数据由 `scripts/extract-hud-extra.mjs:51,117` 按 H1 floor(100×VPM[17]/(B−6)) 生成（8 人 59/72/70/73/25/38/56/55 与参考一致）；分母完整谓词规范未闭环，属数据等价、非指令级公式。 |
| MEN-22 | PARTIAL | `options-data.js:1` 实数：5 页 122 项（界面30/图像28/音频33/游戏31/热键0）、Heading14/DropDown24/CheckBox65/Slider19，与规范 §4 一致；71 项有 XAML 坐标、51 项未定；`options.js:9-13` 自述只有图像页按 1366 实拍换算，其余四页为统一面板近似堆叠。 |
| MEN-18 | ABSENT | 时间表页只画三个静态标签与提示条（`app.js:3501-3519`），942×548 自绘画布、玩家人口带、世界人口曲线、事件、刻度、图例全无；`app.js:3562` note 自述「TimeLine canvas stays transparent because … statistics chain is not in viewer data」。 |

### 4.2 HUD 其他缺口

| rule_id | 状态 | 结论与代码位 |
|---|---|---|
| HUD-F-02-03/04/05 | ABSENT/PARTIAL | Workers 小数字与 PopulationFlash 全未画（grep 只命中未使用的 `app.js:2378` 字段表、`app.js:2372` ctlPopulationFlash）；Idle 只 Normal 静态 35×35（`index.html:33`、`app.css:29`），无计数、无四态。 |
| HUD-F-02-06/07 | PARTIAL/UNPROVEN | 只有 `#hud-age` 22px 文字（`app.css:26` top 15.5 vs 规范 14.5）、无 AgeUp 盾、无 AgeBar；规范 §1.2 的盾材质拼接点与 AgeBar 像素换算本身未解。 |
| HUD-F-03-02 | ABSENT | SpectatorsIcon/Label、GameIDLabel 全未实现（grep 无命中）。 |
| HUD-F-03-03 | UNPROVEN | `.clock-sub` 在 native 预设被隐藏（`app.css:175`、`index.html:39`），但 `app.js:2533` 在计时文本后附 `clockSpeedSuffix()`（`app.js:2172-2178`，gameSpeed=2→「(快 - 2.0)」、turbo→「(极限)」），来自实拍/原始选项、无引擎依据；规范「计时文本是否带速度后缀、更新节拍」未解。 |
| HUD-F-05-03 | ALIGNED（规范过时） | 规范 §1.5 原文「当前网页未渲染四个功能键」已过时：现在 `index.html:73-76` 有四枚静态 .mini-btn（34.5×34.5，Normal、pointer-events:none），坐标与材质符合 §1.5 HUD-F-05-02；仍无 Hover/Active 与点击。 |
| HUD-F-06-01 | PARTIAL | `#banner` 570,55 260×50 + BlackPanel 九宫片已建（`index.html:131`、`app.css:153-154`），但 `updateLogs` 只填纯文本（`app.js:2643-2645`），无 DefeatAnchor 的玩家色方块/编号图标/ObjectiveText 分支；显示窗 `f - b.frame <= 120` 为拟合。 |
| HUD-F-06-02 | PARTIAL | 两框坐标/尺寸/文本 inset 正确（`index.html:53/57`、`app.css:42`），字号 20px；但行高 22px（规范 20px）、文字色为玩家色/米白非默认 (57,28,27)、无 autoscroll，且同时显示自加时间戳（`index.html` 注释、`app.css:54/58`）。 |
| HUD-F-07-01/02/03/04/05/06/07 | PARTIAL/OPTIN/ABSENT | 分数榜默认完全不画（`index.html:66` hidden，`app.js:158-159` OLDSB 才显示，`app.js:2542` 才调用 drawScoreboard）；`?oldsb=1` 路径里有 SB.top=694/pitch=24（`app.js:2162`）但字号 bucket 26/22/20（`app.js:2168-2169`，非 Font3/48→24px）、无行高/间距公式（07-03）、无记录跳过与「文字宽+8 右对齐」（07-05）、无状态图标/「Icon」替换（07-06）、无两支进度条（07-07）。 |
| HUD-F-08-04/05/06 | ABSENT/PARTIAL | 默认只画得分表（`app.js:2131-2151`）；概述/经济/军事三表、18 个列名与列宽数组均未实现；得分表表头 x=L+16.5+5（规范 TextOffset 10 设计=5px，符合）。 |
| HUD-F-08-09 | PARTIAL | DOM 只有 age/civ/num 三个 15×15 槽（`app.css:188-190`），缺第 4 个心形状态；名字 x=L+78.5=336.5（规范 334.5，差 2px，且规范说名字列约 20px 内边距本身未解）。 |
| HUD-F-08-10 | ABSENT | CivEmblem/ButtonCollapse/ButtonExpand 在 app.js/app.css/index.html 均无实现。 |
| HUD-F-11-02 | ALIGNED | 字号按 k 换算：资源 17（34×0.5）、计时 20、时代名 22、记录表主文 15、表头 16（`app.js:2521/2533`、`app.css:24/33`）；字形来自 combined MSDF 预烘焙；FontIndex→字体文件绑定规范未解。 |
| HUD-F-11-03 | PARTIAL | 只有 BlackPanel_* 一组九宫格（`app.js:165-183`）；ListBox*/Objectives* 未用；分数榜默认隐藏无九宫。 |
| HUD-F-11-04 | ALIGNED | R19_RTCOL 八色仍在（`app.js:2095`），但只在 `R19.rt`（`?r19=rt`）时用于数值块底色（`app.js:2128`），默认用 PCOL（`app.js:10`）；UIColors ColorTables 未接入默认。 |
| HUD-F-11-05 | UNPROVEN | title/aria 为手写中文（`index.html:44-50`），未见对 i18n-keys.json 的 40 Help/33 IDS 批量取用；未逐一比对全部 73 条。 |

### 4.3 叠加层（OV）

| rule_id | 状态 | 结论与代码位 |
|---|---|---|
| OV-01 | PARTIAL | `app.js:1322` 模式名 classic/default/always（无 none 在 MODES 里，none 由开关处理），`app.js:1345-1354` 的可见性表按帮助文本语义实现（选中即画；default 己/盟受伤窗；enemy 非 classic 受伤窗；always 己/盟恒画）；R30-HP 报告自述真值表「不能从指令直接推出」，M 数值→模式映射未证（`app.js:1319-1323` 注释）；缺少 flag 位、class≥70 特殊路、地基过滤。受伤窗 3000ms 有（`app.js:1324/1411`），由世界时间 `ST.timeline.frameTimes` 驱动。 |
| OV-02/03 | PARTIAL | `drawHpBars`（`app.js:1397-1442`）用 canvas 黑底矩形+一个按比例内芯（`1423-1426`），不是三段顶点；厚度公式 `hpR30Thickness`（`1333-1336`）按 t=((s11−1)*2)*(2.5−s13)+s13、w24=trunc(t*32)、w8=trunc(t*4)，但 UI 三值取中性（`1328`）、实体 extent 不在行数据取 s9=s10=0.5/s8=1.0（`1370`），位置/高度为暂定；无 z 通道。 |
| OV-05 | PARTIAL | 受击闪条代码存在（`app.js:1432-1438`）：值来自 `ST.hpFlash` 或 `r.fl`，仅选中时画，宽 w24−1、高 h、y=主条顶+14（R30-HP 修正：实际在主条下方非右端，`1434` 注释与代码一致）、比例 min(1,flv/100)、颜色白为暂定；**默认行数据没有 fl 字段，只有 `api.setHpFlash`（`app.js:4325`）可注入 → 默认不出现**；已确认的 3 秒受伤窗在 1411。 |
| OV-06 | UNPROVEN | 原版选中轮廓函数几何/触发未恢复（规范待验证）；`app.js:1860` 已删除自造选中椭圆金环；selectedId 仅驱动血条 selected 与选中卡（`app.js:1404/1859`）。 |
| OV-07/08 | ABSENT/UNPROVEN | 全文件无 outline/occlusion 绘制（grep 只命中注释）；规范 §2.3 的触发门控（OUTLINE_STATE/occlusion_mode）本身未恢复。 |
| OV-09/10 | ABSENT/UNPROVEN | `ST.layers.damage` 恒 false（`app.js:1869` layerMode damage:false，`app.js:3910` 注释 SP-13 damage layer 不画），无 v2.x 受损强度叠加；受损强度写入者与 damageSprites 触发规范未解，FLM 试验层默认关（`app.js:3836-3838` 仅 `?flm=1`，`app.js:1795` 调用）。 |
| OV-11 | ALIGNED | 废墟是独立 `_rubble_` 精灵（data/world-sprites.json 示例 dl=6），`_destruction_` dl=20；`app.js:1591/1597` 按 ws[5] 取 drawLevel、`1614` 按 dl 排序，作为独立精灵绘制。 |
| OV-12 | UNPROVEN | 规范函数体与几何未恢复；app.js 无射程圈/集结点绘制（grep 只命中 Range 列名与注释）。 |
| OV-13 | PARTIAL | 仅血条一层（`app.js:1891` drawHpBars 在世界后处理之后、`1896` 小地图之前）；无 SelectionOutline/ConversionHint/RangeCircle/GatherPoint，CA 参照顺序无从体现。 |

## 5. 未核对与边界说明

1. **未核对全部 73 条 i18n 原文**（HUD-F-11-05）：仅抽查各可见 title/aria 与 `i18n-keys.json` 结构（该文件 help/ids 的键不是数字 Help 号，未逐条比对）。
2. **实现几何与实拍/参考像素**：本轨只判逻辑与代码位；像素偏差（记录表 15.75 vs 16.5 的视觉结果、字体 bucket 等）未做截图比对，属第二步精确对比。
3. **`work/p1-spec/p1-menus/SPEC-FINAL.md` 未逐条列出 MEN-06**：MEN-06 定义在 `p1-menus/SPEC.md` §3，`SPEC-FINAL` 的 §0 说明 SPEC.md 仍为证据详文，故按任务点名纳入一行。
4. **规范未解项**一律写 UNPROVEN 并在 gap 注「规范未解」（HUD-F-02-07/03-03/10-04/11-05、OV-06/08/10/12），其中 OV-06/08/10/12 的实现缺口另在 gap 注明。
5. **只读核对**：`public/app.js` 全文哈希复核为 `b4812c6d6bc71f0c67b65bca46e5cfedc2c2e38e36f5e74330a93776a39659bd`（4387 行），与 R37-MERGE2 正式默认一致；未发现并发改动。
6. 行数/状态计数由 `scripts/make_hud_menus_overlays.py` 生成 TSV 并自检（7 列、无 Tab/换行注入、rule_id 无重复）；本 md 为同次核对的汇总。

## 6. 最重要的结论（供汇总）

1. **默认行为与规范相反 3 项**：MEN-06 主菜单默认关闭（`app.js:4058`）；HUD-F-11-01 顶/底装饰条默认显示（`app.js:62`）；HUD-F-04-03 文明圆徽无依据仍默认渲染（`index.html:44`）。
2. **默认启用拟合常量**：HUD-F-08-07/11 记录表行距默认 15.75 vs 16.5 且仍沿用拟合常量（`app.js:2101/2145`）；HUD-F-06-03 事件/聊天 5/6 条与 21.4/22 行高（`app.js:2535-2539`）；HUD-F-09-06 四速度倍率 0.5/1/2/8（`index.html:99-102`）；OV-04 血条三色实拍取样（`app.js:1331`）。
3. **最大功能缺口**：记录表四表中三表不存在（HUD-F-08-04）；通知横幅缺 DefeatAnchor（HUD-F-06-01）；小地图四功能键已补为静态图但无状态（HUD-F-05-03）；时间表页整块空白（MEN-18）；遮挡描边、受损层、射程圈、集结点全无（OV-07/09/12/13）；选中卡只有简化子集（HUD-F-08-03）。
4. **已对齐可确认**：1080p 坐标体系（HUD-F-01-01/03）、资源数值 17px（02-02）、计时位置（03-01）、小地图底板/四键（05-01/02）、记录表数值列中心（08-08）、命令栏左右底（08-01）、回放控件 14 项及六项替换（09-01/05）、九宫格 BlackPanel（11-03）、OV-11 废墟 drawLevel。
