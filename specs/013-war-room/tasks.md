# 013 r1 · 执行任务

路径均相对本目录。前置规格、研究、方案、公共对象、契约和快速入口已建立。每批先读原始依据和上游，再做独立核算。每个作者写 reviews/self-字母.md，列输入、命令、实见、反例、修复、复测、限制。主会话在对应 reviews/b序号.md 收录两层裁决和累计摘要。非作者不改被审件。

## Phase 1 · 17A 三输入及公共判据

- [x] T001 [P] [US1] 追溯岗写 trace.csv，逐条映射原分派、FR、SC、反例、主责、证据和外部门槛。
- [x] T002 [P] [US1] A 按 data-model.md 的 Room.format、Room.parties、Room.state 写 foundation.md 与 kit/core.js，定义三输入、不可变版本、截止与已知投影、错误和撤销。
- [x] T003 [US1] 验证岗写 proof/preflight.md 与 proof/core.js，对独立期望做正反、错型、删除、越界、复原，首批先冻结跨域例。
- [x] T004 [US1] A 自查 reviews/self-A.md，主会话与非作者从临时赛验三输入和空态，记录 reviews/b1.md。

## Phase 2 · 17B 赛务和 17C 画像

- [x] T005 [P] [US2] B 写 event.md、kit/event.js，按 data-model.md 的 Series.right、Series.slot 复算阵容、赛程、禁选、合法后续和改判。
- [x] T006 [P] [US2] 资料岗写 sources.md，两个公开截点逐场核、无后见验证和无来源退路。
- [x] T007 [P] [US2] C 写 profile.md、kit/profile.js，按 data-model.md 的 Evidence.cut、Profile.scope 验双向四格、机会、样本、角色和换人。
- [x] T008 [US2] B/C 独立自查 reviews/self-B.md、reviews/self-C.md 和 proof/event.js、proof/profile.js，交叉复核小表、反证与缺证，记录 reviews/b2.md。

## Phase 3 · 17D 计划和 17E 演练

- [x] T009 [P] [US3] D 写 planning.md、kit/planning.js，按 data-model.md 的 Plan.tasks、Decision.depth 验空白生成、D0～D7、多模式预算、反应、排除和逐席计划。
- [x] T010 [P] [US4] E 写 simulate.md、kit/simulate.js，按 data-model.md 的 Branch.base、Hold.owner 验 S1～3、位置、时间、多人密封、资源、负荷和撤销。
- [x] T011 [P] [US4] 接口岗写 continuation.md，分列 S4～5、SUP-08 和 008、012 接入返回与缺证裁决。
- [x] T012 [US3] D/E 交叉演算 proof/planning.js、proof/simulate.js，交 reviews/self-D.md、reviews/self-E.md，非作者复算无解、待定与单改反转，独立库存各 100 各支 80 余 20，转移分记扣减、损耗与到账，未到不可支，取消复原，记录 reviews/b3.md。

## Phase 4 · 17F 协作和 17G 成效

- [x] T013 [P] [US4] F 写 team.md、kit/team.js，按 data-model.md 的 Receipt.order、Grant.epoch 核密封、指导、跨端权限、同刻收取和撤权。
- [x] T014 [P] [US5] G 写 evaluation.md、kit/evaluation.js，按 data-model.md 的 Outcome.status、Return.anchor 处理局间重排、复盘、教学、校准与成效。
- [x] T015 [US5] F/G 交 proof/team.js、proof/evaluation.js 和 reviews/self-F.md、reviews/self-G.md，非作者测隐藏替换和改判归位，记录 reviews/b4.md。

## Phase 5 · 17H 原型与开发交接

- [x] T016 [P] [US1] H 制作 prototype/index.html、prototype/style.css 和 prototype/app.js，先验三输入、切换和直达方案。
- [x] T017 [US3] H 用同一 kit 接入原型地图、D 树、路线、逐席行动、权限、局间、比较及撤回。交 interaction.md。
- [x] T018 [P] [US5] 交接岗写 handoff.md、tests.md，列开发切片、三树增量、端口、兼容、性能、回滚、四模块以及生产验收。
- [x] T019 [US4] 走查岗写 proof/walk.js 和 proof/browser.md，实际验宽窄、键盘、错例、复位，失败保留首差。
- [x] T020 [US5] 主会话交 README.md、proof/verify.py、proof/integration.js、proof/check.md，H 交 reviews/self-H.md。非对称与三方分别从排位、协作、禁选、计分到局间调整、撤销、切禁止规则定位冲突并保留原判。整包跨专题反例与恢复，独立实走并核交接，记录 reviews/b5.md。

## Phase 6 · 全局接手与复审

- [x] T021 [US5] 六名未参与制作的开发者各自冷接手，在 reviews/takeover.md 留下盲验结果及退修。
- [x] T022 [US5] 主会话按 Converge 与宪法复核完整性、可判错性和真实缺口，双人同版独立全审记 reviews/global.md。
- [x] T023 [US5] 复验最终摘要、任务闭合和最早受影响批次，记录 reviews/b6.md。通过后提交框架独审，再交负责人。

## Dependencies & Execution Order

第一批为共同前提，第二批消费第一批。第三批 D/E 先对齐计划输入再并行。第四批消费 1～3，第五批以四批通过为前提，第六批仅验冻结结果。批内标 P 的任务可在约定接口后并行。T003 可先独立列题再对接。T016 是最小演示，不能替代整期。各批故事的独立测试入口见 spec.md 与 quickstart.md。

<!-- SpecFlow:AOE17:r1:begin -->
## 评审任务 · AOE17
实施范围　T001、T002、T003、T004、T005、T006、T007、T008、T009、T010、T011、T012、T013、T014、T015、T016、T017、T018、T019、T020、T021、T022、T023
- [x] SF-S1 评审 17A 共同域与前置判据
- [x] SF-S2 评审 17B 赛务与17C 画像
- [x] SF-S3 评审 17D 方案与17E 推演
- [x] SF-S4 评审 17F 协作与17G 评价
- [x] SF-S5 评审 17H 原型与交接
- [x] SF-S6 评审 接手与全局复审
- [x] SF-FINAL 第 19 轮全局复审
<!-- SpecFlow:AOE17:r1:end -->
