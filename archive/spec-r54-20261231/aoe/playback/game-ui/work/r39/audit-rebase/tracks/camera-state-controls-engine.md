# 镜头·状态·操作·引擎 · 逻辑一致性核对（R39 基线重定位）

- 口径：以当前正式默认（无 URL 开关）为准；ALIGNED/PARTIAL 默认生效，OPTIN 仅显式开关，ABSENT 缺失，CONFLICT 默认与规范相反或启用拟合项，UNPROVEN 规范未解/静态不可判。
- 方法：只读静态核对；未改 `public/`，未启动浏览器或游戏。
- 规则来源：`work/p1-spec/p1-camera/`、`work/p1-spec/p1-state-time/`、`work/p1-spec/p1-controls/`、`work/p1-spec/p1-engine/`。

## 统计

| 一致 | 部分 | 未实现 | 冲突 | 未证 | 仅开关 | 合计 |
|---:|---:|---:|---:|---:|---:|---:|
| 36 | 16 | 25 | 2 | 9 | 3 | 91 |

## 冲突（默认与规范相反/启用拟合项）（2 条）

| 编号 | 规范陈述 | 实现位置 | 差距/未解 |
|---|---|---|---|
| CAM-06 | 平滑推进按对称进度 p=min(progress,d0-progress)：T>0 增量=(p/T)dt 的 S 形，T≤0 增量=(3p/d0+0.5)d0dt | public/app.js:886;public/app.js:4127;public/app.js:4033 | 原版 S 形缓动未实现，默认以无依据的帧间线性插值替代 |
| CTL-12 | AgeTextLabel idx=trunc(min(+0x294+(progress!=0?1:0),3))；AgeUp 按钮按 idx*3 行设四态；AgeBar progress=clamp(+0x298,0,1) | public/app.js:2786;public/app.js:2789;public/app.js:2753 | 默认启用像素拟合窗口（无引擎依据）驱动年龄标签；AgeUp/AgeBar/PopulationFlash 未实现（+0x290、+0x58 未接） |

## 未实现（25 条）

| 编号 | 规范陈述 | 实现位置 | 差距/未解 |
|---|---|---|---|
| CAM-02 | 原版向脚本暴露 xsSetViewPosition/xsSetZoom，playerId=-1 表示本地，否则须为当前视角玩家 | 未找到 | 网页无脚本层，接口不可用；不构成回放视觉差异 |
| CAM-04 | 立即到位先按世界尺寸半幅夹取；新旧任一轴差>3.0 时把旧位置压入容量 10 的历史 | 未找到 | 两套位置夹取与 10 条历史均未实现 |
| CAM-05 | 限时移动用另一套边界 [0,mapDim-0.05]，并记录起点/终点/位移/初始距离/进度/时长 | 未找到 | 限时移动边界与状态字段未实现 |
| CAM-07 | 跟随目标按两轴取整距离三档：≤2 不动，>14 立即到位，否则限时移动（时长 -1） | 未找到 | 三档跟随未实现；与 ViewLock 绑定未证 |
| CAM-09 | 原版镜头对象字段布局（位置/位移/起点/终点/距离/进度/时长/历史/缩放等偏移） | 未找到 | 原版对象布局描述，不适用于网页状态 |
| CAM-19 | 修订：可见格范围由 0x15c0f40 计算写 +0x1c8..+0x1fc，外扩 4 格，0x15b2f40 起消费 | 未找到 | 原版可见格循环未实现 |
| CAM-21 | 视野裁剪按相机位置+视口+每格投影推算可见格，向外各留 4 格；绘制循环只遍历该范围 | 未找到 | 精确闭式规范仍部分未解；网页为屏幕边距过滤 |
| ST-33 | 显示速度因子：静态 master 为移动类（17/18/20/21）时乘精灵基础速度，用静态 master | 未找到 | 派生已存在但默认路径无显示消费 |
| ST-34 | 市场价 i=price*100，o=i*tradeVigRate+0.5，sell=floor(i-o)，buy=floor(max(i+o,25)) | 未找到 | 无市场价派生/显示 |
| CTL-04 | 多选由 StatusLabel 显示 "%s %d%%\n%s" 统计；ObjectStats @(190,60) | public/app.js:3081 | 无多选与统计区 |
| CTL-07 | Buttons @(45,90) 80x80 5x4 网格 Button11..；GroupButtons @(590,412) Button0..20 共 21 格 | public/app.js:2649;public/app.js:2650 | 纯函数未接入，无绘制路径 |
| CTL-11 | 字符串事件 StartPopFlash→+0x2d0=now+1200ms、StopPopFlash 清并置 Idle 状态位 8、LowPop→now%2000<1000 置色；尾部按 /end-now//200 或  | public/app.js:2624;public/app.js:2631 | 人口闪烁与 Idle 四态未实现 |
| ENG-03 | 渲染按帧函数 0x10290c5c0 固定顺序：清屏→状态刷新→RT→世界→两次后处理→合成→AA→界面尾段→条件泛光 | public/app.js:1593;public/app.js:2034 | 结构差异，规范 §0 不判缺陷；网页 2D 合成 |
| ENG-04 | 初始化建 9 张命名中间表面与 CopyDirect/Combine/antialias 等着色程序对象 | 未找到 | 原版表面与程序对象未实现 |
| ENG-05 | CombineTerrainSpriteSMP 每帧按名写约 60 个合成参数（雾、颜色校正、泛光、暗角、AA、光照等） | public/app.js:2034;public/colorlight.js:171 | 统一合成段不存在；分项光照/调色由独立脚本近似 |
| ENG-06 | 合成后若 AA/EdgeBlur/Unsharp 任一非零，读开关与强度，执行 antialias 着色程序 | 未找到 | AA/边缘模糊/锐化段未实现 |
| ENG-07 | 泛光为独立后处理：CopyDirect→quarter，按返回码选 4/8/12/16 抽头横纵滤波，gDoBloom 合回 | 未找到 | 泛光段未实现 |
| ENG-08 | 世界入口 0x102957910 汇集地形/水/精灵/粒子/界面线框，其后接后处理段 | public/app.js:1719 | 原版世界入口结构未实现 |
| ENG-12 | 每帧开头从选项对象读画质选项并换算渲染字段（CC/CCI、Bloom、Vignette、Fog、Gamma、EdgeBlur、Unsharp、AA 等） | 未找到 | 原版选项→渲染字段映射未实现 |
| ENG-13 | 段进入条件：AA/EdgeBlur/Unsharp 任一非零进 AA 段；AO_Bloom 非零进泛光段；FogBorder 有例外 | 未找到 | 段进入条件无对应实现 |
| ENG-15 | 距离雾常量在合成段写死开启、强度 1.0（fmov 1.0），不读选项 37/38；可见强度 0.25、颜色 [0.25,0.25,0.25] | 未找到 | 距离雾常量未实现 |
| ENG-16 | 9 张中间表面尺寸按 1x/2x/1/4 派生，格式选择器仅 0x17/0x16 两种 | 未找到 | 中间表面体系未实现 |
| ENG-17 | Combine 变体由图形能力等级决定：>9_3 用 SMP，否则 CheapNoise | 未找到 | 无 Combine 变体 |
| ENG-18 | 泛光抽头由高斯核 σ 计算 ceil(n) 截断 16：σ<1→4、1..5/3→8、5/3..7/3→12、≥7/3→16；默认 σ=3.75 得 16 抽头 | 未找到 | 泛光抽头未实现 |
| ENG-21 | 全链路渲染管线总表：0 帧入口/1 选项映射/2 状态刷新/3 RT/4 世界/5 后处理/6 合成/7 AA/8 界面尾帧/9 泛光/10 呈现 | public/app.js:1593 | 整条原版管线未实现；结构差距不判缺陷 |

## 部分实现（16 条）

| 编号 | 规范陈述 | 实现位置 | 差距/未解 |
|---|---|---|---|
| CAM-15 | 原版投影含 z 通道：世界 z 每 +1 屏幕竖向上移 48√1.5*s 像素 | public/app.js:748;public/app.js:837;public/app.js:1803 | 精灵高程用 24px（无依据、与 58.79 不一致）；多数精灵无 z 输入 |
| CAM-17 | 高度场每格 z=值*0.4082483；实心地形顶点 z=角点掩码*0.8426971；每升一级实心上移 49.539px | public/app.js:1630;public/app.js:1660;public/app.js:1649 | 实心地形顶点 z 系数 0.8426971 未实现 |
| CAM-20 | 网页换算差异 8 项：缺高度、中心写死 960/540、缩放默认/夹取无依据、缺档位映射、缺过渡、缺位置夹取、帧间线性插值、默认不启用录像镜头 | public/app.js:837;public/app.js:746;public/app.js:755;public/app.js:896 | 位置夹取/平滑/历史未实现；现状以 CAM-23 终版清单为准 |
| CAM-23 | 终版 11 项替换清单：高度/中心/缩放区间/映射/过渡/位置边界/历史与平滑/事件驱动镜头/占位默认/可见格/反变换 | public/app.js:837;public/app.js:755;public/app.js:896;public/app.js:4033 | 第 6、7、8、10 项未完成；回放默认已启用 VIEWLOCK 轨道（3801） |
| ST-14 | 未写字段按默认值读（currentEra 缺省 0=Dark、built 缺省 false），但不等于未知；ResearchState.state 缺失与显式 -1 含义不同 | public/app.js:2788;public/app.js:1998 | 缺省值语义只在派生层；app 未逐字段区分缺失与显式 -1 |
| ST-31 | maxHp 基础式 ownMaster?.hp ?? staticMaster.hp，条件修正只在特定字段/任务；alive=state===2；isDead=state>2，hpDisplay=isDead?0:hp | public/app.js:2509;public/app.js:491 | 条件修正未实现（本样例修正项为 0）；hpDisplay 置零由派生层做 |
| ST-36 | 建造进度只对未建成建筑派生（buildPts/buildPtsRequired 不截断）；训练/研究进度分母来自主数据表，引擎换算待验证 | public/app.js:2937;public/app.js:2660 | 已派生建造进度但默认未显示；训练/研究进度未实现（规范标注须待引擎验证） |
| ST-37 | 颜色 0..7 枚举（8=Gaia）；文明名取 names.json civs[].name_zh（63 条）；gameStatus 0/1/2；facet 只留原值 0..87 | public/app.js:2269;public/app.js:2671;public/app.js:2430 | 文明名称未接 names.json；图标表仅本录像 8 文明硬编码 |
| CTL-01 | CommandPanel 在左下，开合整体平移 xopen=2404/xclosed=1178，高 413（3840 基准）；底图 BackgroundRight 1888x413 右上 / BackgroundLeft | public/app.css:129;public/index.html:117;public/app.js:2776 | 无开合平移，未用 BackgroundLeft；尺寸位置为测量值 |
| CTL-02 | ObjectName/ObjectImage/HP 三件套/ChargeProgress/StatIconHpRegeneration/Loss：文本 trunc(cur)/trunc(max)，进度 clamp(cur | public/app.js:2506;public/app.js:2509;public/app.js:2529 | 蓄力/速率图标缺数据未绘；图标来自手写映射表而非 iconId 派生 |
| CTL-03 | 所属方取 +0xe0 玩家名，ObjectOwnerStance 取 +0xd8 外交姿态，均直接 setText | public/app.js:2501-2503;public/app.js:2515-2518;public/app.js:2531-2540 | 盟友/自身姿态文案未证（留空）；字体与描边大小为拟合；外交姿态取自 hpR30Relation 而未直接取 +0xd8 |
| CTL-08 | 回放模式用 ReplayButtons @(45,92) 70x70：SwitchStatView、WatchPlayer、ViewLock、FogOfWar、AllVisible、DemoLoop、Prev/NextC | public/index.html:84;public/app.js:3126;public/audio-voice.js:116 | WatchPlayer 无功能；复选点击音未按 ?button_ui；速度倍率未证 |
| CTL-09 | ResourcePanel 控件：Idle、IdleWorkers、AgeUp、AgeBar/AgeTextLabel 380x50、四资源 Workers、PopulationCount、PopulationFlash | public/app.js:2750;public/index.html:32;public/index.html:33 | 仅实现四资源/人口/时代文本/静态 Idle 图；其余控件缺 |
| CTL-10 | 资源栏由 " MIR" 消息按偏移映射 12 项显示表（四资源、Workers、PopulationCount "%d/%d"、IdleWorkers +0x44 等）并逐帧 setText | public/app.js:2610;public/app.js:2750;public/app.js:2806 | 数值来源不同（派生值 vs MIR）；空闲/工人/年龄进度未接入 |
| CTL-13 | MapPanel 1940x413；MapView 720x400、Image 696x375；按 minimapGroup/RM2/FM2/H33/VM2/HX 等规则绘制地形色、光照、雾、单位、聚焦框(0.6 线宽) | public/app.js:2081;public/app.js:2071;public/app.js:2204 | 仅基础绘制；颜色表来源为候选未证；多数状态层未实现 |
| ENG-10 | 现有网页用 Canvas 2D 逐层合成，无 WebGL 着色程序、9 张中间表面、泛光/抗锯齿段；属结构差距不判缺陷 | public/app.js:1596;public/app.js:2034;public/colorlight.js:171 | 规范"无 WebGL 着色程序"已过时；结构差距仍在（不判缺陷） |

## 未证（规范未解或静态不可判）（9 条）

| 编号 | 规范陈述 | 实现位置 | 差距/未解 |
|---|---|---|---|
| CAM-08 | CA 对照：48 px/格、scale=1.2^zoomLevel、min/maxScale、位置夹取与指数跟随 | public/app.js:835;public/app.js:747 | 规范未解：CA 对照非原版依据；投影公式后由 CAM-12 证实 |
| CAM-10 | 本轮未找到高程如何进入屏幕位置；BVector 只读 float2；地图带高程等级 | public/app.js:837;public/app.js:1660 | 规范未解：CAM-10 自身未闭合，按 CAM-15/17 复核 |
| CAM-11 | 本轮未找到镜头相关的视野裁剪逻辑 | public/app.js:1675;public/app.js:1722 | 规范未解：原条已被 CAM-19/21 修订 |
| CAM-16 | 本轮未定位视野裁剪，也未把 VIEWLOCK 写入与镜头位置字段接上 | 未找到 | 规范未解：原条已被修订 |
| ST-04 | 长录像另有 13ms 基础 tick 与 18ms 漂移段，是观察值不是协议保证 | 未找到 | 长录像观察值未在本样例核对 |
| ST-09 | 可行性边界：A 口径（帧对齐+显示插值+任意寻址）可行，B 口径不可行 | 未找到 | 规范结论，无实现要求 |
| ST-12 | 录像正文动作记录与引擎命令流同数（ACTION 94,045=Frame.command 94,045） | 未找到 | 数据结论，无实现要求 |
| CTL-14 | MapView 输入处理 0x103614424：命中测试、按下→锁定→拖动状态机，写事件 0x22 投递队列；消费方（→相机）待验证 | 未找到 | 规范未解：0x22 消费方与移动量换算未证；网页亦无小地图交互 |
| ENG-20 | 未取得按预设档位的字段初值表；游戏数据目录无该表；本机偏好只存当前值 | 未找到 | 规范未解：出厂画质默认值缺 |

## 仅显式开关生效（3 条）

| 编号 | 规范陈述 | 实现位置 | 差距/未解 |
|---|---|---|---|
| ST-42 | 参考相机预设是 18 张参考截图的镜头位姿，仅逐张对照，不能当回放时间线 | public/app.js:865;public/app.js:4026 | 符合定位；refcam 为显式对比开关 |
| CTL-05 | 生产 Progress 进度=clamp(+0xd0/100,0,1)；CA：生产 progress=workDone/W、研究 progress=researchProgress/M，W 含训练因子 | public/app.js:2660;public/app.js:2706 | 默认不可见；仅 293 一个对象有标定 work，非通用 W；研究进度无 |
| CTL-06 | QueueButtons 63 槽、每行 14、x0=30 步70、y0=30 步68、上限64；首项在左进度区，其余入队，unitCount 展开 | public/app.js:2573;public/app.js:2726;public/app.js:2490 | 默认不可见；5x3 非可见满排；滚动偏移/可见判据规范未解 U-1 |

## 零风险（一致）清单（36 条）

CAM-01、CAM-03、CAM-12、CAM-13、CAM-14、CAM-18、CAM-22、ST-01、ST-02、ST-03、ST-05、ST-06、ST-07、ST-08、ST-10、ST-11、ST-13、ST-20、ST-21、ST-22、ST-23、ST-24、ST-25、ST-26、ST-30、ST-32、ST-35、ST-38、ST-40、ST-41、ENG-01、ENG-02、ENG-09、ENG-11、ENG-14、ENG-19

## 本轮改判说明（R38 → R39 正式默认 `b666a33d`）

- **CTL-03 → PARTIAL**：规范CTL-03。R38-CCTL2 默认开：所属名=玩家名+(文明) 取玩家色（UIColors Text）右对齐画于 2533-2534；敌对关系画「敌对」（2537-2539）；存在性由 +0xd8 类推得，非直接读字段。

全部 351 条逐行台账见 `tracks/*.tsv`；汇总见 `results/ledger-summary.md`、`FINDINGS.md`；主报告见 `LOGIC-ACCEPTANCE-R39.md`。
