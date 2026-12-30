# R51 画面读数重测（新默认 2ec6dd0a）

日期：2026-12-29（02:04–02:35）。工作目录：`playback/game-ui/work/r51/visual/`。未写账本、未改 `public/`、`server.mjs`、`.git`、`PROJECT-STATUS.md`。

## 1. 结论

在 R51 终版默认 `app.js` `2ec6dd0a`（426,255 B，R50 hpwin-merge：受伤显示窗口重建默认开）上，六项画面读数完成重测：**A1 FAIL(0)、A6 FAIL(0)、A7 FAIL(0)、A3 PASS(9)、A4 PASS(2)、A5 PASS(3)**，叶状态与 R49 一致。与 R49 的差别**全部且仅由 HP 血条窗口重建**带来：6 张对局帧截图因血条像素变化而不同（R49 逐字节相同的 18 帧，现 12 帧相同 / 6 帧不同），A7 的 hp_bar 子项 `0.159876`（R49 `0.163927`，−0.004051；40 根逐 bar 中 11 根变化，3 升 8 降），其余类别出现 ≤7e-4 的连带微变；A1/A6 全屏与 HUD 指标微变（≤4e-4）。A3 五页统计图 5/5、A4 四页提示条 4/4、A5 字形读数与 R49 完全相同（截图 sha 相同的 5 张 A3 + 6 张 stats1，A4 指标逐位相同，A5 19/19 kind、0 缺字、708 draws / 1646 glyphs）。

判定、阈值、权重、口径均未改，沿用 R49（v2.22 口径）；读数可直接登记进 v2.24 账本（由 Lead 执行）。

## 2. 默认指纹（本轮实测）

- `app.js` `2ec6dd0a45c6f46efce2738a34ef2a70442e316843b036cfb33942cfd224449d`，426,255 B（抓拍 `servedAppMatchesDisk=true`；冻结快照 `snapshot/app.js` 同 sha）。
- `app.css` `868f40f1…`、`index.html` `68584084…`、`ui-fonts.js` `10f6f4ed…` 未变。
- `hp-window-drops.json` `518f32e5136aa2baf8345fc2461309c30cb8aa2510c447347975e58dfab64aca`，1,739,994 B（snapshot 同 sha；抓拍请求 200）。
- `server.mjs` 为 Lead 02:12 修复后的 `a235339dbf8238769d5f9a8995ba02bc92d978bcf4c210040185c0ddda6b0b8f`，20,465 B（静态白名单含 `/hp-window-drops.json`）。

## 3. 重测读数

### 3.1 A1 / A6 / A7（18 帧锚点，R45-AB 口径，`?ab=1` 查询只用于复用抓拍脚本；默认路径开关不变）

抓拍：`capture_merge.mjs --variants cand --query '?ab=1'`（新默认冻结快照 + 私有 loopback transport + 私有 `server.mjs` 上游），headless Chrome 1920×1080 dpr1。`results/r51-visual-capture.json`：ok=true，18/18，0 网络失败、0 异常、0 console 错误、0 HTTP 错误；`hashes.productionServer` = a235339d。

| 项 | R51 新默认 2ec6dd0a | R49 旧默认 0710984e | 差 |
|---|---|---|---|
| A1 world ROI luma SSIM 均值 | 0.608466（0.456755–0.645846） | 0.608427 | +0.000039 |
| A1 整屏 official SSIM 均值 | 0.563891（0.465940–0.595550） | 0.563877 | +0.000014 |
| world ≥0.98 帧 / 整屏 ≥0.98 帧 | 0/18 / 0/18 | 0/18 | — |
| A6 HUD 并集 luma 均值 | 0.430506（0.378777–0.446772） | 0.430490 | +0.000016 |
| A6 官方 9 关键 HUD 区样本 ≥0.95 | 0/162（均值 0.470871，低 0.159324，高 0.901037） | 0/162（0.470870） | +0.000001 |
| A7 四类等权均值 | 0.420340 | 0.421338 | −0.000998 |
| A7 hp_bar（8 帧） | **0.159876**（min 0.079645，max 0.250373） | 0.163927 | −0.004051 |
| A7 outline（12 帧） | 0.582340 | 0.582355 | −0.000015 |
| A7 construction_dust（17 帧） | 0.598416 | 0.598344 | +0.000072 |
| A7 smoke（2 帧） | 0.340727 | 0.340727 | 0 |
| A7 fire（9 帧，只记录） | 0.679365 | 0.679230 | +0.000135 |
| A7 age_bar_default_on（4 帧，HUD 不计） | 0.608163 | 0.608163 | 0 |

- 判据未改：A1 = world ROI luma SSIM ≥0.98 帧数/18 = 0 → ratio 0 FAIL（10 分）；A6 = (整屏 HUD ≥0.98 帧数 + 关键区 ≥0.95 个数)/(18+162) = 0 → FAIL（3 分）；A7 = 逐类 ≥0.95 的类别数/5（不含 HUD age_bar；火不计）= 0/5 → FAIL（6 分）。
- 逐帧 A7 hp_bar（id→ssim）：01 0.079645（R49 0.078440，+0.0012）、02 0.081666（同）、04 0.188111（同）、05 0.186303（同）、06 0.099028（同）、07 0.250373（R49 0.256192，−0.0058）、08 0.202973（R49 0.205258，−0.0023）、18 0.190912（R49 0.216418，−0.0255）。hp_bar 的 MAE 均值 54.460（R49 54.237）。
- HP 逐 bar 对照（`equivalence-vs-r49.json` a7_classes.hp_bar.per_frame_bars）：8 帧共 40 根 bar（每帧条数 1/1/4/1/3/12/9/9，与 R49 相同；全部 rect 与 R49 逐根相同）。11 根 ssim 变化（3 升 8 降）：升 07#3950 +0.0379、07#3929 +0.0382、01#3890 +0.0012；降 07#4295 −0.1051、07#3940 −0.0261、07#4275 −0.0147、08#4295 −0.0206、18#17434 −0.1026、18#14606 −0.0205、18#13858 −0.0493、18#12160 −0.0572。**cand 蓝像素计数（ref_blue_px 判定）与 R49 逐 bar 完全相同**（每帧仍 0–27，未因默认开窗口而变成与参考一致）；即重建窗口让血条「是不是该画」按规则变化了，但没有解决血条与参考在像素上的差距，四类等权均值还略降。
- A7 其余类别微变来源：fire/outline/construction_dust 的 ROI 与 HP 条在同一小区域有像素重叠/相邻，hp_bar 区域像素变化带入微小 SSIM 变化；smoke、age_bar 不变。A1/A6 逐帧变化只在 hd-01/02/06/07/08/18（即 6 张不同截图），其余 12 帧三项指标逐位相同；A6 逐区只有 event_log +1.3e-6、selection_panel +6.5e-6，其余 7 区相同。

### 3.2 A3（终局统计五页，R46 a3-anchor 口径）

默认无参数路径 `/`：seekFrame(9486) → 终局提示（open=true, drawn=true）→ `#end-return` → `#btnStats` → 逐一点击 标签 1..5。抓拍用冻结快照的私有服务器（白名单与修好后的生产 `server.mjs` 相同，含 `/hp-window-drops.json`）；`results/capture-r51-a3.json`：ok=true，public_unchanged=true，无 query 参数，0 httpErrors/networkFailed/exceptions/consoleErrors。每页 frame=9486、timeMs=773272、frameCount=9487、stats open/loaded、time=00:12:53、8 行。

| 页 | 整屏 SSIM | MAE_RGB | 关键 HUD 区 ≥0.95 | 最低区 | 逐格对账 | anchor.eligible |
|---|---|---|---|---|---|---|
| 得分 | 0.983648 | 1.531277 | 9/9 | world_timer 0.973294 | 40/40 | true |
| 军事 | 0.983301 | 1.548444 | 9/9 | world_timer 0.973294 | 48/48 | true |
| 经济 | 0.981707 | 1.665973 | 9/9 | world_timer 0.973255 | 48/48 | true |
| 科技 | 0.982355 | 1.621917 | 9/9 | world_timer 0.973109 | 48/48 | true |
| 社会 | 0.983715 | 1.514472 | 9/9 | world_timer 0.973273 | 48/48 | true |

均值 0.982945；232/232 逐格一致；星级/标记/队伍/姓名一致；科技页研究百分比 8 行 59/72/70/73/25/38/56/55 一致；缺字 0；五页 sha256 与 R49 拍图逐字节相同（5e2c3f1d…、4b530935…、0f4bc16c…、e97d3d0f…、203341e3…）。`results/verification-r51-a3.json`：ok=true、state_ok=true、issues=[]。`results/verdict-r51-a3.json`：A3 all_pass=true、n_meet_numeric=5、all_anchor_eligible=true、ratio=1。

### 3.3 A4（统计提示条 α 域，R25 公式）

4 个内容标签页在 `shots/r51-stats1-tab{2..5}.png` 上按 R25 公式重算；`results/r51-hint-alpha-recheck.json`（`verify_a4_r49.py`）：4/4 PASS，与 R49 逐位相同（4 张截图 sha 相同）。α SSIM .978426/.980782/.980535/.981605（≥.975）；hint_all .953245/.955241/.954147/.954841（≥.95）；α MAE .0348/.0327/.0324/.0316；墨量比 1.028/1.026/1.022/1.018。

### 3.4 A5（统计页文本原版字形）

- 静态：`STUIF_KIND` 19 个 key 齐全，`offKeys=[]`，17 个旧 kind 全在（与 R49 同，仅 generated_at/source 不同）；`results/stuif-kinds.json`。
- 运行期：`results/kinds-probe.json`——`uiFontsStats.loaded=true`，6/6 页，draws 708，glyphs 1646，stuifErr=null；各页 drawCalls 108/123/124/124/121，缺字 0；consoleErrors/exceptions/httpErrors 全 0；与 R49 相同（`capture-stats1.json` httpErrors=[]，277 个请求含 `/hp-window-drops.json`）。
- 判：17/17 旧 kind 原版 UIFonts 路径，缺字 0、offKeys 空 → PASS ratio 1（权重 3）。

### 3.5 合成

`results/verdict-r51-visual.json`：六叶 state/ratio：A1 FAIL 0、A6 FAIL 0、A7 FAIL 0、A3 PASS 1、A4 PASS 1.0、A5 PASS 1.0。`results/equivalence-vs-r49.json`：R51 与 R49 逐项对照（29 张截图 sha：23 相同 / 6 不同；official SSIM 逐对最大差 1.91e-4；A7 各类与 hp 逐 bar；A3/A4 相同）。

证据文件（`results/`）：`r51-visual-capture.json`、`r51-visual-shotsets-score.json`、`official-ssim/r51-visual-official-ssim.json`、`a7/a7-default-metrics-r45.json`、`verdict-r51-ab.json`、`capture-r51-a3.json`、`verification-r51-a3.json`、`pairs-r51-a3.json`、`ssim/ssim-results-r51-a3.json`、`verdict-r51-a3.json`、`r51-hint-alpha-recheck.json`、`stuif-kinds.json`、`kinds-probe.json`、`capture-stats1.json`、`verdict-r51-visual.json`、`equivalence-vs-r49.json`、`pairs18-r51.manifest.json`。

## 4. 过程事实

- **生产路由遗漏（本轮发现，Lead 已修）**：R50 合入时生产 `server.mjs`（a3062f4e）静态白名单漏了 `/hp-window-drops.json`，54420 实测 404；`app.js` 的 `hpwinDrops()` 用同步 XHR 取该文件，非 200 时表为空 → 真实默认页面受伤血条不会显示（R50 的 E1b 用自带 transport 对 snapshot 任意文件都放行，故未暴露）。Lead 02:12 在 `server.mjs` 白名单补入该路径（sha→a235339d，20,465 B，54420 已重启 200），evidence 清单刷新。本线随后用修好的 `server.mjs` 作生产等价路由/私有服务器白名单（`private-server-r51-a3.mjs`、`private-server-stats.mjs` 均含该路径），A3 私有服务器改为指向冻结快照 `snapshot/`（只读）而不是活动 public。
- 共享 Chrome 锁 `work/r51/.chrome-lock`（`scripts/with_lock.sh`，mkdir 互斥、4s 重试、上限 3600s、EXIT 释放）：**allvis 段 02:15:29–02:16:33**（run_bodies_r51.sh：AB 18 帧、stats1、kinds 全成功，a3 首跑因脚本文件名被 sed 误改 `capture_r51_a3.mjs`→失败，已改回 `capture_r49_a3.mjs`）；**a3only 段 02:33:03–02:33:14**（排队 816s 后取得，成功）。两段结束即释放，其余时间纯 CPU 后处理（不持锁）。起跑前内存门槛：free_MB=1888 ≥1700 正常通过（`logs/mem.log`）。
- 后处理链（无 Chrome）：`run_post_ab.sh`、`run_post_a345.sh`、`compare_r49.py`（均 rc=0）。
- 临时文件：三个 Chrome profile 合计 335,472 KB（约 328 MB）02:25 手工删除，A3 profile 152,421,749 B 由脚本自删，`tmp/` 空；`work/CLEANUP-LOG.md` 已追加本线条目，详见本目录 CLEANUP-LOG.md。

## 5. 未做 / 边界

- 未重测 A2（地形）、B/C/D/E 各组；未改 `replica-metrics*.json` 与 `PROJECT-STATUS.md`（由 Lead 写 v2.24 账本）。
- 锚点资格沿用 R45-AB 声明（A1/A6/A7 同组 18 帧官方参考、metric-only、anchor.eligible=false）；A3 anchor.eligible=true 已重新满足（R51 重证）。
- 评分是像素代理，不等于感知 1:1；未改任何阈值、口径、权重或实现。
