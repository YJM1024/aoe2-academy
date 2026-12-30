# R45-STATS：终版默认 c377afee 上统计页 5 页重拍与 A3/A4/A5 重算

日期：2026-12-28（Asia/Shanghai）。工作目录：`playback/game-ui/work/r45/stats/`。
被测对象：`playback/game-ui/public/` 的只读快照 `snapshot/`（20 个静态文件，`app.js` sha256 `c377afee…` 419,757 B；`index.html` `68584084…`；`app.css` `868f40f1…`；`colorcompose.js` `3f190494…`；`colorlight.js` `8a22c920…`；`ui-fonts.js` `10f6f4ed…`）。抓图前与收尾时两次核对：快照 20 个文件与 `public/` 当前字节逐一相同（`results/capture-both.json` 的 `snapshot_disk` 与收尾复核）；未改 `public/`，未拟合任何参数，未触碰 `.git`，未启动原版游戏或 Capture Age。

## 1. 结论（v2.21 可计入的读数与边界）

| 叶 | v2.20 状态 | R45 实测 | 关键读数 | 备注 |
|---|---|---|---|---|
| A3 终局统计页整屏 SSIM ≥ 0.98（5 页） | NOT_RUN 0 | **数值 5/5 达线**；ratio 1.0 | 0.983648 / 0.983301 / 0.981707 / 0.982355 / 0.983715（均值 0.982945）；MAE_RGB 1.53/1.55/1.67/1.62/1.51 | 官方口径量到 `anchor.eligible=false`（单对模式，调用方未给锚点资格），是否可计分由 lead 按锚点规则裁定 |
| A4 提示条字形 α≥0.975 且 hint_all≥0.95（4 页） | NOT_RUN 0 | **4/4 PASS**；ratio 1.0 | α 0.978426 / 0.980782 / 0.980535 / 0.981605；hint_all 0.953245 / 0.955241 / 0.954147 / 0.954841 | 沿用 R25 同一公式，见 §4 |
| A5 统计页其余文本原版字形 | NOT_RUN 0 | **配置 19/19、运行态 0 缺字、17 个旧 kind 全部回到默认绘制路径** | UIFonts.draw 5 页共 708 次调用、1,646 个字形；缺字 0；`?statfit` 默认关 | 叶子字面写「17 个 kind」；R45 配置为 19 个 key（新增 `tltext`/`tlworld`，只用于无参考图的时间线页），见 §5 |

- A3 数值门槛：官方 measure_ssim.py（BT.709 luma，11×11 Gauss σ=1.5），每页整屏 ≥0.98 且官方 9 个关键 HUD 区域逐区 ≥0.95（5 页均 9/9，最低均为 world_timer 0.9733）。五页参考：04-final-stats-score / 05-military / 06-economy / 07-technology / 09-timeline（tab5 对齐 09）。**注意**：官方 9 个关键区是常规对局 HUD 区域划分，统计页是全屏面板，这 9 区读数只作参考，统计页的主要读取值仍是整屏 SSIM。
- 若 lead 裁定 A3（9）/A4（2）/A5（3）均可计入：v2.20 严格指数 24.045472 → **38.045472**（+14.0）。若 A3 因 anchor.eligible=false 仍计 NOT_RUN：+5 → 29.045472。A4 的 α/hint_all 是「统计页专项口径」，不是官方锚点体系的一部分，按 v2.20 该叶定义可直接计入（其旧读数 R25 曾判 PASS）。
- 与 R29（e7daf94b，STATFIT 关）及 R34 的对比：R45 五页截图与 R34 合并版 `work/r34/verify/shots/stats-merge-tab{1..5}.png` **逐字节相同**（5/5 sha 相同），因此整屏/逐区 SSIM 与 R34 读数完全一致；与 R29 `fresh-r27-stats1-tab{1..5}.png` 相比每页约 3.9% 像素有差异，均值通道差 0.87 级，差异聚集于标题区（y 64–176）、页脚按钮文字带（y 896–944）与「得分」标签（x 352–416, y 32–64）——对应 R33 恢复的标题装饰/文字、页脚文字上移 0.5px、得分标签复位，以及提示条底条（hint_all 从 R29 的 0.9469–0.9490 回升到 0.9532–0.9552，α 不变）。`results/diff-vs-r29.json`。
- `noquery` 模式（不带 `?stats=1`，从回放完赛画面点开统计页）与 `stats1` 模式 5 页截图 **逐字节相同**（5/5 sha），说明默认打开路径与显式查询参数路径一致；`?statfit=1` 未测（不在本轮范围）。
- 带古典文明（古典时代风格，CivPersian/Greek/Macedonian/Thracian/Puru 等）的录像：本机 `replay/`、`replay2/` 只有 .aoe2record 文件，数据目录里 8 名玩家文明是 25/7/29/4/13/21/51/24（无古典文明），也没有对应参考图或派生对局数据可读。**本轮无法补拍古典文明统计页**，已记为未做；这与 Lead 计划中的「若可得」条件一致。

## 2. 抓图（读只读快照，不改 public）

- 脚本 `scripts/capture_promoted.mjs`（自 R29 同脚本适配路径与输出名；私有服务器 `private-server-r45-stats.mjs` 只改三个路径常量，`results/server-adaptation.md` 有 diff 说明）。headless Chrome（headless=new、fresh profile 于 `tmp/`、1920×1080 dpr1），每次运行完 `exitCode 0`、`aliveAfterClose false`，profile 已删。
- `results/capture-both.json`：snapshot 20 文件全部 equals_public_at_start=true；`stats1`（`/?stats=1`）5 页逐页点标签抓图 + tab6 空态；`noquery`（`/`）在完赛画面（frame 9486）点开统计页并在 5 页间切换抓图。两次运行 consoleErrors / exceptions / httpErrors / networkFailed 全空。
- 五页状态：每页 `open:true, loaded:true, rows:8, time:"00:12:53"`，detail[2..5] 存在且各 8 行；`drawMs` 16–28.8 ms（tab1 19.2 / tab2 18 / tab3 22 / tab4 28.8 / tab5 16）。
- 截图：`shots/r45-stats1-tab{1..5}.png`、`shots/r45-noquery-tab{1..5}.png`、`shots/r45-stats1-tab6.png`（无参考图，只记存在）。tab6 时间线为空的依据是 SPEC 第 7 节 no-data 状态，本轮未动。

## 3. A3 明细

结果 JSON：`results/ssim/r45-stats1-tab{1..5}.json`；热图与三联图：`results/ssim/heatmaps/`。官方 `verification/pixel-baseline/measure_ssim.py`（sha 653d2e1f…），逐页单次运行（`logs/ssim-tab*.log`）。

| 页 | 整屏 SSIM | MAE_RGB | 关键区最低 | 数值门槛 |
|---|---|---|---|---|
| 1 得分 | 0.983648 | 1.531 | world_timer 0.973294（9/9） | 是 |
| 2 军事 | 0.983301 | 1.548 | world_timer 0.973294（9/9） | 是 |
| 3 经济 | 0.981707 | 1.666 | world_timer 0.973255（9/9） | 是 |
| 4 科技 | 0.982355 | 1.622 | world_timer 0.973109（9/9） | 是 |
| 5 时间线 | 0.983715 | 1.514 | world_timer 0.973273（9/9） | 是 |

- 第 4 页对齐 `07-final-stats-technology.png`（参考 07 与 08 同图 sha `b0f93117…`，R34 已确认）；第 5 页对齐 `09-final-stats-timeline.png`（R34 确认 0.983715 而非与 08 的 0.955328）。
- `anchor` 字段为单对模式的默认 `eligible=false / unassessed_metric_only`：数值门槛全过，但「是否有效验收锚点」需 lead 按 verification/pixel-baseline/README.md 的状态检查（1920×1080、简中、可见数值/年龄/日志/选中一致、无占位等）裁定；本报告只负责读数与可复现证据。
- 诊断（非门槛）：world_center 0.9716–0.9777，bottom_gap 0.9836–0.9851；整屏 SSIM<0.90 像素比例 3.1–3.7%，<0.50 比例 0.40–0.46%。

## 4. A4 提示条 α / hint_all（沿用 R25 公式）

脚本 `scripts/verify_a4_hint_alpha.py`，输出 `results/r45-hint-alpha-recheck.json`。参考与阈值同 R25/R29：α SSIM ≥0.975、hint_all（官方 measure_ssim luma 窗 x1420 y1039 w500 h41）≥0.95。

| 页 | 参考 | α SSIM | hint_all | 墨量比 | 通过 |
|---|---|---|---|---|---|
| 2 | 05-final-stats-military.png | 0.978426 | 0.953245 | 1.028 | 是 |
| 3 | 06-final-stats-economy.png | 0.980782 | 0.955241 | 1.026 | 是 |
| 4 | 07-final-stats-technology.png | 0.980535 | 0.954147 | 1.022 | 是 |
| 5 | 09-final-stats-timeline.png | 0.981605 | 0.954841 | 1.018 | 是 |

- 与 R29 相比：α 四位小数完全相同（四页），hint_all 各 +0.0062 左右，**唯一来源是 R33 把提示条底条几何改为参考实测的分数矩形**（R33 stats REPORT §3 第 3 条，依据四张参考图的 alpha 实测）。hint 文字仍由 UIFonts.draw 绘制（`drawStatsDetail` 与 `drawStatsTimeline` 的 `UIF.draw(ctx, ST_DETAIL_HINT[tab], 1423.7, 1066.0, {size:30, …})`），不是字形回归。
- 与 R33 读数对照：R33 的 hint_all 0.953245/0.955241/0.954147/0.954841 与本轮一致（α 也是），R45 只是在新默认上重拍复算。

## 5. A5：文本 kind 与运行态 UIFonts

- 静态：`results/stuif-kinds.json`（`scripts/static_stuif_kinds_r45.py`）：`STUIF_KIND` 共 19 个 key：`title, hdrD3, hdrD4, footer, val, valD2, valD3, valD4, valD5, timeLabel, hdrD2, hdrD5, hdr, timeDigits, legend, tabs, name, tltext, tlworld`；`offKeys` 为空。与 R29 的 17 个 key 相比多了 `tltext`、`tlworld`（R31 时间线页三个标签，sizeMul 28/26、25/26），配置带均为原版 UIFonts **标定增益/位移**参数（如 `val*`: gain 1.22 gamma 0.9；`legend`: gain 1.15 gamma 0.45 等）。`stText` 共 54 处调用、24 处带 kind 标签。
- 运行态：`results/kinds-probe.json`（`scripts/probe_kinds_r45.mjs`，仅包裹 `UIFonts.draw` 记调用与缺字）：5 页 drawCalls 108/123/124/124/121，不同文本 97/95/105/103/84，缺字 **全为 0**，`UIFonts.stats()`：loaded true、6 页图集全解码、draws 708、glyphs 1,646；`stuifErr=null`，consoleErrors/exceptions/httpErrors 全空。
- 与 R29 运行态逐页对比：每页 UIFonts.draw 调用恰好多 1 次、文本集合恰好多一个「统计」（5/5 页）；其余文本完全相同。即 R29 默认下缺失的 `title` kind（当时被 `if (STATFIT)` 包住）在 R45 默认已回到绘制路径（`app.js:4309` 无条件 `stText(ctx,'统计',…,k:'title')`），R33 同时恢复了标题装饰件 `BackgroundDecorationTitle` 与标题文字，依据为 `screenachievements.json` 原件。
- 归属到 kind 的边界与 R29 相同：探针只按 `UIFonts.draw` 汇总，不是 per-kind 计数器；各 kind 归属由静态调用点（`grep` 见 §5 的 19 个 key 都在绘制路径上）与运行态文本集合推断。`stText` 的兜底路径在 `stUiFontsActive=true` 且 UIFonts 已加载时才走原版字形；缺字 0、加载成功，故本轮 5 页 6 个文本层（标题/时间/标签/表头/数值/图例/名称/提示条/页脚）实际全部经 `stTextUif`/`UIF.draw`，无回退到预烘焙位图。页脚按钮标签 `footer`（k）与提示条 `UIF.draw` 也都在内。
- `?statfit=1` 未测。tab6（时间线）无参考图，只确认 `tltext`/`tlworld` 在配置中且运行态无缺字；它不计入 A5 的 17 个旧 kind。

## 6. 改哪条规则 / 是否建议默认

本轮**零代码改动**：只读重拍与重算，无候选、无开关、无默认切换、无性能/内存影响（`public/` 四文件收尾 sha 仍 c377afee/68584084/868f40f1/3f190494/8a22c920）。对应账面规则：A3/A4/A5 三叶的来源与计分由 lead 更新 v2.21 指标文件；若采纳，A3→5/5 数值 PASS（待锚点资格裁定），A4→4/4 PASS，A5→17/17（含新增 2 个时间线 kind 共 19/19 配置、运行态 0 缺字）。

## 7. 未做与限制

- 未测 `?statfit=1`；未拍 tab6 参考（无参考图）；未补古典文明录像统计页（本机无该类数据）。
- 未做逐 kind 像素签收（A5 口径本身也不要求）；未做动画/中间状态统计页，只有帧 9486 的静态终局态。
- 统计页 9 个关键区读数仅作参考（该区域划分面向对局 HUD）；签收仍以整屏 SSIM 与提示条专项两项为主。
- 与 R34 五页逐字节相同，说明本轮默认（R44 c377afee）相对 R33 合并版统计页没有视觉回归；R30–R44 间若改过统计页以外内容不影响这些截图。

## 8. 复现

```
cd playback/game-ui/work/r45/stats
node scripts/capture_promoted.mjs both          # 需共享 Chrome 锁；私有端口 0；产物 results/capture-both.json + shots/
.venv-mac/bin/python ../../../../../.venv-mac/bin/python scripts/verify_a4_hint_alpha.py  # 实际用仓库 .venv-mac
.venv-mac/bin/python scripts/diff_vs_r29.py
node scripts/probe_kinds_r45.mjs                # 另起 headless，产物 results/kinds-probe.json
python3 scripts/static_stuif_kinds_r45.py
# 逐页官方 SSIM（R29 同命令，路径改为 r45）：
python verification/pixel-baseline/measure_ssim.py --ref <参考> --cand shots/r45-stats1-tabN.png …
```
（具体命令行见 `logs/` 与各脚本头部注释；`results/verdict-r45-stats.json` 为本报告机器可读版。）
