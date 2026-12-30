# R45-STATS 交办摘要（给 Lead）

**结论**：在 R44 终版默认 app.js c377afee（419,757 B，STATFIT 默认关）上用只读快照重拍统计页 5 页并复算，v2.20 中 A3、A4、A5 三个 NOT_RUN 叶均可转实测：A3 数值 5/5 达线、A4 4/4 PASS、A5 17/17（现 19 个 kind 配置、运行态 0 缺字、R29 缺的 title 已回绘制路径）。若三叶均计分：严格指数 24.045472 → **38.045472**（+14；A3 9 + A4 2 + A5 3）；若 A3 因 anchor.eligible=false 不可计，则 +5 → **29.045472**。没有改代码、没有拟合、没有推荐新默认。

- **A3**（权重 9）：逐页整屏 SSIM 0.983648 / 0.983301 / 0.981707 / 0.982355 / 0.983715（均值 0.982945），参考 04/05/06/07/09；官方 9 个关键 HUD 区 5 页均 9/9 ≥0.95（最低 world_timer 0.973）。ratio 1.0。**需 lead 裁定锚点资格**：官方 measure_ssim.py 单对模式默认 anchor.eligible=false（unassessed_metric_only），本轮只出读数；状态检查材料（1920×1080、简中、8 行玩家/数值、时间 00:12:53、无占位、无 console/http 异常）都在 `results/capture-both.json` 与 `results/ssim/*.json`。注意这 9 个关键区是面向对局 HUD 的划分，统计页是全屏面板，主要口径仍是整屏 SSIM。
- **A4**（权重 2）：α 0.978426 / 0.980782 / 0.980535 / 0.981605，hint_all 0.953245 / 0.955241 / 0.954147 / 0.954841，4/4 pass_both=true（R29 为 0/4，差在 hint_all 0.9469–0.9490）。回升来源是 R33 提示条底条几何改动（参考图 alpha 实测），非字形变化。
- **A5**（权重 3）：STUIF_KIND 19 个 key（R29 的 17 个 + 时间线页 tltext/tlworld），offKeys 空；运行态 5 页 UIFonts.draw 708 次、1,646 字形、缺字 0、stuifErr=null、consoleErrors/exceptions/httpErrors 全空。与 R29 逐页比：调用恰多 1 次、文本集合恰多「统计」，即 R29 默认缺的 title kind 已回到默认绘制路径（R33 恢复，依据 screenachievements.json）。A5 口径「17 个 kind」仍全部覆盖，新增 2 个只属时间线页不计分。

**证据**：`work/r45/stats/results/verdict-r45-stats.json`（机器可读）、`results/ssim/r45-stats1-tab{1..5}.json` + heatmaps/、`results/r45-hint-alpha-recheck.json`、`results/kinds-probe.json`、`results/stuif-kinds.json`、`results/diff-vs-r29.json`、`results/capture-both.json`、`REPORT.md`。被测 app.js c377afee；快照 20 文件抓图前与收尾两次核对与 public 字节一致。

**确定性/对比**：五页截图与 R34 `stats-merge-tab{1..5}.png` 逐字节相同（故 SSIM 与 R34 一致）；`noquery`（完赛画面点开统计页）与 `stats1` 五页逐字节相同；相对 R29 每页约 3.9% 像素不同，集中在标题区（y64–176）、页脚按钮文字带（y896–944）与「得分」标签（x352–416,y32–64），对应 R33 的四处恢复/复位。

**未做**：`?statfit=1` 未测；tab6 无参考图只记存在；古典文明录像统计页未拍——本机 replay/ 与 replay2/ 只有 .aoe2record，数据中 8 名玩家文明（25/7/29/4/13/21/51/24）无古典文明，派生样本只有短记录，无对应参考图，无法在只读范围内补拍；未做逐 kind 像素签收（口径不要求）。

**规则/开关/回退/性能**：本轮不改规则实现，零候选、无开关；不涉及性能与内存。账面动作只有 lead 更新 v2.21 指标（A3/A4/A5 的 measured/ratio/state）。临时 Chrome profile 5 个共 710 MB 已删，`tmp/` 空；共享锁已释放（现属 r45-tour）；未动 public、未碰 .git。
