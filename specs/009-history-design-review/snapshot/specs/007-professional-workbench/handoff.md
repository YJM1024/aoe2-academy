# 14G　专业工作台开发交接

007 · r1 · [US5 / FR-10 / SC-01、04](spec.md) · [T013](tasks.md)　｜　[上游更新](upstream.md) · [三树差异](trees.csv) · [验收用例](tests.md) · [离线操作](prototype/index.html)

**接手结论。** 后续获准开发后，四组可凭本包并行做页面、服务、存储和回归测试。先用合成材料走通两条链，每条链各有一处必须拦下的错误。研究 R 应拒发「窗内实启就赢」。勘误 C 应拒绝缺索引的切换，即使界面上的数值都正确。真实双塔供给须逐项确认。必要依赖未闭合时保留 SC-04 阻断，不签整体。本次只交设计与离线样片，未授权接入、执行付费任务或发布。

## 1　从同一版材料开始

1. 在 `specs/007-professional-workbench/` 打开[原题](cases.md)，先写下预期、失败后应保持的状态和恢复入口。按[职责](domain.md)取任务号。无前缀的 W 属 14，`13.W04` 是补丁字段，`14.W04` 是透视分析。在 `trees.csv` 按「细项ID」前缀如 `W04.` 取全组，用「实体」「功能」「技术」列回查原树，多值以 `|` 分隔。树的调整均为提案。
2. 在[第十三阶段交接](../../outputs/design-pilot/kpx-01/13/0002/out/handoff.md)核来处，按[产品页表](product.md)查落点、字段、返回。打开[样片](prototype/index.html)，以 [browser.md](proof/browser.md) 的操作与截图对照。壳、首页和历史见 [app.js](prototype/app.js)，研究见 [research.js](prototype/research.js)，编审见 [editor.js](prototype/editor.js)，治理见 [governance.js](prototype/governance.js)。模拟身份、演示按钮和本地状态只能验证交互。业务权限和操作全集按下列契约落实。
3. [公共契约](foundation.md)定身份和可见性。模块文档定业务判据。[服务 §2、§6](services.md)与 [API v1](contracts/api.json) 定线上字段、跨人交接及回执，[存储 §1–5](storage.md) 与 [SQLite user_version 1](contracts/schema.sql) 定写入和迁移。特别注意 §6 补入的标准建批审批、知识切片和具名产物找回。页面缩写不可直接用作报文。若同一条件在这些材料中会产生不同业务结果，记录版本和最小冲突输入，退回对应专题，禁止自行选一套放行。
4. 按[复验入口](quickstart.md)保留仓库相对路径，在本目录用 Python 3.12 普通模式执行以下只读核验。将各批摘要与 [reviews/](reviews/) 对应批次及 `proof/check.md` 全包记录比对。第 4 批初审记录保留在 `reviews/b4.md`，本次修订取 `reviews/b4-retest.md` 与 [browser.md](proof/browser.md) 的同版记录，分别核对批次及原型摘要。替换任一交付件后重新核对适用的整包记录，旧截图、旧票或其他版通过记录不得拼入本版。

```sh
python3 -B proof/identify.py all
python3 -B proof/verify.py
```

`identify.py` 一次输出所选文件的合并摘要，单批比对只传对应批号。批 5 含本交接、测试、三树与上游更新，终审记录另查。[总检查](proof/verify.py)另算接手包摘要、核对题号与接口、[重算上游基线与 r23 复审集](proof/upstream.py)并验合成样本。其存储检查只验内存库部分约束，浏览器检查只核存档。迁移和发布另按 [storage.md §6](storage.md) 复演，双宽重演按 [browser.md](proof/browser.md) 在独立副本执行，避免覆盖原始记录。

## 2　四组的第一项工作

|交付方|输入与实现任务|交给下一方的可验结果|
|---|---|---|
|前端|按[交互](interaction.md)与[视觉](visual.md)用 React、TypeScript 实现 `/work/:space/Wxx` 和四入口适配。地址只可另带一次性 `handoff_key`。分开页签、编辑、选择、面板与比较状态。按字典构造请求、解码裁剪后的投影，保存获准布局与恢复位置|在 1440×900、390×844 上交键盘操作、焦点、请求先后与状态变化记录。后退不重发命令，慢响应不能覆盖新意图。换空间或失权清各签内容、历史、辅助文字、计数和下载。QA-UI、QA-W01|
|后端|按 [services.md §1–5](services.md) 用 Go、`net/http` 实现四路，先跑 `common.examples` 的认领、争版及丢包查账。Session、Policy 求实际人和许可交集，Navigation 签发定位，Reader 先裁权再查，Writer 统一提交。Worker、Ledger、Publisher、Delivery 分别管执行、账、切换、投递|交可复放的请求、合法响应与拒绝、回执和审计对应表。证明两个独立意图争同一前版仅一笔成功，超时查账不会重派。作业受理、完成、生效、送达和实读可分别查询。QA-API、QA-W03、QA-W10、QA-W11|
|数据|在独立空库按 [DDL](contracts/schema.sql) 建库，逐连接核外键和递归触发器，权威库单写。实现精确修订、来源、分片、索引、查空记录与迁移。大件隔离预装，核清单及水位后才挂接。用 Parquet 明细和独立只读计算核对贡献|交从每个业务键到原件、65 依据、66 实读的双向清单和缺口。逻辑迁移只在断流影子库回填历史，装齐在线触发器再复跑拒绝题、追平增量。封写比对版本链、未决意图、账、禁止线及发布向量，双向核差不清零不切写。QA-DB、QA-W02、QA-W04、QA-PERF|
|测试|从[原题](cases.md)与[样本](proof/sample.json)独立算预期，按[测试册](tests.md)逐细项做正例、单一变因反例、恢复。分开样片观察、报文与 SQL 验算、真实运行三类证据|交 QA-W01 至 QA-W11、QA-R、QA-C 及专项记录。每项有版号、身份与目的、输入、预期、实得、拒绝前后副作用、复验材料。按 QA-X 交独立接手结论，缺证标未验|

**接线顺序。** 下列顺序处理模块间的相互依赖，页面与测试可用同版样本先行。

1. **共同入口。** W11 的成员、许可、禁止线、审计与 W01 的视图、责任单、回程先行。把 W09 的 N26 受理与 W10 的范围审批接到 W01，先验同人换岗、双领单、旧回程和撤权。
2. **固定输入。** 并行做 W02 入库与 W04 协议、W06 带版规则读取、W08 既有清单读取。用明确标为合成的同版规则与清单测试。无合法分析基线只许隔离校准。W03 先接 W11 预算及 W10 标准预览审批，再接批次执行、恢复和结果复用。
3. **形成候选。** R 用 W03 结果接 W04 格子、W05 前缀和 W07 编审。C 从 N26 接 W06 勘误、W08 配置变更。两路都需 W09 的材料核对、独立决定及 W07 的用途反查。W08 引入知识前先取得逐件决定，更新清单后重评该版。
4. **共同切换。** W10 的重算计划接 W03 双路执行，待核差通过再冻结实物，W09 逐行终审。接 W10 生效、补投、恢复和 W11 对账，最后由原消费页独立读回。另做 [reliability.md §2–5](reliability.md) 的负载、S4 冷开、断连及灾备验证。

## 3　按模块分工与解除依赖

以下中列可用契约与合成数据实施。操作码只列入口，完整清单按 `operations[*].module` 取，逐项读 `path / target / permission / in / out / rule` 并展开 `types`。表名是关键核查点，正文及精确修订统一见 `entity → revision → body_store`。右列是接入实物的必要证据和失败时的处置，不表示已具备。

|页面、规则、用例|前端动作 → 服务入口 → 数据核查|真实接入前由谁交什么，缺件如何处理|
|---|---|---|
|[W01 首页](product.md) · QA-W01|个人队列、分派与补件、布局及回跳 → `work_items`、`claim`、`open_handoff` → `work_item`、`view_context`|13 入口方与身份方给同版来源锚、会话与实际人映射。各自返原位，旧锚失效只返合法列表。无权清屏|
|[W02 比赛与数据](intake.md) · QA-W02|来源隔离、同席筛选、判重及冻结 → `preview_import`、`resolve_match`、`freeze_sample` → `source_index`、`seat_index`、`sample_group`、`sample_version`|来源方与比赛侧交授权原件、构建、时基、开局与席位校准、缺轨和赛前分来源。异视角不加局，错构建隔离。评分不明仅停相应分层|
|[W03 分析任务](jobs.md) · QA-W03|预估、审批、排队与恢复 → `job_preview`、`submit_batch`、`job_control_preview`、`job_attempts` → `batch`、`item_history`、`attempt`、`dimension_result`|执行方交模板、执行器、实际输入、检查点、租约、产物及失败回执。故意迟交过期成功须隔离，已成项不重派。无必要执行能力禁派|
|[W04 专业分析](analysis.md) · QA-W04|同版透视、图、贡献、保存和导出 → `research_cells`、`research_rows`、`research_trace`、`export_research` → `contribution`、`cell_member`|比赛与战术侧给资格、行动、独立结算、初读全表与原证。按实际选用键核单位、同席、共同有效窗和缺段。缺结算只停对应终点，初读不齐停正式总体|
|[W05 战术研究](tactics.md) · QA-W05|分类、相似、聚类、反例及变体 → `lock_tactic_prefix`、`tactic_discovery`、`submit_tactic_proposal` → `point_map`、`edge`|战术侧交相邻包、L3 机会与承诺映射、退出与出产依据。验未行动窗口、只改结算及 B11 混编反例。仅实启不能判替代，未验变体留候选|
|[W06 Wiki](wiki.md) · QA-W06|批导、校勘、边界及冲突 → `wiki_diff`、`wiki_validate`、`wiki_inspect`、`wiki_submit` → `wiki_row`、`member`|规则方交原件位置、构建与配置、效果次序、字段单位、六读端口适配及检验导出。错版整组不送，同刻先后未知保留分支。无命中轨只给规则推导|
|[W07 知识](knowledge.md)及[验证](verification.md) · QA-W07|K/P/X、案例、切片与逐件送审 → `freeze_knowledge_slice`、`submit_knowledge`、`knowledge_consumers` → `required_review`、`assessment_package`、`content_reviews`|知识侧与 M、L 逐消费键对版，包括不经 L 的 M 输入。提供独立根、切片、用途和实读。缺独立组不得签实局验证。换件封旧票，图谱、复盘、教学逐端复核|
|[W08 分析体系](catalog.md) · QA-W08|层级、策略、模板、特征、试跑历史及影响 → `catalog_graph`、`catalog_run`、`catalog_check`、`catalog_impact` → `feature_value`、`edge`、`scan`|三塔与执行方给定义到实际分支、数值、输入输出、耗时和费用的对应关系。验删证、旧查空与水位。未跑标未运行，缺必需键关闭相应执行|
|[W09 质量复核](quality.md) · QA-W09|问题、盲标、仲裁与审核 → `report_finding`、`freeze_review`、`seal_label`、`evaluate_pair`、`decide_review` → `finding_root`、`exposure`、`sealed_label`、`decision`|独立评测方交含未扫与空窗的抽样框、未曝光组、两票、基线及候选实际运行。污染组退出独验。缺可比版本或参考不得签 68 通过|
|[W10 发布重算](release.md) · QA-W10|影响、审批、核差、切换、补投与回退 → `release_impact`、`decide_scope`、`reconcile_rebuild`、`commit_release` → `rebuild_output`、`release_head`、`delivery`、`consumer_read`|执行方交双路完整产物和索引，消费方交逐端实读与采用凭据。缺一槽不切，失权目标拒退，无实读显示未证实|
|[W11 运营权限](operations.md) · QA-W11|成员、撤权、本人导出与删除、审计用量 → `preview_access`、`revoke_access`、`disposition_status`、`usage_report` → `access_grant`、`prohibition`、`managed_copy`、`cost_entry`|身份、存储与计量方交授权链、实际副本清单、原发送与可信分录。只续 ER07 失败件，未知账待核。W02 另供 30、60 分钟两组，按 S4 各自验冷开|

**供给的核定方法。** 先读[上游更新](upstream.md)，[首批供给核查](proof/supply.md)保留当时的取证范围。[003 r22](../003-design-pyramids/tactical-redesign/reviews.md#r22) 已归并负责人认可的 r21 L0 深化 A，限通用设计和静态演算。按第五批首次取件时点 22:24，[r23 T110 的 B](../003-design-pyramids/tactical-redesign/L0-complete/B/README.md) 可供 W02、W08 参考，当时尚未计入 T111–115。23:21 已核 r23 全局修订组合 c4915c4c，按[增量](upstream.md)使用 256 特征、648 条边及 13 层计算，等待其负责人评审。既有两局和 01395 局部演算均不能证实新版转兵、未采用机会及跨塔输出可用。13/0002 按候选做可替换的入口适配，正式绑定前核准版本。

按选定用途列「生产键与修订 → 消费键与修订」，逐项附必需或条件分支、类型与单位、构建、原局与主体、时窗端点、可知截止、实物与依据、许可、缺证返回及核对人。比赛侧确认 I01–11 实用输入及额外直供 K 的键，战术侧确认相邻转换和初读，知识侧核实际消费。按同版正例、反例、缺证、撤销与恢复逐一独验。明确返回未知只验降级。按分支判断阻断，不要求每次任务取全目录。核实材料与未解除项交 [T014、T015](tasks.md) 统一裁定。

## 4　跨团队联调

### 四路共用的验收步骤

1. 在 `/v1/workspaces/{space_id}` 下以 POST 调 `/views`，传 `tab_id、epoch、request_id、page、purpose`，来程或回程键最多一个。后续三路带视图返回的 `view_key、scope_generation、release_generation`，每次另取请求号。`/queries` 加 `query、input`，列表根带 `limit、cursor`，首屏游标为 null，续页固定快照、条件和页长。换人交接时不传视图、游标、预览密钥或他人回执。普通单由接手人在本人 W01 认领后取获准的 `subject_ref`。
2. `/commands` 对 `action、target、expected_revision、purpose、input` 五项按 [services.md §5](services.md) 规范编码计算 `payload_hash`，另带 `operation_key、dispatch_generation`。首代为 1。新建核父修订及前版 0，更新核目标修订、前版和当前版。空间由路径限定，Ref 只有 `kind,id,revision`。SQL 的 `rid` 不对外给出，也不代表修订先后。Writer 在短事务内重验原许可、现权和前序，写修订、回执、审计及待发，外部执行在事务外。
3. 202 仅表示已受理。遇超时或写入 503，原调用者以原动作、操作键、摘要和递交代次查 `/receipts`。`unconfirmed` 等待对账，仅 `not_accepted` 可用 `next_dispatch_generation` 原键原文再递交。已受理查原号及可见的 `artifacts`。重放命令若只回 `receipt_only=true`，不期待业务输出。更换业务内容另立意图。
4. 400 修输入。409 按码分别重开视图、重取锚页、比对前版或核对原意图。422 依原因补件、重开或缩域重估。读取 503 等待重查。404 对越域、无权和不存在同报不可用。撤权先封受影响的读写和展示，再清副本，旧响应、历史、补投和备份均不能绕过。按 QA-API 比对错误体和无意外副作用。

**盲标单不返回 `subject_ref`。** 按[服务 §3](services.md)，W01 各入口只给本轮不透明的 `work_item` 引用、乱序 `code`、本人可见阶段 `state`、`blind=true` 和允许条件 `allowed`。列表省略总数，拒绝反推来源的筛选。换人重核实际人、别名、独立性和组曝光。仅转本人 W09，以本人的单为父 `open_blind`，原子登记接触后用返回的 `blind_session` 作为 `session_ref` 查 `blind_prompt`。错轮、超期、已封或资格失效均拒读。

### R　低档对乙的分子如何回到同一个格子

**起点。** 从 13.M07 新建研究进 W01。研究负责人 `freeze_protocol` 锁 N19，数据管理员按[样本](proof/sample.json) 第一批核 12 件、11 局、10 局 B1、8 个合格窗，`freeze_sample` 取发现用途 N20。核 W06 规则与 W08 清单 64。W03 用 `run_mode=standard` 取预览，`request_job_approval` 交审批单，独立审批人用 `job_approval` 和 `job_items` 核原预览并 `decide_scope`。分析师查回仍可执行的批准号，以该预览为父 `submit_batch`。待 `job_items` 核实 N21、N22 和必要初读后取数。

**查格与回程。** W04 以项目、64、N19、N20、ER03 和 `spec` 查询 `research_cells`，保留 `result_ref` 与原格查询的 `snapshot_id`。已证实启率 3/7，覆盖 7/8。低档对乙为 1/1，另 1 未知。

- `research_rows` 用该结果、格键和 `part=numerator` 取 R03。数据侧按协议、原局、主体和机会修订组成 `contribution_key`，核 `cell_member` 的分支。取分母时应包括分子。切到覆盖率分母时 R04 也应在内。
- `research_trace` 加该贡献键与目标页，核 13.M05 战术点、原子行为及 13.M04 本人原轨。R03-A 的 e3 在 1223000 ms，距入城 1103000 ms 恰好 120000 ms。不能以同号异局、发令或他席轨道替代。
- 需要返回时另查 `open_handoff`，传首跳 `source=result_ref`、末跳 `focus_ref`、同一 `to` 及获准目标 `purpose`。本例查看已证实的实际启动时刻，选 `route=actual`，回原事件用 original，一般下钻或转 W05 用 forward。用 `trace_snapshot_id` 指向这次 `research_trace` 的响应快照，`position.snapshot_id` 指向原 `research_cells` 的快照，附原页起游标、排序、`row_key=cell_key`、`column=metric_code`、偏移、焦点、面板及原路径。
- `research_trace` 的逐跳记录不提供完整 `W01Window`，客户端在上述请求中省略 `window`。服务从冻结轨迹还原获准证据窗，逐跳重验同局、主体、21、按需的 35、视角、轨道、端点和可知截止。R03 的资格截止于入城时刻 t，查看实际启动要另验执行窗，不能把资格截止推至 t＋120000 ms。若另传 `window`，须含全部必填字段且与服务解出的窗口逐项一致，冲突拒绝。禁止从可见片段拼造窗口。缺轨或无法唯一解窗时拒签。补轨后核新来源修订，另算受影响结果，再取格子与轨迹两份新快照，禁止拼接旧版。
- 轨迹自带的单向键无法承诺返回。目标视图兑换 `open_handoff` 签发的来程键，返回时原签以 `anchor.return_key` 开视图，核原格、原分支与焦点。锚丢失且列表仍可读则 `anchor_lost`，撤权则清屏拒读。

**覆盖率不能照搬实启率的未知分支。** 覆盖率判据本身在八窗均可判定。R04 行动无反馈，在覆盖率格只记分母，在实启率格才记未知。仅筛 R04 时，覆盖率为 0/1，实启率无可判值。按[服务 §4](services.md)分别核响应头与各格、查询和导出的贡献，不重复计数。

**空账号首次进入。** 使用有权工作空间打开视图，无来处时用 `select_objects` 选已获准的分析清单 64。可先 `projects` 选项目，再按用途和项目查 N19、N20 的精确修订。查询权限不自动给予分析、重算或发布权限。无候选时显示空态与获准的下一步。禁止把别人的回执号、录屏中的编号或默认最新版当作输入。

**已存私稿。** W05 与 W08 按当前访问者可见的对象查本人已存版本，再用 `load_tactic_proposal` 或 `catalog_check` 恢复。W06、W07 按本人获准的 `work_detail` 取当前责任单下本人的稿件引用，再用 `wiki_inspect` 和 `knowledge_detail` 恢复已存输入及基版。换人不能接管私人草稿，送审材料按另一条授权链读取。前版有变先比对，遇撤权停止读取。

**重新登录。** 本人通过 projects 的最近项目取 resume_ref，以该引用同时作 source 和 focus_ref 走 resume。服务恢复重新核权的位置。另从本人可见的项目用 `project_saves` 分页查询，按返回的 saved_ref 调 `load_research`。同名条件与结果用模式、保存时间和精确修订区分。撤权时拒读，不取上次会话的键、游标或本地内容。

**分开两个协议。** W05 以 N20 为父，`lock_tactic_prefix` 传完整 N22 或冻结的 `research_result_ref`，二选一。原闭窗止于 120000 ms，R06 在窗内未启动。另立探索 N19、N20，以 120001 ms 为截止重取全部八窗并另锁前缀，隐藏结算研究 R06 迟启变体。只留发现线索，不回填原题。

**交件。** 对每个协议单独 `save_tactic_proposal` 得稿件和导出 19，丢包可查 `artifacts.material_ref`。以稿为父带该导出 `submit_tactic_proposal`，W07 本人领单核 `subject_ref=material_ref`。隐藏时只核行动，不得送审含结算的全称句。W05 在原题显式揭晓终点，W07 编辑不继承该权限，另以本人身份在 `/views` 提交原题 prefix_ref、endpoint_ref 获准核实结算后，在原协议下按用途 `freeze_knowledge_slice` 另得 19，`save_knowledge` 分开频次句与全称句，`commit_knowledge` 后逐成员、切片和用途 `submit_knowledge`。W09 复核人按本人职责另验终点。要并读延长段，按[服务 §3](services.md)另开独立探索行动栏。W09 分开核成员与 `prepare_assessment` 所得报告，各以相应送审包为依据。获准揭晓后 R03 窗内实启仍负，驳回全称，教学零成功事件和零投递。只撤 R03 结算时停原反证，执行独立重核仍 3/7。另从原版撤 R01 整局，余 2/6。两次试验不得叠加。

### C　5000 毫秒的勘误如何到达原读者

**起点与冲突。** 13.W04 字段、13.M06 子句、13.K02 反例各经 13.S04 `report_finding`，同一发生根去重，三份定位分别保留。W01 交办，W06 复现，确认错误立即封相关用途，按[发布算例](release.md)记序 2 停用。甲乙从同一成员前版分别 `wiki_save` 本人草稿，各用 `wiki_validate` 的校验单查 `wiki_inspect`，取得各自的检验报告 19、候选摘要和有效预览。甲先 `wiki_submit`，原子追加成员修订及候选导出 19。乙仍按旧成员前版 `wiki_submit` 得 409 `version_conflict`，保留本人稿，逐字段比基版、甲版、乙稿，改用最新成员前版重存、重验、新键送审。W09 对实际候选开内容轮，以该候选为父、其独立检验报告为 `basis_ref`。换件须重审。

**四域同组。** W08 在同构建环境槽替换导出 19，保留其余定义。`catalog_save`、`catalog_check`、`catalog_freeze` 后主件为 63，另得候选 64，丢包查 `artifacts.candidate_ref`。W08、W07 沿声明、潜在依赖、实读及旧空查询核影响。W10 用 `release_impact` 列四个发布域。报告（`report`）和图谱（`graph`）各有规则导出 19、分析清单 64 两个渠道槽。每个用途分别核 `scope.inputs` 的 `environment_key`、64 对应环境槽与 19 的绑定、构建和分区，缺一禁切。`freeze_release_plan` 同组冻结四域前序、水位、边界、两路预算和共同上限。教学继续停用。

**建批与核差。** 独立审批人核计划并 `decide_scope`。获派分析师从 `release_status(section=plan)` 取批准号。W03 以同一 `recompute_ref`、`execution_mode=recompute` 分别预览 incremental 和 full，各用本路预览与同一批准号 `submit_batch`，不再申请标准审批。full 从冻结母集独立重建，禁历史计算缓存及增量索引。两批 completed 后以完成版批号 `reconcile_rebuild`。4999、5000 ms 各按建筑、单位核四格，13、7、13、7 变为 13、7、16、10 hp。≥15 的旧空查询只新增 5000 建筑，4999 建筑值同也换依据。

**先判明停在哪一步。** 按 [W03](jobs.md) 与[接口字典](contracts/api.json)选择恢复路径。

|观测结果|允许的后续操作|
|---|---|
|某路尚未完成，或两批完成后仅因断连中断|先查原回执。原批准仍有效且输入未变时仅续可恢复的欠项。两批已完成且无核差失败时，只续尚未完成的核差或发布步骤，不重算、不重复计费|
|两批已完成，核差报告 `passed=false`|漏旧空查边即使值同也禁切，停复用并报 W09。每个批准每路只能建一批，同一批准和两份完成批修订只产一份核差报告。保留失败报告，修正索引或算法后重做 `release_impact`，即使范围不变也须另立计划、重批范围和预算。需要扩围时用 expand 并带 `scope.prior_plan_ref`。用新批准另建两批，重建两路并重新核差，禁止覆盖旧报告或沿用旧批准补跑|
|核差通过，终审通过，仅切换时索引缺失|按下述序 3 故障处理。核实冻结实物、依据、水位和审签条件仍有效，恢复同版索引后复验并只续切换，不重复重算。若发现核差依据有误，封锁该组并按上行重批重建。换件须重冻重审|

**终审与切换。** 核差通过后按批准、完成批、输出定义和业务键唯一定位，待算项只取增量实物。分析用途另核同版 68。`freeze_release_bundle` 带同审批的合格 `diff_ref`。从 `release_status(section=items)` 取每行 `item_no` 和 `basis_ref`，W09 对报告 19、报告 64、图谱 19、图谱 64 逐行独审。独立发布者按行号交四份最新有效 N27 执行 `commit_release`。占序 3 后注入一侧索引缺失，确证失败才封该次尝试，无成功事件或投递，四域仍停在 2。补齐同版索引、复核权限、前序、批准和逐行决定后另键提交，序 4 以前序 2 共同恢复，教学仍停。

**切换响应丢失。** 同一集合可能多次尝试失败，禁止按最大序号、接收时间或集合号猜本次结果。

1. 原发起人按上文四元组查 `/receipts`。未受理无回执号，只有 `not_accepted` 可以按指定新代次重递原文。`unconfirmed` 继续对账。已受理取原 `receipt_id`，没有拿到成功事件引用也不能直接判失败。
2. 用原 `bundle_ref` 作 `subject_ref` 查 `release_status(section=events)`，在同一查询快照内翻完各页。仅当原调用主体与实际人均一致、原授权链及用途仍有效、当前仍可读本人回执和该事件行时，`rows[].events` 的 `W10Event` 逐行必带 `receipt_id`，含占序失败。其他获准看状态者看不到该号。按原号匹配四域各一行，核集合、行号、域和目标，再核四行同一个 `attempt_key`。同一集合的其他尝试另列。
3. 四域均成功则查生效与投递，禁止重切。四域均失败才按该次原因处理。另取同一集合的两次失败，回执号 rc3 和 rc4 各有四行。首个响应丢失时，按 rc3 只认该号下的四行与唯一尝试号，不能借 rc4 确认。拟切换、缺号、少行、重行、尝试号或状态不一致都停止后续提交，按现权查证。

**投递与回程。** 甲已确认、乙失败，只对仍获权的乙 `retry_delivery`。逐端分查生效、送达、实读和采用。三处各由本人按原定位回查，回程键失效则重开获准视图按原版重新定位。核获准历史 13 hp，另开当前版核 16 hp 和新依据，不改原答与旧判。受理人以 `record_finding` 解释处置，独立复验人核读回或持续禁用后才结案。

**回退另验。** 在 4 之上另批兼容版 5。重新审批与签审，合法退回以 `prior=5、rollback_to=4` 追加序 6。另从 5 撤去 4 独有来源，必须拒退，保留独立合法的 5 或继续封锁。序号仅为本题各域的简写，实际传成功事件 Ref。各分支均禁复活初版、倒改账目或以回退代替灾备。
