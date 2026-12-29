# 从一局输入到八层结果

[总图](README.md) · [特征反查](features.md) · [P0 交付边界](../../capabilities/mvp-0.1.md) · [复审记录](../../../specs/003-design-pyramids/match-review.md)

## A　以同一组输入逐层复算

以下沿用 [D04 双设施区间](../pyramids/D04-dependencies.md)，补充的时钟、参赛方、里程碑、库存和终止信息均为合成输入。只演示数据依赖，不能计作真实录像的发现。A、B 两方，A 有独立设施 R1、R2。时间以秒展示，计算用游戏毫秒。

| 步序 | 本例输入和处理 | 可逐项核对的结果 |
| --- | --- | --- |
| [M0](M0.md) | 原点 0，已校时，局内双方、设施和观察者已核。覆盖 [0,20) 并单独有 20 秒终止点 | 20000 ms 可判，设施分母候选各 20000 ms |
| [M1](M1.md) | 事件按原序提供两设施启停反馈。A 在 12 秒完成升代，B 在 15 秒完成。规则承认 20 秒时终止并给出双方结果 | 指令与反馈分开。时代锚 12000、15000 ms。终止与赢家分区 |
| [M2](M2.md) | 两设施同代、全窗可生产，有已核持续工作记录。A 木材在 [0,10) 为 100、[10,20) 为 40，终止点独立读到 35 | 两段保持证据和一个单点。35 不加入前 20 秒积分 |
| [M3 基础](M3.md#q02) | 木材积分除有效时长，按甲减乙比较升代 | (100×10000＋40×10000)÷20000=70 木。时代差 −3000 ms |
| [M4](M4.md#q05) | R1 的有效段 [0,6)、[8,14)，R2 为 [4,10)、[13,17) | 各自 12000、10000 ms，按设施和工作段回查反馈 |
| [M3 后置](M3.md#q06) | 按设施可生产时长与工作时长分别求和 | 总工作 22000 设施毫秒，利用率 22000/40000=55% |
| [M5](M5.md#q03) | 双指针求交并去重 | [4,6)、[8,10)、[13,14) 共 5000 ms。至少一座工作 17000 ms。指定 [5,11) 窗并行 3000 ms |
| [M6](M6.md) | 将双方独立升代锚合并，在各窗复算工作量 | [0,12)、[12,15)、[15,20) 内分别为 16、4、2 设施秒，总计 22。只说明短窗内产能变化 |
| [M7](M7.md) | 规则明确 A 胜、B 负。核终局点与已核起点 | 20000 ms，A 终值 35 木，引用 M3 的 stock.at。胜负不能从 55% 或升代先后推出 |

**同局删证复核**

1. 去掉 R2 的连续工作证明及启停反馈，只留第 5 秒同点任务读数。M4 保留观测，M5 可确认共现，不能确认 5000 ms。M3、M6 不能继续用 40000 设施毫秒为已判分母。库存与升代差不受影响。
2. 去掉终止信号、结果和终止点读数，保留至 20 秒的已证区间。M6 末段标截尾，M7 逐方未知，不把 40 木写成终值。若只删去点读数，仍可签出赛果和时长。
3. 换成 11 秒前的玩家视角。先裁授权，不能读取 12 秒和 15 秒完成事件、20 秒终值或赢家。若该视角没有 R2 证据，连共现也不证实。赛后全图数据不得补入事前缓存。
4. 保留原局内结果，追加有权赛事改判。仅赛事通道和实际引用该项的赛后结果失效，M0–M6 的事实仍可复用。

## B　可执行条件和交接边界

| 条件 | 可交给下一层的值 | 仍须单列的缺口 |
| --- | --- | --- |
| 只有获准的原生 SAGE 表 | 表、字段、时点与原码，已核口径下的事实及观测量 | 不保证每场有可判结果、完整队列或持续区间 |
| 构建、单位、枚举和时基可核 | 相应语义、角色、时间界和可比较窗口 | 未识别条目与局部轨道冲突 |
| 有完整任务、账簿、通行或通信证据 | 各自适用的有效人时、收支、可达性、控制、可知及负查询 | 未具备的输入分支保持缺证或不支持，不由大模型填值 |
| 有独立终止和有效裁定 | 分通道逐方结算及有据终值 | 权限、未决争议与口径限制 |

[旧样本研究](../../../research/sage/schema/README.md)和[旧分析口径](../match.md)只作来源语义及历史差异依据。原生表的存在不保证某一局某字段完整。每类规则包都要声明构建范围、参数、值域、精度、有效期和来源。未锁定的门槛只使用正文的条件算法，不把算例数值作为默认配置。

**运行与报告接口**　D7 提交以清单、口径和任务范围定位。S2 锁定复核样本与实际命中，S4 单列材料大小、包体、峰值内存和失败数，S6 以冻结批次和完成分片恢复。半写结果不替换原完整修订。G3、G7 校验特征身份、输入修订、视角、单位与依赖。V1、V6 取原坐标和同刻读数，切视角不复用旧结果。这里仅约定交接，未运行任何工程批次。

**步骤 3–4**　战术层只读 [D09](../pyramids/D09-tactics.md) 中允许的投影。L0、L1、L2 分别引用 22、25、26，L6 引 27，M7 只进入揭晓后对照。T1 的模式生成与运行要分清，日常比赛运行只用已有规则。报告 S8、S9 从同一 21 修订读清单、八层摘要、明细定位、贡献和缺口。每层统计记录数、有效数、冲突或缺证数与未运行范围。目录按层跳转，明细按主体和时间稳定翻页，空层写明原因，尾页可返回原行。原始明细与已分析结果独立保存。P0 文档可离线阅读，P0.1 网站复用索引。排版变化不触发计算。

## C　功能与技术反查

逐条取自[范围表](../../capabilities/entity-map.csv)。先核 P0 首次步骤 1–2 的 82 个功能点和 104 个技术点，再列出首次步骤 3 的 8 个 D4 与 M 系列技术点。后者是下游要用到的事实接口。其他战术、交付与网站义务仍按原树。表中链接只代表设计关联，不能据此判定功能已实现。

**读法**　前两列链接到原树编号，最后一列链接到本版分析问题。技术号与层号是两种编号，例如技术 M8.03 对应分析 M7.08。横线表示该组只索引一侧，可沿原映射查看对应末项。

| 产品功能 | 技术能力 | 分析问题 |
| --- | --- | --- |
| [F01.02 识别状态导出](../../capabilities/mapping.md#f01-02) | [I3.01 核定表集来源](../../capabilities/mapping.md#i3-01) · [I3.03 标注缺列缺值](../../capabilities/mapping.md#i3-03) · [D7.01 归一实局清单](../../capabilities/mapping.md#d7-01) | [M0.01](M0.md#q01) [M0.02](M0.md#q02) [M0.03](M0.md#q03) [M0.07](M0.md#q07) |
| [F01.04 重开已导入的对局](../../capabilities/mapping.md#f01-04) | [I1.02 登记唯一版本](../../capabilities/mapping.md#i1-02) · [D7.02 重开持久化清单](../../capabilities/mapping.md#d7-02) | [M0.01](M0.md#q01) [M0.02](M0.md#q02) [M0.08](M0.md#q08) |
| [F01.05 提交单局分析](../../capabilities/mapping.md#f01-05) | [D7.03 编排单局分析](../../capabilities/mapping.md#d7-03) · [D7.04 保存双塔分析修订](../../capabilities/mapping.md#d7-04) | [M0.02](M0.md#q02) [M0.08](M0.md#q08) [M1.09](M1.md#q09) [M5.17](M5.md#q17) [M7.09](M7.md#q09) |
| [F02.02 查轨道覆盖](../../capabilities/mapping.md#f02-02) | [I4.03 界定轨道能力](../../capabilities/mapping.md#i4-03) | [M0.06](M0.md#q06) [M0.07](M0.md#q07) [M0.08](M0.md#q08) |
| [F06.01.a 清点每份材料](../../capabilities/mapping.md#f06-01-a) | [I1.01 计算材料指纹](../../capabilities/mapping.md#i1-01) · [I1.03 隔离同局来源](../../capabilities/mapping.md#i1-03) | [M0.01](M0.md#q01) [M0.02](M0.md#q02) |
| [F09.01.a 查轨内次序](../../capabilities/mapping.md#f09-01-a) | [I3.02 保存物理行序](../../capabilities/mapping.md#i3-02) · [D1.02 保留事件偏序](../../capabilities/mapping.md#d1-02) | [M1.01](M1.md#q01) [M1.05](M1.md#q05) |
| [F09.01.b 对齐多轨时刻](../../capabilities/mapping.md#f09-01-b) | [I5.02 配对校时锚点](../../capabilities/mapping.md#i5-02) · [I5.03 检测中途漂移](../../capabilities/mapping.md#i5-03) | [M0.06](M0.md#q06) [M1.05](M1.md#q05) |
| [F09.02.a 追到升级事件](../../capabilities/mapping.md#f09-02-a) | [M3.01 确定逐席时代界限](../../capabilities/mapping.md#m3-01) | [M1.08](M1.md#q08) [M2.06](M2.md#q06) [M3.18](M3.md#q18) |
| [F09.02.b 识别各方阶段](../../capabilities/mapping.md#f09-02-b) · [F16.01.a 整理各方阶段](../../capabilities/mapping.md#f16-01-a) | [M3.03.a 核全阶段覆盖](../../capabilities/mapping.md#m3-03-a) · [M3.03.b 合并团队局势](../../capabilities/mapping.md#m3-03-b) | [M6.01](M6.md#q01) [M6.02](M6.md#q02) [M6.07](M6.md#q07) |
| [F09.03.a 查看双方读数](../../capabilities/mapping.md#f09-03-a) | [V6.01.a 联动多轨读数](../../capabilities/mapping.md#v6-01-a) · [V6.01.b 清理旧视角结果](../../capabilities/mapping.md#v6-01-b) | [M0.08](M0.md#q08) [M2.01](M2.md#q01) [M2.03](M2.md#q03) [M6.04](M6.md#q04) |
| [F09.03.b 比较有效时长](../../capabilities/mapping.md#f09-03-b) | — | [M2.03](M2.md#q03) [M3.01](M3.md#q01) [M6.04](M6.md#q04) |
| [F09.03.c 概览各线态势](../../capabilities/mapping.md#f09-03-c) | [M3.02.b 比较同窗局势](../../capabilities/mapping.md#m3-02-b) | [M3.21](M3.md#q21) [M6.03](M6.md#q03) [M6.05](M6.md#q05) |
| [F09.04.a 量出投入空档](../../capabilities/mapping.md#f09-04-a) | — | [M3.26](M3.md#q26) [M5.07](M5.md#q07) |
| [F09.04.b 查实阶段转折](../../capabilities/mapping.md#f09-04-b) · [F16.02.a 找到转折窗口](../../capabilities/mapping.md#f16-02-a) | [M3.02.a 检测分线转折](../../capabilities/mapping.md#m3-02-a) | [M6.05](M6.md#q05) [M6.06](M6.md#q06) [M6.07](M6.md#q07) |
| [F10.01.a 选定采集口径](../../capabilities/mapping.md#f10-01-a) | [M1.01.j 选定采集来源](../../capabilities/mapping.md#m1-01-j) | [M0.07](M0.md#q07) [M2.04](M2.md#q04) [M2.11](M2.md#q11) |
| [F10.01.b 查库存净变](../../capabilities/mapping.md#f10-01-b) · [F10.01.c 查实际交付](../../capabilities/mapping.md#f10-01-c) · [F10.01.d 区分资源来源](../../capabilities/mapping.md#f10-01-d) · [F10.01.e 对账库存](../../capabilities/mapping.md#f10-01-e) · [F10.01.j 算每分钟交付量](../../capabilities/mapping.md#f10-01-j) | [M1.01.a 计算库存净变](../../capabilities/mapping.md#m1-01-a) · [M1.01.b 核算采集交付](../../capabilities/mapping.md#m1-01-b) · [M1.01.c 分列非采集收支](../../capabilities/mapping.md#m1-01-c) · [M1.01.i 平衡资源账目](../../capabilities/mapping.md#m1-01-i) · [M1.01.m 换算分钟交付量](../../capabilities/mapping.md#m1-01-m) | [M2.11](M2.md#q11) [M3.03](M3.md#q03) |
| [F10.01.f 查在采人数](../../capabilities/mapping.md#f10-01-f) · [F10.01.g 核实换工人数](../../capabilities/mapping.md#f10-01-g) · [F10.01.h 累计有效人时](../../capabilities/mapping.md#f10-01-h) · [F10.01.i 算平均采集人数](../../capabilities/mapping.md#f10-01-i) · [F10.01.k 比较人均效率](../../capabilities/mapping.md#f10-01-k) · [F10.01.l 解释采集下降](../../capabilities/mapping.md#f10-01-l) | [M1.01.d 累计有效人时](../../capabilities/mapping.md#m1-01-d) · [M1.01.e 统计在采人数](../../capabilities/mapping.md#m1-01-e) · [M1.01.f 测算分资源效率](../../capabilities/mapping.md#m1-01-f) · [M1.01.k 核实换工人数](../../capabilities/mapping.md#m1-01-k) · [M1.01.l 求平均采集人数](../../capabilities/mapping.md#m1-01-l) · [M1.01.n 核查采集下降](../../capabilities/mapping.md#m1-01-n) | [M3.04](M3.md#q04) [M3.24](M3.md#q24) [M4.05](M4.md#q05) [M4.09](M4.md#q09) |
| [F10.01.m 查看有效覆盖](../../capabilities/mapping.md#f10-01-m) · [F10.01.n 核对平均库存](../../capabilities/mapping.md#f10-01-n) | [M1.01.g 核对采集覆盖](../../capabilities/mapping.md#m1-01-g) · [M1.01.h 计算时间加权库存](../../capabilities/mapping.md#m1-01-h) | [M2.03](M2.md#q03) [M3.01](M3.md#q01) [M3.02](M3.md#q02) |
| [F10.02.a 回查人口上限](../../capabilities/mapping.md#f10-02-a) · [F10.02.b 定位受限区间](../../capabilities/mapping.md#f10-02-b) · [F10.04.a 核算人口触顶](../../capabilities/mapping.md#f10-04-a) · [F10.04.b 核算队列阻塞](../../capabilities/mapping.md#f10-04-b) · [F10.04.c 给出时长边界](../../capabilities/mapping.md#f10-04-c) | [M1.02.a 计算人口余量](../../capabilities/mapping.md#m1-02-a) · [M1.02.b 核算人口阻塞](../../capabilities/mapping.md#m1-02-b) · [M1.02.c 累计触顶时长](../../capabilities/mapping.md#m1-02-c) · [M1.02.d 约束触顶时界](../../capabilities/mapping.md#m1-02-d) | [M2.05](M2.md#q05) [M3.05](M3.md#q05) [M3.25](M3.md#q25) |
| [F10.03.a 找回短时波动](../../capabilities/mapping.md#f10-03-a) · [F10.03.b 核对统计不变](../../capabilities/mapping.md#f10-03-b) | [D4.02.a 选择局部采样点](../../capabilities/mapping.md#d4-02-a) · [D4.02.b 度量降采样误差](../../capabilities/mapping.md#d4-02-b) · [D4.03.a 隔离展示精度](../../capabilities/mapping.md#d4-03-a) · [D4.03.b 保全超预算读数](../../capabilities/mapping.md#d4-03-b) | [M2.01](M2.md#q01) [M3.31](M3.md#q31) |
| [F11.01.a 查看生产指令](../../capabilities/mapping.md#f11-01-a) | — | [M1.02](M1.md#q02) [M1.03](M1.md#q03) [M4.01](M4.md#q01) |
| [F11.01.b 查实生产开始](../../capabilities/mapping.md#f11-01-b) | [M2.02.a 切分设施队列](../../capabilities/mapping.md#m2-02-a) | [M2.09](M2.md#q09) [M2.10](M2.md#q10) [M4.02](M4.md#q02) [M4.03](M4.md#q03) |
| [F11.01.c 区分完成和首达](../../capabilities/mapping.md#f11-01-c) · [F11.04.f 定位首次产出](../../capabilities/mapping.md#f11-04-f) · [F11.04.g 定位进度首达](../../capabilities/mapping.md#f11-04-g) | [M2.02.d 确认任务完成](../../capabilities/mapping.md#m2-02-d) · [M2.02.e 界定进度首达](../../capabilities/mapping.md#m2-02-e) · [M2.02.g 定位首次产出](../../capabilities/mapping.md#m2-02-g) | [M3.07](M3.md#q07) [M3.27](M3.md#q27) [M4.04](M4.md#q04) |
| [F11.02.a 找出短命对象](../../capabilities/mapping.md#f11-02-a) | [D2.01 保存短命对象](../../capabilities/mapping.md#d2-01) · [D4.01.b 验证瞬态生灭](../../capabilities/mapping.md#d4-01-b) | [M1.06](M1.md#q06) [M2.02](M2.md#q02) |
| [F11.02.b 核对取消后果](../../capabilities/mapping.md#f11-02-b) | [D2.02 关联取消命令](../../capabilities/mapping.md#d2-02) · [M2.01.a 串接施工实例](../../capabilities/mapping.md#m2-01-a) | [M4.02](M4.md#q02) [M4.04](M4.md#q04) [M4.07](M4.md#q07) |
| [F11.02.c 核算建筑工期](../../capabilities/mapping.md#f11-02-c) · [F11.02.d 复算施工取消率](../../capabilities/mapping.md#f11-02-d) | [M2.01.b 核算建筑工期](../../capabilities/mapping.md#m2-01-b) · [M2.01.c 核算施工取消率](../../capabilities/mapping.md#m2-01-c) | [M3.08](M3.md#q08) |
| [F11.03.a 追踪队列改动](../../capabilities/mapping.md#f11-03-a) · [F11.03.b 判定最终去向](../../capabilities/mapping.md#f11-03-b) | — | [M2.09](M2.md#q09) [M2.10](M2.md#q10) [M4.02](M4.md#q02) [M4.04](M4.md#q04) |
| [F11.03.c 查科技生效延迟](../../capabilities/mapping.md#f11-03-c) | [M2.02.b 计算科技延迟](../../capabilities/mapping.md#m2-02-b) | [M2.06](M2.md#q06) [M3.09](M3.md#q09) |
| [F11.04.a 查设施工作状态](../../capabilities/mapping.md#f11-04-a) · [F11.04.b 核算生产时长](../../capabilities/mapping.md#f11-04-b) · [F11.04.c 查闲置时长](../../capabilities/mapping.md#f11-04-c) · [F11.04.d 查受阻时长](../../capabilities/mapping.md#f11-04-d) · [F11.04.e 查缺测时长](../../capabilities/mapping.md#f11-04-e) | [M2.02.c 核算生产利用率](../../capabilities/mapping.md#m2-02-c) · [M2.02.f 划分生产时间](../../capabilities/mapping.md#m2-02-f) | [M2.09](M2.md#q09) [M3.06](M3.md#q06) [M3.26](M3.md#q26) [M4.05](M4.md#q05) |
| [F13.01.a 识别实际参与者](../../capabilities/mapping.md#f13-01-a) · [F13.01.b 追踪脱离时刻](../../capabilities/mapping.md#f13-01-b) | [M4.01.a 切分交战片段](../../capabilities/mapping.md#m4-01-a) · [M4.01.b 清点实际兵力](../../capabilities/mapping.md#m4-01-b) | [M3.10](M3.md#q10) [M3.11](M3.md#q11) [M4.05](M4.md#q05) |
| [F13.02.a 核对双方损失](../../capabilities/mapping.md#f13-02-a) · [F13.02.b 合并重叠战区](../../capabilities/mapping.md#f13-02-b) · [F13.04.b 判定损伤结果](../../capabilities/mapping.md#f13-04-b) | [M4.02.a 判定实际损失](../../capabilities/mapping.md#m4-02-a) · [M4.02.b 合并多线贡献](../../capabilities/mapping.md#m4-02-b) | [M2.07](M2.md#q07) [M3.11](M3.md#q11) [M4.07](M4.md#q07) |
| [F13.03.a 定位异地响应](../../capabilities/mapping.md#f13-03-a) · [F13.03.b 量出交互时差](../../capabilities/mapping.md#f13-03-b) | [T6.01.a 重建跨线接力](../../capabilities/mapping.md#t6-01-a) · [V6.02 复原跨线时差](../../capabilities/mapping.md#v6-02) | [M1.04](M1.md#q04) [M1.05](M1.md#q05) [M3.17](M3.md#q17) [M3.20](M3.md#q20) [M6.07](M6.md#q07) |
| [F13.04.a 查对象去向](../../capabilities/mapping.md#f13-04-a) | [D1.03 划定对象代次](../../capabilities/mapping.md#d1-03) | [M2.02](M2.md#q02) [M2.07](M2.md#q07) [M2.14](M2.md#q14) |
| [F14.01.a 切换观察方](../../capabilities/mapping.md#f14-01-a) · [F14.01.b 区分末见与现况](../../capabilities/mapping.md#f14-01-b) · [F14.01.c 量出当前可见区域](../../capabilities/mapping.md#f14-01-c) · [F14.01.d 量出累计探索区域](../../capabilities/mapping.md#f14-01-d) | [D6.01 计算当刻可见性](../../capabilities/mapping.md#d6-01) · [D6.02 维持失视记忆](../../capabilities/mapping.md#d6-02) · [M5.01.a 判定当前可见](../../capabilities/mapping.md#m5-01-a) · [M5.01.b 更新失视记忆](../../capabilities/mapping.md#m5-01-b) · [M5.01.c 计算当前可见面积占比](../../capabilities/mapping.md#m5-01-c) · [M5.01.e 计算累计探索面积占比](../../capabilities/mapping.md#m5-01-e) · [M5.01.d 核定首次看见](../../capabilities/mapping.md#m5-01-d) | [M0.08](M0.md#q08) [M2.12](M2.md#q12) [M2.14](M2.md#q14) [M3.15](M3.md#q15) |
| [F14.02.a 查可达路径](../../capabilities/mapping.md#f14-02-a) | [M5.02 计算通行时间界](../../capabilities/mapping.md#m5-02) | [M2.08](M2.md#q08) [M3.12](M3.md#q12) [M3.13](M3.md#q13) |
| [F14.02.b 查威胁范围](../../capabilities/mapping.md#f14-02-b) | [M5.03 确定有效威胁](../../capabilities/mapping.md#m5-03) | [M2.15](M2.md#q15) [M3.28](M3.md#q28) |
| [F14.03.a 查控制证据](../../capabilities/mapping.md#f14-03-a) · [F14.03.b 量出控制变化](../../capabilities/mapping.md#f14-03-b) | [M5.04 判断实际控制](../../capabilities/mapping.md#m5-04) · [M5.06 量化控制时段](../../capabilities/mapping.md#m5-06) | [M3.28](M3.md#q28) [M3.29](M3.md#q29) |
| [F14.04.a 看资源点余量](../../capabilities/mapping.md#f14-04-a) · [F14.04.b 评估采集中断](../../capabilities/mapping.md#f14-04-b) | [M5.05.a 追踪资源点余量](../../capabilities/mapping.md#m5-05-a) · [M5.05.b 验证采集中断](../../capabilities/mapping.md#m5-05-b) · [M5.05.c 检验替代资源点](../../capabilities/mapping.md#m5-05-c) | [M2.11](M2.md#q11) [M3.14](M3.md#q14) [M3.29](M3.md#q29) |
| [F15.01.a 找出重复点击](../../capabilities/mapping.md#f15-01-a) · [F15.01.b 核改派是否生效](../../capabilities/mapping.md#f15-01-b) | [M6.01.a 去重操作记录](../../capabilities/mapping.md#m6-01-a) · [M6.01.b 核验任务切换](../../capabilities/mapping.md#m6-01-b) | [M1.07](M1.md#q07) [M3.16](M3.md#q16) [M4.09](M4.md#q09) |
| [F15.02.a 计算分段操作率](../../capabilities/mapping.md#f15-02-a) · [F15.02.b 比较有效负荷](../../capabilities/mapping.md#f15-02-b) | [M6.02.a 统计并发负荷](../../capabilities/mapping.md#m6-02-a) · [M6.02.b 核验响应节奏](../../capabilities/mapping.md#m6-02-b) | [M3.16](M3.md#q16) [M3.17](M3.md#q17) [M3.19](M3.md#q19) [M3.30](M3.md#q30) [M6.03](M6.md#q03) |
| [F87.01 核对行为区段](../../capabilities/mapping.md#f87-01) | [T1.04.a 区分尝试与完成](../../capabilities/mapping.md#t1-04-a) · [M9.01 归并执行区段](../../capabilities/mapping.md#m9-01) · [M9.02 核对行为分类覆盖](../../capabilities/mapping.md#m9-02) | [M4.01](M4.md#q01) [M4.04](M4.md#q04) [M4.05](M4.md#q05) [M4.08](M4.md#q08) |
| [F87.02 清点模式成员](../../capabilities/mapping.md#f87-02) | [T1.01 生成模式实例](../../capabilities/mapping.md#t1-01) · [T1.02 评估规则条件](../../capabilities/mapping.md#t1-02) · [T1.03.a 生成模式规则](../../capabilities/mapping.md#t1-03-a) · [T2.01.a 提取未命名活动](../../capabilities/mapping.md#t2-01-a) | [M5.01](M5.md#q01) [M5.03](M5.md#q03) [M5.17](M5.md#q17) |
| [F81.01 辨别赛果通道](../../capabilities/mapping.md#f81-01) | [M8.01 分离结算通道](../../capabilities/mapping.md#m8-01) | [M7.01](M7.md#q01) [M7.05](M7.md#q05) [M7.06](M7.md#q06) |
| [F81.02 核实各方结局](../../capabilities/mapping.md#f81-02) · [F16.05.a 对照真实终局](../../capabilities/mapping.md#f16-05-a) | [M8.02 核对逐方赛果](../../capabilities/mapping.md#m8-02) | [M7.04](M7.md#q04) [M7.05](M7.md#q05) [M7.06](M7.md#q06) [M7.07](M7.md#q07) |
| [F81.03 核对终值与时长](../../capabilities/mapping.md#f81-03) | [M8.03 界定终值有效性](../../capabilities/mapping.md#m8-03) | [M7.02](M7.md#q02) [M7.03](M7.md#q03) [M7.08](M7.md#q08) [M7.09](M7.md#q09) |
| — | [D1.01 绑定原始坐标](../../capabilities/mapping.md#d1-01) · [V1.01 定位原始事件](../../capabilities/mapping.md#v1-01) | [M1.01](M1.md#q01) [M1.04](M1.md#q04) |
| — | [D1.04 统一空间基准](../../capabilities/mapping.md#d1-04) | [M0.05](M0.md#q05) [M2.08](M2.md#q08) |
| — | [D3.01 清点原生读数](../../capabilities/mapping.md#d3-01) · [D3.02 切断失效区间](../../capabilities/mapping.md#d3-02) · [D3.03 界定状态变化](../../capabilities/mapping.md#d3-03) | [M2.01](M2.md#q01) [M2.02](M2.md#q02) [M2.03](M2.md#q03) [M2.10](M2.md#q10) |
| — | [D2.03 复核归档守恒](../../capabilities/mapping.md#d2-03) · [D4.01.a 保全全部事件](../../capabilities/mapping.md#d4-01-a) | [M1.01](M1.md#q01) [M1.09](M1.md#q09) |
| — | [S2.01 锁定验收身份](../../capabilities/mapping.md#s2-01) · [S2.02 清点实际命中](../../capabilities/mapping.md#s2-02) · [S2.03 重算交付证据](../../capabilities/mapping.md#s2-03) · [S4.03 核算空间代价](../../capabilities/mapping.md#s4-03) · [S6.01.a 固定批次清单](../../capabilities/mapping.md#s6-01-a) · [S6.01.b 恢复作业状态](../../capabilities/mapping.md#s6-01-b) | [M0.01](M0.md#q01) [M0.07](M0.md#q07) [M1.09](M1.md#q09) [M5.17](M5.md#q17) |
| — | [G3.04.a 统一特征定义](../../capabilities/mapping.md#g3-04-a) · [G7.01 校验特征依赖](../../capabilities/mapping.md#g7-01) | [M0.08](M0.md#q08) [M3.01](M3.md#q01) [M5.17](M5.md#q17) |
| — | [M2.03.a 识别多设施重叠](../../capabilities/mapping.md#m2-03-a) · [M2.03.b 核验持续生产](../../capabilities/mapping.md#m2-03-b) | [M4.05](M4.md#q05) [M5.03](M5.md#q03) [M5.04](M5.md#q04) [M5.06](M5.md#q06) |
| — | [M4.02.c 核算支援净代价](../../capabilities/mapping.md#m4-02-c) · [M4.03.a 测量恢复间隔](../../capabilities/mapping.md#m4-03-a) · [M4.03.b 核计重复投入](../../capabilities/mapping.md#m4-03-b) | [M3.20](M3.md#q20) [M3.30](M3.md#q30) [M3.32](M3.md#q32) |
