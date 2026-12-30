# 产品事实审计卷宗

审计日期：2026-12-18。审计范围限于本地工作区文档、文件名、体积、修改时间，以及游戏安装目录中的公开许可文件。审计员没有运行、构建、调试或测试任何产品，没有打开大型二进制、密钥或令牌文件，也没有验证文档中的验收结论。下文的“确定度”描述证据强弱：“实查”指本次只读核对到文件或体积，“文档自述”指仅见工作区记录，“未验证”指没有本审计的独立证据；这些都不是法律结论。

## 事实摘要

现有交付的核心是一个**仅在本机运行的网页回放原型 v0**，以及围绕它形成的采集、封装、状态解码和素材处理工具链。工作区文档把它限定为一条短录像、8 名玩家与 Gaia 的观察原型：能播放、暂停、调速、拖动时间轴、查看每帧玩家经济与实体详情，并绘制 120×120 的简化地图；它尚未达到 Capture Age 或完整游戏画面的水平。以上为文档自述与交付文件存在的核对结果，审计员没有启动程序复验。

网页读取的是工作区导出的视图，`.aoe2record` 的直接使用发生在上游。工作区记录的处理链是：先启动已安装的游戏引擎，独立客户端 `gocade` 用 Capture Age 安装目录内运行配置解出的证书，通过本机 mTLS gRPC 向游戏内 `cade_api.rpc.CadeRemote` 发起回放、接收 `Frame.patch` 原始消息；随后把这些原始消息保存为采集目录或 `.gocap` 容器，按 Capture Age worker JavaScript 中的补丁解释器语义重建状态，导出本项目自定义的 `GVIEW1` 视图，再由离线网页读取。生成最终视图后，网页本身不需要游戏、Capture Age、Node 或外网。

工作区中确实存有从本机游戏安装提取或转码的版权素材：至少包括 22 个 SLD 精灵样例、8 张地形纹理、108 个图标及由它们生成的网页图集，另有从游戏 DAT 和本地化文件解析的名称与属性表。更敏感的是，`replay-format/engine-deep` 还保存了从运行中的游戏进程读取的 `.text`、`.rdata`、`.data` 等内存转储，`rpc-analysis/client` 保存了解密后的 Capture Age JavaScript、重建的协议定义及 580 个资源。工作区自己的版权说明要求这些内容仅供本机原型使用，不得外发、上传或公开分发。

与 Capture Age 的关系有两层。Capture Age 1.27.1 桌面程序是被静态分析、资源解密和通信还原的对象，其 worker JavaScript 的解码语义又被移植为 Go 状态解析器；实际采集时 `gocade` 使用从 Capture Age 配置取得的客户端证书，直接调用游戏引擎已注册的内部 RPC，不启动 Capture Age。与此同时，`replay-format/ca` 与 `playback/research/ca-animation` 主要研究 Capture Age 如何解释和渲染状态；`replay-format/engine*` 研究游戏引擎二进制、运行内存和补丁生成链。

根目录另有一份赛事运营商业方案，内容是自建《帝国时代 II》电竞赛事 IP 的投入、收入和组织计划。它讨论赞助、转播权、票务、周边与补贴，没有给出回放软件的售价、订阅方案或上线发布计划，也没有提到向微软或 Capture Age 申请授权、联系或许可。方案与本地的原型文档互不引用，现有材料只能证明该方案被写过，不能证明赛事、投资或软件商业化已经落地。

### 当前完成度与时间线

文件系统显示的修改时间与文档标题支持以下阶段判断。时间是本机文件时间，不用来证明内容真实性。

| 日期与时间 | 可核对的文件事实 | 工作区对完成度的记录 |
|---|---|---|
| 2026-12-13 01:39:43 | 根目录 `帝国系列赛运营方案.md` 最后修改，共 15,924 B | 是待拍板的方案，见该文件 `155` 行；其余技术文档未引用它 |
| 2026-12-17 16:09:13 | `capture-baseline/baseline.md` 定稿，46,287 B | 记录了游戏与 Capture Age 的一次完整回放、通信抓取及 TLS 密文限制 |
| 2026-12-17 16:49:01、22:52:36 | `capture-go/527798394-full/manifest.json`、`capture-short/short-extra-fast/manifest.json` 存在 | 文档记录了一份长录像与用户短录像的原始 RPC 采集 |
| 2026-12-17 23:43:55 | `client/bin/gocade.exe` 最后修改，21,556,736 B | `client/README.md:1-3` 记录 task-27 当前冻结；前几行同时保留了被取代的历史冻结，不能把旧横幅当现状 |
| 2026-12-18 00:58 至 01:18 | `replay-format/engine-deep/evidence/dynamic/memdump/dump_report.txt:1-6` 与五份转储；该目录 README 后续更新 | 记录游戏运行内存读取、调试试探与静态结构研究，未改变最终回放原型 |
| 2026-12-18 02:01:36、02:03:21、11:03:08、11:09:58、11:35:52 | `gocap.exe`、`short-extra-fast.gocap`、`view.bin`、素材 `manifest.json`、`names.json` 的修改时间 | 文件均实际存在，支持容器、视图、素材和数据表已生成 |
| 2026-12-18 13:05:58、13:18:08、13:23:57 | `playback/web/bin/aoeweb.exe`、网页验收记录、回放层与总交付文档的修改时间 | `playback/README.md:55-62` 记录 task-53/55 复核与交付；`playback/README.md:98` 仍限定为私有原型 |
| 2026-12-18 17:33:51、17:49:08 | `playback/research/assets/README.md`、`playback/research/ca-animation/README.md` 后续更新 | 属于素材盘点及 Capture Age 静态动画研究，晚于已记录的 v0 验收，不是新增上线功能 |

工作区记录中的验收标题包括“回放层基础三项独立验收（task-53）：派生视图、渲染素材、当前版本数据表”“网页回放原型 v0 与回放层文档修正独立验收（task-55）”“.gocap 容器整改最终复验（task-44）”及“最终独立审阅：交付入口与主手册（task-47）”。这些记录分别自述基础产物通过复核、网页可启动并操作、容器可复验及最终文档可转交，均注明未自行签收；本审计只把这些当作**工作区记录**，没有重跑，也不判断其独立性或证明力。

**尚未完成或未验证的主线范围**如下。回放层只验证一条短录像，长录像、其他地图与文明、其他版本和平台未验证；地图是俯视简化贴图，地形形状、锚点、玩家色、遮挡、动画相位为近似或演示，整体精灵命中率有限，未命中的实体回退为色块。没有音频、粒子、特效、迷雾、可见性、选择框、聊天等，真实 GPU、有头浏览器、移动端和全程目视播放也没有验证。详见 `playback/README.md:80-98`。

上游研究与格式层也保留了明确缺口：非空 `reversepatch` 不支持，事件和命令只解码计数，部分语义仍为推断或未知；`.gocap` 的端到端验证只覆盖这份短录像。游戏引擎侧的 `Frame.patch` 写入者、Frame 生产者、Frames 业务 handler 和 Root 构造函数仍未定位，字段映射仅是静态结构，不是运行时内存值对照。详见 `replay-format/docs/DELIVERABLES.md:101,118-126`。早期冻结客户端曾对短录像报 7 项校验失败，当前 `client/README.md:3` 把后续 task-25 泛化后通过记为现状；本审计没有运行验证该说法。

## 功能与素材来源表

以下“事实”均以工作区文档或实际文件为依据。图片、音效、数据、代码与采集记录的许可状态不能由文件存在推导，表中只记录来源和实现方式。

### 可见功能与运行边界

| 事实 | 证据路径:行号 | 确定度 |
|---|---|---|
| 用户可见的是网页回放工作台：播放/暂停，0.5×至 8×调速，按帧步进，按原始 `Frame.time` 跳转；显示 8 名玩家的每帧摘要、经济、人口、分数、市场价，并在简化地图上绘出 Gaia 的自然物；中间是 120×120 简化地图，可平移、缩放、筛选；右侧是选中实体的名称、HP、坐标、动作、队列、生产研究与 11 个深度关键帧属性。 | `playback/README.md:3-5,64-76` | 文档自述较详细；`aoeweb.exe`、`view.bin`及15张截图实查存在，未实跑 |
| 原型只覆盖 `capture-short/short-extra-fast` 的 9,487 帧，`Frame.time` 124 至 773,272 ms；长录像、其他短录像、其他地图文明与引擎版本均未验证。 | `playback/README.md:59-62,80-85` | 文档自述；视图文件 50,715,299 B 实查存在 |
| 地图、地形和动画不是游戏或 Capture Age 的精确还原。动画按世界时间循环样例帧并加相位，建筑固定第零列，未对拍游戏画面；36,650,584 个实体行中 43.98%命中样例精灵、50.68%回退色块、5.34%跳过；TC 四组件全部回退。 | `playback/README.md:5,78-90` | 文档自述；未独立复算覆盖率或像素 |
| 原型没有音频、粒子、雾与可见性、选择框、聊天、玩家视角切换，也没有完整业务日志或生产研究的派生百分比。 | `playback/README.md:90` | 文档自述 |
| 最终网页运行时只读取本机静态视图、素材、数据表和网页文件，不启动游戏、Capture Age、`gocade` 或 `derive.exe`；服务只监听 `127.0.0.1`，文档记录 135 次请求全到回环、外部请求 0。 | `playback/README.md:27-39,43,76,96-98` | 文档及验收自述；二进制实查存在，未抓包或实跑复核 |
| 实际只测 Windows 与 Chrome 159 headless，未验证真实 GPU、有头浏览器、其他浏览器、移动端触屏与高分辨率屏，也未做全程连续目视或内存峰值测试。 | `playback/README.md:39,96-97` | 文档自述 |
| 采集角色 `gocade` 需要已安装的《Age of Empires II: DE》、Steam 客户端及 Capture Age 安装目录的 `runtime-settings.json`；可附着已运行引擎或经 Steam URL 启动引擎，不要求 `CaptureAge.exe` 同时运行。 | `client/README.md:19,79-82,88`；`capture-short/README.md:49-73` | 文档自述；部署副本运行不是本审计实查 |
| `gocade state`、`.gocap` 解包校验、状态查询和最终网页属于离线环节，不启动游戏或 Capture Age，不依赖原 `verify` 旧基线或 `decoded/`。 | `client/README.md:1`；`replay-format/docs/DELIVERABLES.md:41,61-68,89` | 文档自述；相关二进制、容器与视图存在 |
| `gocade` 把引擎返回的原始消息逐字节落盘，记录的是明文 gRPC/HTTP2 应用层消息；它作为 mTLS 客户端直接连接 `127.0.0.1:4341`，不靠透明代理。 | `client/README.md:19,77-82,233-256`；`rpc-analysis/docs/README.md:25-35` | 文档自述与代码分析记录；采集目录实查存在，未抓包复核 |
| `.aoe2record` 是交给游戏引擎加载并重放的游戏回放输入；`gocap` 与 `gocade state` 不直接解析它。 | `replay-format/docs/DELIVERABLES.md:29-30`；`client/README.md:454` | 文档自述 |
| 对上述 `.aoe2record` 的元数据读取使用了 `mgz.fast 1.8.51` 解析头部、动作和 body，用于帧时序、玩家、文明与设置分析；原始游戏状态来自引擎重放时发送的 `Frame`，不是自写完整 mgz 解码器生成的。 | `capture-short/README.md:13-24,147-156`；`rpc-analysis/docs/README.md:179` | 文档自述；解析结果文件存在 |
| `.caderec` 只被静态描述为 Capture Age 自有的本地录像容器：帧为 Brotli 解压后的 `Frame` proto；它不经过引擎 `LoadGame`，相关路径与 `--start-file` 未动态验证。本审计在范围内按文件名查找，没有发现工作区交付的 `.caderec` 或 `.carz` 文件。 | `replay-format/ca/README.md:55-62`；`rpc-analysis/docs/README.md:142,179` | `.caderec` 研究为静态文档；未发现实际样本 |

### 素材、数据和敏感产物

| 事实 | 证据路径:行号 | 确定度 |
|---|---|---|
| `playback/assets/extracted/` 是自述的从本机游戏安装提取的素材集：22 个可显示 spritesheet 样本（9 单位、6 建筑、6 静态物件、1 抛射物）、8 张地形纹理、108 个图标 PNG、预览及映射。实查该目录 290 个文件、约 86.1 MiB，其中 256 个 PNG、33 个 JSON、1 个 CSV。 | `playback/assets/README.md:5,30-64,197-241,409-412`；实查 `playback/assets/extracted/` | **高，来源有作者明言和样例元数据；实查目录规模** |
| 当前动画精灵主来源是游戏的 `resources/_common/drs/graphics/*.sld`（SLDX v4），不是旧 `.slp` 或 `.smp`。SLD 由自写解码器读成 atlas 主层、玩家色蒙版、阴影及预览 PNG；单位样例元数据直接记录源 SLD 的安装绝对路径、大小和 SHA-256。 | `playback/assets/README.md:13-16,48,75-106,201-210`；`playback/assets/extracted/sprites/unit/unit_militia_74_idle/meta.json:11-19` | **高，直接元数据及文档互证** |
| 原始盘点的 35 个 `.slp`、19 个 `.smp` 仅作为旧界面或旧资源被盘点，未作为当前单位/建筑精灵导出；没有证据显示交付了从旧 SLP/SMP 提取的精灵包。 | `playback/assets/README.md:14,48,106` | 文档自述与实查素材目录互证 |
| 单位、建筑与科技图标来自游戏 `widgetui/textures/ingame/{units,buildings,tech}/*.DDS`，108 个不同 DDS 转成 256×256 PNG；地形来自 `resources/_common/terrain/textures/2x/*.dds`，导出 8 类短录像实际用到的整幅 PNG，并有游戏地形遮罩、混合、水面 PNG 等派生或复制件。 | `playback/assets/README.md:5,48-58,101-106,409`；`playback/research/assets/README.md:62-70` | 文档自述；目录中 PNG/JSON 数量及地形子目录实查存在 |
| `playback/web/derived/sprites/` 存有由本地版权素材合成的 127 个着色或中性 PNG，实查为 127 个 PNG 加 1 个清单 JSON，约 31.87 MiB。它们会被网页实际加载。 | `playback/README.md:50,60-61`；实查 `playback/web/derived/sprites/` | 文档自述与实查互证 |
| `playback/data/names.json`（28,314,530 B）与 `observed-short.json`（2,604,547 B）从游戏 DAT、en/zh 本地化串及短录像观察值整理对象、科技、文明、图像、名称、成本、属性；DAT 可读，63 文明、2,693 非空对象、21,001 图形、1,510 科技。 | `playback/data/README.md:3-7,13,29-40,222-231`；`playback/README.md:49,61` | 文档自述且两个大文件实查存在；未独立重解析 DAT |
| **没有发现已提取的游戏音频素材。** 后续盘点只读检查 Wwise `.pck` 头部；29 个 PCK 共约 2.67 GB，未解包、未解码，导出音频为零；本审计又在主要交付目录按扩展名查找 wav/mp3/ogg/wem 等，未发现音频文件。`playback/assets/extracted` 中也没有音频。 | `playback/research/assets/README.md:3,62-70,199-204`；`playback/README.md:90` | 文档自述与限定目录的实查；不是全盘证明 |
| `replay-format/engine-deep/evidence/dynamic/memdump/` 保存运行中游戏进程内存的原始转储：`text_mem.bin` 51,990,528 B、`rdata_mem.bin` 12,644,864 B、`data_mem.bin` 4,912,640 B、`rodata_mem.bin` 2,048 B、`sec_RDATA.bin` 9,216 B，合计 69,559,296 B；另有 `dump_report.txt` 和哈希。报告记录进程 PID 39612、ASLR 基址、各段读取量、与磁盘不同的字节数及输出路径。 | `replay-format/engine-deep/README.md:23-28`；`replay-format/engine-deep/evidence/dynamic/INCIDENTS.md:38-45`；`replay-format/engine-deep/evidence/dynamic/memdump/dump_report.txt:1-6`；实查该目录 | **高，文档与实际大文件互证；未打开二进制** |
| `replay-format/engine-deep` 及 `engine-fieldmap` 派生自上述内存转储的 vtable、函数边界、偏移、字段分发规则和反汇编，是游戏程序代码/数据的衍生研究产物，不只是抽象统计。 | `replay-format/engine-deep/README.md:3-19,25-32,208-211`；`replay-format/engine-fieldmap/README.md:5-9,26` | 文档自述，转储文件实查 |
| `rpc-analysis/client/extracted/assets/` 保存 580 个解密后的 Capture Age 资源，文档列为 3 个 JS bundle、HTML、CSS、SVG、PNG、字体；实查 580 文件、约 25.76 MiB。`reconstruction/decrypted/` 与 `readable/` 还保留解密 JS、源码摘录和重建实现；实查前者 11 文件、约 19.93 MiB。它们来自 Capture Age，不是游戏美术文件。 | `rpc-analysis/client/README.md:19-24`；`rpc-analysis/client/mechanism.md:76-97`；实查 `rpc-analysis/client/extracted/assets/`、`rpc-analysis/client/reconstruction/` | **高，文档与目录规模互证；本审计未打开这些内容** |
| 游戏产生的原始回放与采集数据也留在工作区：`capture-go/527798394-full`、`capture-short/short-extra-fast`、`replay-format/container/samples/short-extra-fast.gocap`。该容器实查 323,232,978 B，仅逐字节封装 raw set，无重新编码、压缩或签名；短录像采集文档记录 9,487 帧、11 个 chunk、payload 318,414,900 B。 | `capture-go/README.md:8,30-38`；`capture-short/README.md:3,98-113`；`replay-format/docs/DELIVERABLES.md:11,23,29-37`；实查相关文件 | **高，文件与文档互证；未重算字节** |
| `playback/derive/samples/short-extra-fast/view.bin` 实查 50,715,299 B，是从短录像状态导出的自定义紧凑视图，包含本地采集的实体、名称、路径等私有信息，供网页离线使用。 | `playback/derive/README.md:3-5,9-13`；`playback/README.md:48,59`；实查该文件 | 文档与文件大小互证 |
| `playback/web/evidence/` 实查有 15 个 PNG，文档说明是运行中的 `aoeweb.exe` 截图，包含所绘游戏画面、玩家名与本地路径，被作者列为本机私有材料。 | `playback/README.md:9,11-23,98`；实查该目录 PNG 数量 | 文档自述与数量实查 |
| `replay/` 与 `replay2/` 实际存有 12 个 `.aoe2record`。仅 `replay/527798394/AgeIIDE_Replay_527798394.aoe2record` 被记为从本机 Downloads 的 ZIP 解压，`replay/short/SP-Replay-20261217-223536.aoe2record` 被记为用户短录像输入；其余 01 至 09、`replay2` 以及短录像最初的取得或录制方式，未在所读文档中找到说明。 | `capture-baseline/baseline.md:19-20`；`capture-short/README.md:13-15`；实查 `replay/`、`replay2/` 文件名 | 两份来源为文档自述；其余来源未知 |
| 文档自认工作区保留高敏感认证材料：`rpc-analysis/client/evidence/runtime-settings.decrypted.json` 含 mTLS 客户端私钥；`rpc-analysis/server/evidence/certs/private_key_xor_03.pem` 为从引擎提取的敏感测试材料。本审计只看到路径与说明，未打开或打印内容。 | `rpc-analysis/docs/README.md:163-165`；`rpc-analysis/server/mechanism.md:44` | 文档明示；实际密钥内容未验证 |

目录体积、文件数量与文件时间只帮助判断投入规模和证据位置，不构成侵权、派生作品或商业秘密结论。上述实查没有穷尽 `.tmp`、`.pkgs`、`.pylib`、缓存与构建目录，也没有打开每个二进制核对哈希。

## 商业化计划

根目录方案是**面向电竞赛事经营的商业立项建议**，不是回放软件的商业计划书。它按每年 15 场设计：1 场 S 级、4 场 A 级、4 场 B 级、6 场 C 级，年度奖金合计约 222 万元，标准档总投入约 1,850 万元；方案明确说第一年营收约 500 万元、三年难以自负盈亏，建议按年度品牌预算而非赛事利润立项。见 `帝国系列赛运营方案.md:5-9,15-20,122-128,143-147`。

面向对象包括职业与业余选手、观众、主播与平台、赞助商和考虑补贴的地方政府。赛制设公开报名、邀请与资格赛，C 级报名上限 1600 天梯分，B 级推荐上限 2400、A 级不设上限；转播以中文和英文双主直播间为主，其他语种由合作主播转播；S 级和 A 级要求每局结束后公开隐藏选择记录，所有比赛录像由选手上传供裁判抽查。见 `帝国系列赛运营方案.md:24,52,54-71,132-145,151-153`。这些是计划面向的参与者与受众，不能据此说已有注册用户或上线产品。

收入来源是冠名赞助、次级与分站赞助、转播权、门票与周边，第三年另计地方补贴；第一年收入约 490 万元、第三年约 1,400 万元，三年累计投入约 4,850 万元、累计收入约 2,790 万元、净投入约 2,060 万元。组织上建议境内公司承担国内执行与开票、香港或新加坡公司承担国际合同与外汇，团队 14 人、第一年先 10 人。见 `帝国系列赛运营方案.md:73-94,130-143`。方案另列精简、标准、旗舰三档，并推荐第一年以 1,250 万元混合赞助头部赛事与自建 B/C 级；这些是备选预算，不是已签合同或已发生收支（`帝国系列赛运营方案.md:124-128,169-175`）。

方案确有对外公开活动的设想：公开报名、公开预选、赛事转播、选手上传录像和部分公开选择记录，目标包括做成 AoE2 社区默认的第三方赛事品牌。它没有写软件原型的公开发布、开源、上架、付费下载或订阅；反而回放层文档把素材、截图、数据与原型限定为本机私有，明确提醒不得公开分发，若未来公开演示需先替换为自制或授权素材。见 `帝国系列赛运营方案.md:24,52,69,153` 与 `playback/README.md:9,98`、`playback/assets/README.md:407-409`。

方案没有出现“微软”“Microsoft”“官方授权”“游戏许可”或向权利人申请素材/接口许可的表述。它写到的“官方”仅是把 Age of Empires 官网用作公开赛事数据来源；推进风险时提议沟通的对象是 Red Bull、Nili、T90 等现有赛事主办方，不是微软、World's Edge、Forgotten Empires 或 Capture Age。见 `帝国系列赛运营方案.md:94,151,157-159`。因此现有记录既不能证明已获游戏或 Capture Age 授权，也不能证明曾向微软提出申请。

方案最后要求先拍板预算档次、S 级城市、与现有主办方合作或独立办；其文件时间早于技术产物数日，技术文档搜索未发现引用该赛事方案。没有材料证明已批准预算、成立公司、签下赞助、举办赛事或产生回放软件收入。赛事方案中的商业雄心与软件原型当前明确限定的私有研究用途需要分别看待。

## 与 Capture Age 的关系

| 目录或层次 | 文档记录的实体、方法及与 Capture Age 本体的关系 | 证据路径:行号 |
|---|---|---|
| `rpc-analysis/client` | 对已安装 Capture Age 1.27.1 Electron 客户端做静态逆向：用 `cade.node` 的 RSA 公钥和 AES-256-GCM 解开 580/580 个加密资源，恢复 Electron 主进程和 worker JavaScript、协议生成代码与 13 个 RPC 的 schema。这是对 Capture Age 桌面程序代码、打包和协议的逆向，不是游戏服务器分析。 | `rpc-analysis/client/README.md:1,19-24`；`rpc-analysis/client/mechanism.md:76-97`；`rpc-analysis/docs/README.md:29-31` |
| `rpc-analysis/server` 与 `rpc-analysis/docs` | 对 `AoE2DE_s.exe` 做静态逆向：检索 PE 字符串、RTTI、枚举、证书和定点反汇编，确认游戏内自带 gRPC 服务；捕获/探针验证其 mTLS 行为。属于游戏引擎接口研究，不是 Capture Age 程序本身。 | `rpc-analysis/docs/README.md:25-35,66`；`rpc-analysis/server/mechanism.md:3-15,182-183` |
| `capture-baseline` | 在一次真实回放中同时运行游戏与 Capture Age，通过自建用户态 TCP 中继记录两者之间的 TLS 密文。它是抓取方法与动态基线，不交付 Capture Age 的替代品，也没有成功解出该会话的 gRPC 方法和字段。 | `capture-baseline/baseline.md:5-7,69-75,127-142,200-205,243-245` |
| `capture-go`、`client` | 自研 Go 客户端不是 Capture Age 的插件或包装器。它读取 Capture Age 的运行配置取得 mTLS 证书，直接连游戏内同一 RPC 服务并复刻 `Info→Oracle→AccessFlag→LoadGame→Frames`；文档明确称不依赖 Capture Age 运行、不需要移植其桌面程序。当前 README 同时保留多代冻结历史。 | `client/README.md:1-3,19,79-82,88`；`rpc-analysis/docs/README.md:25-35` |
| `capture-short` | 用 `gocade` 对短录像独立采集，记录采集前、后 Capture Age 均未运行，由 `gocade` 自启引擎并调用同一内部 RPC。它是最终网页视图的原始数据来源。 | `capture-short/README.md:1-5,47-73,84-94` |
| `replay-format/ca`、`gostate` | 从 Capture Age 解密后的 worker JavaScript 定位 `Frame.patch` 栈式指令机并机械抽取 schema，再按该语义实现 Go 状态解析器。文档用“移植 JS 解码器”“CA 证据的 Go 归一化”描述；其输入是游戏经 RPC 发出的帧，不是调用 Capture Age 服务。 | `replay-format/ca/README.md:1-8,22-27,34-62`；`replay-format/gostate/README.md:3-5`；`client/README.md:455` |
| `replay-format/engine`、`engine-deep`、`engine-fieldmap` | 对《帝国时代 II：DE》游戏引擎本身的 `Frame` 生成、序列化、patcher 状态结构与字段偏移做逆向。其中 `engine-deep` 来自运行内存转储并记录调试尝试，`engine-fieldmap` 对转储作静态解码；研究对象是游戏引擎。 | `replay-format/engine/README.md:1-5`；`replay-format/engine-deep/README.md:3-19,25-27`；`replay-format/engine-fieldmap/README.md:5-9` |
| `replay-format/schema`、`semantics`、`container`、`docs` | 把 Capture Age、游戏引擎与采集内容整理为协议 schema、字段语义字典、自定义 `.gocap` 容器和交付手册。`.gocap` 是工作区自创封装，不是游戏或 Capture Age 的原生格式。 | `replay-format/docs/DELIVERABLES.md:3-5,25-35,103-126` |
| `playback`、`playback/derive`、`playback/data`、`playback/assets` | 最终回放原型是独立运行的离线简化显示层，文档称不调用 Capture Age、与 Capture Age 不等价，也未做像素级对照；同时其状态和渲染理解大量取材于对 Capture Age worker/native 的逆向以及游戏素材。 | `playback/README.md:3-5,41-51,82-90`；`playback/derive/README.md:3-5` |
| `playback/research/assets`、`playback/research/ca-animation`、`playback/research/tick-seek` | `assets` 盘点游戏安装素材和 DAT 动画字段，未提取音频；`ca-animation` 静态研究 Capture Age 的 worker、`cade.node`、D3D11 渲染和动画字段，明确未启动程序、未做动态抓帧/断点/内存对照；`tick-seek` 是后续性能与视图设计研究，不是已交付功能。 | `playback/research/assets/README.md:1-7,197-204,263-269`；`playback/research/ca-animation/README.md:3-13,26-28`；`playback/research/tick-seek/README.md:160,264-266` |
| `research/go-launch` 与 `tooling` | `research/go-launch` 研究纯 Go 经 Steam URL 启动/重启引擎及 Windows 完整性边界，后被并入 client；`tooling` 存放 Ghidra、x64dbg、反汇编库、Go/protoc 等工具。工具存在不等于每件都被成功用于最终产品。 | `research/go-launch/README.md:1,7-11`；`research/go-launch/INTEGRATION-NOTE.md:3-6`；`tooling/README.md:3-16` |
| `replay`、`replay2` | 本地 `.aoe2record` 输入集，不是 Capture Age 本体或分析交付。两份被引用的输入见 `capture-baseline` 与 `capture-short`，其余文件来源未说明。 | `capture-baseline/baseline.md:19-20`；`capture-short/README.md:13-15`；实查目录 |

### 文档明确记录的逆向、抓取、内存与校验事实

- **反编译、反汇编与解密确实发生。** Capture Age 客户端逆向以解密 bundle、读取原生模块和重建 protobuf 为主；对 `cade.node`、引擎和服务端另有 Capstone 定点反汇编、字符串/RTTI 检索与自写提取脚本。工具清单列有 Ghidra 12.2 与 x64dbg，但服务端 Ghidra 全量自动分析两次因内存不足失败。没有证据表明已获得 Capture Age 源码授权，也没有清洁室开发记录。见 `rpc-analysis/client/mechanism.md:76-97`、`rpc-analysis/server/mechanism.md:182-183`、`playback/research/ca-animation/README.md:26-28`、`tooling/README.md:5-9`。

- **有本地抓包，范围是游戏与 Capture Age 之间的回环通信。** `capture-baseline` 让 Python TCP 中继占用 `[::1]:4341`，把 Capture Age 到游戏引擎的字节原样转发并逐块记录，保存 C2S/S2C 原始 TLS 密文、时间索引与握手信息；它明确不是内核 pcap，不含链路层，也没有捕获 Capture Age 的外网遥测、更新、Sentry 或游戏自身的 Steam/Xbox 连接。抓到的是 TLS 1.3 密文，客户端证书/私钥不能解密既有临时密钥会话，文档承认方法归属与部分字段仍是静态代码和日志支持的推断。见 `capture-baseline/baseline.md:5-7,29-30,65-75,198-205`。

- **Frida 是失败且弃用的尝试。** 文档记录安装 Frida 17.32.1，尝试 hook `ws2_32` 的 `WSARecv/WSASend`，出现 last-error 干扰和回放停滞，相关记录保留为失败样本；最终干净抓取用 TCP 中继，不依赖 Frida 或动态 hook。后续 `gocade` 的逐字节采集则是自己以 mTLS 客户端收发明文 gRPC，并非从密文解包。见 `capture-baseline/baseline.md:155,159,165-168,215-219`、`client/README.md:233-256`。

- **运行内存读取与调试真实存在，发生在引擎深挖阶段。** 文件明确记录用 `OpenProcess` 加 `ReadProcessMemory` 在两次时点读出游戏进程的代码与只读/数据段，并落盘为五份二进制转储；作者称第二次 `.text` 与磁盘约有 3,159 万字节不同，因此后续以运行内存为准。另用自写调试器 attach、读取模块基址并设置断点，包括 Frames handler、序列化器及 `ws2_32` 发送函数的尝试；多数断点未命中，个别探测出现访问违规崩溃或退出，文档对调试器、断点抑或引擎自身原因明确写为无法判定。这里的事实是读取和调试尝试，以及一份成功的 probe4 转储，不包括“所有尝试都成功”。见 `replay-format/engine-deep/evidence/dynamic/INCIDENTS.md:11-36,38-46,53-70`。

- **不是所有逆向环节都读了内存。** `rpc-analysis/client` 对 Capture Age 主要是静态解密资源；`replay-format/ca` 是读解密后的 JS 和既有采集；`playback/research/ca-animation` 明说没有动态抓帧、断点或内存对照。`engine-deep` 后期的 task-32/35 又回到对已有转储的离线分析。因此应把“网页离线回放”“gocade 实时采集”“引擎深挖读取内存/尝试断点”分成不同行为，不能笼统说最终软件运行时在读取游戏内存。见 `replay-format/engine-deep/README-task32.md:3`、`replay-format/engine-deep/README-task35.md:3`、`playback/research/ca-animation/README.md:26-28`。

- **证书和校验的实现须精确表述。** `gocade` 使用 Capture Age 配置中解密出的根证书、客户端证书与私钥，文档记录无客户端证书时引擎不返回 HTTP/2 数据、带该证书时可调用 `Info`。Go 代码使用 `InsecureSkipVerify: true` 同时启用自定义 `VerifyConnection`，以该根做 X.509 链、有效期、KeyUsage 和名称检查；作者称这是规避 Go 对无 SAN 的 CN-only 证书的默认拒绝，并声称不是关闭校验。这是代码行为自述，本审计未审计源码或动态复验，也不对其是否构成绕过技术限制作结论。见 `capture-baseline/baseline.md:79-88`、`client/README.md:365,372-376`。

- **所读文档没有记载绕过游戏反作弊、DRM、登录或付费验证的操作或结果。** 文档记录的采集对象是真实引擎与 Steam，使用引擎要求的客户端证书；`gocade` 自述不修改安装目录，但会读取并解密 Capture Age 配置，之后不启动 Capture Age 本体。早期 `gocade decode` 因旧核验失败而拒绝运行，后来的 task-25 记录把基线、速度和 tick 规则改通用后通过，并明确说当时未使用绕过参数；这是工作区对校验口径变更的记述，本审计不对其法律性质定性。对私有接口、加密资源、客户端凭据与内存的使用是否获授权，文档没有回答。见 `client/README.md:3,19,80,377`、`capture-short/README.md:124-129`、`rpc-analysis/docs/README.md:165`。

## 不得外推的事项

- 文件包含游戏精灵、地形、图标、DAT 派生表或内存转储，只能证明复制、提取或衍生的事实，不能单独证明侵权成立，也不能证明已获得许可、属于合理使用或必然构成商业秘密侵犯。法律定性需要适用法、权利人对素材和程序的主张、具体授权及抗辩，超出事实审计。
- 原型的验收和通过率是工作区自存报告，可能是实现方互审或自检；本审计未复跑，不把它们等同于外部独立鉴定。失败的历史版本、后续修正与当前冻结并存，引用时必须带任务号和日期。
- 当前已运行验证的范围是文档记录的一条短录像和 headless 浏览器。不能从它存在推导任意回放、长录像、联网多人、其他版本、其他平台、真实游戏像素或性能已经支持。
- 文档明确说网页原型与 Capture Age 不等价、不调用 Capture Age。不能称其为 Capture Age 替代品、合作产品、官方回放工具或已获背书。研究其行为和协议不产生隶属或授权关系。
- 根目录赛事方案没有证明赛事、商业赞助、公司、收入或软件付费已经实现；现有材料中也没有把提取素材用于公开商业发行的实施证据或计划细节。方案里的预算表和三年预测属于提案，不是合同、发票或经审计财务数据。
- 没有看到微软、World's Edge、Forgotten Empires 或 Capture Age 的授权函、合同、往来邮件或拒绝记录。不能写成“已授权”，同样不能写成“权利人已明确拒绝”。
- 工作区有逆向、内存读取、抓包、调试尝试和直接使用客户端证书的事实，不能因此推断行为人的主观恶意、刑法上的侵入或违反具体条款的法律结论；也不能把失败尝试写成成功获取的数据。失败 Frida 和未命中的断点是反例。
- 不能把“没有提取音频”“没有交付 `.caderec`”“最终网页不要求游戏”扩展成工作区从未处理声音、从不理解该格式或产品全链路不需要游戏。音频仅确认未提取，`.caderec` 仅有静态分析，上游采集明确使用真实游戏。
- 本审计只实查列出的重点目录和文件类型，未穷尽临时目录、压缩缓存、系统临时目录或镜像副本。不能把这里的清单当作全磁盘唯一副本清单，也不能把内存转储称为完整游戏代码或全部素材的复制。
- `replay` 中的大多数 `.aoe2record` 与 `replay2` 的来源、是否公开下载、是否含真人个人信息均未查明，不能假定它们与已说明的长录像来源相同。

## 法务最需知道但文档未说明的空白

### 已查到的本地游戏许可原文

游戏安装在文档所写位置 `E:\Steam\steamapps\common\AoE2DE`。该目录实际存在中文、英文等语言的 EULA 文档及第三方声明，未逐一读取所有译本和每份组件许可。以下是安装副本的原文摘录；引文来自游戏安装文件，不是本审计的法律意见。对 `.docx` 用段落序号定位，序号从 0 起，与工作区相对路径行号不同。

- `E:\Steam\steamapps\common\AoE2DE\Docs\All\Age Empires II EULA - chinese.docx` 标题为“MICROSOFT 软件许可条款”“MICROSOFT AGE OF EMPIRES II”（¶0–2）。¶24 写“该软件只授予使用许可，而非出售……Microsoft 保留所有其他权利……您只能在本协议明示规定的范围内使用该软件”，并引出禁止清单。¶25–31 连续列出：“绕过该软件中的任何技术限制；对‘软件’进行反向工程、反编译或反汇编；……制作超过本协议所规定或适用法律……所允许数量的软件副本；发布该软件以便他人复制；以违反法律的任何方式使用软件；出租、租赁或出借该软件；或使用该软件提供商业软件主机服务。”其中反向工程条明确保留适用法“明示允许”的例外，措辞为“尽管有此项限制……仅在适用法律明示允许的范围内”。英文版 `Docs\All\Age Empires II EULA - eng.docx` ¶24–31 对应写有 “licensed, not sold”“work around any technical limitations”“reverse engineer, decompile or disassemble the software, except and only to the extent that applicable law expressly permits”及 “commercial software hosting services”。该 EULA 没有单独出现“禁止商用”四字，限制的是上列具体行为；也没有专门的游戏素材公开分发许可条款可被已读文本单独确认。
- `E:\Steam\steamapps\common\AoE2DE\Docs\en\NOTICE:1-14` 是随游戏分发的第三方开源材料声明，末尾专门写：“Notwithstanding any other terms, you may reverse engineer this software to the extent required to debug changes to any libraries licensed under the GNU Lesser General Public License.” 同安装目录的 `SoftwareLicenses\NOTICE.txt:4-16` 有同样限定，后文 `:20-80` 列开源组件及各自许可文件。该例外文字指向调试 LGPL 库变更所需的范围，不能仅凭这一句扩展为允许对游戏美术、Capture Age 客户端或整个引擎任意逆向或再分发；这是对文本范围的描述，不是法律判断。
- 同安装目录的 `SoftwareLicenses\NOTICE.txt` 所列是随游戏附带的第三方软件许可，不是游戏美术/音效/数据的授权清单。`resources\_common\credits\credits.txt:1-45` 是制作人员与合作方署名，亦非使用许可。安装目录中还存在其他语言 EULA、`Docs\en\WARRANTY.RTF` 及 SoftwareLicenses 下各组件全文，本审计未逐份审查。

这些文本与工作区行为的交集应由法务判断：EULA 明文禁止绕过技术限制和反向工程并保留法定例外；实际研究记录包含游戏程序内存读取、断点设置、资源提取，采集又解密并使用了 Capture Age 签发的客户端私钥。另一方面，工作区文档同时把原型限定为本机私有，并明确表示公开演示需要授权或替换素材。技术事实本身不能决定是否落入适用法例外。

### 文档未回答或没有记录的事项

1. **授权链和权利边界。** 未找到微软、World's Edge、Forgotten Empires 或 Capture Age 对素材提取、协议逆向、客户端凭据使用、Go 移植、内存转储、截图或衍生渲染的任何许可、合同、联系记录或拒绝函。也未见对 Capture Age 自身最终用户协议、客户端资源许可或商标使用的分析；本审计没有查 Capture Age EULA，不能假设其当然允许解密或使用其证书。
2. **是否属于衍生作品、洁净室证据是否充分。** 文档承认界面状态解码和补丁解释器直接参照 Capture Age 的 JS、重建了其 RPC schema，并保存了解密 JS 与反汇编；所读文档中没有开发隔离、独立规格来源、源代码污染审查或知识产权意见。是否构成复制、衍生、规避技术措施或可受保护的反向工程，需要法务结合具体代码和法域判断，不能由“独立 Go 客户端”或“网页不调用 CA”替代分析。
3. **软件商业化与对外发布的决策。** 技术文档没有功能定价、付费墙、企业客户、许可条款、隐私政策、服务等级、发布国家或商业化时间表，并明确禁止公开分发当前素材/原型。赛事方案的商业收入属于比赛经营。没有证据显示哪份方案已获批准为软件业务，也没有产品上线或商业发行记录可供审计。
4. **个人信息、隐私与素材授权状态。** 原始 RPC、录像、截图、视图、README 或日志可能含本机用户名、绝对路径、玩家名、模组列表、回放路径等；工作区只提醒“本机私有、不要外发”，没有玩家/选手告知同意、数据清单分类、保留期限、脱敏完成情况或第三方处理协议。无法从现有文档判断对外披露的合法性，也无法确认哪些回放由谁录制、拥有何种发布权。
5. **实际访问、复制和传播范围。** 工作区有采集与副本不证明已经上传服务器、发给第三方、做公开演示、售卖或商业使用；同理也无法由文件清单证明这些未发生。文档只记录部分环境“不要外发”和部分工具本地运行，没有组织层面的访问日志、DLP、密钥轮换或对外发布审批记录。
6. **私钥、证书和临时敏感件的处置。** 文档说明 `rpc-analysis/client/evidence/runtime-settings.decrypted.json` 含客户端私钥、服务端分析目录含从引擎提取的私钥材料，并警告仅留本地；未见谁被授权可访问、是否已轮换或受其他限制、保留/销毁计划及泄露影响评估。`client/README.md:374-376` 对最终 `gocade` 的不落盘声明不能推出分析中间件从未有敏感落盘，文档正面确认过这些证据文件存在。
7. **权利人的意思与争议程序。** 没有权利人知悉后表态、下架请求、投诉、律师函或许可谈判记录，也没有预先法律意见或侵权风险评估。不能写成存在默示许可、已经和解或已经收到否定意见。
8. **第三方软件与再分发合规。** `gocade`、`aoeweb.exe`、`gocap.exe`、`derive.exe`、Go/Python 依赖、Ghidra/x64dbg 或重建代码若对外分发，各自的许可通知、源代码提供义务、专利与出口要求由谁负责，文档没有清单或法律结论；本审计没有审计依赖许可证兼容性，也不对随附工具再分发作判断。
9. **证据真实性与可采性。** `.gocap` 作者明确称哈希自洽只证明文件内部一致，不是来源认证，没有数字签名；原始抓取、哈希、内存转储主要由同一项目生成并自存。缺少外部托管时间戳、独立鉴定、完整保管链和版本差异法律影响评估。这不妨碍本文记录作者公开写下的方法，但不足以把自述升级为独立事实。
10. **适用法、合同相对方与期限。** 文档未说明购买游戏/Steam 账户的许可主体、安装副本的 EULA 版本是否对后续更新继续适用、行为发生的司法辖区、诉讼时效或任何法定反向工程例外是否满足。本次只确认 2026-12-18 本机安装目录中存在上述许可文本并摘引，未判断其可执行性、优先顺序或是否有更新条款取代。
