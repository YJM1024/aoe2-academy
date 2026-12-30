# R34 新默认验收报告（r34-verify）

日期：2026-12-27（CST）· 写入范围：仅 `playback/game-ui/work/r34/verify/`（未改 `public/`、`server.mjs`，未提交 git，未删除文件）
被测对象：生产默认 `playback/game-ui/public/` 与冻结快照 `work/r34/verify/snap/`。逐字节核对一致（5 个变更文件）：

| 文件 | sha256 前 16 位 | 字节 |
|---|---|---|
| app.js | 2a1092c75b106579 | 338149 |
| app.css | 250187b1718580dc | 27579 |
| index.html | 9c92e39a100cf2b5 | 19125 |
| colorlight.js | 043ec12fc7280b25 | 10600 |
| audio-game-music.js | 2ed40c3e112fc2a3 | 21315 |

`snap/` 等于 R33 合并候选 `work/r33/merge/snap/`，也等于当前 `public/`。每个测试脚本都用私有 `server.mjs --port 0` 与环回传输，只起一个无头 Chrome，跑完退出。

## 1. 结果总表

| 检查 | 结果 | 说明 |
|---|---|---|
| 冒烟 smoke（26 项） | 24 PASS / 1 FAIL / 1 N/A | FAIL 为 `REAL KEY ArrowRight 10→11, ArrowLeft 11→10`，属测试自身 60 ms 竞态；见 §2 |
| 规则 rules（35 项） | 34 PASS / 0 FAIL / 1 N/A | 默认开关、帧数、相机、缩放夹取等全部通过；N/A 为 CAM-15 数值探针（只做源码文本检查） |
| 交互 C3（107 项） | 107 PASS / 0 FAIL | 13 个分区全部通过，见 §3 |
| 世界 18 帧 SSIM（新默认） | 18/18 有值；full 0.4590–0.6016，world 0.4287–0.6094 | 均较 R32 基线上升；仍远低于 0.98/0.95 门槛（结构性差距，非本轮回归），见 §4 |
| 统计页 5 标签 | 5/5 打开并加载；5 个整屏 SSIM ≥ 0.98 | 0.983648 / 0.983301 / 0.981707 / 0.982355 / 0.983715；9/9 关键区域 ≥ 0.95 |
| 顺序控制 ORDER（11 项） | 11 PASS / 0 FAIL | 尾帧提示、Esc、Home、Space、鼠标播放/暂停、倍速全部通过 |
| 行为回归 run29（74 项） | 48 PASS / 13 FAIL / 13 N/A | 13 个 FAIL 全是旧 t90 音乐预览断言（旧 API），非回归；见 §5 |
| 开关抽查：`?colorlight=0`、`?hudfix=0` | 通过 | 与合并门截图逐字节相同；见 §4.3 |
| 9487 锚点全量游览 | 未重测（跳过） | 上次全量耗时约 60 分钟（20:31:39Z→21:31:59Z），超出 30 分钟预算；见 §8 |
| 听感（真实扬声器）、真实 GPU 帧时 | 未测 | 见 §8 |

## 2. 冒烟与规则

脚本：复用 `work/r33/merge/scripts/`（`r30_smoke.mjs`、`r30_rules.mjs`、`r30_lib.mjs`、`probe_step.mjs`、`probe_dom.mjs`、`ref_capture.mjs`），结果写入 `results/smoke-r34.json`、`results/rules-r34.json`，日志在 `logs/`。

- 冒烟唯一 FAIL：`REAL KEY ArrowRight 10→11, ArrowLeft 11→10 (frame-exact)`，详情 `{k1:{f:11,d:10}, k2:{f:10,d:10}}`。与 R33 合并门 `smoke-merge-postfix.json` 的 FAIL 完全相同，属旧脚本在按键后立即读 `state.dataFrame` 时的竞态。
- 证据：`results/probe-step-r34.json`（脚本 `scripts/probe_step.mjs --snap snap`）显示 6 次 ArrowRight 后 1–5 ms 内 `dataFrame === frame`，最终帧正确（11）；ArrowLeft 立即为 10/10，稳定耗时 2 ms。非回归，也是测试产物。
- 规则检查 `results/rules-r34.json`：`ok=true`，34 PASS、1 N/A（CAM-15 数值高度探针）。覆盖帧数 9487、真实帧可达、默认相机跟随、手动切自由视角、缩放夹取、各实验开关默认关闭。

## 3. 统一交互探针 C3

脚本：`work/r34/verify/c3/`（`run-r29.mjs`、`probe-r29.mjs`，模板来自 `work/r32/c3`）。结果 `c3/results/report.json`：`total=107, passed=107, failed=[]`，`expectedAppSha=2a1092c75b106579…`，快照与 public 一致，`errors` 为空。分区（全部 pass）：

| 分区 | 通过/总数 | 分区 | 通过/总数 |
|---|---|---|---|
| defaultInventory | 12/12 | optionsOverlay | 12/12 |
| ageBar | 3/3 | restartConfirm | 11/11 |
| selectionDefault | 9/9 | statsFooter | 10/10 |
| minimap | 12/12 | hygiene | 5/5 |
| minimapButtons | 6/6 | mainmenuOptIn | 4/4 |
| endPrompt | 14/14 | nativeOptIn | 3/3 |
| restoreSwitches | 6/6 | | |

截图 20 张在 `c3/shots/`。耗时约 2 分 26 秒（21:41:14Z→21:43:40Z）。

## 4. 世界 18 帧 SSIM（新默认 vs 参考锚点）

采集：`world-hud/scripts/r25_capture.mjs`（改好路径：old = `work/r32/world-hud/snapshot-new`，new = `verify/snap`），18 帧 × 2 变体全部成功；`results/r34-capture.json` 记录 old sha `37ddf06e…`、new sha `2a1092c7…`，均 served＝disk。评分：`world-hud/scripts/r34_score.py --base base --cand cand` → `world-hud/results/r34-score.json`，`world-hud/logs/score.log`。R32 基线取自 `work/r32/world-hud/results/r32-summary.json`（旧 37ddf06e、新 37ddf06e 即 R32 默认；本表 old 即该 R32 默认）。

### 4.1 逐帧（RGB SSIM；旧=base / 新=cand）

| 帧 | full 旧→新 | world 旧→新 | | 帧 | full 旧→新 | world 旧→新 |
|---|---|---|---|---|---|---|
| 1425 | 0.4454→0.4655 | 0.4797→0.4876 | | 6306 | 0.5429→0.5654 | 0.5485→0.5633 |
| 1463 | 0.4496→0.4699 | 0.4829→0.4909 | | 6323 | 0.5416→0.5640 | 0.5485→0.5632 |
| 1546 | 0.4603→0.4800 | 0.4907→0.4980 | | 6469 | 0.5709→0.5924 | 0.5839→0.5970 |
| 1666 | 0.4922→0.5115 | 0.5428→0.5495 | | 6502 | 0.5642→0.5859 | 0.5726→0.5861 |
| 1751 | 0.4967→0.5161 | 0.5565→0.5630 | | 6527 | 0.5706→0.5927 | 0.5842→0.5982 |
| 1901 | 0.4996→0.5187 | 0.5720→0.5778 | | 6567 | 0.5717→0.5933 | 0.5860→0.5994 |
| 2338 | 0.4899→0.5085 | 0.5524→0.5573 | | 6594 | 0.5733→0.5950 | 0.5866→0.6000 |
| 2375 | 0.4979→0.5165 | 0.5687→0.5736 | | 6618 | 0.5773→0.5990 | 0.5897→0.6031 |
|  |  |  | | 6622 | 0.5801→0.6016 | 0.5963→0.6094 |
|  |  |  | | 7413 | 0.4433→0.4590 | 0.4226→0.4287 |

均值：full 0.5204 → 0.5408（+0.0204）；world 0.5480 → 0.5581（+0.0101）；新默认最低 full 0.4590（7413）、最高 0.6016（6622）。18 帧全部上升，无一下降。

### 4.2 分区聚合（旧→新）

hud_union 0.40524→0.45226（+0.04702）；full 0.51085→0.53027（+0.01942）；world 0.53380→0.54280（+0.00900）；topbar +0.17181；top_age_time +0.36057；bottom_bar +0.40929；playerlist_right +0.01312；bottomleft_controls +0.00107；minimap +0.00134。playing 组 full +0.01979 / hud +0.04693；paused 组 full +0.01912 / hud +0.04710。

结论：新默认在 18 个锚点上一致优于 R32 默认（HUD 条上线带来大头，colorlight 带来 world +0.009）；但整屏最高仅 0.60、HUD 最高约 0.45，离 0.98 / 0.95 验收线很远。这是 R32 起就存在的结构差距，R34 只是未被列为新回归。**不能据此说画面达到验收。**

### 4.3 开关抽查（帧 1200，`scripts/ref_capture.mjs`）

| 截图 | 查询 | sha 等于合并门截图 | 无非预期错误 |
|---|---|---|---|
| `shots/spot.png` | 默认 | 与 `merge-default-fixed-f1200.png` 逐字节相同 | ex/ce/le/http 0 |
| `shots/spotcolorlight0.png` | `?colorlight=0` | 与 `merge-colorlight0-f1200.png` 逐字节相同 | 0 |
| `shots/spothudfix0.png` | `?hudfix=0` | 与 `merge-hudfix0-fixed-f1200.png` 逐字节相同 | 0 |

- 默认 vs `?hudfix=0`：world 区 MAE 0.0，顶栏 33.64、底栏 29.71（两条被隐藏）。
- 默认 vs `?colorlight=0`：world 区 MAE 5.944、最大差 51（colorlight 开启确实改了世界光照）；合并门 `merge-colorlight0` 世界与仅 terrain-mesh 一致（MAE 0.0）。
- 说明两个回退开关有效，默认态与合并门逐字节一致。

## 5. 行为回归 run29（74 项：48 PASS / 13 FAIL / 13 N/A）

脚本：复制 `work/r32/behavior/scripts/run29_mac.mjs`（及 `transport.mjs`、`run-r32.sh`）到 `behavior/scripts/`；`behavior/snapshot-cand` 为 `../snap` 的完整副本（含 colorlight.js、audio-game-music.js）；运行 `W5_VARIANT=cand RUN29_MIN_FREE=200 node scripts/run29_mac.mjs`，结果 `behavior/results/run29-hud-verify-cand.json`、`behavior/logs/run29-r34.log`。快照哈希 `app.js 2a1092c7 338149 / app.css 250187b1 27579 / index.html 9c92e39a 19125 / ui-fonts.js 10f6f4ed 14378`。16 张截图，`consoleErrors=0`，清理后无残留进程。

- 旧清单 49 项：32 PASS、4 FAIL、13 N/A；补充 25 项：16 PASS、9 FAIL。
- **13 个 FAIL 全部是 t90 旧音乐预览断言**：测试期望旧 HTMLAudioElement 的字段 `userGesture`、`paused`、`currentTrack`、`targetFileS`。新默认已把旧四段预览代码换成 `audio-game-music.js`（Web Audio `AudioBufferSourceNode` 循环），`getMusicState()` 返回 `playing / unlocked / phase / gesture / starts / loop …`，不再有旧字段，所以这些断言失败属**测试产物，不是回归**。
- 新引擎实际状态（`behavior/results/run29-hud-verify-cand.json` 的 `music`/`musicOptIn`）：默认加载 `enabled=true, state=map, stateVerified=true`；手势前 `phase=ready-waiting-gesture, ctxState=suspended, starts=0`；真实 keydown 后 `playing=true, phase=playing, unlocked=true, gesture=keydown, starts=1, loop=true, loopEndS=117.2519167, bufferDurationS=118.153854, rtpc 100/100, mixTotalDb=-2, media=audio/music/0x31d0f452.flac`，`error=null`。`?music=1` 同样走新引擎；`setMusicEnabled(false)` 返回 `enabled=false, phase=disabled, playing=false`。对局暂停不停配乐是已知决定。
- 我另写 `scripts/probe_music_off.mjs` 复核：默认 → `setMusicEnabled(false)` → 恢复 true → `?gamemusic=0`，状态前后一致（`results/music-switch.json`）：默认 `ready-waiting-gesture → disabled → ready-waiting-gesture`，`?gamemusic=0` 手势后仍 `enabled=false, phase=disabled, starts=0`，无错误。
- 其余全部 PASS：HUD 顶/底条、计时后缀、统计标题/页脚、选择信息、小地图、尾帧提示、`?oldsb=1` 旧计分板、`?mainmenu=1`、`?music` 之外的开关、无控制台错误。

## 6. 统计页 5 标签

脚本：`scripts/capture_stats_merge.mjs --snap snap --label stats-r34`（输出 `results/stats-r34.json`、`shots/stats-merge-tab1..5.png`）；5 个标签全部打开并加载、点击全部 ok、行数 8、drawMs 16.5–31.8。截图与 `work/r33/merge/shots/stats-merge-tab*.png` **逐字节相同**（5/5），故 SSIM 与合并门一致。

| 标签 | 参考 | full SSIM | 关键区最低 |
|---|---|---|---|
| 1 得分 | 04-final-stats-score | 0.983648 | world_timer 0.973294 |
| 2 军事 | 05-final-stats-military | 0.983301 | world_timer 0.984084 |
| 3 经济 | 06-final-stats-economy | 0.981707 | world_timer 0.973255 |
| 4 科技 | 07-final-stats-technology | 0.982355 | world_timer 0.984084 |
| 5 时间线 | 09-final-stats-timeline | 0.983715 | world_timer 0.973273 |

- 均 ≥ 0.98 且 9/9 关键区 ≥ 0.95；`anchor_eligible=false`（仅度量）。
- 注意：标签 5 是「时间线」画面，应对比 `09-final-stats-timeline.png`（0.983715），对 `08-final-stats-society.png` 只有 0.955328——是参考图配错，不是回归。标签 4 对 07 与 08 均为 0.982355（两图内容相同）。交叉矩阵在 `tmp/matrix/`。
- 余量最小仍为 tab3（0.981707，距 0.98 仅 0.0017），与 R33 合并报告一致，属既有缺口。

## 7. 顺序控制 ORDER（11 项）

脚本：`order/scripts/r28_order_control.mjs`（复制自 `work/w5-r28-hud-gate/scripts/`，改 GUI/SNAP 路径与 app.js 哈希断言 2a1092c7）。结果 `order/results/r28-order-control.json`，日志 `order/logs/order-r34.log`：**11/11 PASS，ok=true，exit 0**（约 60 秒）。

内容：served app.js＝快照哈希；启动 frame=0、frameCount=9487、preset native；End 首次→9486 且尾帧提示打开；提示打开时 Space 不播放、Home 不动、点播放按钮被遮罩拦截（模态）；Esc 关闭；Home→0；Space 以 1× 播放并可暂停（eff≈1）；真实鼠标点播放/暂停；再次 End→9486 提示重开。

## 8. 未重测 / 未覆盖事项

1. **9487 锚点全量游览未重测**：`work/r29/tour/scripts/w5_full_tour_r29.mjs` 硬编码了旧验收目标哈希（`e7daf94b…`、旧 `server.mjs`/`data/timeline.json` 哈希），且上次单段全量耗 60 分 20 秒（`work/r29/tour/results/journal/segments.jsonl`：20:31:39Z→21:31:59Z），超本轮约 30 分钟预算，且需要重构脚本常量。故只做了关键帧可达性（规则检查含 `seekFrame(9486/9485)` 与 9487 递增时间表）、顺序控制、C3 全交互。**建议后续单独排期用适配后的 tour 脚本重测。**
2. 听感（真实扬声器、耳机）未测：只验证了 Web Audio 图节点状态与 FLAC 解码（medias 200、8980733 字节、48000 Hz 2 声道），无头环境 AudioContext 实时钟不前进，见 R33 合并报告 §5。
3. 真实浏览器 GPU 帧时未测：仅沿用 R33 合并报告的观察（colorlight 使每帧投影中位耗时约 40.9→76.4 ms，无头软件 Canvas）。
4. 18 帧 SSIM 的绝对门槛（0.98/0.95）仍未过，这是既有结构差距，不是本轮新回归；未做进一步渲染修正（超出本轮验收范围）。
5. stats 未测探针与旧 code review；未重跑 R31→R33 其他专项（cliffs/fog/sprites/options 等，均未并入默认）。

## 9. 推荐

**保持新默认，不回滚任何开关。** 依据：
- 规则、C3（107/107）、ORDER（11/11）全通过，真实回归为零。
- 冒烟 1 FAIL 与行为 13 FAIL 均可归因为旧测试脚本与旧音乐预览 API 不一致（有逐项状态证据），非默认产品回归。
- 18 帧世界/整屏 SSIM 全部上升；`?colorlight=0`、`?hudfix=0`、`?gamemusic=0`、`setMusicEnabled(false)` 回退开关均已实测有效。
- 统计页 5/5 达到 0.98，9/9 关键区 ≥0.95（与合并门一致）。

需要向 Lead 说明的遗留：全量 9487 锚点游览未在本轮重测；画面绝对值仍远低于验收门槛；听感与真机帧时未测。

## 10. 文件索引

- 结果：`results/{smoke-r34,rules-r34,stats-r34,spot,spotcolorlight0,spothudfix0,probe-step-r34,music-switch}.json`
- C3：`c3/results/report.json`、`c3/shots/`（20 张）
- 世界 18 帧：`world-hud/results/{r34-capture,r34-score}.json`、`world-hud/shots/{base,cand}/`、`world-hud/logs/{capture2,score}.log`
- 统计 SSIM：`ssim/stats/tab1..5/r34-stats-tab*.json`；tab5 对时间线参考：`ssim/stats-tab5-timeline-ref/`
- ORDER：`order/results/r28-order-control.json`、`order/logs/order-r34.log`
- 行为：`behavior/results/run29-hud-verify-cand.json`、`behavior/logs/run29-r34.log`、`behavior/shots/`
- 开关截图：`shots/spot*.png`
- 脚本：`scripts/`（r30_lib/smoke/rules、ref_capture、probe_step、probe_music_off、capture_stats_merge）、`world-hud/scripts/`、`order/scripts/`、`behavior/scripts/`、`c3/`
- 冻结快照：`snap/`（＝ public）
