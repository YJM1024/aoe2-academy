# A3 锚点资格裁定记录（R45 / v2.21）

日期：2026-12-28。裁定线：r45-ledger-v221。对象：A3「终局统计页整屏 SSIM ≥ 0.98（5 页）」。
默认：app.js c377afee（419,757 B，v2.20 起的终版默认；R45 只读取证，未改 public）。
裁定依据：仅现有材料（verification/pixel-baseline.md、pairs.stats-score.json、pairs.stats-tabs.json、stats-tabs-audit.json、stats-score-audit.json、work/r45/stats/results/*）。未改代码、未补拍、未拟合。

## 结论

**A3 维持 NOT_RUN 0（不计分）。** 五页整屏 SSIM 数值门实测 5/5 达线，但「有效锚点」判据中的同录像、同真实帧与 R45 版逐格数值/星级对账在现有材料中未取得证明，按 v2.17 先例不计分，读数写入 measured/boundary 作参考。

## 现行判据（摘自 verification/pixel-baseline.md 与 pairs.stats-*.json）

一个候选对 `anchor.eligible=true` 需同时满足（硬性状态门）：

1. 1920×1080、简体中文、无原型附加物（水印、时钟副行、帧/倍速定位器、调试标签）；
2. 同录像、同真实帧（frame 与 Frame.time）、同可见状态（终局统计 open、当前标签、8 名玩家、可见数值/时代/日志/选中状态与参考一致）；
3. 逐格数值/星级/标记与参考转录逐项一致（R29 期：得分页 40/40、军事/经济/社会各 48/48 与源数据一致，科技页研究% 缺列即 eligible=false）；
4. 证据链自洽：验证记录通过、consoleErrors 为空、截图哈希与记录一致；
5. 数值门槛与硬内容检查同时成立（无占位、无样例回退、无缺图、无错字）。

`measure_ssim.py` 单对模式固定返回 `anchor.eligible=false`（调用方未提供资格），仅是工具缺省，既不证明合格也不证明不合格，须另行核验。

## R45 现有材料能证明什么

- 尺寸与环境：`capture-both.json` 记录 1920×1080、dpr 1，`ok=true`；快照 20 个文件与 public 当前字节逐一相同。
- 状态：五页 `capture-both.json` 的 `runs.stats1.tabs` 记录 open=true、loaded=true、rows=8、time=00:12:53；noquery 与 stats1 两路逐字节相同，errors 全空。
- 数值门：`verdict-r45-stats.json` A3 五页 full_ssim 0.983648 / 0.983301 / 0.981707 / 0.982355 / 0.983715（均值 0.982945），每页 9/9 关键 HUD 区 ≥ 0.95（最低 world_timer 0.973294；该 9 区是常规 HUD 划分，对统计页仅作参考）。五页均 metric_pass=true。
- 可比性：R45 五张截图与 R34 合并版五页逐字节相同（5/5 sha 相同）；与 R29 的差异只在标题区、页脚文字带、得分标签与提示条底条。
- 内容抽查：`kinds-probe.json` 第 4 页（科技）文本含「研究」与 59/72/70/73/25/38/56/55，八行研究百分比与 R29 期参考转录一致（R29 该列为「—」）；第 4 页对齐参考 07-technology，第 5 页对齐 09-timeline，第 1–3 页对齐 04/05/06。
- A4（提示条 α 字形 4/4）与 A5（17 个旧 kind 字形齐全）另有独立口径，本轮已单独计分。

## 仍缺什么（未证）

1. **同录像 / 同真实帧证据缺**：R45 的 verdict 未给出五张截图对应的真实帧号与 Frame.time，也未把参考图与 R45 截图声明为同一录像同一帧的同一状态；现有「与 R34/R29 逐字节相同」只能继承旧截图与旧锚点（R29 t87 只在旧默认 4818bdd9 上取得同帧资格），不能直接作为 R45 新快照的独立资格证明。
2. **R45 版逐格数值/星级对账缺**：R29 期的 40/40、48/48 与星级核对只绑定旧截图；R45 没有重做到参考转录的逐格核对（只有科技页研究%八值的抽样，其余四页数值/星级未逐格对账）。
3. **`anchor.eligible=false / unassessed_metric_only`**：verdict 自身未签收锚点资格。

因此按 lead 指示与 v2.17 先例：**A3 维持 NOT_RUN 0**，五页数值读数保留在 measured/boundary 作参考。若后续补齐上述证据，可按 5/5 数值门槛重评 PASS 9.0（指数 36.545472 → 45.545472）。本裁定不改阈值、不补拍、不猜测资格。
