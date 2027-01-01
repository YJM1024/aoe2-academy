# Tasks · 017 r1 系统工程架构与公共能力

本目录相对路径。每批放行见 [计划](plan.md)。P 表示本批独立写入面，批内自查可随各件完成即开始。主会话统筹，非作者先独立写预期再对照。

## Phase 1 · A 总体架构与责任边界

- [x] T001 [US1] 主会话核对 G2、原始范围、三树和 C01～24、A01～10 去向，FR01 SC01。G2.md history.md
- [x] T002 [US1] A 设计模块、依赖、主写、提交与故障、部署演进及公共信封，FR01 FR02。architecture.md contracts/core.json
- [x] T003 [US1] A 单列自查跨局、跨域误用与旧版恢复，SC02。reviews/self-A.md

## Phase 2 · B C D 存储、公共服务与授权

- [x] T004 [P] [US1] B 给出数据字典、物理表、读写与迁移，执行空库正反约束，FR03 SC03。data-model.md contracts/schema.sql proof/storage.py
- [x] T005 [P] [US2] C 服务负责人明确 API、事件、配置、搜索、通知、缓存与同步，FR04 SC02。services.md contracts/api.json
- [x] T006 [P] [US2] C 界面负责人定义公共组件、状态管理和跨模块返回契约，FR05 SC02。frontend.md contracts/navigation.json
- [x] T007 [P] [US2] D 设计账户组织、权限裁决、审计、隐私删除和受控离线，FR06 SC02。access.md contracts/access.json
- [x] T008 [US2] B C D 各作者分开自查，主会话核同一资源、撤权、重放和错误顺序，SC02。reviews/self-B.md reviews/self-C.md reviews/self-UI.md reviews/self-D.md

## Phase 3 · E F G 调度、模型、容量与运维

- [x] T009 [P] [US3] E 设计队列、资源、分片、租约、取消与恢复，FR07 SC02。jobs.md contracts/jobs.json
- [x] T010 [P] [US3] F 设计模型服务、批量、费用与降级，FR08 SC02。models.md contracts/models.json
- [x] T011 [P] [US4] G 运维负责人设计环境、发布、观测、备份和回退，FR09 SC02。operations.md contracts/recovery.json
- [x] T012 [P] [US4] G 容量负责人设计五档算例、阈值与成本模型，FR10 SC03。capacity.md examples/loads.json proof/capacity.py
- [x] T013 [US3] E F G 各作者自查，主会话反算迟到接管、计费和恢复，SC02 SC03。reviews/self-E.md reviews/self-F.md reviews/self-G.md reviews/self-capacity.md

## Phase 4 · H 系统联验与开发交接

- [x] T014 [P] [US5] H 联验作者贯通跨系统场景、替身和恢复，FR12 SC02。integration.md examples/journeys.json proof/journeys.py
- [x] T015 [P] [US5] H 模拟作者完成离线状态和故障交互，FR11 SC04。prototype/sim.js
- [x] T016 [P] [US5] H 界面作者完成八视图界面、联动与重置，FR11 SC04。prototype/index.html prototype/style.css prototype/app.js
- [x] T017 [US5] 主会话验真实操作、对照和双宽记录，联验与模拟、界面作者分列自查，FR11 SC04。tests.md proof/walk.cjs proof/results.json reviews/self-H.md reviews/self-sim.md reviews/self-web.md
- [x] T018 [US5] 主会话汇编读者入口、开发包、三树影响及分版建议和盲题，FR12 SC01 SC05。README.md handoff.md trace.md quickstart.md

## Phase 5 · 独立接手与全局复审

- [x] T019 [US5] 主会话留存双岗盲接首答和核对、Spec Kit 收敛，SC05。reviews/takeover.md reviews/convergence.md
- [x] T020 [US5] 主会话汇总两人独立全审的同版结论与复验依据，再送框架独审，SC05。reviews/global.md

## Dependencies & Execution Order

一→二→三→四→五。B/C/D 并行核同一资源，E/F/G 并行核同一回执，H 三岗按约定接口并行。自查独立可定位。作者不得独审本人产物，开发接手人隔离首答，问题按根因修复。最终以同版独立签收和实际交付记录为准。

<!-- SpecFlow:AOE20:r1:1:begin -->
## 评审任务 · AOE20
待独立复审，提交摘要 885d2ab9bbd9bfcf926d98f5113b9b1738cf4fe3529afc4da59c8931b0f70201
<!-- SpecFlow:AOE20:r1:1:end -->
