# P0 需求、全量覆盖与开发核验

[八层总图](README.md) · [单局推演](cases.md) · [MVP 原范围](../../capabilities/mvp-0.1.md) · [原映射](../../capabilities/entity-map.csv)

本页将本轮需要的运行条件约定到可核对的接口。没有新增模型调用、产品测试或独立盲标样本。正式运行的调度实现、模板库与出版样式仍在后续阶段。

## 1　逐层清单与不变量

每个唯一对象按“已评、明确排除、待办、失败”四类取一个当前去向。去向的并集等于原清单，任意两类交集为空。已评内部单列缺证。不适用必须有规则依据。一个输入关联多条边仍只算一个输入，未做的分支另计。待办和失败不能算分析完整。检索不到对象时仍查源清单、排除原因、版本、扫描范围和空查询依赖，不按空集合宣称全量完成。

| 层 | 在产出前怎样定分母 | 需要分别记录 |
| --- | --- | --- |
| L0 | 授权原轨、原始事件及可识别发生 | 未识别、别名、缺轨与顺序争议 |
| L1 | 授权 25 及未配原始任务角色两个集合 | 未接续、部分投入、撤销与失败 |
| L2 | 所有授权唯一 26，残余活动和未扫分区独立 | 实返、合格复用、缺证、未送、失败及新线索 |
| L3 | 各发现池、N18、独立 32 和逐点计划分开 | 正式 36、待补候选、零问原因、逐问状态、竞争解释 |
| L4 | 规则作用域内可比较的独立点对和多点扩展，先列全部可查分区 | 关系成立、仅邻接、冲突、已剪枝条件和未展开范围 |
| L5 | 未组合点及组合的独立投入锚、可能续投和退出区间 | 单波、跨波、断裂、没有续投与未扫 |
| L6 | 各方时轴与战线所涉区段，含空档 | 每段的目标或未能形成解释的原因，按段和时长双核 |
| L7 | 实际参赛主体、适用规则、阶段清单与各可检验路线 | 无法成链、是否有独立全局判断、赛后核验状态 |

**事前泄露检查**　对同一视角、同截止、同来源前缀创建两个输入，只替换隐藏结果、未来分段、观察者不可见行动或消息。比较原始信号集合、选项、提示摘要、排序、复用键和事前结果的语义内容。若某一项的内容随隐藏值改变，整条事前分支退回。真实随机请求用相同已核回执作隔离复核，不能把新采样的自然波动当作泄露证据。整局回顾对已授权的后续过程可变化，但不能污染旧时点。

## 2　模型只在哪些位置介入

| 入口 | 最小输入及必须返回 | 缺回执时 |
| --- | --- | --- |
| L2 初判 O0 | 固定全量 ID、角色、时空、关系、摘要、反证、缺口、证据索引。每个 ID 返回短解释、可能的点与关联、疑点、取证建议或明确无依据 | 已完成的程序结构保留，未得合格回执逐项补跑 |
| L3 单点 | 给选择问题、可知快照、各选项程序裁决、实际承诺及允许的作用窗。返回每个目的的支持、反证、假设、推翻条件和待补项 | 可保留已核选择和时间计算，语义未评 |
| L4–6 | 先核成员、时窗、资源和退出，再对本层提问共同作用、目标延续或主动与被迫 | 缺模型不填共同目的，真实成员和未判断范围保留 |
| L7 | 各方路线、阶段承诺、对手响应、空白段和反例。返回独立全局比较及引用。揭晓后另建对照 | 不能拿局部点级回答代替全局回执 |

**运行和恢复**　上下文共享只在权限与截止一致时进行。每包每问绑定候选 ID、问题修订、视角、快照和允许的证据 ID。答复按 ID 集合、目标、数值单位、原引用、时刻、角色、正反命题校验。模型声称“在 100 秒已知”却引用 104 秒送达的消息，应退回该条并记录受影响派生。置信表述不作特征实测。未核准在途结果不能写进正式 35。

- 冻结 N21 和 64 后登记 67。按任务幂等键原子核用途、可用余额和授权上限，预留后在实际发送前再验权和取消状态。按 N24 记每次尝试，真实发送才建 N25。排队撤权立即停止，迟到回执不得覆盖新结果，已发费用与争议仍保留。
- 首包后最多两轮补证。先向程序请求明确对象、字段、区间和可翻转的命题，再追仍影响判断的冲突或反例。无来源、无增益或证据已足即停。切批、升级、重试不重置轮数。缺视野不能用深度模型补齐。
- 已知未受理且许可预算仍有效时只补缺项。受理不明先查账，禁止自动重发。新尝试保留原业务幂等号，模拟与真实分开。估算取互斥的普通输入、缓存输入和计费输出分别乘同口径单价，另加独立计费项，已含推理量不重复加。实际成本按 ER04 实结减冲正逐笔对账。预留、释放和估算不算实结，未知用量不填零。
- 合成例中 100 项已有 40 项完全等价，其余每包 10 项，需送 6 包。若一包未确认，已核覆盖 90/100。不能用成功 5 包除已确认 5 包声称全量。分页不改变应处理集，重跑只调失效或欠项。

## 3　独立检漏与版本复用

1. 按 [G6 原判据](../../capabilities/capability-tree.md#g6-01-a) 在开发验收时锁定独立参考。按系列整组隔离已见样本，双人盲标，分歧由第三方裁决。含未知、近似失败、零候选局和随机空窗，调整过规则的样本不得继续充当未见留出。此处是评测设计，未执行盲标。
2. 按局、方、观察者、对象代次集合、必要动作、选择问题和阶段筛配对。发布判断另核命题类型和解释方向。事件锚毫秒必须相同，采样锚必须落在同一对相邻实测窗且跨度不超登记间隔加校准上限。静态位置同图同格，区域交集含核心对象，缺坐标只在预先允许免空间要求时放行。
3. 建可配对二部图。先最大化一对一命中数，再最小化锚点绝对误差和，平局按排序后的参考与预测 ID 对序列取字典序最小。候选与实际交付判断各自匹配。若参考 A 可配甲、乙，B 只能配甲，应选 A→乙、B→甲，防止局部贪心漏 B。
4. 候选召回和交付召回各用对应唯一命中数除明确阳性参考数。阳性上的弃答计漏报，参考未知单列。以实际命名交付数为分母核唯一真命中率及重复率。同参考的额外等价交付算重复误报，异题误报另列。零分母不报满分。合成 4 条阳性，候选命中 3 条，命名交付 4 条中真命中 2、重复 1、异题 1，则两项召回为 75%、50%，真命中率 50%，重复率 25%。这与 O0 是否全评是不同问题。
5. 对未匹配参考，逐层找第一个输入缺失、条件过严、关联错位、任务未跑或报告遗漏处。保留原始失败、改动、回归和新增留出。正反机会送后续知识分析时按 32 去重，保留不可判及排除项，单场不作普遍结论。

**特征和修订**　派生值要能回读原读数、单位、分子分母、精度、基准群及转换修订。标准化占比按已登记同一基准重算，基准为零则未知。比较主体、用途、实际依赖、授权代次和可知前缀后才可复用。逐一验证旧引用在新版本的等价性并重绑，任一失效只重跑受影响项。旧空窗新增一条送达消息时从其查询 66 反查机会、无响应主张、依赖组合和报告。局部再算须与同一输入的完整重算对比语义值、引用、否决原因和缺口。不等价则停用该复用途径。新版本发布前保持旧完整 35 可追溯，撤权后旧版本也须再次鉴权。

**交接**　开发按 [MVP 验收](../../capabilities/mvp-0.1.md) 的 A2–A5 分别验证证据、全量、离线报告和错版。报告按局、21、35、64、用途与视角锁定。每层提供范围、摘要、选取理由、去向数、未处理数和稳定明细入口，按 ID 核所有页面并集、首尾与重复。用户可从 34 追到 N22、58、65/66，再回事实主体和原行。调整显示数量不重新解释。反馈记录原录像修订、问题、反例、采纳决定与后续实测。需要改变身份或业务约束才回查实体树。

## 4　步骤 3 逐点追溯

取 r6 中 P0 且首次步骤为 3 的 **79 个功能点、83 个技术点**。下表按主要核查入口分组，原映射保留其他依赖。功能点和技术点列使用原树命名空间，最后一列为本版问题。运行、评测类还须结合上文，关联不代表已实现。接入和比赛基础引用 [r7 范围](../match-analysis/coverage.md)，出版、网站及后续库按原路线另核。

| 核查主题 | 功能点 | 技术点 | 设计入口 |
| --- | --- | --- | --- |
| 引用与数值 | [F12.02.a 对齐特征读数](../../capabilities/mapping.md#f12-02-a) | [G3.01.a 验证引用身份](../../capabilities/mapping.md#g3-01-a) · [G3.01.b 核对引用数值](../../capabilities/mapping.md#g3-01-b) · [G3.02 审核解释依据](../../capabilities/mapping.md#g3-02) · [G3.04.b 复算标准化特征](../../capabilities/mapping.md#g3-04-b) | [L0.01](L0.md#l0-01) [L3.03](L3.md#l3-03) [T1.03](L3-analysis.md#t1-03) [T1.13](L3-analysis.md#t1-13) |
| 原序和证据 | [F19.01.a 定位触发记录](../../capabilities/mapping.md#f19-01-a) · [F19.01.b 区分同刻多项](../../capabilities/mapping.md#f19-01-b) | [D4.01.a 保全全部事件](../../capabilities/mapping.md#d4-01-a) | [L0.01](L0.md#l0-01) [L0.04](L0.md#l0-04) [L0.05](L0.md#l0-05) |
| 跨片与并行 | [F19.02.a 接续跨窗行为](../../capabilities/mapping.md#f19-02-a) · [F19.02.b 检查并行模式](../../capabilities/mapping.md#f19-02-b) | [M2.03.a 识别多设施重叠](../../capabilities/mapping.md#m2-03-a) · [M2.03.b 核验持续生产](../../capabilities/mapping.md#m2-03-b) | [L1.04](L1.md#l1-04) [L2.02](L2.md#l2-02) [X3.11](L3-types.md#x3-11) |
| 全量清单 | [F19.03.a 找全模式](../../capabilities/mapping.md#f19-03-a) · [F19.03.b 取回全部战术点](../../capabilities/mapping.md#f19-03-b) · [F19.04.a 查没有命中的窗口](../../capabilities/mapping.md#f19-04-a) · [F19.04.b 找未命名活动](../../capabilities/mapping.md#f19-04-b) · [F19.04.c 复查发现盲区](../../capabilities/mapping.md#f19-04-c) | [T2.01.b 核查零候选原因](../../capabilities/mapping.md#t2-01-b) · [T2.02 索引全部活动](../../capabilities/mapping.md#t2-02) | [L2.01](L2.md#l2-01) [L3.01](L3.md#l3-01) [X3.20](L3-types.md#x3-20) |
| 模式去向 | [F19.05.a 核对模式去向](../../capabilities/mapping.md#f19-05-a) | [T2.03.a 展开战术追问](../../capabilities/mapping.md#t2-03-a) · [T2.03.b 核对问题状态](../../capabilities/mapping.md#t2-03-b) | [L2.04](L2.md#l2-04) [L2.05](L2.md#l2-05) [L3.02](L3.md#l3-02) |
| 选择身份 | [F19.05.b 打开独立战术点](../../capabilities/mapping.md#f19-05-b) · [F19.05.c 核对判断依据](../../capabilities/mapping.md#f19-05-c) · [F19.05.d 合并等价判断](../../capabilities/mapping.md#f19-05-d) · [F19.05.e 区分同时两问](../../capabilities/mapping.md#f19-05-e) · [F19.05.f 复核结论变化](../../capabilities/mapping.md#f19-05-f) | [T3.01.a 构建战术点](../../capabilities/mapping.md#t3-01-a) · [T3.01.b 合并等价问题](../../capabilities/mapping.md#t3-01-b) · [T3.02.a 拆分冲突判断](../../capabilities/mapping.md#t3-02-a) | [L3.06](L3.md#l3-06) [X3.20](L3-types.md#x3-20) [X3.21](L3-types.md#x3-21) |
| 分批转移 | [F19.06.a 查每批转移](../../capabilities/mapping.md#f19-06-a) · [F19.06.b 判断是否接续](../../capabilities/mapping.md#f19-06-b) | [T1.05 配对分波转移](../../capabilities/mapping.md#t1-05) | [L1.04](L1.md#l1-04) [L2.02](L2.md#l2-02) [L4.02](L4.md#l4-02) |
| 尝试与执行 | [F20.01.a 识别尝试](../../capabilities/mapping.md#f20-01-a) · [F20.01.b 确认执行](../../capabilities/mapping.md#f20-01-b) | [T1.04.b 判定目标达标](../../capabilities/mapping.md#t1-04-b) | [L1.02](L1.md#l1-02) [T1.07](L3-analysis.md#t1-07) [T1.11](L3-analysis.md#t1-11) |
| 目标与后效 | [F20.02.a 核定目标阈值](../../capabilities/mapping.md#f20-02-a) · [F20.02.b 判断是否达标](../../capabilities/mapping.md#f20-02-b) · [F20.03.a 量出实际后效](../../capabilities/mapping.md#f20-03-a) | [T1.04.c 评估独立后效](../../capabilities/mapping.md#t1-04-c) | [T1.08](L3-analysis.md#t1-08) [T1.11](L3-analysis.md#t1-11) [T1.12](L3-analysis.md#t1-12) |
| 排序与近失 | [F21.01.a 解释优先级](../../capabilities/mapping.md#f21-01-a) · [F21.01.b 检查排名变化](../../capabilities/mapping.md#f21-01-b) · [F21.02.a 找回低分判断](../../capabilities/mapping.md#f21-02-a) · [F21.02.b 追溯去重结果](../../capabilities/mapping.md#f21-02-b) · [F21.03.a 打开近似失败](../../capabilities/mapping.md#f21-03-a) · [F21.03.b 复查排序反转](../../capabilities/mapping.md#f21-03-b) | [T4.01.a 排列复盘价值](../../capabilities/mapping.md#t4-01-a) · [T4.01.b 排列补证紧迫度](../../capabilities/mapping.md#t4-01-b) · [T4.02 清点待判队列](../../capabilities/mapping.md#t4-02) | [X3.21](L3-types.md#x3-21) [X3.22](L3-types.md#x3-22) |
| 全量初判 | [F23.01.a 查预读分母](../../capabilities/mapping.md#f23-01-a) · [F23.01.b 核预读真实性](../../capabilities/mapping.md#f23-01-b) | [G4.01.a 分发轻量预读](../../capabilities/mapping.md#g4-01-a) · [G4.01.b 核对预读覆盖](../../capabilities/mapping.md#g4-01-b) | [L2.03](L2.md#l2-03) [L2.04](L2.md#l2-04) [L2.05](L2.md#l2-05) |
| 预算与回执 | [F23.06.a 查调用预留](../../capabilities/mapping.md#f23-06-a) · [F23.06.b 拆分实际用量](../../capabilities/mapping.md#f23-06-b) · [F23.06.c 对照账单](../../capabilities/mapping.md#f23-06-c) · [F23.06.d 处理受理不明](../../capabilities/mapping.md#f23-06-d) · [F79.02 拆分成本记录](../../capabilities/mapping.md#f79-02) | [G2.02.b 隔离模拟账目](../../capabilities/mapping.md#g2-02-b) · [G5.01.a 预留任务预算](../../capabilities/mapping.md#g5-01-a) · [G5.01.b 复验发送许可](../../capabilities/mapping.md#g5-01-b) · [G5.02.a 登记每次尝试](../../capabilities/mapping.md#g5-02-a) · [G5.02.b 复核实际费用](../../capabilities/mapping.md#g5-02-b) | [L2.05](L2.md#l2-05) [X3.02](L3-types.md#x3-02) |
| 复用及重算 | [F23.07.a 查看增量复用](../../capabilities/mapping.md#f23-07-a) · [F23.07.b 认清缓存来源](../../capabilities/mapping.md#f23-07-b) | [D5.01.b 重验回取授权](../../capabilities/mapping.md#d5-01-b) · [D5.02.a 登记空窗依赖](../../capabilities/mapping.md#d5-02-a) · [D5.02.b 传播修订失效](../../capabilities/mapping.md#d5-02-b) · [D5.03.a 校验局部重算](../../capabilities/mapping.md#d5-03-a) · [D5.03.b 控制未变复用](../../capabilities/mapping.md#d5-03-b) · [G3.05.a 证明局部等价](../../capabilities/mapping.md#g3-05-a) · [G3.05.b 重绑证据引用](../../capabilities/mapping.md#g3-05-b) · [G5.03.a 按点恢复调用](../../capabilities/mapping.md#g5-03-a) | [T1.14](L3-analysis.md#t1-14) [X3.02](L3-types.md#x3-02) |
| 撤权与取消 | [F23.08.a 取消在途解释](../../capabilities/mapping.md#f23-08-a) · [F23.08.b 撤回查阅许可](../../capabilities/mapping.md#f23-08-b) | [S5.03 执行撤权检查](../../capabilities/mapping.md#s5-03) · [G5.03.b 中断失效任务](../../capabilities/mapping.md#g5-03-b) | [L0.03](L0.md#l0-03) [L2.05](L2.md#l2-05) |
| 可知前缀 | [F24.01.a 核实信号送达](../../capabilities/mapping.md#f24-01-a) · [F24.01.b 重现事前判断](../../capabilities/mapping.md#f24-01-b) | [M5.01.d 核定首次看见](../../capabilities/mapping.md#m5-01-d) · [T5.01 冻结可知信号](../../capabilities/mapping.md#t5-01) | [L0.03](L0.md#l0-03) [L3.03](L3.md#l3-03) [T1.03](L3-analysis.md#t1-03) |
| 最早最晚 | [F24.02.a 核最早可行动时刻](../../capabilities/mapping.md#f24-02-a) · [F24.02.b 倒推最晚出发时刻](../../capabilities/mapping.md#f24-02-b) | [T5.02.a 求机会可行窗](../../capabilities/mapping.md#t5-02-a) · [T5.02.b 反算最晚响应](../../capabilities/mapping.md#t5-02-b) | [T1.04](L3-analysis.md#t1-04) [T1.05](L3-analysis.md#t1-05) [T1.06](L3-analysis.md#t1-06) |
| 机会及反例 | [F24.03.a 清点独立机会](../../capabilities/mapping.md#f24-03-a) · [F24.03.b 判断是否错失](../../capabilities/mapping.md#f24-03-b) | [T5.02.c 枚举独立决策机会](../../capabilities/mapping.md#t5-02-c) · [T5.03 判定机会响应](../../capabilities/mapping.md#t5-03) · [K5.01 归类正反机会](../../capabilities/mapping.md#k5-01) | [L3.04](L3.md#l3-04) [T1.06](L3-analysis.md#t1-06) [T1.07](L3-analysis.md#t1-07) [X3.20](L3-types.md#x3-20) |
| 支援时限 | [F18.01.a 查报点是否送达](../../capabilities/mapping.md#f18-01-a) · [F18.01.b 核支援抵达](../../capabilities/mapping.md#f18-01-b) · [F18.01.c 判断是否赶上](../../capabilities/mapping.md#f18-01-c) · [F25.01.a 对齐跨线信号](../../capabilities/mapping.md#f25-01-a) · [F25.01.b 核对响应到场](../../capabilities/mapping.md#f25-01-b) | — | [T1.01](L3-analysis.md#t1-01) [T1.05](L3-analysis.md#t1-05) [X3.17](L3-types.md#x3-17) |
| 独立和共享库存 | [F18.02.a 查资源归属](../../capabilities/mapping.md#f18-02-a) · [F18.02.b 识别并发冲突](../../capabilities/mapping.md#f18-02-b) · [F18.02.c 试算互斥备选](../../capabilities/mapping.md#f18-02-c) · [F18.02.d 隔离独立库存](../../capabilities/mapping.md#f18-02-d) | [B3.01.a 结算共享库存](../../capabilities/mapping.md#b3-01-a) · [B3.01.b 隔离互斥选择](../../capabilities/mapping.md#b3-01-b) · [B3.01.c 分开独立库存](../../capabilities/mapping.md#b3-01-c) · [B3.02.a 检查占用冲突](../../capabilities/mapping.md#b3-02-a) | [T1.04](L3-analysis.md#t1-04) [T1.06](L3-analysis.md#t1-06) [L4.03](L4.md#l4-03) |
| 未支援对照 | [F18.03.a 核实支援净代价](../../capabilities/mapping.md#f18-03-a) · [F18.03.b 比较无支援情形](../../capabilities/mapping.md#f18-03-b) | [M4.02.c 核算支援净代价](../../capabilities/mapping.md#m4-02-c) · [T6.01.c 对照未支援机会](../../capabilities/mapping.md#t6-01-c) | [X3.18](L3-types.md#x3-18) [L4.02](L4.md#l4-02) [L5.03](L5.md#l5-03) |
| 成员与协作 | [F25.02.a 查协作顺序](../../capabilities/mapping.md#f25-02-a) · [F25.02.b 算原线代价](../../capabilities/mapping.md#f25-02-b) | [T3.02.b 核对组合并集](../../capabilities/mapping.md#t3-02-b) · [T6.01.b 验证组合依赖](../../capabilities/mapping.md#t6-01-b) | [L4.02](L4.md#l4-02) [L4.03](L4.md#l4-03) [L4.05](L4.md#l4-05) |
| 跨波与去重 | [F25.03.a 串联多波行动](../../capabilities/mapping.md#f25-03-a) · [F25.03.b 合并重复投入](../../capabilities/mapping.md#f25-03-b) · [F25.04.a 找出接力断点](../../capabilities/mapping.md#f25-04-a) | [M4.03.a 测量恢复间隔](../../capabilities/mapping.md#m4-03-a) · [M4.03.b 核计重复投入](../../capabilities/mapping.md#m4-03-b) · [T6.02.a 连接长程行动](../../capabilities/mapping.md#t6-02-a) · [T6.02.b 结算分波投入](../../capabilities/mapping.md#t6-02-b) | [L5.01](L5.md#l5-01) [L5.02](L5.md#l5-02) [L5.03](L5.md#l5-03) [L5.04](L5.md#l5-04) |
| 恢复与退出 | [F25.05.a 核逐波恢复](../../capabilities/mapping.md#f25-05-a) · [F25.05.b 定位退出条件](../../capabilities/mapping.md#f25-05-b) | — | [L5.02](L5.md#l5-02) [L5.05](L5.md#l5-05) |
| 阶段与转向 | [F16.01.b 提出阶段目标](../../capabilities/mapping.md#f16-01-b) · [F16.02.b 区分主动与被迫](../../capabilities/mapping.md#f16-02-b) · [F16.03.a 核实持续行动](../../capabilities/mapping.md#f16-03-a) · [F16.03.b 查转型兑现](../../capabilities/mapping.md#f16-03-b) · [F16.03.c 查对手是否抵消](../../capabilities/mapping.md#f16-03-c) · [F25.04.b 复查阶段转向](../../capabilities/mapping.md#f25-04-b) | [M3.03.b 合并团队局势](../../capabilities/mapping.md#m3-03-b) · [T6.03.a 检验阶段目标](../../capabilities/mapping.md#t6-03-a) · [T6.03.b 比较阶段替代路线](../../capabilities/mapping.md#t6-03-b) · [T6.03.c 区分主动与被迫改线](../../capabilities/mapping.md#t6-03-c) | [L6.01](L6.md#l6-01) [L6.02](L6.md#l6-02) [L6.03](L6.md#l6-03) [L6.04](L6.md#l6-04) |
| 竞争路线 | [F16.04.a 比较全局解释](../../capabilities/mapping.md#f16-04-a) | [T6.04.a 重建全局竞争路径](../../capabilities/mapping.md#t6-04-a) · [T6.04.b 挑战全局解释](../../capabilities/mapping.md#t6-04-b) · [G4.02 生成全局比较](../../capabilities/mapping.md#g4-02) | [L7.01](L7.md#l7-01) [L7.02](L7.md#l7-02) [L7.03](L7.md#l7-03) |
| 赛果隔离 | [F16.05.b 隔离事后偏见](../../capabilities/mapping.md#f16-05-b) | [G3.03 隔离事后信息](../../capabilities/mapping.md#g3-03) · [G8.03 隔离不同时间视角](../../capabilities/mapping.md#g8-03) | [L3.03](L3.md#l3-03) [L7.04](L7.md#l7-04) [L7.05](L7.md#l7-05) |
| 独立抽检 | [F79.01 核对漏报抽检](../../capabilities/mapping.md#f79-01) | [G6.01.a 锁定独立参考](../../capabilities/mapping.md#g6-01-a) · [G6.01.b 筛选同题配对](../../capabilities/mapping.md#g6-01-b) · [G6.01.c 核对时空锚点](../../capabilities/mapping.md#g6-01-c) · [G6.01.d 求最优一对一匹配](../../capabilities/mapping.md#g6-01-d) · [G6.01.e 计算候选召回](../../capabilities/mapping.md#g6-01-e) · [G6.01.f 核算发布召回](../../capabilities/mapping.md#g6-01-f) · [G6.01.g 核算发布精度与重复误报](../../capabilities/mapping.md#g6-01-g) | [L3.01](L3.md#l3-01) [X3.20](L3-types.md#x3-20) |
| 模板与逐问回执 | [F82.01 查看适用模板](../../capabilities/mapping.md#f82-01) · [F82.02 查清每问状态](../../capabilities/mapping.md#f82-02) | [G7.02 绑定分析模板](../../capabilities/mapping.md#g7-02) · [G7.03 登记逐问结果](../../capabilities/mapping.md#g7-03) · [G7.04 固定日常分析版本](../../capabilities/mapping.md#g7-04) | [X3.02](L3-types.md#x3-02) [T1.14](L3-analysis.md#t1-14) [X3.19](L3-types.md#x3-19) |
| 覆盖与未知 | [F82.03 检查上层覆盖](../../capabilities/mapping.md#f82-03) · [F82.04 区分当时与赛后](../../capabilities/mapping.md#f82-04) | [I2.03 保留未知区间](../../capabilities/mapping.md#i2-03) · [G8.02 逐层清点分析范围](../../capabilities/mapping.md#g8-02) | [L2.05](L2.md#l2-05) [L6.05](L6.md#l6-05) [L7.04](L7.md#l7-04) |
| 规则迭代 | [F86.01 查看首版范围](../../capabilities/mapping.md#f86-01) · [F86.02 归集疑难样本](../../capabilities/mapping.md#f86-02) | [T1.03.b 登记战术判据](../../capabilities/mapping.md#t1-03-b) · [T1.03.c 回退规则版本](../../capabilities/mapping.md#t1-03-c) · [G9.01 聚合分析问题](../../capabilities/mapping.md#g9-01) | [X3.01](L3-types.md#x3-01) [X3.19](L3-types.md#x3-19) [T1.14](L3-analysis.md#t1-14) |
| 单点证据 | — | [G1.01 生成最小证据卡](../../capabilities/mapping.md#g1-01) · [G8.01 核查单点语义](../../capabilities/mapping.md#g8-01) | [L2.03](L2.md#l2-03) [X3.21](L3-types.md#x3-21) |
| 跨点目标 | — | [G8.04 比较跨点目标假说](../../capabilities/mapping.md#g8-04) | [L4.04](L4.md#l4-04) [L5.04](L5.md#l5-04) [L6.03](L6.md#l6-03) |
