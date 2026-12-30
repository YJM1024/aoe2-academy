# r51-gates 给 Lead 的结论摘要

## 结论

R50 合并并修好服务端资源路由后的默认回放器（`public/app.js` 2ec6dd0a…，426,255 B；`server.mjs` a235339d…，20,465 B）通过了本轮三层门禁的逻辑一致性复核：C1 界面清单 73 项中 65 项通过、0 项失败、8 项不适用；C2 八套校验脚本共 179 项通过、0 项失败、1 项不适用；C3 全量回放界面与交互 113 项全部通过；顺序控制 11 项全部通过。所有计分运行均无页面异常、无控制台错误、无失败请求。`public/` 未被本线修改（运行前后哈希一致）。

C2 的截图对照中 18 个场景有 12 个与合并前基线逐字节一致，6 个在游戏世界内的血条框/血条处出现像素差异——这正是本次 R50 血条伤害窗口修复预期改变的画面，差异位置全部位于世界血条层，无界面/HUD 区域变化（裁剪对照图与逐像素统计见 §3）。

## 计数（可直接入账本）

| 项目 | 通过 | 失败 | 不适用 | 说明 |
|---|---|---|---|---|
| C1 界面清单 run29（第 3 次计分运行） | 65 | 0 | 8 | 主清单 54=46P/0F/8NA；补充 19/19；8 项 NA 均为自 R38 起已不存在的 DOM 计分板断言（同 r44 口径） |
| C2 rules | 34 | 0 | 1 | NA = CAM-15 数值高度探针（worldToScreen 模块作用域） |
| C2 smoke | 38 | 0 | 0 | |
| C2 ctl | 13 | 0 | 0 | |
| C2 av | 27 | 0 | 0 | |
| C2 flags | 21 | 0 | 0 | |
| C2 hudfaces | 9 | 0 | 0 | |
| C2 terlayer | 4 | 0 | 0 | |
| C2 checks31 | 33 | 0 | 0 | |
| C2 合计 | 179 | 0 | 1 | 8 套通过型脚本之和 |
| C2 capture | 18 场景 ×2 变体 | — | — | ok=true；12/18 候选=基线同帧 sha256，6/18 为血条修复预期差异 |
| C3 全量回放 | 113 | 0 | 0 | pass=true，13 分区全过，errors=[]，一次通过无时序重试 |
| C3 order 顺序控制 | 11 | 0 | 0 | ok=true |

## C1 三次尝试与计分口径

1. **第 1 次（02:11–02:15，旧 server a3062f4e）**：在服务端路由修复之前运行，`/hp-window-drops.json` 返回 404，血条窗口逻辑静默退回旧行为；计数同为 73=65/0/8，但样本已标记降级，**不计分**，仅留档：`results/archive-attempt1/run29-hud-verify-prod-r24-2ec6dd0a.oldserver-404-degraded.json`、`logs/archive-attempt1/r51-gates-c1-oldserver-404-degraded.log`。
2. **第 2 次（03:31:49–03:32:09）**：启动后 6 秒 CDP websocket 被对端关闭（`[DIAG] ws close event ... chromeExitCode=null`，`VERIFY ERROR: Error: cdp ws not open (Runtime.evaluate)`，`run29_mac.mjs:27/28/29/71/95`），只跑完 2/73 项、0 截图、errors 计数 1，rc=1；与 tour 第一段同类的传输层中断，不是页面断言失败。被截断的同名输出已移入归档，不覆盖历史：`results/archive-attempt2/run29-hud-verify-prod-r24-2ec6dd0a.cdp-ws-closed.json`、`logs/archive-attempt2/r51-gates-c1-cdp-ws-closed.log`。
3. **第 3 次（03:33:48–03:40:32，计分）**：`results/run29-hud-verify-prod-r24-2ec6dd0a.json`，ok=true，73=65P/0F/8NA（主清单 54=46/0/8，补充 19/19），consoleErrors 为空，16 张截图在 `shots/run29-2ec6dd0a/`，日志 `logs/r51-gates-c1.log`。
   - 服务端闭环取证：本次 C1 由当前 `server.mjs` a235339d 代理提供；传输层计数 `hpwinDropsServed=2`、`hpwinDropsSha256=518f32e5…`，与 `public/hp-window-drops.json`（1,739,994 B）一致；页面下发的 app.js 为 2ec6dd0a…。
   - 独立直连复核（不经传输代理）：`results/r51-server-hp-direct.json`——`GET /hp-window-drops.json` 200、1,739,994 B、sha 518f32e5…；`/app.js` 200、2ec6dd0a…、426,255 B；`/index.html` 200、68584084…、21,839 B。

## C2 capture 的 6 个差异场景（预期内的血条变化）

- 对照文件：`results/r51-gates-capture-compare.json`（sha 与 R49 基线比对）、`results/r51-gates-capture-diff.json`（逐像素统计）、`shots/r51-hpwin-capture-diff-crops.png`（左候选右基线裁剪图）、`shots/r51-hd01-diff-zoom.png`（hd-01 放大与差分）。
- 基线变体（0710984e…）18/18 与 R49 capture 的基线逐字节一致，证明采集环境无漂移；候选变体 12/18 与 R49 候选一致，仅以下 6 个发生变化，全部是游戏中单位/建筑的蓝色血条框出现位置或有无：
  - hd-01 f1425：框 [0,259,456,361]，757 px；hd-02 f1463：[454,318,493,579]，462 px；hd-06 f1901：[219,287,252,294]，231 px；hd-07 f2338：[398,330,660,381]，924 px；hd-08 f2375：[402,339,609,380]，462 px；hd-18 f7413（暂停）：[913,972,1472,1080]，2,078 px。
- 依据：R50 合并对 `public/app.js` 仅改 30 行（+27/-1 于 1807/1938/1943 行附近），内容是默认开启的血条伤害窗口重建（同步读取 `hp-window-drops.json`，按每帧时钟与血条到期时刻判定可见性）；因此世界血条层变化属于有意修复，非回退。差异不含顶部资源栏、小地图、计分板、聊天框等界面区域。
- 口径说明：capture 不是通过/失败型门禁，`ok=true` 指采集 18 场景 ×2 变体共 36 条成功；同帧逐字节一致率 12/18，其余 6 个按上条解释。

## C3 时序敏感项

- 本次 C3 一次运行 113/113 通过（03:29:15–03:32:03），`minimap liveFollow.playbackBoxMoved` 的末样本 f5770 视口框左缘为 124 像素，通过；无需重试。留档 `results/report-2ec6dd0a.json`、`logs/r51-gates-c3.log`、`shots-2ec6dd0a/`（20 张）。
- 03:32:03–03:32:18 跑顺序控制 11/11，`order/results/r44-order-control-2ec6dd0a.json`、`order/logs/r28-order-control-server-2ec6dd0a.log`、`order/shots-2ec6dd0a/`。

## 关键产物与路径

- 机器可读汇总：`work/r51/gates/results/r51-gates-summary.json`（C1/C2/C3 计数、各结果/脚本/日志 sha256 与字节数、三次 C1 尝试、capture 对照与差分、public 哈希、锁时间线）。
- 正式报告：`work/r51/gates/REPORT.md`；清理记录：`work/r51/gates/CLEANUP-LOG.md` 与 `work/CLEANUP-LOG.md` 末尾条目。
- 脚本：`scripts/run_r51_gates.sh`、`scripts/run_r51_remainder.sh`、`scripts/wait_for_tour_then_run.sh`、`scripts/make_r51_summary.mjs`、`scripts/compare_capture.mjs`、`scripts/diff_capture_frames.py`、`scripts/check_server_hp_direct.mjs`、`scripts/check_transport_hp.mjs`；`scripts/transport.mjs` 仅加了 hpwin 取证的计数两行（原版备份 `scripts/transport.mjs.orig-r49`）。

## 口径与边界

- 只验证默认路径（无查询参数、默认开关）；开关回退与非默认组合不在本线范围（r48 已覆盖）。
- 未改 `public/`、`server.mjs`、`.git`；未写 PROJECT-STATUS.md 与账本；未启动原版游戏或 Capture Age。
- 未改其他线的目录；共享锁按约定使用并在每次结束时释放（见 REPORT 的锁时间线）。
