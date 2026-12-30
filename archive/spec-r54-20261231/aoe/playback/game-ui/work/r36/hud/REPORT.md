# R36-HUD 差距分解与候选实现报告

日期：2026-12-27　执行：r36-hud（子智能体）　工作目录：`playback/game-ui/work/r36/hud/`
性质：分析 + 候选实现（仅写入本工作目录；未改 `public/`、未提交 `.git`、未删任何文件、未启动游戏）。

## 一、结论摘要

1. 当前默认（快照 `snap/base`，app.js 9350b540…）在 18 个参考帧上的 HUD 合并 SSIM 均值为 **0.45089**（亮度）、全屏 0.52986、世界区 0.54280。HUD 是整屏差距的主要来源，且差距高度集中在少数几块：**事件日志、右侧玩家列表、小地图、底部中央记录面板**，四块合计占全部 HUD 亮度误差的约 84.5%。
2. 本次提出 3 个候选，全部做了 18 帧同环境抓图与评分：
   - **候选 A（记录面板文字层级）**：让被覆盖的记录面板文字显现。实测 SSIM 反向下降（0.45089 → 0.44203），**否决并归档为负结果**，根因是当前文字字形、列位与参考差异大。
   - **候选 B（观看玩家行重绘）**：把左下角"观看玩家"下拉行按参考帧重画（玩家色序号方块 + 深色名字墨字）。HUD 0.45089 → **0.45217**，左下控件区 0.62205 → 0.63769，观看行诊断区 0.5555 → 0.7729。**通过**。
   - **候选 C（B + 战雾默认勾选 + "全部可视"用词）**：HUD 0.45089 → **0.45233**，左下控件区 0.62205 → 0.63958，战雾勾选框诊断区 0.5210 → 0.6602。**通过，为本次推荐候选**。
3. 三个候选的改动均只落在左下控件区（像素差异外溢 0、世界区差异 0），不触碰世界渲染与后处理；18 帧抓图 0 异常、0 控制台错误、0 网络失败。

## 二、差距分解（当前默认，18 帧均值）

| 区域 | 亮度 SSIM | 占 HUD 亮度误差比重 |
|---|---|---|
| 顶栏（资源/时钟/时代/按钮） | 0.7498 | 小 |
| 左上闲置图标条 | 0.3577 | 5.5% |
| 左上事件日志 | 0.3342 | 29.3% |
| 左下回放控件 | 0.6221 | 6.1% |
| 底部中央记录面板 | 0.6488 | 14.1% |
| 底部中央条 | 0.5481 | 4.0% |
| 右侧玩家列表 | 0.1301 | 20.6% |
| 小地图 | 0.1758 | 20.5% |

误差占比按面积加权计算。逐帧 HUD SSIM 在 0.4130–0.4644 之间，波动小，说明是系统性的素材/布局/文本差异，不是个别帧噪声。

目视核对（参考 vs 当前，18 帧一致的静态特征）：
- 右侧玩家列表：参考有 8 行（玩家色块、序号、文明圆徽、时代徽、名字、分数），我方完全未画（默认关闭）。
- 小地图：参考为菱形旋转地图、玩家色点、白色视框与四角圆钮（左下为地球图标、右下为日出图标）；我方为方形地图、色点分布不同、左下/右下圆钮误用金币与太阳图标素材。
- 事件日志：参考为白字系统消息列表（"--磨坊已建造--"等），我方为彩色事件文本且内容不同；聊天框参考为彩色玩家名+白字，我方首行有折行错位。
- 底部中央记录面板：参考表头（得分/得分总计/军事/经济/科技/社会）、8 行行首徽记（年龄方徽、文明圆徽、队伍盾牌、序号色块）与名字数值；我方文字被背景层覆盖，行首只有色块与灰圆徽。
- 左上闲置图标条：参考有当时闲置村民/军队等图标块，我方未画；规范数据中无该控件定义。
- 左下控件区：参考"观看"行为羊皮纸下拉条 + 蓝色序号方块 + 深色名字；参考四复选框中第二项"战雾"恒为红勾、第三项文字为"全部可视"；我方显示"观看：P1 狄纳欧"白字、全未勾选、"全部可见"。

后处理无关性：当前默认后处理只在世界地图画布上执行，HUD 为 DOM 与独立文本层（`#hudtext`），不受其影响（源码路径核对）。本次候选也只改 DOM/CSS/文本层，世界区像素差异为 0。

## 三、候选 A：记录面板文字层级（已否决）

- 改动：`app.css` 中 `#record-table` 的 `z-index` 由 8 改为 6（背景层移到共享文字层 `#hudtext`(z7) 之下）。
- 目的：记录面板文字（`drawRecordTable` 写在 `#hudtext` 上）本来被面板背景（z8）盖住，改层级后表头、名字、数值出现。
- 实测：HUD 0.45089 → 0.44203（各 18 帧全部为负），底部中央面板 0.6488 → 0.6058；`bc_head` 0.6904→0.6647、`bc_rows` 0.6086→0.5578、`bc_leftcol` 0.2999→0.1639、`bc_numbers` 0.6681→0.6338。
- 判断：**不晋升**。文字虽然显现，但当前文字渲染的字形、字号、列位与参考深色细字差距大，被遮挡时的均匀浅色背景反而更接近参考的整体统计。要提升该区必须先把文字渲染做到参考水平（需要原版字体渲染依据），而不是只改层级。候选文件与截图保留在 `results/candA/`、`shots/new/c-new-*.png`、评分 `results/r36-score-candA.json`。

## 四、候选 B 与候选 C：左下回放控件区（推荐）

### 4.1 依据

参考帧 18 张在左下控件区的下列特征完全一致（逐帧像素核对）：
1. 观看玩家行（x22..194，y922..943）：左侧为玩家色序号方块（蓝底"1"），名字为深色墨字，无"观看：P1"字样。
2. "战雾"复选框（第二项）在 18/18 帧均为红勾（`RecordedGameCheckboxCheckedNormal`），其余三项未勾选。
3. 第三项文字为"全部可视"。
4. 原版控件定义（`commandpanel.json` / `widgetui-replaybuttons.json`）：`WatchPlayer` 下拉框由 `DropDownLeft/Mid/RightValueNormal` + `DropDownButtonClosedNormal` 组成；复选框状态素材为 `RecordedGameCheckbox{Checked,Unchecked}{Normal,Hover}`。

### 4.2 实现

- `index.html`：`#watch-player` 保留三片式下拉素材与下拉按钮；新增序号方块 `<i id="watch-rank">`，名字 `<b id="watch-name">`（白字标签"观看：P1 …"去除，文字改由文本层绘制）。
- `app.css`：`#watch-rank` 绝对定位在 x13,y3（15×15）玩家色渐变方块；`#watch-name` 保留在 DOM 供读屏与状态使用但像素隐藏（透明、零尺寸、`overflow:hidden`）。
- `app.js` `drawHudText()`：在 `#hudtext` 上以原版文本层绘制序号（黑色，14px，x40/基线937）与玩家名（深棕 `#5d3e36`，13px，x76/基线937，宽限 88px）。位置与字号沿用 R27 在同一参考上的实测结论，未做新拟合。
- `app.js`：`ST.r30Checks.fogofwar.checked` 默认改为 `true`（跳转后用户仍可点击切换）；`index.html` 第三项文案改为"全部可视"。
- 未改：顶部、日志、小地图、玩家列表、记录面板、世界与后处理全部不动。

### 4.3 实测（18 帧均值，同环境先基线后候选）

| 指标 | 基线 old | 候选 B | 候选 C（推荐） |
|---|---|---|---|
| HUD 合并亮度 SSIM | 0.45089 | 0.45217 (+0.00128) | **0.45233**(+0.00144) |
| HUD 合并 RGB SSIM | 0.45349 | 0.45481 | 0.45496 |
| HUD 平均亮度误差 | 36.234 | 36.140 | 36.127 |
| 全屏亮度 SSIM | 0.52986 | 0.53024 | 0.53029 |
| 世界区亮度 SSIM | 0.54280 | 0.54280 | 0.54280 |
| 左下控件区 SSIM | 0.62205 | 0.63769 (+0.01564) | **0.63958**(+0.01753) |
| 观看玩家行诊断区 | 0.5555 | 0.7729 | 0.7729 |
| 战雾勾选框诊断区 | 0.5210 | 0.5210 | 0.6602 |
| "全部可见/可视"文字诊断区 | 0.2387 | 0.2387 | 0.2414 |

- 候选 C 在 18/18 帧的 HUD 与左下控件区均为正向提升；无任何帧下降。
- 差异范围：候选 C 与基线逐像素差异包围盒 x24..155、y925..996，全部位于 `bottomleft_controls` 区（0,884,256,1080）之内；`outside_hud_px=0`、`world_roi_changed_px=0`。
- 自测：18 帧抓图（`results/r36-capture-candC.json`）全部就绪，播放/暂停状态按规格切换正常，0 网络失败、0 异常、0 控制台错误；`node --check` 通过；抓图校验磁盘与传输字节一致。

### 4.4 文件与回退

- 候选 C 文件：`snap/cand/{app.js,app.css,index.html}`（其余文件与 `snap/base` 相同，`ui-fonts.js` 哈希一致）。
- 补丁：`results/candC/{app.js.diff,app.css.diff,index.html.diff}`（相对基线的统一 diff）；候选 B 原样保存在 `results/candB/`。
- 哈希清单：`results/sha256-manifest.txt`（基线 3 文件 + 候选 4 文件）；候选 C：app.js `cb10be6d…`、app.css `8c4cb97c…`、index.html `8e24cd99…`。
- 回退：用 `snap/base` 的三文件覆盖运行目录对应文件即可完全回到基线；或按 diff 反向应用。没有任何全局状态或数据被改写。
- 复现：`node scripts/capture.mjs --variants old --out results/r36-capture-base.json --file-prefix b-`（基线）与 `--variants new --out results/r36-capture-candC.json --file-prefix e-`（候选），再用 `.venv-mac/bin/python3 scripts/score2.py --shot "old:shots/proxy-old:b-old" --shot "candC:shots/new:e-new" --out results/r36-score-candC.json`。

## 五、未处理项与后续建议（均无引擎依据，本次不做）

1. 右侧玩家列表：参考存在 8 行面板；默认关闭是此前决定，需要原版控件定义与素材核对后再恢复，不能直接打开旧版。
2. 小地图：菱形旋转、色点布局、视框与四角圆钮（地球/日出图标）需引擎侧规则与素材依据。
3. 事件日志与聊天：文本来源、字体与颜色需与参考逐条核对后再动；首行折行问题需修文本排版而非拟合。
4. 记录面板文字：需先还原原版字体渲染（字形、字号、基线、列位），仅改层级会让 SSIM 下降（见第三节）。
5. 闲置图标条：规范数据中无控件定义，暂不实现。
6. 左下控件区剩余的"查看锁定/演示循环/传输按钮"等已由 R28/R30 按 JSON 落实，本次未改；如要进一步，需对参考逐控件核对状态素材（例如播放时暂停键应为 Hover/Active 面的问题）。
7. 本次"全部可视"与战雾默认勾选在此前 R28 试过并因合并指标微小负向被否；本次在 18 帧上两项单独与合计均为正向（`bl_label3` 0.2387→0.2414 提升有限）。建议按参考事实保留，但需 Lead 知晓其与此前记录的差异。

## 六、本次决定记录

- 候选 A 不进默认：SSIM 负向，保留为负结果与后续文字渲染的依据。
- 推荐候选 C 进默认：全部改动有参考帧与 JSON 依据，18 帧全正向，差异不外溢。
- 所有候选只在本工作目录；是否并入 `public/` 由 Lead 决定。

---

# 补充一（2026-12-27 13:20）：门禁自测、圆钮证据补查、字形来源确认

## A. 门禁自测（候选 C 已补齐）

1. 18 帧抓图：`results/r36-capture-candC.json`（ok=true，18 条记录；网络 0 失败、0 异常、0 控制台错误；服务端下发的 app.js 字节哈希与磁盘一致）。
2. 功能自测：`scripts/smoke-candC.mjs` → `results/r36-smoke-candC.json`，全部 10 项断言通过：
   - 观看行：名字文本为"狄纳欧"、序号为"1"、像素文本行不再含"观看"字样；序号方块位于 (35.5,925) 15×15；
   - 四复选框初始状态：仅战雾为勾选态（aria-pressed=true，素材 `RecordedGameCheckboxCheckedNormal.png`），其余三项未勾选；第三项文本与 aria 均为"全部可视"；
   - 真实点击战雾复选框：先切为未勾选（aria-pressed=false，素材 `RecordedGameCheckboxUncheckedNormal.png`），再点回勾选（aria-pressed=true，素材 Checked），状态切换正常；
   - 真实点击播放/暂停按钮：播放后 playing=true、暂停后 playing=false，往返正常，无错误。
3. 已复核：`results/candC/{app.js,app.css,index.html}` 与 `snap/cand/` 对应三文件逐字节一致（sha256 如上）；`diff -rq snap/base snap/cand` 仅报告这三个文件不同。`node --check snap/cand/app.js` 通过。

## B. 圆钮矛盾：已查规范与原始导出，仍不能定论

查明的事实：
- 原始控件定义 `widgetui-mappanel.json`（小地图面板 `Base` 的四个 Button）：
  - ButtonFlare（左上，设计 (185,129)，即 1080p 约 (1564.75,920.25)）：Normal `MinimapFlareNormal`（星空/星爆圆徽）。
  - ButtonPlayer（右上，设计 (776,129)）：Normal `MinimapPlayerStatsNormal`（红蓝白旗帜圆徽）。
  - ButtonFilter（右下，设计 (776,318)）：Normal `MinimapFilterEconomyNormal`（金币堆圆徽）。
  - ButtonColor（左下，设计 (185,318)）：Normal `MinimapFilterEconomyNormal`（与 ButtonFilter 同图，金币堆）。
- `widgetui-replaybuttons.json` / `widgetui-commandpanel.json` 的 ButtonSwitchStatView（左下回放按钮行，1080p (207.5,929) 40×40）：Normal `MinimapFilterAllNormal`（橙黄日落圆徽）。这正是参考帧左下 40px 那个位置画的图标（18 帧一致；与参考整屏画面吻合）。
- 说明：旧编号里说的"左下圆钮"实际是**回放行按钮行的统计视图切换键**（ButtonSwitchStatView），不是小地图的 ButtonColor；参考的该键用的确实是 `MinimapFilterAllNormal`（日落），与 JSON 一致，**此处无矛盾**。
- 真正与参考不符的是小地图四个角钮：参考 18 帧像素对照（与四个素材的 24×24 内区 MSE 最近）显示——左上=Flare（星空）、右上=PlayerStats（旗帜）、右下=FilterAll（日落）、左下=蓝绿地球。而 JSON 的 ButtonFilter 定义指向 `MinimapFilterEconomyNormal`（金币），ButtonColor 也指向 `MinimapFilterEconomyNormal`。**右下位置被 JSON 配成金币图，参考是日落；左下位置在导出的素材里没有任何地球图。**
- 素材导出全量核验：`playback/ui/extracted/MANIFEST.json` 显示原 `widgetui/materials.json` 共 4555 条，本次导出只含被 panel JSON 引用到的 255 条（248 张已拷贝 PNG + 3 个颜色材质 + 4 个缺失）。原始 `materials.json` 副本（`playback/game-ui/work/w3-mainmenu-trial/ref-assets/materials.json`）里 Minimap 系列共 31 个名字：FilterAll/FilterEconomy/FilterMilitary/Flare/FlareHelp/ColorFull/ColorGreyscale/ColorNoTera/PlayerStats 各 3 态左右；**没有名字含 Globe/World/Earth 的地球图标材料**。
- 综合判断：小地图右下（Filter）在参考中是 `MinimapFilterAllNormal` 的日落图，JSON 的 `MinimapFilterEconomyNormal` 与它不符；ButtonColor 指向同一个金币图，更可能是导出/映射本身有误或原版运行期会另换。这个"JSON 指向金币图、参考是日落/地球"的矛盾**仍无定论**，需要从原始游戏运行时或更完整的 widgetui 版本再取证。证据缺口：缺原版运行期该面板实际绑定的材质（JSON 只能说明静态声明）；缺地球图标素材（可能来自未导出的其他素材或运行期生成）；缺 ButtonFilter/ButtonColor 的点击音与 Help 键对应关系。

## C. 候选 C 的字形来源与风险（确认）

- 候选 C 新增绘制的两行（序号与玩家名）使用 `drawText → rawText → tintedGlyph`，字形来自 `data/font-msdf-mini.png/.json`（由 `playback/game-ui/scripts/bake-font.py` 从原版 `combined_*.png` 六页多通道距离场图集按各字号桶预烘焙的位图），**不是浏览器系统字体，也不是手绘图形**。13/14 号桶里"狄纳欧"与数字均已烤入。
- 风险一：这是"预烘焙位图"路线，不同于原版运行期的实时 MSDF 采样。烘焙参数 gamma 0.85 是当时为观感加的（README 载明"略加粗"），属于近似，不是原版字体渲染的程序化依据；在候选 C 的对比里名字墨迹范围为 (74,929)-(149,943) 与参考一致，但笔画粗细/边缘锐度仍可见差别。
- 风险二：字体来自 `combined`（"FontIndex 2 的归属未定"，UI README §3.2/§3.4），这是原版图集本身，但用哪一个 FontIndex 给这对文字尚无引擎调用点证据。
- 风险三：状态类标签（四个复选框的行内文字"查看锁定/战雾/全部可视/演示循环"）是 DOM 文本节点、`font-family: inherit`（body 的 Palatino/Book Antiqua/KaiTi/STKaiti/SimSun/NSimSun/Microsoft YaHei 叠栈），**不是 MSDF 画布字**；这是既有默认实现，候选 C 只改了其中一项的文案（"全部可见"→"全部可视"），未改其字形机制。若这两处对比度或字形有差异，属此原因。
- 风险四：序号方块是 CSS 渐变 + 边框模拟（颜色由 R19 计分板色板 R19_RTCOL '#405bff' 与既有 CSS 渐变给出），不是原版序号框素材——原始导出中没有独立的"序号方块"材质，其形状/高光/边框是否为原版渲染同样缺少依据。

## B 补记（13:20）
- 全量 `materials.json` 4555 条里，名字含 globe/earth/sphere/world 的只有 `IconEarth` 与 `IconRandomRealWorldMap`，两者属 `mapicons` 图集、未被本次导出的任何 panel JSON 引用、也未导出为 PNG。`IconEarth` 只是"可能是地球图标"的一条线索，无法确认它就是小地图左下角那个圆钮；需要原版运行期绑定关系或补充导出后再定。其余结论不变。
