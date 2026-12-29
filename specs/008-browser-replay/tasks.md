# 第十五阶段任务 · 008 r1

路径相对 specs/008-browser-replay。勾选表示任务实际完成，独立裁决另记。主会话负责授权、派工、候选冻结、核验和归档。每份自查写作者、具体输入、预期、实得、失败、修复、复验和未核项。评审意见由非作者只读提出，主会话留原判和版本摘要。

## 批次 1 · 15A 数据与需求

- [x] T001 [P] [US1] FR-001 FR-012 SC-001 主会话核历史十六分支、十八项要求与产品边界，写 history.md。
- [x] T002 [P] [US1] FR-001 FR-002 SC-002 A 按 data-model.md 定义世界、时钟、全量帧、帧间变化、视野及媒体。写 state.md 和 contracts/world.json。
- [x] T003 [US1] FR-002 SC-002 A 交 FG-01 正反样例 contracts/cases.json、验算办法 proof/state.md，核精度、同刻、跨秒、缺证和对象换代。
- [x] T004 [US1] FR-001 FR-002 FR-012 SC-001 SC-002 A 作者自查和修复见 reviews/self-A.md。Leader 内审和非作者独审全范围，主会话在 reviews/b1.md 留证。

## 批次 2 · 15B 网页与 15C 引擎

- [x] T005 [P] [US2] FR-003 FR-008 SC-004 B 在 product.md 和 interaction.md 定六模式、全局布局、动作反馈、视口、键鼠触控和回程，含 M03 至 M07。
- [x] T006 [P] [US1] FR-004 FR-002 SC-002 C 在 engine.md 和 contracts/session.json 定义引擎职责、字段、输入来源、导航会话、读取与拒绝、版本及能力协商。
- [x] T007 [P] [US2] FR-003 SC-004 B 作者自查、修复和专题内审见 reviews/self-B.md。
- [x] T008 [P] [US1] FR-004 SC-002 C 作者自查、修复和专题内审见 reviews/self-C.md。
- [x] T009 [US2] FR-004 FR-008 SC-001 独审 B、C 并联审新会话取数、模式切换与回程。主会话在 reviews/b2.md 留证。

## 批次 3 · 15D 播放、15E 场景、15F 视听

- [x] T010 [P] [US1] FR-005 SC-002 D 在 playback.md 定义公用游标及控制，走查跨块、逆移、重入、失效、追赶和迟到。
- [x] T011 [P] [US2] FR-006 SC-003 E 在 scene.md 定义场景、地形、选择、双镜、遮挡、失视、地图导航、跟随，逐例核坐标和状态。
- [x] T012 [P] [US3] FR-007 SC-003 F 在 media.md 定义原创视听规范、动作锚、重入、提示声和缺轨处理，交可供 H 复用的原创设计样片 prototype/field.svg。
- [x] T013 [P] [US1] FR-005 SC-002 D 作者自查、修复及内审见 reviews/self-D.md。
- [x] T014 [P] [US2] FR-006 SC-003 E 作者自查、修复及内审见 reviews/self-E.md。
- [x] T015 [P] [US3] FR-007 SC-003 F 作者自查、修复及内审见 reviews/self-F.md。
- [x] T016 [US3] FR-005 FR-006 FR-007 SC-003 非作者逐项独审与同刻联合复算。主会话在 reviews/b3.md 记录退回和复验。

## 批次 4 · 15G 扩展与消费

- [x] T017 [P] [US4] FR-009 SC-003 G 在 extensions.md 和 contracts/extensions.json 定六类扩展、生命周期、示例与越权拒绝。
- [x] T018 [P] [US2] FR-008 SC-002 G 在 analysis.md 核指标定义、队列、统计、证据、双塔及复盘进出，区分事实与推演。
- [x] T019 [P] [US5] FR-010 FR-001 SC-003 G 在 access.md 明确导入、离线、受控分享、真实增量、延迟、练习、重连、撤权和删除。
- [x] T020 [US4] FR-008 FR-009 FR-010 SC-003 G 作者自查与修复留 reviews/self-G.md。内审、独审及跨专题失权检查记录在 reviews/b4.md。

## 批次 5 · 15H 原型与开发交接

- [x] T021 [P] [US3] FR-011 FR-003 FR-007 SC-004 H 在 prototype/index.html、prototype/style.css、prototype/app.js、prototype/scene.js 交付原创离线原型，覆盖五项核心动作、六种模式、双镜和样例音画。
- [x] T022 [P] [US5] FR-012 SC-001 SC-005 H 在 handoff.md、trace.csv 和 tests.md 交三树差异、开发任务、对照表、正反案例及未来实测方法。
- [x] T023 [US4] FR-011 SC-003 SC-004 H 以 proof/browser.md、proof/walk.js 保留宽窄屏、键盘、拒绝与恢复的实际操作和观察。
- [x] T024 [US5] FR-011 FR-012 SC-001 SC-005 H 作者自查与修复见 reviews/self-H.md。主会话做整包查漏和变更核差，交 README.md、proof/check.md、proof/verify.py，独审与联审意见存 reviews/b5.md。

## 批次 6 · 接手与总验收

- [x] T025 [US5] FR-012 SC-005 主会话按同版清单组织六岗独立接手，保留问题、修复与复验，见 reviews/takeover.md。
- [x] T026 [US5] FR-012 SC-001 SC-002 SC-003 SC-004 SC-005 非作者核对全部适用判据及历史负例，主会话存 reviews/global.md 与 reviews/b6.md。未通过回到责任人，重验同版整包。

## Dependencies & Execution Order

T001、T002 可并行。A 合入样例后自查、内审、独审，T004 通过才进批次 2。T005→T007 与 T006→T008 并行，T009 合审。D、E、F 分线各自先制作后自查，T016 联审。T017～019 并行后由 T020 联审。T021 与 T022 并行，再 T023→T024。T025→T026 复核冻结包。同一人在不同任务中不能审自己参与编写或修复的成果。所有意见按轮次保留。

## Implementation Strategy

每批先演算一条跨专题路径，从空会话走到实际可见结果，核实下游能拿到所需输入再扩展。上游变化时列出连带失效的交付物。使用同一批次证据修订和回溯，修订后已留证的历史版本不覆盖。最后保留用户验收和框架签收的真实状态。

<!-- SpecFlow:AOE15:r1:begin -->
## 评审任务 · AOE15
实施范围　T001、T002、T003、T004、T005、T006、T007、T008、T009、T010、T011、T012、T013、T014、T015、T016、T017、T018、T019、T020、T021、T022、T023、T024、T025、T026
- [x] SF-S1 评审 15A 理想状态与需求
- [x] SF-S2 评审 15B 与 15C 产品及引擎
- [x] SF-S3 评审 15D 至 15F 播放、场景与视听
- [x] SF-S4 评审 15G 扩展与消费
- [x] SF-S5 评审 15H 原型与交接
- [x] SF-S6 评审 六岗接手与全局复审
- [x] SF-FINAL 第 21 轮全局复审
<!-- SpecFlow:AOE15:r1:end -->
