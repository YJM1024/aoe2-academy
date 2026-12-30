# R32 统计页验证（R31 第二波晋升后默认，`?stats=1` 重测）

只读验证；未改 `playback/game-ui/public/**`，未改账本/状态页；未启动原版游戏/Capture Age。
环境：Mac，1920×1080，dpr 1，单个 headless Chrome（顺序执行、每个 mode 独立 profile、结束清理），私有服务器端口 0（serve `work/r32/stats/snapshot/` 的 4 个静态文件 + 只读数据）。
流水线：`scripts/capture_r32_stats.mjs`（采集）→ `verification/pixel-baseline/measure_ssim.py`（官方 SSIM）→ `scripts/verify_a4_hint_alpha.py`（A4）→ `scripts/probe_kinds_r32.mjs`（A5 运行态）。解释器 `/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python`（numpy 2.5.5 / Pillow 13.0.0）。

## 0. 结论速览

1. **整屏 SSIM 5/5 仍 <0.98，且比 R29 再降 0.000937/页**：0.963159 / 0.962831 / 0.961236 / 0.961886 / 0.963247（均值 0.962472，R29 0.9634088）。**唯一的像素变化来自统计页脚按钮重建（R31 第二波 MEN-16）**，页脚带像素变化使 9 个 key-HUD 区里的 `minimap`、`selection_panel` 两个区回落，但其余区域与 R29 逐位相同。
2. **key-HUD 每页仍是 8/9 达标、唯一失败区仍是 `resource_bar`（0.9034–0.9036 <0.95）**，与 R29 相同（该项在 R29 已失败，本次未变化）。`minimap` 与 `selection_panel` 虽回落，仍 ≥0.95。
3. **内容**：得分/军事/经济/科技/社会 5 页的 8 行数据、表头、星标、时间、tab、提示条与 R29 完全相同（逐像素相同，除页脚带）；顶栏统计标题装饰块仍缺失（STATFIT 默认 false），是 R29 已记录的唯一 >4 级差异区块，本次未修复也未加重。
4. **时间表页（tab6）**：无参考截图（09-final-stats-timeline.png 是「社会」页，且 08/07 两文件哈希相同），因此**不打分**；内容从 R29 的「时间表未接入 / 没有参考截图…/ 其余五页可用」占位文案改为 R31 的 3 组 widget 定义标签 + 提示条「显示所有玩家的时间表。」，时间线画布保持透明（无数据态，符合规范 §7）；无占位词、无缺字、无异常。
5. **A4**：α SSIM 4/4 仍 ≥0.975（与 R29 四位小数相同：0.9784 / 0.9808 / 0.9805 / 0.9816），hint_all 4/4 仍 <0.95（0.946923 / 0.949014 / 0.947973 / 0.948806）→ pass_both 4/4 false（与 R29 同因同值）。
6. **A5**：静态 `STUIF_KIND` 19 个 key（R29 的 17 个 + 新增 `tltext`/`tlworld`），无 `off:true`；运行态 6 页 `UIFonts.draw` 缺字 0、`stuifErr=null`、0 consoleErrors/exceptions/httpErrors；`uiFontsStats {loaded:true,pages:6,draws:726,glyphs:1713}`。tab1–5 调用数/文本集合与 R29 逐项相同（107/122/123/123/120 次调用，文本集合差集为空）；tab6 24 次调用 / 24 个不同文本。

## 1. 快照 / 哈希一致性

- 快照 `work/r32/stats/snapshot/` 与当前 `playback/game-ui/public/` 的 4 个文件逐字节相等（2026-12-27 02:16–02:17 检查，`snapshot_disk.*.equals_public_at_start=true`）：
  - app.js `37ddf06e78a55bcd4127ffabf5686ea6a97292ab509c2bf3ab574fbd498207ff`（338,756 B，R31 第二波）
  - app.css `b8bd6c995be2a8c6b287b0fa74cb47b3efd59b5962606f5d360569c84baab5be`（26,779 B）
  - index.html `e7cfd1106bca0f61535f138e05e7d7c803c71d6d874d8ee3c1c5516ca7c959f9`（19,072 B）
  - ui-fonts.js `10f6f4ed3a24eed1c3977e101ae305bb2d841464002f1587bb6a781646f13d2b`（14,378 B）
  - 完整 64 位哈希见 `results/r32-stats-summary.json` → `app`。
- 旧默认（R29 快照）：app.js `e7daf94b…`、app.css `6dc9c0b9…`、index.html `48f535b6…`。

## 2. 采集健康度

采集脚本 `scripts/capture_r32_stats.mjs`（继承 R29 版，仅改工作目录/命名），私有服务器 `private-server-r32-stats.mjs`。

- **首次运行发现私有服务器静态路由陈旧**（仅 R29 的 4 个静态文件），致 6 个 404（`/colorpipe.js`、`/audio-music.js`、`/audio-sfx.js`、`/audio-voice.js`、`/mainmenu/options/options.js`、`/mainmenu/options/options-data.js`），**非产品问题**（生产 `server.mjs` 已有这些路由）。已把私有服务器对齐生产：新增 `/colorpipe.js`/`/colorpresets.json`/`/audio-music.js`/`/audio-music-data.js`/`/audio-sfx.js`/`/audio-voice.js`（取自 `public/`）、`/audio/`（取自 `public/audio/`）、`/mainmenu/`（取自 `public/mainmenu/`）；`/app.js` 等 4 个仍取自快照。保留的失败记录：`results/capture-stats1-firstrun.json`、`results/capture-stats1-run2.json` 及对应日志。
- **最终 `?stats=1` 主链**（`results/capture-stats1.json`，`logs/capture-stats1.log`）：`ok=true`，origin `http://127.0.0.1:55717`；`consoleErrors=[]`、`exceptions=[]`、`consoleWarnings=[]`、`httpErrors=[]`、`networkFailed=[]`；`logEntries` 7 条均为自动播放策略的 `AudioContext was not allowed to start` 无害警告；清理 `server exitCode=0`，无残留子进程。6 张 1920×1080，tab1..5 的 SHA-256 与磁盘文件一致：
  - tab1 `5766c5c02af3c70f…` (2,337,274 B)
  - tab2 `29de45bdce49ce35…` (2,324,818 B)
  - tab3 `9d7089b9544ce832…` (2,348,698 B)
  - tab4 `d8c0f10d05482330…` (2,344,745 B)
  - tab5 `7424531e46ca2d1f…` (2,309,568 B)
  - tab6 `2bf7d7ff08d982ed85c0a3cd565b219d8393ac6637b95d44c162f62360b8e050` (2,974,848 B)
  - 完整 64 位哈希见 `results/r32-stats-summary.json` → `tabs.*.shot_sha256`。
- **无 query 默认页交叉验证**（`results/capture-plain.json`，`logs/capture-plain.log`，origin `http://127.0.0.1:55819`）：`ok=true`，`consoleErrors/exceptions/httpErrors/networkFailed` 均 `[]`，清理 `exitCode=0`。其流程为：`/` 就绪 → `api.openStats(1)` → 依次真实点击 tab1..6。**6 页 SHA-256 与 stats1 逐字节相同 {1..6: true}**。
- `served` 字段为空 `{}`（采集脚本结构如此）；快照=public 已独立校验。

## 3. 整屏 SSIM / MAE（官方脚本，BT.709，1920×1080）

输出 `results/ssim/r32-stats1-tab{1..5}.json` + `heatmaps/`；命令见 `logs/ssim-tab*.log`（`--label r32-stats1-tabN`，`--outdir work/r32/stats/results/ssim`）。

| tab | 参考 | SSIM | MAE RGB | R29 SSIM | ΔSSIM | ≥0.98 |
|---|---|---|---|---|---|---|
| 1 得分 | 04-final-stats-score.png | 0.963159 | 2.310439 | 0.964096 | −0.000937 | 否 |
| 2 军事 | 05-final-stats-military.png | 0.962831 | 2.320929 | 0.963768 | −0.000937 | 否 |
| 3 经济 | 06-final-stats-economy.png | 0.961236 | 2.438451 | 0.962173 | −0.000937 | 否 |
| 4 科技 | 07-final-stats-technology.png | 0.961886 | 2.394388 | 0.962823 | −0.000937 | 否 |
| 5 社会 | 09-final-stats-timeline.png（文件名如此；内容为「社会」页） | 0.963247 | 2.286941 | 0.964184 | −0.000937 | 否 |

- 均值 SSIM **0.962472**（min 0.961236，max 0.963247），均值 MAE RGB **2.3502296**（R29 2.3158586）。5/5 <0.98。
- 参考映射沿用 R29：tab5 参考文件是 `09-final-stats-timeline.png`（实为「社会」成就页，R31 报告已指出命名误导）；`08-final-stats-society.png` 与 `07-final-stats-technology.png` SHA-256 相同（`b0f93117…`），未被用作参考。
- 参考 tab6（时间表）**无实拍**：`09-final-stats-timeline.png` 不是时间表页。tab6 不计分。

### 3.1 key-HUD 9 区（每 tab 各自 9 个矩形，官方 regions.json）

| 区域 | R32（tab1/2/3/4/5） | R29 | 是否 ≥0.95 |
|---|---|---|---|
| resource_bar | 0.90343 / 0.90365 / 0.90354 / 0.90349 / 0.90349 | 相同 | **否** |
| world_timer | 0.97329 / 0.97329 / 0.97325 / 0.97311 / 0.97327 | 相同 | 是 |
| menu_buttons | 0.98728 各页 | 相同 | 是 |
| event_log | 0.99146 各页 | 相同 | 是 |
| chat | 0.98741 各页 | 相同 | 是 |
| score_panel | 0.99402 各页 | 相同 | 是 |
| minimap | 0.98466 / 0.97553 / 0.97601 / 0.97577 / 0.97596 | 0.99031 / 0.98118 / 0.98166 / 0.98142 / 0.98161 | 是（↓约 0.0056） |
| replay_controls | 0.99154 各页 | 相同 | 是 |
| selection_panel | 0.97884 各页 | 0.98664 | 是（↓约 0.0078） |

- 每页 8/9 达标（`all_regions_meet_threshold=false`）；唯一失败区与 R29 相同（`resource_bar`，已在 R29 判 FAIL）。
- `minimap` 与 `selection_panel` 的回落来自页脚按钮带（y≈910–943）落在其矩形内，**非这两个区域自身内容变化**。
- 官方 JSON `anchor.eligible=false`（仅度量，不签收）。

## 4. 与 R29 旧默认的逐像素对照（`results/diff-vs-r29.json`）

- **tab1–5：总差异像素 23,403（全 1920×1080 面积），其中 >4 级 6,030，最大通道差 177，全图平均差 0.1614 级；差异行带只有 y[910,943]（页脚按钮带）**，x 范围 278–1626（四个按钮）。其余所有行（顶栏、tab、表格、标题区、底纹、提示条）与 R29 逐像素相同 → 本次 R31 第二波对统计页其他部分零影响。
- 页脚带在参考图 vs R29 vs R32 的对比：`results/footer-ref-r29-r32-tab1.png`（上参考、中 R29、下 R32）；`results/footer-old-vs-new-tab1.png`（上 R29、下 R32）。
  - 三图按钮红色区域外框几何一致：x 区间约 (284,520)/(559,795)/(1109,1320 含 CA 图标 1335–1345)/(1384,1620)；行 913–940（参考）/913–939（R29、R32）；与官方页脚布局（x 277.5/552.5/1102.5/1377.5，250×35，y 910）相符。
  - 像素差集中在按钮描边/文字渲染（新实现用 `ButtonRedNormal` 贴图 + 22px 字体，文字中心 = 按钮中心）；页面背景无变化。
  - 页脚带（x 250, y 900, 1400×60）对参考 SSIM：R29 0.96864 → R32 0.94551（Δ −0.02313）；R32 vs R29 在该带 0.95323。
  - 页脚按钮内区平均 RGB：参考 (141.7, 27.1, 30.5)，R29 (141.6, 27.3, 30.6)，R32 (141.9, 27.3, 30.7) → 底色一致；文字区平均亮度 参考 97.6 / R29 97.2 / R32 101.0（新文字略亮）。
- **结论**：整屏 SSIM 的 −0.000937/页与 minimap/selection_panel 的回落均由 R31 页脚重建引起；其余与 R29 完全一致。

## 5. 内容硬检查

- **tab1–5 数据**（`results/capture-stats1.json` → `runs.stats1.tabs[]`）：每页 8 行；tab2 表头 6 列（击杀的单位数/单位损失数/建筑摧毁数/建筑损失数/单位招降数/最大军队数），tab3 6 列（食物/木材/石料/黄金采集数、贸易利润、贡品发送/获得数），tab4 6 列（封建/城堡/帝王时代、已探索地图百分比、研究数量、研究百分比），tab5 6 列（世界奇观总数/城堡总数/圣物夺取数/圣物产出黄金数/最多村民数/存活至结束）；与参考可见数据逐项一致（截图目视 + R29 已核）。tab1 为得分总表 8 行 6 列。
- **时间**：`00:12:53`（与参考同）；tab 标签 6 个齐全；提示条：tab2–5 为「显示所有玩家的军事/经济/科技/社会成就。」（`kinds-probe-r32.json`），tab1 无提示条（与参考一致）。
- **占位/缺字**：运行态 `UIFonts.draw` 捕获文本正则扫描 `未接入|占位|没有参考|不显示任何数值|其余五页|TODO|NaN|undefined` → 6 页均 0 命中；missingGlyphs 0。
- **仍存在的已知缺陷（R29 已记录，本次未变）**：顶栏中央「统计」装饰框 + 文字块仍缺失。R32 与 R29 在该区逐像素相同（差异行带不含该区）；对参考的 >4 级差异仍在标题区。原因同 R29：app.js `STATFIT` 默认 false（本次 app.js 37ddf06e 行号有位移，语义未变）。
- **页脚**：回放模式 4 按钮（返回回放 / 重玩 / 使用 CA 旁观 / 返回地图），`getStatsFooterState()` mode=replay、hover/press=null；每页 hotspots 10 个；CA 金色图标在 x 1335–1345 区（参考同位置有图标）。

## 6. 时间表页（tab6，无参考，内容检查）

- 截图 `shots/r32-stats-stats1-tab6.png`（2,974,848 B，sha `2bf7d7ff…`），与 plain 交叉验证同哈希。
- 运行态文本（24 个）：`00:00:00`、`00:12:53`、`玩家人口比例`、`世界人口`、`时间 (时:分)`、`时间:` + tab 单字（得/军/经/技/社/时/表/间 等由 UIFonts 逐字绘制）+ 页脚 4 按钮 + 提示条「显示所有玩家的时间表。」。
- 位置（按代码常量）：`玩家人口比例` 左对齐 x≈321 y≈199；`00:00:00` 居中 x≈1500 y≈199；`世界人口` / `时间 (时:分)` 居中 x≈625 y≈790/815；提示条右下（x1420 y1039 500×41）。
- 与 R29 的差异带：y187–208（顶标签）、469–490、533–548、583–598、781–799、804–826（标签/刻度文字）、910–943（页脚）、1039–1079（提示条）；R29 的「时间表未接入 / 时间表页没有参考截图，也没有已证实的数据结构，因此不显示任何数值。/ 其余五页可用」占位文案已不再出现。
- 时间线画布区域保持透明/空白（无逐玩家统计链数据，规范 §7 无数据态；R31 timeline 报告已记录该决定），**不是像素回归，但也不是与参考一致的完成态**——没有可对照参考，只能记为「内容草稿已换成 widget 定义标签，完整时间线仍缺数据」。
- `results/old-tab6-region.png`、`results/new-tab6-region.png` 为两版对照裁剪。

## 7. A4（hint 条 α 域 + hint_all 官方盒，tab2–5）

沿用 R25/R29 完全同公式与阈值（α≥0.975，hint_all≥0.95，box x1420 y1039 w500 h41）；脚本 `scripts/verify_a4_hint_alpha.py`（只改路径/输出名），输出 `results/r32-hint-alpha-recheck.json`。

| tab | α SSIM | α MAE | inkMassRatio | hint_all (BT.709) | α≥0.975 | hint_all≥0.95 |
|---|---|---|---|---|---|---|
| 2 | 0.9784 (0.978414) | 0.0349 | 1.028 | 0.946923 | 是 | 否 |
| 3 | 0.9808 (0.980769) | 0.0328 | 1.026 | 0.949014 | 是 | 否 |
| 4 | 0.9805 (0.980521) | 0.0325 | 1.021 | 0.947973 | 是 | 否 |
| 5 | 0.9816 (0.981591) | 0.0316 | 1.017 | 0.948806 | 是 | 否 |

- 与 R29 逐项 4–6 位小数相同（`delta_alpha_ssim_vs_r25=0`，`delta_hint_all` 同 R29）；`all_pass=false`。
- 结论：A4 在 R32 默认上仍为 **hint_all FAIL、α 达线**，与 R29 同因（STATFIT 默认关致 hint 条背景亮 1 级）；不是新回归。

## 8. A5（17+2 类文本是否走原版 UIFonts）

- 静态 `results/stuif-kinds-r32.json`：`STUIF_KIND` 19 keys = R29 的 17 个（title, hdrD3, hdrD4, footer, val, valD2..D5, timeLabel, hdrD2, hdrD5, hdr, timeDigits, legend, tabs, name）+ 新增 `tltext`（sizeMul 28/26）、`tlworld`（25/26）；`offKeys=[]`；相对 R29 仅新增 2 key。
- 运行态 `results/kinds-probe-r32.json`（`scripts/probe_kinds_r32.mjs` → 私有服务器 R32 + 独立 headless Chrome，`/?stats=1` → 等 ready + stats open&loaded → wrap `window.UIFonts.draw` → 真实点击 tab1..6）：

| tab | draw 调用 | distinct 文本 | 缺字 | statsTab |
|---|---|---|---|---|
| 1 | 107 | 96 | 0 | 1 |
| 2 | 122 | 94 | 0 | 2 |
| 3 | 123 | 104 | 0 | 3 |
| 4 | 123 | 102 | 0 | 4 |
| 5 | 120 | 83 | 0 | 5 |
| 6 | 24 | 24 | 0 | 6 |

- tab1–5 与 R29 的调用数/文本集合逐项相同（集合差集均为空）；`uiFontsStats = {loaded:true, pages:6, totalPages:6, decodes:6, pageDecodeMs:1518, draws:726, glyphs:1713}`；`stuifErr=null`、`errors=[]`、`consoleErrors=[]`、`exceptions=[]`、`httpErrors=[]`。
- 统计页默认绘制的 kind：R29 的 16 个 + 时间表页新增的 `tltext`/`tlworld`；`title` kind 在统计页仍不绘制（STATFIT 门控，同 R29）。

## 9. 失败 / 异常项清单

1. **A3 整屏 SSIM 5/5 FAIL（<0.98）**：0.9612–0.9632，均值 0.962472；较 R29 再降 0.000937/页。根因（实证）：R31 页脚按钮重建（差异像素只在 y910–943 的页脚带）；更早的 R29 根因（顶栏“统计”装饰标题块缺失 + 底纹亮度）仍在。
2. **key-HUD `resource_bar` 5/5 FAIL（0.9034–0.9036 <0.95）**：与 R29 相同，未修复。
3. **A4 hint_all 4/4 FAIL（0.9469–0.9490 <0.95）**：与 R29 相同，未修复。
4. **tab6 时间表无参考、时间线画布为空**：只能记为「标签草稿 + 空画布」，无法签收。
5. **统计页标题块缺失（STATFIT 默认关）**：R29 遗留，未修复。
6. 已知非产品异常：采集私有服务器最初静态路由陈旧造成 404（已修，最终链 0 错误）；自动播放策略的 AudioContext 警告（无害）。

## 10. 文件索引（均在 `playback/game-ui/work/r32/stats/`）

- 报告：`REPORT.md`（本文件）
- 汇总：`results/r32-stats-summary.json`
- 截图：`shots/r32-stats-stats1-tab{1..6}.png`、`shots/r32-stats-plain-tab{1..6}.png`
- 采集：`results/capture-stats1.json`（最终）、`results/capture-plain.json`、失败留档 `results/capture-stats1-firstrun.json`、`results/capture-stats1-run2.json`；日志 `logs/capture-*.log`、`logs/private-server-*.log`
- 官方 SSIM：`results/ssim/r32-stats1-tab{1..5}.json`、`results/ssim/heatmaps/`、`logs/ssim-tab*.log`
- 逐像素对照：`results/diff-vs-r29.json`；页脚对照图 `results/footer-old-vs-new-tab1.png`、`results/footer-ref-r29-r32-tab1.png`；tab6 对照 `results/old-tab6-region.png`、`results/new-tab6-region.png`、`results/{old,new}-tab6-bottom.png`；缩略图 `results/thumbs/`
- A4：`results/r32-hint-alpha-recheck.json`、`scripts/verify_a4_hint_alpha.py`
- A5：`results/stuif-kinds-r32.json`、`results/kinds-probe-r32.json`、`scripts/probe_kinds_r32.mjs`、`logs/kinds-probe.log`
- 采集脚本/服务器：`scripts/capture_r32_stats.mjs`、`private-server-r32-stats.mjs`、`snapshot/`（4 文件，= public）

## 11. 复现

```
cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r32/stats
NO_PROXY='*' no_proxy='*' node --max-old-space-size=512 scripts/capture_r32_stats.mjs stats1 > logs/capture-stats1.log 2>&1
NO_PROXY='*' no_proxy='*' node --max-old-space-size=512 scripts/capture_r32_stats.mjs plain > logs/capture-plain.log 2>&1
NO_PROXY='*' no_proxy='*' node --max-old-space-size=512 scripts/probe_kinds_r32.mjs > logs/kinds-probe.log 2>&1
cd /Users/yangjunmin/dsh-workspaces/aoe
for t in 1 2 3 4 5; do .venv-mac/bin/python verification/pixel-baseline/measure_ssim.py --ref playback/reference/supplement/game/<ref> --cand playback/game-ui/work/r32/stats/shots/r32-stats-stats1-tab$t.png --label r32-stats1-tab$t --outdir playback/game-ui/work/r32/stats/results/ssim; done
.venv-mac/bin/python playback/game-ui/work/r32/stats/scripts/verify_a4_hint_alpha.py
```

## 12. 未测 / 边界

- 未重测 `?statfit=1` 变体（本轮主口径为无 query 默认）、未跑选项屏覆盖层/重开确认框/主菜单（属 Lead 其他轨道）。
- 未做参考相机/动画门槛；所有截图均为最终统计遮罩静态态。
- 09-final-stats-timeline.png 实为「社会」页；tab6 时间表无实拍参考。
- 本轮未改 `public/`、未改账本/状态页；旧引擎未启动。
