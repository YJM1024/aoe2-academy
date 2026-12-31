# H　跨模块调用与验收接口

016 r1 · T016 · [开发顺序](../handoff.md) · [交换样例复算](../tests.md)

## 1　一次提交携带什么

这里规定逻辑操作。进程内调用、队列消息或网络请求均须得到同一个业务结果。A 管记录语义，B、C 管值与问题，D、E 管运行，F、G 管变更。下表的操作名是接入方可依赖的语义名，工作台已有命令仍沿用原名。一个操作不要求一个服务或一个页面。

**请求。** 传输层先得到经验证的调用主体、有效工作区和服务身份。对每一操作传 `interface=analysis.1`、`op`、`scope`、`target[]`、`body`。变更另必填 `op_id` 和 `expected[]`。op、op_id 是非空 Key。target 是有序固定 Ref 列表，除初建和目录枚举外非空。expected 是所有被修改头的前件 Ref，初建为空且断言业务键不存在。新建关联件应锁父件和资格，不能把只读输入当待修改件。多域切换先按 G 冻结同组的全部前件。body 是下表指定的有类型参数，未列的可选量按所属专题解释。请求提交键、尝试号与投递号分开。任务的首次受理用 request_key 作该操作号，批次用 batch_key。相同操作号的重投保留同一含义。

- 输入逐层校验。先验身份和现权，再验接口、记录头、固定引用及范围，再核预期前件和业务前提。原请求已受理时先验现权和原意，回原处置及获准读取的当前进度，不重做前件比较后再执行一次。同号异义拒绝。禁止把调用人写进请求体来冒充另一个审查者。试算、研究、正式三种用途有各自的当前许可。
- 固定引用遵守 [core.json](core.json) 的 header、types、identity 和 keyRules。Scope 必含 namespace、purpose、audience、evidenceKind、grant、domain、members、axes。其余字段按 [A §2](../data-model.md#scope)。选当前版仅为入口便捷方式，指针解析后密封固定版。所有签件用实际 Ref 和来源摘要，不按展示短号、截图、当前默认值或下游自报的“已通过”判定。
- **回执。** 有权响应统一为 `{op, disposition, refs[], checks[], body}`，写入加原 op_id。disposition 取 ACCEPTED（已持久受理，仍需查进度）、APPLIED（该动作已提交）、RETURNED（只读返回）、REJECTED（未批准此动作）。refs 为本次可见固定引用，checks 为 A.Check 列表。REJECTED 另给 A.Rejection，含代码、允许显示的路径与相关件、动作、是否可原样重试。业务未知、任务部分成功、评测判负均可有成功受理回执。无权读取仅返回 `RESTRICTED`，不返回这些集合、数量、是否存在或可区分的分支。
- **并发。** D 受理去重和操作账覆盖全部可重投写入。确认写入后才能 ack。写状态、资格、出向依赖与待投递动作在各自提交点原子可见，异步投递按来源事件和接收方去重。外部调用不承诺同事务。返回途中断先按已授权请求域和原操作号查回执。未核实远端状态时不得因本地无回执重发。读资格始终实时取交集，历史快照不能延长使用权。

## 2　从定义到使用

下表 T 为 target 指向的对象，括号里的资料是参数和输出的权威定义。表内“至多一”之外的集合数量以内层签名为准。所有尝试记录成功、失败与未触发去向。

| 操作及写方 | T 与 body | 提交点、输出或阻断 |
|---|---|---|
| catalog.check / catalog.commit 目录方 | 定义批，定义记录+、正反测试和变更来源。[A 登记](../data-model.md#identity)，[B 特征](../features.md) | check 只产断点、受影响项与修正动作。commit 同批解析引用和校验后原子提交草案与引用索引。非法单位、用途或环整批拒绝。不会切换生效清单 |
| view.issue 生产者 | 已验 InputView 与 DeliveryContract、来源快照、记录、查询、授权和可交投影 | 签 Delivery，完整校验包件、空查、反证、缺口与替代关系。只转已准项。无业务实例也需逐跳签发。缺件隔离，不向下层开放读取 |
| analysis.preview 计划器 | 目标主体、层、场景、问题模式、模板范围、预算及获准输入。[C](../templates.md)，[例](templates.json) | 只读返回五组计划投影或失败路径。没有正式任务时不写 N21、Read、N24，不下单。预览不得当运行许可 |
| analysis.submit / batch.submit 受理器 | N23 目标和请求，或 ER03 冻结项与目录水位。[D 记录](../runtime.md#records)，[例](runtime.json) | 返回任务或批次引用。正式受理和入队后重验并冻结每主体计划，转运行。非法点选留拒绝，零对象只给枚举回执 |
| run.step / call.record 调度器、获准发送和核账服务 | 工作单、租约、调用路径与预算。回执带尝试和发送标识、原件、分项、用量、费用凭据。[E](../executors.md)，[例](executors.json) | 按 D 记 N24，实发才记真实 N25。逐件核响应与证据，分开提交业务资格和 ER04。未知账单冻结重发，异额锁费用域。伪引用不能进 N22 |
| run.control 发起方、值班方 | 任务或运行，动作暂停、取消、续办或换版，原因及必要新许可 | [按检查点](../runtime.md#recovery)核原件、工作单与实际完成项。停止新发不抹在途。已取消或预算契约变动按 D 新建关联任务或修订，旧运行不改写 |
| result.read / result.trace 消费者 | 指定结果或问题分支、用途、查询方向、合法字段、视角、时刻和范围 | 返回 N22、Value、依据或允许的状态与待办。按 [Read 和 Trace](../data-model.md#reads) 区分实际输入、未进分支及同值换证。追溯可到获准原件，不能据此扩充模型输入 |
| finding.ingest / change.propose 监控、研究 | 检测投递或组水位、N26 与机会清单、最小差异、用途、预算和反例。[F](../evolution.md)，[例](evolution.json) | 追加发现和处置，复投不增根。封存 63、64 和接触历史。退回补证、拆并、限域或否决均留理由。日常执行无切换权 |
| freeze_review 及评审决定 W09 | 两版、用途、协议、整组分区、盲题、独立票和仲裁。[G](../release.md#protocol) | 独立参考与两臂结果，评测 68 与逐用途 N27。缺独立性或门槛不齐不发准入决定。原审查人与改件人不可互代 |
| release_impact / freeze_release_plan / decide_scope W10 | 七类入口之一、版本差异、切片、水位、预算和前件。[重算](../release.md#rebuild) | 先返回影响预览，再固化独立授权。试算只准该范围的两路 ER03，不能产生发布指针 |
| reconcile_rebuild / 切换与回退 W10 | 两批、目标及实际影响、正反索引、核差报告、审议与生效许可、旧指针组。[发布](../release.md#switch)，[例](release.json) | 两路都完成才核差。零差还须重核权、版本和前件。成功 N28 同组切换，失败不改当前。回退按新事件重验目标。收到、实读、采用留独立凭据 |

**分页和续读。** 目录按 kind、id、revision 排，同一运行按分片、调用路径、尝试号、输出和记录 Ref 排，发布按域与事件序号排。其余列表以相应业务键和固定 Ref 决胜。查询提供正整数页长，不超过服务在本次会话声明的上限。首屏返回经裁剪的 items、snapshot 和可选 next，服务保存或校验续读凭据绑定的主体、授权代次、查询、快照、水位、排序和上一完整键。无下一页省略 next。换筛选、授权、快照不可沿用旧游标。过期或前件失效须重开，失权只回受限。用户界面遍历到末页不能替代 Search 的分片完整性证明。

## 3　接一条请求

以下是**字段投影**，按固定样例绑定，不能作为未经补全的签发包。T 与本次范围里的 P12 为同一实例，清单和主体短名分别解析为 Manifest、Instance 的固定引用。主体与视图等前提见 [B 输入](features.json) 和 [C 的 request](templates.json)。身份、角色、清单和事实修订均由演练台预绑定。两条响应分别表示受理成功和完成后另读结果。

```json
{"interface":"analysis.1","op":"analysis.submit","op_id":"q17","target":["P12"],"expected":[],"scope":{"root":"J1","segment":"base","purpose":"REPLAY","observer":"P1","clock":"game-ms","cutoff":20000,"window":[0,20000],"manifest":"A17","evidenceKind":"SIMULATED"},"body":{"level":"Lpair","scene":"analysis","mode":"FULL","templates":[],"budget":[{"unit":"WORK","max":7}]}}
```

```json
{"op":"analysis.submit","op_id":"q17","disposition":"ACCEPTED","refs":["t1"],"checks":[],"body":{"requested":"A17"}}
```

```json
{"op":"result.read","disposition":"RETURNED","refs":["run17"],"checks":[],"body":{"branches":[{"dimension":"full","status":"KNOWN","overlap_ms":5000,"busy_ms":17000,"facility_ms":22000},{"dimension":"local","status":"KNOWN","local_ms":3000,"clipped":[[5000,6000],[8000,10000]]}]}}
```

同一请求键改预算为 6，且调用者仍有权看原请求。下例拒绝对旧请求的改写。新意图应另立请求，绑定原任务作为来由。检查过但未展示的上下文按内层凭据回查。

```json
{"op":"analysis.submit","op_id":"q17","disposition":"REJECTED","refs":[],"checks":[],"body":{},"rejection":{"code":"REVISION_CONFLICT","path":"/body/budget/0/max","related":["t1"],"action":"NEW_REQUEST","retryable":false}}
```

若改问“玩家当时有无机会获知威胁”，需要实际送达及截止证据，不能沿用上例 REPLAY 下的统计判断。若改看 A18，先重验未变六值，局部两值与交付另出。若要让新解释成为日常方案，另走 PF1、GP1、重算与发布。三个请求的授权、实际读入与验收条件各自独立。
