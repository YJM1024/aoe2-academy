# R40 合并候选晋升记录（work/r40/merge）

日期：2026-12-28 05:12–05:14 完成晋升。

## 1. 结论

R40 四个方向的候选（sprites-default、ctl-interaction 严格版、audio-volume、hud-counters）已合并为一个候选并整体晋升到 `playback/game-ui/public/`。晋升前在候选快照上通过全部可用门禁：冒烟 36/36、交互探针 13/13、音频浏览器冒烟 27/27、音频单元 37/37、资源条单元 14/14、时代条单元 16/16、开关矩阵 18/18；晋升后对 54420 实际服务返回的 app.js 哈希等于候选，实服冒烟在晋升后运行。哈希清单重算并通过校验（0 坏、0 缺、覆盖无缺口）。

## 2. 候选组成（相对晋升前 public `0e12652b…`）

- 晋升后 public：app.js `dc5121da984c3cff4536f6808ed808e717d88263a1cb13b987d37306dd0fcb6b`（400086 B）、app.css `868f40f1c0d7f4b9e770a0aa8fe4a923e070c1b0158c9c5c3eeea0ac5b3074a3`（29308 B）、index.html `cb6193d9a2af76d648ecbc9b67ca26c7eb9e0489c0a0a02b52f2fd3164b05d61`（20586 B）。
- 新增：audio-volume.js `7673b6de…`、audio-ui-sounds.js `b6b728db…`。
- 修改：audio-voice.js `ba5b8f1c…`、audio-game-music.js `d9be66b7…`、mainmenu/options/options.js `ebb508e6…`。
- 晋升前 public 文件备份于 `work/r40/merge/backup/`。
- 合并内容：
  - sprites-default（A）：`ST.r38Exact` 默认开启，精确精灵路径（R39 缓存版）成为默认；`?r38=0` 回退旧近似，`?r38=1` 同原语义。候选还须未证边界沿 r39 缓存（meta 奇偶、逐出路径）。
  - ctl-interaction（B，严格版，无 CivEmblem）：HUD-F-08-10 ButtonCollapse/ButtonExpand 两按钮按 widgetui JSON 几何与材质接入（三态 + 点击音 `?button_ui`）；CTL-07 网格更正为 15 个 CommandButton（5 列 × 3 行，80×80，间距 94 设计 px），并更正 `getControlRules().buttonGrid`。
  - audio-volume（C）：MUS-16/18/19/20 四个音量滑杆 → 选项整数 0–100 → 读取 ÷100 → 写回立即调音量设置函数 → 写 Wwise 全局参数；总音量与音乐音量接现有 Web Audio 增益链；音乐 Exp1 内点不近似（记录参数、增益保持上一可支持值）、音效/人声/旁白不新建总线。SFX-03/VOI-05/06/07 点击音改读 widgetui 定义生成表（132 文件、284 处 ClickSound），字段缺失走基类 `?button_select`；悬停音因数据层无字段且缺省事件 0 动作不加。
  - hud-counters（D）：CTL-11 Idle 按钮状态字按反汇编更正（常态 8、StopPopFlash 回收 8、闪烁位只取商最低位 `(n&1)<<3`、将到期 200 ms / 到期后 500 ms）；新增资源条显示契约纯函数（仅存在 MIR 报文时产出内容，本录像不记录 MIR 故界面不画村民数/闲置数/人口闪烁，不编造数值）；人口图标顶边 9→7.5 px。
- 合并冲突：app.js 仅末尾 `getControlRules()` 同一行冲突，保留双方键（buttonGrid + resourceBar/resourceLabels/idleFaces）。
- 合并层修正：C 的 audio-voice.js 以 widgetui 表替换 CSS 兜底点击音规则后，B 新增的两个按钮不在表中；按 widgetui 定义补上 `ButtonCollapse`/`ButtonExpand` 绑定（ClickSound 均为 `?button_ui`），修正后交互探针 13/13。

## 3. 门禁结果（晋升前候选快照）

| 门禁 | 结果 | 证据（work/r40/merge/results/） |
|---|---|---|
| 语法 node --check 全部改动 js | 通过 | — |
| R39 冒烟 | 36/36 PASS | r39-smoke-merge.json |
| 交互探针 | 13/13 PASS | r40-ctl-probe-merge.json |
| 音频浏览器冒烟 | 27/27 PASS | r40-av-smoke-merge.json |
| 音频单元 | 37/37 PASS | unit.json |
| 资源条单元 | 14/14 PASS | unit-counters.json |
| 开关矩阵 | 18/18 PASS（默认 r38Exact 开；?r38=0 回退） | r40-flags.json |
| 18 帧抓图 | 全部 ok、零异常 | capture-merge-*.json |
| 完整性校验（晋升前） | 0 坏 0 缺 未覆盖 0 | logs/ |

像素对照：候选默认 vs public ?r38=1 每帧差 1443–1445 px（0.0697%），世界区 0 差；差异全部在人口图标上移 1.5 px（1307 px）、折叠按钮出现（52 px）与底部 x=297 单列 84 px（通道差 ≤ 9，归因为按钮元素引入的亚像素抗锯齿舍入，仅换 B 的 index.html 即复现、仅换 app.css 则 0 差）。候选 ?r38=0 vs public 默认同样三处、世界区 0 差。候选默认 vs public 默认差 233,187–386,276 px（11.25–18.63%），属精确精灵路径替换近似路径的预期变化。

性能（交错 2 轮 × 30 s）：候选 58.05 / 58.13 fps（trueDraw 7.02 / 7.20 ms），public 58.83 / 58.13 fps（7.96 / 8.08 ms）；两臂 p50/p90 均 16.7 ms，无回退、零错误。

## 4. 晋升后

- 证据清单：`scripts/update-hashes-r40.mjs` 更新 deliverables-sha256.txt 6 行、新增 2 行（audio-volume.js、audio-ui-sounds.js），SHA256SUMS 对应行更新；`scripts/verify-hashes.mjs`：evidence 159 条 0 坏 0 缺；deliverables 3454 条 0 坏 0 缺；coverage 136154，未覆盖 0。
- 54420 实服：`/app.js` HTTP 200，大小 400086，哈希等于候选 `dc5121da…`。首次实服冒烟（r40-smoke-live-post）35/36：audit 发现新增的两个脚本 audio-volume.js、audio-ui-sounds.js 被服务器静态白名单拦成 404——`server.mjs` 第 265 行的白名单需补这两项。已在 server.mjs 白名单追加 `/audio-volume.js`、`/audio-ui-sounds.js`（未放宽路径校验），重启 54420 服务（新 pid 写入 server.pid），四文件 HTTP 200 且大小一致；deliverables 清单重算（server.mjs、server.pid 两行变化），verify-hashes 0 坏 0 缺 未覆盖 0；实服冒烟重跑 36/36 PASS（结果 results/r40-smoke-live-post2.json）。
- 晋升后 public 哈希：app.js dc5121da…、app.css 868f40f1…、index.html cb6193d9…、audio-voice.js ba5b8f1c…、audio-game-music.js d9be66b7…、audio-volume.js 7673b6de…、audio-ui-sounds.js b6b728db…、mainmenu/options/options.js ebb508e6…。

## 5. 未证边界（沿用各方向 REPORT）

- 精确精灵路径：meta 奇偶丢弃未实现；缓存逐出仅在 1MB 预算下验过；旧注释仍有 OFF-by-default 字样。
- 交互：Collapse/Expand 点击后的开合平移行为未实现（xopen/xclosed/xclip 读取方未定位）；正常模式命令网格图标与显示条件未定；多选统计、选中卡蓄力/盟友姿态等未实现。
- 音频：音乐 Exp1 内点未求值；音效/人声/旁白无总线图；button_gfx 在回放页无对应控件；听感未判定。
- 资源条：Workers/IdleWorkers 数值与 Idle 按钮四态切换、LowPop 颜色因缺少 MIR 报文与材质依据未实现。
- 剩余逻辑冲突：COL-01、TER-01（画面结构）在 R41 color-terrain 进行中。
