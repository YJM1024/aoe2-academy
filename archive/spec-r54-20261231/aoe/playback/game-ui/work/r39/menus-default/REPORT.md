# R39 menus-default 报告：局内主菜单默认可用（MEN-06）

范围：tree-6ea798a7a5b603dd / 菜单轨。候选目录 `work/r39/menus-default/`；正式目录 `playback/game-ui/public/` 未改动，未提交 git，未启动原版游戏。

## 1. 结论

- 候选只改一个开关的默认值：不带网址开关时，局内主菜单入口（右上菜单图标、Esc、F10）默认可用；`?mainmenu=0` 仍可整体关闭；`?mainmenu=1` 行为不变。页面启动时面板不展开，仅入口就绪（与参考实拍一致）。
- 改动 1 个文件，功能性改动 1 行 + 注释；`node --check` 通过；无头浏览器 30 项检查全过（逻辑验收口径）。
- 任务书提到的「主菜单九张纹理为自绘、无依据」与项目材料不符：public/mainmenu 贴图与游戏源文件逐字节相同，偏差在绘制方式（九宫格/按钮模板），属另一条线，本轮未动。

## 2. 改动清单（cand/app.js 相对 public/app.js）

| 文件 | 位置 | 改法 | 依据 | 状态 |
|---|---|---|---|---|
| cand/app.js | 4298 | `MM_ENABLED` 由仅 `?mainmenu=1` 为真改为 `!== '0'`；catch 返回 true | MEN-06：dialogingamemenu.json `ZOrder=400`；`ButtonClose.HotKey.Key=27`（Esc）；hotkeys.json `GAME_COMMAND_HOTKEYS.MENU=VK_F10`；SPEC.md 第73-77行「原版默认功能被默认关闭」判为冲突 | 逻辑一致，已实测 |
| cand/app.js | 4292-4297 | 注释改写为 R39 依据与三种 URL 行为 | 同上 | — |
| cand/app.js | 3160 | 注释改为「F10 默认、Esc 为关闭键、R39 默认可用」 | SPEC.md 第75行 | — |

受影响但未改的既有路径（原已按 MM_ENABLED 门控，默认开后自然生效）：
- Esc 开菜单：3158 行 `if (MM_ENABLED && e.key === 'Escape' && !ST.statsOpen && !ST.endOpen) { openMainMenu(); }`
- F10 开/关：3161 行 `if (e.key === 'F10' …) { if (ST.mmOpen) mmClose(true); else if (MM_ENABLED) openMainMenu(); }`
- `mmBind()` 4489 行开头仍按 `if (!MM_ENABLED) return;`（图标 `pointer-events:none` 作装饰，无点击）。
- `openMainMenu` 4427、`mmClose(resume=true)` 4417、`mmActivate` 4453、`getMainMenuState` 4526 均未改。

不含：MM 面板/按钮/提示条的拟合几何（MEN-07、MEN-U-02）、七项可见性谓词（MEN-08）、统计页后段（MEN-18/19/20）、选项数据（MEN-22）。这些在 R38 审计中已标 PARTIAL/ABSENT，仍在未解清单，本轮不冒充已解。

## 3. 与规范原文的边界

- MEN-06 不在终版 SPEC-FINAL 表格中，仅 SPEC.md 第73-77行单列（任务点名要求处理）。已按 SPEC.md 处理。
- 「默认可用」≠「开局展开」：SPEC.md 只把「默认关闭」判为冲突；参考实拍（`playback/reference/game/19-pause-mainmenu-world509s.png`、`supplement/game/03-final-main-menu.png`）开局与对局中均无面板，故候选保持「入口可用、面板 boot 隐藏」。
- Esc 既开又关（无其它对话框时）是 SPEC.md 第75行「面板绑定 Esc 关闭」+ 原实现既有的「Esc 打开」两义并存；已实测「展开时 Esc 关、收起时 Esc 开」。若后续认定原版 Esc 只能关闭，需要在主菜单线另开条目，不由本轮定断。
- 纹理口径纠正：`SPEC-FINAL.md` 第16行、`r2/MATERIALS-NOTES.md` 记载 public/mainmenu/*.png 与 widgetui 源图逐字节相同（popup_bg、header_ornaments、close_normal/hover/active、button_normal/hover/active/disabled、caicon=Logo-Gold-Border）；已用 cmp 复核。偏差仅为未按 dialog2_9slice 九宫格、ButtonLarge 模板（button_large_* + button_close_cross）绘制。结论：不存在「自绘九张」问题，入口渲染方式问题归 MEN-04，本轮不动。

## 4. 验证

方法：`scripts/probe.mjs` 起私有 `server.mjs --port 0`（不占公共端口），经 w5-r22-hud-gate 的 transport 只把 `/app.js` 指向候选或基座，静态其它文件用 public。无头 Chrome CDP 1920×1080，真实按键/鼠标事件。检查项与返回见 `results/probe.json`（`verdict=PASS`，30/30），日志 `logs/probe.log`，截图 `shots/`。

- cand 默认 `/`：ready、frame 0、9487 帧、未播放；MM enabled；boot 无面板；图标 `pointer-events:auto`、cursor pointer；7 个按钮热区齐全；F10 开（open/visible/loaded/fonts/fontReady）；打开时 playing=false；首次焦点在第一行；Esc 关；Esc 开；点图标开；F10 关；ArrowDown 到统计行（focus=1）；Enter 打开统计并发起关闭菜单；关统计后回到对局；Esc 关闭菜单后继续播放（before/after playing 均 true）；0 异常、0 console error、0 失败请求、0 HTTP≥400。
- cand `?mainmenu=0`：MM disabled，图标不可点，F10/Esc 均无效，0 异常。
- cand `?mainmenu=1`：仍 enabled，F10 可开，0 异常。
- 基座 public 默认 `/`：MM disabled，F10/Esc 均不开——R38 报告的冲突被原样复现，确认候选差异仅来自那一行。
- 截图（均 1920×1080）：cand-default-boot、cand-default-open-F10（sha 8c1e91da…；已目视：全屏暗化+「主菜单」面板+7 按钮+首行选中框）、cand-default-open-icon（与 F10 图同一 sha，两入口同画面）、cand-default-stats-from-menu、cand-mainmenu0、base-default-boot。

未测/未证边界：只测无头 Chrome、单录像单帧（首帧）；未测真实鼠标悬停/按下态视觉、未测其它分辨率、未测打开菜单时背景是否应模糊（原版弹窗后面的变暗/模糊在既有一轮就自述无依据，本轮不动）；听感/视觉像素评分不在本轮逻辑验收范围。

哈希：public/app.js `b666a33df8fd5a9f3cad39913dbef9f889328b207b8f13b479b5e032cdd46c2a`（372426 B），cand/app.js `1264ed57da780a7e71a8b0e4da7b37968ce07355d781657a72fbe8927618f5a4`（372833 B）。差异见 `diff/app.js.diff`（相对 public，3 处 hunk，28 行）。

## 5. 晋升建议（由 lead 执行，不由本轨执行）

把 `cand/app.js` 覆盖为 `public/app.js` 即可；无需其它文件。建议晋升时记一笔 MEN-06 状态由 CONFLICT 转 PASS（入口默认可用），MEN-07/MEN-08 仍未解。

## 6. 临时文件与清理

探针 finally 已删 `work/r39/menus-default/tmp/`（Chrome profile 与外部私有 server 已 kill）。进程表剩余 4 个 `server.mjs --port 0` 属其它 shell/任务（启动时间 01:17-01:18、13:20，非本轨 pid 13980），未动。未删除非临时文件。见 `work/CLEANUP-LOG.md`。
