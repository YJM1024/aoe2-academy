# R49 画面读数重测 · 给 Lead 的摘要

日期：2026-12-29 00:13。目录：`playback/game-ui/work/r49/visual/`。产品文件未改（public/app.js 仍 0710984e，424,551 B）；未写账本与 PROJECT-STATUS.md，未碰 .git。

## 结论

六项在新默认 0710984e 上完成重测。状态与 R45/R46 一致：A1 FAIL、A6 FAIL、A7 FAIL、A3 PASS、A4 PASS、A5 PASS。更关键的是：本轮全部读数与旧默认 c377afee 逐位相同，18 帧截图、5 页统计图与 4 张提示条图与旧轮逐字节相同 → 新默认在这些锚点上的画面像素差为 0。若按 v2.22 口径套用，叶状态/比例/分数不变（A1 0、A6 0、A7 0、A3 9、A4 2、A5 3）。

## 关键读数（新默认 0710984e）

| 叶 | 结论 | 读数 | 与旧默认 |
|---|---|---|---|
| A1 | FAIL 0/10 | world 0.608427、整屏 0.563877，0/18 帧 ≥0.98 | 逐位相同，18 张 sha 相同 |
| A6 | FAIL 0/3 | HUD 并集 0.430490；官方 9 区×18=162 样本 0 个 ≥0.95（0.470870；最高 0.901037，最低 0.159324） | 逐位相同 |
| A7 | FAIL 0/6 | 5 类 0/5 ≥0.95；四类等权 0.421338（hp_bar .163927/outline .582355/construction_dust .598344/smoke .340727；fire .679230 仅记录；age_bar 属 HUD） | 逐位相同 |
| A3 | PASS 9/9 | 5 页整屏 0.983648/0.983301/0.981707/0.982355/0.983715（均值 0.982945），每页 9/9 关键区 ≥0.95（最低 world_timer 0.973109）；232/232 逐格一致；anchor.eligible 5/5 true | 逐位相同，5 张 sha 相同 |
| A4 | PASS 2/2 | α SSIM .978426/.980782/.980535/.981605 ≥.975；hint_all .953245/.955241/.954147/.954841 ≥.95 | 4 张 sha 相同 |
| A5 | PASS 3/3 | 19/19 kind 齐全（17 旧 kind 全在）、offKeys=[]、UIFonts draws 708 / glyphs 1646、缺字 0、stuifErr=null、0 错误 | 与 R45 相同 |

## 证据文件（均在 `work/r49/visual/results/`）

- 合成：`verdict-r49-visual.json`（六叶，含 default 指纹）
- AB：`verdict-r49-ab.json`、`r49-visual-capture.json`（ok，18/18，0 失败/异常/console 错）、`r49-visual-shotsets-score.json`、`official-ssim/r49-visual-official-ssim.json`（官方 measure_ssim.py sha 653d2e1f…）、`a7/a7-default-metrics-r45.json`、`equivalence-vs-r45.json`
- A3：`capture-r49-a3.json`、`verification-r49-a3.json`（ok，issues=[]）、`pairs-r49-a3.json`、`ssim/ssim-results-r49-a3.json`、`verdict-r49-a3.json`
- A4/A5：`r49-hint-alpha-recheck.json`、`kinds-probe.json`、`stuif-kinds.json`、`capture-stats1.json`

## 过程事实

- 共享锁两段：00:02:32–00:03:24（allvis；AB 成功，A3/A4/A5 因私有服务器缺 `./server/scene-reader.mjs` 失败）→ 复制 R46 同源 `server/scene-reader.mjs` → 00:08:15–00:08:43（vis2；A3/A4/A5 全部成功，rc=0）。之后按 Lead 队列由 perf 接手。
- 初版锁释放只 rmdir 未删 owner.txt，导致锁目录残留 stale（perf 清理后接手）；已修正为 rm owner.txt + rmdir，并写入 `logs/lock.log`。
- 临时 profile 清理：约 323 MB（3 个目录）+ A3 自清 150,676,012 B；`tmp/` 已移除。详见 CLEANUP-LOG。
- `tmp/` 已无；REPORT.md 已写好。

## 请 Lead 决定

- 是否把本线读数登记进 v2.23 账本（新默认 0710984e 的 A1/A6/A7/A3/A4/A5 证据；叶状态/分数不变，指数不变）；本线未写账本。
