# P0.2 跨线、损失与资源补证接口

> **试点设计**　旧批次的输入、接口与判据。代码与环境已撤下。 [查看说明](../../README.md)

以下 Go 方法只接受本次 `Analyze` 生成的 `*Result` 和同一材料的补充声明。`SupportScope` 含 MatchID、Digest 与非空 Basis，分别对应结果的 ID、Digest 和外部说明或证据编号。方法复用原结果中的时间线、事件与状态行、视野和账本。调用方负责给出可核实的外部语义，不能将模拟角色、队伍或资源字典署为实局观测。此接口供离线全图分析，受限读取沿用 SeatAt 鉴权路径。

## 接力与往返

`r.Relay(in)` 要求游戏时钟已匹配，求援者和援方分属两席。Request、Receipt、Departure、Arrival、Joint 各步需引用同一消息和同局的原轨、行号、游戏毫秒、席位、对象及代次、区域。各步严格递增，全部早于 Deadline。援方在另一地接收、出发，到求援区与原求援者共同作用。Partner 必须与 Joint 同刻且分别有伤害事件指向同一代目标。位置与原事件或交互区域冲突时拒绝。消息含义、角色与未提供坐标的区域需要独立说明。缺收讯、未校时、顺序不可辨或迟到时只保留已核部分，不给跨线响应。Forward、Back 保存原主体和观察者，时差符号相反。该判据只覆盖能用同刻共同作用核实的情形。

## 编组与损失

`r.Roster(scope,members)` 以零基片段下标、接触前实体行、退出实体行和同代对象绑定编组。核对到场状态与首个交互。按编组、席位、兵种和区域列每个片段，重复声明去重。容器用途须另给 transport 或 garrison。移除、出区、转属均单列，缺离场证据时为 unknown。

`r.LossCredit(scope,contributions)` 只在已有同代死亡并集上挂接原始伤害或死亡通知。每个贡献须引用事件行、同代施加者、席位、同代受损者及外部队伍编号。同一死亡只列一次，跨席共同贡献标为 Shared，不分摊虚构比例。缺声明则保留 Unattributed。

## 资源点

`r.ResourceHistory(claim)` 以席位、同代资源点、起始实体行、截止毫秒和 RawType 限定查询。独立字典须提供 Resource 和 Meaning 为 remaining_stock 的依据。仅从本席已获准的视野变化取原始余量，按重见与上次可知值求差。失视记录保留原坐标、原值与末见时刻，不加入后续全图工人。工人仅在本人所在席位的同窗动作目标与有效作业名单同时匹配时列出，未匹配表示未知。

运行 `python3 docs/imperial-code/pilot/pilot.py go test ./internal/matchanalysis -run Support -v` 查看构造正反例。设置 `SUPPORT_01120` 为该小样的本地归档 ID 可再核一条实局可见行，资源字典为合成声明。测试用例见 support_test.go。
