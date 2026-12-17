# F10 补充账本

> **试点设计**　旧批次的输入、接口与判据。代码与环境已撤下。 [查看说明](../../README.md)

`-evidence FILE` 的顶层 `match_id`、`source_sha256`、`basis` 与 `ledger.rows` 共同描述一局。程序核对材料身份、原轨原行、时刻、席位及对象代次。额外语义由提供者声明，输出标为 `supplemental_assertions`，不可当作原轨独立证实。普通 SAGE 的动作码、人口字段名或库存变化不能自行产生这些声明。基础库存、端点、按相邻窗左值估算的均值及展示曲线仍在 `economy` 下。

每行有 `track,row,at_ms,seat,kind,basis`。原始行从 1 开始，游戏毫秒窗左闭右开。覆盖声明另给 `until_ms`，只接受本次分析窗内的区间。金额或数量填非负 `amount`。单人席位锚点可取 players、frames 或 events，带工人的行须指向同主同代的 entities 或 events 主体。指令不能作反馈。每行的 basis 指明额外证明和计量口径。同一行同一资源同一类别的完全重复引用只取一次，冲突拒收。

## 资源

`resource` 取 food、wood、gold、stone。单项的覆盖和缺测单独返回。以下各类均使用该席位该资源的单位。

- `delivery` 为交付，`delivery_complete` 标明完整交付轨覆盖，已证零交付段也参与分钟率。覆盖外实证量在 `isolated_delivery`。同资源也可提供同口径单调累计 `counter` 读数，不能混用逐笔交付。相邻计数差覆盖两次读数间隔，重置或更换口径拒收。
- `trade_in,trade_out,refund,other_in,other_out,construction,production` 分方向记账。`transfer_out,transfer_in` 共用唯一 batch，需异席同刻同资源同额，手续费另列。按首、末实测库存之间的已知流水对账，首时刻已入账，末时刻计入。未解释差额保留正负号，不能计作采集。
- `work,pause,walk` 需 `worker` 内含 `id,generation`，以及 `end` 内含 `track,row,at_ms`。两端必须是同一归属段的实体，末时刻等于 until_ms。声明覆盖两端之间的作业状态。同人同资源工作段去重，扣除暂停、行走。换工只统计有前后不同资源工作记录的工人，按代次去重。
- `work_complete` 标明全员作业轨覆盖。每个在采名单保留有效时段，平均人数只用覆盖内的人毫秒除覆盖毫秒。每人分钟效率只在交付与全员作业覆盖交集内算，工作段和交付需同人同代、同一非空 batch，每人每资源每批只接受一笔交付，并在该连续交集中完成。无法配对的携带、累计计数或零人时不出效率。`site_lost` 仅标共同覆盖内的失点时刻，不判因果。

## 人口

`cap` 由 players 或 frames 行的 population 和给定 amount 算余量。若有原始 maxPop 则必须等于给定上限。若已另证 maxPop 表示余量，可用 `cap_free` 并把原始余量填入 amount，按占用加余量求上限。两种口径都不默认启用。省略 until_ms 仅表示瞬时核实。持续声明内若出现不同人口或上限读数则拒收，需拆开区间。

`population_blocked` 表示有生产队列明确因人口而受阻。`queue_clear` 表示确认无此类受阻，`no_queue` 表示确认无队列。无队列可与触顶同时成立。两轨分别取并集，正负区间冲突拒收。下界为已证正例时长，上界再加全部缺测，观测占比仅除以本轨有效时长。无有效时长时占比为 null。

可运行 `python3 docs/imperial-code/pilot/pilot.py go test ./internal/matchanalysis -run Ledger -v` 复核构造例。构造例只验证公式与拒收条件。
