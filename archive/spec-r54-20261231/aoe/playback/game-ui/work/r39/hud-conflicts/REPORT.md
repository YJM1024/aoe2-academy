# R39-HUD-CONFLICTS 报告（逻辑一致性冲突修复候选）

对象：`playback/game-ui/public/{app.js,app.css,index.html}` 的**默认行为**（无 URL 开关）。候选副本在 `cand/`，与 `public/` 的逐行差异见 `diff/*.diff`。`public/` 未改动，未提交 git。

| 文件 | public sha256 前 12 | cand sha256 前 12 |
|---|---|---|
| app.js | b666a33df8fd | 027a64896ba9 |
| index.html | 0a7e9ca0a2e8 | 48f9ca51bdea |
| app.css | 未改（与 public 相同） | — |

## 1. 逐条改动（冲突清单来自 `work/r38/logic-audit/tracks/hud-menus-overlays.md` §3 与 `camera-state-controls-engine.md` 第 43–44 行）

### 1.1 HUD-F-08-07 / 08-11　记录表几何（CONFLICT）
- 规范：行距 = 2×linespacer + linesize = 2×1.5 + 30 = 33 设计 px → 16.5 屏幕 px（0x102ab164c）；列位为 commandpanel.json OverviewStats 的 ListBox / 列宽；数值列中心 280/357/434/511/588（相对 BackgroundRight 左缘，见 HUD-F-08-08）。
- 原实现：默认组 `rowTop0 58, rowPitch 16.5, baseline0 70, nameX 78.5, numX 23.5` 仍是实拍拟合常量（注释自述）；另有 `?rtfit=1` 拟合组。
- 改法（`cand/app.js:2267-2277`）：默认组改名 `RT_JSON`，全部由 JSON 推导：列表左上 = BackgroundRight(516,0)×0.5 + StatTablesAnchor(0,0) + ListBox(33,116) = (274.5, 931) → 相对 (16.5, 58)；`baseline0 = 58 + linesize/2（16.5→半行框）= 66.5`；名字列左内边距取 30 设计 px 的 Icon 列之后的 60 屏幕 px（nameX = 76.5），玩家色号列取 ListBox 起点的 7.5 中心（numX = 24）；表头基线原 `42+11` 保留（变为 `T + 42 + 11`）。`?rtfit=1` 仅作对照保留。`app.css` 的 `.rt-row{height:15px}` 属布局壳，未动（行 pitch 由行内 `top` 的 16.5 步进决定）。
- 未证：line box 内文字垂直锚点（无字体度量常量）、表头墨迹中心与数值列 16px 偏移的来源、名字列约 20px 左内边距（HUD-F-08-09 标未解）。本次采取的“基线 = 行框顶 + 行高一半”是一条**统一写明的规则**（不是逐像素拟合），在 REPORT 层记为开放项。

### 1.2 HUD-F-11-01　顶/底装饰条默认显示（CONFLICT）
- 规范：blanktoppanel / blankbottompanel 材质存在，但**普通对局不显示**（状态由引擎控制）。
- 改法（`cand/app.js:62`）：无 `?hudfix` 时默认 `{on:false,bottom:false,top:false,score:false}`。`?hudfix=all|bottom|top|score` 仍为显式对照开关（`app.js:63-72` 的解析路径不变；`index.html` 两 div 保持 `hidden`，`app.css:216-217` 不动）。

### 1.3 HUD-F-04-03　文明圆徽（CONFLICT）
- 规范：`menupanel.json` 无文明圆徽；该处 52×52 @(1599,2) 的控件是 Techtree 按钮，材质 `IconsMenuTechtreeAztecs*`（HUD-F-04-01）。
- 改法（`cand/index.html:44`）：`<img id="menu-civ-ico">` 的 src 改为 `/ui/IconsMenuTechtreeAztecs.png`（`playback/ui/extracted/materials/` 实存，经服务器 `/ui/` 根提供），alt/title 改为「完整科技树」；位置尺寸不动。资源加载实测 naturalWidth=104（2 倍素材），显示 52×52。

### 1.4 HUD-F-06-03　事件/聊天框拟合常数（CONFLICT）
- 规范：notificationpanel FontIndex 3 / PointSize 40 → 20px，linesize 40 → 行距 20px；默认文字色 (57,28,27)；EventBackground 600×250 → (20,152.5) 300×125，文本框 inset 10 → 290×115；聊天框 300×250。**伸缩与条数规则未解**（HUD-F-06-03）。
- 原实现：事件 `slice(-5)`、行高 21.4、玩家色/浅色、阴影；聊天 `slice(-6)`、lineH 22。
- 改法（`cand/app.js:2778-2788`）：事件行距 20、按框高容纳 `floor(h/20)` 行（不含拟合条数 5），默认色 `#391c1b` = (57,28,27)，去掉自加的 shadow；聊天 lineH 22→20、条数改 `floor(h/20)`。`?` 无开关——这是默认路径。框高固定（HTML）未动，因伸缩规则未解，并在此列为未证。
- 未证：框高随行数伸缩、滚动/条数上限、事件颜色是否随玩家（原注释称“真实模板文本按玩家着色”与规范默认色冲突，规范未提供着色依据 → 取规范默认色）。

### 1.5 HUD-F-09-06　四速度倍率与提示（CONFLICT）
- 规范：Disabled/GroupActive 触发时机、四速度倍率、按钮提示词义无引擎依据，**不得据实拍补写**。
- 改法（`cand/index.html:100-103`、`cand/app.js:3094-3106,3150`）：慢/快/最快三个槽去掉 `data-speed`（改 `data-slot`）；只有「正常」保留 `data-speed="1"`。`setSpeed` 默认仅接受 1（`speedAllowed`）；`?speedfit=1` 时恢复旧白名单 [0.5,1,2,4,8] 与槽位映射 `SPEED_SLOT_FIT={slow:0.5,fast:2,faster:8}`（只对照，不再进 DOM）。旧版提示词 300110–300113 本身是规范列出的真实帮助键（HUD-F-09-04），保留。
- 未证：三个速度槽的真实语义与倍率（HUD-F-09-06 未解）→ 默认点击无效并保持正常速；这是“不伪造”的默认，不是已实现。

### 1.6 OV-04　血条颜色（CONFLICT）
- 规范 OV-04：颜色来自运行时 256 项表（0x105695e20 → +0x318 → +0xc），静态源未复现；现有 `HP_R30.COLORS={0:#4a79d0,1:#ff0000,7:#ffb415}` 注释自述 “legacy reference-measured”（实拍拟合）。
- 改法（`cand/app.js:1541-1549`）：默认 `hpBarColor` 返回 `inferred:true` → `hpBarSpec` 既有逻辑 `skip:'colorUnverified'`，即**无法核实的颜色不画**；`?hpcolor=fit` 才回退旧三色与 PCOL 回退。实测 hd-02 帧 mode=always：默认 0 条绘制、56 条记为 colorUnverified；`?hpcolor=fit` 56 条、颜色 `#4a79d0/#ff0000`。
- 未证：色表来源（开放项，需把运行时表与精灵/调色板拆分条件追完）。这是“缺失即不画”的保守默认，需 lead 决定是否接受整块不画。

### 1.7 CTL-12　时代升级窗口驱动时代文本（CONFLICT，camera-state-controls-engine.md）
- 规范：AgeTextLabel 文本取 tbl[min(+0x294 + (progress!=0?1:0), 3)]，进度来自 “ MIR” 消息 +0x58 等；`data/hud-extra.json` 的 `players['1'].ageUps` 是实拍拟合（shots-pixel-fit），replay 数据无任何 “ MIR” 记录。
- 改法（`cand/app.js:2802-2808`）：默认 `AGEFIT=false`，`ageBarState` 只返回当前时代标签（static），不产生拟合的红色进度；`?agefit=1` 可恢复旧行为。
- 未证：升级进度的真实数据来源（W-07：`" MIR"` 发送方未定位）；盾牌/UI 其余 CTL 项不在本次改动内。

### 1.8 HUD-F-03-03　时钟速度后缀（lead 决定后纳入，2026-12-27 23:23）
- 规范/ledger：`.clock-sub` 在 native 预设被隐藏，但计时文本后追加 `clockSpeedSuffix()`（gameSpeed=2 →「(快 - 2.0)」、turboEnabled →「(极限)」）来自实拍与原始选项，无引擎依据；规范未确立计时文本是否带速度后缀（UNPROVEN）。
- 改法（`cand/app.js:2348-2360`、`cand/app.js:2782-2783`）：`clockSpeedSuffix()` 首句 `if (!CLOCKFIT) return ''`；`CLOCKFIT` 仅在 `?clockfit=1` 为真。默认时钟只显示 `HH:MM:SS`（帧时间原文），`?clockfit=1` 保留旧标签作对照（同 `?rtfit=1`、`?speedfit=1`、`?agefit=1`、`?hpcolor=fit` 的显式开关模式，互不影响）。改后 `node --check` 通过；按 lead 指令未重跑无头测试，此项的浏览器实测留待下一轮统一复核。

### 1.9 其余相邻未证项（不属本次清单，留待各方向）
- HUD-F-09-05 的按钮四态/帮助词、复选框行为、记录表滚动等未在本次范围。
- MEN-06（主菜单默认关闭）属 menus 方向。

## 2. 验证（无头 Chrome，私有 server.mjs --port 0 + loopback gzip transport，1920×1080，hd-02 帧 1463）

- 脚本：`scripts/assert_conflicts.mjs`（本地保留 r30_lib.mjs、transport.mjs 副本）；结果 `results/assert-*.json`、截图 `shots/assert-*.png`（1920×1080）。
- 运行：`node scripts/assert_conflicts.mjs --variant cand --query "<query>" --out NAME`，`--variant base` 跑 public。
- 结果：cand 默认 7/7 通过；`?speedfit=1`、`?hudfix=all`、`?rtfit=1`、`?agefit=1`、`?hpcolor=fit` 全部通过（1–3 项各自）；base 基线跑通（确认旧默认：hudfix on、四速度 data-speed [0.5,1,2,8]、圆徽 ethiopians、`?hudfix=all` 可显示）。
- 实测要点（cand 默认）：`__HUD_FIX__={on:false,...}` 且两 div hidden；速度槽 data-speed=[null,"1",null,null]，点击“较快”后 `speed` 仍为 1，`api.setSpeed(4)` 保持 1；圆徽加载 `/ui/IconsMenuTechtreeAztecs.png` complete、naturalWidth 104、显示 52×52、alt「完整科技树」；hp mode=always 时 0 条绘制、56 条 colorUnverified；无运行时异常。
- 一次运行曾因主机空闲内存 < 800 MB 被 harness 内存闸门拒绝（脚本退出 1），在内存恢复后重跑通过；结果 JSON 为最后一次通过的记录。速度槽 `?speedfit=1` 首次因只设了 `data-speed` 判断导致未生效，已同步改 `btnSpeed()` 并重跑通过。

## 3. 待决定/后续
1. 血条默认不画（OV-04）已由 lead 决定接受（2026-12-27），不再改动；若要恢复显示，必须先追出 256 项运行时色表。
2. 时钟速度后缀（HUD-F-03-03）已按 lead 决定加入开关 `?clockfit=1`，默认不追加；`doc` 与实测复核待下一轮。
3. 记录表文字垂直锚点/名字列内边距/表头偏移三项未解，本次取统一规则（行框顶+半行高），应写入 SPEC 开放项。
4. 事件/聊天框伸缩与条数未解，现按框高容纳，不保证与实拍像素一致，但不再用拟合常数。

## 4. 清理
- 已删除：`tmp/chrome-r30`（137 MB 无头 Chrome 用户数据）、`tmp/snap-base`、`tmp/snap-cand`（各 277 MB 快照副本）、`tmp/retired`（旧字体探针脚本）、`tmp/rt-*.png`、`tmp/test.txt`。
- 移动：`playback/game-ui/tmp_fontprobe{,2,3}.mjs` → `work/r39/hud-conflicts/tmp/retired/`，随后按临时文件规则删除（内容为字体度量探针，与结论无关）。
- 保留：`cand/`、`diff/`、`scripts/`、`results/`、`shots/`、`logs/`、`tmp/{app.js,app.css,index.html}.before`（改前备份）、`REPORT.md`。
- 无残留 Chrome/server 进程（`ps` 校验）。清理记录见 `work/CLEANUP-LOG.md`。
