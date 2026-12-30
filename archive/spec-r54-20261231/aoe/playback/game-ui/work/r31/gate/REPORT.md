# R31 合并快照验收报告（r31-merged）

- 验收对象：`playback/game-ui/work/r31/merge2/snap`（R31 第二波合并快照；app.js 未改，sha256 `37ddf06e…`）。
- 验收脚本：`run_candidate.mjs`（check_patch + smoke + rules）、`r31_checks.mjs`（本轮新增的 6 组真实鼠标/键盘专项检查）、`r31_checks2.mjs`（确认框与时间表补测，run1 记录保留）。
- 全程单个 headless Chrome 顺序执行；transport 为本机独立静态代理（不依赖 54420 live 服务）；未修改快照、未启动游戏、未提交 git。

## 1. 结论

| 项 | 结果 | 记录 |
|---|---|---|
| 基础冒烟（smoke） | 过 25、不适用 1、失败 0 | `results/smoke-r31-merged.json` |
| 回放规则（rules） | 过 34、不适用 1、失败 0 | `results/rules-r31-merged.json` |
| R31 专项检查（checks） | 过 33、失败 0 | `results/checks-r31-merged.json` |
| 总入口 | ok=true | `results/run-r31-merged.json` |

不适用两项属已知口径：默认启动下主菜单为可选进入，不自动显示；规则脚本的 CAM-15 数值探针因 worldToScreen 为模块内函数而无法从外部取值（与前几轮一致）。

首次运行（`results/*.run1-missingasset.json`）发现 4 条失败，全部出自同一根因：合并快照的 `mainmenu/` 缺少 `popup_menu_bg.png` 与 `button_disabled.png`，重新开始确认框的背景 `RC_BG='/mainmenu/popup_menu_bg.png'` 返回 404，`RC.loaded` 永不为真，两个确认框段落等待超时。lead 补齐两份贴图（app.js/css/index.html 未变）后，全量重跑全部通过，无 404、无页面异常、无控制台错误。

## 2. 专项检查覆盖（r31_checks）

- S1 默认启动：就绪、首帧 0、9,487 帧、3877 行回放数据、0 张贴图加载失败；首帧背景色 `rgb(8,4,0)` 的最大 8 连通块 11 px（远小于 100 的阈值），无黑色块；选项脚本与 5 个标签页已加载但浮层关闭；无 4xx、无异常。
- S2 `?mainmenu=1` + Esc：主菜单打开（7 行可点）。真实鼠标点击「选项」→ 选项浮层全屏打开于「图像」，主菜单关闭；8 张贴图全部 200；真实鼠标依次点击 5 个标签页，均落在各自页签（Interface/Graphics/Audio/Game/Hotkeys），每页内容覆盖率 97.8%。Esc 关闭后回放视图恢复、地图不空白、菜单/统计保持关闭。
- S3 `?options=1`：自动打开于「界面」页、全屏可见、回放已暂停；Esc 关闭后视图就绪。
- S4 `?stats=1`：统计打开、6 页签末页为「时间表」。回放模式页脚 4 个按钮（返回回放 / 重玩 / 使用 CA 旁观 / 返回地图），游戏模式 6 个，切回回放 4 个，DOM 热区与状态坐标一致。真实点击「重玩」→ 确认框打开（来源 stats-replay，画面停在 200 帧、暂停）；Esc 关闭且帧不变；再点「重玩」+ Enter → 确认框关闭、回到第 0 帧并暂停、显示「离线原型近似」提示。
- S5 `?mainmenu=1` 定位 150 帧：点击「重新开始」→ 确认框叠在主菜单上（来源 mainmenu，帧 150、暂停）；Esc 只关确认框、主菜单保持打开；再点 + Enter → 确认框与主菜单都关闭、帧归 0、提示出现。
- S6 统计页真实点击第 6 页签「时间表」：打开、加载完成、无错误、画布覆盖率 97.5%；Esc 关闭。
- S7 全程：1,223 次响应中 0 条 4xx、0 失败、0 异常。

## 3. 发现的非失败观察（供 lead 参考，不阻断签收）

- 确认框「重新开始」执行的是「回到首帧并暂停 + 近似提示」，不是原版会话重建；与既有决策一致，弹窗内文字 21 号经原版字体图集路径绘制。
- 时间表页目前为静态标签布局，无对局数据行（规则脚本未覆盖此页数据）。
- 确认框面板无遮罩层（原版无实拍依据，未绘图）。

## 4. 截图

`shots/r31-default-frame0.png`、`r31-mainmenu-open.png`、`r31-options-from-menu.png`、`r31-options-tab-last.png`、`r31-options-direct.png`、`r31-after-options-close.png`、`r31-stats-footer.png`、`r31-restart-confirm.png`、`r31-mainmenu-restart-confirm.png`、`r31-stats-timeline.png`。
