# R40 CTL 交互候选报告（r40-ctl-interaction）

> **最终交付为无 CivEmblem 严格版（2026-12-28 领队决定）。** 此前候选中的文明徽记绘制（显示哪位玩家的徽记为参考帧推断，非原版逻辑依据）已按 AGENTS「无原版依据不得进正式版」全部剔除：`cand/` 为严格版（仅保留 Collapse/Expand 按钮三态与点击音、CTL-07 网格函数更正），原含徽记候选留档于 `cand-with-emblem/`，不用于交付。`app.js` 的新哈希为 `bd173ff412a1e7559d8a2919daa73b0607c2bc75e517082fba5eff672c3fc831`（395405 B）；`app.css`、`index.html`、`audio-voice.js` 与含徽记候选逐字节相同（`index.html` 的改动即两个按钮元素及其注释，与徽记无关，故保留）。

日期：2026-12-28。

最终交付文件（严格版，`cand/`）：

- `app.js` SHA256 `bd173ff412a1e7559d8a2919daa73b0607c2bc75e517082fba5eff672c3fc831`（395405 B）
- `app.css` SHA256 `868f40f1c0d7f4b9e770a0aa8fe4a923e070c1b0158c9c5c3eeea0ac5b3074a3`（29308 B）
- `index.html` SHA256 `58b3619dd10194d0c0b09b7645fbf0fef0c3065b53536b09ac4c663685d9a97e`（20586 B）
- `audio-voice.js` 未改，与 public 逐字节相同（`088d3b4b…`）

相对当前 public（`playback/game-ui/public/`：app.js `0e12652b…`、app.css `097e7f91…`、index.html `cda778cb…`、audio-voice.js `088d3b4b…`）改动三个文件：`app.js` 仅 CTL-07 网格函数与 `getControlRules().buttonGrid` 一处；`app.css` 新增折叠按钮 CSS 三行；`index.html` 新增两个按钮元素。`audio-voice.js` 无改动。全文出现「含徽记候选」「cand-with-emblem」处均为历史留档说明，不是交付内容。工作目录：`playback/game-ui/work/r40/ctl-interaction/`。未改 `public/`，未启动原版游戏或 Capture Age，未提交 git。

## 1. 结论

候选目录 `cand/`（`app.js`、`app.css`、`index.html`；`audio-voice.js` 为与 public 完全一致的原样副本，未改）。相对当前 public（app.js `0e12652b268ea8ce…`、app.css `097e7f91…`、index.html `cda778cb…`）共三处文件改动，全部有原版界面定义或数据依据：

- `app.js` SHA256 `2e821735cf2087b3d0939d996effe0843515f6498a32bd68abb209de762dcc1e`（397904 B）
- `app.css` SHA256 `868f40f1c0d7f4b9e770a0aa8fe4a923e070c1b0158c9c5c3eeea0ac5b3074a3`（29308 B）
- `index.html` SHA256 `58b3619dd10194d0c0b09b7645fbf0fef0c3065b53536b09ac4c663685d9a97e`（20586 B）

交付内容（严格版）：HUD-F-08-10 的 ButtonCollapse / ButtonExpand 两按钮按 JSON 几何与材质接入；CTL-07 网格函数按 JSON 更正为真实的 15 格（规范写的 5×4 与权威 JSON 冲突）；CTL-08 复选框点击音经核对不是缺陷、不改代码；其余 CTL-01/02/03/04 与 WatchPlayer 功能因依据未闭合不实现。**同条目的 CivEmblem 不保留**：它的“显示哪位玩家的徽记”属于参考帧观察推断，无原版逻辑依据，整段剔除（见 §2.2 留档说明）；`cand-with-emblem/` 是剔除前的候选留档（app.js `2e821735…`，397904 B），不交付、不用于对照通过结论。

## 2. 逐条规则改动、原版依据与行号

### 2.1 HUD-F-08-10：ButtonCollapse / ButtonExpand（已实现）

依据：`work/p1-spec/p1-hud/data/widgetui-commandpanel.json`（与 `work/p1-spec/p1-hud/SPEC-FINAL.md:80` 一致；`work/p1-spec/p1-arch/merged/norm-out/SPEC.md:2787`）：

- `BackgroundRight/ButtonCollapse`：Button，TopLeft(1253,48) 38×51，StateMaterials `CollapseButtonNormal/Hover/Active`（Disabled→Normal），`ClickSound ?button_ui`，`AccessibilityTextOverride IDS_COMMAND_PANEL_COLLAPSE_ACCESSIBILITY_TEXT`（`playback/ui/evidence/i18n-keys.json` ids：300428，中文「摺叠命令面板」）。
- `BackgroundRight/ButtonExpand`：Button，TopLeft(1256,48) 38×50，`ExpandButtonNormal/Hover/Active`，`ClickSound ?button_ui`，`"show": false`（JSON 中唯一一处 show:false），文本 ID 300427「展开命令面板」。
- 屏幕换算：BackgroundRight 图像左上 (258,873)，设计坐标 ×0.5。Collapse → (258+1253/2, 873+48/2) = (884.5,897) 19×25.5；Expand → (886,897) 19×25。与 20 张参考帧中第 18 帧模板匹配：CollapseButtonNormal 在 (884,897) 处误差 16.35（同点 Hover 18.45、Active 20.61、Expand 29.06），故 Normal 面、位置正确。
- 改动：
  - `app.js` 无逻辑改动：复用既有 `r30BindFaces`（选择器 `.rg-btn[data-r30face], .rg-check`）与 `r30ApplyFaces`（Normal/Hover/Active 三态按 JSON 材质基名）；`audio-voice.js:116` 的 `#replay-chrome .rg-btn → ?button_ui` 规则直接命中。
  - `index.html` 107–109 行：新增 `#btn-collapse`（style left:884.5px;top:897px，data-r30face="CollapseButton"，title/aria「摺叠命令面板」）与 `#btn-expand`（left:886px;top:897px，data-r30face="ExpandButton"，`hidden`，title/aria「展开命令面板」）。
  - `app.css` 115–118 行：`.rg-collapse{width:19px;height:25.5px}`、`.rg-collapse img{width:19px;height:25.5px}`、`.rg-collapse[hidden]{display:none}`（覆盖 `.rg-btn` 的 35×35）。
- 未做：点击后的开合行为（见 §3）。

### 2.2 HUD-F-08-10：CivEmblem（**已全部剔除，不保留**）

- 原含徽记候选曾在 `cand/app.js` 2923–2942 行（`CTL_CIV_EMBLEM`/`CTL_EMBLEM_RECT`/`ctlEmblemMaterial`/`drawCtlEmblem`）、3059–3060 行（`drawHudText` 内调用）、4944 行（`getControlRules()` 的 `emblem` 字段）加入文明徽记绘制，矩形 (459.5,919.5) 225×140，材质来自 `civilizations.json` 的 `emblem_image_path` 映射，绘制对象取当前帧 P1（埃塞俄比亚）。
- 剔除依据：引擎中“CivEmblem 跟随哪位玩家”的调用点未定位（HUD-F-10-04 未解），绘制对象仅由 20 张参考帧观察（第 1/9/18 帧徽记与 `CivEmblemEthiopians.png` 同形，含选中 P8 葡萄牙兵营时）推断。领队 2026-12-28 决定：此绑定非原版逻辑依据，按 AGENTS「无原版依据不得进入正式版」不予保留。
- 严格版 `cand/app.js` 中已无上述任何符号或字段（`grep` 确认，仅剩原先已有的记录表/计分板徽记代码）；探针 `hasEmblem === false`，默认无选中状态下 `#hudtext` 旧徽记矩形 (460,920,224,139) 的不透明像素数与 public 基线一致（均为 1307，全部来自既有 HUD 内容）。原含徽记候选留档 `cand-with-emblem/` 仅供追溯。

### 2.3 CTL-07：命令按钮网格函数更正（不绘制）

- 原函数（public `app.js:2911-2916`）按规范写 5×4=20 格、步长 80 设计 px。核对权威 JSON `BackgroundLeft/Buttons`（Anchor 45,90）：子节点恰为 15 个 CommandButton，名 `Button11,21,31,41,51`（y=0）、`Button12..52`（y=94）、`Button13..53`（y=188），80×80 TopLeft，即 5 列×3 行，列距行距 94 设计 px。规范 CTL-07 的「5×4」与 JSON 冲突，按原版资源为准更正。
- 改动 `app.js` 2910–2922 行：`CTL_BUTTONS = {origin:[45,90], base:[0,873], size:80, pitch:94, cols:5, rows:3, groupOrigin:[590,412], groupCount:21}`；`ctlButtonGrid()` 返回 15 项 `{name:'Button'+ (col+1)+(row+1), row, col, x, y, w,h}`，屏幕坐标 x=22.5+47·col、y=918+47·row、40×40。
- 不绘制的理由：回放模式下同一区域被 ReplayButtons 占据（20 张参考帧左下面板均为 4 复选框 + 9 按钮，无命令网格）；正常模式命令网格的显示/隐藏规则与按钮图标语义（哪条命令、什么图标）均未从引擎读出，JPEG/PNG 材质只有统一的 `ButtonCmdIcon*` 底图（空白图标），故只更正规则函数、不渲染。
- `GroupButtons`（BackgroundRight 下 Anchor (590,412) TopRight，Button0..20 共 21 格）未改未绘制。

### 2.4 CTL-08 复选框点击音：审计结论更正，不改代码

- 审计 TSV 写「复选点击音未按 ?button_ui」。核对 JSON：4 个 CheckBox（ViewLock/FogOfWar/AllVisible/DemoLoop）**没有** ClickSound 字段；同文件 13 个 Button（含 collapse/expand）都有 `?button_ui`；WatchPlayer（DropDown）也无。`work/p1-spec/p1-voice/SPEC.md:76-78`（VOI-05）已证：控件 JSON 未提供 ClickSound 时引擎写入基类默认 `?button_select`（控件偏移 640）。`audio-voice.js` 的 `clickSoundFor` 对未命中规则的 `button` 返回 `{key:'?button_select', source:'default'}`（`audio-voice.js:20,34,124,136,142`）。探针实测 `.rg-check[data-check=viewlock]` → `{key:'?button_select', silent:false, source:'default'}`。结论：现状已符合原版数据与引擎默认值，不能加 `?button_ui`。

### 2.5 明确不实现（依据未闭合）

- CTL-01 开合平移：JSON 的 xopen=2404/xclosed=1178/xclip=560 尚无读取方，面板在 1080p 下的定位换算未读到引擎指令；只加按钮，不做开合行为。折叠态的 `CivAsiaCommandPanelExtended` 与当前默认折叠底图均已具备但未切换。
- CTL-02 蓄力条 / 回血掉血图标：显示条件已知，但 +0x44/+0x48 字段不在回放行数据中。
- CTL-03 盟友/自身姿态文案、CTL-04 多选与 StatusLabel 统计、CTL-05/06 生产进度与队列滚动：规范未解或无回放数据。
- WatchPlayer 下拉功能：只有 JSON 几何/材质（值区三片、下箭头、子列表 343×221、linesize 32 等），无任何下拉交互/切换观看玩家的引擎依据，未实现。
- 复选框的“勾选后影响什么”（镜头跟随/战雾/循环等）无引擎依据，维持原状（只切面）。

## 3. 自测

命令与输出均在 `logs/`、`results/`；脚本 `scripts/`（`r30_lib.mjs`/`transport.mjs`/`r39_smoke.mjs` 自 r39 复制，仅改 `r30_lib.mjs` 的 GUI 路径与 server 启动等待 15→90 s，属本轮测试脚本，不入 public）。

| 项目 | 结果 | 证据 |
|---|---|---|
| 语法 | `node --check cand/app.js` 通过 | — |
| R39 冒烟（**严格版** snapshot） | **36/36 PASS**（0 FAIL、0 N/A） | `logs/smoke-strict.log`、`results/r40-ctl-smoke-strict.json` |
| R40 交互探针（**严格版**） | **13/13 PASS** | `logs/probe-strict.log`、`results/r40-ctl-probe-strict.json` |
| public 基线测量 | `#hudtext` 旧徽记矩形在默认无选中态下不透明像素 1307/31136；严格版探针同值 | `logs/baseline-hudtext.log`、`results/r40-ctl-baseline-hudtext.json`（脚本 `scripts/probe_baseline_hudtext.mjs`） |
| 参考帧对照 | 严格版候选帧 7419 截图中 Collapse 按钮三角形出现在右缘 (884.5,897)，记录表下方保持 public 基线内容（无额外徽记） | `shots/r40-ctl-f7419.png`（严格版）；含徽记候选的旧截图已被覆盖 |
| 语法 | `node --check cand/app.js`、`node --check scripts/probe_r40_ctl.mjs` 通过 | — |

含徽记候选的旧结果 `results/r40-ctl-smoke.json`、`results/r40-ctl-probe.json`、`logs/smoke.log`、`logs/probe.log` 仅作历史留档，不代表最终交付。严格版相对 public 的差异已逐行核对：`app.js` 为 CTL-07 函数与 `buttonGrid` 字段、`app.css` 为 `.rg-collapse` 三行、`index.html` 为两个按钮元素，`audio-voice.js` 零差异。

探针关键数值（`results/r40-ctl-probe-strict.json`）：`#btn-collapse` rect (884.5,897,19,25.5)，img `CollapseButtonNormal.png` 已加载；`#btn-expand` hidden/display:none，img 源 `ExpandButtonNormal.png` 已加载；`getControlRules().buttonGrid` 15 项，Button11 (22.5,918)、Button21 (69.5,918)、Button12 (22.5,965)、Button53 (210.5,1012)，40×40；`emblem` material `Ethiopians`、mapCount 62；`__VOICE__.clickSoundFor('#btn-collapse')` = `?button_ui`（source field），`.rg-check` = `?button_select`（source default）；真实鼠标 hover→`CollapseButtonHover`、mousedown→`CollapseButtonActive`、mouseup→Hover、离开→Normal，点击后 voice log 记录 `{key:'button_ui', name:'Play_Button_UI', status:'playing'}`；`getControlRules()` 无 `emblem` 字段（`hasEmblem:false`）；`#hudtext` 旧徽记矩形内非透明像素 1307/31136，与 public 基线 1307 一致（含徽记候选为 11809）；全程 0 异常、0 控制台错误、0 非取消网络失败、0 意外 HTTP ≥ 400。

## 4. 未证边界

1. CivEmblem 已整段剔除，不属交付内容；“显示哪位玩家”的调用点与材质名运行时解析点（HUD-F-10-04）仍属未解，留待后续取证。
2. ButtonCollapse/Expand 的点击后果（CommandPanel 开合、状态切换、显示条件）未实现，xopen/xclosed/xclip 的读取方未定位。
3. 参考帧 18 中折叠按钮下方另有小方块状图案，属底图纹理（CivAfriSingleSelectionPanel）而非额外控件，未处理。
4. 20 张参考帧左下面板始终为 ReplayButtons；正常对局命令网格（CTL-07）在任何参考帧中未出现，其 15 个命令按钮的图标与文本未实现。
5. 未做逐像素验收。记录表状态下方背景徽记的呈现（原版中压在表格文字之下）未实现，严格版在该区域与 public 一致。
6. 测试所用 Chrome 为单实例、headless，内存闸门 R30_MIN_FREE=200 生效（第一次因空闲内存 125 MB 被拒绝，等待后通过）。

## 5. 文件清单

- `cand/{app.js,app.css,index.html,audio-voice.js}`（**最终交付严格版**；audio-voice.js 未改，SHA256 `088d3b4b…`）
- `cand-with-emblem/{app.js,app.css,index.html,audio-voice.js}`（剔除徽记前的候选留档，不交付；app.js `2e821735…`/397904 B；其余三文件与 `cand/` 逐字节相同）
- `scripts/{r30_lib.mjs,transport.mjs,r39_smoke.mjs,probe_r40_ctl.mjs,probe_baseline_hudtext.mjs}`（`probe_r40_ctl.mjs` 严格版断言徽记缺席并与基线对齐；`probe_baseline_hudtext.mjs` 只测量 public 基线）
- `results/{r40-ctl-smoke-strict.json,r40-ctl-probe-strict.json,r40-ctl-baseline-hudtext.json}`、`logs/{smoke-strict.log,probe-strict.log,baseline-hudtext.log,chrome-r30-stderr.log}`（严格版）；含徽记候选旧结果 `results/{r40-ctl-smoke.json,r40-ctl-probe.json}`、`logs/{smoke.log,probe.log}` 留档
- `shots/r40-ctl-f7419.png`（严格版当前截图）；`shots/r39-smoke-r40-ctl-smoke-strict-final.png`（严格版冒烟末帧）、`shots/r40-ctl-baseline-f-default.png`（public 基线）；`snap/`（与严格版 cand 同内容的测试快照）
- `NOTES.md`（过程笔记）；`playback/game-ui/work/r40/CLEANUP-LOG.md` 已追加两轮清理记录。
