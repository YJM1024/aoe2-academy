# R41 界面线残留补强（hud-residual）报告

日期：2026-12-28。目录：`playback/game-ui/work/r41/hud-residual/`。基线：`playback/game-ui/public/`（R40 已晋升默认，app.js dc5121da…，index.html cb6193d9…，app.css 868f40f1…）。候选：`cand/`（22 个文件，只改 `index.html` 与 `app.js`，`app.css` 与其余文件逐字节未动；`public/` 未触碰，未提交 git）。

## 一、结论

从 R40 逻辑审计界面线的「部分/缺失」条目中，选了 3 项原版依据可直接取得的残留做候选实现，全部为基础数据层：把自拟中文文案换成游戏自带字符串表原文，把菜单栏、小地图四键、闲置村民按钮的静态图换成 widgetui 定义的状态材质。默认静止画面与当前默认逐像素一致；交互态（悬停/按下）只在指针移入时出现，未证的状态语义不强行加入。

自测：冒烟 36/36 通过；新增人脸探针 9/9 通过；18 帧抓图与默认逐帧字节相同；标题审计只发生预期改动。

## 二、逐条改动与依据

### 项 1　主数值图标提示改为原版存储量字符串（HUD-F-11-05 一部分）

- 规范条目：p1-hud SPEC-FINAL §1.2（resourcepanel 子控件 Help 号）；R40 台账 `tracks/hud-menus-overlays.tsv` HUD-F-11-05。
- 原版依据：游戏安装目录 `AgeOfEmpires2Data/widgetui/resourcepanel.json` `/Collection/Widgets/0/Widget/ChildWidgets/0|2|4|6/Widget` 的 `Help` 字段依次为 42011/42010/42012/42013；`resources/zh/strings/key-value/key-value-strings-utf8.txt` 原文为「木材储存量 / 食物储存量 / 黄金储存量 / 石料储存量」；人口 4313 原文「人口」，原已正确。
- 候选行号：`cand/index.html:20-23` 的 `alt`/`title`（原为「木材/食物/黄金/石料」）。

### 项 2　菜单栏六键与提示文案改为 menupanel 原版字符串（HUD-F-04-02、HUD-F-11-05）

- 规范条目：p1-hud SPEC-FINAL §1.4（menupanel 六键，Techtree + Objectives/Chat/Diplomacy/Settings/Menu）；R40 台账 HUD-F-04-01/02/03、HUD-F-11-05。
- 原版依据：`widgetui/menupanel.json` 六个按钮的 `AccessibilityTextOverride`：IDS_SED2_OPTION_FULL_TECH_TREE、IDS_GAME_BUTTON_GOTO_GATHER_POINT、IDS_GAME_BUTTON_CHAT、IDS_DIPLOMACY_WORD、IDS_OPTION_SPEECH_TO_TEXT_ADDITIONAL_OPTIONS、IDS_SED2_TITLE_MENU；经 `resources/zh/stringreference.json` 解析、`key-value-strings-utf8.txt` 取值依次为「完整科技树 / 任务 / 聊天 / 外交 / 设置 / 菜单」（设置经 IDS_OPTION_SPEECH_TO_TEXT_ADDITIONAL_OPTIONS，中文串表无数字号，但字符串表有原文）。
- 候选行号：`cand/index.html:47,49-53`，`title` 改为上述原文（删去「目标」「（装饰）」等自拟字样），并新增 `aria-label` 取同一原文字符串（六个键一致：完整科技树|任务|聊天|外交|设置|菜单）。
- 附带：`cand/app.js:4873` 删去 `icon.title = '主菜单（Esc）'` 的自拟覆盖，保留 menupanel.json 的 `IDS_SED2_TITLE_MENU`「菜单」作为菜单键提示（原版 `AccessibilityTextOverride` 即该 IDS，Help 为空）。

### 项 3　菜单栏、小地图四键、闲置村民按钮的 Hover/Pressed 状态材质（HUD-F-04-01、HUD-F-02-05 一部分）

- 规范条目：p1-hud SPEC-FINAL §1.4（菜单六键四态材质）、§1.2（mappanel 四键、Idle 按钮按钮态材质）。
- 原版依据（全部来自 `widgetui` 定义，非拟合）：
  - `menupanel.json`：Techtree → `IconsMenuTechtreeAztecs{Normal,Hover,Pressed}`；Menu/Diplomacy/Chat/Objectives/Settings → `Menu{Name}{Normal,Hover,Active}`。注意 JSON 里按钮状态名是 `StatePressed`，但材质文件名后缀是 `Active`（与 `app.js:2943` 既有 `CTL_IDLE_FACES` 的 StatePressed→IdleVillagerActive 一致）。
  - `mappanel.json`：ButtonFlare → `MinimapFlare*`；ButtonPlayer → `MinimapPlayerStats*`；ButtonFilter 与 ButtonColor **都**用 `MinimapFilterEconomy*`（JSON 自身复用，不是笔误）；各 `*Normal/*Hover/*Active`。
  - `resourcepanel.json`：Idle 按钮 → `IdleVillager{Normal,Hover,Active,Disabled}`；`Help` 与 `AccessibilityTextOverride` 均为空。
- 候选行号：`cand/index.html:35,47,49-53,76-79` 各元素新增 `data-r41faces="Normal,Hover,Active"` 三个真实素材路径；`cand/app.js:130-157` 新增注释块与 `r41ApplyFaces()` / `r41BindHudFaces()`；`cand/app.js:3513` 在 `r30BindFaces()` 之后调用 `r41BindHudFaces()`。
- 行为：`mouseenter` 切 Hover 素材，`mousedown` 切 Active 素材，`mouseup` 回 Hover，`mouseleave`/`blur` 回 Normal；静止态一律 Normal。菜单栏 `.menu-ico` 仅在 `MM_ENABLED` 时接收指针事件（`?mainmenu=0` 保持 `pointer-events:none`）；小地图四键与闲置村民按钮恒可接收。未切换任何其他可见状态（文字、等级、链路不变）。

### 附带：闲置村民按钮的自拟提示删除（HUD-F-02-05）

- 依据：`resourcepanel.json` 的 Idle 按钮 `Help` 与 `AccessibilityTextOverride` 都为空，原版没有可显示文案。
- `cand/index.html:35` 删去 `title="闲置村民（未绑定；Normal 态原素材）"`；`cand/app.js:105` 删去 `ic.title = '闲置村民 0（未绑定；占位）'`（只保留切换 Disabled 素材的既有逻辑，该逻辑未再加强）。

## 三、自测与抓图结果

- 语法：`node --check app.js` 通过。
- 冒烟（`scripts/r39_smoke.mjs`，候选快照）：**36/36 PASS**，无异常、无 console.error、无网络失败。结果 `results/r41-hud-residual-smoke.json`。
- 新增探针 `scripts/probe_hudfaces.mjs`（CDP 真实鼠标事件 + 真实请求）：**9/9 PASS**。结果 `results/r41-hudfaces-probe.json`。检查覆盖：资源四图标 title；菜单六键 title/aria 原文；小地图四键 title 原文；闲置村民无自拟 title；33 个状态素材文件（菜单 18 + 小地图 12 + 闲置 3）全部 HTTP 200；真实指针 hover/press/release/leave 切换素材（科技树、小地图四键、闲置村民）；菜单另外五键合成 mouseenter/mousedown/mouseup/mouseleave 切换正确；`?mainmenu=0` 时菜单图标仍 `pointer-events:none`。
- 抓图：`scripts/capture.mjs --variants base,cand`，18 帧（hd-01…hd-18）**base 与 cand 全部逐字节相同**（shots/base、shots/cand）；静止画面无任何视觉差异。另存 `shots/probe/r41-hudfaces-rest.png` 静止探针截图。
- 标题审计：`scripts/audit_titles.py cand/index.html`（`results/titles-audit-before.txt` 为 public 版、`-after.txt` 为候选版），差集恰好是上表 15 项 title/aria-label 变化，无其他文案变动。
- 差异文件：`results/cand-app.diff`（41 行）、`results/cand-index.diff`（40 行）。

## 四、未证边界与剩余清单

1. **Disabled / StateGroupActive 触发时机**（HUD-F-09-06）仍无引擎依据：未实现，候选也不强行置态；`IdleVillagerDisabled` 只在既有逻辑里出现，没接入新的人脸表（人脸表只放三态）。
2. **交互功能**：Hover/Pressed 只反映按钮面子；按钮点击后的菜单打开、统计切换等原有逻辑未改（本次不动功能）。按钮的 `ClickSound` 等仍按既有实现。
3. **AgeBar / AgeTextLabel**：审计差异「AgeBar top 15.5 还是 14.5」经规范核对（`layout-1920x1080.json` AgeBar x625 y15.5 w189 h26、AgeTextLabel 625,15.5,190×25）确认现行 15.5 正确，**未改**；`TextOutlineWidth 0.05`→像素换算无引擎规范，未发明；故时代标签描边仍是空白待做，不属本轮。
4. **Workers 小数字（HUD-F-02-03）**：资源图标下的 Workers 计数与 IdleWorkers 文本仍未绘制（原版 Help 13362–13365、300322），本轮未做。
5. **玩家列表、局内统计四表、提示条文案等**：R40 台账其余「部分/缺失」未动；属后续轮次。
6. **未逐个核对全部 73 条 Help/IDS**：本轮只改了所选控件（资源 4 图标、菜单 6 键、小地图 4 键、闲置 1 键）的提示文案；其余 title/aria 维持原状。
7. 未启动原版游戏或 Capture Age；未做 Windows 截图对照（本轮全部依据来自安装目录字符串表与 widgetui JSON 文本，无需截图取证）。

## 五、清理与边界

- 已删本次生成的 Chrome 用户数据目录（`tmp/chrome`、`tmp/chrome-r30`，约 142 MB）、测试用候选快照副本 `snap/`（与 `cand/` 逐字节相同，277 MB）、编辑前备份 `tmp/bak-r41` 与 `tmp/*.before|*.public`（约 1.3 MB）；`tmp/` 已清空。清理动作记入 `playback/game-ui/work/r41/CLEANUP-LOG.md`。
- 保留：`cand/`（候选，22 文件）、`scripts/`（含拷贝的门禁脚本与我新增的 `probe_hudfaces.mjs`、`audit_titles.py`）、`results/`、`shots/`（18+18 帧、探针图、参考裁图）、`REPORT.md`。
- 未改动 `public/`、未 git 提交、未启动原版游戏。
