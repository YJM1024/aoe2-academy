# r42-controls 摘要（给 Lead）

结论：本轮控件三项接入在当前证据下都不宜写入正式候选，`cand/` 保持与 `public/` 逐字节相同（空 diff），没有新增代码。报告全文见 `work/r42/controls/REPORT.md`。

依据：

- **命令网格绘制**：widgetui 的 `Buttons` 锚点没有显示开关字段；每格的基础材质是空白底图，具体图标由运行期命令系统提供，静态资源里没有可画的图标；回放模式下该区域由回放按钮组占用，两组何时显示/互斥的判据未在引擎中找到。因此不绘制。
- **状态机接渲染**：CTL-11 纯函数再次与反汇编核对一致（Start/StopPopFlash、200/500 毫秒周期、奇偶位移位）。但「状态位→材质面」映射未证实；而且当前回放数据里没有这三种字符串事件，闪烁没有触发源。常态 Idle 面是已接入的 Normal 面，静止画面不变。PopulationFlash 的文字来源和颜色材质也仍未证。
- **资源条 Workers / IdleWorkers**：这些数字来自 `" MIR"` 消息体；已复查 `data/hud-extra.json`、`hud-players.json`、`hud-layout.json` 与 public 代码，没有 MIR 报文或 workers 字段，无法取数，按规范不造数。

自测：`node --check` 通过；既有 `unit.mjs` 16/16 通过；新增纯函数自测 `ctl_pure_selftest.mjs` 9/9 通过（结果在 `results/ctl-pure-selftest.json`）；候选与 public 的 sha256 相同、diff 0 行。

未证与后续取证：状态位→材质面的查表绘制路径；`commandpanel.json` 的 xopen/xclosed/xclip 与两组按钮的可见性写入点；MIR 消息发送方或运行时抓取。未启动游戏/Capture Age。临时 `tmp/n.png`、`tmp/d.png` 已清理并记入 CLEANUP-LOG。

需要 Lead 知道的决定：在无证据前不绘制网格、不接未映射的状态面、不画无数据来源的数值；候选为空改动，可直接不合并。
