# W5-R22 DEVIATIONS（预注册后偏差记录；门槛不变，只记录执行层适配）

## D1 — 2026-12-23 09:50 CST — smoke 速度按钮循环的变体语义适配（在 cand 重跑之前写定）
- 预注册 C3 写「对 base 与 cand 各跑一次 R21 同款 r20-smoke.mjs」。首轮 cand 实跑（09:33–09:39）在 `default path: UI ...` 后出现 `SMOKE ERROR: page eval: TypeError: Cannot read properties of null (reading 'click')`（脚本第 175 行 `document.querySelector('.speed-btn[data-speed="0.5"]').click()`），只产出 15 项检查；base 首轮 26/27 正常。
- 原因（非页面异常/非产品运行时错误）：r19c **有意**把底栏 `.speed-btn[data-speed="0.5"]` 槽位改成显式 Play 按钮 `#btn-play-go`（去掉 `speed-btn` 类与 `data-speed`；参考图该槽图标为 PlayChapterNormal），0.5× 仍保留在原型 seekbar 的 `#speed-group button[data-speed="0.5"]`（`setSpeed(0.5)` 仍被接受）。R21 脚本写于被回滚的 prod 85d7aa84，假定底栏有 4 个 `.speed-btn`。
- 适配（仅 `scripts/r20-smoke.mjs`，不改任何阈值/断言）：
  - base 保持原速度循环 `[2,8,0.5,1]`（26 项通过 + 1 项既有 FAIL，见下）；
  - cand 底栏速度循环为实际存在的 `[2,8,1]`；新增两项契约检查：① 默认视图点击 `#btn-play-go` → `state.playing=true`、图标 `RecordedGamePlayChapterNormal.png`、暂停图标 `PauseNormal`；② `?debug=1` 下点击 `#speed-group button[data-speed="0.5"]` → `state.speed=0.5`、`#clock-speed=0.5×`。原有 27 项检查名称/断言不变（除速度集合按变体参数化）。
  - C3 判定口径：公共检查上 cand 通过集合 ⊇ base 通过集合；cand 新增 2 项契约检查亦须 PASS。cand 预期检查数 = 29（若 debug 阶段完整跑完）。
- **行为契约差异（须向 Lead 明示，不计作 harness FAIL）**：默认 native 视图下 r19c 之后底栏不再有 0.5× 按钮（被 Play 取代）；0.5× 仅在 `?debug=1` 的原型 seekbar 可见/可点（或键盘/API 若支持）。这是 r19c 的已知设计变更（R19 报告已述），不是静默回归，但属于用户可见能力变化。
- 另记（环境事实）：base/cand smoke 的 UIFonts 页面解码耗时均 ~209–217 s（`pageDecodeMs`），等待字体 ~43–45 s，两边一致；与候选无关。

## 既有基线检查 FAIL（不归因候选）
- base & cand 首轮均仅 FAIL 1 项：`default load: no runtime exceptions / console errors / network failures`，detail `{"exceptions":0,"consoleErrors":0,"netFail":1}`；`networkFailures` 全为 `canceled:true`（Chrome 主动取消的预取：base 88 条、cand 50 条），与 R21 同一测量瑕疵（把 canceled 记成 netFail）。`httpErrors` 仅既有 `404 /ui-afri/civ/incas.png`；consoleErrors=0、exceptions=0。
