# 016 · 义务、接口与验收证据

沿 [规格](spec.md) → [职责与三树](history.md) → [实体反查](mapping.md) → 本表 → [执行入口](tests.md) 查正向。反查时先在右列找案例或页面，取同一行的 FR、接口、任务，再查原始职责。历史出处见[范围](research.md)，开工时的反例见 [G2](G2.md)。下表的“核验”包含文档推演、样例复算和网页观察三种，不能以一种替代另外两种。

| 需求 · 故事 | 设计决策与接口 | 任务 · 核验位置和反例 |
|---|---|---|
| FR01 · US1 | [A](data-model.md) · [签名](contracts/core.json) · catalog.check / commit、view.issue | T001～003、013 · [A 自查](reviews/self-A.md)、[H01～05](examples/cases.md)、定义页。换代与同号、零实例、用途错误、无权读取 |
| FR02 · US2 | [B](features.md) · [特征](contracts/features.json) · 值与口径、实际消费及退役 | T004、006、013 · [B 自查](reviews/self-B.md)、H05/06、特征页。点共现、真零、同体、误差和维度不一致 |
| FR03 · US2 | [层间交付](features.md#isolate) · [Read 与 Search](data-model.md#reads) · result.trace | T004、006、013 · H02/03/06/09。空查询、未交字段、越时、同值异证与缺一跳 |
| FR04 · US1 | [C](templates.md) · [实例计划](contracts/templates.json) · analysis.preview | T005～006、013 · [C 自查](reviews/self-C.md)、H03/06、模板和计划页。单问、无模板、循环、条件回退 |
| FR05 · US3 | [D](runtime.md) · [调用与状态](contracts/runtime.json) · batch.submit、analysis.submit、run.control | T007、009、013 · [D 自查](reviews/self-D.md)、H06/07、计划页。拒绝、取消、重复受理、迟到与续跑 |
| FR06 · US3 | [E](executors.md) · [模型输入输出](contracts/executors.json) · run.step、call.record | T008～009、013 · [E 自查](reviews/self-E.md)、H07、运行页。错引、冲突金额、已过业务检查但费用未明 |
| FR07 · US4 | [F](evolution.md) · [问题及候选](contracts/evolution.json) · finding.ingest、change.propose | T010、012～014 · [F 自查](reviews/self-F.md)、H08、监控页。重投、同源、漂移与样本不足 |
| FR08 · US4、5 | [G](release.md#protocol) · [GP1](contracts/release.json) · freeze_review、独立决定 | T011～014 · [G 自查](reviews/self-G.md)、H08、演化页。污染、全未知、命中达线但单类退化 |
| FR09 · US5 | [版本与重算](release.md#rebuild) · [切换](release.md#switch) · W10 预览、试算、核差、投递 | T011～014、017 · H09、发布重算页。漏换旧证、索引缺口、过期通知、撤权禁回 |
| FR10 · US1～6 | [H 原型](prototype/index.html) · [模拟演算](prototype/sim.js) · [视图](prototype/app.js)及[样式](prototype/style.css) | T014～015、017 · [驱动](proof/walk.cjs)、[双宽记录](proof/results.json)。八视图复原、拒绝、恢复、接口前后关联 |
| FR11 · US6 | [调用契约](contracts/README.md) · [接手及替换](handoff.md) | T013、016 · [五类加四题](examples/cases.md)、[输入与对照](examples/vectors.json)、[复算](proof/check.py) |
| FR12 · US6 | [自查与分层](plan.md) · [接手任务](quickstart.md) | T003、006、009、012、016～019 · [H 自查](reviews/self-H.md)、[首答](reviews/takeover.md)、[收敛](reviews/convergence.md)、[全审](reviews/global.md) |

**成功标准。** SC1 看全表与两岗首答。SC2 看 FR01～04、06、09、11 的隔离读入、状态与反例。SC3 看 FR05～09 的计量和重算。SC4 看 FR10 的实走记录。SC5 按 FR12 查最后一版，负责人意见另记。

**保留边界。** 只证明规则可判、所列样例可算、承诺交互可走。三塔各有自己的能力及版本验收。生产门槛、对外发布、真实运行、框架签收与负责人终验不能从此表推断。
