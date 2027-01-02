# 比赛特征索引 · r7

[八层总图](README.md) · [单局复算与两树反查](coverage.md)

共 107 个分析问题、285 个命名输出。计数按语义键，向量为一个定义。它不表示一局有 285 个值，也不保证每份导出可以给出全部值。点击生产位置查看输入、主体、程序方法和拒绝条件。右栏只列本设计问题表内的直接引用，实际执行按所走分支记录。横线表示未在其他问题的输入列直接引用，仍可供报告、证据查询或战术投影使用。

| 层 | 分析问题数 | 输出键数 |
| --- | ---: | ---: |
| [M0 清单](#index-m0) | 9 | 23 |
| [M1 事件](#index-m1) | 9 | 22 |
| [M2 观测](#index-m2) | 15 | 42 |
| [M3 指标](#index-m3) | 32 | 106 |
| [M4 行为](#index-m4) | 9 | 28 |
| [M5 模式](#index-m5) | 17 | 26 |
| [M6 阶段](#index-m6) | 7 | 18 |
| [M7 终局](#index-m7) | 9 | 20 |

<a id="index-m0"></a>
## M0　清单

| 定义键 | 含义与单位或值型 | 生产位置 | 直接引用该键的分析问题 |
| --- | --- | --- | --- |
| `source.bytes_hash` | 原件摘要（文本） | [M0.01](M0.md#q01) | — |
| `source.content_hash` | 规范清单摘要（文本） | [M0.01](M0.md#q01) | [M0.02](M0.md#q02) |
| `source.integrity` | 完整性（枚举） | [M0.01](M0.md#q01) | [M0.02](M0.md#q02) |
| `match.identity` | 同局判定（同一、不同、待核） | [M0.02](M0.md#q02) | [M3.01](M3.md#q01) [M7.01](M7.md#q01) |
| `match.source_set` | 合格来源（引用集） | [M0.02](M0.md#q02) | [M0.03](M0.md#q03) [M0.04](M0.md#q04) [M0.05](M0.md#q05) [M0.06](M0.md#q06) [M1.01](M1.md#q01) [M7.01](M7.md#q01) |
| `match.ruleset` | 规则修订（引用） | [M0.03](M0.md#q03) | [M1.06](M1.md#q06) [M1.08](M1.md#q08) [M2.06](M2.md#q06) [M4.01](M4.md#q01) [M7.01](M7.md#q01) [M7.05](M7.md#q05) |
| `match.build_state` | 识别状态（枚举） | [M0.03](M0.md#q03) | [M0.08](M0.md#q08) [M1.02](M1.md#q02) [M3.01](M3.md#q01) |
| `match.roster` | 参赛席（引用集） | [M0.04](M0.md#q04) | [M0.08](M0.md#q08) [M1.03](M1.md#q03) [M2.02](M2.md#q02) [M2.04](M2.md#q04) [M2.05](M2.md#q05) [M2.06](M2.md#q06) [M2.12](M2.md#q12) [M2.13](M2.md#q13) [M3.01](M3.md#q01) [M3.16](M3.md#q16) [M6.01](M6.md#q01) [M7.01](M7.md#q01) |
| `match.sides` | 席位归属（分时映射） | [M0.04](M0.md#q04) | [M3.01](M3.md#q01) [M3.11](M3.md#q11) [M3.20](M3.md#q20) [M3.21](M3.md#q21) [M3.28](M3.md#q28) [M3.32](M3.md#q32) [M4.01](M4.md#q01) [M5.01](M5.md#q01) [M6.01](M6.md#q01) [M6.04](M6.md#q04) [M6.07](M6.md#q07) [M7.01](M7.md#q01) [M7.04](M7.md#q04) |
| `map.frame` | 坐标基准（结构） | [M0.05](M0.md#q05) | [M1.04](M1.md#q04) [M2.08](M2.md#q08) [M3.01](M3.md#q01) [M3.12](M3.md#q12) |
| `map.valid_cells` | 可用格（集合） | [M0.05](M0.md#q05) | [M2.08](M2.md#q08) [M2.12](M2.md#q12) [M3.13](M3.md#q13) [M3.15](M3.md#q15) |
| `map.cell_gaps` | 地图缺格（集合） | [M0.05](M0.md#q05) | [M3.13](M3.md#q13) [M3.15](M3.md#q15) |
| `track.clock` | 时基变换（分段系数） | [M0.06](M0.md#q06) | [M0.07](M0.md#q07) [M0.09](M0.md#q09) [M1.01](M1.md#q01) [M1.06](M1.md#q06) [M2.01](M2.md#q01) |
| `track.error_ms` | 对齐误差（毫秒界） | [M0.06](M0.md#q06) | [M1.01](M1.md#q01) [M2.01](M2.md#q01) [M7.02](M7.md#q02) |
| `track.aligned` | 可联合时段（区间集） | [M0.06](M0.md#q06) | [M1.05](M1.md#q05) [M2.03](M2.md#q03) [M3.12](M3.md#q12) [M3.17](M3.md#q17) [M3.18](M3.md#q18) [M3.21](M3.md#q21) [M4.06](M4.md#q06) [M5.03](M5.md#q03) [M5.04](M5.md#q04) [M6.04](M6.md#q04) [M7.03](M7.md#q03) |
| `track.points` | 采样点（毫秒集） | [M0.07](M0.md#q07) | [M0.08](M0.md#q08) [M2.01](M2.md#q01) [M3.01](M3.md#q01) |
| `track.coverage` | 连续有效段（区间集） | [M0.07](M0.md#q07) | [M0.08](M0.md#q08) [M2.03](M2.md#q03) [M3.01](M3.md#q01) [M3.04](M3.md#q04) [M3.06](M3.md#q06) [M3.16](M3.md#q16) [M3.19](M3.md#q19) [M3.23](M3.md#q23) [M3.24](M3.md#q24) [M3.27](M3.md#q27) [M5.16](M5.md#q16) [M6.02](M6.md#q02) |
| `track.gaps` | 缺口（带原因区间集） | [M0.07](M0.md#q07) | [M1.09](M1.md#q09) [M2.03](M2.md#q03) [M3.01](M3.md#q01) [M3.19](M3.md#q19) [M3.22](M3.md#q22) [M4.05](M4.md#q05) [M4.08](M4.md#q08) [M6.01](M6.md#q01) [M6.02](M6.md#q02) [M6.07](M6.md#q07) |
| `track.precision` | 分辨率（单位及界） | [M0.07](M0.md#q07) | [M0.08](M0.md#q08) [M3.12](M3.md#q12) |
| `match.capability` | 计算能力（逐项枚举） | [M0.08](M0.md#q08) | — |
| `match.view` | 授权视角（键） | [M0.08](M0.md#q08) | [M2.01](M2.md#q01) [M2.12](M2.md#q12) [M2.14](M2.md#q14) [M5.01](M5.md#q01) [M6.04](M6.md#q04) |
| `match.start_ms` | 游戏起点（毫秒） | [M0.09](M0.md#q09) | [M6.01](M6.md#q01) [M7.03](M7.md#q03) [M7.08](M7.md#q08) |
| `track.observed_bounds` | 实际观测首尾（毫秒对） | [M0.09](M0.md#q09) | [M3.01](M3.md#q01) [M6.01](M6.md#q01) [M7.02](M7.md#q02) |

<a id="index-m1"></a>
## M1　事件

| 定义键 | 含义与单位或值型 | 生产位置 | 直接引用该键的分析问题 |
| --- | --- | --- | --- |
| `event.locator` | 原位置（引用） | [M1.01](M1.md#q01) | [M1.02](M1.md#q02) [M1.04](M1.md#q04) [M1.05](M1.md#q05) [M1.07](M1.md#q07) [M1.09](M1.md#q09) |
| `event.time_ms` | 事件时间（毫秒） | [M1.01](M1.md#q01) | [M1.03](M1.md#q03) [M1.05](M1.md#q05) [M1.07](M1.md#q07) [M1.08](M1.md#q08) [M2.10](M2.md#q10) [M3.01](M3.md#q01) [M3.09](M3.md#q09) [M3.11](M3.md#q11) [M3.16](M3.md#q16) [M3.20](M3.md#q20) [M3.23](M3.md#q23) [M3.27](M3.md#q27) [M4.02](M4.md#q02) [M4.03](M4.md#q03) [M4.04](M4.md#q04) [M7.04](M7.md#q04) |
| `event.time_error` | 时间界（毫秒界） | [M1.01](M1.md#q01) | [M1.05](M1.md#q05) [M3.18](M3.md#q18) [M4.02](M4.md#q02) [M4.03](M4.md#q03) [M4.06](M4.md#q06) [M5.02](M5.md#q02) [M5.11](M5.md#q11) |
| `event.kind` | 类别（枚举） | [M1.02](M1.md#q02) | [M1.04](M1.md#q04) [M1.09](M1.md#q09) [M3.01](M3.md#q01) [M3.16](M3.md#q16) [M4.01](M4.md#q01) |
| `event.stage` | 反馈阶段（枚举） | [M1.02](M1.md#q02) | [M1.07](M1.md#q07) [M1.08](M1.md#q08) [M2.09](M2.md#q09) [M2.10](M2.md#q10) [M2.11](M2.md#q11) [M3.09](M3.md#q09) [M3.11](M3.md#q11) [M3.23](M3.md#q23) [M3.27](M3.md#q27) [M4.01](M4.md#q01) [M4.03](M4.md#q03) [M4.04](M4.md#q04) [M4.07](M4.md#q07) [M4.09](M4.md#q09) |
| `event.raw` | 原码与标签（结构） | [M1.02](M1.md#q02) | [M1.03](M1.md#q03) [M1.08](M1.md#q08) [M2.11](M2.md#q11) [M3.11](M3.md#q11) [M3.20](M3.md#q20) [M4.01](M4.md#q01) [M4.07](M4.md#q07) |
| `event.actors` | 行动方（引用集） | [M1.03](M1.md#q03) | [M1.07](M1.md#q07) [M1.08](M1.md#q08) [M2.10](M2.md#q10) [M3.11](M3.md#q11) [M3.16](M3.md#q16) [M3.18](M3.md#q18) [M4.01](M4.md#q01) |
| `event.targets` | 目标方（引用集） | [M1.03](M1.md#q03) | [M1.07](M1.md#q07) [M1.08](M1.md#q08) [M2.10](M2.md#q10) [M3.11](M3.md#q11) [M4.01](M4.md#q01) |
| `event.unresolved` | 未决角色（候选集） | [M1.03](M1.md#q03) | [M3.16](M3.md#q16) |
| `event.position` | 有效位置（带角色格坐标） | [M1.04](M1.md#q04) | [M4.01](M4.md#q01) |
| `event.route` | 命令路径（格点序列） | [M1.04](M1.md#q04) | [M4.03](M4.md#q03) |
| `event.order` | 顺序（前、后、同刻、未定） | [M1.05](M1.md#q05) | [M3.17](M3.md#q17) [M3.19](M3.md#q19) [M4.02](M4.md#q02) [M4.03](M4.md#q03) [M4.04](M4.md#q04) [M4.06](M4.md#q06) [M4.09](M4.md#q09) [M5.02](M5.md#q02) [M7.08](M7.md#q08) |
| `event.order_basis` | 序依据（枚举） | [M1.05](M1.md#q05) | — |
| `event.life` | 生命周期端点（毫秒对或单点） | [M1.06](M1.md#q06) | [M2.02](M2.md#q02) [M4.04](M4.md#q04) |
| `event.transient` | 瞬态标志（布尔） | [M1.06](M1.md#q06) | [M2.02](M2.md#q02) |
| `event.occurrence` | 贡献身份（键） | [M1.07](M1.md#q07) | [M3.11](M3.md#q11) [M3.16](M3.md#q16) [M4.02](M4.md#q02) [M4.07](M4.md#q07) [M4.08](M4.md#q08) [M4.09](M4.md#q09) |
| `event.aliases` | 对应原行（引用集） | [M1.07](M1.md#q07) | — |
| `event.age_done` | 时代完成（时代及时刻） | [M1.08](M1.md#q08) | [M3.18](M3.md#q18) [M4.04](M4.md#q04) [M6.01](M6.md#q01) |
| `event.end_signal` | 终止候选（类型、时刻与证据） | [M1.08](M1.md#q08) | [M6.01](M6.md#q01) [M7.02](M7.md#q02) [M7.05](M7.md#q05) |
| `event.exit` | 离场信号（席位、类型与时刻） | [M1.08](M1.md#q08) | [M7.02](M7.md#q02) [M7.04](M7.md#q04) |
| `event.account` | 行数分账（各类条数） | [M1.09](M1.md#q09) | [M3.01](M3.md#q01) |
| `event.unknown` | 未解明细（引用集） | [M1.09](M1.md#q09) | [M3.16](M3.md#q16) [M3.22](M3.md#q22) [M4.08](M4.md#q08) |

<a id="index-m2"></a>
## M2　观测

| 定义键 | 含义与单位或值型 | 生产位置 | 直接引用该键的分析问题 |
| --- | --- | --- | --- |
| `obs.point` | 采样位置（轨、序、毫秒） | [M2.01](M2.md#q01) | [M2.02](M2.md#q02) [M2.03](M2.md#q03) [M2.04](M2.md#q04) [M2.05](M2.md#q05) [M2.06](M2.md#q06) [M2.07](M2.md#q07) [M2.08](M2.md#q08) [M2.09](M2.md#q09) [M2.10](M2.md#q10) [M2.11](M2.md#q11) [M2.12](M2.md#q12) [M2.13](M2.md#q13) [M2.14](M2.md#q14) [M2.15](M2.md#q15) [M3.02](M3.md#q02) [M3.03](M3.md#q03) [M3.05](M3.md#q05) [M3.07](M3.md#q07) [M3.10](M3.md#q10) [M3.12](M3.md#q12) [M3.15](M3.md#q15) [M3.18](M3.md#q18) [M3.21](M3.md#q21) [M3.22](M3.md#q22) [M3.27](M3.md#q27) [M3.31](M3.md#q31) [M4.03](M4.md#q03) [M5.01](M5.md#q01) [M5.04](M5.md#q04) [M5.08](M5.md#q08) [M5.09](M5.md#q09) [M5.10](M5.md#q10) [M5.11](M5.md#q11) [M6.01](M6.md#q01) [M7.02](M7.md#q02) [M7.03](M7.md#q03) |
| `obs.error_ms` | 观测误差（毫秒界） | [M2.01](M2.md#q01) | [M2.03](M2.md#q03) [M3.12](M3.md#q12) [M3.18](M3.md#q18) [M5.04](M5.md#q04) [M5.11](M5.md#q11) |
| `obj.generation` | 对象代次（引用） | [M2.02](M2.md#q02) | [M2.07](M2.md#q07) [M2.08](M2.md#q08) [M2.09](M2.md#q09) [M2.11](M2.md#q11) [M2.14](M2.md#q14) [M3.06](M3.md#q06) [M3.07](M3.md#q07) [M3.10](M3.md#q10) [M4.01](M4.md#q01) [M4.07](M4.md#q07) [M4.09](M4.md#q09) [M5.01](M5.md#q01) [M5.04](M5.md#q04) [M5.08](M5.md#q08) [M5.09](M5.md#q09) [M5.10](M5.md#q10) |
| `obj.owner` | 所有权（分时引用） | [M2.02](M2.md#q02) | [M2.03](M2.md#q03) [M2.07](M2.md#q07) [M2.09](M2.md#q09) [M2.10](M2.md#q10) [M2.15](M2.md#q15) [M3.04](M3.md#q04) [M3.06](M3.md#q06) [M3.10](M3.md#q10) [M3.11](M3.md#q11) [M3.24](M3.md#q24) [M3.32](M3.md#q32) [M4.01](M4.md#q01) [M4.02](M4.md#q02) [M4.05](M4.md#q05) [M4.07](M4.md#q07) [M5.01](M5.md#q01) [M5.10](M5.md#q10) |
| `obj.life` | 已证存活范围（时点与区间集） | [M2.02](M2.md#q02) | [M2.03](M2.md#q03) [M3.06](M3.md#q06) [M3.10](M3.md#q10) [M3.11](M3.md#q11) [M3.26](M3.md#q26) [M4.02](M4.md#q02) [M4.05](M4.md#q05) |
| `obs.valid` | 有效段（区间集） | [M2.03](M2.md#q03) | [M2.10](M2.md#q10) [M2.14](M2.md#q14) [M3.02](M3.md#q02) [M3.03](M3.md#q03) [M3.04](M3.md#q04) [M3.05](M3.md#q05) [M3.06](M3.md#q06) [M3.13](M3.md#q13) [M3.14](M3.md#q14) [M3.15](M3.md#q15) [M3.21](M3.md#q21) [M3.22](M3.md#q22) [M3.23](M3.md#q23) [M3.24](M3.md#q24) [M3.25](M3.md#q25) [M3.26](M3.md#q26) [M3.28](M3.md#q28) [M3.29](M3.md#q29) [M3.30](M3.md#q30) [M3.31](M3.md#q31) [M3.32](M3.md#q32) [M4.05](M4.md#q05) [M5.03](M5.md#q03) [M5.06](M5.md#q06) [M5.07](M5.md#q07) [M5.13](M5.md#q13) [M5.14](M5.md#q14) [M6.02](M6.md#q02) [M6.04](M6.md#q04) |
| `obs.holes` | 不可用段（带原因区间集） | [M2.03](M2.md#q03) | [M3.25](M3.md#q25) [M3.31](M3.md#q31) |
| `state.stock` | 在库量（资源单位向量） | [M2.04](M2.md#q04) | [M3.02](M3.md#q02) [M3.03](M3.md#q03) [M3.22](M3.md#q22) [M3.23](M3.md#q23) [M3.31](M3.md#q31) |
| `state.total_raw` | 累计列原数（带原码向量） | [M2.04](M2.md#q04) | — |
| `state.pop` | 总人口（人口单位） | [M2.05](M2.md#q05) | [M3.05](M3.md#q05) [M3.22](M3.md#q22) [M3.25](M3.md#q25) [M3.31](M3.md#q31) |
| `state.civil` | 军民分项人口（分项向量） | [M2.05](M2.md#q05) | [M3.05](M3.md#q05) [M3.10](M3.md#q10) |
| `state.cap_raw` | 上限原数（数值） | [M2.05](M2.md#q05) | — |
| `state.cap` | 生效上限（人口单位） | [M2.05](M2.md#q05) | [M3.05](M3.md#q05) [M3.25](M3.md#q25) |
| `state.block` | 受阻（原因与区间） | [M2.05](M2.md#q05) | [M3.05](M3.md#q05) [M3.25](M3.md#q25) [M3.26](M3.md#q26) |
| `state.age` | 当前时代（代码） | [M2.06](M2.md#q06) | [M3.18](M3.md#q18) [M6.01](M6.md#q01) |
| `state.research` | 研究读数（条目与次数、状态、进度） | [M2.06](M2.md#q06) | [M3.09](M3.md#q09) [M3.23](M3.md#q23) [M4.04](M4.md#q04) |
| `obj.kind` | 类型及部件角色（代码组） | [M2.07](M2.md#q07) | [M2.08](M2.md#q08) [M2.11](M2.md#q11) [M2.15](M2.md#q15) [M3.06](M3.md#q06) [M3.08](M3.md#q08) [M3.10](M3.md#q10) [M3.13](M3.md#q13) [M3.14](M3.md#q14) [M4.01](M4.md#q01) [M4.07](M4.md#q07) |
| `obj.condition` | 状态（生命、建成、容器与可用标记） | [M2.07](M2.md#q07) | [M2.15](M2.md#q15) [M3.06](M3.md#q06) [M3.10](M3.md#q10) [M3.26](M3.md#q26) [M3.28](M3.md#q28) [M4.03](M4.md#q03) [M4.04](M4.md#q04) |
| `obj.group` | 编组（编号） | [M2.07](M2.md#q07) | [M3.10](M3.md#q10) |
| `obj.xy` | 观测中心（格坐标） | [M2.08](M2.md#q08) | [M2.14](M2.md#q14) [M3.10](M3.md#q10) [M3.11](M3.md#q11) [M3.12](M3.md#q12) [M3.13](M3.md#q13) [M3.14](M3.md#q14) [M3.20](M3.md#q20) [M3.28](M3.md#q28) [M4.04](M4.md#q04) [M5.08](M5.md#q08) [M5.10](M5.md#q10) [M5.11](M5.md#q11) [M6.01](M6.md#q01) |
| `grid.passable` | 通行图（移动类型、时段及带权边） | [M2.08](M2.md#q08) | [M3.13](M3.md#q13) |
| `job.slot` | 任务锚（主体、槽、类型、目标及代号） | [M2.09](M2.md#q09) | [M2.10](M2.md#q10) [M3.27](M3.md#q27) [M4.01](M4.md#q01) [M4.02](M4.md#q02) [M4.07](M4.md#q07) [M4.08](M4.md#q08) [M5.01](M5.md#q01) [M5.04](M5.md#q04) |
| `job.queue` | 等待项（带数量列表） | [M2.09](M2.md#q09) | [M3.05](M3.md#q05) [M3.07](M3.md#q07) [M3.26](M3.md#q26) [M4.02](M4.md#q02) |
| `job.reading` | 进展（原单位与值） | [M2.09](M2.md#q09) | [M2.10](M2.md#q10) [M3.27](M3.md#q27) [M3.31](M3.md#q31) [M4.03](M4.md#q03) |
| `job.mode` | 执行状态（枚举） | [M2.09](M2.md#q09) | [M2.10](M2.md#q10) [M3.06](M3.md#q06) [M3.26](M3.md#q26) [M4.03](M4.md#q03) [M4.05](M4.md#q05) [M5.01](M5.md#q01) [M5.04](M5.md#q04) [M5.07](M5.md#q07) |
| `job.delta` | 进度增量（原单位） | [M2.10](M2.md#q10) | [M4.03](M4.md#q03) |
| `job.work` | 已证工作段（区间集） | [M2.10](M2.md#q10) | [M4.03](M4.md#q03) [M4.05](M4.md#q05) |
| `job.breaks` | 断开点（时刻及理由） | [M2.10](M2.md#q10) | [M3.27](M3.md#q27) [M4.02](M4.md#q02) [M4.04](M4.md#q04) |
| `state.cargo` | 携带量（分类数量） | [M2.11](M2.md#q11) | [M4.03](M4.md#q03) |
| `state.deposit` | 资源点余量（分类数量） | [M2.11](M2.md#q11) | [M3.14](M3.md#q14) [M3.24](M3.md#q24) [M4.03](M4.md#q03) |
| `state.ledger` | 已证分账（流水及覆盖） | [M2.11](M2.md#q11) | [M3.03](M3.md#q03) [M3.24](M3.md#q24) [M3.32](M3.md#q32) [M4.04](M4.md#q04) [M4.07](M4.md#q07) [M5.10](M5.md#q10) |
| `vision.mask` | 掩码（原码） | [M2.12](M2.md#q12) | — |
| `vision.cells` | 当前可见（格集） | [M2.12](M2.md#q12) | [M3.15](M3.md#q15) [M4.03](M4.md#q03) |
| `vision.seen` | 已探索（格集） | [M2.12](M2.md#q12) | [M3.15](M3.md#q15) |
| `vision.objects` | 可见对象（代次集） | [M2.12](M2.md#q12) | [M2.14](M2.md#q14) [M3.15](M3.md#q15) [M3.23](M3.md#q23) [M4.03](M4.md#q03) |
| `vision.receipts` | 实收（消息与时刻集） | [M2.12](M2.md#q12) | [M3.15](M3.md#q15) [M3.17](M3.md#q17) [M3.20](M3.md#q20) [M3.23](M3.md#q23) [M4.04](M4.md#q04) |
| `state.result_raw` | 结算相关读数（带时刻原码组） | [M2.13](M2.md#q13) | [M7.02](M7.md#q02) [M7.03](M7.md#q03) [M7.04](M7.md#q04) [M7.05](M7.md#q05) [M7.07](M7.md#q07) |
| `vision.memory_last` | 最后确认（代次、坐标和时刻） | [M2.14](M2.md#q14) | — |
| `vision.lost` | 失去观测（时点或界） | [M2.14](M2.md#q14) | — |
| `combat.range` | 有效作用范围（格距界） | [M2.15](M2.md#q15) | [M3.28](M3.md#q28) |
| `combat.targets` | 作用资格（条件集） | [M2.15](M2.md#q15) | [M3.28](M3.md#q28) |
| `combat.ready` | 冷却就绪（区间集） | [M2.15](M2.md#q15) | [M3.28](M3.md#q28) |

<a id="index-m3"></a>
## M3　指标

| 定义键 | 含义与单位或值型 | 生产位置 | 直接引用该键的分析问题 |
| --- | --- | --- | --- |
| `sample.points` | 有效点数（个） | [M3.01](M3.md#q01) | — |
| `sample.rows` | 源行量（行） | [M3.01](M3.md#q01) | — |
| `sample.valid_ms` | 有效时长（毫秒） | [M3.01](M3.md#q01) | — |
| `sample.coverage` | 有效占比（比例） | [M3.01](M3.md#q01) | [M6.03](M6.md#q03) [M7.08](M7.md#q08) |
| `sample.last_command_ms` | 最后指令（毫秒） | [M3.01](M3.md#q01) | — |
| `stock.at` | 指定时刻库存（资源量） | [M3.02](M3.md#q02) | [M6.03](M6.md#q03) [M7.08](M7.md#q08) |
| `stock.first` | 首读（资源量） | [M3.02](M3.md#q02) | [M6.03](M6.md#q03) |
| `stock.last` | 末读（资源量） | [M3.02](M3.md#q02) | [M6.03](M6.md#q03) |
| `stock.range` | 极值对（资源量） | [M3.02](M3.md#q02) | — |
| `stock.sample_mean` | 点均（资源量） | [M3.02](M3.md#q02) | — |
| `state.stock_mean` | 时均（资源量） | [M3.02](M3.md#q02) | [M3.21](M3.md#q21) [M6.03](M6.md#q03) |
| `stock.delta` | 余额差（资源量） | [M3.03](M3.md#q03) | — |
| `stock.flows` | 分账（分项资源量） | [M3.03](M3.md#q03) | — |
| `stock.delivery_rate` | 交付速率（资源量每分钟） | [M3.03](M3.md#q03) | — |
| `stock.residual` | 未平差额（资源量） | [M3.03](M3.md#q03) | — |
| `effort.worker_ms` | 有效投入（人毫秒） | [M3.04](M3.md#q04) | [M3.24](M3.md#q24) [M6.03](M6.md#q03) [M6.05](M6.md#q05) |
| `effort.common` | 共同覆盖（比例） | [M3.04](M3.md#q04) | — |
| `pop.at` | 指定时刻人口（分类人口） | [M3.05](M3.md#q05) | [M7.08](M7.md#q08) |
| `pop.last` | 人口末读（分类人口） | [M3.05](M3.md#q05) | [M6.03](M6.md#q03) |
| `pop.delta` | 人口变化（分类人口） | [M3.05](M3.md#q05) | — |
| `pop.free` | 余量（人口单位） | [M3.05](M3.md#q05) | [M3.23](M3.md#q23) |
| `pop.full_ms` | 满额时长（毫秒） | [M3.05](M3.md#q05) | [M3.25](M3.md#q25) |
| `pop.blocked_ms` | 阻塞时长（毫秒） | [M3.05](M3.md#q05) | [M3.25](M3.md#q25) |
| `prod.eligible_ms` | 可判产能时长（设施毫秒） | [M3.06](M3.md#q06) | — |
| `prod.busy_ms` | 有效忙时（设施毫秒） | [M3.06](M3.md#q06) | [M3.26](M3.md#q26) |
| `prod.utilization` | 利用率（比例） | [M3.06](M3.md#q06) | [M3.21](M3.md#q21) [M6.03](M6.md#q03) |
| `prod.completed` | 完成量（个） | [M3.07](M3.md#q07) | [M7.08](M7.md#q08) |
| `prod.waiting` | 排队量（个） | [M3.07](M3.md#q07) | — |
| `build.elapsed_ms` | 完工历时（毫秒） | [M3.08](M3.md#q08) | [M6.03](M6.md#q03) |
| `build.closed` | 已核结局（座） | [M3.08](M3.md#q08) | — |
| `build.cancel_rate` | 取消率（比例） | [M3.08](M3.md#q08) | — |
| `build.pending` | 未决数（座） | [M3.08](M3.md#q08) | — |
| `tech.wait_ms` | 开研等待（毫秒） | [M3.09](M3.md#q09) | — |
| `tech.elapsed_ms` | 研究历时（毫秒） | [M3.09](M3.md#q09) | — |
| `tech.effect_ms` | 生效延迟（毫秒） | [M3.09](M3.md#q09) | — |
| `tech.count` | 已完成（次） | [M3.09](M3.md#q09) | [M6.03](M6.md#q03) [M7.08](M7.md#q08) |
| `army.ready` | 可用兵力（个） | [M3.10](M3.md#q10) | [M3.21](M3.md#q21) [M6.03](M6.md#q03) |
| `army.states` | 分状态存量（个） | [M3.10](M3.md#q10) | — |
| `army.transfer` | 转入转出（个） | [M3.10](M3.md#q10) | — |
| `army.population` | 军事人口（人口单位） | [M3.10](M3.md#q10) | — |
| `fight.engaged` | 投入（个） | [M3.11](M3.md#q11) | — |
| `fight.damage` | 已证伤害（生命点） | [M3.11](M3.md#q11) | — |
| `fight.losses` | 确认损失（个） | [M3.11](M3.md#q11) | [M3.32](M3.md#q32) [M6.03](M6.md#q03) [M7.08](M7.md#q08) |
| `fight.unassigned` | 未归因死亡（个） | [M3.11](M3.md#q11) | — |
| `space.center_tiles` | 中心距（格） | [M3.12](M3.md#q12) | [M5.08](M5.md#q08) [M5.09](M5.md#q09) |
| `space.reachable` | 可达（布尔） | [M3.13](M3.md#q13) | [M3.14](M3.md#q14) [M3.28](M3.md#q28) [M3.29](M3.md#q29) [M6.03](M6.md#q03) |
| `space.path_tiles` | 最短路（格） | [M3.13](M3.md#q13) | — |
| `space.travel_bound` | 行程（毫秒界） | [M3.13](M3.md#q13) | [M3.14](M3.md#q14) [M3.23](M3.md#q23) [M3.28](M3.md#q28) [M3.29](M3.md#q29) |
| `resource.remaining` | 实测余量（资源量） | [M3.14](M3.md#q14) | — |
| `resource.gather_ms` | 采集时长（毫秒） | [M3.14](M3.md#q14) | [M6.03](M6.md#q03) |
| `resource.stops` | 已证中断（区间集） | [M3.14](M3.md#q14) | [M3.24](M3.md#q24) [M3.29](M3.md#q29) |
| `resource.options` | 可达备选（点位集） | [M3.14](M3.md#q14) | [M3.29](M3.md#q29) |
| `sight.first_ms` | 首次可见（毫秒） | [M3.15](M3.md#q15) | [M3.17](M3.md#q17) |
| `sight.last_ms` | 最近确认（毫秒） | [M3.15](M3.md#q15) | — |
| `sight.age_ms` | 信息年龄（毫秒） | [M3.15](M3.md#q15) | — |
| `sight.visible` | 可见占比（比例） | [M3.15](M3.md#q15) | [M6.03](M6.md#q03) |
| `sight.explored` | 已探索占比（比例） | [M3.15](M3.md#q15) | — |
| `input.commands` | 指令（条） | [M3.16](M3.md#q16) | [M7.08](M7.md#q08) |
| `input.rate` | 指令密度（条每分钟） | [M3.16](M3.md#q16) | [M6.03](M6.md#q03) |
| `input.unknown` | 未决（条） | [M3.16](M3.md#q16) | — |
| `input.order_lag_ms` | 获知到下令（毫秒） | [M3.17](M3.md#q17) | — |
| `input.start_lag_ms` | 获知到执行（毫秒） | [M3.17](M3.md#q17) | [M3.30](M3.md#q30) |
| `tempo.age_diff_ms` | 升代时差（毫秒） | [M3.18](M3.md#q18) | [M6.05](M6.md#q05) |
| `tempo.age_bound` | 升代时差界（毫秒界） | [M3.18](M3.md#q18) | [M6.05](M6.md#q05) |
| `tempo.spacing` | 动作间隔（毫秒序列） | [M3.19](M3.md#q19) | [M6.03](M6.md#q03) |
| `tempo.quantiles` | 间隔分位（毫秒对） | [M3.19](M3.md#q19) | — |
| `team.lags` | 支援各段用时（毫秒组） | [M3.20](M3.md#q20) | — |
| `team.joint_ms` | 共同作用（毫秒） | [M3.20](M3.md#q20) | [M6.03](M6.md#q03) |
| `team.arrivals` | 已到场支援（次） | [M3.20](M3.md#q20) | [M3.32](M3.md#q32) |
| `balance.stock` | 库存差（分类资源量） | [M3.21](M3.md#q21) | [M6.03](M6.md#q03) [M6.05](M6.md#q05) |
| `balance.capacity` | 利用率差（比例差） | [M3.21](M3.md#q21) | [M6.05](M6.md#q05) |
| `balance.force` | 到场兵力差（个） | [M3.21](M3.md#q21) | [M6.05](M6.md#q05) |
| `anomaly.changes` | 越界候选（时点和变化量） | [M3.22](M3.md#q22) | [M6.03](M6.md#q03) |
| `anomaly.codes` | 未解分布（码及条数） | [M3.22](M3.md#q22) | — |
| `opportunity.windows` | 可核机会（区间集） | [M3.23](M3.md#q23) | [M3.30](M3.md#q30) [M5.15](M5.md#q15) [M5.16](M5.md#q16) |
| `opportunity.response` | 响应状态（枚举） | [M3.23](M3.md#q23) | [M5.15](M5.md#q15) [M5.16](M5.md#q16) [M6.03](M6.md#q03) |
| `opportunity.rate` | 已响应占比（比例） | [M3.23](M3.md#q23) | — |
| `gather.workers` | 在采（人） | [M3.24](M3.md#q24) | — |
| `gather.moves` | 转入转出（人数对） | [M3.24](M3.md#q24) | — |
| `gather.mean` | 平均在采（人） | [M3.24](M3.md#q24) | — |
| `gather.yield` | 单位人时交付（资源量每人分钟） | [M3.24](M3.md#q24) | — |
| `gather.change` | 同窗变化（人数、人时、交付及停采证据） | [M3.24](M3.md#q24) | — |
| `pop.full_bound` | 触顶时长界（毫秒界） | [M3.25](M3.md#q25) | — |
| `pop.block_bound` | 阻塞时长界（毫秒界） | [M3.25](M3.md#q25) | — |
| `prod.idle_ms` | 空闲（毫秒） | [M3.26](M3.md#q26) | — |
| `prod.blocked_ms` | 受阻（毫秒） | [M3.26](M3.md#q26) | — |
| `prod.gap_ms` | 缺测（毫秒） | [M3.26](M3.md#q26) | — |
| `prod.work_ms` | 生产（毫秒） | [M3.26](M3.md#q26) | — |
| `prod.threshold_bound` | 进度首达（毫秒界） | [M3.27](M3.md#q27) | — |
| `prod.first_ms` | 首次产出（毫秒） | [M3.27](M3.md#q27) | — |
| `prod.first_seen` | 最早观测产出（产物和毫秒） | [M3.27](M3.md#q27) | — |
| `space.threat` | 有效威胁（区域与时段集） | [M3.28](M3.md#q28) | [M3.29](M3.md#q29) |
| `zone.control` | 实控（区间集） | [M3.29](M3.md#q29) | [M6.03](M6.md#q03) |
| `zone.held_ms` | 实控时长（毫秒） | [M3.29](M3.md#q29) | [M6.03](M6.md#q03) [M6.05](M6.md#q05) |
| `zone.breaks` | 已证空档（区间集） | [M3.29](M3.md#q29) | — |
| `zone.unknown` | 未知（区间集） | [M3.29](M3.md#q29) | — |
| `load.peak` | 峰值并发（任务数） | [M3.30](M3.md#q30) | [M6.03](M6.md#q03) |
| `load.opportunities` | 独立机会（次） | [M3.30](M3.md#q30) | [M6.03](M6.md#q03) |
| `load.return_ms` | 重返用时（毫秒） | [M3.30](M3.md#q30) | — |
| `sample.retained` | 必保与选取点（引用集） | [M3.31](M3.md#q31) | — |
| `sample.error` | 展示最大偏差（原单位） | [M3.31](M3.md#q31) | — |
| `sample.saved` | 减少点数（个） | [M3.31](M3.md#q31) | — |
| `team.committed` | 去重参与（代次集） | [M3.32](M3.md#q32) | — |
| `team.effects` | 分线实绩（带单位量组） | [M3.32](M3.md#q32) | — |
| `team.net` | 同口径净量（带单位差） | [M3.32](M3.md#q32) | — |
| `team.recovery` | 恢复用时（毫秒界） | [M3.32](M3.md#q32) | — |

<a id="index-m4"></a>
## M4　行为

| 定义键 | 含义与单位或值型 | 生产位置 | 直接引用该键的分析问题 |
| --- | --- | --- | --- |
| `action.kind` | 动作码（键） | [M4.01](M4.md#q01) | [M3.04](M3.md#q04) [M3.06](M3.md#q06) [M3.07](M3.md#q07) [M3.08](M3.md#q08) [M3.09](M3.md#q09) [M3.11](M3.md#q11) [M3.14](M3.md#q14) [M3.19](M3.md#q19) [M3.23](M3.md#q23) [M3.24](M3.md#q24) [M3.30](M3.md#q30) [M4.02](M4.md#q02) [M4.04](M4.md#q04) [M4.07](M4.md#q07) [M4.09](M4.md#q09) [M5.01](M5.md#q01) [M5.12](M5.md#q12) |
| `action.tags` | 分类（集合） | [M4.01](M4.md#q01) | — |
| `action.actor` | 执行者（引用） | [M4.01](M4.md#q01) | [M3.04](M3.md#q04) [M3.06](M3.md#q06) [M3.11](M3.md#q11) [M3.19](M3.md#q19) [M3.24](M3.md#q24) [M3.26](M3.md#q26) [M3.30](M3.md#q30) [M3.32](M3.md#q32) [M4.02](M4.md#q02) [M4.07](M4.md#q07) [M4.09](M4.md#q09) [M5.01](M5.md#q01) [M5.03](M5.md#q03) [M5.13](M5.md#q13) [M5.14](M5.md#q14) |
| `action.target` | 目标（引用与位置） | [M4.01](M4.md#q01) | [M3.08](M3.md#q08) [M3.11](M3.md#q11) [M3.14](M3.md#q14) [M3.24](M3.md#q24) [M3.29](M3.md#q29) [M3.30](M3.md#q30) [M3.32](M3.md#q32) [M4.02](M4.md#q02) [M4.04](M4.md#q04) [M4.07](M4.md#q07) [M4.09](M4.md#q09) [M5.01](M5.md#q01) [M5.11](M5.md#q11) [M5.12](M5.md#q12) |
| `action.id` | 任务身份（键） | [M4.02](M4.md#q02) | [M3.04](M3.md#q04) [M3.19](M3.md#q19) [M3.20](M3.md#q20) [M3.29](M3.md#q29) [M3.30](M3.md#q30) [M3.32](M3.md#q32) [M4.03](M4.md#q03) [M4.04](M4.md#q04) [M4.05](M4.md#q05) [M4.07](M4.md#q07) [M4.08](M4.md#q08) [M4.09](M4.md#q09) [M5.01](M5.md#q01) [M5.05](M5.md#q05) [M6.07](M6.md#q07) |
| `action.links` | 绑定证据（引用集） | [M4.02](M4.md#q02) | [M3.09](M3.md#q09) [M3.17](M3.md#q17) [M3.20](M3.md#q20) [M3.23](M3.md#q23) [M3.27](M3.md#q27) [M4.03](M4.md#q03) [M4.04](M4.md#q04) [M4.05](M4.md#q05) [M4.07](M4.md#q07) [M5.15](M5.md#q15) |
| `action.ambiguous` | 未决对应（候选集） | [M4.02](M4.md#q02) | [M4.08](M4.md#q08) |
| `action.order_ms` | 下令（毫秒） | [M4.03](M4.md#q03) | [M3.09](M3.md#q09) [M3.17](M3.md#q17) [M3.23](M3.md#q23) [M4.06](M4.md#q06) [M4.09](M4.md#q09) |
| `action.accept_ms` | 接受（毫秒） | [M4.03](M4.md#q03) | [M4.06](M4.md#q06) |
| `action.start_ms` | 开始（毫秒） | [M4.03](M4.md#q03) | [M3.08](M3.md#q08) [M3.09](M3.md#q09) [M3.17](M3.md#q17) [M3.19](M3.md#q19) [M3.20](M3.md#q20) [M4.04](M4.md#q04) [M4.05](M4.md#q05) [M4.06](M4.md#q06) [M4.09](M4.md#q09) [M5.02](M5.md#q02) [M5.05](M5.md#q05) [M5.15](M5.md#q15) [M6.01](M6.md#q01) |
| `action.start_bound` | 开始界（毫秒界） | [M4.03](M4.md#q03) | [M4.06](M4.md#q06) |
| `action.outcome` | 结果（枚举） | [M4.04](M4.md#q04) | [M3.07](M3.md#q07) [M3.08](M3.md#q08) [M3.09](M3.md#q09) [M3.20](M3.md#q20) [M3.27](M3.md#q27) [M3.32](M3.md#q32) [M4.07](M4.md#q07) [M4.08](M4.md#q08) [M4.09](M4.md#q09) [M5.01](M5.md#q01) [M5.11](M5.md#q11) [M5.12](M5.md#q12) |
| `action.end_ms` | 终止（毫秒） | [M4.04](M4.md#q04) | [M3.07](M3.md#q07) [M3.08](M3.md#q08) [M3.09](M3.md#q09) [M3.27](M3.md#q27) [M4.05](M4.md#q05) [M5.02](M5.md#q02) [M5.11](M5.md#q11) [M6.01](M6.md#q01) |
| `action.reason` | 依据（原因码） | [M4.04](M4.md#q04) | — |
| `action.previous` | 转移前任务（引用） | [M4.04](M4.md#q04) | [M3.24](M3.md#q24) [M3.30](M3.md#q30) [M3.32](M3.md#q32) [M4.09](M4.md#q09) [M5.02](M5.md#q02) [M5.10](M5.md#q10) |
| `action.active` | 有效执行（区间集） | [M4.05](M4.md#q05) | [M3.04](M3.md#q04) [M3.06](M3.md#q06) [M3.11](M3.md#q11) [M3.14](M3.md#q14) [M3.20](M3.md#q20) [M3.23](M3.md#q23) [M3.24](M3.md#q24) [M3.26](M3.md#q26) [M3.29](M3.md#q29) [M3.30](M3.md#q30) [M3.32](M3.md#q32) [M4.09](M4.md#q09) [M5.01](M5.md#q01) [M5.03](M5.md#q03) [M5.06](M5.md#q06) [M5.07](M5.md#q07) [M5.12](M5.md#q12) [M5.13](M5.md#q13) [M5.14](M5.md#q14) [M6.07](M6.md#q07) |
| `action.pauses` | 已证暂停（区间集） | [M4.05](M4.md#q05) | [M5.07](M5.md#q07) |
| `action.unseen` | 未决时段（区间集） | [M4.05](M4.md#q05) | [M3.04](M3.md#q04) [M3.06](M3.md#q06) [M3.14](M3.md#q14) [M3.26](M3.md#q26) [M5.03](M5.md#q03) [M5.06](M5.md#q06) [M5.07](M5.md#q07) [M5.13](M5.md#q13) [M5.14](M5.md#q14) |
| `action.ack_ms` | 接受延迟（毫秒） | [M4.06](M4.md#q06) | — |
| `action.delay_ms` | 执行延迟（毫秒） | [M4.06](M4.md#q06) | — |
| `action.delay_bound` | 延迟界（毫秒界） | [M4.06](M4.md#q06) | — |
| `action.root` | 主任务（键） | [M4.07](M4.md#q07) | [M3.07](M3.md#q07) [M3.08](M3.md#q08) [M5.01](M5.md#q01) [M5.05](M5.md#q05) |
| `action.products` | 已证产出（引用及量） | [M4.07](M4.md#q07) | [M3.07](M3.md#q07) [M3.27](M3.md#q27) [M3.32](M3.md#q32) |
| `action.participants` | 参与关系（角色与任务引用） | [M4.07](M4.md#q07) | [M3.04](M3.md#q04) |
| `action.account` | 角色分账（各类计数） | [M4.08](M4.md#q08) | [M5.16](M5.md#q16) |
| `action.pending` | 待核项（原因与引用集） | [M4.08](M4.md#q08) | [M5.17](M5.md#q17) [M6.07](M6.md#q07) |
| `action.switch` | 改令结果（重复、已切换、未决） | [M4.09](M4.md#q09) | [M3.24](M3.md#q24) |
| `action.switch_ms` | 生效时刻（毫秒） | [M4.09](M4.md#q09) | [M3.30](M3.md#q30) |

<a id="index-m5"></a>
## M5　模式

| 定义键 | 含义与单位或值型 | 生产位置 | 直接引用该键的分析问题 |
| --- | --- | --- | --- |
| `pattern.pool` | 候选成员（角色引用组） | [M5.01](M5.md#q01) | [M5.02](M5.md#q02) [M5.03](M5.md#q03) [M5.04](M5.md#q04) [M5.05](M5.md#q05) [M5.06](M5.md#q06) [M5.07](M5.md#q07) [M5.08](M5.md#q08) [M5.09](M5.md#q09) [M5.10](M5.md#q10) [M5.11](M5.md#q11) [M5.12](M5.md#q12) [M5.13](M5.md#q13) [M5.14](M5.md#q14) [M5.15](M5.md#q15) [M5.16](M5.md#q16) [M5.17](M5.md#q17) |
| `pattern.scope` | 扫描域（分组和时窗） | [M5.01](M5.md#q01) | [M5.05](M5.md#q05) [M5.17](M5.md#q17) |
| `pattern.order` | 先后关系（有向边） | [M5.02](M5.md#q02) | [M5.12](M5.md#q12) [M5.17](M5.md#q17) |
| `pattern.lag_ms` | 间隔（毫秒） | [M5.02](M5.md#q02) | — |
| `pattern.parallel` | 并行（区间集） | [M5.03](M5.md#q03) | [M5.17](M5.md#q17) |
| `pattern.overlap_ms` | 重叠时长（毫秒） | [M5.03](M5.md#q03) | — |
| `pattern.overlap_lower` | 已证下界（毫秒） | [M5.03](M5.md#q03) | — |
| `pattern.coobserved` | 同刻共现（布尔） | [M5.04](M5.md#q04) | [M5.17](M5.md#q17) |
| `pattern.repeat_count` | 重复次数（次） | [M5.05](M5.md#q05) | [M5.17](M5.md#q17) |
| `pattern.longest_ms` | 最长已证连续（毫秒） | [M5.06](M5.md#q06) | [M5.17](M5.md#q17) |
| `pattern.idle_ms` | 已证间歇（毫秒序列） | [M5.07](M5.md#q07) | [M5.17](M5.md#q17) |
| `pattern.compact_delta` | 收拢距离（格） | [M5.08](M5.md#q08) | [M5.17](M5.md#q17) |
| `pattern.extent` | 占区前后（平方格对） | [M5.08](M5.md#q08) | — |
| `pattern.spread_delta` | 外扩距离（格） | [M5.09](M5.md#q09) | [M5.17](M5.md#q17) |
| `pattern.transfer` | 转移（来源、去向与时间界） | [M5.10](M5.md#q10) | [M5.17](M5.md#q17) |
| `pattern.skew_ms` | 抵达离差（毫秒） | [M5.11](M5.md#q11) | [M5.17](M5.md#q17) |
| `pattern.offsets` | 目标时差（毫秒组） | [M5.11](M5.md#q11) | — |
| `pattern.substitution` | 替代关系（前后引用） | [M5.12](M5.md#q12) | [M5.17](M5.md#q17) |
| `pattern.gain` | 投入增量（主体毫秒每毫秒） | [M5.13](M5.md#q13) | [M5.17](M5.md#q17) |
| `pattern.decay` | 投入减量（主体毫秒每毫秒） | [M5.14](M5.md#q14) | [M5.17](M5.md#q17) |
| `pattern.conditional` | 触发响应（成员对与时间界） | [M5.15](M5.md#q15) | [M5.17](M5.md#q17) |
| `pattern.absent` | 已证未出现（布尔） | [M5.16](M5.md#q16) | [M5.17](M5.md#q17) |
| `pattern.search` | 负查询（范围及依赖） | [M5.16](M5.md#q16) | — |
| `pattern.hits` | 唯一命中（引用集） | [M5.17](M5.md#q17) | [M6.01](M6.md#q01) [M6.03](M6.md#q03) [M6.07](M6.md#q07) |
| `pattern.residual` | 残余（成员与原因集） | [M5.17](M5.md#q17) | [M6.07](M6.md#q07) |
| `pattern.unscanned` | 未扫范围（分片集） | [M5.17](M5.md#q17) | — |

<a id="index-m6"></a>
## M6　阶段

| 定义键 | 含义与单位或值型 | 生产位置 | 直接引用该键的分析问题 |
| --- | --- | --- | --- |
| `phase.anchors` | 锚点（引用与毫秒） | [M6.01](M6.md#q01) | [M6.02](M6.md#q02) [M6.07](M6.md#q07) |
| `phase.uncertain` | 待定位边界（毫秒界集） | [M6.01](M6.md#q01) | [M6.02](M6.md#q02) |
| `phase.spans` | 可证分段（区间集） | [M6.02](M6.md#q02) | [M6.03](M6.md#q03) [M6.04](M6.md#q04) [M6.05](M6.md#q05) |
| `phase.labels` | 阶段（标签组） | [M6.02](M6.md#q02) | — |
| `phase.gaps` | 空白（区间及原因） | [M6.02](M6.md#q02) | [M6.04](M6.md#q04) [M6.06](M6.md#q06) |
| `phase.measures` | 分段指标（24 引用集） | [M6.03](M6.md#q03) | [M6.05](M6.md#q05) [M6.06](M6.md#q06) |
| `phase.changes` | 段内变化（带单位向量） | [M6.03](M6.md#q03) | — |
| `phase.structures` | 结构分布（分类次数） | [M6.03](M6.md#q03) | [M6.07](M6.md#q07) |
| `phase.common` | 共同有效窗（分指标区间集） | [M6.04](M6.md#q04) | [M6.05](M6.md#q05) [M6.06](M6.md#q06) |
| `phase.excluded` | 不可比（原因集） | [M6.04](M6.md#q04) | [M6.07](M6.md#q07) |
| `phase.diff` | 共同窗差（带单位及界） | [M6.05](M6.md#q05) | [M6.06](M6.md#q06) |
| `phase.direction` | 领先方向（枚举） | [M6.05](M6.md#q05) | [M6.06](M6.md#q06) |
| `phase.change_bound` | 变点范围（毫秒界） | [M6.06](M6.md#q06) | [M6.07](M6.md#q07) |
| `phase.confirmed_ms` | 确认时刻（毫秒） | [M6.06](M6.md#q06) | [M6.07](M6.md#q07) |
| `phase.candidates` | 未确认变化（原因与时段） | [M6.06](M6.md#q06) | — |
| `phase.context` | 同期事实（引用集） | [M6.07](M6.md#q07) | — |
| `phase.interference` | 干扰项（类型与证据） | [M6.07](M6.md#q07) | — |
| `phase.line_lag` | 跨线变点差（毫秒界） | [M6.07](M6.md#q07) | — |

<a id="index-m7"></a>
## M7　终局

| 定义键 | 含义与单位或值型 | 生产位置 | 直接引用该键的分析问题 |
| --- | --- | --- | --- |
| `outcome.parties` | 参赛及胜负主体（引用组） | [M7.01](M7.md#q01) | [M7.02](M7.md#q02) [M7.04](M7.md#q04) [M7.05](M7.md#q05) [M7.06](M7.md#q06) [M7.07](M7.md#q07) |
| `outcome.channels` | 适用通道（集合） | [M7.01](M7.md#q01) | [M7.05](M7.md#q05) [M7.06](M7.md#q06) |
| `outcome.end_ms` | 已核终止（毫秒） | [M7.02](M7.md#q02) | [M7.03](M7.md#q03) [M7.08](M7.md#q08) [M7.09](M7.md#q09) |
| `outcome.last_seen` | 末次观察（各轨毫秒） | [M7.02](M7.md#q02) | [M7.03](M7.md#q03) |
| `outcome.end_candidates` | 终止证据（候选组） | [M7.02](M7.md#q02) | [M7.05](M7.md#q05) |
| `outcome.duration_ms` | 游戏时长（毫秒） | [M7.03](M7.md#q03) | [M7.09](M7.md#q09) |
| `outcome.duration_lower` | 有据时长下界（毫秒） | [M7.03](M7.md#q03) | — |
| `outcome.seats` | 席位结局（原因、时刻与引用） | [M7.04](M7.md#q04) | [M7.05](M7.md#q05) [M7.09](M7.md#q09) |
| `outcome.game` | 局内结果（逐方枚举） | [M7.05](M7.md#q05) | [M7.07](M7.md#q07) [M7.09](M7.md#q09) |
| `outcome.game_cause` | 局内结束条件（分项代码） | [M7.05](M7.md#q05) | [M7.09](M7.md#q09) |
| `outcome.ruling` | 赛事结果（逐方枚举） | [M7.06](M7.md#q06) | [M7.07](M7.md#q07) [M7.09](M7.md#q09) |
| `outcome.decisions` | 有效裁定（引用与修订） | [M7.06](M7.md#q06) | [M7.07](M7.md#q07) [M7.09](M7.md#q09) |
| `outcome.ruling_cause` | 裁定依据（分项代码） | [M7.06](M7.md#q06) | [M7.09](M7.md#q09) |
| `outcome.ranks` | 名次及并列组（逐通道序数） | [M7.07](M7.md#q07) | [M7.09](M7.md#q09) |
| `outcome.conflicts` | 冲突项（字段和证据组） | [M7.07](M7.md#q07) | [M7.09](M7.md#q09) |
| `outcome.final` | 终局指标（24 引用组） | [M7.08](M7.md#q08) | [M7.09](M7.md#q09) |
| `outcome.final_gaps` | 终值缺项（原因及最近证据） | [M7.08](M7.md#q08) | [M7.09](M7.md#q09) |
| `outcome.status` | 核验状态（按通道和字段） | [M7.09](M7.md#q09) | — |
| `outcome.reveal` | 获准揭晓（用途与时间界） | [M7.09](M7.md#q09) | — |
| `outcome.supersedes` | 替代项（旧修订引用） | [M7.09](M7.md#q09) | — |
