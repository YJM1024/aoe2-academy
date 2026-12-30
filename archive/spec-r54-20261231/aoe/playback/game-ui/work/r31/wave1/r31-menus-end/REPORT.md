# R31 MENUS-END 实现报告（重新开始确认框 / 统计页脚 / 回放完成提示）

> 轨道：r31-menus-end（父 lead）· 工作目录仅限 `playback/game-ui/work/r31/wave1/r31-menus-end/`
> 改动仅落在 `snap/app.js`、`snap/app.css`、`snap/index.html`；未改 `public/`，未启动浏览器，未启动游戏，未删除文件，未提交 git。
> 自测脚本：`selftest.mjs`（35 条断言全过）。

## 1. 结论

本轮完成三项菜单与统计页收尾控件：原版重新开始确认框（MEN-09）、统计页脚按钮组按原版定义重建（MEN-16）、回放完成提示的依据修正（MEN-14）。全部写法只采用本机原版界面定义（widgetui JSON）、游戏自带字符串、游戏自带贴图与实拍参考，不引入任何拟合数值。仍未闭环的两处已在第 5 节列为未决项：确认框的遮罩层没有原版依据（故不画）；回放完成提示的最终着色仍未追到中间环节（默认代码按引擎唯一写点原值显示白色，实拍色只作参考记录）。

## 2. 依据范围

- 规范：`work/p1-spec/p1-menus/SPEC-FINAL.md`、`SPEC.md`（MEN-09、MEN-14、MEN-15、MEN-16、MEN-17）、`CONTINUATION.md`。
- 原版界面定义：本机游戏安装 `AgeOfEmpires2Data/widgetui/` 下的 `dialogconfirmrestartreplay.json`、`screenachievements.json`、`dialogendgame.json`。
- 字符串：`resources/zh/strings/key-value/key-value-strings-utf8.txt`（9016「游戏回放已完成。」、12100「从头开始？」、4003「是」、4004「否」、IDS_RETURN_TO_MAP「返回地图」、IDS_CAPTURE_AGE_SPECTATE_TEXT「使用 CA 旁观」等）。
- 贴图：本机已有提取目录 `playback/ui/extracted` 与 `stats-assets/materials`（popup_menu_bg、ButtonRedNormal/Hover/Clicked/Disabled、CAIconGold、BetaSticker 等），未新增拷贝。
- 参考实拍：`playback/reference/supplement/game/01-end-replay-complete.png`（回放完成提示）、`04-score` 等统计页各页（页脚按钮）；本机没有确认框与统计页「非回放模式」的实拍。

## 3. 规范条目 → 实现

### MEN-09 重新开始确认框（dialogconfirmrestartreplay）

| 规范内容 | 实现（`snap/app.js`，另 `index.html` / `app.css`） |
|---|---|
| 独立对话框，背景 PoppupBackground_1，实拍 640×360 | `RC_GEOM.panel = [570,340,640,360]`，画布绘制 `materials/popup_menu_bg.png`；原版 JSON ViewPort 3840×2160 折半一致 |
| 询问文字「从头开始？」编号 12100，字号 42，居中 | `RC_TEXT.msg`；字号 42 设计 → 屏幕 21（与页脚 45→22 同一换算）；`TextAnchor CentreCentre` |
| 两个按钮「是」（4003，回车）/「否」（4004，Esc），宽 221×高 35 | 画布绘制 ButtonRed 四态 + 两个透明热区 `#rc-yes` / `#rc-no`，坐标取自 JSON 折半 |
| 按钮贴图 ButtonRedNormal | 悬停、按下切换 Hover / Clicked 贴图；Disabled 面已加载但无禁用触发 |
| 入口：主菜单「重新开始」、局内重新开始按钮 | `openRestartConfirm('mainmenu')`、`#btn-restart` 点击改为先弹确认框；统计页「重玩」也改为先弹确认框 |
| 是 / 否行为 | 是 = 沿用现有「回到首帧并暂停」的近似并注明非游戏原生重开；否 / Esc = 关闭并回到原状态 |

### MEN-16 统计页脚按钮组（screenachievements.json）

| 规范内容 | 实现 |
|---|---|
| 原版六个按钮（返回主菜单 / 重玩 / 下一关 / 使用 CA 旁观 / 返回地图 / 重赛）及坐标 | `ST_FOOTER` 六条，逐条取自 JSON 折半：x 277.5 / 552.5 / 827.5 / 1102.5 / 1377.5 间距 275，y 910，250×35；重赛 825,980,250×50 |
| 回放模式实际显示 | 实拍 04 与 09 两页只出现四个按钮，且第一个标注「返回回放」：回放模式 = 返回回放 / 重玩 / 使用 CA 旁观 / 返回地图 |
| 首项文案 | `label: '返回主菜单'`（campaign 全量模式）、`labelReplay: '返回回放'`（当前回放模式）；两套共用同一按钮 |
| 按钮贴图四态 | `ButtonRedNormal/Hover/Clicked/Disabled`，指针悬停/按下切换并重绘；campaign 模式下「下一关」「重赛」在无会话状态置灰（Disabled） |
| 使用 CA 旁观图标 | 绘制 `CAIconGold.png`，位置 `ST_CA = {1312.5, 912.5, 30, 30}`，来自 JSON `IconCA` 折半 |
| 重赛贴图 | `BetaSticker.png` 于 804,969 72×72（原版 JSON RematchBetaSticker 子控件） |
| 字号与颜色 | 45 设计 → 屏幕 22，`rgb(237,206,178)`，与实拍页脚墨色一致；文字中心取按钮中心 |
| 点击行为 | 「返回回放 / 返回地图」关闭统计返回回放视图；「重玩」弹确认框；无后端动作（CA 旁观等）明确提示未实现，不假装成功 |
| 页脚布局模式 | `stFooterMode()`：默认 `replay`；另有 `game` 全量模式（原版未追踪到显示谓词，保留未改动的 JSON 定义） |

### MEN-14 回放完成提示（「游戏回放已完成。」）

- 依据确认：该提示不在 widgetui 定义中（已全量检索所有 JSON 无 9016 引用，`dialogendgame` 是胜负结算对话框，不是回放完成提示），由引擎自绘；文字颜色常量在运行时为四浮点 1.0（不透明白）。
- 本次改动：按 Lead 2026-12-27 决定（以原版为准、无引擎依据不入默认），`END_TITLE.color` 保持引擎唯一写点写入的 `rgb(255,255,255)`；实拍 01 内部实心墨色中位数 153（约 0.60 白）显著暗于白色，说明白色之后还有中间着色/混合环节未追到，已写入代码注释与第 5 节未决项；实测色 152 仅作参考记录，不进入默认代码（自测断言确认默认值不是 152）。
- 未改：几何、字号、按钮等原有近似保持不变（规范明示几何无界面定义可依，仅实拍对拍可用）。

## 4. 决策记录（按「以原版为准」自行定断）

1. **回放模式按钮集取实拍四按钮**（参考 04/09 连续两页），而非 JSON 六按钮：截图是回放场景的直接证据；JSON 六按钮作为 campaign 全量定义保留在 `game` 模式。已写进 `ST_FOOTER` 注释。
2. **首项文案两套并存**：规范 MEN-16 指出原版首项为「返回主菜单」，实拍回放场景显示「返回回放」。实现按模式切换：回放显示「返回回放」，全量模式显示「返回主菜单」，文字分别取游戏字符串。
3. **确认框未画遮罩**：本机无确认框实拍，也没有可追踪的遮罩透明度，按「不以试凑代替依据」不写任何拟合的压暗层；该项列为未决。
4. **确认框字号换算法**：采用与既有页脚（45→22）一致的设计→屏幕折半换算，42→21；居中锚点用原版 `CentreCentre`。
5. **「是」的语义**：网页端没有重建对局会话能力，沿用现有「重玩＝回到首帧并暂停」的近似，并在提示语中明确说明不是游戏原生重开；与主菜单「重新开始」同口径。
6. **「重玩」和重新开始走同一确认框**：因为原版 dialogconfirmrestartreplay 的文案就是「从头开始？」，与统计页重玩/主菜单重新开始是同一语义。
7. **回放完成提示色**（2026-12-27 Lead 决定）：默认代码按引擎唯一写点原值显示白色；实拍显著暗于白色，说明白色之后还有中间着色/混合环节未追到，实测色只作参考记录、不进默认代码。

## 5. 未决项（open）

| 项目 | 状态 | 需要的后续证据 |
|---|---|---|
| 确认框背后的压暗/模糊层 | 未实现 | 原版确认框实拍 + 遮挡层混合参数的指令证据 |
| 回放完成提示白色→实拍灰的中间着色/混合环节 | 未追踪（默认按引擎写点白色显示） | 引擎文本着色/场景渐暗的相关指令 |
| 统计页脚「使用 CA 旁观」按钮显示条件（MEN-09/可见性） | 未定 | 引擎状态谓词（`r2/MENU-VISIBILITY.md` 已列出部分未定名字段） |
| 原版统计屏非回放模式的页脚实拍 | 缺参考 | 1080p 实拍 |
| 真机/浏览器视觉回归 | 未执行（本轮禁止运行浏览器） | 后续由验证轨道在浏览器中做像素对照 |
| 确认框热键与焦点环 | 已实现键位，未做键盘可达性实测 | 浏览器验证 |

## 6. 自测

- `node --check snap/app.js`：通过。
- `node selftest.mjs`：35 项断言全过，覆盖：
  - 页脚六个按钮的几何、文字中心与 `screenachievements.json` 逐项相等（±0.01）；
  - 确认框 Background / Message / ButtonYes / ButtonNo 几何与 `dialogconfirmrestartreplay.json` 相等；
  - 确认框热键 Enter/Esc 与 JSON HotKey 一致；文案「从头开始？」「是」「否」；
  - index.html 热区坐标、CSS 遮罩规则存在；
  - `ui-fonts` 字库覆盖全部新增文字（从头开始？是否返回回放重玩下一个关卡使用 CA 旁观返回地图重赛返回主菜单）；
  - 回放模式页脚确为四按钮且首项「返回回放」；
  - 回放完成提示默认颜色等于引擎写点白色、默认代码不含实拍拟合色 152、注释记录未追到的变暗环节。
- 未运行浏览器、未启动游戏；未做像素级截图对比。

## 7. 涉及文件

- `snap/app.js`：确认框（RC 常量、`rcLoad` / `rcEnsureFonts` / `rcText` / `rcDraw` / `openRestartConfirm` / `closeRestartConfirm` / `confirmRestartReplay` / `rcBind`）；页脚（`ST_FOOTER` 六条、`stFooterMode` / `stFooterItems` / `STF_STATE` / `ST_FOOTER_FACES`、`stPaintFooterHotspots`、`drawStatsFooter` 四态与 CA 图标、`statsFooterActivate`）；回放完成提示 `END_TITLE`；对外只读接口 `getRestartConfirmState` / `openRestartConfirm` / `closeRestartConfirm` / `answerRestartConfirm` / `getStatsFooterState` / `setStatsMode`。
- `snap/app.css`：`#restart-confirm` 及其画布、热区、焦点样式。
- `snap/index.html`：`#restart-confirm` 节点（画布 + 两个热区）。
- `selftest.mjs`：静态自测脚本（只读本目录与游戏安装目录）。
