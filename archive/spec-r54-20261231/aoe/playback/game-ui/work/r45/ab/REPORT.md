# R45-AB：18 帧参考锚点抓图与官方 SSIM 对照（c377afee）

日期：2026-12-28（Asia/Shanghai）。工作目录：`playback/game-ui/work/r45/ab/`。
被测对象：`playback/game-ui/public/` 的只读全量快照 `snapshot/`（459 个文件，277 MB，清单 `results/snapshot-all-files.sha256`，`shasum -c` 通过）。
`app.js` sha256 `c377afeeb2c9ea0b3c71c3d094d17d7232c7d6aaf29a8d8f798cdded14fe9f99`（419,757 B）、`app.css` `868f40f1…`、`index.html` `68584084…`、`ui-fonts.js` `10f6f4ed…`。
未改 `public/`，未拟合任何参数，未触碰 `.git`，未启动原版游戏或 Capture Age。

## 1. 结论（v2.21 可计入数字）

| 叶 | v2.20 状态 | R45 实測状态 | ratio | 权重后得分 | 关键读数 |
|---|---|---|---|---|---|
| A1 世界静态整屏 SSIM ≥ 0.98（18 帧锚点） | NOT_RUN 0 | **FAIL** | **0.0** | 0 | world ROI luma SSIM 均值 **0.608427**，范围 0.456755–0.645846；18 帧中 ≥0.98 的帧数 **0/18**；official 整屏均值 **0.563877**（0.466126–0.595550），0/18 |
| A6 对局中 HUD 整屏 / 关键区保真 | NOT_RUN 0 | **FAIL** | **0.0** | 0 | HUD 并集 luma 均值 **0.430490**（0.378780–0.446772）；official 9 个关键 HUD 区域 × 18 帧 = 162 样本中 ≥0.95 的 **0/162**（均值 0.470870，最高 0.901037 = menu_buttons hd-09） |
| A7 动态层保真 | NOT_RUN 0 | **FAIL** | **0.0** | 0 | 5 类 pixel-confirmed 类中 ≥0.95 的 **0/5**；逐帧-类 39 个值（不含火挂点）0 个 ≥0.95；4 类等权均值 **0.421338** |

三叶由 NOT_RUN(0) 变为实测 FAIL(ratio 0)，**分数与严格加权指数不变**（v2.20 指数 24.045472；R45 三叶计分贡献 0）。机器可读版本：`results/verdict-r45-ab.json`。

## 2. 抓图（复现 18 帧锚点）

- 脚本 `scripts/capture_merge.mjs`（`work/r44/gate-final/scripts/capture_merge.mjs` 的完整副本，未改逻辑），`scripts/specs18.json`（与 R44 相同：帧号、u/v/s 镜头、状态），`scripts/transport.mjs`（loopback gzip/static 代理，指向私有临时 `server.mjs --port 0`，只提供 snapshot 字节）。
- 命令：`node scripts/capture_merge.mjs --variants cand --query "?ab=1" --out results/r45-ab-capture.json`（cand 快照 = `snapshot/`）；Chrome headless=new，1920×1080，dpr 1，`--force-device-scale-factor=1`。
- 结果 `results/r45-ab-capture.json`：ok=true，18/18 记录；`window_cand = {w:1920,h:1080,dpr:1,q:"?ab=1"}`；网络 659 请求、0 失败、0 HTTP ≥400、0 异常、0 console error；每帧抓图后状态与 specs 一致（hd-01..08 playing，hd-09..18 paused；frame=dataFrame=锚点帧）。
- 帧号：hd-01 1425、02 1463、03 1546、04 1666、05 1751、06 1901、07 2338、08 2375、09 6306、10 6323、11 6469、12 6502、13 6527、14 6567、15 6594、16 6618、17 6622、18 7413。
- 抓图保存于 `shots/cand/cand-hd-01..18.png`，sha256 记在 `results/r45-ab-capture.json` records[].sha256。
- 共享锁 `work/r45/.chrome-lock` 仅在 Chrome 实际运行期间持有并已释放；当前锁文件（17:11:37 起）owner 为 r45-tour（非本线），未触碰。无 caffeinate。profile 位于 `tmp/chrome/prof-…`，收尾已删（见 CLEANUP-LOG.md）。

### 与历史的字节一致性
- R45 的 18 张 PNG 与 `work/r44/gate-final/shots/cand`（c377afee）、`work/r44/gate-final/shots/base`（494cd0d5）、`work/r42/merge/shots/cand`（494cd0d5）全部 18 张 sha256 逐一相同。
- 与 R41 `dc5121da`、R40 gate `0e12652b`、R28 `e7daf94b` 全部不同。
- 说明：c377afee 相对于 494cd0d5 的 R44 盾牌改动、以及 R42→R44 的改动，在 18 帧锚点上 0 像素差；对照图是确定性的（本机无 GPU/字体差异引入噪声）。

## 3. 官方 SSIM 对照（measure_ssim.py，BT.709，1920×1080）

- 生成器：直接调用 `verification/pixel-baseline/measure_ssim.py`（未改）；输入清单 `results/pairs18.manifest.json`（18 对：ref=`playback/reference/game/01-opening-hud-world072s.png` … 对应 `playback/engine-spec/camera/reference-cameras.json` references[0..17]；cand=`shots/cand/cand-hd-NN.png`）；输出 `results/official-ssim/r45-ab-official-ssim.json`（含 pairs、key_hud_summary、热图 heatmaps/、contact sheet）。
- 整屏 official SSIM（BT.709 luma）：均值 0.563877，min 0.466126（hd-18），max 0.595550（hd-17）；0/18 ≥ 0.98。
- official 关键 HUD 区域（`verification/pixel-baseline/regions.json` 9 区 × 18 帧）均值：resource_bar .5985、world_timer .4063、menu_buttons .7491（最高 .9010 hd-09）、event_log .5158、chat .2303、score_panel .3127、minimap .2057、replay_controls .6206、selection_panel .5988；0/162 ≥ 0.95。

### 历史口径附加读数（R28 口径，用于与 R28/R29/R42 对照）
`scripts/score_shotsets.py` 复用 official `measure_ssim.py` 的 luma/SSIM 函数 + `scripts/r28_score.py` 的 ROI（world_roi 340,100,1190,840；8 个 HUD ROI 并集；整屏）。逐帧明细在 `results/shotsets-timeline-score.json`（set `r45ab_c377afee`）与 `results/r28-caliber-score-cand.json`。
- world ROI luma 均值 **0.608427**（0.456755–0.645846）；full luma 均值 0.563877；HUD union luma 均值 **0.430490**（0.378780–0.446772）；HUD union RGB 0.434656。
- 逐帧 world：hd-01 .567480, 02 .577777, 03 .561141, 04 .631654, 05 .645846, 06 .633349, 07 .630464, 08 .633899, 09 .629400, 10 .629388, 11 .620854, 12 .632012, 13 .630868, 14 .632271, 15 .604009, 16 .600688, 17 .633822, 18 .456755。
- 逐帧 official full：.522475, .530529, .521701, .561739, .567047, .555993, .555716, .558550, .590035, .589649, .594073, .591929, .594683, .593995, .581687, .578313, .595550, .466126。

### 时间线对比（同一 ROI 口径、同一参考图、同一官方函数）
| 快照 | world 均值 | full 均值 | HUD union 均值 | key HUD ≥.95 /162 |
|---|---|---|---|---|
| R28-C6 e7daf94b | .558900 | .550633 | .483723 | 10 |
| R40 门禁前默认 0e12652b | .597998 | .557583 | .428899 | 0 |
| R40 默认 dc5121da（R41 门禁抓图） | .607075 | .562809 | .430231 | 0 |
| R42 默认 494cd0d5 | .608427 | .563877 | .430490 | 0 |
| R44 终版 c377afee（/ 本次 R45） | .608427 | .563877 | .430490 | 0 |

## 4. A7 动态层（独立可测口径存在，已重跑）
- 脚本 `scripts/a7_metric_r45.py`（`work/w2-r27-dynamic/a7_metric_default.py` 仅替换 cand 路径与输出路径的适配版，判定口径未改）；输出 `results/a7/a7-default-metrics-r45.json`（app sha c377afee）。
- 类均值（帧数，范围，相较 R27 默认基线）：hp_bar 8 帧 .163927 [.07844, .25618]，R27 .16103（默认仍不画 HP 条；40 个 ref 条框内 cand blue 像素 71/823，为场景中蓝色地物/单位误命中，非条实现）→ 0/8 ≥.95；outline 12 帧 .582354 [.38871, .75757]，R27 .68323，cand exact outline px 0、recall 0 → 0/12；construction_dust 17 帧 .598344 [.49911, .66372]，R27 .59524 → 0/17；smoke 2 帧 .340727 [.33788, .34357]，R27 .31251 → 0/2；fire 9 帧 .679229 [.61836, .73082]（挂点 ROI，非像素确认，不计正式类均值）；age_bar_default_on 4 帧 .60816（HUD 件，不属 A7 世界动态）。
- 5 类（hp_bar/outline/construction_dust/smoke/fire）无一 ≥ .95 → A7 0/5；4 类（不含 fire）等权均值 .421338（R27 .4380）。R30–R44 默认中未新增任何 A7 世界动态层实现，读数变化来自静态底图规则替换所致 ROI 内容变化，不是动态层新增。
- R27 的“默认路径动态层逐类 A/B 与 SSIM / 观感记录（≥0.95 关键区）”口径可复用在 c377afee，故 A7 不再是 NOT_RUN，而是实测 FAIL、ratio 0。

## 5. 变化归因（R28 → R45）
- **方向**：world 均值 R28-C6→R45 **+.049527**（.558900→.608427），同期 full **+.013244**（.550633→.563877）；HUD union **−.053233**（.483723→.430490），key HUD ≥.95 从 10/162 降为 0/162。0/18 帧 ≥.98 三叶均为 FAIL，均为 0 分。
- **时间点的变化**：R28→R40 前（0e12652b）world .559→.598（+3.9 点）、HUD −5.5 点 —— 这两个时点之间有 R29 全量遍历及 R30–R40 多轮引擎规则替换（颜色/雾/阴影/纹理/模型/小地图等），R28-C6 删除的拟合 HUD 项在 0e12652b 已不在；R40→R42 world +1.04 点、HUD +0.16 点 —— R40 晋升、R41、R42 的已晋升规则（队伍色 alpha、早期文明时代名、地形图层类型全量等，见 v2.19 说明）；R42→R44 world/HUD 0（R44 盾牌改动未落在锚点上）。HUD 下降主要来自 R28-C6 删除拟合 HUD 件（账本 boundary 已记）；world 上升的每一段幅度对应 R30–R42 已晋升的引擎规则。
- **未确认部分**：R30–R44 每条规则对 world/HUD 的逐条贡献未在本轮做单独开关剥离（本轮只抓默认路径、只读实验），因此哪一条规则贡献了多少 **未确认**；能够确认的是同一主机、同一 Chrome 版本（159.0.8154.113）、同一参考图的逐字节一致链表明这些差异不是 Chrome/主机环境差异（R45 与 R44/R42 的 c377afee/494cd0d5 抓图逐字节相同），且 0e12652b→r45 的变化完全由默认 app.js 字节不同引起。未确认“纯环境差异”存在。
- 与 R29 的对比：R29 的 FULLTOUR 未产出 18 帧 world/HUD 的官方 SSIM 数值（只有抓图/遍历记录）；本轮没有在 R29 当时默认字节上补抓，故 R29 时点的准确读数 **未确认**，表中用 R28-C6 与 R40 前默认两个相邻已测点给出方向。

## 6. 证据文件索引
- `results/r45-ab-capture.json` —— 抓图记录（18 帧状态、sha256、哈希、网络）
- `results/r45-ab-official-ssim.json` + `results/official-ssim/heatmaps/` —— 官方 SSIM 逐对结果与热图
- `results/pairs18.manifest.json` —— 18 对输入清单
- `results/r28-caliber-score-cand.json` —— R28 口径（world/full/HUD union）18 帧逐项
- `results/shotsets-timeline-score.json` —— 7 组历史/本轮快照的同口径对比（含各关键区）
- `results/a7/a7-default-metrics-r45.json` —— A7 逐类、逐帧明细
- `results/verdict-r45-ab.json` —— A1/A6/A7 状态、ratio、分数变化
- `results/snapshot-all-files.sha256` —— 快照全量哈希清单
- `logs/` —— capture.out/err、shotsets-score.out/err、r32-capture-server.log

## 7. 局限
- SSIM 只作第二步精确对比与差异定位，不用于拟合参数，也不改变第一步逻辑验收结论。
- A6 的“关键 HUD 区域”使用 official `regions.json` 的 9 个矩形；R28 历史的 8 ROI 并集读数另列（.430490），两者不可混用。
- A7 的 fire 类挂点 ROI 非像素确认，只列参考、不计 5 类正式均值（沿用 R27 口径）。
- 未重拍其它锚点之外的画面，未跑统计页。
