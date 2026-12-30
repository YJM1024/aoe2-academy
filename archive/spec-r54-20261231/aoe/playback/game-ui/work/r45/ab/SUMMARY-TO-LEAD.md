# R45-AB 交办摘要（给 Lead）

**结论**：在 c377afee 默认上重算 v2.20 中 A1、A6、A7 三个 NOT_RUN 叶，三者均转为实测 FAIL，证据比例均为 0，严格加权指数不变（24.045472）。v2.21 可按“已测 FAIL、0 分”计这三叶。

- **A1**：world ROI SSIM 均值 0.608427（0.456755–0.645846），≥0.98 帧 0/18；官方整屏 SSIM 均值 0.563877，0/18 ≥0.98。ratio 0。
- **A6**：HUD 并集 luma 均值 0.430490；官方 9 关键 HUD 区 × 18 帧 = 162 样本 0 个 ≥0.95（最高 0.9010）。ratio 0。
- **A7**：有独立可测口径（R27 脚本），已重跑：5 类 0 类 ≥0.95，逐帧-类 39 个值 0 个 ≥0.95；4 类等权均值 0.421338。ratio 0。

**证据**：`work/r45/ab/` 下 `results/verdict-r45-ab.json`（机器可读）、`results/r45-ab-capture.json`（18/18 抓图，1920×1080 dpr1，headless=new，零失败）、`results/official-ssim/r45-ab-official-ssim.json`、`results/a7/a7-default-metrics-r45.json`、`results/shotsets-timeline-score.json`、`REPORT.md`。被测 app.js c377afee（419,757 B），快照全量哈希已存且校验通过。R45 的 18 张 PNG 与 R44 c377afee、R42 494cd0d5 的 18 张逐一 sha 相同（确定性），与 R41 dc5121da 不同。

**趋势**：world R28-C6 .558900 → R45 .608427（+0.0495，方向上升），HUD union .483723 → .430490（−0.0532，方向下降，R28 删除拟合 HUD 的代价）；R40 前默认 .5980 → R40 .6071 → R42 .6084 → R44/R45 .6084。world 上升的分段与 R30–R42 已晋升引擎规则吻合；单条规则贡献未逐条剥离，**未确认**；未确认存在纯环境差异。R29 当时默认的 SSIM 未测，**未确认**。

**未做**：未改 public、未拟合；未拍其它页；R45 共享锁只在抓图期间持有，profile 已清（CLEANUP-LOG.md）。
