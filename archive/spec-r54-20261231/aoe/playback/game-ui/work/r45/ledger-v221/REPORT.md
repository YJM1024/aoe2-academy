# R45 指标账本 v2.21 报告

日期：2026-12-28。工作目录：`playback/game-ui/work/r45/ledger-v221/`。账本与脚本位于 `playback/engine-spec/metrics/`。
默认未变：`app.js` c377afee（419,757 B）；R45 只读取证，未改 `public/`，未触碰 `.git`，未启动 Chrome。

## 1. 结论

v2.21 在终版默认 c377afee 上登记 R45 三条证据线与音频离线重测：**严格加权证据指数 36.55/100（v2.20 为 24.05，+12.50）**。该指数是「已有多少经实测的证据」的加权和，不是完成度、不是通过率，本版仍不可签收。

- 硬门：8 PASS / 6 FAIL / 8 NOT_RUN（v2.20：5 / 1 / 16）。
- 叶：15 PASS / 6 FAIL / 12 NOT_RUN（v2.20：9 / 1 / 23）。
- 维度：画面 5.00/35；音频 6.50/25；状态与交互 9.26/10；性能 11.29/15；验收与覆盖 4.50/15。
- 权威检查：`verify_v221.py` 419 项独立一致性检查全部通过（0 失败），结果写入 `v221-consistency-audit.json`。
- 哈希清单：`verify-hashes.mjs` exit 0（evidence 159 条 + deliverables 3,475 条，0 坏 0 缺 0 未覆盖；清单未变），记录于 `v221-verify-hashes.log`。

## 2. 本轮变化（均基于 c377afee 实测）

| 叶 | v2.20 | v2.21 | 得分 | 依据 |
|---|---|---|---|---|
| E1a 9,487 帧顺序 seek | NOT_RUN | PASS | +4.0 | R45 tour：9,487/9,487 完成，dataOk 9487、failed 0、gaps 0、drawZero 0、drawDelta ≥ 1，9/9 checks 通过 |
| A4 统计提示条字形 | NOT_RUN | PASS | +2.0 | R45 stats：4/4 页 α ≥ 0.975 且 hint_all ≥ 0.95 |
| A5 统计页其余文本原版字形 | NOT_RUN | PASS | +3.0 | R45 stats：17 个旧 kind 全覆盖、配置 19 key、offKeys 空、UIFonts.draw 708 次 / 1,646 字形 / 0 缺字 |
| A1 世界静态 18 帧 SSIM | NOT_RUN | FAIL | 0 | R45 ab：world 均值 0.608427，0/18 ≥ 0.98 |
| A6 HUD 关键区 | NOT_RUN | FAIL | 0 | HUD 并集 0.430490，0/18；官方 9 区 × 18 帧 162 样本无一 ≥ 0.95 |
| A7 动态层 | NOT_RUN | FAIL | 0 | R27 口径 5 类 0 类 ≥ 0.95，像素确认四类等权均值 0.421338 |
| A3 终局统计 5 页 | NOT_RUN | NOT_RUN | 0 | 数值门 5/5（均值 0.982945）但锚点资格未证，见 §3 |
| B2 离线解码 | NOT_RUN | PASS | +1.5 | 324/324 WEM 解码非静音；WAV 与 public 及 2026-12-22 记录 324/324 一致；4 首 BGM sha 一致 |
| B3a 事件静态候选链 | NOT_RUN | PASS | +0.5 | 44/44 事件有候选、378 对、324 WEM、324/324 URL sha 一致 |
| B3b 事件真值（在场 ∧ 触发时刻） | NOT_RUN | FAIL | 0 | 在场 23/44（独占 21/44），触发时刻 0/44 |
| B5a 配乐波形 lag 对齐 | NOT_RUN | PASS | +1.5 | 4/4 首绝对滞后 ≤ 40 ms（最大 35.625），NCC 0.4527–0.6207 ≥ 0.30 |
| B5b 混音能量还原 | NOT_RUN | FAIL | 0 | 能量解释 28.91% < 50%，下降 1.48 dB < 3 dB |

未变：C1 FAIL 部分分 4.25926、C2 PASS 2.0、C3 PASS 3.0、D1–D5 PASS（11.286212）、B6 PASS 3.0（null sink 电子信号，非听感）、E6 PASS 0.5；B1/B4a/B4b/E2/E3/A2 仍 NOT_RUN 0。

## 3. A3 锚点资格裁定（摘要）

**维持 NOT_RUN 0，五页读数作参考。** 依据：verification/pixel-baseline.md 与 pairs.stats-*.json 要求有效锚点同时满足同录像、同真实帧、同可见状态、1920×1080 简体中文无附加物、逐格数值/星级与参考转录一致。R45 已证 1920×1080、五页 open/loaded、8 行、time 00:12:53、与 R34 五页逐字节同、错误为空、科技页研究%八值（59/72/70/73/25/38/56/55）已出现；但 verdict 自身标 anchor.eligible=false，且材料中没有 R45 五页的逐真实帧号/Frame.time 与逐格数值/星级对账（R29 的 40/40、48/48 只绑定旧截图）。按 v2.17 先例不计分。完整裁定见 `ANCHOR-A3.md`。若后续补齐资格，可按 5/5 重评 PASS 9.0，指数 36.545472 → 45.545472。

## 4. 边界与未完成项

- A1/A6/A7、B3b/B5b 为实测未达门槛（FAIL），如实记录，阈值未改、未回滚、无拟合。
- B2/B3a 是离线文件级证据；B5a 是参考录音与原版音乐文件的波形/模型测量；B6 是空接收端电子信号——均非听感、非事件触发实播。
- E1a 仅证顺序 seek 的装载/数据/绘制活性，不等于逐像素（E4）或自然连续播放（E1b）。
- 未测：E1b、E2、E3、E4、E5、D6、D7、B1、B4a、B4b、A2；B1/B4a/B4b 的阈值对象与默认实现不同层（需账本口径或功能补齐）。
- 听感未签章，全部硬门未全过，不可签收。

## 5. 文件

- `playback/engine-spec/metrics/apply_r45_overlay_v221.py`（以 v2.20 为不可变父账本生成 v2.21；权重/公式/33 叶/22 门/阈值未改）
- `playback/engine-spec/metrics/replica-metrics-v2.21.json`
- `playback/engine-spec/metrics/verify_v221.py`、`v221-consistency-audit.json`（419/419 通过）
- `playback/engine-spec/metrics/v221-verify-hashes.log`（exit 0；清单未变）
- `playback/game-ui/work/r45/ledger-v221/ANCHOR-A3.md`、本报告
- 数据源：`work/r45/stats/`、`work/r45/ab/`、`work/r45/tour/`、`work/r45/audio-b/`（均在 `sources` 登记并钉 sha256）
