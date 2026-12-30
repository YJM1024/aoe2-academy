# R46-a3-anchor：A3 终局统计页锚点资格补证报告

日期：2026-12-28。线：r46-a3-anchor。对象：A3「终局统计页整屏 SSIM ≥ 0.98（5 页）」。
被测对象：当前正式默认 `playback/game-ui/public/`（只读），app.js `c377afeeb2c9ea0b3c71c3d094d17d7232c7d6aaf29a8d8f798cdded14fe9f99`（419,757 B）。本轮未改任何 public 文件、未碰 `.git`、未写 PROJECT-STATUS 与账本。

## 1. 结论

**A3 锚点资格成立，5/5 页均为「有效同状态锚点且数值门槛通过」，可按 PASS 计分，ratio = 1.0。**

R45 裁定 NOT_RUN 0 时缺的三样，本轮全部补齐并实测：

1. **同录像同真实帧**：本轮在默认 c377afee 上不带来任何查询参数新起 headless Chrome，按 `默认首帧 → seekFrame(9486) → 终局提示（open=true, drawn=true, frame=9486）→ 点击「返回地图」→ 点击「统计」→ 依次点击 军事/经济/科技/社会 标签` 路径重拍五页。每一页记录到 `frame=9486`、`timeMs=773272`、`frameCount=9487`、终局统计打开且已加载、`time=00:12:53`、8 名玩家、当前标签 1..5；`selectedId=null`。参考补充材料记录同一录像 sha256 `e49d8033…`（捕获会话 summary 亦记同一哈希），并对终局统计帧钳制为 773,272 ms；候选侧数据来自同一捕获的 scene（sha256 `99129c30…`），末帧 `Frame.time = 773272`。
2. **R46 版逐格数值/星级对账**：直接读取 `verification/pixel-baseline/stats-score-audit.json` 与 `stats-tabs-audit.json` 的参考转录，与 R46 截图同一次运行中的 `api.getStatsState()` 逐格比对：得分页 40/40，军事/经济/科技/社会各 48/48，合计 232/232，零不符；星级、胜利者皇冠、最佳玩家、队伍列、8 个玩家姓名全部一致；**科技页研究百分比列现为 59/72/70/73/25/38/56/55，与参考 8 行一致**（R45 的 README/账本仍写作缺列，此为旧记录；本轮实测该列已存在）。
3. **anchor.eligible 判定**：本轮在 `results/pairs-r46-a3.json` 中对 5 对逐对声明 `anchor.eligible=true`（附判定依据），用官方 `verification/pixel-baseline/measure_ssim.py` 重测，5 对结果的 `anchor.eligible` 均为 true、`metric_pass.both_thresholds_met` 均为 true。

## 2. 逐页读数（官方 measure_ssim.py，sha256 653d2e1f…；与 R45 verdict 的对应页读数逐位相同）

| 页 | 参考图 | 整屏 SSIM | MAE_RGB | 关键区达标 | 锚点资格 | 数值门 |
|---|---|---|---|---|---|---|
| 得分 | 04-final-stats-score.png | 0.983648 | 1.531277 | 9/9（最低 world_timer 0.973294） | eligible | PASS |
| 军事 | 05-final-stats-military.png | 0.983301 | 1.548444 | 9/9（最低 world_timer 0.973294） | eligible | PASS |
| 经济 | 06-final-stats-economy.png | 0.981707 | 1.665973 | 9/9（最低 world_timer 0.973255） | eligible | PASS |
| 科技 | 07-final-stats-technology.png | 0.982355 | 1.621917 | 9/9（最低 world_timer 0.973109） | eligible | PASS |
| 社会 | 09-final-stats-timeline.png（文件名为 timeline，画面是社会页；08 与 07 字节相同） | 0.983715 | 1.514472 | 9/9（最低 world_timer 0.973273） | eligible | PASS |

均值 0.982945。阈值完整（0.983648/0.983301/0.981707/0.982355/0.983715）与 R45 `results/verdict-r45-stats.json` 的 `A3.pages.*.full_ssim` 逐位相同，原因是 R46 本轮新拍五图与 R45 `shots/r45-noquery-tab{1..5}.png` **逐字节相同**（5/5 sha256 一致），说明默认版本与渲染结果可复现。

## 3. 机器可读资格裁定

`results/verdict-r46-a3.json`（schema `aoe-r46-a3-verdict/1`）：

- `A3.all_pass=true`，`A3.n_meet_numeric=5`，`A3.ratio=1.0`；
- 每页 `A3.pages.N.anchor`：`{eligible:true, valid:true, status:"valid_same_state_anchor_metrics_pass", label_zh, reason, per_criterion:{viewport_1920x1080, simplified_chinese, no_prototype_addons, same_replay, same_real_frame, same_visible_state, cells, evidence_self_consistent, numeric_gate}}`；
- `checks` 全 true：`state_ok, all_pages_cells_ok, console_errors_empty, exceptions_empty, missing_glyphs_zero, shots_hash_self_consistent, public_untouched`；
- 逐页 `full_ssim / mae_rgb / numeric_gate_pass / key_hud_meet / key_hud_min / cells_matched / stars_match / markers_match / research_percent`。

逐格对账明细在 `results/verification-r46-a3.json`（`pages[1..5]`、`state_checks`、`provenance_chain`、`research_percent_column`），`ok=true, issues=[]`。对拍清单在 `results/pairs-r46-a3.json`（`anchor.eligible=true`，含 ref/cand 两侧 expected sha256，官方脚本拒绝哈希不符的输入）。SSIM 原始结果在 `results/ssim/ssim-results-r46-a3.json`，热图/三联图在 `results/ssim/heatmaps/`。

## 4. 每项判据如何被满足

| 判据（ANCHOR-A3.md / pixel-baseline） | 证据 |
|---|---|
| 1920×1080、简体中文、无原型附加物 | 五图均 1920×1080、`html lang="zh-CN"`、URL 无任何查询开关（`http://127.0.0.1:65367/`）；截图运行态探针显示五页 `#badge`、`#seekbar` 的 computed `display:none`，`#clock-state`、`#t-frame` 宽 0，`#stats-screen`（z=40）覆盖整个 1920×1080 视口且 `#stats-hotspots` 宽 1920——统计页打开时原型附加物不可见；首尾 80/100 px 条带与原图对照无附加文字 |
| 同录像、同真实帧 | 参考补充 index：录像 sha256 e49d8033…；capture-short/short-extra-fast.summary.json 同一录像 sha256 e49d8033…；game-ui/data/meta.json 的 scene 为 playback/scene/samples/short-extra-fast/scene.bin（sha256 99129c30…，实测一致），frames 9487、firstMs 124、lastMs 773272；每页 `state.frame=9486`、`state.timeMs=773272` |
| 终局统计 open、当前标签、8 玩家、values/时代/星级一致 | `api.getStatsState()`：五页 open=true、loaded=true、error=null、time=00:12:53、rows.length=8、`tab` 与触发点击的标签 1..5 一致；得分页 40 值/星级/皇冠/MVP/队伍/姓名一致；四内容页 48×4 值及星级一致；科技页研究% 8 值一致 |
| 证据链自洽：验证通过、consoleErrors 空、截图哈希与记录一致 | `capture-r46-a3.json`：`consoleErrors=[]`、`exceptions=[]`、`httpErrors=[]`、`networkFailed=[]`；`run_ok=true`、`public_unchanged=true`（public 顶层文件哈希前后逐个相同）；五张截图均存在、大小与记录一致且 sha256 等于记录；`verdict.inputs` 记录全部输入文件的 sha256；`cleanup.server.exitCode=0`、Chrome `exitCode=0, aliveAfterClose=false`、profile 已删 `tmp_empty=true` |
| 数值门槛与硬内容检查 | 整屏 SSIM 5/5 ≥ 0.98，9/9 关键区 ≥ 0.95；`UIFonts.missing` 五页均为空数组（0 缺字）；被 `UIFonts.draw` 实际绘制的文本集合包含每页全部数值/时间/表头/页脚/提示条文本（`painted_values_all_present=true`，missing 列表全为空）；参考转录无占位符 |

## 5. 口径与边界（未做 / 限制）

- 关键 HUD 九区划分面向对局 HUD，在统计页上只作参考读数；签收依据为整屏 SSIM 与内容检查。
- 时间表标签页（tab6）没有参考截图，不在 A3 五页内，本轮未拍未测。
- 参考图由原版游戏自动采集，终局统计帧由控制台进度钳制到 773,272 ms（精度约 ±1 s）；转录里的数值/时代/星级与候选逐格一致，是「同状态」的实质依据；像素门读数只说明接近程度，不替代逻辑一致性验收。
- 未测 `?statfit=1` 等非默认开关；未启动原版游戏或 Capture Age；只用了 headless Chrome。
- R45 账本 ANCHOR-A3.md / r45 REPORT 仍写「科技页研究%缺列／R45 未逐格对账」，为本轮之前的历史记录；本轮读数以本报告产物为准，由 Lead 决定是否回写指标与账本。
- 本轮新拍一次（抓 `overlayState` 的第三轮运行）；第一、二、三轮五图 sha256 完全相同，读数为同一值。

## 6. 复现

```
cd playback/game-ui/work/r46/a3-anchor
node scripts/capture_r46_a3.mjs        # 抢 work/r46/.chrome-lock；私有端口 0；headless=new；产物 results/capture-r46-a3.json、shots/
node scripts/reconcile_r46_a3.mjs      # 逐格对账 → results/verification-r46-a3.json
cd /Users/yangjunmin/dsh-workspaces/aoe
.venv-mac/bin/python verification/pixel-baseline/measure_ssim.py --pairs playback/game-ui/work/r46/a3-anchor/results/pairs-r46-a3.json --outdir playback/game-ui/work/r46/a3-anchor/results/ssim
node playback/game-ui/work/r46/a3-anchor/scripts/verdict_r46_a3.mjs   # 合并 → results/verdict-r46-a3.json
```

## 7. 产物清单

- `results/capture-r46-a3.json`（132,522 B）：完整捕获记录（状态链、每页 stats 全量 rows/detail、UIFonts 绘制文本、overlayState、错误、清理、public 前后哈希）。
- `results/verification-r46-a3.json`（10,794 B）：状态检查与逐格对账。
- `results/pairs-r46-a3.json`（5,593 B）：对拍清单（anchor.eligible=true、expected sha256）。
- `results/ssim/ssim-results-r46-a3.json`（101,532 B）+ `results/ssim/heatmaps/*.png`（5 对 heatmap/sheet）。
- `results/verdict-r46-a3.json`（14,184 B）：机器可读资格裁定（建议据此把 A3 从 NOT_RUN 0 改 PASS 9.0）。
- `shots/r46-a3-tab{1..5}-f9486-t773272-*-1920x1080.png`（五张新拍，与 R45 同名页字节相同）。
- `scripts/capture_r46_a3.mjs`、`scripts/reconcile_r46_a3.mjs`、`scripts/verdict_r46_a3.mjs`；`private-server-r46-a3.mjs`、`server/scene-reader.mjs`（私有只读服务器，仅服务 public 与既有数据，未改 public）。
- `crops/`（查看用放大裁图）、`logs/`（三轮捕获日志与私有服务器日志）。
