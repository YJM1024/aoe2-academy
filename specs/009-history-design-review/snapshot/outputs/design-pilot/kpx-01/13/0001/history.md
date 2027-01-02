# 第十三阶段　八个专题、四个子阶段的评审与修订

[执行分工与判据](mandate.md)　[整阶段独立裁决](stage-review.md)　[意见原文摘要](review-proof.md)　[计量](usage.md)

每轮快照含当时全部正文。以 manifest 的输入和文件摘要生成排序紧凑 JSON，再取 SHA-256。试点 seal 的编码独立，以逐件摘要及输入核对同版。历史快照用于比较，按原目录层次复现。实际浏览和开发入口见最新 [out](out/design.md)。评审回复中的绝对路径或行号按当时版本解释。

13.1 产品架构、13.2 交互与视觉归 A。13.3 比赛、13.4 Wiki、13.5 知识、13.6 战情室归 B。13.7 离线原型归 C，13.8 开发交接与验收归 D。R1、R2、R3、R4 分别核产品体验、游戏专业、数据架构和原型质量。G1 逐段全局复审，G2 单独复核整阶段。

|累计快照|相比前轮新增或修订|本轮意见原文与结果|
|---|---|---|
|[A1](A1/manifest.json)|design.md、navigation.md、visual.md|[r1](A1/r1.md) · [r3](A1/r3.md) · [r4](A1/r4.md)|
|[A2](A2/manifest.json)|design.md、navigation.md|[g1](A2/g1.md) · [r1](A2/r1.md) · [r3](A2/r3.md) · [r4](A2/r4.md)|
|[A3](A3/manifest.json)|navigation.md|[通过](A3/acceptance.md) · [g1](A3/g1.md) · [r1](A3/r1.md) · [r3](A3/r3.md) · [r4](A3/r4.md)|
|[B1](B1/manifest.json)|knowledge.md、match.md、room.md、shared.md、wiki.md|[r1](B1/r1.md) · [r2](B1/r2.md) · [r3](B1/r3.md) · [r4](B1/r4.md)|
|[B2](B2/manifest.json)|match.md、room.md、wiki.md|[通过](B2/acceptance.md) · [g1](B2/g1.md) · [r1](B2/r1.md) · [r2](B2/r2.md) · [r3](B2/r3.md) · [r4](B2/r4.md)|
|[C1](C1/manifest.json)|index.html|[r1](C1/r1.md) · [r2](C1/r2.md) · [r3](C1/r3.md) · [r4](C1/r4.md)|
|[C2](C2/manifest.json)|index.html|[通过](C2/acceptance.md) · [g1](C2/g1.md) · [r1](C2/r1.md) · [r2](C2/r2.md) · [r3](C2/r3.md) · [r4](C2/r4.md)|
|[D1](D1/manifest.json)|evidence.md、handoff.md、p3.csv、trees.csv|[r1](D1/r1.md) · [r3](D1/r3.md) · [r4](D1/r4.md)|
|[D2](D2/manifest.json)|handoff.md、p3.csv|[r1](D2/r1.md) · [r3](D2/r3.md) · [r4](D2/r4.md)|
|[D3](D3/manifest.json)|p3.csv|[通过](D3/acceptance.md) · [g1](D3/g1.md) · [r1](D3/r1.md) · [r3](D3/r3.md) · [r4](D3/r4.md)|

## 退回原因、修订范围与复验

- [13A 退回与修订](A-history.md)
- [13B 退回与修订](B-history.md)
- [13C 退回与修订](C-history.md)
- [13D 退回与修订](D-history.md)

各次未通过均保留当轮反馈。进入下一子阶段只取有独立全局验收的快照。子阶段复验沿用未改字节的同版实测，修改交互则重新装配并重跑。
