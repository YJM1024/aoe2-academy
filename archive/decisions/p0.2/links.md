# 离线定位与共同窗口

> **试点设计**　旧批次的输入、接口与判据。代码与环境已撤下。 [查看说明](../../README.md)

在同一项目内对 `matchanalysis.Analyze` 的返回值或从 JSON 重开的 `Result` 调用以下 Go 接口。校验材料 ID 与来源摘要。完整可执行用例见 link_test.go。这些接口按需调用，不会自动改写原分析产物。

```go
key := r.Key(event, &matchanalysis.SpatialID{ID: object, Generation: generation})
raw, err := r.Locate(ctx, store, key)
selection := matchanalysis.Selection{Material: r.Material(), At: ms, Seat: 1}
frame, err := r.LinkedAt(ctx, store, selection, nil)
```

- V1.01 和 V6.01.a 用原轨、原行、游戏毫秒、同刻序号及指定对象代次定位。LinkedAt 仅返回精确同刻观测。Box 为 nil 表示不限区域，零面积为空选。全局私有归档按所有者筛对象，比赛观察权限另用 SeatAt。CameraSample 需同局同席同刻的 players 或 frames 行、映射依据与坐标，未提供时 Camera 为 nil。镜头坐标是补充输入，无画面合成。
- F09.02.a 和 M3.01 用 `r.Ages(binding, rules)`，AgeBinding 绑定局号、摘要、构建号和依据，AgeRules 绑定同一构建号、词典依据及科技号到时代的映射。按各席实际时代变化窗口检查 techStatus 完成事件，同一席位、设施代次和技术号回查研究开始。只有状态时返回前后读数时界，多个可能完成事件拒绝。版本与词典均须外部证明。01120 的示例映射仅检验算法。
- M2.01.a 用 `r.Construction(chain)`，BuildChain 含订单键、可选接受、开工、终止键及设施身份。下令只算尝试，连接反馈须有同代对象引用。开工须有 underConstruction，接受须有独立回执。同毫秒跨轨不判先后。基础生产结果另保留取消令、死亡通知与实体移除的独立时刻。
- M3.02.b 和 M3.03.a 用 `r.CompareLines(r.Material(), 1, 2, rows)`，rows 为附带 players 或 frames 原行锚点的 Investment 切片。两线产能和到场兵力必须是所给区间持续有效的数量。分线逐阶段列覆盖和缺口，尾段保留截断。双方有效窗和四种资源读数共同交集内，以毫秒积分计算左席减右席的差，SourceSkewMS 给出两侧资源采样时点偏差。共同时间为空则均值为空。未观察产能与兵力不能用零代填。
