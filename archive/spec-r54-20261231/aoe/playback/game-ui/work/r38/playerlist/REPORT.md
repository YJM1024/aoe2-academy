# R38 右侧玩家列表（playerlist）：原版逻辑实现候选

日期：2026-12-27　执行：r38-playerlist　工作目录：`playback/game-ui/work/r38/playerlist/`
性质：候选实现 + 自测。未改动 `playback/game-ui/public/`，未启动原版游戏，未提交 git。基线为 R37-MERGE2（public/app.js sha256 `b4812c6d…a39659bd`）。

## 一、对外结论

右侧玩家列表的默认画面已经补上：八行玩家按队伍与分数排序，每行有玩家色方块、玩家名与「分数／上限」、文明徽与时代徽，分数上限取全队平均分向下取整。方块用的是游戏自带的玩家色图标，文字颜色取游戏自带的界面颜色定义，底板用游戏自带的黑色面板九片素材。仍有若干规则未取得原版依据（行高公式、玩家数上限、"Icon" 替换、状态图标与进度条），这些部分如实标为未证，未用拟合值补写。逻辑一致性验收按「部分通过（已实现且有依据的部分一致，其余列未证）」处理。

## 二、已证依据与实现对照

| # | 规则 / 事实 | 原版依据 | 实现位置（cand/app.js） | 结论 |
|---|---|---|---|---|
| 1 | 背景九片：`BlackPanel_*`（片源 22×22 → 1080p 角 11px） | `widgetui/scorepanel.json` Background Surround；R28 九宫格（app.js:178 起 r28NineSlice） | `sclPanelImages` 2213、`drawSclPanel` 2221、`SCL_PANEL` 174 | 素材与九片法已证；**矩形尺寸未证**：JSON 为 400×400 @ BottomRight(3840,1800)=1080p 的 (1720,700,200,200)，与实拍暗底 x1564..1918、y683..896（356×213）不符。候选以实拍尺寸为准（见 §四-1）。 |
| 2 | 玩家色方块取原版玩家色图标 | 素材 `widgetui/textures/ingame/icons/player_<colour>.png`（42×42，11 色，已复制到 `cand/ui-player/`） | 2243–2244、2295；`SCL_ICON` 170 | 素材来源已证；绘制尺寸 20×20 沿用旧 SB.block+1（实拍色块约 20px，位置由右对齐推导）。 |
| 3 | 文字颜色取 `widgetui/UIColors.json` 各玩家色 `Text` | `playback/ui/logs/ui-colors.json`（source=widgetui/UIColors.json，sha256 6cb8c4f9…）：Blue [110,166,235]、Red [255,100,100]、Green [0,255,0]、Yellow [255,255,0]、Aqua [0,255,225]、Purple [241,108,232]、Grey [172,172,172]、Orange [255,180,21]、White [232,238,255] | `SCL_TEXT` 169 | 色值与原版定义逐字节一致（旧 `SB_TEXT` 为参考图取样，已不用于默认路径）。 |
| 4 | 行内容：玩家名 + `: 分数/上限`，右对齐到右缘 x=1857；上限 = floor(队伍平均分) | 反汇编 0x103636160（SPEC-FINAL §1.7 HUD-F-07-02/05/06）；参考帧 01 帧 1425：队1 分母 11604、队2 分母 5962，`hud-players` 帧 1425 队均值 floor 一致；行序 3,2,4,1,8,6,5,7 与「队伍升序→分数降序」一致 | `drawScoreList` 2227–2255、`scoreboardRows` 2194、`teamOf` 2187、`SB.right/gap` 2177 | 内容与排序已与参考帧逐行核对一致。 |
| 5 | 玩家色方块与名字/分数同色、黑字玩家号在方块内 | 参考帧 01/09/18 实拍（玩家色填块、黑字号码） | 2245–2247 | 与实拍一致（表现层）。 |
| 6 | 文明徽与时代徽（原 classics 圆徽 + age-N） | 参考帧各行右端两枚盾；旧实现已用 `/ui-afri/civ/<slug>.png`、`/ui-afri/age-N.png` | 2251–2252 | 沿用旧实现，与实拍位置一致。 |
| 7 | 出局/投降删除线 | 反汇编从方块左侧画到 x=1864 | 2253、`SB.strike` 2177 | 旧逻辑沿用；本场 3 帧未见出局行，未做运行期核对。 |

## 三、自测

- 语法：`node --check cand/app.js` 通过；候选与基线 diff 仅 `cand/app.js` 不同 + 新增 `cand/ui-player/` 11 张原版图标；`index.html`、`app.css` 与 public 相同（index.html:63-66 的 `#score-panel` 容器与注释原样保留）。
- 运行：`node scripts/capture.mjs --ids hd-01,hd-09,hd-18 --variants cand --out results/capture-cand-3.json`。三帧均为真实帧（1425 / 6306 / 7413），`ready=true`，无异常、无控制台错误；成图存 `shots/cand/cand-hd-{01,09,18}.png`，对照裁图存 `shots/compare/`。
- 视觉核对：hd-01 暗底范围、八行顺序（3 拉登甲亮、2 伊萨克·科穆宁、4 亨利三世、1 狄纳欧、8 瓦斯科·达·伽马、6 亚瓦尔·瓦卡克、5 狄阿谩、7 乐进）、名字与分数、颜色、图标均与 `playback/reference/game/01-opening-hud-world072s.png` 对应。
- 回归评分（仅记录，不计逻辑门槛）：ROI (1560,684)-(1916,892)，`verification/pixel-baseline/measure_ssim.py`：

| 帧 | 基线 luma SSIM | 候选 luma SSIM | 基线 rgb SSIM | 候选 rgb SSIM | 候选 MAE(luma) |
|---|---|---|---|---|---|
| hd-01 | 0.1414 | 0.3503 | 0.1530 | 0.3720 | 36.01 |
| hd-09 | 0.1133 | 0.3045 | 0.1224 | 0.3201 | 42.90 |
| hd-18 | 0.1575 | 0.3460 | 0.1654 | 0.3680 | 33.80 |

原始值见 `results/score-playerlist.json`（评分框 y 上限 892 略短于候选底板底边 896，属记录口径）。分数仍低的原因：底板透明度/色偏对照实拍、文字字号与字重沿用旧 SB 的拟合 bucket（26/22/20，非 Font3/48→24px）、字形渲染差异。这些属表现差异，归第二步精确对比，不据此调参。

## 四、未证边界与后续工作项

1. **底板矩形尺寸**：JSON 的 400×400/右下 (3840,1800) 与实拍 356×213 矛盾（差 156px）。候选按实拍 1564,683,356×213 设置；这属于对实拍几何的采用而非引擎依据，需在 ScorePanel 控件创建/布局函数中找实际写入的矩形或九片约束。
2. **行高/行步进 s9 来源**：反汇编公式已有（HUD-F-07-03），s9 赋值点未找到；候选沿用旧 `SB.top=694/pitch=24`。
3. **玩家数上限**（玩家号 ≥ 玩家总数跳过）的函数语义未解；候选沿用 `k>=1`。
4. **"Icon" 名字替换**、**状态图标**（EyeIcon/MPIcon*/ScorePanelRelic/Wonder-Relic-Ruins）、**两支进度条**（HUD-F-07-06/07）未实现：状态字段在 `hud-players` 数据中没有对应列，不臆造。
5. **玩家色取用点**未找到直接调用证据；候选以 `UIColors.json` 的 Text 色替代旧取样色，属色彩定义来源已证、取用点未证。
6. **字体**：SPEC 的 Font3/48→24px 与旧 SB 的 bucket 未统一，候选未改字体参数；缺原版字形测宽时保持旧值。
7. **出局删除线**未在运行期核对（本场 3 帧无出局行）。

## 五、状态与交接

- `cand/` 可直接作为 R38 合并候选（仅 app.js 与新增 ui-player 目录相对 public 变化）。**回退开关**：`?scorelist=0` 恢复「不画玩家列表」的旧默认；`?oldsb=1` 仍为旧拟合版本对照。默认路径无需参数。
- `playback/game-ui/public/` 未改；`public/app.js.orig`（旧文件，12-24 存在）未动。
- 未启动原版游戏，未提交 git。建议并入 R37-MERGE2 主线后重跑 W5 全量评分确认 HUD union 变化。
- 收尾清理已记 `playback/game-ui/work/CLEANUP-LOG.md`：删除 `tmp/chrome` 配置缓存等约 8.5 MB，保留 `cand/ scripts/ results/ shots/ logs/ REPORT.md ACCEPTANCE-playerlist.md`。
