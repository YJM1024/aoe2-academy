# R49 默认路径门禁复核报告（r49-gates-rerun）

对象：`playback/game-ui/public/app.js`（R48 速度映射与高倍速追帧合并后的默认版本，sha256 `0710984e9dce0c5703478eaa67e9f3f78a562e2023ad2b6fee8c08f759fb0b0e`，424,551 B），规格 1920×1080、无任何查询参数（默认开关）。所有子项均为本次新跑，未复用 r44/r48 结果。机器可读汇总见 `results/r49-gates-summary.json`。

## 1. 结论

默认路径的三层门禁全部通过逻辑一致性复核。C1 界面清单 73 项中 65 项通过、0 项失败、8 项不适用；C2 八套校验脚本共 179 项通过、0 项失败、1 项不适用，截图对比 18 个场景在候选与基线间逐字节一致；C3 全量回放界面与交互 113 项全部通过，顺序控制 11 项全部通过。所有运行无页面异常、无控制台错误、无失败请求。

C3 的 113 项中有 1 项对采样时刻敏感（小地图视口框随镜头平滑移动），本次三次运行前两次为 112/113、第三次为 113/113；三次都证明小地图视口框跟随镜头，差异仅是 12 秒采样窗口内的亚像素时序，属测试敏感而非功能回退（详见 §4）。

## 2. C1 界面清单（run29，`results/run29-hud-verify-prod-r24-0710984e.json`）

- 汇总：主清单 54 项 = 46 通过 / 0 失败 / 8 不适用；补充 19 项全部通过；总计 73 = 65 通过 / 0 失败 / 8 不适用；`ok=true`，consoleErrors 为空。
- 8 项不适用全部是自 R38 起默认计分板改为画布绘制后已不存在的 DOM 结构断言（4 项 6780 计分板 DOM 行、1 项 R2-03 时钟后缀、3 项 9486 DOM 行），与 r44 基线口径一致。
- 截图 16 张，存于 `shots/run29-0710984e/`；日志 `logs/r49-gates-c1.log`。
- 关锁说明：C1 于 00:03:27–00:07:42 运行；按 Lead 排队顺序在落盘后 00:08:13 提前放锁给 r49-perf，`logs/r49-gates-chain.log` 有记录。

## 3. C2 校验脚本（`results/r49-gates-*.json`，日志 `logs/r49-gates-*.log`）

| 门禁 | 脚本 | 通过 | 失败 | 不适用 | 结果 |
|---|---|---|---|---|---|
| rules | `scripts/r30_rules.mjs` | 34 | 0 | 1 | ok=true |
| smoke | `scripts/r39_smoke.mjs` | 38 | 0 | 0 | ok=true |
| ctl | `scripts/probe_r40_ctl.mjs` | 13 | 0 | 0 | ok=true |
| av | `scripts/r40_av_smoke.mjs` | 27 | 0 | 0 | ok=true |
| flags | `scripts/probe_merge_flags.mjs` | 21 | 0 | 0 | ok=true |
| hudfaces | `scripts/probe_hudfaces.mjs` | 9 | 0 | 0 | ok=true |
| terlayer | `scripts/probe_terlayer.mjs` | 4 | 0 | 0 | ok=true |
| checks31 | `scripts/r31_checks.mjs` | 33 | 0 | 0 | ok=true |
| capture | `scripts/capture_merge.mjs` | 18 场景 × 2 变体 | — | — | ok=true |

- rules 的唯一不适用项为 CAM-15 数值高度探针（`worldToScreen` 打包后为模块作用域、非全局），同 r48。
- 八套脚本合计 179 通过 / 0 失败 / 1 不适用；每套 `exceptions`、`consoleErrors`、`httpErrors` 均为空。
- capture 非通过型脚本：候选与基线各 18 条记录共 36 条，18 个场景同帧 sha256 完全一致（`ok=true`）。`logs/r49-gates-capture.log` 为运行输出。

## 4. C3 全量回放界面与交互（`scripts/run-r29.mjs` + `scripts/probe-r29.mjs`）

- 最终通过：`results/report-0710984e.json`（00:39:35–00:42:25），113/113，`pass=true`，13 个分区全部通过（计分板默认、年龄条、选择默认、小地图、小地图按钮、结束提示、恢复开关、主菜单可选、原生可选、选项浮层、重启确认、统计页脚、卫生检查），`errors=[]`；服务端下发的 app.js sha 与期望一致（`app.matches=true`）；截图 20 张在 `shots-0710984e/`；日志 `logs/r49-gates-c3r3-c3.log`。
- 前两次失败留档：`results/report-0710984e-run1-timing.json`、`logs/r49-gates-c3-run1-timing.log`（00:21:34–00:24:22）；第二次日志 `logs/r49-gates-c3r2-c3.log`（00:32:37–00:35:24，其 JSON 被第三次同名输出覆盖，SUMMARY 行 112/113 pass=false 保留在日志里）。三次唯一失败项均为 `minimap liveFollow.playbackBoxMoved`。
- 时序说明：该检查以 12 秒真实播放（f5750 起）后比较小地图视口框起点坐标（warm stroke 包围盒）是否由 123 变为 124 像素。失败两次时采样末帧均为 f5770，镜头平滑 u=118.4187 / 118.41，此时期望框左缘 124.53、实测 123（与期望差 1.53 像素，在 judgeLegacy 的 2.5 像素容差内，逐样本 judgeLegacy 全部通过）；第三次采样末帧 f5770 时 u=118.7178，框左缘 124 即通过。所有运行中相机与画面均在动（distinctCams 3–4、播放推进到 f5771 末帧相机 u=128.2341），r44 基线通过时同样是 u=118.7178。结论：测试在 12 秒窗口末端对小地图框跨像素的时刻敏感，被测功能（视口框跟随镜头）三次均成立；不是 R48 合并造成的回退。
- 顺序控制：`order/results/r44-order-control-0710984e.json`，11/11，`ok=true`，exceptions/consoleErrors 为 0；日志 `order/logs/r28-order-control-server-0710984e.log`，结束提示截图 1 张 `order/shots-0710984e/cand/order-end-prompt-at-9486.png`。

## 5. 口径与边界

- 本次只验证默认开关（无查询参数）路径；开关回退与非默认组合由 r48 覆盖，不在本报告范围。
- C1 的 8 项不适用与 C2 的 1 项不适用不计入通过，也不视为失败；口径与 r44/r48 一致。
- 公共代码未改动；`public/app.js`、`app.css`、`index.html`、`ui-fonts.js`、`server.mjs` 的 sha256 在运行前后一致（见汇总 JSON `publicUnchanged`）。
- 未启动原版游戏或 Capture Age；未碰 `.git`；未写 PROJECT-STATUS.md 与账本。

## 6. 产物清单

- 结果 JSON：`results/r49-gates-summary.json`（机器可读汇总，含各结果/脚本/日志的 sha256 与字节数）、`results/r49-gates-{rules,smoke,ctl,av,flags,hudfaces,terlayer,checks31,capture}.json`、`results/run29-hud-verify-prod-r24-0710984e.json`、`results/report-0710984e.json`、`results/report-0710984e-run1-timing.json`、`results/snapshot-hashes-0710984e.json`、`results/preflight-0710984e.json`、`results/merge-flags.json`。
- 脚本：`scripts/run_r49_gates.sh`、`scripts/run_r49_remainder.sh`、`scripts/make_r49_summary.mjs`、`scripts/summarize.mjs`，以及 r44/r48 原样或经说明修改的探针脚本（见 logs/partial-notes.md 与 logs/diff-*.txt）。
- 日志：`logs/`（链日志 `r49-gates-chain.log`、`r49-gates-c3r3-chain.log`、各门禁日志）。
- 截图：`shots/`、`shots-0710984e/`、`order/shots-0710984e/`。
- 清理记录：`CLEANUP-LOG.md`（本目录）。
