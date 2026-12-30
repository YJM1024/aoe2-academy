# R40 逻辑一致性验收台账（R39 晋升后正式默认）

- 日期：2026-12-28（Asia/Shanghai）
- 被测对象：`playback/game-ui/public`，当前正式默认，无 URL 开关
- 口径：AGENTS.md 第九条之 5、第九之二节——先做逻辑一致性验收，再看逐像素精确对比；逻辑一致即通过第一步，表现差异只记录、不阻断第一步
- 方法：只读静态核对；未启动原版游戏、未启动浏览器实测、未做听感测试；未修改 `public/`、未修改正式规范文档、未提交 git
- 上游台账：`work/r39/audit-rebase/`（被测 `b666a33d`）逐行继承，按 `diff/app-6666a116-to-0e12652b.diff`（晋升候选→最终 public，只多 hpcolor 一段）与 `diff/` 行号映射重定位，逐条实读新默认复核改判。R39 晋升记录见 `work/r39/merge/PROMOTION.md`。

## 被测文件（sha256，审计时实测）

| 文件 | sha256（前 16 位） | 行数 / 字节 |
|---|---|---|
| `public/app.js` | `0e12652b268ea8ce…` | 4931 行 / 394628 字节 |
| `public/index.html` | `cda778cb370bbee3…` | 189 行 / 19650 字节 |
| `public/app.css` | `097e7f91480112ed…` | 254 行 / 28945 字节 |
| `public/colorlight.js` | `705f9badc3ec00da…` | 未变（502 行） |
| `public/colorpipe.js` | `8c274650bb384a79…` | 未变（214 行） |

（`public/app.js` 完整 sha256：`0e12652b268ea8ce44a2ba26b0cf6d69e72ad522a0ca2096f712fbc667fc6125`；`index.html`、`app.css` 完整值见 `results/ledger-check.json`。相对 R39 晋升候选 `6666a116…`，最终 public 只多 `hpcolor` 一个方向的改动：app.js 1672–1828 行的 OV-04 血条颜色段。）

## 一、结论（对最终目标意味着什么）

**R39 晋升兑现了逻辑台账上多数冲突项的承诺，但没有兑现全部。** 按 351 条规范规则逐条核对，默认路径能判定为「与规范一致」的从 75 条增至 82 条；与规范明确相反或默认启用拟合项的硬冲突从 13 条降到 5 条；部分实现 128→133，未实现 86→82，仅开关 9 条不变，未证 40 条不变。具体到状态改判共 13 条：6 条冲突改判一致（CAM-06、HUD-F-04-03、HUD-F-06-03、HUD-F-11-01、MEN-06、OV-04），2 条冲突降为部分（HUD-F-09-06、CTL-12），4 条原未实现改为部分实现（CAM-04、CAM-05、CAM-07、HUD-F-10-02），1 条部分改为一致（CAM-15）。剩余 5 条硬冲突全部在画面线（统一合成段缺失 COL-01/TER-01；精确精灵路径仍在 `?r38=1` 试验开关 SP-17/19/31），界面/交互与声音两条线已无冲突残留。另需说明：任务书列为 R39 已修的 HUD-F-02-01，代码实读仍未改动（人口图标 top 9px、title 自拟中文），保持部分。

本台账是**基线**，不给出「通过」签收结论：它给出 5 条硬冲突、82 条缺失、40 条未证和 133 条部分实现，作为 R40 收尾的输入。按用户 2026-12-27 指令，第一步不设像素门槛；凡逻辑一致而表现不同的项，只登记归第二步。

### 各状态计数

| 状态 | R39 基线 | R40 重基 | 变化 |
|---|---:|---:|---:|
| 一致 ALIGNED | 75 | **82** | +7 |
| 部分 PARTIAL | 128 | **133** | +5 |
| 缺失 ABSENT | 86 | **82** | −4 |
| 冲突 CONFLICT | 13 | **5** | −8 |
| 未证 UNPROVEN | 40 | **40** | 0 |
| 仅开关 OPTIN | 9 | **9** | 0 |
| 合计 | 351 | 351 | 0 |

### 四条线

| 线 | 规则数 | 一致 | 部分 | 未实现 | 冲突 | 未证 | 仅开关 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 画面（镜头·投影·色彩·迷雾·地形·精灵·特效） | 136 | 24 | 43 | 42 | 5 | 16 | 6 |
| 界面与交互（HUD·菜单·叠加层·局内操作） | 89 | 21 | 42 | 15 | 0 | 9 | 2 |
| 声音（配乐·音效·语音与界面提示） | 72 | 8 | 43 | 10 | 0 | 11 | 0 |
| 状态·时间·引擎（回放时钟·引擎结构） | 54 | 29 | 5 | 15 | 0 | 4 | 1 |
| **合计** | **351** | **82** | **133** | **82** | **5** | **40** | **9** |

### 按轨道文件

| 轨道文件 | 条数 | 一致 | 部分 | 未实现 | 冲突 | 未证 | 仅开关 |
|---|---:|---:|---:|---:|---:|---:|---:|
| `tracks/camera-state-controls-engine.tsv` | 91 | 38 | 19 | 22 | 0 | 9 | 3 |
| `tracks/hud-menus-overlays.tsv` | 75 | 21 | 34 | 12 | 0 | 8 | 0 |
| `tracks/world-color-fog-terrain-sprites-fx.tsv` | 113 | 15 | 37 | 38 | 5 | 12 | 6 |
| `tracks/audio.tsv` | 72 | 8 | 43 | 10 | 0 | 11 | 0 |

（ENG 的 13 条 ABSENT 仍全部是原版多段渲染管线的结构缺失，按规范 §0「结构差距不判缺陷」不单独判缺陷；CAM 的 4 条 ABSENT 为 CAM-02/09（脚本层/对象布局，不属视觉差异）与 CAM-19/21（可见格裁剪循环）。）

## 二、R39 晋升是否兑现承诺：逐条核对（结论先行）

| 编号 | R39 承诺 | R40 实读 | 判定 | 依据（新默认代码） |
|---|---|---|---|---|
| HUD-F-04-03 | 换 Techtree 材质 | 已换：`#menu-civ-ico` src=`/ui/IconsMenuTechtreeAztecs.png`，title 改「完整科技树」 | ALIGNED | `public/index.html:47` |
| HUD-F-06-03 | 去掉拟合条数 5/6、21.4/22、玩家色 | 已改：事件/聊天按框高 floor(h/20) 截取、行距 20、色 `#391c1b` | ALIGNED | `public/app.js:3029-3033,3035` |
| HUD-F-09-06 | 默认可关拟合倍率 | 已改：仅正常槽 data-speed=1，setSpeed 默认只接受 1（`?speedfit=1` 才恢复 0.5/1/2/4/8） | PARTIAL | `public/index.html:102-105`;`public/app.js:3367-3374` |
| HUD-F-11-01 | 顶/底装饰条默认关 | 已改：HUDFIX 无参数 `{on:false,…}`，两 div 保持 hidden | ALIGNED | `public/app.js:58-73`;`public/index.html:14-15` |
| MEN-06 | 主菜单默认可用 | 已改：MM_ENABLED=`mainmenu !== '0'`，Esc/F10/图标绑定默认生效 | ALIGNED | `public/app.js:3458-3461,4602,4794-4797` |
| OV-04 | 血条颜色接入引擎色表 | 已改：按玩家号查 table A→original.pal，f/t/frame 三段 α0x80；fit 色仅 `?hpcolor=fit` | ALIGNED | `public/app.js:1672-1686,1754-1775,1797-1816` |
| CAM-06 | 镜头改引擎 S 形状态机 | 已改：camTimedAdvance 对称进度 p=min(prog,d0−prog)，T≤0 `(3p/d0+0.5)d0`，默认启用 | ALIGNED | `public/app.js:757-761,773-829,963-979,3284,4333-4336` |
| CTL-12 | 年龄标签窗口数据驱动 | 部分：拟合窗口已删，改研究进度÷升级时长；AgeUp 四态、PopulationFlash 未做 | PARTIAL | `public/app.js:3046-3081,3094-3103` |
| HUD-F-02-06 | （R39 任务书称已修） | 只部分：新增 AgeBar 与盾槽，但无 0.05 黑描边、bar top 15.5 vs 14.5、无 AgeUp 四态 | PARTIAL | `public/app.js:3015,3058-3081,3094-3103`;`public/app.css:26-32` |
| HUD-F-02-07 | （R39 任务书称已修） | 规范本级未解；已有当前时代 Normal 盾与进度条 | UNPROVEN | `public/index.html:31-32`;`public/app.js:3094-3103` |
| HUD-F-10-02 | （R39 任务书称已修） | 部分：进度 clamp 与当前时代 Normal 盾已实现；state 1/2/3/5 三态未做 | PARTIAL | `public/app.js:3058-3081,3094-3103` |
| HUD-F-03-03 | （R39 任务书称已修） | 默认已不追加速度后缀（`?clockfit=1` 才追加） | UNPROVEN | `public/app.js:2595-2603,3027` |
| HUD-F-08-07 | （R39 任务书称已修） | 行距 16.5 与默认几何一致（R39 已 ALIGNED，本轮仅重映射行号） | ALIGNED | `public/app.js:2512-2520,2545,2565-2569` |
| HUD-F-08-11 | （R39 任务书称已修） | 默认组改 RT_JSON：rowTop0 58/base 66.25/nameX 76.5/numX 24，旧拟合仅 `?rtfit=1` | PARTIAL | `public/app.js:2512-2520,2565-2569` |
| CAM-04 | 位置夹取与 10 条历史 | 已实现 camImmediateSet（含历史），高度项取 elevLevel | PARTIAL（新实现） | `public/app.js:763-784` |
| CAM-05 | 限时移动状态机 | 已实现 camTimedBegin/camTimedAdvance | PARTIAL（新实现） | `public/app.js:785-806` |
| CAM-07 | 三档跟随 | 已实现 camFollowTarget 三档（≤2 不动/>14 立即/否则限时 T=−1） | PARTIAL（新实现） | `public/app.js:808-829` |
| CAM-15 | 精灵高程统一 | 已统一走 spriteScreen：48√1.5×0.4082483=24.000px/级 | ALIGNED | `public/app.js:749,830-833,918-921` |
| CAM-17 | （随 CAM-15 一并） | 高度场 0.4082483 已用于精灵；实心地形 0.8426971 未做 | PARTIAL | `public/app.js:749,763-771,830-833` |
| **HUD-F-02-01** | （R39 任务书写“已消解”） | **未改**：人口图标仍 top=9px（应 7.5），title 仍中文自拟，未取 42011 等帮助键 | **PARTIAL（仍）** | `public/index.html:18-24`;`public/app.css:20-21` |
| HUD-F-04-01 | （随 04-03 连带） | 槽位材质已对；五键仍仅 Normal 图 | PARTIAL | `public/index.html:45,47,49-53` |
| HUD-F-04-02 | （随 04-03 连带） | 科技树 title 已改；其余五键仍是「目标（装饰）」等自拟文案 | PARTIAL | `public/index.html:47,49-53` |
| HUD-F-09-04 | （未在 R39 承诺清单） | 帮助文案仍手写中文 title | PARTIAL | `public/index.html:90,95,107`;`public/audio-voice.js:116` |
| CTL-10 | （随 CTL-12 连带） | 资源/人口仍派生值；Workers/Idle 未显示 | PARTIAL | `public/app.js:3077-3092,3058-3081` |
| SP-17/19/31 | 仍 `?r38=1` | 未变：默认近似式/1/4 分辨率阴影层，精确路径仍开关 | **CONFLICT（仍）** | `public/app.js:1124-1160,1295-1320,1962-2085,2111-2147` |
| COL-01/TER-01 | 未承诺 | 未变：无统一合成、无属性缓冲 | **CONFLICT（仍）** | `public/app.js:1841-1945,2282;public/colorpipe.js:111-115` |

### 相对 R39 的变化清单（状态改判 13 条）

**冲突 → 一致（6）**：CAM-06、HUD-F-04-03、HUD-F-06-03、HUD-F-11-01、MEN-06、OV-04。

**冲突 → 部分（2）**：HUD-F-09-06（拟合倍率退出默认，但三槽语义未解、提示词仍手写）、CTL-12（拟合窗口已删，AgeUp/PopulationFlash 未做）。

**未实现 → 部分（4）**：CAM-04、CAM-05、CAM-07、HUD-F-10-02。

**部分 → 一致（1）**：CAM-15（精灵高程统一走 spriteScreen）。

**未变但须注明（本轮实读确认）**：HUD-F-02-01 仍 PARTIAL（未落地）；SP-17/19/31 仍 CONFLICT；COL-01/TER-01 仍 CONFLICT；COL-05 仍 ABSENT（colorpipe 的 shadowWeight/shadowApply 未被 app.js 调用）；COL-09/21 仍 ALIGNED；HUD-F-03-03、HUD-F-02-07 仍 UNPROVEN；HUD-F-08-11 仍 PARTIAL；HUD-F-04-01/02 仍 PARTIAL；HUD-F-09-04/05、HUD-F-06-02、HUD-F-09-02 仍 PARTIAL；HUD-F-08-07 仍 ALIGNED（本轮只重映射行号）。

## 三、剩余 5 条硬冲突（R40 收尾优先）

| 编号 | 所在线 | 冲突要点 | 默认实现现状 |
|---|---|---|---|
| COL-01 | 画面 | 缺统一全屏合成程序及阴影、场景、雾、晕影段 | `public/app.js:1841-1945,2282`（COLORPIPE 为 opt-in `?colorpipe=1`） |
| TER-01 | 画面 | 缺地形三段结构（颜色缓冲+属性缓冲+合成） | `public/app.js:1841-1945` |
| SP-17 | 画面 | 精灵队伍色默认仍是明令不得进正式版的近似式 | `public/app.js:2111-2147,2133-2136`；精确路径在 `?r38=1`（`ST.r38Exact` 默认 false，4442-4445 行） |
| SP-19 | 画面 | 默认仍为 1/4 分辨率离线阴影层；精确路径仅开关且缺 meta 奇偶 | `public/app.js:1295-1320,1124-1160` |
| SP-31 | 画面 | 默认无合成阶段暗化、无奇偶 | `public/app.js:1295-1320,1124-1160` |

（`sprites-cache` 只给精确路径加了缓存（`?r39cache`，1124–1160），默认路径不含 `?r38` 时不启用，故 SP 三条维持冲突。）

## 四、R40 收尾建议（按顺序）

1. **先处理 5 条画面线冲突**：COL-01/TER-01 的统一合成结构一时难落地，可先收口可独立落地的 SP-17/19/31——把 `?r38=1` 精确精灵路径在性能门复测通过后改默认（缺 meta 奇偶要同时补证，否则只是换开关不是改一致）；COL-01/TER-01 与性能门一起排期。
2. **把刚转 PARTIAL 的条目按 gap 收口**：CAM-04/05/07 的触发节奏（0xf561a0 调用方）、夹取上界语义与 10 条历史的消费方；HUD-F-10-02/CTL-12 的 AgeUp 四态按钮与 PopulationFlash；HUD-F-09-06 的三槽语义与提示原文。
3. **补 HUD 文案类**：HUD-F-02-01 人口图标 top（1.5px）与帮助键原文（HUD-F-04-02、HUD-F-09-04、HUD-F-06-02 的 autoscroll）。
4. **规范未解项不要硬做**：HUD-F-03-03、HUD-F-02-07、OV-05（闪光值来源）、CTL-10（MIR 来源）留待取证；规范未解的条目维持 UNPROVEN/CONFLICT 标注。
5. **性能门**：R39 晋升记录自述稳态 54.94/52.81 对基线 55.46 未在干净负载下复测，SP 精确路径默认化前必须先补这次背靠背复测。

## 五、方法与可重跑检查

```bash
cd playback/game-ui
python3 work/r40/audit-rebase/scripts/rebase_r40.py      # 由 R39 原件重放行号映射与改判（幂等）
python3 work/r40/audit-rebase/scripts/patch_notes.py     # 复核后的精修（幂等）
python3 work/r40/audit-rebase/scripts/check_ledger.py    # 哈希 + 结构 + 行号存在性，退出码 0/1
python3 work/r40/audit-rebase/scripts/build_ledger.py    # results/ledger-summary.{json,md}
python3 work/r40/audit-rebase/scripts/gen_track_md.py    # tracks/*.md
python3 work/r40/audit-rebase/scripts/build_findings.py  # FINDINGS.md
```

本次运行：`issues=0`，2 条 warning 为两条 impl_ref 指向 `extract-hud-extra.mjs` / `options.js`（R39 原样，属生产脚本/数据文件，非交付物，不影响结构校验）。哈希 5/5 与 R39 晋升后一致。

## 六、覆盖与完整性说明

- 351 条规则全部保留一行（ID 与 R39 一致，无重复、无遗漏）；逐条依据见 `tracks/*.tsv` 的 evidence/gap；所有 `public/` 行号均为新默认下重映射后的行号，并已用 `check_ledger.py` 校验范围。
- 本轮全部改判均来自对 `public/app.js` / `index.html` / `app.css` 的实读（函数定义、开关默认值、`data-*` 属性），并用 R39 各方向报告的引擎取证（cam-smooth 18/18、hud-conflicts 7/7、agebar 19/19+16/16、menus-default 30/30、hpcolor 12/12）作为旁证，**未只信报告**。
- 未启动原版游戏、未启动浏览器；未做像素评分与听感测试（第一步不设像素门槛）。
- 未核对项：`tracks/unresolved-workitems.tsv`（76 条取证待办）原样继承；R40 期间 02:53 之后各开发子代理写入的 `work/r40/<name>/` 候选未纳入本次判定（只核对 `public/`）。
- 清理：本轮只在 `work/r40/audit-rebase/` 写入台账与脚本，未产生临时文件（无浏览器 profile/缓存/快照副本）；清理记录见 `work/CLEANUP-LOG.md` 追加条目。

## 七、交付物索引

| 文件 | 内容 |
|---|---|
| `LOGIC-ACCEPTANCE-R40.md` | 本报告（结论、统计、变化清单、剩余冲突、建议） |
| `SUMMARY-TO-LEAD.md` | 给 Lead 的 8 行摘要 |
| `FINDINGS.md` | 四线非一致条目清单（按严重度） |
| `tracks/*.tsv` | 351 行逐条台账（7 列，新行号+新判定） |
| `tracks/*.md` | 四轨摘要（统计/问题/本轮改判） |
| `tracks/SCHEMA.md` 等 | 台账格式沿用 R39 |
| `tracks/unresolved-workitems.tsv` `tracks/rule-inventory.json` | 继承 R39 |
| `results/ledger-check.json` `results/ledger-summary.{json,md}` | 校验结果与计数 |
| `results/*.line-map.json` | R39→R40 行号映射（app.js/index.html/app.css） |
| `scripts/*.py` | 重基、精修、校验、汇总、findings 生成 |
| `diff/app-6666a116-to-0e12652b.diff` | 晋升候选 → 最终 public 差异 |
