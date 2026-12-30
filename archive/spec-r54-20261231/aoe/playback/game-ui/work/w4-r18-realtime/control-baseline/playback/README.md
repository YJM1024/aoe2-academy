# 回放层总入口

回放层当前交付一个能在本机运行的网页回放原型 v0：浏览器直接读取短录像 `capture-short/short-extra-fast` 的 **9,487 帧**视图数据，按原始 `Frame.time` 播放，并显示 **120×120** 简化地图、**8 名玩家与 Gaia** 的每帧摘要、实体位置与选中详情。派生视图、素材与数据表已在 task-53 通过独立复核，网页与文档修正在 task-55 通过独立复验，task-56 修正的旧构建哈希已复核关闭。回放层在旧层交付之后新增，旧的 `.gocap` 单文件容器、状态解析、schema、语义与字段映射交付保持不变，旧入口仍是 [`DELIVERABLES.md`](../replay-format/docs/DELIVERABLES.md)。

当前原型只覆盖这一条短录像，动画帧是按世界时间循环的样例演示，地形是按 `terrainType` 铺设的俯视简化贴片，尚未与游戏或第三方回放观战工具 Capture Age 做像素级对拍。它可用于观察这份短录像的时间轴、玩家经济、实体位置、选中详情与名称，当前版本与 Capture Age 不等价，不能当作完整游戏画面或模拟状态还原。继续扩展前需要补齐素材、真实动画相位、其他数据范围与迷雾等能力，具体建议见后文。

## 截图速览

以下截图由真实 Chrome 对运行中的 `aoeweb.exe` 拍摄，全部存放在 `playback/web/evidence/`，共 **15 张**。其中 13 张为 1440×900，另有一张 1024×768 和一张 760×800 响应式截图；前两张直接嵌入本页，其余给出链接与看点，逐张说明和完整文件名见 [`web/README.md`](web/README.md) 第 2.1 节。截图包含游戏画面、玩家名与本地路径，属于本机私有材料，不要外发或公开分发。表中的 `spriteId` 是实体在当前帧的运行时外观编号，`masterId` 是对象基础类型编号，TC 指城镇中心（Town Center），深度关键帧指带全部实体标量属性的 11 个帧。

![初始界面：120×120 简化地形、P1 至 P8 玩家卡与 P1 详情](web/evidence/01-initial-1440x900.png)

![选中 P1 城镇中心组件 2751：回退说明、生产队列与动作](web/evidence/05-selected-tc-1440x900.png)

| 截图 | 看点 |
|---|---|
| [01 初始界面](web/evidence/01-initial-1440x900.png) | 帧 0：120×120 简化地形、1,656 个样例精灵与 479 个回退标记，P1 至 P8 玩家卡与 P1 玩家详情。 |
| [02 播放中](web/evidence/02-mid-playing-1440x900.png) | 4× 播放到帧 6075：时间读数仍是原始 `Frame.time`，顶部出现“显示插值”徽标，玩家经济随帧更新。 |
| [05 选中城镇中心](web/evidence/05-selected-tc-1440x900.png) | 选中 P1 城镇中心组件 2751：对象基础名“城镇中心”与运行时外观名 `TownCenter AFRI Age2 (Back)` 分开显示，并给出回退原因与 TC 四组件说明。 |
| [05b 队列与关键帧](web/evidence/05b-selected-tc-queue-deep-1440x900.png) | 同一次选中的生产队列、当前动作与深度关键帧属性，可见“城堡时代 ×1”、研究科技与 `researchProgress = 20.7`。 |
| [07 选中单位](web/evidence/07-selected-unit-sprite-1440x900.png) | 选中民兵实体 3878：对象基础名“民兵”、运行时外观 `LongSwordsman (Walk)` 与 `spriteId 1158` 分开显示，并标注演示动画。 |
| [08 玩家详情](web/evidence/08-player-detail-1440x900.png) | 取消选择后的 P1 玩家详情：资源、人口公式、分数分项与市场买卖价。 |
| [09 P2 玩家详情](web/evidence/09-player-p2-1440x900.png) | 切换到 P2 后显示当前游戏数据表（DAT）中的文明“拜占庭”，没有旧 aocref 参考表里的 Burgundians。 |

## 最短启动

在工作区根目录 `E:\dsh_home\workspaces\aoe` 打开 PowerShell，运行下面的命令，浏览器会打开本次服务分配的实际地址。启动不需要游戏、Capture Age、Node 或外网，`aoeweb.exe` 与 `playback/` 下的静态文件就是运行所需的全部内容。这条命令使用已构建的交付二进制，不经过 Node 构建脚本，也不启动游戏或 Capture Age。

```powershell
.\playback\web\bin\aoeweb.exe -open
```

1. `-open` 调用系统默认浏览器打开本次实际地址；不加 `-open` 时，终端会打印形如 `http://127.0.0.1:61978/web/` 的地址，实际端口每次由系统分配，可手动访问打印出的地址。
2. 默认 `-port 0` 由系统分配空闲的高端回环端口，服务只监听 `127.0.0.1`；需要固定地址时运行 `.\playback\web\bin\aoeweb.exe -port 18899`，然后访问 `http://127.0.0.1:18899/web/`。
3. 本机 `8899` 端口被无关的本地进程 `ackrelay` 占用；游戏引擎的本地端口 `4341` 与本机 DeepSeek Harness 界面端口 `59441` 被服务器拒绝，不要用这两个端口启动。
4. 服务在前台运行，按 `Ctrl+C` 停止；它不注册计划任务，也不常驻。
5. `.\playback\web\bin\aoeweb.exe -help` 显示中文帮助，`-version` 显示版本；等价封装为 `.\playback\web\scripts\start.ps1 -Open`，支持 `-Port`、`-Open` 与 `-Quiet`。

交付的 `aoeweb.exe` 为 **7,006,720 B**，SHA-256 `8c69c60f265f1898c7146808db3be05deafd8fee63482b34255c719274cb8c32`，与 `web/README.md`、`web/evidence/binary-version.txt` 的记录一致。服务器只接受 `GET` 与 `HEAD`，只暴露 `playback/` 下的 `web`、`derive`、`assets`、`data` 四个目录，目录列表、路径穿越与越权目录会被拒绝。浏览器需要支持 `DecompressionStream`、`createImageBitmap`、`crypto.subtle` 与 Canvas 2D；本机实测路径是 Windows 与 Chrome 159 headless（无可见窗口的自动化模式），Edge 159 已安装但未单独驱动。

## 数据链路

回放层把原始采集、视图数据、名称表、素材和浏览器界面分开交付，各层都可以单独检查。网页运行时只读取 `playback/derive`、`playback/assets`、`playback/data` 与 `playback/web` 的静态文件，不启动游戏、Capture Age、`gocade` 或 `derive.exe`，也没有外网请求。`aoeweb.exe` 只提供只读的同源 HTTP 服务，浏览器收到原始字节后在本地完成校验、解码与绘制。

| 环节 | 当前产物与入口 | 在链路中的作用 |
|---|---|---|
| 原始采集与容器 | `capture-short/short-extra-fast`；`replay-format/container/samples/short-extra-fast.gocap`（323,232,978 B）；[容器说明](../replay-format/container/README.md) | 原始采集目录包含 9,487 帧的引擎通信原始数据与解码材料。`.gocap` 是把其中原始字节封装成单个可校验文件的容器，解包后仍是同格式采集目录；回放层不修改这两个输入。 |
| 状态解码与视图导出 | `playback/derive/samples/short-extra-fast/view.bin`、`manifest.json`；`bin/derive.exe`；[derive/README.md](derive/README.md) | `playback/derive` 复用 `replay-format/gostate` 的采集与状态解码，把每个 `Frame.time` 的状态导出为 GVIEW1 视图（本项目定义的紧凑二进制回放视图格式），包括时间轴、每帧玩家的原始值（raw）与派生值（derived）摘要、每帧全部实体核心状态、地图增量、11 个深度关键帧与终局。样例视图来自 `capture-short/short-extra-fast`；`export --capture` 也接受 `.gocap` 的解包目录，但本次只验证了这条短录像。冻结的 `gocade state` 可直接查询解包目录或原始采集目录中的逐帧状态，用于核对与查询；它与 derive 使用同一套状态解码实现，用于全量交叉核对，网页运行时不经过它。 |
| 名称与基础属性 | `playback/data/names.json`、`observed-short.json`；[data/README.md](data/README.md) | 网页从 `names.civs[civId]` 取当前文明，从科技、单位与外观表取名称，从 `masterId` 取对象基础名与基础属性。对象基础名与实体的运行时外观名分开显示；`derive` 自带的 `derived.civName` 是旧 aocref 参考表的占位值，网页不读取。 |
| 渲染素材 | `playback/assets/extracted/`；着色缓存 `playback/web/derived/sprites/`；[assets/README.md](assets/README.md) | 网页按实体的运行时 `spriteId` 与朝向字段 `facet` 匹配样例，使用由 21 个可用样例合成的 **127 张**着色或中性 PNG；assets 的 22 个样例中，预合并 TC 样例不被状态引用，已排除。命中样例的对象显示对应精灵帧，未命中的对象显示玩家色回退标记；地形按 `terrainType` 使用 **8 张**地形缩略图。 |
| 网页工作台 | `playback/web/`；`bin/aoeweb.exe`；[web/README.md](web/README.md) | 浏览器先校验 `view.bin` 的长度与整文件 SHA-256，再按需解码 6 个 gzip 节区与 75 个实体块；玩家面板直接使用视图里的 `raw/derived`，详情面板把实体与名称、素材 join 后展示。网页没有预转的大 JSON，也没有服务器端渲染。 |

## 子目录与验收状态

四个子目录分别负责视图导出、素材提取、数据表和网页界面，交付入口与验收状态如下。task-53 对 derive、assets、data 三项做独立复核，task-55 对 web 与文档修正做独立复验；两份报告都没有自行签收，最终签收由用户决定。旧层验收结论保持不变，容器与回放文档验收仍以 [acceptance-container-final.md](../verification/acceptance-container-final.md)、[acceptance-container-final-addendum.md](../verification/acceptance-container-final-addendum.md) 与 [acceptance-docs.md](../verification/acceptance-docs.md) 为准，字段映射验收见旧总入口列出的报告。

| 子目录 | 交付物与入口 | 验证状态 |
|---|---|---|
| `playback/derive/` | `bin/derive.exe` **18,326,016 B**，SHA-256 `0b801dac…`；`samples/short-extra-fast/view.bin` **50,715,299 B**，SHA-256 `33ebd441…`；`manifest.json` **25,654 B**，SHA-256 `9686a114…`；格式 [FORMAT.md](derive/FORMAT.md)、公式 [DERIVED.md](derive/DERIVED.md)；入口 [derive/README.md](derive/README.md)。 | task-48 交付，task-53 独立复核**通过**。清单 **42/42**，独立审计 **19/19**；`view.bin` 的头部、6 个节区、75 个块与全量计数核对一致；9,487 帧、36,650,584 实体行、84,144 个实体 id、85,383 玩家行、14,400 瓦片、11 个深度关键帧；导出 0 解码错误、0 未消费字节、`World.time == Frame.time` 9,487/9,487；`derive verify` 0 不匹配、39/39 公式样本通过；冻结 `gocade` 交叉核对一致。 |
| `playback/assets/` | 目录合计 **100.4 MB**（目录实测 105,236,797 B），`extracted/` **86.1 MB**、**290 个文件**；22 个精灵样例、8 张地形纹理、108 个图标 PNG、180 个并集对象映射、**168/180** 有可显示 SLD（当前精灵文件格式）；入口 [assets/README.md](assets/README.md)。 | task-50 交付，task-53 独立复核**通过**。清单 **300/300**，独立审计 **8/8**；22 个样例 PNG 与元数据、108 个图标、8 张地形纹理全部实开；SLD 扫描 7,743 个、7,742 个可解析；168/180 有可显示 SLD、12 个无 SLD、5 个运行时精灵未解析均已归因；覆盖数字从机器数据重算一致。像素级游戏对照**未验证**。task-54 修正 README 中 task-49 v1 旧数据引用，task-55 复核关闭。 |
| `playback/data/` | `names.json` **28,314,530 B**，SHA-256 `86db15a1…`；`observed-short.json` **2,604,547 B**，SHA-256 `0b53f94f…`；2,693 个对象（1,651 双语 + 867 图形名 + 84 raw 名 + 91 空占位）、1,510 条科技、63 个文明；179 个短录像 `masterId` 全部有 DAT 身份；入口 [data/README.md](data/README.md)。 | task-51 第二版交付，取代 task-49 v1，task-53 独立复核**通过**。清单 **25/25**，独立审计 **18/18**；DAT 原文件 11,963,833 B，raw DEFLATE 解出 93,272,287 B、文件头 `VER 8.9`，解析出 63 文明、2,693 个非空对象、21,001 个图形定义、1,510 条科技；179 个短录像 `masterId` 全部有可追溯 DAT 身份，23 条旧名称冲突修复，91 个空占位未编造；8 个观察文明与 DAT 一致；基础属性与运行时属性分列。运行时内存值与游戏画面**未验证**。task-54 把 README 的文明 21 英文名改为“印加 / Inca（内部名 Incas）”，task-55 复核关闭。 |
| `playback/web/` | 可运行网页回放原型 v0；`bin/aoeweb.exe` **7,006,720 B**，SHA-256 `8c69c60f…`；Node 单元测试 **30/30**、Go 服务器测试 **12/12**、Chrome 159 headless 端到端实测 **73/73**；**15 张截图**；入口 [web/README.md](web/README.md)。 | task-52 交付，task-55 独立复验**通过**。以 `-port 0` 独立启动成功，真实 Chrome 首屏加载 9,487 帧、名称 v2、8 张地形与 13 个首帧图集，首屏 **1,688 ms**（交付 README 记录 1,605 ms）；实测播放/暂停、4×、时间轴拖动、实体选择、玩家切换与错误页，与 `gocade state` 对照一致；证据清单 **25/25**、交付清单 **162/162** 重算一致，精灵覆盖 **43.98%、50.68%、5.34%** 复算一致。task-56 修正 README 旧构建哈希并复核关闭。只验证了短录像与 Chrome headless，其他浏览器、GPU 与长录像**未验证**。 |

## 已实现能力

网页工作台把视图、名称表和素材组装成四个区域：顶部栏与传输栏、左侧玩家面板、中间地图、右侧详情面板。时间轴直接使用视图里的 `Frame.time`，帧间隔实测 24 至 232 ms、共 89 种，播放时钟按真实耗时推进；详情和玩家面板始终读取当前原始帧，地图在播放中只对符合条件的实体位置做标明的显示插值。当前交互与显示能力如下。

| 方面 | 已实现的表现 |
|---|---|
| 播放与调速 | 播放/暂停，速度 `0.5×`、`1×`、`2×`、`4×`、`8×`；到末帧后再次播放从帧 0 重播；`Space` 切换播放，`←`/`→` 逐帧，`Home`/`End` 跳到首末帧。4× 与 8× 在绘制超预算时可能跳过显示帧，但播放时钟按真实耗时推进，全部 9,487 帧都可通过步进或拖动到达。 |
| 时间轴与时间读数 | 时间轴按帧号跳转，拖动时自动暂停，松手后若拖动前在播放则继续；只落在原始 `Frame.time` 对应的帧，不生成合成时间点。时间读数与帧号始终对应原始帧，暂停时立即显示精确帧状态。 |
| 显示插值标注 | 播放中位于两帧之间时，顶部与帧下方显示“显示插值 +N%”徽标；只对同时存在于两帧、类型/所有者/`masterId` 与状态一致、位移不超过 6 个地图瓦片（tile）的非建筑实体，在屏幕上做坐标线性插值。暂停立即把插值归零，详情面板与玩家面板不随插值变化，只有地图上实体坐标在播放中可能处于两帧之间。 |
| 玩家面板与详情 | P1 至 P8 卡按帧显示名字、文明、时代、资源、人口与上限、分数与状态；点击查看玩家详情，含人口公式分项、分数分组与逐条、个人市场买卖价、世界价格与当前帧实体数。Gaia 不列卡片，地图仍绘制其自然物与回退标记。 |
| 地图与外观 | 用 `map.initial` 与 807 个变化帧、8,493 个瓦片变化动态重绘地形，包括 5715 帧起的农田变化；首帧有 2,135 个绘制项，其中 1,656 个样例精灵与 479 个回退标记。按运行时 `spriteId` 与 `facet` 选择样例帧，未命中时按所有者颜色绘制回退标记；支持拖动平移、滚轮与按钮缩放、适应屏幕、按玩家与类型筛选。 |
| 选中与详情 | 悬停显示对象名、实体 id、所有者、HP、状态、坐标与队列或动作摘要；点击选中后显示金环与名牌，详情含基础形态按钮图标、对象基础名、对象 `#masterId`、运行时外观名与文件名、`spriteId`、HP、坐标、速度、建造进度、生产队列、当前动作、TC 四组件说明、11 个关键帧的深度属性与原始 JSON；非关键帧提示最近关键帧跳转，支持取消选择与缺失实体提示。 |
| 错误页与响应式 | 访问不存在的视图目录（如 `?data=/derive/samples/__missing__`）时显示可见错误页并报告 HTTP 404，不白屏；1440×900、1024×768、760×800 均无横向溢出，窄屏按两列与单列重排；浏览器实测无未捕获 JavaScript 异常，135 次请求全部落在回环地址，外部请求 **0**。 |

## 简化与未验证边界

原型当前是面向一条短录像的 v0 交付，显示与数据方面的边界见下表。表中“未验证”表示任务与验收报告都没有做过对应检查，相关风险仍然存在；所有覆盖数字都来自当前短录像的全量统计，不是抽样估算。下表的每项都能在 `web/README.md` 第 7、8 节或验收报告中找到对应说明。

| 范围 | 现状与边界 |
|---|---|
| 数据范围 | 只验证 `capture-short/short-extra-fast` 这一条短录像，共 9,487 帧、`Frame.time` 124 至 773,272 ms、8 名玩家与 Gaia。长录像、其他短录像、其他采集目录、其他地图与文明、其他引擎或 Capture Age 版本、非 Windows 平台均未验证；地图尺寸与帧数按这条录像的 120×120、9,487 帧检查，`?data=` 只切换视图目录，名称与素材路径固定。 |
| 与 Capture Age 的关系 | 这是独立运行的回放显示原型，不调用 Capture Age，与 Capture Age 不等价，也没有和游戏或 Capture Age 截图做过像素级对拍。地形形状、精灵锚点、玩家色、遮挡顺序、动画相位与图标含义均为近似或简化，不能当作游戏渲染的精确还原。 |
| 动画相位 | 视图只保留 `facet` 与 `spriteId`，没有引擎当前的动画帧 `ActiveSprite.frame`；单位动画按世界时间循环样例导出帧并加稳定相位偏移，属于演示动画，攻击、受击、行走与建造动画不会随模拟状态变化。建筑固定使用第 0 列帧，朝向编号与真实朝向顺序未与游戏画面对拍。 |
| 精灵覆盖与 TC | 22 个样例中实际可用 21 个，`building_town_center_109` 是游戏自带的（stock）预合并参考图，状态中的 TC 是 109、618、619、620 四个 `BuildingEntity`，因此该样例被排除。全量 36,650,584 实体行中 **16,117,905 行（43.98%）**命中样例精灵，**18,577,158 行（50.68%）**回退为玩家色标记，**1,955,521 行（5.34%）**跳过，其中空白精灵 1,955,489 行、占位 `type=20` 3,388 行；TC 四组件 582,971 行全部使用回退标记，预合并图没有重复画四次。 |
| 地形 | 只按 `terrainType` 铺设俯视简化贴片，每 tile 24 px；`layerType`、`elevLevel`、`shape`、斜坡、遮罩混合、水面与地形动画均未渲染。地形不是等距菱形，`terrainType 48 Dragon Forest` 使用 `g_des` 泥地纹理，森林外观主要由树木实体呈现。 |
| 外观与投影 | 玩家色使用 assets 的近似预览公式，未证明等同游戏着色；`96` 个原生精灵像素约等于 1 个地图 tile，精灵锚点（anchor）直接作为世界落点，y 排序按 `worldY` 与类型优先级，`worldZ` 只显示、`drawLevel` 未使用。带玩家色蒙版的样例图集为半分辨率，最大缩放下会轻微放大；图标是基础形态按钮图，不随升级或时代变化。 |
| 未实现内容 | 没有迷雾与可见性（`unifiedVisibleMap` 未导出），也没有音频、粒子、特效、`stage`、选择框、编队、聊天与玩家视角切换。事件与命令只有每帧计数，实体更深的属性只在 11 个深度关键帧提供，没有完整业务日志；生产与研究进度没有派生百分比；`speed` 单位、`state` 3 至 8 的精确含义等仍为未确认项。 |

运行验证与素材版权边界见下表；其中软件光栅指使用 CPU 绘制。性能数字来自 headless 环境，不能当作真实 GPU 的承诺；素材与截图属于本机私有的版权内容。表中各项与 `web/README.md` 第 8 节和 task-55 报告的结论一致，没有把未做过的检查写成已通过。

| 范围 | 现状与边界 |
|---|---|
| 运行环境 | 只实测 Windows 与 Chrome 159 headless（`--headless=new --disable-gpu`，软件光栅）；真实 GPU、有头 Chrome、Edge、Firefox、Safari、移动端触屏与高分辨率屏均未验证。没有做 12 分 53 秒全程连续目视播放，没有测浏览器内存峰值与长时间垃圾回收；性能数字只代表本次 headless 实测。 |
| 性能与回退路径 | 首屏可交互约 1.6 s（交付 README 的实测 1,605 ms、独立复验的 1,688 ms）；4× 播放绘制平均约 20.7 ms、最大约 70.3 ms，软件渲染下会跳过部分显示帧。后段多数帧只经解码、统计、哈希与抽样渲染，未逐帧目视；素材缺失回退告警只验证了 manifest 缺失错误页，没有逐一移除名称表、图集或地形贴图来触发全部告警路径。 |
| 版权与私密 | 精灵、地形、图标、名称与内部数据来自本机安装的《Age of Empires II: Definitive Edition》与只读分析目录，版权归原权利人所有；截图、日志、README 与样例包含游戏画面、玩家名与本地路径。素材与派生缓存仅供本机原型使用，不要外发、上传或公开分发。 |

## 下一步建议

后续增量可以按五条推进，前两条直接改善当前短录像的观感，后面三条扩大适用范围与表现力。每条都对应上文记录的限制，当前没有为这些项排期或作出完成承诺。优先级按对现有短录像的直接影响排列，具体取舍取决于后续目标。

1. 补齐高频素材与像素对照：按未命中行数挑选高频对象，补充提取建筑形态、升级单位、尸体与自然物样例，或改为在浏览器里按 `spriteId` 延迟生成；同时把地形、精灵落点、玩家色、遮挡与朝向同游戏或 Capture Age 截图做局部对照。
2. 接入真实动画相位：在采集或状态解码中补出 `ActiveSprite.frame` 或等价字段，让攻击、受击、行走与建造动画跟随模拟状态；在此之前继续保留演示动画标注。
3. 扩展到其他数据：先用 `derive export` 对解包后的 `.gocap` 目录和其他短录像试跑，核对计数、解码错误、内存与耗时，再验证长录像、其他地图与文明；同时解除固定 120×120、固定名称与素材路径的单一样例假设。
4. 补事件、迷雾与战斗表现：视图的 `timeline` 已记录 events 57,730 条、commands 94,045 条、metrics 104,357 条的每帧计数，下一步按事件类型解码并接到时间轴；随后导出 `unifiedVisibleMap` 实现迷雾与可见性，再考虑生命变化、投射物轨迹、粒子与音效。
5. 覆盖真实性能与设备：在真实 GPU 的有头浏览器中重测首屏、4× 与 8× 绘制以及全程播放，记录内存峰值与缓存增长；再验证 Edge、Firefox、Safari、移动端触屏与高分辨率屏，必要时调整 128 帧块缓存、图集懒加载与首帧加载路径。

## 阅读入口与数字来源

新读者按本页截图与启动、四份子目录 README、验收报告的顺序阅读，就能覆盖当前回放层交付；需要追溯旧层时再读 [`DELIVERABLES.md`](../replay-format/docs/DELIVERABLES.md) 及容器、schema、语义与字段映射文档。`playback/web/README.md` 第 5 节给出完整测试项、证据索引与性能明细，`playback/derive/FORMAT.md` 与 `DERIVED.md` 给出视图格式与公式来源。上文中的数字均回读自下表列出的源文件，可逐项复算。

1. [web/README.md](web/README.md)：启动、操作、加载与校验、测试与证据、简化与未验证、版权。
2. [derive/README.md](derive/README.md)、[derive/FORMAT.md](derive/FORMAT.md)、[derive/DERIVED.md](derive/DERIVED.md)：GVIEW1 视图格式、导出与验证、显示派生公式与证据。
3. [assets/README.md](assets/README.md)：素材盘点、SLD 与 DDS 解码、22 个样例、对象到图形与图标映射、地形。
4. [data/README.md](data/README.md)：DAT 解析、对象/科技/文明名称、基础属性与运行时属性、join 示例 `lookup.mjs`。
5. [container/README.md](../replay-format/container/README.md)、[gostate/README.md](../replay-format/gostate/README.md)、[DELIVERABLES.md](../replay-format/docs/DELIVERABLES.md)：`.gocap` 容器、状态解析与旧层总入口。
6. [acceptance-replay-base.md](../verification/acceptance-replay-base.md) 与 [acceptance-replay-web.md](../verification/acceptance-replay-web.md)：回放基础验收（task-53）与网页、文档复验（task-55）。

| 文中数字或事实 | 来源文件与位置 |
|---|---|
| `view.bin` 50,715,299 B 与 `33ebd441…`；`manifest.json` 25,654 B 与 `9686a114…`；`derive.exe` 18,326,016 B 与 `0b801dac…`；9,487 帧、36,650,584 实体行、84,144 个实体 id、85,383 玩家行、14,400 瓦片、11 个关键帧、807 个变化帧与 8,493 个瓦片变化 | `playback/derive/README.md:11-13,64-69`；`playback/derive/samples/short-extra-fast/manifest.json`；`verification/acceptance-replay-base.md:7,11-17,25-26` |
| assets 目录 100.4 MB 与 105,236,797 B；`extracted/` 86.1 MB 与 290 个文件；SLD 7,743 个、7,742 个可解析；22 个样例、8 张地形、108 个图标、180 个并集对象、168/180 有可显示 SLD；TC 四组件共 582,971 行 | `playback/assets/README.md:5,13,17-19,123`；`playback/derive/README.md:88,143`；task-57 目录实测 105,236,797 B；`verification/acceptance-replay-base.md:33-38`；`playback/web/README.md:265-272` |
| `names.json` 28,314,530 B 与 `86db15a1…`；`observed-short.json` 2,604,547 B 与 `0b53f94f…`；2,693 = 1,651 + 867 + 84 + 91；1,510 条科技、63 个文明、179 个 `masterId`、23 条冲突、8 个观察文明、91 个空占位 | `playback/data/README.md:3-7,29-40,95-100`；`verification/acceptance-replay-base.md:14-15,44-47`；`playback/web/README.md:158-160` |
| `aoeweb.exe` 7,006,720 B 与 `8c69c60f…`；Node 30/30、Go 12/12、Chrome 73/73、15 张截图；首屏 1,605 ms 与复核 1,688 ms；首帧 2,135 个绘制项；43.98%、50.68%、5.34%；绘制平均 20.7 ms、最大 70.3 ms；外部请求 0 | `playback/web/README.md:5,33,96,129,204-234,241-257,261-274`；`playback/web/evidence/smoke-report.json`、`sprite-coverage.json`；`verification/acceptance-replay-web.md:7-10,28,34-48` |
| 验收结论、F-1/F-2/F-3 与 W-1 的关闭、仅短录像与 Chrome headless 等边界 | `verification/acceptance-replay-base.md:1-3,49-59,84`；`verification/acceptance-replay-web.md:1-3,54-66` |
