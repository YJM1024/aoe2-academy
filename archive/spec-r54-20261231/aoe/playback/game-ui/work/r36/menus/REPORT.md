# R36 外围菜单差距清单与候选报告（r36-menus）

日期：2026-12-27（CST）· 工作目录：`playback/game-ui/work/r36/menus/`（以下相对本目录）· 轨道：r36-menus（父 lead，树 tree-6ea798a7a5b603dd）
写入范围：仅本目录。`public/` 未改、未删除文件、未提交 git、未启动原版游戏。
候选 `snap/` 是当前 `public/`（基线 app.js sha256 前缀 9350b540a50d，2026-12-27 12:21:56）的整份副本，叠加两处改动：① r33-options 布局候选按最新公开版本重基；② 主菜单按钮显示谓词补齐（MEN-08）。已验证 12/12 项自测通过（见第六节）。

## 一、结论

外围菜单这块目前「已经在默认版本里的」比任务书描述的更多：重赛/重新开始确认框、回放完成提示、主菜单显示条件函数在现行 `public/app.js` 中都已存在（R31、R30 已进主干），所以本轮不再重复实现，只做验证与登记。真正还能落地的候选是两项：一是把上一轮未并入的选项屏布局候选按最新公开版本重新核对合并，二是补上主菜单「哪些按钮可见」这条规则在绘制层的落实。前者改动四个文件（选项页绘制脚本、热键数据、页面脚本引用，以及主菜单显示谓词所在的 app.js），后者只改 app.js 一个函数族。两项都只在本候选内，未并入公开版本。

## 二、外围菜单差距清单（对照 SPEC-FINAL、MENU-VISIBILITY.md、OPTIONS-LAYOUT.md、MATERIALS-NOTES.md）

| 项目 | 规范要求 | 现行 public 状态 | 差距 / 结论 |
|---|---|---|---|
| 主菜单显示条件（MEN-06） | 原版默认可用：菜单按钮与 Esc 打开，F10 是「菜单」热键 | `?mainmenu=1` 才启用，默认关；F10/Esc 已接入 | **冲突未解**：gate 脚本断言默认启动时菜单关闭，属于 gate 与规范的分歧，需 lead 定夺；本轮不动开关 |
| 主菜单按钮可见性（MEN-08） | 每次刷新按谓词重建列表，从 13 项表选按钮；实拍七项 | `mmAvailability()` 已按谓词隐藏按钮并禁用热区，但绘制循环仍按数组下标画全部七行、焦点可落到隐藏项上 | **本轮补齐**（候选改动 ②）：只绘可见行、可见行连续排位、键盘焦点跳过隐藏行 |
| 8 个谓词字段的业务名 | 统计/加载/重新开始/投降/暂停恢复的完整条件 | 只有 `ST.mmFlags` 注入点，默认全显示七项 | 未闭环：字段业务含义（+0x24、+0x88、+0x89、+0x91、+0xbb4、+0xd98）未定名，数据无来源；CA 旁观条件未知 |
| 主菜单几何（MEN-07） | 面板由定义给出 950×720 实拍 475×360，居中放置 | 面板 472.1×399、y=340，为实拍拟合值 | 外框与定义有出入（MEN-U-02），未修 |
| 主菜单贴图（MEN-04） | 面板按 dialog2_9slice 九宫格（P1=84,133 P2=133,84），按钮用 button_large_*（706×111），关闭用 button_large_normal + button_close_cross（85×87） | 面板/标题装饰/CA 图标/红按钮贴图与游戏源**逐字节相同**（popup_menu_bg、header_ornaments、CAIconGold、ButtonRed 四态），但按钮用 ButtonRed 套而非 ButtonLarge，关闭用 close_* 自绘套，面板整图拉伸未切九宫格 | **已导出原版贴图，无需再导**：调查结论是「材质本身已是原版原件，偏差在绘制方式」；重做九宫格与大按钮属中工作量，本轮未做 |
| 选项屏五页（MEN-22） | 122 控件；界面 18 坐标已定，其余为面板框+节距近似 | 五页均可开，图形页为实拍测量；界面/音频/游戏/热键为统一堆叠近似 | **本轮重基 r33 候选**（候选改动 ①）：界面页逐项坐标；音频/游戏面板框取自运行时定义；热键页三栏 + 原版热键数据。音频/游戏页内为近似、热键图标为字符、无滚动，均如实标注 |
| 选项屏入口（MEN-10） | 主菜单「选项」先开简化设置菜单再进完整选项屏 | 主菜单「选项」直接开完整选项屏 | 未做简化设置菜单，差距保留 |
| 重新开始确认（MEN-09） | dialogconfirmrestartreplay：「从头开始？」是/否，Enter/Esc | `openRestartConfirm` 已实现；入口为局内重新开始按钮、主菜单「重新开始」、统计页「重玩」；文案/按钮/几何取自界面定义折半，贴图 ButtonRed 四态为原件；弹窗后不画遮罩（无依据） | **已在主干**：本轮截图验证可正常打开（04-restart-confirm.png），非本轮新做。行为仍为近似：确认后回到首帧并暂停，非重建对局 |
| 回放完成提示（MEN-14） | 引擎自绘文本「游戏回放已完成。」，非对话框；几何无定义只能对拍 | 已实现：末帧到达且 gameEnded 时打开，标题白字（引擎写点常量），两按钮「返回地图/离开地图」；「离开地图」仅提示 | **已在主干**：标题实测墨色比代码值暗，着色中间环节未追到，保持「近似」状态 |
| 局内主菜单按钮在暂停/结束时的显示 | 同 MEN-08 谓词；实拍暂停与终局都显示七项 | 同 MEN-08；本场数据没有这些标志，默认七项 | 真值表取决于字段定名，未闭环 |
| 暂停/恢复、投降、存档、章节等按钮 | 表 A 可生成的按钮 | 未实现 | 未做，依赖对局会话能力 |

## 三、候选改动 ①：选项屏候选按最新 public 重基

- 来源：`work/r33/options/snap/`（上一轮未并入，见 `work/r33/merge/REPORT.md` §2 排除列表）。重基方式：以当前 `public/` 整份复制为 `snap/`，再放入 r33 的 `mainmenu/options/options.js`，新增 `mainmenu/options/hotkeys-data.js`，并在 `snap/index.html` 的选项数据脚本后加一行热键数据引用；r33 候选对旧版 `app.js/app.css` 的差异不带入（那属旧基线内容，最新 public 已有其后继改动）。重基后 `snap/app.js`、`snap/app.css` 与 public 相同（仅第 ② 项修改 app.js）。
- 内容：界面页按原版 1920×1080 界面页实拍逐项对位（面板矩形、分节标题居中、复选框/下拉框/滑杆坐标）；音频页（三栏）、游戏页（两栏）面板框取自原版运行时界面定义，页内行距沿用界面页实拍同类控件节距（近似）；热键页按界面配置三栏比例排版，并接入游戏安装目录热键定义生成的默认配置（24 组 382 条），点击组名可切换右栏；图形页与页签、标题、底栏按钮未动。控件总数 122。
- 证据边界：音频/游戏页没有实拍，页内排布为近似而非逐项坐标；第三栏「语音聊天」只见于运行时定义、未获实拍确认；热键页按钮图标用字符代替原版美术、无滚动；界面页实拍为缩放图，未计算相似度。以上均已在 r33 报告与代码注释标注。
- 改动文件：`mainmenu/options/options.js`（替换）、`mainmenu/options/hotkeys-data.js`（新增）、`index.html`（+1 行）。

## 四、候选改动 ②：主菜单可见性谓词落实到绘制层（MEN-08）

- 问题：`mmAvailability()` 已决定哪些项可见，热区也被隐藏/禁用，但 `mmDraw()` 仍按下标画全部七行，`mmItemRect()` 仍按固定下标算纵坐标，`mmSetFocus()` 仍七项循环。若谓词隐藏了中间某项（例如统计、加载），画面会出现「空洞」或隐藏行仍被绘制，键盘焦点会落到不可见项。
- 改法：新增 `mmVisibleIdx()`（按谓词返回可见原始下标）；`mmItemRect(i)` 改为可见行连续排位（第 k 个可见项落在 y0 + k×pitch，隐藏项给占位矩形以便旧调用不崩）；`mmDraw()` 跳过不可见项；`mmSetFocus()` 只落在可见项上。
- 依据：SPEC-FINAL §2 / MENU-VISIBILITY.md §2.2「先摘掉旧按钮再按谓词重建并逐个排 y」；MEN-08 修订。改动仅在候选 `snap/app.js` 的 `mmVisibleIdx/mmItemRect/mmSetFocus/mmDraw` 四处，未改任何默认值、开关或几何常量。
- 自测：令 `ST.mmFlags={stats:false,load:false,restartLockedA91:true}` 后，剩余 4 项为 退出当前游戏 / 使用 CA 旁观 / 选项 / 取消，纵坐标连续无空洞，焦点落在可见项（截图 01b-mainmenu-filtered.png）；恢复默认后七项与基线一致（01-mainmenu.png）。

## 五、主菜单贴图材质调查结论（任务书所问）

- 未找到名为 menus-materials 的独立报告；该主题以 `work/p1-spec/p1-menus/r2/MATERIALS-NOTES.md`（§4 未解 4）、`r2/MATERIALS-TABLE.md`、`r2/materials-table.json`（schema `p1-menus-materials-table/1`，含 `menus-materials` 字样的表名）形式存在，原版材质已由 `r2/extract_material.py` 导出到 `playback/ui-review/stats-assets/materials` 等目录。
- 本轮现场核对：`public/mainmenu/popup_menu_bg.png` 与游戏 `widgetui/textures/backgrounds/popup_menu_bg.png` 摘要相同；`header_ornaments.png` 与游戏 `widgetui/textures/menu/decoration/header_ornaments.png` 相同；`caicon.png` 与 `stats-assets/materials/CAIconGold.png` 相同；`button_normal/hover/active/disabled.png` 的摘要与 `ButtonRedNormal/Hover/Clicked/Disabled.png` 一一相同。因此「主菜单贴图来自自制」的说法不成立；真实差距是绘制方式（九宫格、ButtonLarge 套、关闭按钮），要改需连同几何与实拍对拍一起重做，本轮未做。

## 六、自测

- 环境：独立私有的 `server.mjs --port 0` 上游 + 回环转发层（`tools/transport.mjs`，由本轮从 gate 脚本复制并加了一行 `/mainmenu/*` 优先取快照文件的覆盖）；无头 Chrome 1920×1080，单实例，全新临时配置目录。自测脚本 `tools/menus_shot.mjs`，结果 `results/r36-menus.json`。
- 结果：12/12 通过，无脚本异常、无控制台错误、无网络失败。截图 `shots/`：`01-mainmenu.png`（?mainmenu=1 打开，七行）、`01b-mainmenu-filtered.png`（谓词过滤后四行）、`02-options-tab1..5-*.png`（界面/图像/音频/游戏/热键五页，122 控件、41 资源全部加载）、`03-after-options-close.png`、`04-restart-confirm.png`（现行确认框验证）。
- 目视：主菜单七行排布与之前一致；界面页分节标题居中、双列面板与实拍对位；音频三栏、游戏两栏无重叠溢出；热键三栏列表正常可读；确认框文案、按钮与底色正常。未经目视逐像素核对的项目（如热键行与底栏按钮是否压线）未做量化结论。

## 七、交付物与回退

- `snap/`：完整可用副本（444 文件）。`diff/`：`app.js.diff`、`index.html.diff`、`mainmenu_options_options.js.diff`、`mainmenu_options_hotkeys-data.js.diff`（均为相对当前 public 的统一差异）。
- `SHA256SUMS.txt`：`snap/` 全部文件摘要（444 行，`shasum -a 256 -c` 全部通过）。
- `shots/`、`results/`、`tools/`（`r30_lib.mjs`、`transport.mjs`、`menus_shot.mjs`）。
- 回退：不使用 `snap/` 即维持当前 public；单独回退 ② 只需还原 app.js 的四处改动；单独回退 ① 为还原 options.js、删除 hotkeys-data.js、去掉 index.html 那一行引用。
- 并入正式版本时需注意：生产 `server.mjs` 对 `/mainmenu/` 是目录直出，新增的 hotkeys-data.js 无需改路由（r33-merge 报告提到的新增顶层脚本路由问题在这里不存在）。

## 八、未完成 / 建议下一步

1. lead 决定 MEN-06 默认开关（规范说默认可用，gate 断言默认关）与并入门槛。
2. MEN-08 剩余谓词字段的业务定名（需在游戏运行时读字段值对照），以及 CA 旁观显示条件。
3. 若要让主菜单贴图与绘制方式完全符合规范：按 dialog2_9slice 九宫格重画面板、换 ButtonLarge 按钮贴图与关闭按钮组合，再与 ref03/ref19 实拍对拍；本轮仅完成缺口登记与原件核对。
4. 选项屏音频/游戏/热键页仍为近似，需要 1080p 实拍确认。
