# R39 逻辑一致性验收 · 四线 findings 清单

> 被测对象：`playback/game-ui/public`（R38-MERGE 正式默认，`app.js` sha256 前 16 位 `b666a33df8fd5a9f`（4623 行））。
> 口径：AGENTS.md 第九之二节——先逻辑一致性，后精确对比；本清单只列**非一致**条目（CONFLICT / ABSENT / PARTIAL / UNPROVEN / OPTIN），按严重度排序。逐条规范陈述、原版依据、实现位置见 `tracks/*.tsv` 对应行；本清单是给各线负责人的待办视图。

## 一、总览

| 线 | 范围 | 条数 | 一致 ALIGNED | 冲突 CONFLICT | 未实现 ABSENT | 部分 PARTIAL | 未证 UNPROVEN | 仅开关 OPTIN |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 画面线 | 镜头·投影·色彩·迷雾·地形·精灵·特效 | 136 | 22 | 6 | 45 | 41 | 16 | 6 |
| 界面与交互线 | HUD·菜单·叠加层·局内操作 | 89 | 16 | 7 | 16 | 39 | 9 | 2 |
| 声音线 | 配乐·音效·语音与界面提示 | 72 | 8 | 0 | 10 | 43 | 11 | 0 |
| 状态·时间·引擎线 | 回放时钟·帧与时间·引擎结构 | 54 | 29 | 0 | 15 | 5 | 4 | 1 |
| **合计** | — | **351** | **75** | **13** | **86** | **128** | **40** | **9** |

说明：三线口径外加「状态·时间·引擎」一线，因为回放时钟与帧寻址是画面与界面验收的前置条件，且引擎结构条目无法归入画面/界面/声音任一线。ENG 的 13 条 ABSENT 全部是原版多段渲染管线的结构缺失，按规范 §0「结构差距不判缺陷」不单独判为缺陷；ENG-01/02/09/11/14/19 六条描述性条目本就判 ALIGNED。CAM 的 7 条 ABSENT 中 CAM-02/04/05/07/09 五条属原版脚本层与对象布局，不构成回放视觉差异；CAM-19/21 是可见格裁剪循环未实现。已在各自 TSV note 注明。

## 2. 画面线（镜头·投影·色彩·迷雾·地形·精灵·特效）

合计 136 条：冲突 6、未实现 45、部分 41、未证 16、仅开关 6、一致 22。

### 2.1 优先处理：CONFLICT（冲突，6 条）

| 编号 | 规范要求 / 差距（gap） | 实现位置 impl_ref | 备注 |
|---|---|---|---|
| CAM-06 | 原版 S 形缓动未实现，默认以无依据的帧间线性插值替代 | public/app.js:886;public/app.js:4127;public/app.js:4033 |  |
| COL-01 | 缺统一合成程序及阴影、场景、雾、晕影段；COLORPIPE 为 opt-in；COL-09/21 使条例范围冲突已撤销，本条结构冲突仍在 | public/app.js:1600-1704;public/app.js:2033;public/colorlight.js:91 |  |
| SP-17 | 默认仍为规范明令不得进正式版的近似式；精确路径仅试验开关，待 sprites-opt 优化后改默认 | public/app.js:1862-1898;public/app.js:1884-1887 |  |
| SP-19 | 默认近似层不变；精确路径仅开关且缺 meta 奇偶 | public/app.js:1830-1842;public/app.js:1061-1085 |  |
| SP-31 | 默认近似层不变；精确暗化仅试验开关 | public/app.js:1830-1842;public/app.js:1061-1085 |  |
| TER-01 | 缺三段结构 | public/app.js:1600-1704 |  |

### 2.2 ABSENT（未实现，45 条）

| 编号 | 规范要求 / 差距（gap） | 实现位置 impl_ref | 备注 |
|---|---|---|---|
| CAM-02 | 网页无脚本层，接口不可用；不构成回放视觉差异 | 未找到 |  |
| CAM-04 | 两套位置夹取与 10 条历史均未实现 | 未找到 |  |
| CAM-05 | 限时移动边界与状态字段未实现 | 未找到 |  |
| CAM-07 | 三档跟随未实现；与 ViewLock 绑定未证 | 未找到 |  |
| CAM-09 | 原版对象布局描述，不适用于网页状态 | 未找到 |  |
| CAM-19 | 原版可见格循环未实现 | 未找到 |  |
| CAM-21 | 精确闭式规范仍部分未解；网页为屏幕边距过滤 | 未找到 |  |
| COL-05 | 缺阴影表面与合成阶段暗化；默认行为为空 | 未找到;public/colorpipe.js:111-115 |  |
| COL-06 | 缺场景色表面与α合成 | 未找到;public/colorpipe.js:119 |  |
| COL-10 | 默认路径无晕影 | 未找到;public/colorpipe.js:141-152 |  |
| COL-11 | 默认路径无辉光中间表面 | 未找到;public/colorpipe.js:165-200 |  |
| COL-12 | 默认路径无AA/锐化后处理 | 未找到 |  |
| COL-13 | 默认路径无水面管线 | 未找到;public/colorpipe.js:202-208 |  |
| COL-14 | 默认路径无水面管线 | 未找到 |  |
| COL-15 | 默认路径无水面管线 | 未找到 |  |
| COL-18 | 默认路径无中间表面 | 未找到 |  |
| COL-19 | 默认路径无换算 | 未找到 |  |
| COL-20 | 默认路径无对应结构 | 未找到 |  |
| COL-22 | 默认路径无预设系统 | 未找到 |  |
| COL-26 | 默认路径无辉光 | 未找到;public/colorpipe.js:165-184 |  |
| COL-27 | 默认路径无预设切换/渐变 | 未找到 |  |
| COL-29 | 默认路径无辉光 | 未找到;public/colorpipe.js:185-200 |  |
| COL-30 | 默认未实现16路分支与抖动 | public/colorlight.js:22-31;public/colorpipe.js:10-65 |  |
| FX-03 | 无实现 | 未找到 |  |
| FX-06 | 默认路径无粒子绘制 | 未找到 |  |
| FX-18 | 无实现 | 未找到 |  |
| FX-23 | 无实现 | 未找到 |  |
| SP-13 | 缺受损层与着色 | 未找到;public/app.js:1003 |  |
| SP-15 | 无实现 | 未找到 |  |
| SP-18 | 无实现 | 未找到 |  |
| SP-20 | 不适用本机范围 | 未找到 |  |
| SP-27 | 无实现 | 未找到 |  |
| SP-28 | 无实现 | 未找到 |  |
| SP-29 | 无实现 | 未找到 |  |
| SP-30 | 无实现 | 未找到 |  |
| SP-34 | 无实现 | 未找到 |  |
| TER-02 | 缺三个颜色程序 | 未找到 |  |
| TER-08 | 无叠层实现 | 未找到 |  |
| TER-09 | 无混合实现 | 未找到 |  |
| TER-10 | 无实现 | 未找到 |  |
| TER-12 | 无实现 | 未找到 |  |
| TER-13 | 无实现 | 未找到 |  |
| TER-16 | 无实现 | 未找到 |  |
| TER-17 | 无实现 | 未找到 |  |
| TER-18 | 无实现 | 未找到 |  |

### 2.3 PARTIAL（部分，41 条）

| 编号 | 规范要求 / 差距（gap） | 实现位置 impl_ref | 备注 |
|---|---|---|---|
| CAM-15 | 精灵高程用 24px（无依据、与 58.79 不一致）；多数精灵无 z 输入 | public/app.js:748;public/app.js:837;public/app.js:1803 |  |
| CAM-17 | 实心地形顶点 z 系数 0.8426971 未实现 | public/app.js:1630;public/app.js:1660;public/app.js:1649 |  |
| CAM-20 | 位置夹取/平滑/历史未实现；现状以 CAM-23 终版清单为准 | public/app.js:837;public/app.js:746;public/app.js:755;public/app.js:896 |  |
| CAM-23 | 第 6、7、8、10 项未完成；回放默认已启用 VIEWLOCK 轨道（3801） | public/app.js:837;public/app.js:755;public/app.js:896;public/app.js:4033 |  |
| COL-02 | 三项常量无原版依据；未进入统一合成；精灵另用系数 | public/app.js:1702-1703;public/colorlight.js:71-72 |  |
| COL-07 | 缺逐步sat；色调/伽马不按开关；常量为代码写死 | public/app.js:2033-2035;public/colorlight.js:91-152 |  |
| COL-08 | gamma固定1；未实现选项驱动 | public/colorlight.js:131-152 |  |
| COL-16 | 仅4字段且写死；无预设加载 | public/app.js:14-23;public/colorlight.js:91 |  |
| COL-28 | 交换链格式未证(COL-U-01)；浏览器色彩空间未处理 | public/colorlight.js:91-152;public/app.js:2033 |  |
| FX-01 | 纯函数未接入绘制路径 | public/app.js:538-546 |  |
| FX-02 | 纯函数未接入绘制路径 | public/app.js:547-558 |  |
| FX-04 | 纯函数未接入绘制路径 | public/app.js:559-577 |  |
| FX-05 | 纯函数未接入绘制路径 | public/app.js:578-585 |  |
| FX-11 | 纯函数未接入绘制路径 | public/app.js:586-612 |  |
| FX-12 | 仅有常量，无资源创建 | public/app.js:530-537 |  |
| FX-13 | 纯函数未接入绘制路径 | public/app.js:613-622 |  |
| FX-15 | 仅有常量/纯函数 | public/app.js:530-537;public/app.js:613-614 |  |
| FX-16 | 纯函数未接入绘制路径 | public/app.js:617 |  |
| FX-17 | 纯函数未接入绘制路径（默认行为无粒子轨迹步） | public/app.js:623-668 |  |
| FX-19 | 纯函数未接入绘制路径 | public/app.js:669-678 |  |
| FX-20 | 纯函数未接入绘制路径 | public/app.js:680-682 |  |
| FX-21 | 纯函数未接入绘制路径 | public/app.js:683-684 |  |
| FX-22 | 纯函数未接入绘制路径 | public/app.js:586-612 |  |
| SP-01 | 缺两层 | public/app.js:1003-1144;public/app.js:1811-1898 |  |
| SP-07 | 缺遮挡缓冲与资源编号排序 | public/app.js:1763;public/app.js:1730-1746 |  |
| SP-08 | 原版缩放常数未证 | public/app.js:1403-1409 |  |
| SP-16 | 无内置表与描边色 | public/app.js:1012-1013;public/app.js:1882-1887 | R38 增加 ?r38=1 精确队伍色带路径（r38TeamPixel），默认关 |
| SP-21 | 无alpha硬切 | public/app.js:1901 |  |
| SP-22 | 状态机行为未证 | public/app.js:1705-1759 |  |
| SP-23 | 无独立腐烂规则核对 | public/app.js:1774-1849 |  |
| SP-24 | 未证facet推进与切换 | public/app.js:1705-1759 |  |
| SP-26 | 空列表回退规则是否与规范一致未证 | public/app.js:1705-1759 |  |
| SP-36 | 只有JSON RGB一路 | public/app.js:1012-1013;public/app.js:1882-1887 | R38 增加 ?r38=1 精确队伍色带路径（r38TeamPixel，内置构造表 R38_TEAM_INIT），默认关 |
| TER-03 | 无属性缓冲；光照UV路径不同 | public/colorlight.js:32-60;public/app.js:1655-1664 |  |
| TER-04 | 仅用贴图名字段 | public/app.js:1676-1684 |  |
| TER-05 | layerType、混合id未消费 | public/app.js:1628-1629;public/app.js:1649 |  |
| TER-06 | 无混合纹理与遮罩 | public/app.js:731;public/app.js:1615-1617 |  |
| TER-07 | 单层被施以光照贴图；无各向异性采样 | public/app.js:1682-1683;public/app.js:1702-1704 |  |
| TER-14 | 缺形状四角高度、0.8426970与3×3顶点 | public/app.js:1628-1664;public/colorlight.js:18-31 |  |
| TER-15 | 无显式格内相位；mip/相位按未解处理 | public/app.js:1610-1617 |  |
| TER-19 | 未运行验证18个崖壁对象进入默认drawList | public/app.js:1314-1320;public/app.js:1730;public/app.js:1763 |  |

### 2.4 UNPROVEN（未证，16 条）

| 编号 | 规范要求 / 差距（gap） | 实现位置 impl_ref | 备注 |
|---|---|---|---|
| CAM-08 | 规范未解：CA 对照非原版依据；投影公式后由 CAM-12 证实 | public/app.js:835;public/app.js:747 |  |
| CAM-10 | 规范未解：CAM-10 自身未闭合，按 CAM-15/17 复核 | public/app.js:837;public/app.js:1660 |  |
| CAM-11 | 规范未解：原条已被 CAM-19/21 修订 | public/app.js:1675;public/app.js:1722 |  |
| CAM-16 | 规范未解：原条已被修订 | 未找到 |  |
| COL-04 | 条文已作废，无独立可实现要求 | public/colorlight.js:16-60 |  |
| COL-17 | 静态无法判定与参考机选项是否等价 | public/app.js:2033;public/app.js:14-21 |  |
| FOG-05 | 规范未解；原问题前提被纠偏推翻，待规范修订 | 未找到 |  |
| FX-07 | 仅CA参考，非原版依据 | 未找到 | 规范FX-07~10合并为一条（仅CA） |
| FX-08 | 仅CA参考，非原版依据 | 未找到 | 规范FX-07~10合并为一条（仅CA） |
| FX-09 | 仅CA参考，非原版依据 | 未找到 | 规范FX-07~10合并为一条（仅CA） |
| FX-10 | 仅CA参考，非原版依据 | 未找到 | 规范FX-07~10合并为一条（仅CA） |
| SP-03 | 规范未证原版行为 | public/app.js:1192-1238 |  |
| SP-06 | 原版语义未证 | public/app.js:1192-1238 |  |
| SP-09 | 静态无法逐帧核对 | public/app.js:1811-1849 |  |
| SP-14 | 规范未解 | 未找到 |  |
| SP-35 | 无运行期数据 | 未找到 |  |

### 2.5 OPTIN（仅开关，6 条）

| 编号 | 规范要求 / 差距（gap） | 实现位置 impl_ref | 备注 |
|---|---|---|---|
| FOG-01 | 默认不生效，仅试验开关 | public/app.js:222-224;public/app.js:338;public/app.js:406 |  |
| FOG-02 | 默认关；规范语义待验证 | public/app.js:338;public/app.js:406 |  |
| FOG-03 | 默认关 | public/app.js:338;public/app.js:406 |  |
| FOG-04 | 默认关；条目按规范修订前的口径保留，待规范改文 | public/app.js:338;public/app.js:406 |  |
| SP-12 | 默认关，仅试验开关 | public/app.js:468-521;public/app.js:4068-4078;public/app.js:1952-1953 |  |
| TER-11 | 默认关；未与光照接口衔接 | public/app.js:328-406 |  |

## 3. 界面与交互线（HUD·菜单·叠加层·局内操作）

合计 89 条：冲突 7、未实现 16、部分 39、未证 9、仅开关 2、一致 16。

### 3.1 优先处理：CONFLICT（冲突，7 条）

| 编号 | 规范要求 / 差距（gap） | 实现位置 impl_ref | 备注 |
|---|---|---|---|
| CTL-12 | 默认启用像素拟合窗口（无引擎依据）驱动年龄标签；AgeUp/AgeBar/PopulationFlash 未实现（+0x290、+0x58 未接） | public/app.js:2786;public/app.js:2789;public/app.js:2753 |  |
| HUD-F-04-03 | 默认启用了规范明示无依据的拟合元素；应换 IconsMenuTechtree（按文明）。 | public/index.html:44 |  |
| HUD-F-06-03 | 伸缩/条数规则规范未解；默认启用了规范明示的拟合常量。 | public/app.js:2766;public/app.js:2767;public/app.js:2769;public/app.js:2770 |  |
| HUD-F-09-06 | 规范未解；默认启用拟合倍率与自拟提示词，禁止据实拍补写却已补。 | public/index.html:99;public/index.html:100;public/index.html:101;public/index.html:102;public/app.js:3074 |  |
| HUD-F-11-01 | 默认显示规范说不显示的装饰条，且高度为 26/37（半幅 tiled）非图像 54/73。 | public/index.html:14;public/index.html:15;public/app.js:62;public/app.css:216;public/app.css:217 |  |
| MEN-06 | 默认关闭原版功能；修复候选已备（?mainmenu=0 可回退），待下一轮晋升 | public/app.js:4294;public/app.js:4485;public/app.js:3158-3161;public/app.js:4424 | 规范 FINAL 未列 MEN-06，但主任务点名该候选，按 p1-menus/SPEC.md §3 单列一行。 |
| OV-04 | 运行时 256 色表未接入；默认用实拍拟合三色，违背「以原版为准」；其余玩家色跳过。 | public/app.js:1480;public/app.js:1540;public/app.js:1535 |  |

### 3.2 ABSENT（未实现，16 条）

| 编号 | 规范要求 / 差距（gap） | 实现位置 impl_ref | 备注 |
|---|---|---|---|
| CTL-04 | 无多选与统计区 | public/app.js:3081 |  |
| CTL-07 | 纯函数未接入，无绘制路径 | public/app.js:2649;public/app.js:2650 |  |
| CTL-11 | 人口闪烁与 Idle 四态未实现 | public/app.js:2624;public/app.js:2631 |  |
| HUD-F-02-03 | Workers 计数与 IdleWorkers 文本全局未绘制。 | 未找到（仅 public/app.js:2609 字段表） |  |
| HUD-F-02-04 | 规范未解（触发条件）；实现未画闪烁。 | 未找到 |  |
| HUD-F-03-02 | 观战图标、观战文本、游戏编号全部未实现。 | 未找到 |  |
| HUD-F-07-03 | 公式未实现；仅固定 pitch | 未找到（public/app.js:2325 SB 仅有 top/pitch 常量；public/app.js:2375-2402 drawScoreList） |  |
| HUD-F-07-05 | 跳过规则、右对齐偏移与记录结构未实现 | 未找到（public/app.js:2342-2353 scoreboardRows 无此过滤） |  |
| HUD-F-07-07 | 进度条公式未实现（规范半解） | 未找到（public/app.js:2375-2402 无进度条） |  |
| HUD-F-08-04 | 四张统计表（概述/经济/军事及切换）未实现。 | 未找到（public/app.js:2294 只画得分表） |  |
| HUD-F-08-10 | 三个控件未实现。 | 未找到 |  |
| HUD-F-10-02 | 盾随时代三态与 AgeBar 进度均未实现。 | 未找到（public/app.js:2786 ageBarState 仅返回标签与进度） |  |
| HUD-F-10-03 | 五套特殊皮肤时代名未实现。 | public/app.js:8;public/app.js:145 |  |
| MEN-18 | 统计链数据缺失（规范未定写入方/采样步长）；时间表未实现。 | public/app.js:3733;public/app.js:3741;public/app.js:3751;public/app.js:3794 |  |
| OV-07 | 无功能；触发门控本身规范未恢复（OV-08）。 | 未找到 |  |
| OV-09 | damage 层未实现（SP-13）。 | public/app.js:4146;public/app.js:4148;public/app.js:2027 |  |

### 3.3 PARTIAL（部分，39 条）

| 编号 | 规范要求 / 差距（gap） | 实现位置 impl_ref | 备注 |
|---|---|---|---|
| CTL-01 | 无开合平移，未用 BackgroundLeft；尺寸位置为测量值 | public/app.css:129;public/index.html:117;public/app.js:2776 |  |
| CTL-02 | 蓄力/速率图标缺数据未绘；图标来自手写映射表而非 iconId 派生 | public/app.js:2506;public/app.js:2509;public/app.js:2529 |  |
| CTL-03 | 盟友/自身姿态文案未证（留空）；字体与描边大小为拟合；外交姿态取自 hpR30Relation 而未直接取 +0xd8 | public/app.js:2501-2503;public/app.js:2515-2518;public/app.js:2531-2540 |  |
| CTL-08 | WatchPlayer 无功能；复选点击音未按 ?button_ui；速度倍率未证 | public/index.html:84;public/app.js:3126;public/audio-voice.js:116 |  |
| CTL-09 | 仅实现四资源/人口/时代文本/静态 Idle 图；其余控件缺 | public/app.js:2750;public/index.html:32;public/index.html:33 |  |
| CTL-10 | 数值来源不同（派生值 vs MIR）；空闲/工人/年龄进度未接入 | public/app.js:2610;public/app.js:2750;public/app.js:2806 |  |
| CTL-13 | 仅基础绘制；颜色表来源为候选未证；多数状态层未实现 | public/app.js:2081;public/app.js:2071;public/app.js:2204 |  |
| HUD-F-02-01 | 人口图标 top 9 与规范 7.5 差 1.5px；title 用中文非 Help 编号 42011 等。 | public/index.html:18;public/index.html:20;public/index.html:24;public/app.css:20 |  |
| HUD-F-02-05 | 缺计数与四态；规范指出 IdleWorkers 未绘制。 | public/index.html:33;public/app.css:29 |  |
| HUD-F-02-06 | 缺 AgeUp 按钮与 AgeBar；top 15.5 vs 14.5；无 0.05 黑描边。 | public/index.html:31;public/app.css:26;public/app.js:2753 |  |
| HUD-F-04-01 | Techtree 槽位材质错误（HUD-F-04-03）；五键无 Hover/Active/Disabled。 | public/index.html:43;public/index.html:44;public/index.html:46;public/app.css:37 |  |
| HUD-F-04-02 | 文案非原文（任务→目标，附「（装饰）」；无完整科技树）。 | public/index.html:44;public/index.html:46;public/index.html:48;public/index.html:49;public/index.html:50 |  |
| HUD-F-06-01 | 缺 DefeatAnchor 图标与 ObjectiveText；显示窗口 120 帧为拟合（app.js:2645）。 | public/index.html:131;public/app.css:153;public/app.css:154;public/app.js:2875 |  |
| HUD-F-06-02 | 行距 22 vs 20；字色未取默认 (57,28,27)；无自动滚动；同时显示自加时间戳。 | public/index.html:53;public/index.html:57;public/app.css:42;public/app.css:53;public/app.js:2766 |  |
| HUD-F-07-01 | 底板实测 356×213@(1564,683) 拟合，非 JSON BottomRight 200×200；FontsHolder 字体未接入 | public/index.html:66;public/app.js:166-175;public/app.js:2361-2374;public/app.js:2774 |  |
| HUD-F-07-02 | 字体仍为拟合 bucket，非 Font3/48 24px；行步进非 s9 公式 | public/app.js:166-175;public/app.js:2375-2402 |  |
| HUD-F-07-04 | 底板与行带仍为实拍测量值，非规范值 | public/app.js:174;public/app.js:2325;public/app.js:2369-2374 |  |
| HUD-F-07-06 | 行内顺序与规范不符；状态图标与玩家数上限函数未实现 | public/app.js:2325-2330;public/app.js:2375-2402 |  |
| HUD-F-08-02 | Extended 选中态未实现；14 套皮肤贴图缺失统一回落 afri。 | public/index.html:82;public/index.html:121;public/index.html:118;public/app.js:145;public/app.js:4025;public/app.js:4059 |  |
| HUD-F-08-03 | 缺 22 状态图标、StatusLabel、Charge/Progress、Stance/Culture 等；选中卡默认为简化子集。 | public/app.js:2520;public/app.js:2529;public/app.js:2542;public/app.js:2545;public/app.css:12 |  |
| HUD-F-08-05 | 列宽数组未接入；仅得分表表头存在；概述/经济/军事的列名与列宽无实现。 | public/app.js:2302;public/app.js:2306;public/app.css:185 |  |
| HUD-F-08-06 | 仅四张表的得分表列名存在。 | public/app.js:2303;public/app.js:2307 |  |
| HUD-F-08-09 | 缺第 4 个状态图标；名字列内边距与表头偏移规范未解。 | public/app.css:188;public/app.css:189;public/app.css:190;public/app.js:2312 |  |
| HUD-F-08-11 | 除行距外的默认常量仍为拟合，应按 JSON 列宽+已知列中心重算 | public/app.js:2257-2264;public/app.js:2288;public/app.js:2308 |  |
| HUD-F-09-02 | 缺 Disabled 与 StateGroupActive；状态时机规范未解（HUD-F-09-06）。 | public/index.html:87;public/index.html:92;public/index.html:95;public/index.html:97;public/index.html:104;public/app.js:116 |  |
| HUD-F-09-03 | 无下拉子列表/ListBox/ScrollBar；三片与箭头仅 Normal；玩家名显示为自加标签。 | public/index.html:83;public/app.css:86;public/app.css:94;public/app.css:96 |  |
| HUD-F-09-04 | 帮助文本未由 300105–300113/300321/300388 原文表驱动。 | public/index.html:87;public/app.js:3111;public/index.html:92;public/audio-voice.js:116 |  |
| HUD-F-09-05 | 七项中六项已落实；默认皮肤按 hud_style 仅部分实现。 | public/index.html:95;public/index.html:99;public/index.html:104;public/index.html:125;public/index.html:97;public/index.html:100;public/app.js:90;public/app.js:3105 |  |
| HUD-F-10-01 | 16 套皮肤与 12 张时代盾贴图只有 2 套可用；时代盾未绘制。 | public/app.js:144;public/app.js:141;public/app.js:145;public/app.js:146 |  |
| HUD-F-11-03 | 仅 BlackPanel_* 一组九宫格；ListBox*/Objectives* 未用；分数榜无九宫。 | public/app.js:180;public/app.js:187;public/app.js:192;public/app.css:44 |  |
| MEN-08 | 条件字段无来源，谓词仅占位；CA 条件未定名（规范未定）。 | public/app.js:4315;public/app.js:4329;public/app.js:4331;public/app.js:4452 |  |
| MEN-19 | 模式字段缺失，首列以 0 占位；表头未按模式改；概览五桶未闭环。 | public/app.js:3556;public/app.js:3599;public/app.js:3606;public/app.js:3608 |  |
| MEN-20 | 分母完整谓词规范未闭环；采用数据等价写法。 | public/app.js:3599;public/app.js:3794;scripts/extract-hud-extra.mjs:51;scripts/extract-hud-extra.mjs:117 |  |
| MEN-22 | 51 项未定坐标按近似堆叠；未按 XAML 模板精确布局；热键页数据来自另取 hotkeys.json。 | public/mainmenu/options/options-data.js:1;public/mainmenu/options/options.js:9;public/mainmenu/options/options.js:13;public/mainmenu/options/options.js:296 |  |
| OV-01 | M 数值→模式映射未证；flag/普通单位选中路未还原；实现真值表为语义近似。 | public/app.js:1471;public/app.js:1494;public/app.js:1500;public/app.js:4090 |  |
| OV-02 | 缺独立外框与底槽两段色；颜色/厚度取自近似。 | public/app.js:1569;public/app.js:1572;public/app.js:1575 |  |
| OV-03 | 位置/高度为暂定；无 z 通道；未按 M 分支取两套 extent 字段；UI 缩放运行期读值未证。 | public/app.js:1482;public/app.js:1516;public/app.js:1519;public/app.js:1523 |  |
| OV-05 | 默认无闪光值来源→不绘制；颜色/几何暂定；规范 OV-05 的右端描述已被 R30-HP 修正。 | public/app.js:1581;public/app.js:1583;public/app.js:1585;public/app.js:1560;public/app.js:4561 |  |
| OV-13 | 仅有血条一层；其余四类叠加不存在，顺序无法体现。 | public/app.js:2049;public/app.js:2054 |  |

### 3.4 UNPROVEN（未证，9 条）

| 编号 | 规范要求 / 差距（gap） | 实现位置 impl_ref | 备注 |
|---|---|---|---|
| CTL-14 | 规范未解：0x22 消费方与移动量换算未证；网页亦无小地图交互 | 未找到 |  |
| HUD-F-02-07 | 规范未解；实现缺失。 | 未找到（public/app.css:27 注明已删除） |  |
| HUD-F-03-03 | 规范未解（计时是否带速度后缀、更新节拍）；后缀来自实拍/原始选项，无引擎依据。 | public/index.html:39;public/app.css:175;public/app.js:2764;public/app.js:2335 |  |
| HUD-F-10-04 | 规范未解；实现查表为推断。 | public/app.js:145 |  |
| HUD-F-11-05 | 未核对全部 73 条原文；多处可见文案与原文不同。 | public/index.html:46;public/index.html:48;public/index.html:49;public/index.html:50 |  |
| OV-06 | 规范未解；原版选中轮廓/名字牌未实现（金环已删）。 | public/app.js:2018;public/app.js:1553 |  |
| OV-08 | 规范未解（触发条件）。 | 未找到 |  |
| OV-10 | 规范未解；默认关闭，仅试验开关 ?flm=1。 | public/app.js:4068;public/app.js:4070;public/app.js:1953 |  |
| OV-12 | 规范未解；默认无射程圈、集结点。 | 未找到 |  |

### 3.5 OPTIN（仅开关，2 条）

| 编号 | 规范要求 / 差距（gap） | 实现位置 impl_ref | 备注 |
|---|---|---|---|
| CTL-05 | 默认不可见；仅 293 一个对象有标定 work，非通用 W；研究进度无 | public/app.js:2660;public/app.js:2706 |  |
| CTL-06 | 默认不可见；5x3 非可见满排；滚动偏移/可见判据规范未解 U-1 | public/app.js:2573;public/app.js:2726;public/app.js:2490 |  |

## 4. 声音线（配乐·音效·语音与界面提示）

合计 72 条：冲突 0、未实现 10、部分 43、未证 11、仅开关 0、一致 8。

### 4.2 ABSENT（未实现，10 条）

| 编号 | 规范要求 / 差距（gap） | 实现位置 impl_ref | 备注 |
|---|---|---|---|
| MUS-10 | 未实现该容器；规范注明不属对局配乐 | 未找到 |  |
| MUS-16 | 统一应用与选项读取均无默认调用；音量不可在界面调节 | 未找到 |  |
| SFX-09 | CA 参考口径未实现；本体语义未解，不得据 CA 补 | 未找到 |  |
| SFX-10 | 无触发来源读取；无播放 | 未找到 |  |
| SFX-24 | 无调用；无多候选循环实现 | 未找到 |  |
| SFX-26 | 白名单未实现（且 44 事件均不命中） | 未找到 |  |
| SFX-27 | 未实现（触发入口本身无调用点，规范未证） | 未找到 |  |
| VOI-08 | 未实现（对局提示音触发全无） | 未找到 |  |
| VOI-11 | 未实现（条件字段语义未确认） | 未找到 |  |
| VOI-12 | 未实现（%s 前缀含义未解；无中文语音层） | 未找到 |  |

### 4.3 PARTIAL（部分，43 条）

| 编号 | 规范要求 / 差距（gap） | 实现位置 impl_ref | 备注 |
|---|---|---|---|
| MUS-01 | 只实现了 map 的选曲；其余 8 状态只有数据与查表函数，无任何切换调用 | public/audio-music.js:39-70;public/audio-music-data.js:15-1331;public/audio-game-music.js:45,62-98 |  |
| MUS-02 | 非 map 状态不可播；pickPlaylistItems 等权才可算，权重不等返回 null | public/audio-music-data.js:15-1331;public/audio-music.js:242-284;public/audio-game-music.js:62-98 |  |
| MUS-04 | 转场只有数据与查表，默认路径不执行任何转场 | public/audio-music.js:81-104;public/audio-music-data.js:1332-1447 |  |
| MUS-05 | 事件表仅数据；无事件驱动。恢复/暂停对象与总线同号未解（MUS-U-04） | public/audio-music-data.js:1712-1745;public/audio-music.js:216-221 |  |
| MUS-06 | 规范语义未证（MUS-U）；代码只做查表，无触发 | public/audio-music.js:223-229;public/audio-music-data.js:1746-1761 |  |
| MUS-08 | 仅元数据常量，无衰减表数据与换算；对局配乐默认不施加衰减 | public/audio-music.js:207-214 |  |
| MUS-12 | 数据登记完整但无外部源数据；未作为发声依据（正确），也无事件可播 | public/audio-music-data.js:1762-1774;public/audio-music.js:231-234 |  |
| MUS-13 | 仅覆盖 2/6 个名字，其余未在实现数据出现 | public/audio-music-data.js:10,19,729 |  |
| MUS-15 | 仅 map 一段循环语义落地；洗牌/避免重复/步进只有辅助函数（非等权返回 null） | public/audio-music.js:242-284;public/audio-music-data.js:726-793 |  |
| MUS-17 | 默认 music=100/global=100 → 0 dB 端点；内点拒绝；音效分支/旁白曲线未实现 | public/audio-game-music.js:101-166;public/audio-music.js:119-166;public/audio-music-data.js:1454-1659 |  |
| MUS-18 | 选项编号数据在，存取与生效路径全无；页面滑杆为离线原型 | public/audio-music.js:168-172;public/audio-music-data.js:1660-1708;public/mainmenu/options/options.js:552-575 |  |
| MUS-19 | 纯函数与单通道 API 存在，默认无滑杆写回链路 | public/audio-music.js:175-198;public/audio-game-music.js:347-351 |  |
| MUS-20 | 五设置中只有 2 路有实际增益节点；其余仅数据 | public/audio-game-music.js:329-351,416-422;public/audio-music.js:200-205;public/audio-music-data.js:1660-1708 |  |
| SFX-03 | 控件映射是原型角色映射；未读 widgetui 定义；button_gfx 未映射 | public/audio-voice.js:45-52,115-138;public/index.html:79-171 |  |
| SFX-04 | 7/53 非可播；multi_source_unresolved 3 条为未解（可播事件却缺候选） | public/audio/voice-manifest.json;public/audio/voice/*.wav |  |
| SFX-05 | 只载 44 事件 46 表，不是 930 张；无 play_delay/cache_time 字段 | public/audio/event-variants.json;public/audio-sfx.js:127-165,196-244 |  |
| SFX-06 | CA 口径已被修订；文明分组语义未证；默认无播放 | public/audio-sfx.js:196-244 |  |
| SFX-07 | 仅常量，无外部源加载/PostEvent 投递 | public/audio-sfx.js:53-64 |  |
| SFX-08 | 纯函数支持；无回放状态读取 | public/audio-sfx.js:247-300;public/audio/event-variants.json |  |
| SFX-12 | 算法在（纯函数）；默认无播放路径 | public/audio-sfx.js:196-244 |  |
| SFX-14 | 未接回放状态；只有静态事件聚合表 | public/audio/event-variants.json |  |
| SFX-15 | 仅界面点击与四类事件提示；选中音/城镇钟/胜负/聊天等未实现 | public/audio-voice.js:293-322;public/index.html:179-183 |  |
| SFX-17 | 种子/重置未解；无默认调用 | public/audio-sfx.js:81-121 |  |
| SFX-19 | 仅查表函数；语义未解（SFX-19） | public/audio-music.js:223-229;public/audio-music-data.js:1746-1761 |  |
| SFX-20 | 只做清单标注，无播放 | public/audio/voice-manifest.json |  |
| SFX-21 | 算法一致但无默认调用（无播放） | public/audio-sfx.js:196-244 |  |
| SFX-22 | 仅规则函数；语义未定、无调用 | public/audio-sfx.js:53-70 |  |
| SFX-23 | 无种子；无默认调用 | public/audio-sfx.js:81-121 |  |
| SFX-28 | 边界文档一致；无触发实现 | public/audio-sfx.js:331-342 |  |
| SFX-29 | 等价性未证；无默认调用 | public/audio-sfx.js:13-25,53-70 |  |
| SFX-31 | 数据 rule.note 与仲裁冲突（应改）；表未接入播放 | public/audio/event-variants.json;public/audio-sfx.js:318-328,331-336 |  |
| VOI-03 | 单位语音（语言层）无媒体、无播放 | public/audio/voice-manifest.json;public/audio/unit-voice.json;public/audio/voice/*.wav |  |
| VOI-04 | 3 条 multi_source_unresolved 本应可播却未解，可播数 46≠52 | public/audio/voice-manifest.json |  |
| VOI-05 | 悬停字段/悬停音未实现（虽数据层未写 MouseoverSound） | public/audio-voice.js:18-20,45-52,135-146 |  |
| VOI-07 | 缺 ?button_gfx 这一种值的映射；控件是角色近似映射 | public/audio-voice.js:115-138 |  |
| VOI-09 | 仅两类事件；43 处发声未接全；进贡收发角色语义未证 | public/audio-sfx-events.js:37-90;public/index.html:181 |  |
| VOI-10 | 仅前向播放且事件来自日志增量；其余科技类提示未接；数值标识语义待证 | public/audio-sfx-events.js:37-61 |  |
| VOI-13 | CA 所列十余分支仅 3-4 支有实现；触发仅前向播放 | public/audio-sfx-events.js:48-61;public/index.html:181 |  |
| VOI-14 | 未按数据建模（无 dying/damage 索引）；可播性待证 | public/audio/unit-voice.json |  |
| VOI-15 | 只有事件索引；无变体、无媒体、无触发 | public/audio/unit-voice.json;public/audio-sfx.js:196-244 |  |
| VOI-16 | 与规范统计不符（106/71 vs 108/73；贸易车事件号不同）；未在清单覆盖 | public/audio/unit-voice.json;public/audio/voice-manifest.json |  |
| VOI-17 | 单位语音无变体抽取；默认无播放 | public/audio-sfx.js:196-244 |  |
| VOI-19 | 未按文明展开；无文明维度 | public/audio/unit-voice.json |  |

### 4.4 UNPROVEN（未证，11 条）

| 编号 | 规范要求 / 差距（gap） | 实现位置 impl_ref | 备注 |
|---|---|---|---|
| MUS-09 | 规范未解；按规范不得自造定位/衰减 | 未找到 |  |
| MUS-11 | 规范未解（MUS-U-07）；统计项无实现要求 | public/audio-music-data.js:15-1331 |  |
| MUS-14 | spec 终版已并入未解项 MUS-U-01；无切换实现 | 未找到 | 旧编号，终版无对应正文 |
| SFX-11 | 规范未解（触发时刻）；数据仅在表中备查 | public/audio/event-variants.json;public/audio-sfx.js:337-342 |  |
| SFX-13 | 规范未解；实现未引入自造限流 | 未找到 |  |
| SFX-16 | 非实现规则；规范未解 | 未找到 |  |
| SFX-18 | 规范未解；无播放故无限流 | 未找到 |  |
| SFX-25 | 无事件表数据可核；非行为规则 | 未找到 |  |
| SFX-32 | spec 未定义，无法核对 | 未找到 | 编号占位，规范未解 |
| SFX-33 | 空编号，无规则可核 | 未找到 | 编号占位，规范未解 |
| VOI-18 | 规范数据统计，未核对（非实现行为） | 未找到 |  |

## 5. 状态·时间·引擎线（回放时钟·帧与时间·引擎结构）

合计 54 条：冲突 0、未实现 15、部分 5、未证 4、仅开关 1、一致 29。

### 5.2 ABSENT（未实现，15 条）

| 编号 | 规范要求 / 差距（gap） | 实现位置 impl_ref | 备注 |
|---|---|---|---|
| ENG-03 | 结构差异，规范 §0 不判缺陷；网页 2D 合成 | public/app.js:1593;public/app.js:2034 |  |
| ENG-04 | 原版表面与程序对象未实现 | 未找到 |  |
| ENG-05 | 统一合成段不存在；分项光照/调色由独立脚本近似 | public/app.js:2034;public/colorlight.js:171 |  |
| ENG-06 | AA/边缘模糊/锐化段未实现 | 未找到 |  |
| ENG-07 | 泛光段未实现 | 未找到 |  |
| ENG-08 | 原版世界入口结构未实现 | public/app.js:1719 |  |
| ENG-12 | 原版选项→渲染字段映射未实现 | 未找到 |  |
| ENG-13 | 段进入条件无对应实现 | 未找到 | 补充行：由 CONTINUATION.md/THIRD.md 定义，不在 rule-inventory.json 的 engine 15 条内 |
| ENG-15 | 距离雾常量未实现 | 未找到 | 补充行：由 CONTINUATION.md/THIRD.md 定义，不在 rule-inventory.json 的 engine 15 条内 |
| ENG-16 | 中间表面体系未实现 | 未找到 |  |
| ENG-17 | 无 Combine 变体 | 未找到 |  |
| ENG-18 | 泛光抽头未实现 | 未找到 | 补充行：由 CONTINUATION.md/THIRD.md 定义，不在 rule-inventory.json 的 engine 15 条内 |
| ENG-21 | 整条原版管线未实现；结构差距不判缺陷 | public/app.js:1593 |  |
| ST-33 | 派生已存在但默认路径无显示消费 | 未找到 |  |
| ST-34 | 无市场价派生/显示 | 未找到 |  |

### 5.3 PARTIAL（部分，5 条）

| 编号 | 规范要求 / 差距（gap） | 实现位置 impl_ref | 备注 |
|---|---|---|---|
| ENG-10 | 规范"无 WebGL 着色程序"已过时；结构差距仍在（不判缺陷） | public/app.js:1596;public/app.js:2034;public/colorlight.js:171 |  |
| ST-14 | 缺省值语义只在派生层；app 未逐字段区分缺失与显式 -1 | public/app.js:2788;public/app.js:1998 |  |
| ST-31 | 条件修正未实现（本样例修正项为 0）；hpDisplay 置零由派生层做 | public/app.js:2509;public/app.js:491 |  |
| ST-36 | 已派生建造进度但默认未显示；训练/研究进度未实现（规范标注须待引擎验证） | public/app.js:2937;public/app.js:2660 |  |
| ST-37 | 文明名称未接 names.json；图标表仅本录像 8 文明硬编码 | public/app.js:2269;public/app.js:2671;public/app.js:2430 |  |

### 5.4 UNPROVEN（未证，4 条）

| 编号 | 规范要求 / 差距（gap） | 实现位置 impl_ref | 备注 |
|---|---|---|---|
| ENG-20 | 规范未解：出厂画质默认值缺 | 未找到 | 补充行：由 CONTINUATION.md/THIRD.md 定义，不在 rule-inventory.json 的 engine 15 条内 |
| ST-04 | 长录像观察值未在本样例核对 | 未找到 |  |
| ST-09 | 规范结论，无实现要求 | 未找到 |  |
| ST-12 | 数据结论，无实现要求 | 未找到 |  |

### 5.5 OPTIN（仅开关，1 条）

| 编号 | 规范要求 / 差距（gap） | 实现位置 impl_ref | 备注 |
|---|---|---|---|
| ST-42 | 符合定位；refcam 为显式对比开关 | public/app.js:865;public/app.js:4026 |  |

## 6. 零风险清单（ALIGNED，75 条，整场默认无需改动）

- **画面线**（22）：CAM-01、CAM-03、CAM-12、CAM-13、CAM-14、CAM-18、CAM-22、COL-03、COL-09、COL-21、COL-23、COL-24、COL-25、TER-20、SP-02、SP-04、SP-05、SP-10、SP-11、SP-25、SP-32、SP-33
- **界面与交互线**（16）：HUD-F-01-01、HUD-F-01-02、HUD-F-01-03、HUD-F-02-02、HUD-F-03-01、HUD-F-05-01、HUD-F-05-02、HUD-F-05-03、HUD-F-07-08、HUD-F-08-01、HUD-F-08-07、HUD-F-08-08、HUD-F-09-01、HUD-F-11-02、HUD-F-11-04、OV-11
- **声音线**（8）：MUS-03、MUS-07、SFX-01、SFX-02、SFX-30、VOI-01、VOI-02、VOI-06
- **状态·时间·引擎线**（29）：ST-01、ST-02、ST-03、ST-05、ST-06、ST-07、ST-08、ST-10、ST-11、ST-13、ST-20、ST-21、ST-22、ST-23、ST-24、ST-25、ST-26、ST-30、ST-32、ST-35、ST-38、ST-40、ST-41、ENG-01、ENG-02、ENG-09、ENG-11、ENG-14、ENG-19

## 7. 阅读与使用说明

1. 每条编号的完整七列（规范陈述 statement、状态、实现位置、判定依据 evidence、差距 gap、备注）在 `tracks/*.tsv`；线内排序与分组说明见 `tracks/*.md`。
2. CONFLICT 是必须先改的硬冲突：默认行为与规范明确相反，或默认启用了规范明令禁止的拟合/无依据参数（AGENTS.md 总体原则第 2 条）。
3. ABSENT 是规范有要求、默认无实现；PARTIAL 是已有实现但缺条件/缺数据/缺通道；UNPROVEN 是规范本身未解或静态无法判定，不属实现缺陷，归 `UNRESOLVED-WORKITEMS.md`；OPTIN 是只在显式开关后才生效，不计入默认一致。
4. 本清单不含任何像素评分、截图或听感结论；逻辑一致而表现不同的项只归第二步精确对比记录（AGENTS.md 第九之二节）。

