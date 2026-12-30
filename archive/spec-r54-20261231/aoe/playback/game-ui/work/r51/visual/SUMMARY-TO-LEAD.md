# R51 画面读数重测 · 给 Lead 的摘要

日期：2026-12-29 02:35。目录：`playback/game-ui/work/r51/visual/`。产品文件未改（`public/app.js` 仍 2ec6dd0a，426,255 B；`server.mjs` 为 Lead 02:12 修复版 a235339d）；未写账本与 `PROJECT-STATUS.md`，未碰 `.git`。

## 结论

六项在新默认 2ec6dd0a（R50 hpwin-merge 默认开）上完成重测，叶状态与 R49 相同：**A1 FAIL、A6 FAIL、A7 FAIL、A3 PASS、A4 PASS、A5 PASS**。与 R49 的差异全部且仅来自 HP 血条窗口重建：6 张对局截图（hd-01/02/06/07/08/18）的像素不同；A7 的 hp_bar 子项 0.159876（R49 0.163927，−0.004051），四类等权均值 0.420340（R49 0.421338）；A1/A6 指标微变（≤4e-4）；A3 五页、A4 四页、A5 字形与 R49 逐位相同（截图 sha 相同）。未改口径/阈值/权重；可直接登记进 v2.24 账本。

## 关键读数（R51 新默认 2ec6dd0a，对照 R49 0710984e）

| 叶 | 结论 | R51 读数 | 与 R49 |
|---|---|---|---|
| A1 | FAIL 0/10 | world 0.608466（0.456755–0.645846）、整屏 0.563891，0/18 ≥0.98 | +0.000039 / +0.000014，状态不变 |
| A6 | FAIL 0/3 | HUD 并集 0.430506；9 区×18=162 样本 0 ≥0.95（均值 0.470871；高 0.901037，低 0.159324） | +0.000016，状态不变 |
| A7 | FAIL 0/6 | 四类等权 0.420340：hp_bar **0.159876**/outline .582340/construction_dust .598416/smoke .340727；fire .679365 只记；age_bar_default_on .608163 不计 | hp −0.004051，其余 ≤7e-4 连带微变 |
| A3 | PASS 9/9 | 5 页整屏 .983648/.983301/.981707/.982355/.983715（均值 .982945），每页 9/9，最低 world_timer .973109；232/232 逐格；eligible 5/5 | 逐位相同，截图 sha 相同 |
| A4 | PASS 2/2 | α SSIM .978426/.980782/.980535/.981605 ≥.975；hint_all .953245/.955241/.954147/.954841 ≥.95 | 逐位相同 |
| A5 | PASS 3/3 | 19/19 kind、offKeys=[]、UIFonts draws 708 / glyphs 1646、缺字 0、0 错误 | 相同 |

**A7 HP 子项明细**：8 帧共 40 根 bar（每帧 1/1/4/1/3/12/9/9），rect 与 R49 逐根相同；11 根 ssim 变化（3 升 8 降）：升 07#3950 +0.0379、07#3929 +0.0382、01#3890 +0.0012；降 07#4295 −0.1051、07#3940 −0.0261、07#4275 −0.0147、08#4295 −0.0206、18#17434 −0.1026、18#14606 −0.0205、18#13858 −0.0493、18#12160 −0.0572。**cand 蓝像素计数与 R49 逐 bar 完全相同**（仍 0–27，未变到参考值）→ 重建窗口让「该不该画」按规则变化，但血条与参考的像素差距未解决、均值略降。逐帧 hp_bar：01 .079645、02 .081666、04 .188111、05 .186303、06 .099028、07 .250373、08 .202973、18 .190912（R49 02/04/05/06 同，01/07/08/18 变）。hp_bar MAE 54.460（R49 54.237）。

## 重要发现（按 Lead 02:12 指示记录）

R50 合入时生产 `server.mjs`（a3062f4e）静态白名单漏了 `/hp-window-drops.json`，54420 实测 404；`app.js` 的 `hpwinDrops()` 同步 XHR 非 200 时表为空 → 真实默认页面受伤血条不会显示。本线在 02:11 发现并告知，Lead 02:12 修好（白名单补路径，sha→a235339dbf8238769d5f9a8995ba02bc92d978bcf4c210040185c0ddda6b0b8f，20,465 B，54420 重启后 200 1,739,994 B）。本线私有服务器与生产等价路由均含该路径，A3/A4/A5 私有服务器指向冻结快照 `snapshot/`（只读）；证据 `results/r51-visual-capture.json`（hashes.productionServer=a235339d、hpWindowDrops=518f32e5…）、`results/capture-r51-a3.json`（server_mjs、snapshot_drops）、`results/capture-stats1.json`（requests 含 /hp-window-drops.json、httpErrors=[]）。R50 的 E1b 用自带 transport 全放行所以未暴露此问题——建议 Lead 在账本里注明 R50 门禁未覆盖生产路由，本线已用修好的 server 重测。

## 证据文件（均在 `work/r51/visual/results/`）

`verdict-r51-visual.json`（六叶，default 指纹 2ec6dd0a）、`verdict-r51-ab.json`、`r51-visual-capture.json`（ok，18/18，0 失败/异常/console 错）、`r51-visual-shotsets-score.json`、`official-ssim/r51-visual-official-ssim.json`、`a7/a7-default-metrics-r45.json`、`equivalence-vs-r49.json`（29 张 sha：23 同/6 不同；official SSIM 逐对最大差 1.91e-4；A7 逐类逐 bar；A3/A4 对照）、`capture-r51-a3.json`（ok，public_unchanged=true）、`verification-r51-a3.json`（ok，state_ok=true，issues=[]）、`pairs-r51-a3.json`、`ssim/ssim-results-r51-a3.json`、`verdict-r51-a3.json`（A3 all_pass=true，ratio=1）、`r51-hint-alpha-recheck.json`（4/4 PASS）、`stuif-kinds.json`、`kinds-probe.json`、`capture-stats1.json`、`pairs18-r51.manifest.json`。

## 过程

- 共享 Chrome 锁 `work/r51/.chrome-lock`（`scripts/with_lock.sh`）：allvis 02:15:29–02:16:33（AB18 + stats1 + kinds；a3 首跑因脚本名被 sed 误改失败，已改回）；a3only 02:33:03–02:33:14（排队 816s 后取得，成功）。两段结束即释放，其余纯 CPU 后处理不持锁。起跑内存 free_MB=1888≥1700 正常通过。
- 清理：三个 Chrome profile 335,472 KB（约 328 MB）02:25 手工删除；A3 profile 152,421,749 B 由脚本自删，`tmp/` 空；已追加 `work/CLEANUP-LOG.md`；`/tmp/r51vis-crop` 已删。
- 未重测 A2、B/C/D/E 组；未改 `replica-metrics*.json` 与 `PROJECT-STATUS.md`（账本由 Lead 写 v2.24）。

## 请 Lead 决定

- 是否登记上述 R51 六叶读数进 v2.24 账本（本线未写账本）；是否在账本注明生产路由修复与 R50 E1b 未覆盖生产路由这一门禁缺口。
