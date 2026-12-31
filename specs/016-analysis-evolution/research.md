# 016 · 规划依据与未决风险

**来源**　负责人从三塔、层级属性与特征抽象，确定日常执行和定期整理。第十四阶段定义操作界面，第十七阶段复盘收紧设计边界，第十八阶段补充可操作原型。第十九阶段最终授权八专题六批，通用系统独立开发就绪，保留跨塔检验及陌生扩展，三塔适配后续再做。原始委托在本会话，业务定位见[规格](spec.md)。

| 决定 | 依据和取舍 | 本次要反驳的错误 |
|---|---|---|
| 复用领域身份，兼容新元模型 | [实体](../../docs/architecture/entities/README.md)、[元模型 A](../003-design-pyramids/tactical-redesign/metamodel-AF/A/decisions.md)及[最新 L0～L1](../003-design-pyramids/tactical-redesign/L0-L1-integrity/r32/README.md)。规则注册与真实运行分离 | 展示属性被用于分析，旧包未选列被当成源端无证 |
| 计算可复用，语义消费者只读合法包 | [D02～07、11](../../docs/architecture/pyramids/README.md)及[r32 F](../003-design-pyramids/tactical-redesign/L0-L1-integrity/r32/F/README.md)。抽象不够由生产方补交 | 同值异证误复用、空查询丢依赖、事后信息污染盲答 |
| 沿用既有管理职责 | [工作台](../007-professional-workbench/domain.md)、[发布](../007-professional-workbench/release.md)。第十九阶段给出执行规则，第二十阶段落公共设施 | 超时重发，账单未知被计零，送达当作采用 |
| 分开分析研究和版本准入 | [跨局](../../outputs/design-pilot/kpx-01/10/0001/out/evolution.md)、[知识](../../outputs/design-pilot/kpx-01/11/0002/out/design.md)。消费现有规则，独立评测再切换 | 调参复用同系列、试算授权被当成发布许可 |
| 业务深度按接手验收 | [项目说明](../../docs/design-process/README.md)和[交付基准](../../docs/imperial-code/DELIVERY.md)。手算、可操作推演与实证各有范围 | 只验证页面或穷举语言细节，漏掉核心业务决定 |

以上为冻结时可查的来源，专项中的草案仅供对照。真实费率、硬件、人员与授权均不从演示反推。

第 10、11 阶段以归档的跨局演化、知识层与执行及 K/P/X 领域设计为范围参照。009 历史复审另有在途工单，未将其可变稿件锁作本批前提。正式接入前由领域适配方逐键核新版接口与授权，落差阻断对应适配。
