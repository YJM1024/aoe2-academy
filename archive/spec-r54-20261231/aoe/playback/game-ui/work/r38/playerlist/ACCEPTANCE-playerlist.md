# 《右侧玩家列表（playerlist）逻辑一致性验收单》

## 0. 抬头

- 日期：2026-12-27（Asia/Shanghai）
- 对象：R38 玩家列表候选（`playback/game-ui/work/r38/playerlist/cand/`），基线 R37-MERGE2（public/app.js sha256 `b4812c6d6bc71f0c67b65bca46e5cfedc2c2e38e36f5e74330a93776a39659bd`）
- 被测哈希：cand/app.js sha256 `c16e7b9052debbc9704117622117473c25193a3426032336263bc7e82d2b7864`；与 public 仅 `app.js` 不同，另新增 `cand/ui-player/` 11 张原版图标（`player_blue/red/green/yellow/cyan/purple/grey/orange/pink/lightblue/lightyellow.png`）
- 地位：逻辑一致性验收材料；**不晋升，随 R38 合并评估**；评分变化仅作记录，不属于本验收单门槛。未改 public，未启动原版游戏，未提交 git。

## 1. 验收结论

按项目两步验收口径，本对象逻辑一致性结论为**部分通过**：已经在默认路径实现并有原版依据的部分——底板的九片素材与九片法、玩家色方块的原版图标素材、文字颜色取自原版界面颜色定义、每行的名字与「分数/上限」内容、队伍与分数排序、上限取队伍平均分向下取整、文明徽与时代徽位置——与参考帧和原版数据一致；仍属未证边界的项（底板矩形尺寸、行高 s9 的来源、玩家数上限函数、"Icon" 替换、状态图标与进度条、玩家色取用点）如实列为后续工作项，候选未用拟合值补写。表现差异（底板透明度、字体尺寸与字形渲染）归第二步精确对比，仅记录，不阻断本步结论。

## 2. 逐条验收

| # | 规范规则（编号 + 陈述） | 原版依据（引擎函数 / 数据字段 / 资源定义） | 实现位置（cand/app.js） | 适用条件与范围 | 逻辑结论 | 已证 / 未证边界 |
|---|---|---|---|---|---|---|
| 1 | HUD-F-07-01：背景九片 `BlackPanel_*` 400×400 @ BottomRight(3840,1800) | `widgetui/scorepanel.json` Background Surround；R28 九宫格（app.js:178） | `SCL_PANEL` 174、`sclPanelImages` 2213、`drawSclPanel` 2221 | 默认路径（`?scorelist=0` 关） | 部分 | 已证：素材与九片法；**未证：矩形尺寸**（JSON 200×200 与实拍 356×213 矛盾，见 §4-1） |
| 2 | 每行玩家色方块取原版玩家色图标 | `widgetui/textures/ingame/icons/player_<colour>.png` 42×42 | 2243–2244、2295、`SCL_ICON` 170 | 默认 | 一致（素材） | 已证：素材来源；未证：绘制尺寸 20×20 沿旧 SB.block+1（实拍约 20px） |
| 3 | 行色取 `UIColors.json` 各玩家色 `Text` | `playback/ui/logs/ui-colors.json`（源 sha256 6cb8c4f9…） | `SCL_TEXT` 169 | 默认 | 一致（色彩定义） | 已证：色值逐字节一致；未证：绘制函数取色调用点 |
| 4 | HUD-F-07-05/06：名字与「分数/上限」，右对齐右缘；上限取队伍平均分 | 反汇编 0x103636160；参考帧 01 帧 1425 逐行数值一致（队1 11604、队2 5962） | `scoreboardRows` 2194、`drawScoreList` 2227–2255、`SB` 2177 | 默认 | 一致（内容与排序） | 已证：数值、行序与参考帧一致 |
| 5 | 方块内黑字玩家号、名字与分数同色 | 参考帧 01/09/18 实拍 | 2245–2247 | 默认 | 一致（表现层） | 实拍核对 |
| 6 | HUD-F-07-06：文明徽、时代徽在行右端 | 参考帧；`/ui-afri/civ/<slug>.png`、`/ui-afri/age-N.png`（widgetui 80×80） | 2251–2252 | 默认 | 一致（沿用旧实现） | 实拍位置一致 |
| 7 | 出局/投降行色删除线 | 反汇编（从方块左侧到 x=1864） | 2253、`SB.strike` 2177 | 默认 | 未证（运行期） | 本场 3 帧无出局行，未核对 |
| 8 | HUD-F-07-03：行高/行间距公式与 s9 | 反汇编公式已证；s9 赋值点未找到 | 沿用 `SB.top=694/pitch=24` | 默认 | 未实现（公式） | 候选保留旧固定值，不作为已证 |
| 9 | HUD-F-07-05：玩家号 ≥ 玩家总数跳过 | 函数语义未解 | `k>=1` | 默认 | 未证 | — |
| 10 | HUD-F-07-06："Icon" 替换、年龄图标首位、状态图标；HUD-F-07-07 双进度条 | 反汇编有，但数据源无对应字段 | 未实现 | — | 未实现 | 不臆造 |
| 11 | Font3/48→24px | SPEC-FINAL §1.7 HUD-F-07-02 | 沿用旧 bucket 26/22/20 | 默认 | 未实现 | 保留旧值，列为 §4-6 |

## 3. 验证方法（可重跑）

1. 静态核对：`grep -n "SCORELIST\|drawScoreList\|SCL_TEXT\|SCL_ICON" cand/app.js`；`node --check cand/app.js`；`diff -rq ../../../public cand`。
2. 规则级自测：`node scripts/capture.mjs --ids hd-01,hd-09,hd-18 --variants cand --out results/capture-cand-3.json`（headless，经 transport 快照服务；帧 1425 / 6306 / 7413，`ready=true`，无控制台错误）。
3. 回归对比（仅记录）：`verification/pixel-baseline/measure_ssim.py` 对 ROI (1560,684)-(1916,892) 计算；原始值 `results/score-playerlist.json`。
4. 重跑：同上命令，基线目录 `work/r37/merge2/shots/cand/`。

## 4. 未证边界与后续工作项

| # | 未证事项 | 现状 | 获取途径 | 是否阻塞 |
|---|---|---|---|---|
| 1 | 底板矩形尺寸（JSON 400×400 与实拍 356×213 差 156px） | 规范未解；候选按实拍 1564,683,356×213 | ScorePanel 控件创建/布局函数找矩形或九片约束 | 否（已以实拍尺寸实现） |
| 2 | 行步进 s9 的来源 | 规范未解 | 反汇编 s9 赋值点 | 否 |
| 3 | 玩家数上限函数语义 | 规范未解 | 同 SPEC §3 分数榜 | 否 |
| 4 | "Icon" 替换、状态图标、双进度条 | 数据无字段 | 需运行期状态 | 否 |
| 5 | 玩家色取用点 | 未找到直接调用证据 | 反汇编取色/材质调用点 | 否 |
| 6 | 字体 Font3/48→24px | 旧 bucket 拟合 | 字形测宽 | 否 |
| 7 | 出局删除线运行期 | 本场无出局行 | 选有出局帧 | 否 |

## 5. 表现差异记录（不计门槛）

| 指标 | 基线 | 候选 | 说明 |
|---|---|---|---|
| hd-01 玩家列表 ROI luma SSIM | 0.1414 | 0.3503 | 差异为逻辑一致但表现不同（底板透明度/色偏、字体、字形渲染），不构成调参理由，也不改变本单结论 |
| hd-09 玩家列表 ROI luma SSIM | 0.1133 | 0.3045 | 同上 |
| hd-18 玩家列表 ROI luma SSIM | 0.1575 | 0.3460 | 同上 |

## 6. 状态与交接

- 候选保持原样，未并入 `public/`；回退开关 `?scorelist=0`（旧默认：不画列表）、`?oldsb=1`（旧拟合对照）。
- 哈希见 §0；详细报告 `work/r38/playerlist/REPORT.md`；评分 `results/score-playerlist.json`；抓图记录 `results/capture-cand-3.json`。
- 台账待办：建议 Lead 在合并 R38 时同步更新 `work/r38/logic-audit/tracks/hud-menus-overlays.tsv` 的 HUD-F-07 各行（本单未改该文件）。
