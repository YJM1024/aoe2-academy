# 专业领域全景与能力树

> **研究快照**　历史研究记录。结果依赖当时的样本与计量方法。 [查看说明](SCOPE.md)

**22 个专业领域 · 88 个检查主题 · 66 个不同参考入口**

第一维用 D01–D22 定位专业责任，第二维用各领域下的 .1 至 .4 定位具体内容。主题覆盖表见 [88 项明细](trace/topics.csv)，每一项都有对应的检查问题。依据按领域列出，取舍和反例均为帝国学院的项目判断。参考资料不代表这些工具均已引入。应用前逐项决定适用性。

| 分组 | 责任边界 | 对应专业领域 |
|---|---|---|
| 定义产品 | 承诺、范围、规格、架构 | D01–D03 |
| 工程实现 | 设计系统、前后端、数据 | D04–D07 |
| 比赛中心 | 录像接入、状态、回放、分析、模型 | D08–D12 |
| 迁移运用 | 知识图谱、学习、决策与备战 | D13–D14 |
| 验证与运行 | 质量、安全、发布、可靠性 | D15–D18 |
| 组织与治理 | 协作、追踪、授权、成本 | D19–D22 |

游戏 Wiki 横跨 D01、D03、D07、D08、D13、D21。跨模块能力按责任归属设一份主规格。专业领域数与产品导航数、智能体个数独立。条目是调研与评审入口，正式用例绑定具体 AC、环境与数据。

## D01 产品与范围

产品负责人负责，关联 Q1。依据包括 [GOV.UK 用户故事](https://www.gov.uk/service-manual/agile-delivery/writing-user-stories)、[NASA SWE-072](https://swehb.nasa.gov/spaces/7150/pages/16449898/SWE-072%2B-%2BBidirectional%2BTraceability%2BBetween%2BSoftware%2BTest%2BProcedures%2Band%2BSoftware%2BRequirements)。

- D01.1　四模块
- D01.2　跨模块旅程
- D01.3　版本支持边界
- D01.4　例子与承诺

**落地**　对比用户场景与单页清单，保留跨页路径和撤权反例。  
**抽验**　从录像点击真实知识条目，回退保持视角和时间，失效链接给出原因。  
**拒收例**　四页各能打开却无法串联。

## D02 规格与需求变更

规格责任人负责，关联 Q1 Q2。依据包括 [Spec Kit](https://github.com/github/spec-kit)、[OpenSpec](https://github.com/Fission-AI/OpenSpec/blob/main/docs/concepts.md)、[ISO/IEC/IEEE 29148](https://www.iso.org/standard/72089.html)。

- D02.1　长期基线
- D02.2　变更差异
- D02.3　冲突决策
- D02.4　回写

**落地**　借鉴差量归档，合并前做语义对照，不平行维护两套规格库。  
**抽验**　撤回一条承诺时查到旧版本、授权、替代编号及受影响 AC。  
**拒收例**　直接删旧行使完成率提升。

## D03 领域与架构

架构负责人负责，关联 Q2。依据包括 [Evans DDD](https://www.domainlanguage.com/ddd/reference/)、[C4 上下文](https://c4model.com/diagrams/system-context)、[MADR](https://adr.github.io/madr/)、[ISO/IEC/IEEE 42010](https://www.iso.org/standard/74393.html)。

- D03.1　统一语言
- D03.2　领域边界
- D03.3　三塔依赖
- D03.4　架构决策

**落地**　按业务写权限分界，图按问题绘制，重大取舍保存决策记录。  
**抽验**　画出一个战术从事实到建议的生产者和消费者，识别逆向反馈并记录取舍。  
**拒收例**　用排队指令证明单位已产出。

## D04 交互与设计系统

设计负责人负责，关联 Q5 R02。依据包括 [WCAG 2.2](https://www.w3.org/TR/WCAG22/)、[Storybook 参数](https://storybook.js.org/docs/writing-stories/args)。

- D04.1　设计变量
- D04.2　通用组件
- D04.3　响应式
- D04.4　无障碍

**落地**　优先用项目组件目录，复杂状态再采用故事工具；逐项核对键盘、焦点和对比度。  
**抽验**　同一组件配置大小与主题，键盘访问时间轴、读出未知值，放大后图例可用。  
**拒收例**　仅靠颜色区分推断与事实。

## D05 前端与浏览器状态

前端负责人负责，关联 A03 R02。依据包括 [React 状态](https://react.dev/learn/choosing-the-state-structure)、[Vitest 报告](https://vitest.dev/guide/reporters)、[Playwright 仿真](https://playwright.dev/docs/emulation)。

- D05.1　状态归属
- D05.2　异步竞态
- D05.3　视角切换
- D05.4　错误恢复

**落地**　一个可追溯的选择状态，组件测试补交互，浏览器查真实入口。  
**抽验**　连切两局并延后旧响应，断言屏幕、统计、焦点和 AR 均留在新局。  
**拒收例**　旧请求回写或切换后残留全图。

## D06 Go 服务与接口

服务负责人负责，关联 Q5 A10。依据包括 [Go 竞态](https://go.dev/doc/articles/race_detector)、[OpenAPI 3.1.1](https://spec.openapis.org/oas/v3.1.1.html)、[RFC 9457](https://www.rfc-editor.org/rfc/rfc9457.html)、[JSON Schema](https://json-schema.org/understanding-json-schema/reference/object)。

- D06.1　并发与取消
- D06.2　协议
- D06.3　错误
- D06.4　向后兼容

**落地**　接口描述、结构校验和行为断言分层，错误结构不泄露内部路径。  
**抽验**　旧客户端读取新增可选字段，取消耗时任务无泄漏，重试不产生第二份结果。  
**拒收例**　HTTP 成功而任务状态已损坏。

## D07 存储与数据治理

数据负责人负责，关联 A02 R04。依据包括 [SQLite 备份](https://sqlite.org/backup.html)、[W3C PROV](https://www.w3.org/TR/prov-dm/)、[Protocol Buffers](https://protobuf.dev/programming-guides/proto3/)。

- D07.1　不可变标识
- D07.2　模式迁移
- D07.3　修订失效
- D07.4　恢复

**落地**　先以独立协议和演进试验验证兼容，二进制序列化按测量决定。  
**抽验**　旧新库对读同局，验证丢字段、重复导入、删除和还原后的依赖重建。  
**拒收例**　按设备本地时间错误合并两局。

## D08 来源接入与版本

录像接入负责人负责，关联 A01 R01。依据包括 [官方回放说明](https://support.ageofempires.com/hc/en-us/articles/9897722830100-Age-II-DE-Replays-on-PC)、[aoc-mgz](https://github.com/happyleavesaoc/aoc-mgz)、[Go 模糊测试](https://go.dev/doc/security/fuzz/)。

- D08.1　输入分类
- D08.2　解码范围
- D08.3　坏包
- D08.4　版本路由

**落地**　解析器做差分参考，构建与规则组合逐项放行。  
**抽验**　完整包、截断、错误构建、同构建不同存档码，逐项核对可用能力与拒绝原因。  
**拒收例**　读出头部即标全局可看。

## D09 状态重演与独立格式

重演负责人负责，关联 A01 A02 R01。依据包括 [CaptureAge 独立记录](https://captureage.com/cade/docs/cade-latest/caderecs)、[MCAP](https://mcap.dev/spec)、[官方回放说明](https://support.ageofempires.com/hc/en-us/articles/9897722830100-Age-II-DE-Replays-on-PC)。

- D09.1　跨版本行为
- D09.2　对照独立性
- D09.3　分块随机读取
- D09.4　续演边界

**落地**　容器按寻址、压缩和容错对比；可播放与可继续模拟分验。  
**抽验**　对同一原件逐轨比对，首偏差后拒绝精确断言，跨块定位等价。  
**拒收例**　导出程序既产生结果又产生唯一答案。

## D10 网页回放与 AR

回放负责人负责，关联 A03 R02。依据包括 [WebCodecs](https://developer.mozilla.org/en-US/docs/Web/API/WebCodecs_API)、[像素比](https://developer.mozilla.org/en-US/docs/Web/API/Window/devicePixelRatio)、[Web Vitals](https://web.dev/articles/vitals)、[Playwright 跟踪](https://playwright.dev/docs/trace-viewer)。

- D10.1　音画时钟
- D10.2　空间投影
- D10.3　层级遮挡
- D10.4　设备性能

**落地**　分开测媒体、对象状态、渲染和组合。网页性能指标另加跳转与长局内存。  
**抽验**　变速暂停缩放后核对帧时间、地图锚点和统计，丢帧及静音时有明确状态。  
**拒收例**　视频切镜被称为自由相机。

## D11 比赛与战术分析

算法负责人负责，关联 A04 A05 A07 R03。依据包括 [精确率/召回率](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.precision_recall_fscore_support.html)、[GroupKFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html)、[W3C PROV](https://www.w3.org/TR/prov-dm/)。

- D11.1　事件守恒
- D11.2　跨窗组合
- D11.3　分层召回
- D11.4　局部重算

**落地**　按局分集与独立参考匹配，程序优先，证据不足保留未知。  
**抽验**　移动时间块边界，再核对事件、候选、未决池与聚合；盲抽零命中窗口。  
**拒收例**　事件全归档被报告为战术全召回。

## D12 模型工程与评测

AI 评测负责人负责，关联 A06 R03。依据包括 [NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework)、[ISO/IEC 5338](https://www.iso.org/standard/81118.html)、[Promptfoo](https://github.com/promptfoo/promptfoo)。

- D12.1　模型路由
- D12.2　信息截止
- D12.3　评测漂移
- D12.4　用量与复核

**落地**　评测工具只编排，关键结论对照人工标注与确定性核验。  
**抽验**　冻结模型与提示，同一组样本比较轻重模型及反证，记录失败重试的真实消耗。  
**拒收例**　评审模型复述原模型作为独立真值。

## D13 知识生产与教学

知识负责人负责，关联 A08 R05。依据包括 [W3C SKOS](https://www.w3.org/TR/skos-reference/)、[W3C PROV](https://www.w3.org/TR/prov-dm/)、[SHACL](https://www.w3.org/TR/shacl/)、[xAPI](https://github.com/adlnet/xAPI-Spec)。

- D13.1　类型与关系
- D13.2　知识修订
- D13.3　反例
- D13.4　跨局复测

**落地**　借用词表、来源与形状约束，保留业务判据；不预设图数据库。  
**抽验**　撤回一局后重算独立证据，原训练仍按当时题目修订解释，盲题无未来信息。  
**拒收例**　同局切片被当作多局，或复测泄题。

## D14 战情室与模拟

备战负责人负责，关联 A09 R05。依据包括 [OR-Tools](https://developers.google.com/optimization/cp/cp_solver)、[校准](https://scikit-learn.org/stable/modules/calibration.html)、[GroupKFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html)。

- D14.1　赛制合法性
- D14.2　多线预算
- D14.3　反应分支
- D14.4　概率校准

**落地**　从赛制读取人数、队形、局制、禁选与阵营关系。少量规则直接校验，复杂组合可用约束求解，预测须独立留出。

**抽验**　穷举小型赛制，另测非对称、多方阵容和规则切换。区分不可行与未求解，撤销后原局不变。

**拒收例**　固定为两支同人数队伍，或把未选分支当实测胜率。

## D15 测试与质量工程

测试负责人负责，关联 Q6。依据包括 [ISO/IEC/IEEE 29119-2](https://www.iso.org/standard/79428.html)、[Agile Alliance](https://agilealliance.org/glossary/tdd/)、[Gherkin](https://cucumber.io/docs/gherkin/reference/)、[test2json](https://pkg.go.dev/cmd/test2json)。

- D15.1　单元与集成
- D15.2　行为用例
- D15.3　必跑清单
- D15.4　缺陷复现

**落地**　自然语言写验收条件，优先工程原生用例，重复跨团队场景再评估专用运行器。  
**抽验**　保留最小失败样本，故意令测试筛选器不命中，确认拒收。  
**拒收例**　测试进程返回零却没执行关键用例。

## D16 安全与隐私

安全负责人负责，关联 R04。依据包括 [NIST SSDF 1.1](https://csrc.nist.gov/pubs/sp/800/218/final)、[OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)、[NIST Privacy](https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final)。

- D16.1　最小权限
- D16.2　非可信输入
- D16.3　租户隔离
- D16.4　保留与删除

**落地**　按信任边界选 ASVS 检查项，禁止将未脱敏输入默认发送模型。  
**抽验**　同一对象分别以本人、队友、无权账户及撤权后身份访问，检查缓存与导出。  
**拒收例**　页面隐藏但下载接口仍返回数据。

## D17 构建与发布

发布负责人负责，关联 Q7 R06。依据包括 [SLSA 来源](https://slsa.dev/spec/v1.1/provenance)、[GitHub 检查](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)、[语义化版本](https://semver.org/)、[制品摘要](https://docs.github.com/en/actions/tutorials/store-and-share-data)。

- D17.1　依赖锁定
- D17.2　制品来源
- D17.3　环境提升
- D17.4　回滚演练

**落地**　保留可验证来源，发布条件显式检查命中、结果与制品。  
**抽验**　核对验收包与部署包摘要；对照跳过和摘要不符情形，演练旧版恢复。  
**拒收例**　验收后重新构建并沿用旧结论。

## D18 稳定性与运维

运维负责人负责，关联 A10 R06。依据包括 [OpenTelemetry](https://opentelemetry.io/docs/concepts/signals/)、[SLO](https://sre.google/workbook/implementing-slos/)、[金丝雀发布](https://sre.google/workbook/canarying-releases/)。

- D18.1　可观测性
- D18.2　服务目标
- D18.3　容量与故障
- D18.4　分批发布

**落地**　按用户路径设服务指标和错误预算；小规模发布先做回退演练。  
**抽验**　以普通录像成功转化和回放首帧为服务指标，实测队列饱和、重启、告警、恢复。  
**拒收例**　服务在线而所有对局都转换失败。

## D19 多智能体协作

协作规范负责人负责，关联 Q1 Q5。依据包括 [Agent Skills](https://agentskills.io/specification)、[BMad](https://docs.bmad-method.org/reference/skills-and-agents/)、[Google 评审](https://google.github.io/eng-practices/review/reviewer/looking-for.html)、[Actions 权限](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)。

- D19.1　授权边界
- D19.2　专业职责
- D19.3　并发
- D19.4　交接

**落地**　角色按实际风险调用，写入权与复核权分离。  
**抽验**　清空对话仅凭快照重建任务、权限和下一步。检查写入冲突、未核回执和重复执行。  
**拒收例**　子任务自报完成触发整版签收。

## D20 追踪、独立验收与配置管理

独立验收人负责，关联 Q1 Q6。依据包括 [NASA SWE-072](https://swehb.nasa.gov/spaces/7150/pages/16449898/SWE-072%2B-%2BBidirectional%2BTraceability%2BBetween%2BSoftware%2BTest%2BProcedures%2Band%2BSoftware%2BRequirements)、[StrictDoc](https://strictdoc.readthedocs.io/en/latest/latest/docs/strictdoc_01_user_guide.sdoc-TRACE.html)、[Nx 影响分析](https://nx.dev/docs/features/ci-features/affected)、[Superpowers](https://github.com/obra/superpowers/blob/main/skills/verification-before-completion/SKILL.md)。

- D20.1　双向追踪
- D20.2　变更影响
- D20.3　证据关联
- D20.4　独立裁决

**落地**　先维护稳定 ID 与关系，迁移工具前验证原表无损导入。  
**抽验**　从 F07 找到 E2 与 R01，撤销 E2 后重新阻塞；从失败输入回溯功能与版本。  
**拒收例**　只查表格存在与截图。

## D21 资产、许可与供应链

资产责任人负责，关联 R02 Q7。依据包括 [SPDX](https://spdx.dev/learn/overview/)、[Scorecard](https://openssf.org/projects/scorecard/)、[SLSA 来源](https://slsa.dev/spec/v1.1/provenance)。

- D21.1　依赖盘点
- D21.2　授权用途
- D21.3　来源校验
- D21.4　撤销替换

**落地**　软件清单与资源授权分开评审，未知权限不随包发布。  
**抽验**　每项依赖与音画资源追溯来源、版本、适用许可和分发范围，移除失权条目后重测。  
**拒收例**　参考项目开源即推定其全部素材可分发。

## D22 项目经济性与持续改进

项目负责人负责，关联 Q1 Q7。依据包括 [ISO/IEC/IEEE 12207](https://www.iso.org/standard/90219.html)、[ISO/IEC 25010](https://www.iso.org/standard/78176.html)、[DORA](https://dora.dev/guides/dora-metrics-four-keys/)、[SLO](https://sre.google/workbook/implementing-slos/)。

- D22.1　投入计量
- D22.2　质量成本
- D22.3　瓶颈
- D22.4　退役计划

**落地**　分别报告人时、墙钟、等待、缓存、账单与固定成本；工期看关键依赖。  
**抽验**　抽一批任务按通过独立验收的单位核算工时与调用、返工、机器开销，回退与退役有恢复证明。  
**拒收例**　仅比较总 token 或以写码速度估整期。
