# menus 候选独立复核（r36-gate / work/r36/menus-review）

日期：2026-12-27（CST）· 对象：`work/r36/menus/snap/`（当前 public 副本 + 改动）。本目录只写复核产物，未改候选与 `public/`。

## 结论

建议 **promote**。改动范围与申报一致，只涉及 3 改 1 增；默认启动行为无回归；opt-in 主菜单、五页签、谓词过滤与确认框均通过复核，无控制台、脚本或网络错误。

## 1. 哈希差异

public（443 文件）与 menus/snap（444 文件）逐字节比对：

- changed：`app.js`（+6/−1 行：`mmVisibleIdx`、`mmItemRect`、`mmSetFocus`、`mmDraw` 四处，仅主菜单按钮可见性）、`index.html`（+1 行，选项数据脚本之后加 `/mainmenu/options/hotkeys-data.js`）、`mainmenu/options/options.js`（替换；216 行差异）。
- added：`mainmenu/options/hotkeys-data.js`（19176 字节，24 组 382 条）。
- removed：无。其余 440 文件逐字节相同。

## 2. 默认启动行为（自写探针 tools/probe_menus_default.mjs → results/r36-menus-default.json，4/4 PASS）

- 默认启动（无查询串）`getMainMenuState().open=false`、`enabled=false`。
- 按 F10 不开主菜单；按 Esc 不开主菜单（与现行 opt-in 设计一致）。
- 无异常、无控制台错误、无 HTTP 失败。截图 shots/menus-default-boot.png。

## 3. opt-in 功能（tools/menus_shot.mjs r36-menus-review → results/r36-menus-review.json，12/12 PASS）

- ?mainmenu=1 打开后七行可见：exit / stats / load / ca / options / restart / cancel。
- 谓词隐藏 stats、load、restart 后剩四行连续排位（y=414.8 / 457.23 / 499.66 / 542.09），焦点落在可见项。
- 五页签（界面/图像/音频/游戏/热键）均可打开：controlCount=122、assetsLoaded=true、debug {pages 5, approx 0, assets 41, loaded 41}。
- 重新开始确认框打开正常、贴图加载。
- 无 exceptions / console errors / log errors / http errors。
- 9 张截图与候选自测截图逐字节一致。

## 4. 环境说明

首次在 `work/r36/gate/menus-review` 运行失败（timeout upstream port），原因是工具的相对路径解析要求目录层级与 `work/r36/menus` 相同；在 `work/r36/menus-review` 重跑全部通过。属环境问题，非候选问题。

## 5. 遗留

- MEN-06 规范称主菜单默认可用，现行门禁与默认版本以 `?mainmenu=1` 为 opt-in；候选未改该开关。是否改为默认开启由 lead 定夺；若改，需同步调整 C3/smoke 对应断言与默认启动截图基线。
- 音频页、游戏页、热键页的页内排布仍为近似（候选报告已如实标注），未在本次复核中逐像素量化。
