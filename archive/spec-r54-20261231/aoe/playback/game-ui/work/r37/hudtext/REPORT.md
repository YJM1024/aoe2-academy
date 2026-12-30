# r37-hudtext：对局内 HUD 文字渲染盘点与记录面板候选

日期：2026-12-27　执行：r37-hudtext　工作目录：`playback/game-ui/work/r37/hudtext/`
性质：规范梳理 + 现状盘点 + 一个候选实现与 18 帧对照。未改 `public/`，未提交 git，未启动原版游戏；无头浏览器使用自建独立上游端口。

## 一、结论

1. 对局内 HUD 文字**已经全部走原版 MSDF 字体**（`#hudtext` 画布 + 预烤图集 `data/font-msdf-mini.*`），DOM 里的资源数字、时代、计时、日志、玩家列表等只是无障碍/测试用的隐藏节点（`opacity:0`）；只有 `no-msdf` 回退时才显示系统字体栈。因此「把系统字体换为原版字体」在正式路径上已不成立，真正的差距在**字形的采样呈现、行距列位、以及哪些文字该显示**。
2. 找到一项有引擎依据且可验证的缺陷：**记录面板行距**。规范 §13.2 已由引擎指令（0x102ab164c）贯通：行距 = 2×linespacer + linesize = 2×1.5 + 30 = 33 设计像素 → 16.5 屏像素；当前默认值 15.75 与 `?rtfit=1` 的 16.57 都不等于它。另有一处层级缺陷：记录面板文字画在共享文字层，却被同面板背景（z-index 8 > 7）盖住，导致默认界面看不到任何表头与数值。
3. 候选（`cand/`）：z-index 8→6 让文字显形 + 两套几何的 rowPitch 改为 16.5。
   - **默认几何（表头/名字/数值列仍为引擎 JSON 值）**：HUD 合并 SSIM 0.45089 → 0.44893（−0.00196），底部中央面板 0.64885 → 0.63934，18 帧全部为负（17 帧约 −0.0001～−0.0016，hd-18 为 −0.020）。**不晋升**。与 r36 候选 A（仅改层级，0.45089→0.44203）相比负值收窄，说明行距修正有效，但引擎列位下的文字整体仍比「被遮住的浅色底」离参考更远。
   - **参考实测几何（`?rtfit=1`，参考帧 02 量得）**：HUD 0.45211 → 0.45993（+0.00782），整屏 0.53022 → 0.53253，底部中央面板 0.65476 → 0.69273（+0.03797）；17 帧为正（+0.0087～+0.0111），hd-18 为 −0.025。诊断区：数值 0.6681→0.7283、行区 0.6173→0.6686、表头 0.6904→0.7040、左列 0.3542→0.3601。**正向，但 rtfit 几何是参考帧实测值而非引擎公式值，按 AGENTS「无引擎依据不入正式」仍属候选，只能以 opt-in 开关存在。**
4. hd-18 的负值是独立问题：参考帧 18 选中了兵营，底部中央显示「兵营 / 2/9 / 1800/1800 / 瓦斯科·达·伽马（葡萄牙）/ 敌对」的选中卡片；我方默认没有选中态，显示的仍是（空白或带字的）记录表。它不属于文字渲染差距，需单独补选中卡片。

## 二、规范中关于「对局内文字渲染」的结论

来源：`work/p1-spec/p1-hud/SPEC-FINAL.md`、`work/p1-spec/p1-hud/SPEC.md`（§8.4、§13.2 等）、`work/p1-spec/p1-menus/`。

已证（引擎数据/指令或实拍吻合）：
- 字号换算：`k = PointSize/64` 设计像素，1080p ×0.5 → 字号 = PointSize×0.5（48→24、40→20、34→17、32→16、30→15 已验证）。
- FontIndex 用量 {0: 6134, 2: 94, 3: 8}；引擎字符串见 `combined`、`basic_bold_16`、`combined_sansserif`；中文走 `combined` MSDF（6 页 2048²、7755 字形）。**FontIndex → 字体文件绑定未解。**
- 资源五数值：Font0/34 白无描边 → 17px，TopLeft (54/154/254/355/455, 21.5)，格式 `当前/上限`；图标下 Workers 小数字 Font0/32 白描边 0.05 黑，当前未绘制。
- 时代名：Font2/44 白描边 0.05 黑，BottomCentre。
- 计时 `WorldTimerLabel`：Font3/40 白描边 0.05 白 → 20px，TopLeft，起点 x≈850。
- 记录/统计表：ListBox TopLeft(33,116) 1190×262、linesize 30、linespacer 1.5 → **行距 16.5px 已证**；`StateTextNormal` Font0/30 色 (57,28,27) → 15px；表头 Font2/32 → 16px 同色，首列 420×30 左对齐 TextOffset x=10，其余 154×30 居中；列宽 [30,30,30,30,330,154×5]；数值列中心屏 538/615/692/769/846（实拍墨迹中心 537.5/615/692/769/846.5 吻合）。
- 事件/聊天 `MultiColorTextBox`：Font3/40 → 20px，linesize 40（设计）→ 行距≈20px，autoscroll，默认字色 (57,28,27)，实际按玩家色分段。
- 分数榜 FontsHolder：Font3/48 → 24px 白描边 0.1 白，行步进 24px（引擎主程序 0x103636160）；默认关闭。

未解（规范明列 §13.5）：
- 记录表名字列起于 334.5 设计但参考墨迹在 355，差约 20px 的来源；表头墨迹中心与数值列中心差约 16px 的来源。
- `linespacer/linesize` 在行数变化时的滚动规则；`EventBackground/ChatBackground` 九宫格随内容伸缩规则（实拍 115/240 与 JSON 125/250 差 10）。
- 记录表行数模板、数字格式；FontIndex 与字体文件的对应；MSDF 采样参数（px_range、gain、gamma）在规范中没有原版着色器依据，现有实现参数均为观感/拟合值。

## 三、现有实现盘点（`public/app.js` @ r37/merge/snap 基线 + `public/app.css`）

- 文字绘制：`drawText(ctx,text,x,baseline,size,color,opts{align,maxWidth,shadow})` → `rawText` → `tintedGlyph`，字形取自 `ST.font.sizes[bucket]`（`data/font-msdf-mini.png/.json`，由 `scripts/bake-font.py` 从原版 `combined_*.png` 6 页多通道距离场按 9 个字号桶预烘焙的位图，alpha = clamp((d−0.40)/0.20,0,1)^0.85，gamma 0.85 为观感修正）；`drawRichWrapped` 负责聊天折行。`ST.font` 加载失败时才加 `no-msdf` 回退系统 CJK 字体栈。
- `public/ui-fonts.js`（`window.UIFonts`，6 页原始图集 64px，`rasterRun` 按 subpixel 超采样 + `pxRange*aaScale` 计算覆盖度）目前只供主菜单、选项、统计页、后确认弹窗等使用；**HUD 没有使用**，其 `ensure` 字形集合也是统计页字符集而非 HUD 字符集。它在 HUD 中未被调用。
- DOM 文本：`index.html` 中 `#res-wood/food/gold/stone/pop`（`.res-val`）、`#hud-age`、`#clock-main`、`#event-log`、`#chat-log`、`#score-rows` 由 `app.css:15` 设 `opacity:0`；`.hud-num/.hud-age/.clock-main` 等样式表仍写着 `Palatino Linotype/Georgia/SimSun/Microsoft YaHei` 系统字体栈，只在 `no-msdf` 回退时可见（另 `#clock-sub`、`.side-note`、`#badge`、`#toast`、`#btnStats` 等调试/辅助元素仍用系统字体，默认 native preset 隐藏或不属参考 HUD）。
- HUD 文本调用点：资源 17px 白无 shadow；时代 22px 白居中；计时 20px 白 x850（`fmtHMS` + `clockSpeedSuffix`）；事件 20px 每行 `y+=21.4`、shadow=true、起点 `lr.x+2`、基线 `y+16`；聊天 20px `lineH 22`、`drawRichWrapped`，最多 `floor(chr.h/22)`≤6 行；记录表 `drawRecordTable` 见下。
- 记录表（`app.js:2093-2149`）：`RT` 默认 `{left:258,top:873,w:684,h:206.5,rowTop0:58,rowPitch:15.75,baseline0:70,nameX:78.5,numX:23.5}`；`?rtfit=1` 时 `{rowTop0:58.2,rowPitch:16.57,baseline0:72.2,nameX:97,numX:55.5}`，自身行白字 `#fffdf8/#f6eee6`、序号 14px。表头默认 `drawText('得分', L+16.5+5, T+42+11, 16, '#391c1b')`，其余居中 `248.5/325.5/402.5/479.5/556.5`；数值列中心 `[280,357,434,511,588]`；名字 `p.n` 15px `maxWidth:165`；数值 15px 居中；`RTFIT` 时表头取 `L+23, T+54.0`、列 `264.5/341.5/419/496/573`、16px。
- 记录表背景 `#record-table` 为 z-index 8，`#hudtext` 为 7 → 默认记录表文字被背景盖住（r36 报告已指出）。左上日志/聊天绘制在 `#hudtext` 上（z7），不被日志底板遮挡。

## 四、候选与实测

文件：`cand/app.js`（与 public 的差异见 `cand/app.js.diff`）、`cand/app.css`（`cand/app.css.diff`）。改动仅两处：
1. `app.js` `RT` 默认 `rowPitch: 15.75 → 16.5`，`RTFIT` 分支 `rowPitch: 16.57 → 16.5`（SPEC §13.2 已证公式）。
2. `app.css` `#record-table` `z-index: 8 → 6`，使 `#hudtext`（z7）上绘制的表头/名字/数值显形；DOM 行（时代徽/文明徽/序号色块）仍随面板。

脚本：`scripts/capture.mjs`（复制自 `work/r37/merge/scripts/`，SNAPS 指向自建 `tmp/snap-base`=public 与 `tmp/snap-cand`，已清理）、`scripts/score_hud.py`（r36 评分脚本原样复制）。抓图：base 与 cand 各 18 帧，环境相同，0 网络失败 / 0 控制台错误 / 0 异常。评分结果文件：`results/score-hudtext.json`（默认）、`results/score-hudtext-fit.json`（rtfit，原 rowPitch 16.57）、`results/score-hudtext-fit165.json`（rtfit + 16.5，最终）；对应 capture 存 `results/`。

| 运行 | HUD 合并 SSIM | 整屏 SSIM | 底部中央面板 | bc_numbers | bc_rows | bc_head |
|---|---|---|---|---|---|---|
| base 默认 | 0.45089 | 0.52986 | 0.64885 | 0.6681 | 0.6086 | 0.6904 |
| cand 默认（z+16.5） | 0.44893 (−0.00196) | 0.52928 | 0.63934 | 0.6724 | 0.6003 | 0.6647 |
| base rtfit | 0.45211 | 0.53022 | 0.65476 | 0.6681 | 0.6173 | 0.6904 |
| cand rtfit（16.57） | 0.45945 (+0.00733) | 0.53239 | 0.69036 | 0.7271 | 0.6677 | 0.7040 |
| cand rtfit（16.5，最终） | 0.45993 (+0.00782) | 0.53253 (+0.00231) | 0.69273 (+0.03797) | 0.7283 | 0.6686 | 0.7040 |

- 默认运行 18 帧全负；rtfit 运行 17 帧正、hd-18 −0.025。改动像素 bbox 只在 `[275,915,849,1062]`，即记录面板内部（含表头 y915–927）；`world_roi`（340..1530×100..940）与表头行 y915–940 有 25 行重叠，所以它的 ±0.001 级变化也是表头文字改动带来的，并非独立的世界渲染差异。记录面板其余区域（y>940）不属于该 ROI。
- 目视对照（`resources_compare_hd01.png`：上参考/中基线/下候选 rtfit165）：
  - 基线：记录面板只有灰圆徽+色块，无文字。
  - 候选：表头、名字、数值、序号出现；名字列位置与参考列位接近（rtfit 97 vs 参考墨迹 355；引擎值 78.5→墨迹 337 偏左约 18px）；行距 16.5 后第 8 行不再上漂；第 1 行本应为白字（rtfit 有）与参考一致。
  - 候选仍差：预烤桶 16px 字形笔画细、对比不足（参考字更粗、更黑）；序号数字用了预烤 15/16px 的细体、与参考「粗白/粗黑字」不同；行首时代徽/文明徽/序号方块沿用 DOM 素材（圆徽灰绿），参考为彩色圆徽+红/蓝玩家盾牌（属另一子任务）；名字列 x 与参考仍差约 0～2px（rtfit 下）；表头与数值列 16px 偏移未解项仍在；左侧日志/聊天未动（r36 结论：内容与换行规则差异为主）。
- 与 r36 候选 A（仅 z-index，默认几何 0.45089→0.44203）对比：本次默认几何在同一方向改进 0.0031（45089→44893 仍负），rtfit 几何下由负转正，说明「行距 16.5 + 参考列位」是有效方向，但列位仍然只有参考实测依据。

## 五、可做项清单、资产与预估

| 项 | 依据 | 所需资产/工作 | 预估 | 备注 |
|---|---|---|---|---|
| 记录面板行距 16.5 | 引擎 0x102ab164c 公式 | 已改，1 行 | 已证 | 已入候选 |
| 记录面板文字层级（z-index） | 文字绘制在 `#hudtext` 被 z8 盖住 | 已改，1 行 CSS | 已证（缺陷修复） | 与 r36 A 相同 |
| 名字列 x=97、表头/数值基线、自身行白字 | 参考帧 02 实测（rtfit） | 已有，需提为默认 | 中（+0.0078 HUD） | 规范列为未解，只能作为候选 |
| 记录面板字体粗细/对比 | 预烤图集 alpha 由 MSDF 阈值化得到，16px 桶笔画偏细；UIFonts 原始图集可调 pxRange/gain/gamma | 把 `stTextUif` 接入 HUD 或重新烘焙 16px 桶（需与原版采样参数对齐） | 中～高 | **规范无采样参数依据**，现阶段不宜入正式 |
| 左侧事件/聊天日志行距 20px（linesize 40）、字体 20px、换行宽度 | 规范 Font3/40、linesize 40 | 改 `drawHudText` 的 21.4/22 → 20，折行按 20px；内容来源另议 | 中 | 当前内容与参考本身不同（我方显示「--民兵已生产--」彩色事件，参考为白字系统消息+玩家聊天），仅改行距收益有限 |
| 资源/时代/计时字体 | 已走原版预烤字体，资源 17px 白、计时 20px、时代 22px | 已符合规范字号 | 低（现状已对） | 采样质感同记录面板问题 |
| hd-18 选中卡片（兵营/2/9/1800/1800/敌对） | 参考帧 18 + 规范选中卡片 | 需补选中态 UI 与素材 | 高（另一任务） | 不影响文字线 |
| 右侧玩家列表文字 | r36 报告：我方默认未绘制整块 | 同 pl_rows/pl_head 0.13 | 高 | 属玩家列表任务，非文字线 |

## 六、未解与交接

- FontIndex→字体文件绑定、MSDF 采样参数（px_range/gain/gamma）、记录表名字列 20px 与表头 16px 偏移来源仍未解，需继续读引擎/着色器。
- `?rtfit=1` 几何来自参考帧实测，应在规范补齐依据前保持 opt-in；`cand/` 两套几何都给了 diff，晋升时需选择 rtfit 几何（正向）还是仅合并行距（默认仍负）。
- 候选只在 `work/r37/hudtext/cand/`，未改 `public/`。
- 清理：已删除 `tmp/chrome`（无头浏览器 profile，191MB）、`tmp/snap-base`、`tmp/snap-cand`（自建快照各 276MB）、`tmp/*.png` 中间裁剪图、以及被最终 rtfit165 版本取代的中间抓图 `shots/*/r37hc-*`、`r37hf-*`；保留最终 18+18 张图（`shots/base/r37hg-*`、`shots/cand/r37hg-*`，121MB）、`cand/`、`results/`、`scripts/`、`logs/`、`resources_compare_hd01.png`。清理明细记入 `playback/game-ui/work/CLEANUP-LOG.md`。
