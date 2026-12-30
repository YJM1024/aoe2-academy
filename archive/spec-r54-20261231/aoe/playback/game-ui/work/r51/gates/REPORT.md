# R51 默认路径门禁复核报告（r51-gates）

对象：`playback/game-ui/public/app.js`（R50 血条伤害窗口合并后的默认版本，sha256 `2ec6dd0a45c6f46efce2738a34ef2a70442e316843b036cfb33942cfd224449d`，426,255 B）与 `playback/game-ui/server.mjs`（R50 资源路由修复版，sha256 `a235339dbf823876…`，20,465 B），规格 1920×1080、无任何查询参数（默认开关）。所有子项均为本次 r51 新跑，未复用 r44/r48/r49 结果。机器可读汇总见 `results/r51-gates-summary.json`。

## 1. 结论

默认路径的三层门禁全部通过逻辑一致性复核。C1 界面清单 73 项中 65 项通过、0 项失败、8 项不适用；C2 八套校验脚本共 179 项通过、0 项失败、1 项不适用，截图对照 18 个场景中 12 个与合并前基线逐字节一致、6 个为本次血条修复预期改变的世界血条层像素（详见 §3）；C3 全量回放界面与交互 113 项全部通过，顺序控制 11 项全部通过。所有计分运行无页面异常、无控制台错误、无失败请求。

C1 共尝试三次：第 1 次在服务端路由修复前运行（hp-window-drops.json 404 降级），不计分；第 2 次因 CDP websocket 被关闭在 2/73 项中止；第 3 次为计分运行并全部通过（详见 §2）。

## 2. C1 界面清单（run29，`results/run29-hud-verify-prod-r24-2ec6dd0a.json`）

- 汇总：主清单 54 项 = 46 通过 / 0 失败 / 8 不适用；补充 19 项全部通过；总计 73 = 65 通过 / 0 失败 / 8 不适用；`ok=true`，consoleErrors 为空，16 张截图在 `shots/run29-2ec6dd0a/`，日志 `logs/r51-gates-c1.log`，运行 03:33:48–03:40:32（rc=0）。
- 8 项不适用全部是自 R38 起默认计分板改为画布绘制后已不存在的 DOM 结构断言（4 项 6780 计分板 DOM 行、1 项 R2-03 时钟后缀、3 项 9486 DOM 行），与 r44/r49 口径一致。
- 服务端与数据来源取证：计分运行由当前 `server.mjs`（a235339d…）代理提供；页面下发的 app.js 为 2ec6dd0a…；传输层记录 `hpwinDropsServed=2`、`hpwinDropsSha256=518f32e5…`，即页面确实取到了 `public/hp-window-drops.json`（1,739,994 B，哈希一致）。`scripts/transport.mjs` 为此仅新增两行计数（原版备份 `scripts/transport.mjs.orig-r49`）。
- 独立直连复核：`scripts/check_server_hp_direct.mjs` → `results/r51-server-hp-direct.json`：直连当前 `public/server.mjs`，`GET /hp-window-drops.json` 200 / 1,739,994 B / sha 518f32e5…；`/app.js` 200 / 2ec6dd0a… / 426,255 B；`/index.html` 200 / 68584084… / 21,839 B。
- 失败尝试留档（不覆盖历史）：
  - 第 1 次（旧 server a3062f4e，`/hp-window-drops.json` 404，hpwin 静默降级）：`results/archive-attempt1/run29-hud-verify-prod-r24-2ec6dd0a.oldserver-404-degraded.json`、`logs/archive-attempt1/r51-gates-c1-oldserver-404-degraded.log`；计数同为 73=65/0/8，按 Lead 02:17 口径不计分。
  - 第 2 次（03:31:49–03:32:09，CDP websocket 在 03:31:55 被关闭）：日志 `[DIAG] ws close event ... chromeExitCode=null sig=null` → `VERIFY ERROR: Error: cdp ws not open (Runtime.evaluate)`（run29_mac.mjs:27/28/29/71/95），只跑完 2/73 项、0 截图，rc=1；归档 `results/archive-attempt2/run29-hud-verify-prod-r24-2ec6dd0a.cdp-ws-closed.json`、`logs/archive-attempt2/r51-gates-c1-cdp-ws-closed.log`。属传输层中断（与 tour 第一段同型），不是页面断言失败；失败前 Chrome 已退出（cleanup count=0、serverExited=true），随后重跑成功。

## 3. C2 校验脚本（`results/r51-gates-*.json`，日志 `logs/r51-gates-*.log`）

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

- rules 的唯一不适用项为 CAM-15 数值高度探针（`worldToScreen` 打包后为模块作用域、非全局），同 r49。
- 八套脚本合计 179 通过 / 0 失败 / 1 不适用；每套 `exceptions`、`consoleErrors`、`httpErrors` 均为空。
- ctl 于 02:32:18–02:32:32 完成并已落盘（13/13），其余七套与 capture 于 03:22:47–03:31:49 连续完成。

### 3.1 capture 与 R49 基线对照（`results/r51-gates-capture-compare.json`、`results/r51-gates-capture-diff.json`）

- 候选变体 = 当前 2ec6dd0a…，基线变体 = 合并前 0710984e…；采集 18 场景 ×2 变体共 36 条，`ok=true`。
- 基线变体 18/18 与 R49 capture 的基线逐字节一致（采集环境无漂移）；候选变体 12/18 与 R49 候选一致，仅 6 个场景变化：
  - hd-01 f1425：差异框 [0,259,456,361]，757 px；hd-02 f1463：[454,318,493,579]，462 px；hd-06 f1901：[219,287,252,294]，231 px；hd-07 f2338：[398,330,660,381]，924 px；hd-08 f2375：[402,339,609,380]，462 px；hd-18 f7413（暂停状态）：[913,972,1472,1080]，2,078 px。
- 这些差异全部是游戏中单位/建筑头顶蓝色血条框的位置移动或出现/消失，位于游戏世界渲染层，不涉及顶部资源栏、小地图、计分板、聊天框等界面区域。依据：本次 R50 合并对 `public/app.js` 只改 30 行（仅 `HPWIN_REBUILD`/`hpwinDrops()`/`hpwinInWindow()` 与两处调用点），默认开启按每帧时钟与血条到期时刻判定可见性的血条伤害窗口重建；血条层变化属于预期内的逻辑修正，不是界面回退。裁剪对照图 `shots/r51-hpwin-capture-diff-crops.png`（左候选右基线）与放大差分图 `shots/r51-hd01-diff-zoom.png` 已人工目视确认。
- 口径：capture 为非通过型脚本，不计入 179 项之和；同帧一致率 12/18，其余 6 个按上条解释。

## 4. C3 全量回放界面与交互（`scripts/run-r29.mjs` + `scripts/probe-r29.mjs`）

- `results/report-2ec6dd0a.json`（03:29:15–03:32:03）：113/113，`pass=true`，13 个分区全部通过（defaultInventory 13、ageBar 4、selectionDefault 11、minimap 12、minimapButtons 6、endPrompt 14、restoreSwitches 7、mainmenuOptIn 5、nativeOptIn 3、optionsOverlay 12、restartConfirm 11、statsFooter 10、hygiene 5）；`errors=[]`；app.servedSha256=2ec6dd0a… 且 matches=true；20 张截图在 `shots-2ec6dd0a/`；日志 `logs/r51-gates-c3.log`（113 行 PASS）。
- 本次一次运行通过，无时序重试：`minimap liveFollow.playbackBoxMoved` 末样本 f5770 的视口框左缘为 124 像素（r49 曾两次因采样端点 123/124 跨像素失败，见 r49 报告 §4；该检查为测试对采样时刻敏感，非功能问题）。
- 顺序控制：`order/results/r44-order-control-2ec6dd0a.json`，11/11，`ok=true`，exceptions/consoleErrors 为 0；日志 `order/logs/r28-order-control-server-2ec6dd0a.log`；截图 `order/shots-2ec6dd0a/`；运行 03:32:03–03:32:18。
- 过程留档：首轮 C3 尝试于 02:15:14 被有意中止以释放锁给 C1 后续队列，未产出结果，02:29 重跑为本次计分运行；02:33–03:20 期间锁由 r51-tour 使用，03:20:03 释放后本线于 03:22:47 取得锁连续完成余下门禁与 C1 计分重跑。

## 5. 口径与边界

- 本次只验证默认开关（无查询参数）路径；开关回退与非默认组合由 r48 覆盖，不在本报告范围。
- C1 的 8 项不适用与 C2 的 1 项不适用不计入通过，也不视为失败；口径与 r44/r49 一致。
- 公共代码未改动；`public/app.js`（2ec6dd0a…）、`app.css`（868f40f1…）、`index.html`（68584084…）、`ui-fonts.js`（10f6f4ed…）、`hp-window-drops.json`（518f32e5…）、`server.mjs`（a235339d…）在运行前后哈希一致（见汇总 JSON `publicUnchanged` 与 03:42 复核）。
- 未启动原版游戏或 Capture Age；未碰 `.git`；未写 PROJECT-STATUS.md 与账本。
- 共享锁 `work/r51/.chrome-lock` 本线窗口：02:11:03–02:15:29（C1 第 1 次）、02:29:15–02:32:32（C3+ORDER+ctl）、03:22:47–03:32:09（C2 七套+capture；其间 C1 第 2 次中止后释放）、03:33:48–03:40:32（C1 计分重跑）；每次结束即 rmdir，当前锁不存在。
- 过程中的权限侧注：本会话的 `bash` 工具对 `/Users/yangjunmin/.dsh/dsh-runtimes/...` 路径有只读策略拦截（「permission policy files are read-only to agents」），故 Pillow 图像差分改用项目虚拟环境 `/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python` 执行；不影响任何门禁结论。

## 6. 产物清单

- 结果 JSON：`results/r51-gates-summary.json`（机器可读汇总，含各结果/脚本/日志 sha256 与字节数、三次 C1 尝试、capture 对照与差分、public 哈希、锁时间线、时间线）；`results/r51-gates-{rules,smoke,ctl,av,flags,hudfaces,terlayer,checks31,capture}.json`；`results/r51-gates-capture-compare.json`、`results/r51-gates-capture-diff.json`；`results/run29-hud-verify-prod-r24-2ec6dd0a.json`；`results/report-2ec6dd0a.json`；`results/snapshot-hashes-2ec6dd0a.json`；`results/preflight-2ec6dd0a.json`；`results/merge-flags.json`；`results/r51-server-hp-direct.json`。
- 归档（不计分/失败留档）：`results/archive-attempt1/run29-hud-verify-prod-r24-2ec6dd0a.oldserver-404-degraded.json`；`results/archive-attempt2/run29-hud-verify-prod-r24-2ec6dd0a.cdp-ws-closed.json`。
- 脚本：`scripts/run_r51_gates.sh`、`scripts/run_r51_remainder.sh`、`scripts/wait_for_tour_then_run.sh`、`scripts/make_r51_summary.mjs`、`scripts/compare_capture.mjs`、`scripts/diff_capture_frames.py`、`scripts/check_server_hp_direct.mjs`、`scripts/check_transport_hp.mjs`、`scripts/transport.mjs`（新增 hpwin 取证两行；原版 `scripts/transport.mjs.orig-r49`），以及 r49/r44 原样或经说明修改的探针脚本。
- 日志：`logs/`（链日志 `r51-gates-chain.log`、各门禁日志 `r51-gates-*.log`、`logs/archive-attempt1/`、`logs/archive-attempt2/`）。
- 截图：`shots/`（含 run29 16 张、capture 36 张、ctl/flags/terlayer 等探针图、`r51-hpwin-capture-diff-crops.png`、`r51-hd01-diff-zoom.png`）、`shots-2ec6dd0a/`（C3 20 张）、`order/shots-2ec6dd0a/`（顺序控制）。
- 清理记录：`CLEANUP-LOG.md`（本目录）与 `work/CLEANUP-LOG.md` 末尾条目。
