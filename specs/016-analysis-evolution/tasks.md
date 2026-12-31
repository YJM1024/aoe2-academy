# Tasks · 016 r1 第十九阶段

相对本目录。范围与验法见 [spec](spec.md) 和 [plan](plan.md)。每批先作者自查再非作者复核，单独留证。

## Phase 1 · A 基线
- [x] T001 [US1] 主会话完成 G2.md、history.md，核来源、三树、DES 与 FR01～12。
- [x] T002 [US1] A 主责完成 data-model.md、mapping.md、contracts/core.json，核 FR01 身份、基数和演进边界。
- [x] T003 [US1] A 单列自查 reviews/self-A.md，核反向覆盖、未知与冲突。
## Phase 2 · B 与 C
- [x] T004 [P] [US2] B 写 features.md、contracts/features.json，FR02～03 实读与变更复算。
- [x] T005 [P] [US1] C 写 templates.md、contracts/templates.json，FR04 展开及拒绝。
- [x] T006 [US2] B、C 分别写 reviews/self-B.md、reviews/self-C.md，核公共端口和近似反例。
## Phase 3 · D 与 E
- [x] T007 [P] [US3] D 写 runtime.md、contracts/runtime.json，FR05 调度、事务和恢复。
- [x] T008 [P] [US3] E 写 executors.md、contracts/executors.json，FR06 路由、证据与成本。
- [x] T009 [US3] D、E 分别写 reviews/self-D.md、reviews/self-E.md，核超时、重发和降级。
## Phase 4 · F 与 G
- [x] T010 [P] [US4] F 写 evolution.md、contracts/evolution.json，FR07 聚合、候选与隔离。
- [x] T011 [P] [US5] G 写 release.md、contracts/release.json，FR08～09 评测、重算与回退。
- [x] T012 [US5] F、G 分别写 reviews/self-F.md、reviews/self-G.md，核污染和同值异证。
## Phase 5 · H 集成
- [x] T013 [P] [US6] 联验作者写 examples/cases.md、examples/vectors.json、proof/check.py，FR11 五类样例独立复算。
- [x] T014 [P] [US5] 模拟作者写 prototype/sim.js，FR10 交互数据和结果分支。
- [x] T015 [P] [US6] 界面作者写 prototype/index.html、prototype/style.css、prototype/app.js，FR10 八视图与操作。
- [x] T016 [US6] 主会话整合 contracts/README.md、handoff.md、quickstart.md、tests.md、trace.md、README.md，核 FR11～12。
- [x] T017 [US6] 主会话验收 proof/walk.cjs、proof/results.json、reviews/self-H.md，核 FR10 截面、错误与复原。
## Phase 6 · 独立接手与最终复核
- [x] T018 [US6] 主会话汇总 reviews/takeover.md 两岗首答、纠偏和复验，核 FR12。
- [x] T019 [US6] 主会话写 reviews/convergence.md、reviews/global.md，收敛核对与两份全审，核 FR01～12 后送框架复审。

## Dependencies & Execution Order

一→二→三→四→五→六。每批并行项沿用上一批交付，集成先约定接口再并行，网页验证在集成后。结论冲突归原写入者处理。签收与负责人终验分别记录。

<!-- SpecFlow:AOE19:r1:1:begin -->
## 评审任务 · AOE19
待独立复审，提交摘要 14e8455b71548576be82e54155a73f0195c695e78e94c6648a0067b9dc33bb02
<!-- SpecFlow:AOE19:r1:1:end -->
