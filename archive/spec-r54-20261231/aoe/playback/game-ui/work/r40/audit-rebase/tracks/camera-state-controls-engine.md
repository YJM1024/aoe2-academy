# 镜头·状态·操作·引擎 · 逻辑一致性核对（R40 重基）

- 被测：`playback/game-ui/public`（R39 晋升后正式默认；app.js sha256 0e12652b…、index.html cda778cb…、app.css 097e7f91…）。
- 口径：以当前正式默认（无 URL 开关）为准；ALIGNED/PARTIAL 默认生效，OPTIN 仅显式开关，ABSENT 缺失，CONFLICT 默认与规范相反或启用拟合项，UNPROVEN 规范未解/静态不可判。
- 方法：只读静态核对；未改 `public/`，未启动浏览器或游戏。台账由 R39 行号映射后逐条实读新默认复核。
- 规则来源：`work/p1-spec/p1-camera/`、`work/p1-spec/p1-state-time/`、`work/p1-spec/p1-controls/`、`work/p1-spec/p1-engine/`。

## 统计

| 一致 | 部分 | 未实现 | 冲突 | 未证 | 仅开关 | 合计 |
|---:|---:|---:|---:|---:|---:|---:|
| 38 | 19 | 22 | 0 | 9 | 3 | 91 |

## 未实现（22 条）

| 编号 | 规范陈述 | 实现位置 | 差距/未解 |
|---|---|---|---|
| CAM-02 | 原版向脚本暴露 xsSetViewPosition/xsSetZoom，playerId=-1 表示本地，否则须为当前视角玩家 | 未找到 | 网页无脚本层，接口不可用；不构成回放视觉差异 |
| CAM-09 | 原版镜头对象字段布局（位置/位移/起点/终点/距离/进度/时长/历史/缩放等偏移） | 未找到 | 原版对象布局描述，不适用于网页状态 |
| CAM-19 | 修订：可见格范围由 0x15c0f40 计算写 +0x1c8..+0x1fc，外扩 4 格，0x15b2f40 起消费 | 未找到 | 原版可见格循环未实现 |
| CAM-21 | 视野裁剪按相机位置+视口+每格投影推算可见格，向外各留 4 格；绘制循环只遍历该范围 | 未找到 | 精确闭式规范仍部分未解；网页为屏幕边距过滤 |
| ST-33 | 显示速度因子：静态 master 为移动类（17/18/20/21）时乘精灵基础速度，用静态 master | 未找到 | 派生已存在但默认路径无显示消费 |
| ST-34 | 市场价 i=price*100，o=i*tradeVigRate+0.5，sell=floor(i-o)，buy=floor(max(i+o,25)) | 未找到 | 无市场价派生/显示 |
| CTL-04 | 多选由 StatusLabel 显示 "%s %d%%\n%s" 统计；ObjectStats @(190,60) | public/app.js:3381 | 无多选与统计区 |
| CTL-07 | Buttons @(45,90) 80x80 5x4 网格 Button11..；GroupButtons @(590,412) Button0..20 共 21 格 | public/app.js:2911;public/app.js:2912 | 纯函数未接入，无绘制路径 |
| CTL-11 | 字符串事件 StartPopFlash→+0x2d0=now+1200ms、StopPopFlash 清并置 Idle 状态位 8、LowPop→now%2000<1000 置色；尾部按 /end-now//200 或  | public/app.js:2886;public/app.js:2893 | 人口闪烁与 Idle 四态未实现 |
| ENG-03 | 渲染按帧函数 0x10290c5c0 固定顺序：清屏→状态刷新→RT→世界→两次后处理→合成→AA→界面尾段→条件泛光 | public/app.js:1834;public/app.js:2283 | 结构差异，规范 §0 不判缺陷；网页 2D 合成 |
| ENG-04 | 初始化建 9 张命名中间表面与 CopyDirect/Combine/antialias 等着色程序对象 | 未找到 | 原版表面与程序对象未实现 |
| ENG-05 | CombineTerrainSpriteSMP 每帧按名写约 60 个合成参数（雾、颜色校正、泛光、暗角、AA、光照等） | public/app.js:2283;public/colorlight.js:171 | 统一合成段不存在；分项光照/调色由独立脚本近似 |
| ENG-06 | 合成后若 AA/EdgeBlur/Unsharp 任一非零，读开关与强度，执行 antialias 着色程序 | 未找到 | AA/边缘模糊/锐化段未实现 |
| ENG-07 | 泛光为独立后处理：CopyDirect→quarter，按返回码选 4/8/12/16 抽头横纵滤波，gDoBloom 合回 | 未找到 | 泛光段未实现 |
| ENG-08 | 世界入口 0x102957910 汇集地形/水/精灵/粒子/界面线框，其后接后处理段 | public/app.js:1960 | 原版世界入口结构未实现 |
| ENG-12 | 每帧开头从选项对象读画质选项并换算渲染字段（CC/CCI、Bloom、Vignette、Fog、Gamma、EdgeBlur、Unsharp、AA 等） | 未找到 | 原版选项→渲染字段映射未实现 |
| ENG-13 | 段进入条件：AA/EdgeBlur/Unsharp 任一非零进 AA 段；AO_Bloom 非零进泛光段；FogBorder 有例外 | 未找到 | 段进入条件无对应实现 |
| ENG-15 | 距离雾常量在合成段写死开启、强度 1.0（fmov 1.0），不读选项 37/38；可见强度 0.25、颜色 [0.25,0.25,0.25] | 未找到 | 距离雾常量未实现 |
| ENG-16 | 9 张中间表面尺寸按 1x/2x/1/4 派生，格式选择器仅 0x17/0x16 两种 | 未找到 | 中间表面体系未实现 |
| ENG-17 | Combine 变体由图形能力等级决定：>9_3 用 SMP，否则 CheapNoise | 未找到 | 无 Combine 变体 |
| ENG-18 | 泛光抽头由高斯核 σ 计算 ceil(n) 截断 16：σ<1→4、1..5/3→8、5/3..7/3→12、≥7/3→16；默认 σ=3.75 得 16 抽头 | 未找到 | 泛光抽头未实现 |
| ENG-21 | 全链路渲染管线总表：0 帧入口/1 选项映射/2 状态刷新/3 RT/4 世界/5 后处理/6 合成/7 AA/8 界面尾帧/9 泛光/10 呈现 | public/app.js:1834 | 整条原版管线未实现；结构差距不判缺陷 |

## 部分实现（19 条）

| 编号 | 规范陈述 | 实现位置 | 差距/未解 |
|---|---|---|---|
| CAM-04 | 立即到位先按世界尺寸半幅夹取；新旧任一轴差>3.0 时把旧位置压入容量 10 的历史 | public/app.js:763-784 | 夹取高度来源 0x10420e0 返回值未完全证；[0x5b40]/[0x5b44] 上界语义未定；10 条历史只记录未被消费。 |
| CAM-05 | 限时移动用另一套边界 [0,mapDim-0.05]，并记录起点/终点/位移/初始距离/进度/时长 | public/app.js:785-806 | mapDim 语义未定（暂按地图宽/高）；调用节奏（每真实数据帧一次）未证。 |
| CAM-07 | 跟随目标按两轴取整距离三档：≤2 不动，>14 立即到位，否则限时移动（时长 -1） | public/app.js:808-829 | 调用节奏（0xf561a0 调用方）未证；与 ViewLock 绑定未证；过渡中不重开为自定规则。 |
| CAM-17 | 高度场每格 z=值*0.4082483；实心地形顶点 z=角点掩码*0.8426971；每升一级实心上移 49.539px | public/app.js:749;public/app.js:763-771;public/app.js:830-833 | 实心地形顶点 z 系数 0.8426971 未实现；高度单位按 elevation-level 假设未证。 |
| CAM-20 | 网页换算差异 8 项：缺高度、中心写死 960/540、缩放默认/夹取无依据、缺档位映射、缺过渡、缺位置夹取、帧间线性插值、默认不启用录像镜头 | public/app.js:920;public/app.js:747;public/app.js:838;public/app.js:985 | 位置夹取/平滑/历史未实现；现状以 CAM-23 终版清单为准 |
| CAM-23 | 终版 11 项替换清单：高度/中心/缩放区间/映射/过渡/位置边界/历史与平滑/事件驱动镜头/占位默认/可见格/反变换 | public/app.js:920;public/app.js:838;public/app.js:985;public/app.js:4337 | 第 6、7、8、10 项未完成；回放默认已启用 VIEWLOCK 轨道（3801） |
| ST-14 | 未写字段按默认值读（currentEra 缺省 0=Dark、built 缺省 false），但不等于未知；ResearchState.state 缺失与显式 -1 含义不同 | public/app.js:3087-3090;public/app.js:2081 | 缺省值语义只在派生层；app 未逐字段区分缺失与显式 -1 |
| ST-31 | maxHp 基础式 ownMaster?.hp ?? staticMaster.hp，条件修正只在特定字段/任务；alive=state===2；isDead=state>2，hpDisplay=isDead?0:hp | public/app.js:2771;public/app.js:492 | 条件修正未实现（本样例修正项为 0）；hpDisplay 置零由派生层做 |
| ST-36 | 建造进度只对未建成建筑派生（buildPts/buildPtsRequired 不截断）；训练/研究进度分母来自主数据表，引擎换算待验证 | public/app.js:3229;public/app.js:2922 | 已派生建造进度但默认未显示；训练/研究进度未实现（规范标注须待引擎验证） |
| ST-37 | 颜色 0..7 枚举（8=Gaia）；文明名取 names.json civs[].name_zh（63 条）；gameStatus 0/1/2；facet 只留原值 0..87 | public/app.js:2526;public/app.js:2933;public/app.js:2692 | 文明名称未接 names.json；图标表仅本录像 8 文明硬编码 |
| CTL-01 | CommandPanel 在左下，开合整体平移 xopen=2404/xclosed=1178，高 413（3840 基准）；底图 BackgroundRight 1888x413 右上 / BackgroundLeft | public/app.css:133;public/index.html:120;public/app.js:3042 | 无开合平移，未用 BackgroundLeft；尺寸位置为测量值 |
| CTL-02 | ObjectName/ObjectImage/HP 三件套/ChargeProgress/StatIconHpRegeneration/Loss：文本 trunc(cur)/trunc(max)，进度 clamp(cur | public/app.js:2768;public/app.js:2771;public/app.js:2791 | 蓄力/速率图标缺数据未绘；图标来自手写映射表而非 iconId 派生 |
| CTL-03 | 所属方取 +0xe0 玩家名，ObjectOwnerStance 取 +0xd8 外交姿态，均直接 setText | public/app.js:2763-2765;public/app.js:2777-2780;public/app.js:2793-2802 | 盟友/自身姿态文案未证（留空）；字体与描边大小为拟合；外交姿态取自 hpR30Relation 而未直接取 +0xd8 |
| CTL-08 | 回放模式用 ReplayButtons @(45,92) 70x70：SwitchStatView、WatchPlayer、ViewLock、FogOfWar、AllVisible、DemoLoop、Prev/NextC | public/index.html:87;public/app.js:3426;public/audio-voice.js:116 | WatchPlayer 无功能；复选点击音未按 ?button_ui；速度倍率未证 |
| CTL-09 | ResourcePanel 控件：Idle、IdleWorkers、AgeUp、AgeBar/AgeTextLabel 380x50、四资源 Workers、PopulationCount、PopulationFlash | public/app.js:3012;public/index.html:34;public/index.html:35 | 仅实现四资源/人口/时代文本/静态 Idle 图；其余控件缺 |
| CTL-10 | 资源栏由 " MIR" 消息按偏移映射 12 项显示表（四资源、Workers、PopulationCount "%d/%d"、IdleWorkers +0x44 等）并逐帧 setText | public/app.js:3077-3092;public/app.js:3058-3081 | 数值来源仍为派生值非 MIR；Workers/Idle 未显示；人口上限语义未证。 |
| CTL-12 | AgeTextLabel idx=trunc(min(+0x294+(progress!=0?1:0),3))；AgeUp 按钮按 idx*3 行设四态；AgeBar progress=clamp(+0x298,0,1) | public/app.js:3046-3081;public/app.js:3094-3103;public/index.html:31-32;public/app.css:27-32 | +0x294/+0x298 非直读（进度为研究进度÷升级时长还原）；AgeUp 四态按钮、PopulationFlash(+0x288) 未实现；盾仅 Normal。 |
| CTL-13 | MapPanel 1940x413；MapView 720x400、Image 696x375；按 minimapGroup/RM2/FM2/H33/VM2/HX 等规则绘制地形色、光照、雾、单位、聚焦框(0.6 线宽) | public/app.js:2330;public/app.js:2320;public/app.js:2453 | 仅基础绘制；颜色表来源为候选未证；多数状态层未实现 |
| ENG-10 | 现有网页用 Canvas 2D 逐层合成，无 WebGL 着色程序、9 张中间表面、泛光/抗锯齿段；属结构差距不判缺陷 | public/app.js:1837;public/app.js:2283;public/colorlight.js:171 | 规范"无 WebGL 着色程序"已过时；结构差距仍在（不判缺陷） |

## 未证（规范未解或静态不可判）（9 条）

| 编号 | 规范陈述 | 实现位置 | 差距/未解 |
|---|---|---|---|
| CAM-08 | CA 对照：48 px/格、scale=1.2^zoomLevel、min/maxScale、位置夹取与指数跟随 | public/app.js:918;public/app.js:748 | 规范未解：CA 对照非原版依据；投影公式后由 CAM-12 证实 |
| CAM-10 | 本轮未找到高程如何进入屏幕位置；BVector 只读 float2；地图带高程等级 | public/app.js:920;public/app.js:1901 | 规范未解：CAM-10 自身未闭合，按 CAM-15/17 复核 |
| CAM-11 | 本轮未找到镜头相关的视野裁剪逻辑 | public/app.js:1916;public/app.js:1963 | 规范未解：原条已被 CAM-19/21 修订 |
| CAM-16 | 本轮未定位视野裁剪，也未把 VIEWLOCK 写入与镜头位置字段接上 | 未找到 | 规范未解：原条已被修订 |
| ST-04 | 长录像另有 13ms 基础 tick 与 18ms 漂移段，是观察值不是协议保证 | 未找到 | 长录像观察值未在本样例核对 |
| ST-09 | 可行性边界：A 口径（帧对齐+显示插值+任意寻址）可行，B 口径不可行 | 未找到 | 规范结论，无实现要求 |
| ST-12 | 录像正文动作记录与引擎命令流同数（ACTION 94,045=Frame.command 94,045） | 未找到 | 数据结论，无实现要求 |
| CTL-14 | MapView 输入处理 0x103614424：命中测试、按下→锁定→拖动状态机，写事件 0x22 投递队列；消费方（→相机）待验证 | 未找到 | 规范未解：0x22 消费方与移动量换算未证；网页亦无小地图交互 |
| ENG-20 | 未取得按预设档位的字段初值表；游戏数据目录无该表；本机偏好只存当前值 | 未找到 | 规范未解：出厂画质默认值缺 |

## 仅显式开关生效（3 条）

| 编号 | 规范陈述 | 实现位置 | 差距/未解 |
|---|---|---|---|
| ST-42 | 参考相机预设是 18 张参考截图的镜头位姿，仅逐张对照，不能当回放时间线 | public/app.js:948;public/app.js:4326 | 符合定位；refcam 为显式对比开关 |
| CTL-05 | 生产 Progress 进度=clamp(+0xd0/100,0,1)；CA：生产 progress=workDone/W、研究 progress=researchProgress/M，W 含训练因子 | public/app.js:2922;public/app.js:2968 | 默认不可见；仅 293 一个对象有标定 work，非通用 W；研究进度无 |
| CTL-06 | QueueButtons 63 槽、每行 14、x0=30 步70、y0=30 步68、上限64；首项在左进度区，其余入队，unitCount 展开 | public/app.js:2835;public/app.js:2988;public/app.js:2752 | 默认不可见；5x3 非可见满排；滚动偏移/可见判据规范未解 U-1 |

## 零风险（一致）清单（38 条）

CAM-01、CAM-03、CAM-06、CAM-12、CAM-13、CAM-14、CAM-15、CAM-18、CAM-22、ST-01、ST-02、ST-03、ST-05、ST-06、ST-07、ST-08、ST-10、ST-11、ST-13、ST-20、ST-21、ST-22、ST-23、ST-24、ST-25、ST-26、ST-30、ST-32、ST-35、ST-38、ST-40、ST-41、ENG-01、ENG-02、ENG-09、ENG-11、ENG-14、ENG-19

## 本轮改判/重写的条目（R39 → R40）

- **CAM-04 → PARTIAL**：规范 CAM-04；R39 已实现 camImmediateSet：x 夹 [0,0.5h+W]、y 夹 [−0.5h,H]，/dx/>3 或 /dy/>3 压旧位置入容量 10 历史。高度项取每格 elevLevel，上界按地图宽/高。。
- **CAM-05 → PARTIAL**：规范 CAM-05；R39 已实现 camTimedBegin/camTimedAdvance：目标夹 [0,mapDim−0.05]，记录 sx/sy/tx/ty/dx/dy/d0/prog/T，按 p=min(prog,d0−prog) 推进，T>0 用 p/T，T≤0 用 (3p/d0+0.5)d0。。
- **CAM-06 → ALIGNED**：规范 CAM-06；R39 默认改引擎状态机：camTimedAdvance 用对称进度 p=min(prog,d0−prog)，T>0 增量 (p/T)dt、T≤0 增量 (3(p/d0)+0.5)d0 dt，位置=起点+(prog/d0)×位移；applyFrameCamera 用状态机位置；旧线性插值仅 ?camlegacy=1。。
- **CAM-07 → PARTIAL**：规范 CAM-07；R39 已实现 camFollowTarget 三档：两轴 /trunc/≤2 不动、任一 >14 立即到位、否则 camTimedBegin(T=−1)；过渡进行中不重开。camSmoothArrive 仅播放中相邻真实帧调用。。
- **CAM-15 → ALIGNED**：规范 CAM-15；worldToScreen 减 CAM_Z_LIFT(48√1.5)×z×cam.s；R39 起全部精灵/血条/血条投影统一走 spriteScreen(r)，z=r.z×0.4082483（=24.000px/级 at s=1）；?camz=0 可关。。
- **CTL-10 → PARTIAL**：规范 CTL-10；资源四值与人口/上限仍来自 hud-players 派生（非 MIR 消息）；R39 起 AgeBar/时代文字已由升级研究进度驱动，但 Workers/IdleWorkers 仍未显示。。
- **CTL-12 → PARTIAL**：规范 CTL-12；R39-agebar 已整段替换：默认删像素拟合窗口，标签 idx=min(cur+(p>0?1:0),3)，p=研究进度 MakeTechAction(researchProgress)/130·160·190，clamp[0,1] 写 AgeBar；盾取当前时代 Normal。。

全部 351 条逐行台账见 `tracks/*.tsv`；汇总见 `results/ledger-summary.md`；主报告见 `LOGIC-ACCEPTANCE-R40.md`。
