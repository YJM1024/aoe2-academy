# 帝国学院 · 实体属性与关系设计 r4

**2026-12-18　待用户终审**　沿用已确认的 [r3 系统实体树](../../capabilities/entity-tree-r3.md)。十支 110 点，共 927 个专属字段，其中 379 个为关系字段。共用属性只定义一次。字段数按每张卡的行计，包含关系，不含重复继承的字段和复合值的内部成员。

[共用属性与失效规则](common.md) · [复合字段内部结构](structures.md) · [反向关系索引](relations.md) · [24 层分析入口](layers.md) · [五组推演](scenarios.md) · [复审记录](../../../specs/003-design-pyramids/detail-review.md)

**先读一个点**　从 [36 独立战术点](05-tactics.md#e-36) 看一次选择怎样认定，再查 [52 分析维度](07-analysis.md#e-52) 如何提问、[N21 实例分析计划](08-execution.md#e-n21) 如何选路、[58 特征值](07-analysis.md#e-58) 如何复用。最后用[双靶场例子](scenarios.md)从报告回查原行证据。

## 分支索引

| 分支 | 轮次 | 点数 | 专属字段 | 其中关系 | 核心问题 |
|---|---:|---:|---:|---:|---|
| [01 领域元模型](01-meta.md) | 1 | 7 | 53 | 17 | 定义、分类和实例怎样分开 |
| [02 游戏基础数据](02-game.md) | 2 | 10 | 66 | 26 | 版本与游戏机制怎样生效 |
| [03 赛事与对局](03-competition.md) | 2 | 13 | 95 | 36 | 谁在什么时间真正出场 |
| [04 比赛数据 · M0–M7](04-match.md) | 3 | 13 | 127 | 57 | 依据哪些事实能够结算 |
| [05 战术数据 · L0–L7](05-tactics.md) | 3 | 11 | 94 | 55 | 选择和解释怎样分开 |
| [06 知识与跨局研究 · K0–K7](06-knowledge.md) | 3 | 12 | 83 | 33 | 一个主张是否有独立反例 |
| [07 分析能力与特征](07-analysis.md) | 1 | 9 | 84 | 22 | 按什么口径计算与复用 |
| [08 分析运行与演化](08-execution.md) | 4 | 17 | 164 | 66 | 如何重跑、对账和回退 |
| [09 产品应用](09-applications.md) | 5 | 13 | 121 | 55 | 如何复盘、学习和推演 |
| [10 账户与协作](10-access.md) | 5 | 5 | 40 | 12 | 谁能继续使用或撤回内容 |
| 合计 | 5 | 110 | 927 | 379 | 全局复审核同一组文件 |

## 按实体点直达

### 01　领域元模型

- **金字塔与层级**　[01 金字塔](01-meta.md#e-01) · [02 层级](01-meta.md#e-02)
- **类型与属性**　[03 实体子类型](01-meta.md#e-03) · [04 层级属性](01-meta.md#e-04)
- **分类与关联**　[N01 分类方案](01-meta.md#e-n01) · [N02 分类项](01-meta.md#e-n02) · [06 实体关系](01-meta.md#e-06)

### 02　游戏基础数据

- **游戏版本与规则**　[N03 游戏构建](02-game.md#e-n03) · [08 规则包](02-game.md#e-08) · [N04 规则条目](02-game.md#e-n04)
- **文明与科技**　[10 文明](02-game.md#e-10) · [N05 科技](02-game.md#e-n05)
- **对象类型**　[11 单位类型](02-game.md#e-11) · [12 建筑类型](02-game.md#e-12)
- **地图与环境**　[09 地图类型](02-game.md#e-09) · [N06 资源类型](02-game.md#e-n06) · [N07 地形类型](02-game.md#e-n07)

### 03　赛事与对局

- **赛事安排**　[N08 赛事](03-competition.md#e-n08) · [N09 赛制](03-competition.md#e-n09) · [13 系列赛](03-competition.md#e-13) · [N10 赛程局位](03-competition.md#e-n10)
- **资格与出场**　[15 玩家](03-competition.md#e-15) · [16 队伍](03-competition.md#e-16) · [N11 报名阵容](03-competition.md#e-n11) · [ER01 出场记录](03-competition.md#e-er01)
- **实际比赛**　[14 对局](03-competition.md#e-14) · [N12 当局阵营](03-competition.md#e-n12) · [17 席位](03-competition.md#e-17)
- **选择与裁决**　[N13 禁选记录](03-competition.md#e-n13) · [N14 赛事裁定](03-competition.md#e-n14)

### 04　比赛数据 · M0–M7

- **来源与事实版本**　[19 来源材料](04-match.md#e-19) · [N16 数据轨道](04-match.md#e-n16) · [21 比赛事实版本](04-match.md#e-21)
- **局内身份**　[N15 局内地图](04-match.md#e-n15) · [18 局内对象](04-match.md#e-18)
- **M0–M3 · 输入与测量**　[20 M0·比赛清单](04-match.md#e-20) · [22 M1·比赛事件](04-match.md#e-22) · [23 M2·状态观测](04-match.md#e-23) · [24 M3·统计指标](04-match.md#e-24)
- **M4–M7 · 行为与结果**　[25 M4·原子行为](04-match.md#e-25) · [26 M5·行为模式](04-match.md#e-26) · [27 M6·阶段局势](04-match.md#e-27) · [28 M7·终局结算](04-match.md#e-28)

### 05　战术数据 · L0–L7

- **发现、判断与证据**　[N17 决策信息快照](05-tactics.md#e-n17) · [32 决策机会](05-tactics.md#e-32) · [33 决策选项](05-tactics.md#e-33) · [N18 战术候选](05-tactics.md#e-n18) · [34 分析判断](05-tactics.md#e-34) · [35 战术分析版本](05-tactics.md#e-35)
- **L3–L5 · 战术**　[36 L3·独立战术点](05-tactics.md#e-36) · [37 L4·战术组合](05-tactics.md#e-37) · [38 L5·高级聚合战术](05-tactics.md#e-38)
- **L6–L7 · 战略**　[39 L6·阶段战略](05-tactics.md#e-39) · [40 L7·全局战略](05-tactics.md#e-40)

### 06　知识与跨局研究 · K0–K7

- **研究与验证**　[N19 研究协议](06-knowledge.md#e-n19) · [N20 样本集](06-knowledge.md#e-n20) · [42 正反案例](06-knowledge.md#e-42) · [ER02 战术发现簇](06-knowledge.md#e-er02)
- **K0–K3 · 术语、操作与选择**　[44 K0·事实与术语](06-knowledge.md#e-44) · [45 K1·操作程序](06-knowledge.md#e-45) · [46 K2·战术方法](06-knowledge.md#e-46) · [47 K3·条件判断](06-knowledge.md#e-47)
- **K4–K7 · 迁移与解释**　[48 K4·规律与原则](06-knowledge.md#e-48) · [49 K5·认知模型](06-knowledge.md#e-49) · [50 K6·战略意识](06-knowledge.md#e-50) · [51 K7·风格与哲学](06-knowledge.md#e-51)

### 07　分析能力与特征

- **分析能力**　[52 分析维度](07-analysis.md#e-52) · [53 分析策略](07-analysis.md#e-53) · [54 分析方法](07-analysis.md#e-54) · [55 分析执行器](07-analysis.md#e-55)
- **统一特征**　[56 特征定义](07-analysis.md#e-56) · [58 特征值](07-analysis.md#e-58)
- **模板和识别**　[60 分析模板](07-analysis.md#e-60) · [61 模式定义](07-analysis.md#e-61) · [62 识别规则](07-analysis.md#e-62)

### 08　分析运行与演化

- **任务与实际执行**　[ER03 分析批次](08-execution.md#e-er03) · [N23 分析任务](08-execution.md#e-n23) · [67 分析运行](08-execution.md#e-67) · [N24 执行尝试](08-execution.md#e-n24) · [N25 模型调用](08-execution.md#e-n25) · [ER04 费用分录](08-execution.md#e-er04)
- **实例分析**　[N21 实例分析计划](08-execution.md#e-n21) · [N22 维度分析结果](08-execution.md#e-n22)
- **证据与依赖**　[65 证据](08-execution.md#e-65) · [66 依赖](08-execution.md#e-66)
- **研究、复核与演化**　[N26 问题记录](08-execution.md#e-n26) · [63 候选变更](08-execution.md#e-63) · [ER05 独立参考标注](08-execution.md#e-er05) · [68 分析评测](08-execution.md#e-68) · [N27 评审决定](08-execution.md#e-n27)
- **版本与发布**　[64 分析版本清单](08-execution.md#e-64) · [N28 发布记录](08-execution.md#e-n28)

### 09　产品应用

- **复盘与学习**　[69 分析报告](09-applications.md#e-69) · [N29 录像片段](09-applications.md#e-n29) · [70 回放标注](09-applications.md#e-70) · [ER06 个人书签](09-applications.md#e-er06)
- **练习与课堂**　[71 练习](09-applications.md#e-71) · [N30 练习作答](09-applications.md#e-n30) · [N31 教练课堂](09-applications.md#e-n31) · [72 能力画像](09-applications.md#e-72)
- **战情室与备战**　[73 备战计划](09-applications.md#e-73) · [N32 作战任务](09-applications.md#e-n32) · [N33 资源承诺](09-applications.md#e-n33) · [74 推演分支](09-applications.md#e-74) · [N34 推演节点](09-applications.md#e-n34)

### 10　账户与协作

- **身份与组织**　[N35 系统账户](10-access.md#e-n35) · [N36 工作区](10-access.md#e-n36)
- **访问和资料控制**　[N37 访问授权](10-access.md#e-n37) · [N38 分享链接](10-access.md#e-n38) · [ER07 资料处置记录](10-access.md#e-er07)

## 设计边界

- 每张卡给出业务身份、主维护方、来源、专属字段、数量、目标和约束。相同英文名始终指向 r3 中的同一实体点。跨版身份及业务范围另见共用字段。数量面向有效业务修订。
- 以 [D01–D12](../pyramids/README.md)、[共享契约](../contracts.md)和 [r3 关系图](../../capabilities/entity-relations.md)为依据。新命名、复合值及关系维护方向是本次具体设计建议。技术树中既有 M7 仍为同条件对照，比赛结算的生产技术点仍待技术树专项登记。
- 未扩充 r3，也未建立独立特征金字塔或分析金字塔。本文不规定数据库表、产品接口和代码。案例均为合成设计核对，用户终审与工程验收分开。
