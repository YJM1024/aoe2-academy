# R37-MERGE2：合并收尾（世界性能修正 + 界面玩家层文案）与验证报告

日期：2026-12-27
目录：`/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r37/merge2`
起点：`work/r37/merge/snap`（三候选合并结果）的完整拷贝

## 1. 结论

**建议 promote（可晋升）。** 在 merge 快照之上叠加两项改动后，全部验证通过，无回归：

- 画质与 merge 完全一致：世界区 18 帧 luma SSIM 仍为 **0.5995**（每帧与 merge 基线差值严格为 0）；整屏 0.5691 → **0.5695**（+0.000424，18/18 帧均上升，来自界面「观看玩家」行文案变化，见 §3）。
- 性能：≥60 秒稳态实测 **59.49 fps**（merge 报告指出旧的初版候选约 44 fps，本次已回到 60 水平）；对照 r37/world 候选 59.73 fps、原 public 基线 60.00 fps。稳态无 >50 ms 的长帧（0/0/0）。
- 交互：冒烟 25 PASS / 0 FAIL / 1 N/A；HUD 断言 10/10 通过；菜单 12/12 PASS；默认启动 4 条探针 4/4 PASS；运行时开关 7/7 PASS；无异常、无控制台错误、无非取消网络失败。
- 与 public 的完整差异 = 5 个文件（4 修改 + 1 新增），已打成单个统一补丁包，可在 public 副本上 dry-run/apply 后逐字节还原为 merge2 快照（444 文件全一致）。
- 已清理本轮临时文件约 767 MB 并记入 `work/CLEANUP-LOG.md`。

**已知风险（与 merge 报告相同，不改变本次通过结论）**：玩家层与阴影层仍为近似实现、非规范达成；地形 UV 相位/mip 仍是未解项；整屏 0.5995 距 0.98 验收口径尚远。本次验证的是「合并无冲突、可回退、无回归」。

## 2. 相对 merge 的两项改动

| 文件 | 变更 | 大小(B) | SHA256 |
|---|---|---|---|
| app.js | merge + 世界性能补丁（`perf-scratch-grow-only.diff`） | 351267 | `b4812c6d6bc71f0c67b65bca46e5cfedc2c2e38e36f5e74330a93776a39659bd` |
| app.css | HUD candC 玩家行/图例样式 | 28449 | `8c4cb97c2218f3e5850efe8592699e51938e2b36e0f2912df4767b57b92ee392` |
| index.html | HUD candC 头部改动 | 19190 | `d4cf14ca4a59bcc517c39114319f2b1533ac3b6f5a9cfc3bfa8d855ec6b79cd7` |
| mainmenu/options/options.js | 不变（同 merge） | 43938 | `36510189db86b058a6d024ae4d4b90a5af71f2a4228378283907bde2d9b271a1` |
| mainmenu/options/hotkeys-data.js | 不变（同 merge，新增文件） | 19176 | `ded806b7260f33c30628b2f550d2420d1354d374f357b347e37351b574639c31` |

相对 merge 仅 3 个文件变化：app.js、app.css、index.html（`diff/merge-to-merge2.delta.diff`，7 个 hunk）。

### 相对 public 的完整文件清单

public 443 文件 / merge2 444 文件；440 个与 public 逐字节一致，0 删除，4 修改 + 1 新增：

| 文件 | 相对 public | 大小(B) | SHA256 |
|---|---|---|---|
| app.js | 修改 | 351267 | `b4812c6d6bc71f0c67b65bca46e5cfedc2c2e38e36f5e74330a93776a39659bd` |
| app.css | 修改 | 28449 | `8c4cb97c2218f3e5850efe8592699e51938e2b36e0f2912df4767b57b92ee392` |
| index.html | 修改 | 19190 | `d4cf14ca4a59bcc517c39114319f2b1533ac3b6f5a9cfc3bfa8d855ec6b79cd7` |
| mainmenu/options/options.js | 修改 | 43938 | `36510189db86b058a6d024ae4d4b90a5af71f2a4228378283907bde2d9b271a1` |
| mainmenu/options/hotkeys-data.js | 新增 | 19176 | `ded806b7260f33c30628b2f550d2420d1354d374f357b347e37351b574639c31` |

public 基线：app.js `9350b540a50dd72c55ac373b267f5a53fc410e43b3de286e669cd11c837d0202`（349670 B）。
变更文件清单与哈希另见 `results/merged2-changed-files.sha256`。

### 补丁包

- `diff/public-to-merge2.patch`：相对 public 的完整统一补丁（59878 B，27 个 hunk，SHA256 `c60c46ab4bf6c24ffb77b1093837bf5bc9f32a36228a4da71c957e50526947cf`）。已在 public 副本上 `patch -p1 --dry-run` 通过并实际 apply，apply 后 444 文件与 `snap/` 全一致（0 mismatch），副本已清理。
- 分文件 diff：`diff/app.js.diff`（12 hunk）、`diff/app.css.diff`（1）、`diff/index.html.diff`（2）、`diff/mainmenu_options_options.js.diff`（11）、`diff/mainmenu_options_hotkeys-data.js.diff`（1，对 /dev/null）、`diff/merge-to-merge2.delta.diff`（7）。
- 语法检查：`node --check` 通过 snap/app.js、snap/mainmenu/options/options.js、snap/mainmenu/options/hotkeys-data.js。
- 打补丁后已核对 app.js 中性能相关函数与 `work/r37/world/candidate/app.js` 逐行相同。

## 3. 画质与逐字节对照（18 帧参考帧，世界区 ROI 340,100..1530,940）

采集：`scripts/capture.mjs`（SNAPS={cand: merge2/snap}，无 query，自有 server.mjs `--port 0`，只监听 127.0.0.1，未触碰 54420 与游戏）。结果 `results/capture-merged2.json`：`ok=true`、18 记录、网络 699 请求 / 699 响应 / 0 HTTP≥400 / 0 非取消失败 / 0 异常 / 0 控制台错误（merge 基线 772/772/0）。

评分 `results/ref-vs-merged2.json`：

| 指标 | merge | merge2 |
|---|---|---|
| 世界区 luma SSIM | 0.5995186878 | **0.5995186878**（逐帧 Δ=0） |
| 世界区 RGB SSIM | 0.6166624609 | 0.6166624609 |
| 世界区 MAE | 23.3218 | 23.3218 |
| 世界区 bias | +5.8075 | +5.8075 |
| 整屏 luma SSIM | 0.5690889130 | **0.5695130812**（+0.0004241） |
| 整屏 RGB SSIM | 0.5804537221 | 0.5808867536 |
| 整屏 MAE | 28.4405 | 28.4091 |

逐帧对照（`results/score-delta-vs-merge.json`）：世界区 18/18 帧 Δ 严格为 0；整屏 18/18 帧 Δ 在 +0.00042412 至 +0.00042413 之间。

逐字节对照（`results/byte-compare-merged2-vs-merge.json`）：18 帧每帧与 merge 基线相差 **1296 像素**，包围盒 (24,925)–(154,995)，全部落在「观看玩家」行 ROI [0..200)×[900..1010) 内，世界区 ROI 外 0 差异。该差异即 HUD 玩家行的新文案（watch-rank/观看行文字），来自 r36/hud candC，属预期变化。

## 4. 性能验证（≥60 秒稳态）

脚本：`scripts/bench.mjs`（来自 r37/world，headless、自带 server 与快照代理、独立端口）。参数：`--play-ms 60000 --steady-skip-ms 5000 --sample-ms 0 --mode headless`，默认帧 1200。结果：

| 运行 | 快照（app.js SHA 前 12） | 稳态 fps | 稳态帧间隔 p50/p90/p99/max (ms) | >50/100/250 ms 长帧 | 单次绘制耗时均值 (ms) | RSS 加载→暂停→GC (MB) |
|---|---|---|---|---|---|---|
| **merge2-60s** | merge2 `b4812c6d6bc7` | **59.49** | 16.7 / 16.7 / 16.8 / 33.4 | 0 / 0 / 0 | 9.135（小地图 1.896） | 1582.5 → 1372.8 → 1336.3 |
| world-cand3-60s（r37/world 候选） | `54ea50b9f95d` | 59.73 | 16.7 / 16.7 / 16.8 / 33.4 | 0 / 0 / 0 | 10.042 | 1547.5 → 1449.7 → 1385.7 |
| base-60s（public 基线） | `9350b540a50d` | 60.00 | 16.7 / 16.7 / 16.8 / 16.8 | 0 / 0 / 0 | 7.714 | 1263.8 → 1343.6 → 1305.5 |

- merge2 稳态样本 3271 个有效间隔；分桶中 0–35 s 与 45–60 s 每桶 60 fps，仅 35–40 s 与 40–45 s 两桶为 57.4 / 57.0（max 33.4 ms，无 >50 ms 长帧），属宿主共同负载。
- merge2 绘制耗时比 cand3 略低（9.135 vs 10.042 ms），与基线 7.714 的差距来自两层绘制，属预期。
- 三份运行均 `consoleErrors=[]`、无运行时异常。
- 原始数据：`results/merged2-60s.json`、`results/world-cand3-60s.json`、`results/base-60s.json`；日志 `logs/bench-*.log`。

**说明**：此前 merge 报告指出初版候选（约 44 fps）存在性能回落风险；本次合并版实测 59.49 fps，未复现该回落。

## 5. 交互、菜单与默认行为验证

- **冒烟**：`tools/r30_smoke.mjs`（`--out r37-merge2-smoke`，R30_MIN_FREE=40）→ `results/r37-merge2-smoke.json`，**26 检查：25 PASS / 0 FAIL / 1 N/A，ok=true**。覆盖：默认加载（preset=native、debug=false、ready、frame=0、frameCount=9487、rows=3877、字体 6/6、核心资源 200、无异常/无错误）、布局（4 个速度按钮 0.5/1/2/8 坐标与尺寸、seekbar 隐藏、标题正确）、真实鼠标点速度 0.5→1→2→8→1、键盘 ArrowRight/ArrowLeft 帧精确、Space 播放/暂停、End → 9486 并弹结束提示、Esc 关闭、Home → 0、#btn-play 1× 播放、播放中切 0.5×、暂停、2× 播放/暂停、?debug=1、全程无错。N/A 为「默认主菜单 opt-in 已禁用」基线规则（同 r36-gate）。
- **HUD 玩家行**：`scripts/smoke-candC.mjs` → `results/r36-smoke-candC-merge2.json`，**10/10 断言为 true，ok=true**：观看玩家名、段位、无标签行的文案、初始勾选、所有可见文案、其他项未勾选、点击关闭、再次点击恢复、播放开启、暂停关闭。
- **菜单**：`tools/menus_shot.mjs` → `results/r37-merge2-menus.json`，**12/12 PASS**：主菜单 7 行全可见、MEN-08 谓词过滤后剩余 4 项连续重排（y=414.8/457.23/499.66/542.09，focus=3，隐藏项不占位）、options 5 页签（界面/图像/音频/游戏/热键）渲染、重启确认框贴图加载、无异常/控制台/日志/HTTP 错误。截图 `shots/01-mainmenu.png` … `shots/04-restart-confirm.png`。
- **默认启动 4 条探针**：`tools/probe_menus_default.mjs` → `results/r37-merge2-menus-default.json`，**4/4 PASS**：默认 boot 主菜单 closed、F10 不开、Esc 不开、无错。
- **运行时开关**：`tools/probe_flags.mjs` → `results/r37-merge2-flags.json`，**7/7 PASS**：默认两层开启、默认地形 8 张 assetpack 贴图 0 张旧贴图、`?terrain=legacy` 回退旧地形、`?layers=off` 回退两层、`?terrain=legacy&layers=off` 全回退、4 种 boot 主菜单均不显示、无错。

## 6. 产物清单

- `snap/`：合并后最终公开版副本（444 文件）。
- `diff/`：相对 public 的完整补丁包 `public-to-merge2.patch` + 分文件 diff + 相对 merge 的 delta diff。
- `results/`：`capture-merged2.json`、`ref-vs-merged2.json`、`score-delta-vs-merge.json`、`byte-compare-merged2-vs-merge.json`、`merged2-changed-files.sha256`、`merged2-60s.json`、`world-cand3-60s.json`、`base-60s.json`、`r37-merge2-smoke.json`、`r36-smoke-candC-merge2.json`、`r37-merge2-menus.json`、`r37-merge2-menus-default.json`、`r37-merge2-flags.json`。
- `shots/`：菜单/默认/冒烟截图；`shots/cand/`：18 帧抓图。
- `scripts/`：`capture.mjs`、`bench.mjs`、`transport.mjs`、`pairscore.py`、`specs18.json`、`smoke-candC.mjs` 等；`tools/`：冒烟/菜单/开关探针；`logs/`：各次运行日志。
- 清理：`tmp/` 已清空（回收约 767 MB），记录见 `work/CLEANUP-LOG.md`。
