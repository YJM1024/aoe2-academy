# DES-06　V0.1 设计覆盖与独立验收

按 [CHG-SCOPE-03](../imperial-code/SCOPE.md) 和[交付基准](../imperial-code/DELIVERY.md)复核。**本版只裁决六项设计。** [原始要求](../imperial-code/trace/baseline.csv)、[补充项](../imperial-code/trace/README.md)与[分派表](assignments.csv)用于检查设计是否遗漏承诺。现有产品的[限定样例](acceptance.md)保留原证据等级。

## 1　独立复核怎么运行

在仓库根目录使用 Python 3.10 及以上和 [go.mod](../../go.mod) 指定的 Go 工具链，备好依赖和可写构建缓存。经授权后将环境变量 `AOE_PLAYBACK_KOTD4` 和 `ACADEMY_DES05_CANCEL` 分别指向[甲、乙两份本机观测目录](des-05.md#sources)。这些开发样本不随仓库分发，不是盲测集。不要公开路径、原表或可识别摘要。

```sh
python3 -B docs/architecture/verify.py
```

[核验程序](verify.py)先核对法典、原计划摘要与双向依赖，再复算知识目录，最后运行 `go test -count=1 -json ./docs/architecture`，逐名比对下列 20 项。缺样本、跳过、未命中、执行失败、缺少终态、设计输入在运行中变化均返回非零。普通 `go test` 允许无实样时跳过 DES-05，不能据此通过本版。程序只提交检查结果，G5 仍由独立复核人逐项判定。

| 设计 | 主责 | 先独立核对的 AC 与拒收条件 | 必跑 Go 测试 |
|---|---|---|---|
| DES-01 | pyramids | [四模块](des-01-02.md#des-01)逐项对照 F 归属。核对同名 ID 的体系、来源、代次和分支。错局同号必须拒绝 | TestDomainMap TestScopedFeatureExample |
| DES-02 | pyramids | [三塔](des-01-02.md#des-02)逐层核对输入、维度、算法、输出、证据、消费者和反例。复算 819 ms 取消与 P→X，未知构建不得继承支持 | TestCommandStreamMatrix TestKnowledgeTrace |
| DES-03 | featuredesign | [C01–C24](coverage.md#capabilities)逐项对照生产者和消费者，逆改一个约束后核对[降级与恢复](des-03-04.md#capabilities) | TestSharedCapabilities |
| DES-04 | featuredesign | [按层取值](des-03-04.md#selection)，分别复算观测与[目标向量](des-03-04.md#metrics)。缺测、空分母、错视角或单位不兼容不能产出确定值 | TestFeatureSelection TestMetricVectors TestMetricFamilies TestTargetMetrics TestFeatureComparison |
| DES-05 | flowdesign | [甲乙实样](des-05.md#sources)核原行、观测与报告，再审[跨模块往返](des-05.md#roundtrip)和[重演端口](des-05.md#replay)。拒收错局、越权、迟到和替身冒名 | TestDES05Sources TestDES05ReplayPort TestDES05Return |
| DES-06 | gates | [五个矩阵](coverage.md)、分派、反向影响、验收顺序与原始范围可复算。欠主责、漏测、失效和把计划当签收均须拦截 | TestInventory TestBidirectionalProductMapping TestAssignments TestDeliveryLedger TestDES06Review TestDES06Impact TestDES06Stages |

每行对应 `TASK-DES-xx`、`AC-DES-xx`、`TEST-DES-xx`。行内测试与人工复算共同构成必跑范围。主责和规格、验收、发布边界见[本版接单记录](assignments.md)。相互引用的测试可复用本候选同一次运行，跨行不能覆盖缺失判据。DES-02 的 819 ms 样本还需 DES-05 实样结果，DES-03 与 DES-04 还需 DES-06 的 A、B 表核对。

**同一候选。** 记录程序输出的设计 SHA-256 和核验时的代码基线、变更清单、工具版本与环境。程序对 [fingerprint](verify.py) 列明的设计、法典、知识目录、Go 依赖声明与内部源码等逐项取 SHA-256，按相对路径排序，将每个十六进制摘要、两个空格、相对路径与换行拼接后再取 SHA-256。独立报告目录排除在外，避免自引用。该值辅助定位受审输入。私有样本、运行环境、提交、实际制品及签收人的真实性仍须分别核实。

## 2　追踪范围与分母

1. **设计范围**按 [A–E 矩阵](coverage.md)核对 24 项共享能力、23 层、6 个样本族、7 类对象生命周期、10 个产品组。样本族数量仅说明登记了哪些类别。C、D、E 的末列必须指向有效分派。E 的产品组不得重叠、断号，所列技术项须确属该组的直接依赖，整表须覆盖 R01–06 和 SUP-01–09。
2. **分派范围**从冻结的 80 个产品项、73 个技术项和 6 个整体验收场景出发，另核 9 项补充。每个 ID 均须有目标期、单一主责岗位、设计入口、依赖、正例、反例及验证状态。逐项比对原表、[223 条直接关系](../imperial-code/trace/links.csv)和分派，反查技术消费者，另验 R、SUP 的联测前置、间接依赖与环路。岗位分派不等于后续版本接单。每行用例须到对应版本绑定真实输入、候选及可执行入口。
3. **本版退出**要求独立判为通过的设计数 / 6 = 100%，同候选已通过的必跑测试 / 冻结必跑测试 = 100%。单列两项 Python 核对、20 个命名 Go 测试和逐项人工复算，子测试保留首败、跳过及重试记录。零分母、过期、缺样本、未命中、未裁决均不通过。仅本版设计通过才可进入 V0.2。
4. **最终发行**另按 [Q1–Q7 与 R01–R06](../imperial-code/DELIVERY.md)核对当前批准范围内正式需求签收率、核心设计评审完成率和必跑测试通过率，各须 100%。两套范围都列分子、分母、未验及撤销项。SUP 的合并和细化保留逐条去向，不把 168 行当独立功能数。还需清零阻断与严重缺陷、复核风险接受、回滚与真实部署。只用规划、测试数量或文档链接不得授予验收。

## 3　可复验的拒收与恢复

| 原因 | 怎样复现 | 最早退回位置与恢复 |
|---|---|---|
| 漏派、漏依赖、无用例 | TestAssignments 删除 E2、清空主责或用例。F76 将 D6 偷换为 D5 并保留依赖数。SUP-04 将 B3 换成 B2 | G2 从原要求补派，重验 223 条关系与联测前置。可另跑下方漏派文件 |
| 越界豁免 | TestAssignments 将 E1、F07、F08 或 SUP-08 整项改为仅调研，或删除 E1 同局首差、F07 契约、SUP-04 赛中调整建议或决策时点 | G2 恢复正式范围。E1 须实测已有导出表挂接与同局首差，F07 验证原件入口和契约，F08 实测构建能力与历史观测，SUP-08 核验评估报告。逐项核对[赛中报点反例](delivery.md)，迟到信息不得用于先前建议 |
| 错局、撤权、乱序 | TestDES05Sources 让乙的事实核对甲的报告。TestDES05Return 改视角、权限修订、对象代次或导航代次。按 [F76](assignments.md)逐查旧链接、直接分块与受控缓存 | G1 审核身份和失效边界。撤权立即停读，丢弃在途旧响应，重授权后按新范围重取。三路服务端实测仍属于 R04 |
| 版本或证据失效 | TestDES06Review 更换输入字节、规则、候选，令裁决时刻等于证据到期点或早于运行结束，改成作者自签 | G4 重跑受影响断言，核对结束时刻 ≤ 裁决时刻 < 有效期终点。G5 由非作者重新裁决，撤权优先于未到期证据 |
| 失效传播过窄或过宽 | TestDES06Impact 用分派反查 E2 和 F76 的完整依赖路径 | E2 变更复核 F07、F08、F73 及相关联合结果，独立观测包 V7 与 F29 的既有播放证据不因这条边失效。F76 变更另查 R04、SUP-07、R06。未知影响时扩大复验 |
| 越版或伪签 | TestDES06Stages 调换顺序、前版缺裁决、沿用旧候选、跳过 V2.1。TestDeliveryLedger 拒收直接把盘点改为已验收 | 留在前版补证。按同一候选复验后独立裁决，发布与环境核验另记 G6 |

上述反例在内存中改变副本或核对已有观测。证据时限与裁决顺序采用合成记录检验断言，没有向真实身份或权限服务写入数据。只有[游戏重演端口](des-05.md#replay)允许隔离替身。正式实测、替身联测、真实引擎命中分列，真实重演命中为零。F07、E2 和 R01 不得由另一局的已有观测、静态地图或测试提供方签收。

以下两个命令**各自预期退出 1**。第一条应报 G2 漏派 `tech.E2`。第二条应报 `incomplete delivery`，分列 159 项和 9 项未签收。其他失败须先查原因，不得算作成功捕获。

```sh
python3 -B docs/imperial-code/verify.py --case docs/imperial-code/examples/missing-e2.json
ACADEMY_REQUIRE_COMPLETE=1 go test -count=1 ./docs/architecture -run '^TestDeliveryLedger$'
```

## 4　复核交接

独立验收人从原要求抽查正反路径和真实输入，依[收据与裁决模板](../imperial-code/TEMPLATES.md)在 `assurance/v0.1.md` 记录候选、独立性、实跑命令、输入范围、结果、首次失败、受影响项、限制与复验条件。逐项给出通过、拒收或不可判。修订后保留旧结果和失效原因。作者不能写入自己的独立裁决。运行自动检查不产生 DEC 或 REL。
