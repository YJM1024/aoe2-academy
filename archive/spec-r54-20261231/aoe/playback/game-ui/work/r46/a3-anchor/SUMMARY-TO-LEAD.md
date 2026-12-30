# R46-a3-anchor 结论摘要（给 Lead）

## 结论

**A3 锚点资格成立，可把 A3 从 NOT_RUN 0 改为 PASS 9.0，ratio 1.0。** 五页（得分/军事/经济/科技/社会）在默认 c377afee（419,757 B）上重拍，全部满足：同录像、同真实帧、同终局统计状态；逐格数值/星级与参考转录一致；整屏 SSIM ≥ 0.98 且 9/9 关键区 ≥ 0.95；证据链自洽。

## 关键读数（官方 measure_ssim.py 653d2e1f…；R46 新拍）

| 页 | 整屏 SSIM | MAE_RGB | 最低关键区 | 逐格 | anchor.eligible |
|---|---|---|---|---|---|
| 得分 | 0.983648 | 1.531277 | world_timer 0.973294 | 40/40 + 星级/皇冠/MVP/队伍/姓名一致 | true |
| 军事 | 0.983301 | 1.548444 | world_timer 0.973294 | 48/48 + 星级一致 | true |
| 经济 | 0.981707 | 1.665973 | world_timer 0.973255 | 48/48 + 星级一致 | true |
| 科技 | 0.982355 | 1.621917 | world_timer 0.973109 | 48/48 + 星级一致；研究% 8 行 59/72/70/73/25/38/56/55 与参考一致（旧「缺列」记录已过时） | true |
| 社会 | 0.983715 | 1.514472 | world_timer 0.973273 | 48/48 + 星级一致 | true |

合计 232/232 格一致，均值 0.982945。五图 sha256 与 R45 五图逐字节相同（5e2c3f1d…/4b530935…/0f4bc16c…/e97d3d0f…/203341e3…），但本轮是在默认 c377afee 上从无参数首页、seekFrame(9486)、终局提示、返回地图、点统计、逐标签真实点击重新走完并记录状态。

## 补齐 R45 缺的三样

1. **同录像同真实帧**：每页捕获记录 `frame=9486, timeMs=773272, frameCount=9487`，统计页 open/loaded、time=00:12:53、8 玩家、当前标签 1..5、`selectedId=null`。参考补充 index 与 capture-short summary 记同一录像 sha256 `e49d8033…`；game-ui 数据 scene `99129c30…`（实测一致）；参考终局统计帧钳制 773,272 ms。
2. **逐格对账**：直接对 `verification/pixel-baseline/stats-score-audit.json` + `stats-tabs-audit.json` 的参考转录，逐行逐列比对同次运行的 `api.getStatsState()`（值 232/232、星级/标记/队伍/姓名一致；科技页研究% 列存在且 8/8）。
3. **anchor.eligible 判定**：`results/pairs-r46-a3.json` 已逐对声明 eligible=true 并附依据；官方脚本输出 `anchor.eligible=true` 且 `metric_pass.both_thresholds_met=true` 5/5。

## 证据文件（相对 work/r46/a3-anchor/）

- `results/verdict-r46-a3.json`：建议直接采用。`A3.all_pass=true, n_meet_numeric=5, ratio=1.0`，每页 `anchor.eligible/valid/status="valid_same_state_anchor_metrics_pass"` + `per_criterion`；`checks` 全 true；`inputs` 记录各文件 sha256。
- `results/verification-r46-a3.json`：状态检查与逐格对账（`ok=true, issues=[]`）。
- `results/capture-r46-a3.json`：捕获全量（状态链、rows/detail、UIFonts 绘制文本 0 缺字、overlayState：统计页打开时 badge/seekbar display:none、clock-state/t-frame 宽 0、stats-screen z=40 全屏；consoleErrors/exceptions/httpErrors/networkFailed 全空；public 前后哈希不变；Chrome 与服务器正常退出、临时 profile 150,683,789 B 已删、tmp 空）。
- `results/ssim/ssim-results-r46-a3.json` + `heatmaps/`（5 对 heatmap/sheet）。
- `results/pairs-r46-a3.json`（对拍清单）；`shots/`（5 张新图）；`REPORT.md`、`CLEANUP-LOG.md`；`scripts/`（3 个脚本）、`logs/`、`crops/`。

## 建议动作（由 Lead/账本线执行）

- 采纳 `results/verdict-r46-a3.json` 与 `results/ssim/ssim-results-r46-a3.json` 作为 A3 锚点签收依据，把 A3 计为 PASS（9.0）、5/5、ratio 1.0；五页 anchor.eligible=true。
- 回写/注明 R45 账本两处历史表述已过时：科技页研究%列现存在且 8/8；R46 已完成逐格对账。

## 边界（未做）

- tab6 时间表无参考图，未纳入；关键 HUD 九区读数只作参考；未测 `?statfit=1` 等非默认开关；仅 headless Chrome，未启动原版游戏/Capture Age；只读 public（前后哈希不变），未碰 .git，未写 PROJECT-STATUS 与账本。
