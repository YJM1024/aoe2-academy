# R49 画面读数重测（新默认 0710984e）

日期：2026-12-29（跨午夜）。工作目录：`playback/game-ui/work/r49/visual/`。尚未写账本、未改 `public/`、未碰 `.git`。

## 1. 结论

在 R49 终版默认 `app.js` 0710984e（424,551 B）上，A1/A6/A7 重测仍为实测未达线，A3/A4/A5 重测通过。全部六项读数与 R45/R46 在旧默认 c377afee 上的读数逐位相同，且 18 帧 A1/A6/A7 截图、5 页统计图、提示条截图与上一轮逐字节相同：新默认相对旧默认在本轮所有锚点画面上的像素差为 0。

- 叶：A1 FAIL(0)、A6 FAIL(0)、A7 FAIL(0)、A3 PASS(9)、A4 PASS(2)、A5 PASS(3)。
- 由于读数与旧默认逐一相同，按 v2.22 口径套用到新默认不会改变任何叶的状态、比例或分数；账本是否登记新默认为新一轮证据由 Lead 裁定。
- `public/app.js` 运行前后未变（0710984e，424,551 B）。

## 2. 依据

### 2.1 A1/A6/A7（18 帧锚点，R45-AB 口径）

抓拍：`capture_merge.mjs --variants cand --query '?ab=1'`，新默认快照 + 私有回环传输，headless Chrome，1920×1080。结果 `results/r49-visual-capture.json`（ok=true，18/18，0 网络失败、0 异常、0 console 错误）；截图 `shots/cand/cand-hd-01..18.png`。

| 项 | R49 新默认 | R45 旧默认 | 差 |
|---|---|---|---|
| world ROI luma SSIM 均值 | 0.608427（0.456755–0.645846） | 0.608427 | 0 |
| 整屏 official SSIM 均值 | 0.563877（0.466126–0.595550） | 0.563877 | 0 |
| world ≥0.98 帧 / 整屏 ≥0.98 帧 | 0/18 / 0/18 | 0/18 | — |
| HUD 并集 luma 均值 | 0.430490（0.378780–0.446772） | 0.430490 | 0 |
| 官方 9 关键 HUD 区样本 ≥0.95 | 0/162（均值 0.470870，最低 0.159324，最高 0.901037） | 0/162 | — |
| A7 像素确认四类等权均值 | 0.421338 | 0.421338 | 0 |
| A7 逐类（帧数）| hp_bar 0.163927(8)、outline 0.582355(12)、construction_dust 0.598344(17)、smoke 0.340727(2)；fire 0.679230(9) 挂点非像素确认类只记录；age_bar_default_on 0.608163(4) 属 HUD 不计 | 同 | 0 |

判据：A1 = world ROI luma SSIM ≥0.98 帧数/18 = 0/18 → ratio 0 FAIL(10 分)；A6 = (整屏 HUD ≥0.98 帧数 + 关键区 ≥0.95 个数)/(18+162) = 0 → 0 FAIL(3)；A7 = 逐类 ≥0.95 的类别数/5（不含 HUD age_bar；火为挂点类不计）= 0/5 → 0 FAIL(6)。判据、阈值、权重未改。

文件：`results/verdict-r49-ab.json`（叶结论）、`results/r49-visual-shotsets-score.json`（R28 口径逐帧）、`results/official-ssim/r49-visual-official-ssim.json`（官方 measure_ssim.py，sha256 653d2e1f…，18 对）、`results/a7/a7-default-metrics-r45.json`（A7 逐帧）、`results/equivalence-vs-r45.json`（逐项相等校验：18 张截图 sha256 相同、official 逐对 SSIM 差 0、A7 逐类逐帧值相同）。

### 2.2 A3（终局统计五页，R46 a3-anchor 口径）

在默认无参数路径 `/` 上：seekFrame(9486) → 终局提示（open=true, drawn=true）→ `#end-return` → `#btnStats` → 逐一点击 标签 1..5。每页 frame=9486、timeMs=773272、frameCount=9487、stats open/loaded、time=00:12:53、8 行；无参数、无开关。截图 `shots/r49-a3-tab{1..5}-f9486-t773272-*-1920x1080.png`（与同轮 stats1 抓拍同 sha）。

| 页 | 整屏 SSIM | MAE_RGB | 关键 HUD 区 ≥0.95 | 最低区 | 逐格对账 | anchor.eligible |
|---|---|---|---|---|---|---|
| 得分 | 0.983648 | 1.531277 | 9/9 | world_timer 0.973294 | 40/40 | true |
| 军事 | 0.983301 | 1.548444 | 9/9 | world_timer 0.973294 | 48/48 | true |
| 经济 | 0.981707 | 1.665973 | 9/9 | world_timer 0.973255 | 48/48 | true |
| 科技 | 0.982355 | 1.621917 | 9/9 | world_timer 0.973109 | 48/48 | true |
| 社会 | 0.983715 | 1.514472 | 9/9 | world_timer 0.973273 | 48/48 | true |

均值 0.982945；232/232 逐格一致；星级/标记/队伍/姓名一致；科技页研究百分比 8 行 59/72/70/73/25/38/56/55 一致；缺字 0；consoleErrors/exceptions/http errors 全空；`public_unchanged=true`。五页 sha256 与 R46 旧默认拍图逐字节相同（5e2c3f1d…、4b530935…、0f4bc16c…、e97d3d0f…、203341e3…）。

文件：`results/capture-r49-a3.json`、`results/verification-r49-a3.json`（ok=true，state_ok=true，issues=[]）、`results/pairs-r49-a3.json`（5 对 anchor.eligible=true）、`results/ssim/ssim-results-r49-a3.json`、`results/verdict-r49-a3.json`（A3: all_pass=true，n_meet_numeric=5，all_anchor_eligible=true，ratio=1）。

### 2.3 A4（统计提示条 α 域，R45 stats 口径，R25 公式）

4 个内容标签页（2–5）在 `shots/r49-stats1-tab{2..5}.png` 上按 R25 公式重算（alpha 图全局 SSIM c1=1e-4/c2=9e-4，bg=median，hint_all 用官方 measure_ssim.py luma box x1420,y1039,w500,h41）：

| 标签页 | α SSIM（≥0.975） | hint_all（≥0.95） | α MAE | 墨量比 | 判 |
|---|---|---|---|---|---|
| 2 | 0.978426 | 0.953245 | 0.0348 | 1.028 | PASS |
| 3 | 0.980782 | 0.955241 | 0.0327 | 1.026 | PASS |
| 4 | 0.980535 | 0.954147 | 0.0324 | 1.022 | PASS |
| 5 | 0.981605 | 0.954841 | 0.0316 | 1.018 | PASS |

4/4 PASS → ratio 1（权重 2）。4 张截图与 R45 逐字节相同（`shot_byte_identical_r45=true`）。文件：`results/r49-hint-alpha-recheck.json`。

### 2.4 A5（统计页文本原版字形）

- 静态：`STUIF_KIND` 19 个 key 齐全，`offKeys=[]`；17 个原口径旧 kind 全部在列（R49 默认与 R45 相同：19/19，含新增 tltext/tlworld）。
- 运行期（`results/kinds-probe.json`）：UIFonts.loaded=true，6/6 页，draws=708，glyphs=1646，stuifErr=null；各页 drawCalls 108/123/124/124/121，distinct texts 97/95/105/103/84，各页 missingGlyphs 均为 0；consoleErrors、exceptions、httpErrors 均为 0。
- 判：17/17 旧 kind 全部原版 UIFonts 路径，缺字 0、offKeys 空 → PASS ratio 1（权重 3）。
- 数据：`results/stuif-kinds.json`、`results/kinds-probe.json`、静态统计 JSON 中 `same_r27/r29=False` 是历史比对的旧字段，不代表本轮失败（R29 旧清单只有 9 个 kind）。

### 2.5 合成结论

`results/verdict-r49-visual.json` 汇总六个叶（A1/A6/A7/A3/A4/A5）的 state/ratio/rule 及各自读数，默认指纹 app 0710984e（424,551 B）、css 868f40f1、index 68584084。

## 3. 过程与问题

- 共享 Chrome 锁 `work/r49/.chrome-lock`：00:02:32 拿到 lock（label allvis）→ 00:03:24 释放；00:08:15 拿到（label vis2）→ 00:08:43 释放。等待时段 23:29–00:02 和 00:03–00:08 均在 `logs/lock.log`。
- 第一次 allvis 队列中 A1/A6/A7 成功，A3/A4/A5 失败：两份私有服务器缺 `./server/scene-reader.mjs`。已从 R46 的 `server/scene-reader.mjs`（与 R45 的字节相同）复制到本目录 `server/`，第二次重跑全部成功。
- `with_lock.sh` 的 release 初次只做 rmdir（owner.txt 还在）导致锁目录残留成 stale；已改为 rm owner.txt 再 rmdir，并在 `logs/lock.log` 记录 RELEASE。第二个窗口由 perf 线在 00:09:22 按 Lead 队列接手（不属本线）。
- 临时目录已清理：`tmp/` 在两次抓拍结束后删除（`tmp/chrome` 45,656 KB + `tmp/chrome-prof-kinds-*` 142,116 KB + `tmp/chrome-prof-stats1-*` 143,420 KB，合计约 323 MB）；`tmp/` 已移除。详见 `CLEANUP-LOG.md`。
- 保留：`snapshot/`（277 MB 只读快照）、`shots/`（77 MB）、`results/`（104 MB 含 heatmaps）、`scripts/`、`logs/`。

## 4. 未做 / 边界

- 未重测 A2（地形）、B/C/D/E 各组；未改 `replica-metrics*.json` 与 `PROJECT-STATUS.md`。
- 锚点资格沿用 R45-AB 的声明：A1/A6/A7 为同一组 18 帧官方参考锚点（metric-only，anchor.eligible=false）；A3 的 anchor.eligible=true 已于 R46 证明并在本轮重新满足。
- 评分是像素代理，不等于感知 1:1；无任何阈值、口径、权重或实现被修改。
