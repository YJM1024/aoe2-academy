# 帝国学院 · AoE2 Academy

帝国学院是面向《帝国时代 II》玩家的独立项目，围绕录像复盘、战术研究、沙盘推演与专项练习展开。

从一场比赛的录像中找到关键决策，回到当时的玩家视角，推演其他走法。把多场比赛中反复出现的决策整理成例题，再用陌生的局面检验自己是否真正理解。

**现行建设依据**　[帝国法典](docs/imperial-code/README.md) · [CHG-SCOPE-03](docs/imperial-code/SCOPE.md) · [逐版退出条件](docs/imperial-code/ROADMAP.md) · [分派与检查](docs/architecture/assignments.md)

**V0.1 交付边界**　[六项架构设计](docs/architecture/README.md)及其流程、契约、分派、反例和验收入口。每版独立验收后才启动下一版。下列本地功能沿用旧版名称，只说明既有代码的可用范围。仓库发布不代表网站已部署或产品已签收。

| 后续目标 | 独立验收范围 |
|---|---|
| V0.2 → V0.3 → V1.0 | 真实录像接入、独立观测包、比赛和战术分析、真实模型评测。仅[游戏重演引擎的直接接口](docs/architecture/des-05.md#replay)可用隔离替身联测，真实转换与续演另验 |
| V2.0 → V2.1 → V2.2 | 先验网页自由回放和同步统计，再验 AR 与 AI 决策复盘，最后验手工原创美术、动作、动画、音效、分文明配音与音乐 |
| V3.0 → V4.0 | 先验版本化 Wiki、知识图谱与异局练习，再验按赛制动态确定参赛人数、队形、局制、禁选和阵营关系的备战沙盘 |

## 现有本机工作台

**本机可用**　[本机批量导入与失败重试](docs/architecture/batch.md) · [战术待查队列与逐点取证](docs/architecture/review-queue.md) · [独立抽窗复核](docs/architecture/blind.md) · [独立观测包](docs/V2.md)

**比赛中心**　[本地检索与跨局对照](docs/architecture/catalog.md) · [高级筛选](docs/architecture/event-filters.md) · [候选查证](docs/architecture/proof.md) · [生产记录](docs/architecture/production.md) · [从曲线查到具体时刻](docs/V2.md)

**[历史实现核对表](docs/architecture/acceptance.md)**　80 项功能、73 项技术能力及六项整体验收。另有[九项补充要求](docs/architecture/assignments.md)。普通录像无法直接还原原版游戏画面。

**当前可运行版本**　Go 后端与 React / TypeScript 本地工作台。运行下列命令后打开 [帝国学院](http://127.0.0.1:8787/)。默认使用合成演示，可按 [数据源说明](docs/V2.md) 换成普通录像、SAGE 全图导出或独立观测包。七局[观测包实测记录](docs/planning/OBSERVATION-RESULTS.md)列出体积与适用范围。

```sh
(cd web && npm ci && npm run build)
go run ./cmd/server
```

**[本地备战沙盘](docs/V4.md)** 仅支持两方人数相同、每方 1 至 4 人与 BO1、BO3、BO5、BO7。可试用策略分支、路线标记、分工和局间修订。1v1–4v4 只是后续通用赛制的示例。

**使用边界**　普通录像显示可核实的指令及目标坐标。全图播放需要兼容的状态轨道。尚无通用原生重演、多版本游戏引擎或公开部署。高层推理采用离线模拟。[重演候选路线与未决条件](docs/planning/ENGINE-DECISION.md) · [分析运行手册](docs/ANALYZER.md) · [独立事实格式与示例](docs/FACTS-V1.md)

**[本地知识学院](docs/V3.md)** 可按类型检索、比较正反例、在合成局面练习并查看覆盖缺口。

**[本地网页复盘](docs/V2.md)** 支持 SAGE 全图数据回放、临时 AR 标记与间距、普通录像指令坐标图和合成演示。临时标记不代表 V2.1 决策复盘已验收。

**[本机离线研究](docs/V1.md)** 提供事件分块、行为模式、特征、八层模拟分析、统计指标与跨局分组。

**历史方案**　[产品功能树与技术能力树](BUILD-PLAN.md)保留初始编号、依赖和验收条件。[单局实施方案](PHASE-1.md)以真实双靶场片段为例。[动态采样方案](research/SAMPLING-PLAN.md)说明程序如何先发现候选，再缩减模型输入。

[设计与交付索引](docs/planning/START.md)汇总引擎选型、第一期后端验收、预算和通用备战设计。

**技术栈**　正式后端统一使用 Go。前端使用 React 和 TypeScript，先设计通用组件库，再组合页面。仓库中的 Python 脚本用于研究对照，正式服务无需运行 Python。

## 先打开这三个入口

| 想了解什么 | 从哪里开始 |
|---|---|
| 产品为什么值得做，第一版先交付什么 | [产品总方案](PRODUCT-STRATEGY.md) · [网页回放与竞品](REPLAY-DESIGN.md) |
| 给一份录像，怎样识别版本、提取状态和长期播放 | [引擎选型与兼容验证](ENGINE.md) · [七局压缩实测](research/CACHE-STUDY.md) |
| 如何从一个片段走到更高层的知识 | [知识体系](KNOWLEDGE-V2.md) · [逐层设计](KNOWLEDGE-LAYERS.md) · [综合问题](KNOWLEDGE-COMBINATIONS.md) |

## 两个离线样例

下载仓库后在浏览器中打开下列文件。GitHub 文件页主要用于阅读源码。

- [知识分层手册](research/knowledge_atlas.html)可单文件离线使用。查找“连续施压”，点开净收益、时间窗口、后方负荷和相应的下层知识。目录包含 19 类知识的 99 层设计，以及 24 个跨类型问题的 83 个组合节点。
- [样本回放与教学题](research/demo.html)须与同目录下的 demo.js 和 sample.js 一起使用。可查看一局公开样本的数值投影、跳转和虚构对照题。只展示已有字段，原始游戏、美术和声音均未附带。[样本说明和复现](research/README.md)

## 架构共识

1. **录像入库**　保留原件、规则和来源身份。系统选择支持相应版本的解析或重演提供方。只有指令时标清能力范围，不假定全部状态已知。
2. **分析与回放**　同一事实流可供程序统计、战术发现、知识证据和回放缓存使用。单次分析可边读边算。对不可再生的轨道、已发布的证据及高频访问片段优先保留独立状态。按需导出离线包。
3. **从比赛到知识**　M 追查事实，L 分析当时的选择，K 提炼可跨局检验的知识。同一知识可被多座塔引用。横向关联、时序与论证依赖分开管理。
4. **控制成本**　已发现机会不设建档数量上限。先用程序计算，再对重点、反例和缺口进行模型分析。修订时依据来源、范围和版本补算。
5. **分清证据**　真实记录、推断、假设、模拟和个人偏好各自标示。盲题只用当时可知的信息。合成题与真实比赛统计隔离。

## 文档导航

| 方向 | 当前方案 | 补充资料与历史取舍 |
|---|---|---|
| 产品与训练 | [产品路线](PRODUCT-STRATEGY.md) · [地图增强、决策与沙盘](DECISION-LAB.md) | [早期产品场景](PRODUCT.md) |
| 回放与呈现 | [网页功能树](REPLAY-DESIGN.md) · [原生观感与操作](REPLAY-FIDELITY.md) | [既有格式、项目与样本](REPLAY-ARCHITECTURE.md) |
| 版本与存储 | [多版本引擎、直算与缓存](ENGINE.md) · [十种分块编码比较](research/CACHE-STUDY.md) | [历史构建清单](REPLAY-BUILDS.md) · [一千对文件长度](research/storage_summary.json) |
| 比赛与战术分析 | [分析系统](SYSTEM.md) · [三座金字塔](PYRAMIDS.md) · [18 层维度](DIMENSIONS.md) | [案例与验收题](PYRAMID-EXAMPLES.md) · [设计复核](PYRAMID-REVIEW.md) · [早期想法](ANALYSIS.md) |
| 知识与认知 | [知识图与知识原子](KNOWLEDGE-V2.md) · [局部塔](KNOWLEDGE-LAYERS.md) · [综合塔](KNOWLEDGE-COMBINATIONS.md) | [可查询手册](research/knowledge_atlas.html) · [结构数据](research/knowledge_atlas.json) |
| 工作量与预算 | [单局模型测量](research/TACTIC-TOKENS.md) · [预算试算表](budget/tactical-analysis.xlsx) | [早期整站估算](ESTIMATE.md) · [可调估算程序](research/analysis_budget.py) |
| 验证与演进 | [执行记录](EXECUTION-LOG.md) · [实验入口](research/README.md) | [分析结构样例](research/analysis_schema.sql) · [采样损失](research/sampling_grid_result.json) |

较早文档保留决策背景。范围与分期以[现行修订](docs/imperial-code/SCOPE.md)为准，目标接口以[架构设计](docs/architecture/README.md)为准。原知识目录中的 v2.1 是研究修订号。旧 K0–K5 保留作跨局研究流程。模型、单价、吞吐、工期与综合评分属于当时的情景假设，采购和上线前应另行核对。

## 本地检查

正式后端使用 Go 1.26 或更新版本。首次构建需要下载 Go 模块。下列命令可做本机检查。V0.1 完整设计复核需按[架构说明](docs/architecture/README.md)配置两份授权实样，测试跳过或无命中不能签收。

```sh
go test ./...
go test -count=1 ./docs/architecture -run '^TestAssignments$' -v
go build -o outputs/bin/academy ./cmd/academy
outputs/bin/academy help
```

以下检查在项目根目录运行，使用 Python 3.12 标准库，无需联网、游戏、模型密钥或第三方服务。

```sh
python3 -B docs/imperial-code/verify.py --source BUILD-PLAN.md
python3 research/check_contract.py
python3 research/knowledge_graph.py
python3 research/decision_checks.py
python3 research/build_knowledge_atlas.py
python3 research/check_package.py
```

依赖公开数据的可重复实验另见[实验说明](research/README.md)和[压缩对照](research/CACHE-STUDY.md)。仓库附有可核对的结果与输入摘要，不随附原始比赛档、私有讨论附件、原版运行时或游戏资源。
