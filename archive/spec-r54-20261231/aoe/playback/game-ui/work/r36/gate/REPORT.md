# R36 门禁验收报告（r36-gate）

日期：2026-12-27（CST）· 工作目录：`playback/game-ui/work/r36/gate/`（以下相对本目录）
写入范围：仅本目录与 `work/r36/menus-review/`（追加的 menus 候选独立复核）；未改 `public/`，未删除文件，未提交 git。`public/` 与 `snap/` 的 4 个关键文件逐字节一致（见 §1）。

被测对象：当前生产默认 `playback/game-ui/public/`（R35 controls 晋升后的版本）与冻结快照 `snap/`（rsync 自 public）。

## 一、结论

当前 production 默认与 R35 晋升后的快照一致，行为、规则、交互、统计页、世界 HUD 分数均在可接受范围；世界画面（含色彩管线 GL 路径）与晋升前逐像素一致，差异只在 R35-controls 带来的小地图玩家色。门禁通过（附 5 条旧断言不适用说明）。menus 候选独立复核建议 **promote**（附 MEN-06 默认开关需 lead 定夺）。

## 二、被测版本

| 文件 | sha256 前 16 位 | 字节 |
|---|---|---|
| app.js | 9350b540a50dd72c | 349670 |
| app.css | 5308ad1fddcc7088 | 27750 |
| index.html | 9c92e39a100cf2b5 | 19125 |
| colorlight.js | 705f9badc3ec00da | 32265 |
| audio-game-music.js | 2ed40c3e112fc2a3 | 21315 |
| ui-fonts.js | 10f6f4ed3a24eed1 | 14378 |

C3 报告 `c3/results/report.json` 中 snapshotHashes 与 publicHashes 全部相等。world-hud 抓取 `world-hud/results/r36-capture.json`：base = `work/r34/verify/snap`（app 2a1092c7，R34 默认）；cand = `snap/`（app 9350b540，当前 public）；servedAppMatchesDisk=true。

## 三、结果总表

| 检查 | 结果 | 说明 |
|---|---|---|
| 语法与烟测 smoke（26 项） | 24 PASS / 1 FAIL / 1 N/A | FAIL 为 `REAL KEY ArrowRight 10→11`，测试竞态：按键后立即读 dataFrame 得到 10，最终帧 11 正确；`probe-step-r36` 独立复测 6/6 步立即正确、稳定 1–2 ms。见 §4 |
| 规则 rules（35 项） | 34 PASS / 0 FAIL / 1 N/A | N/A 为 CAM-15 数值探针（仅源码文本检查） |
| 统一交互 C3（107 项） | 102 PASS / 5 FAIL | 5 条全为 R28-C6「默认不画选中卡」旧断言；R35-controls 起默认开启选中卡（`?ctl=0` 回退）。见 §5 |
| 世界 18 帧 HUD SSIM（当前 public vs R34 默认） | 差异只在右下小地图矩形 | full 均值 0.53027→0.52986（Δ −0.00041），world_roi 逐帧差 0；changed px 仅落在 minimap，外溢 HUD 各帧 ≤29 px，world_roi_changed_px=0。数值本身未达门槛（结构性差距，非本轮回归）。见 §6 |
| 统计页 5 标签 | 5/5 打开并加载，锚点数值达标 | 整屏 SSIM 0.983648 / 0.983301 / 0.981707 / 0.982355 / 0.983715；9/9 关键区域 ≥0.95，最小 world_timer ≈0.9731–0.9733；anchor_eligible=false（仅数值） |
| 顺序控制 ORDER（11 项） | 11 PASS / 0 FAIL | 尾帧提示、Esc、Home、Space、播放/暂停、倍速 |
| 色彩管线走 WebGL 路径 | 通过 | 启动加 `R30_GPU=1`（去掉 --disable-gpu）后 ANGLE Metal：`r33Post.path="gl"`、glReady=true、r33PostError/r33LightError=null、r34LitSprites=1614。无 GPU 开关时 glReady=false 走 2D 回退（path="2d"）。见 §7 |
| 默认开关关闭生效 | 通过 | `?colorlight=0` 关光照；`?hudfix=0` 关 HUD 修正；`?gamemusic=0` 关游戏音乐；`?mainmenu=1` 才启用主菜单。见 §7 |
| 9487 锚点全量游览 | 未重测 | 前序全量约 60 分钟，超出本轮预算（沿用 R34 结论） |
| 听感（真实扬声器）、真实 GPU 帧时 | 未测 | — |

## 四、烟测与步进

- `logs/smoke-r36.log`：SUMMARY 24/26 pass=24 fail=1 na=1。FAIL 详情 `{"k1":{"f":11,"d":10},"k2":{"f":10,"d":10}}`；N/A`default boot mainmenu is opt-in (?mainmenu=1) → disabled, CLOSED and hidden`（设计如此）。
- `results/probe-step-r36.json`：ArrowRight 连按 6 次，立即读数 frame/dataFrame 全部 11/11，settledMs 1–2 ms；ArrowLeft 10/10，3 ms。说明 FAIL 为测试脚本按键后立即取样的竞态，不是产品缺陷。
- `logs/rules-r36.log`：SUMMARY 34/35 pass=34 fail=0 na=1 ok=true。

## 五、C3 统一交互探针

`c3/results/report.json`：107 项，102 通过。分区：defaultInventory 12/12、ageBar 3/3、selectionDefault 5/9、minimap 12/12、minimapButtons 6/6、endPrompt 14/14、restoreSwitches 5/6、mainmenuOptIn 4/4、nativeOptIn 3/3、optionsOverlay 12/12、restartConfirm 11/11、statsFooter 10/10、hygiene 5/5。

5 条失败逐条：
1. `default selected state paints NO selection card: card region empty (nonEmpty=0…)`；
2. `research f5940 selected 2751: … card region EMPTY (nonEmpty=0)`；
3. `enemy barracks f7413 selected 3822: … card region EMPTY (nonEmpty=0)`；
4. `select again paints nothing (s1.digest !== baseline, nonEmpty=0)`；
5. `?selcard=1: selecting 2751 at f5940 draws the old fitted selection card (… 5064 vs default empty)`。

原因：R35-controls 已按规范把选中信息卡设为默认开（`?ctl=0` 关），并保留 `?selcard=1` 为旧完整卡（尺寸拟合不同）。这 5 条断言的是旧默认「默认不画卡」，属断言过期而非回归；其余 102 项（含 minimap 色、主菜单 opt-in、选项屏、重赛确认、统计页底栏、卫生）全部通过。

## 六、世界 18 帧与统计页

- `world-hud/results/r36-capture.json`：18 帧（hd-01..hd-18）base/cand 各抓一次，ok=true，无异常。
- `world-hud/results/r36-score.json`：full luma_ssim 均值 base 0.53027（min 0.44877 / max 0.59253）→ cand 0.52986（min 0.44858 / max 0.59204）；world_roi 均值 0.54280 不变；hud_union 0.45226→0.45089。Δ 只来自 minimap（−0.01072 luma）与 playerlist_right（+2.8e-5，系同一像素区毗邻），topbar/top_resources/top_age_time/topleft_*/bottomleft/bottomcenter/bottom_bar/world_roi Δ 全为 0。
- 逐帧差异 bbox 全在右下 [1557–1568, 891–901, 1878–1898, 1070–1080] 小地图区；changed px 5054（hd-01）至 20312（hd-18）；world_roi_changed_px=0；outside HUD px 0–29（贴近小地图边缘的 1 px 边框）。与 R35-controls 改动（小地图玩家色取 UIColors 表）一致。
- group playing：full 0.48553→0.48528（Δ −0.00026），hud 0.45688→0.45602；paused：full 0.56605→0.56553，hud 0.44855→0.44679。
- 统计页：`ssim/stats/tab{1..5}/r36-stats-tab*.json`，整屏 SSIM 见总表；`results/stats-r36.json` 记录 5 标签均 click ok、open/loaded true、rows 8、截图 `shots/stats-merge-tab1..5.png`。

## 七、WebGL 路径与开关抽查

脚本 `scripts/probe_switch.mjs --snap snap --mode <m>`（R30_GPU=1 时 harness 去掉 `--disable-gpu`），帧 1200，结果 `results/switch-*.json`、截图 `shots/switch-*.png`。

| 模式 | 关键状态 | 说明 |
|---|---|---|
| default（无 GPU 开关） | path="2d"，glReady=false，renders 11 | 无头默认无 GPU → 2D 回退路径（此前各轮同条件） |
| default-gpu（R30_GPU=1） | path="gl"，glReady=true，glLost=false，r33Post.pixels=2073600，r34LitSprites=1614，errors null/0/0 | 光照后处理在真实 WebGL2 上执行；与无 GPU 版整屏逐字节相同（MAE 0.000，maxdiff 0） |
| default-gpu + 强制 `_force2D=true` | path="2d"，r34LitSprites 仍 1614，无错误 | 强制 2D 回退可用；与默认整屏 MAE 0.559 maxdiff 26 |
| ?colorlight=0 | r33LightApplied=false，r33Post=null；世界区（340,100,1530×940）vs 默认 MAE 5.957 maxdiff 106 | 开关生效（关闭光照），画面确有差异 |
| ?hudfix=0 | HUD_FIX {on:false,top:false,bottom:false}，`#hudfix-top/bottom` hidden、display none；顶栏 MAE 18.470 maxdiff 216，底栏 MAE 16.395 maxdiff 220，世界区 MAE 0.003（451 px） | 开关只影响 HUD 上下条 |
| ?gamemusic=0 | __R33_MUSIC__.state(): enabled false, phase disabled, starts 0, ctxState null；截图 vs 默认 MAE 0.0020 maxdiff 94 | 开关关闭游戏音乐；截图差异来自帧内时间未对齐的少量像素（同 force2d 对照），不涉及画面层 |
| force2d（对默认改 _force2D 后重渲染） | path 2d，无错误；vs default-gpu MAE 0.0020 | 同帧同像素基本一致 |

结论：默认在可用 GPU 时走 WebGL2 路径，无 GPU 时自动 2D 回退，两条路径输出一致；各实验开关默认关闭且关闭后行为可证。

## 八、menus 候选独立复核（work/r36/menus-review/）

对象：`work/r36/menus/snap/`（当前 public 副本 + 3 改 1 增）。复核环境：`work/r36/menus-review/` 独立复制 tools 与 snap 软链，同深度以复用 `r30_lib` 相对路径。

1. **hash 差异只限预期文件**：对 public 与 menus/snap 全量 443/444 文件逐一比对，changed = `app.js`（+6/−1 行：mmVisibleIdx / mmItemRect / mmSetFocus / mmDraw 四处）、`index.html`（+1 行，在 options-data.js 之后加 `/mainmenu/options/hotkeys-data.js`）、`mainmenu/options/options.js`（替换，216 行差异）；added = `mainmenu/options/hotkeys-data.js`；removed 无；其余 440 文件逐字节相同。
2. **默认行为无回归**：自写默认启动探针 `tools/probe_menus_default.mjs` → `results/r36-menus-default.json`，4/4 PASS：默认启动 getMainMenuState().open=false、enabled=false；按 F10 不开主菜单；按 Esc 不开主菜单；无异常/控制台/网络错误。截图 `shots/menus-default-boot.png`。
3. **opt-in 主菜单与选项屏**：独立重跑 `tools/menus_shot.mjs r36-menus-review` → `results/r36-menus-review.json`，12/12 PASS、9 截图与候选自测截图逐字节一致：?mainmenu=1 七行 exit/stats/load/ca/options/restart/cancel；MEN-08 过滤后 4 行连续排位（rects y 414.8/457.23/499.66/542.09）且焦点在可见项；五页签（界面/图像/音频/游戏/热键）均加载，controlCount=122、assetsLoaded=true、debug {pages 5, approx 0, assets 41, loaded 41}；重新开始确认框加载正常；无 exceptions / console errors / log errors / http errors。
4. 复核环境注意：`work/r36/gate/menus-review` 深度多一级导致上游路径解析错误（timeout upstream port），复核对在 `work/r36/menus-review`（与 menus 同级）进行；此为环境问题，非候选问题。
5. **建议 promote**：两处改动范围小、可回退（回退 ② 仅还原 app.js 四处；回退 ① 还原 options.js、删 hotkeys-data.js、去 index.html 一行），证据充分。
   遗留由 lead 定夺：MEN-06 规范称主菜单默认可用，而现有门禁与默认版本以 `?mainmenu=1` 为 opt-in；候选未动该开关，两者不冲突，但若后续按规范改为默认开启，需同步调整 C3/smoke 对应断言与默认启动截图基线。

## 九、文件索引

- `results/`：smoke-r36 / rules-r36 / probe-step-r36 / stats-r36 / switch-*.json；`order/results/r28-order-control.json`；`c3/results/report.json`、`snapshot-hashes.json`；`world-hud/results/r36-capture.json`、`r36-score.json`；`ssim/stats/tab*/`。
- `shots/`：switch-*.png、stats-merge-tab*.png、r30-smoke-r36-smoke-final.png；`world-hud/shots/base|cand`。
- `logs/`：各步骤日志。
- `scripts/`：r30/r30 lib 与各探针（probe_switch.mjs、switch_diff.py、probe_menus_default.mjs、run_score.sh、diffcheck.py）。
- `../menus-review/`：tools/、results/、shots/、logs/、REPORT.md。
