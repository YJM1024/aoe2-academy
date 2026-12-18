# L3-analysis · 十四组公共问题与选择判定

[总图](README.md) · [立点](L3.md) · [十四问](L3-analysis.md) · [专属分支](L3-types.md) · [特征索引](features.md) · [贯穿案例](cases.md)

[上位问题 T1](../pyramids/D09-tactics.md)在这里保留原号，命名空间为“L3 公共问题”，与技术树 T1 编号独立。每个候选点按 14 个槽逐项登记，包括不适用和缺证。每个选项可以有自己的子结果。下表是登记顺序，运行顺序见表后。T1.01、03–07 是立点必查程序分支，动机未决不应阻断已证选择。

| 问题与粒度 | 输入键或端口 | 方法、执行器与拒绝条件 | 输出键及值型 |
| --- | --- | --- | --- |
| <a id="t1-01"></a>**T1.01** 触发 · 观察者与独立信号 | `lead.signal` `lead.context` `cue.trigger` `cue.known` `cue.order` `event.occurrence` `obs.point` `ctx.rules` | E1＋E2 追到最早合格的可知 22/23，合并重传，保留并列刺激。先后不能证明哪个刺激导致选择 | `decision.triggers` 合格触发（引用集）<br>`decision.aware_ms` 可知起点（毫秒界） |
| <a id="t1-02"></a>**T1.02** 目标 · 一条可推翻解释 | `lead.question` `lead.context` `decision.info` `decision.commitment` `cue.location` `act.roles` `ctx.plan` `ctx.receipt` | E3 提互相竞争的目的及可区分观察，E2 核角色和证据。决策前仅用截止前已有承诺，未见实际行动仍可保留条件目标 | `decision.goals` 候选目标（34 引用组）<br>`decision.discriminators` 判别项（查询条件组） |
| <a id="t1-03"></a>**T1.03** 当时信息 · 每个事实 | `lead.context` `lead.gaps` `cue.channel` `vision.receipts` `vision.memory_last` `vision.lost` `obs.valid` `ctx.scope` | E1 按时间、作用域及有效期保留既知信号、最后记忆与缺口。过期消息不当成当前读数 | `decision.info` 冻结信息（引用集）<br>`decision.uncertain` 未知项（属性与原因） |
| <a id="t1-04"></a>**T1.04** 承诺约束 · 每个所有者和资源池 | `decision.info` `stock.at` `pop.free` `obj.owner` `obj.condition` `job.queue` `act.inputs` `act.spans` `state.ledger` `match.sides` `ctx.rules` | E1＋E2 只扣尚未反映在库存中的有效预留，分时检查单位、场地、队列和人口。所有权不清时不跨席合账 | `decision.free` 可支配量（分类向量）<br>`decision.locks` 独占及共享（对象和区间）<br>`decision.conflicts` 争用（主体与缺口量） |
| <a id="t1-05"></a>**T1.05** 截止 · 目标和备选路径 | `lead.horizon` `lead.options` `decision.aware_ms` `decision.info` `space.travel_bound` `space.reachable` `job.queue` `ctx.rules` | E1＋E2 先从独立失效条件取目标期限，再按串行及并行前置求耗时界并倒推。缺通路不可用直距确认 | `decision.deadline` 失效时刻（毫秒界）<br>`decision.duration` 完成耗时（毫秒界）<br>`decision.latest` 最晚发起（毫秒界） |
| <a id="t1-06"></a>**T1.06** 选项 · 同一机会下每项 33 | `lead.options` `lead.limits` `decision.free` `decision.locks` `decision.conflicts` `decision.info` `decision.duration` `decision.deadline` `decision.latest` `decision.aware_ms` `obs.valid` `state.research` `space.reachable` `opportunity.windows` `ctx.rules` `ctx.scope` `decision.uncertain` | E2 从同一父快照逐项核合法性、资源、执行者、路径和时限，输出可行、排除或待核。未穷尽时对余项保持开放 | `decision.slack_ms` 时间余量（毫秒闭界）<br>`decision.windows` 确实可选（区间及端点）<br>`decision.options` 选项裁决（33 引用、状态与理由）<br>`decision.ready_ms` 最早可行动（毫秒界） |
| <a id="t1-07"></a>**T1.07** 实际选择 · 一次承诺 | `lead.question` `lead.opportunity` `decision.options` `act.chain` `act.progress` `act.terminal` `act.transitions` `act.inputs` `action.order_ms` `action.start_ms` `action.products` `opportunity.response` `track.coverage` `ctx.proof` | E1＋E2 按主体、目标、时限和等效动作关联尝试、执行、改变及结果。核主动替代与未响应的差别，空集须查完整性 | `decision.chosen` 已选（33 子集）<br>`decision.commitment` 实际承诺（任务根、投入与时段）<br>`decision.response` 响应（分类与证据） |
| <a id="t1-08"></a>**T1.08** 预期 · 假设与选项 | `decision.goals` `decision.options` `decision.info` `decision.windows` `ctx.rules` `ctx.scope` `ctx.plan` `ctx.receipt` | E3 提条件预测，E2 冻结可观察目标、阈值、作用窗和否决条件。重建只作条件推演，不冒充当时真实预测 | `decision.forecast` 条件预期（34 引用）<br>`decision.test` 预定判据（目标量、窗口与阈值） |
| <a id="t1-09"></a>**T1.09** 增量成本 · 实际与可行备选 | `decision.options` `decision.commitment` `act.inputs` `act.spans` `state.ledger` `effort.worker_ms` `ctx.rules` | E1 按贡献去重，扣已证退款。与同范围可行替代逐维相减，另列实际与条件估算。缺备选不填差额 | `decision.paid` 实付（分类资源量）<br>`decision.occupied` 占用（人或设施毫秒）<br>`decision.increment` 增量（同单位向量或界） |
| <a id="t1-10"></a>**T1.10** 风险与可逆性 · 每个分支 | `decision.options` `decision.locks` `decision.info` `space.threat` `space.reachable` `space.travel_bound` `act.spans` `ctx.rules` | E2 分开暴露、退出路径、不可退支出与恢复界，取首个规则明确不可逆锚。缺对照不能估胜率 | `decision.exposure` 暴露（区间集）<br>`decision.irreversible` 不可逆点（时刻界与条件）<br>`decision.loss_bound` 潜在损失（分项界） |
| <a id="t1-11"></a>**T1.11** 执行偏差 · 每个承诺 | `decision.commitment` `decision.chosen` `decision.test` `act.progress` `act.terminal` `act.transitions` `action.delay_ms` `action.start_bound` `ctx.proof` | E1 核同对象计划与下令、实际开始、终态和改派。没有可证计划只给操作延迟。E2 另核是否达到事先声明的目标 | `decision.execution` 执行阶段（尝试及终态）<br>`decision.deviation` 偏差（毫秒界与差异项）<br>`decision.attainment` 目标达成（逐条件枚举） |
| <a id="t1-12"></a>**T1.12** 实测后果 · 作用对象和窗口 | `decision.test` `decision.execution` `decision.attainment` `resource.stops` `resource.options` `gather.change` `fight.losses` `prod.completed` `team.effects` `phase.interference` `obs.valid` `ctx.proof` | E1＋E2 按预定窗对齐前后读数、对手反应、替代点和同时干扰。未达标也查实际结果。后效缺测不能填零 | `decision.effect` 观测变化（带单位的分项差）<br>`decision.response_other` 对手反应（引用组）<br>`decision.interference` 干扰与缺口（证据组） |
| <a id="t1-13"></a>**T1.13** 竞争解释 · 同一命题组 | `decision.goals` `decision.discriminators` `decision.info` `decision.execution` `decision.effect` `decision.interference` `decision.forecast` `ctx.receipt` `ctx.scope` `decision.deviation` `decision.exposure` `decision.irreversible` `decision.loss_bound` | E3 主张与反例配对，E2 核可知性、数值及排除条件。证据充分但关键分歧未解才可 E4。按阶段保存，不用胜负消歧 | `decision.challenge` 竞争解释（34 引用组）<br>`decision.need` 最小补证（对象、字段与窗口） |
| <a id="t1-14"></a>**T1.14** 重评信号 · 每条判断 | `decision.challenge` `decision.need` `decision.options` `decision.response` `decision.test` `decision.effect` `ctx.proof` `ctx.review` | E2 把关键假设、相反证据、授权和规则变化绑定到依赖。记录重查范围，禁止把将来未触发算作已证明 | `decision.recheck` 重评条件（谓词与66引用）<br>`decision.impact` 重查范围（对象及问题集） |

## 1　按时点分开运行

1. **决策前缀**　以 N17 的 c 为准，先解 T1.01、03。T1.04 和 05 可并行，T1.06 联合核算。选项提前按已知构建登记，未知前提不裁掉。T1.07 只读当时已经形成的选择。若尚未选择则只能返回开放状态，不能提前产生完整承诺。T1.02 指向 T1.07 的输入只在同一截止已知承诺时启用。没有已选时直接按问题和当时信息提出备选目标，不得请求后来的 T1.07。
2. **事前推演或截止前缀的重建**　按截至 c 的 T1.02、08、10、13 得到条件目标、前景和可推翻条件。每个方法的全部输入都用同一截止重新裁定，事前 T1.02 无须等待之后的承诺，T1.13 不读之后的执行和后效。重新推演保留重建身份。冻结预期时固定证据摘要、有效期、前提、目标和对照窗。
3. **执行与后效**　在另一作用域看真实 T1.07、09、11、12，再跑事后的 13、14。引用已冻结判据，不改原快照。若需在后效未知时先核实际选择，允许 T1.07 引用已核程序可行选项，不能等 T1.12 出结果再补 T1.06。没有预设阈值可报实测，目标达成只记待判。绑定到后效而非行动的判据（如停采 6 秒）由 T1.12 在作用窗闭合后对照，作为该项后效判断，不能倒填 T1.11 的行动达标状态。程序能独立答的项先算，模型缺包仅阻断依赖该包的判断。T1.08 缺失不得强迫 T1.11 放弃已有的开始时间。
4. **汇编**　逐问写 N22 和实际输入，若立点前先在 N18、32、33 上核查，立点后复用兼容引用，在 36 上保留可回查结果。问题登记一条主状态及各子项。每一点应有 14 个公共槽位，条件分支另算。不适用须写适用谓词及理由。未运行不得填作缺证。

## 2　时间判定的计算口径

沿用 [D02 的 W1–W5](../pyramids/D02-dimensions.md)。先查权限和致命阻塞，能排除的给出失败条件，初筛未排除仍需正式核算。每个 33 独立计算。

- W1 从目标存续、规则和当时可见的变化取目标失效闭界 d=[d₁,d₂]。事后实际失效用另一口径。32.window 为原可选范围，32.deadline 放该机会最晚响应的有据界，逐选项的实际最晚发起另给。先按外部要求登记“何时必须达到哪种状态”，再倒推行动起点。若外部条件本来就限制下令时间，不能再扣一次执行时长。无外部期限证据时，不从第一条命令、结果或录像结束倒造。
- W2 将可知、合法、可支付、人员可用、人口与目标有效段求交。无需移动不强求通路。声明空段前必须有完整覆盖。按同一时刻的可用读数逐段求解，多个不连续片段保留并集。
- W3 每个动作列前置图，串行耗时上下界分别相加，并行取各条路径的最晚完成。竞争同一工人、设施或队列不能作为并行路径。排队、准备、行军、施工、效果延迟按各自是否已经发生计入一次。出发后可能封路须按时变约束重查，未知等待上限不得给确定可赶上。
- W4 耗时 a=[a₁,a₂]。最晚发起在 [d₁−a₂,d₂−a₁]，在 c 下令的余量为 [d₁−c−a₂,d₂−c−a₁]。允许恰好完成时，下界≥0 才保证来得及，上界<0 才保证迟到。严格早于时改为下界>0、上界≤0。跨零为待核。时间界不吸收可达性或资源缺证。遇持续条件或时变耗时，在每个变化点重算，不用单个时刻代表整个窗口。
- 确定可选集为 W2 可证段与可保证赶上的发起时刻交集。最早可行动取最早合法起点，最晚端点按规则附开闭标记。离散游戏毫秒按 1 ms 精度把包含的右端 t 写作 [起点,t+1)，输入精度更粗时不得虚报毫秒确定性。单点选择有独立时刻证据。对没有可行项的情况，枚举不全或任一项待核时 32 维持待核。只有完整排除机会成立的必要条件才可将机会标排除。
- W5 在权限范围内比较目的、反证及最小补证。无论模型文字多肯定，均不能改变 W1–4 的观测和计算量。

## 3　预算、执行和收益的不同口径

**预算**　按真实所有者和资源池键取 c 时刻可用量，减去尚未反映在余额中的已承诺量。已预扣的同一笔不得再扣。互斥备选各从同一父快照试算，不能把方案甲的余额传给乙。若两个选择同时兑现，按流水和占用者的身份合并，再于每个边界检查总量。独立玩家账户只有在已证可转移、已送达且规则允许时才给接收方使用。库存不足与未知库存分开。负余量保留缺口量。

**目标**　任务下令、开始、完成、达到战术阈值、观察到后效是五个分别取证的结论。目标至少一个必要条件确定失败则未达，必要项全满足且适用的排除项均不成立才达标，余项待核。事后才设的阈值只能用于新标记的回顾分析。后效量按同对象、同量纲和等长共同有效窗求后减前。比例按原贡献重算，明确差用百分点。后效有变化不能直接当作净因果收益。

**对照**　单位不相容的资源、人时、生命损失保留向量。实测与假设的可行替代分别带证据种类。若选项 A、B 的同类成本界为 [a,b]、[c,d]，差界为 [a−d,b−c]。无可靠替代时保留实付，不编造没采取另一行动的损失。

## 复算与退回

- c=100 秒，目标 d=[117,119]，耗时 a=[16,18]，最晚发起 [99,103]，余量 [−1,3] 秒。不能确认赶上。若 d=118 且耗时恰 18 秒，允许等时则可行，严格早于则排除。再迟 1 ms 两种规则都迟。
- 账面 140 木，已预扣的一笔 20 木已反映，另有 30 木尚未扣。可支配 110。两个互斥备选各需 80 和 60，单独都可付，同时执行差 30。另一玩家的 50 木未经转移不能补差。
- 已有同主体、同窗反馈证明尝试、执行和完工。要求到场三人，实到两人，目标未达。事后仍观察到对方停采四秒，记录该变化并保留干扰。删掉后效段只撤实测后果。
