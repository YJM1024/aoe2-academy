# R33 第三波 · 统计页线（r33-stats）REPORT

写入范围：仅 `playback/game-ui/work/r33/stats/`。未改 `playback/game-ui/public/`（合并由 lead 负责）；未启动原版游戏；未删除工作区文件；未提交 git。

## 1. 结论

1. 统计页五个页签（得分 / 军事 / 经济 / 科技 / 时间线）的整屏与逐区像素相似度在本轮全部达到目标：五页整屏 SSIM 分别为 0.983648 / 0.983301 / 0.981707 / 0.982355 / 0.983715，均 ≥ 0.98；官方 9 个关键 HUD 区域 9/9 ≥ 0.95（最低 world_timer 0.973）；自建 14 区细分中全部 ≥ 0.95。改前基线五页为 0.963159 / 0.962831 / 0.961236 / 0.961886 / 0.963247，其中页脚带 0.9493 低于 0.95。
2. 本轮改动共四处，均在 `snap/app.js`，都有原版界面定义或参考画面测量作依据：
   - 标题栏装饰件 `BackgroundDecorationTitle` 与标题文字「统计」不再受 `STATFIT` 限制，默认即绘制。依据：`screenachievements.json` 的 `/Background/TileDecorationAnchor/TitleDecoration` 与 `/Title` 部件（设计 1500×200 居中于 1920,150 → 屏幕 750×100；文字 IDS_ACHIEVEMENTS、PointSize 60、rgb(57,28,27)）。原来只在 `?statfit=1` 时出现，属于实验开关遮住了正式内容。
   - 提示条（页签 2–5 的鼠标悬停说明条）背景的几何与半透明覆盖重算：旧版是 1420/1040/500×40 的 0.857 黑 + 顶部 1 行 0.79；参考画面实测第 1039 行与第 1079 行只有约 0.3 的覆盖、内部为完整 6/7，用分数坐标矩形 `fillRect(1420.1, 1039.68, 500, 39.64)` 一次完成。依据为参考 05/06/07/09 四张提示条的 alpha 实测（顶行 0.30、底行 0.26–0.30、内部 0.857）。
   - 页签标签「得分」（第 1 页）此前两字挤压重叠且整体偏左：按其余五个标签同一规则（cx=页签几何中心、sx 1.25、sy 1.06、cy 44.75、无逐字偏移）重设为 `{ cx: 387.5, cy: 44.75, bucket: 20, sx: 1.25, sy: 1.06, adj: [0, 0] }`。
   - 页脚四个按钮的文字此前比参考整体低 1 像素：`STUIF_KIND.footer` 从 `{}` 改为 `{ dy: -0.5 }`。依据是参考 04 四按钮文字墨迹框上沿 919、下沿 933，改前候选为 920–934。
3. 实验记录在 `logs/`：hint 阶段（hint_all 0.953245/0.955241/0.954147/0.954841，alpha 0.9784/0.9808/0.9805/0.9816 全 PASS）、页脚 R1（dy -0.5 + gain 1.3，整屏 0.983643，footer_band 0.9691，墨量偏亮）、最终 R2（仅 dy -0.5，footer_band 0.9692）。R1 的 gain 调整未采用，因参考文字最亮 G 通道与候选同为 206，增益只会造成过亮。
4. 交付物就是 `snap/` 的四份静态文件（其中仅 `app.js` 与 `public/` 不同）加 `diff/app.js.diff`、`sha256/`、本报告。合并方式：把 `snap/app.js` 覆盖到 `playback/game-ui/public/app.js`（其余三份与 public 逐字节一致，无需动）。

## 2. 指标（官方工具 verification/pixel-baseline/measure_ssim.py）

| 页签 | 参考 | 基线整屏 | 最终整屏 | 最终 MAE | 最低关键区 | 通过 |
|---|---|---|---|---|---|---|
| 1 得分 | 04-final-stats-score.png | 0.963159 | 0.983648 | 1.531 | 9/9，min world_timer 0.973294 | 是 |
| 2 军事 | 05-final-stats-military.png | 0.962831 | 0.983301 | 1.548 | 9/9，min world_timer 0.973294 | 是 |
| 3 经济 | 06-final-stats-economy.png | 0.961236 | 0.981707 | 1.666 | 9/9，min world_timer 0.973255 | 是 |
| 4 科技 | 07-final-stats-technology.png | 0.961886 | 0.982355 | 1.622 | 9/9，min world_timer 0.973109 | 是 |
| 5 时间线 | 09-final-stats-timeline.png | 0.963247 | 0.983715 | 1.514 | 9/9，min world_timer 0.973273 | 是 |

- 结果 JSON：`results/ssim-footer-R2/footer-R2-tab{1..5}.json`。`metric_pass.both_thresholds_met=true`；注意 anchor.eligible=false（无真实帧锚点），仅数值门槛结果。
- A4 提示条专项：`results/r33-hint-alpha-recheck.json`，alpha_ssim 0.9784/0.9808/0.9805/0.9816（线 0.975）、hint_all_official 0.953245/0.955241/0.954147/0.954841（线 0.95），all_pass=true；`scripts/verify_a4_hint_alpha_r33.py` 已改备注为 R33 快照哈希 99df0376，可重跑。
- 自建 14 区细分：`results/regions-footer-R2.json`。五页全部区域 ≥ 0.95。第 1 页主要分区：table_rows 0.9717、tabs_row 0.9706、footer_band 0.9692、time_text 0.9567、table_header 0.9877、title_block 0.9872、legend_row 0.9873、below_table 0.9948、page_margin_l 0.9915、page_margin_r 0.9922、top_margin 0.9670、bottom_margin 0.9909。
- 重拍记录：`results/capture-stats1.json`，headless Chrome，1920×1080，五页截图，consoleErrors=[]、exceptions=[]、httpErrors=[]、networkFailed=[]，ok=true。

## 3. 改动明细（diff 见 diff/app.js.diff，58 行）

基线：`snap/app.js.r33-base.bak`（sha256 7738a650…，与 `playback/game-ui/public/app.js` 相同）。
最终：`snap/app.js`（sha256 99df0376fe17fbd304463e8dbe9777047fe2355e7a2d10a1a15f0875a22274e9）。

1. `ST_TAB_LABEL[0]`：`{cx:379.25, cy:42.5, sx:1.1, sy:0.97, adj:[1,-5]}` → `{cx:387.5, cy:44.75, sx:1.25, sy:1.06, adj:[0,0]}`。
2. `STUIF_KIND.footer`：`{}` → `{ dy: -0.5 }`。
3. `drawStatsDetail` 与 `drawStatsTimeline` 的提示条底：两条 `fillRect` → 一条分数矩形 `fillRect(1420.1, 1039.68, 500, 39.64)`，颜色仍 `rgba(0,0,0,0.857)`。
4. `drawStatsScore` 两处 `if (STATFIT)` 去掉（标题装饰件 drawImage、标题文字 stText），并加 R33 注释说明依据。

## 4. 未做 / 遗留

- 无参考画面的第 6 页（时间线世界视图）仍不做像素验收；其提示条底与第 5 页共用改后代码。
- 部分文字（如时间标签、表头/行值）仍有 0.95–0.97 的小差距，来源为原版 MSDF 与位图字形的边缘抗锯齿差异，本轮未再调参；若后续需要更高，应按原版字体度量单独开线。
- 统计页与主界面其他组件共享 `STATFIT`；本轮只在统计页内放开标题两处，不影响其它页面。
- snap 目录中保留的备份文件（`app.js.r33-base.bak`、`app.js.r33-hintbar.bak`、`app.js.r33-prelabel.bak` 等）仅作取证用，合并时不要拷入 public。
