# V1 战术发现缺口队列

[战术分析](tactics.md) · [单局运行手册](../V1.md) · [队列构造](../../internal/engine/review_queue.go) · [按点取证](../../internal/engine/review_queue_clip.go)

`review-queue/1` 回答两个问题。哪些已提取的行为还没有进入模式？哪些模式经过离线初筛后仍待解释？每个待查项都能回到这场比赛的原始行。系统保留已读指令和状态观测的区别，不推断执行结果、动机或玩家当时知道的信息。

## 从计数查到原始行

先用 [导入命令](../ANALYZER.md) 取得比赛标识 `ID`。默认输出全局计数和能力限制。用 `-section all` 查看完整 `Items`，从中取一个 `ID` 赋给 `POINT`。下列最后一条命令会把证据范围向前、向后各扩五个游戏秒。

```sh
go run ./cmd/academy review-queue -match "$ID"
go run ./cmd/academy review-queue -match "$ID" -section all
go run ./cmd/academy review-queue -match "$ID" -point "$POINT" -pad 5000
```

| 待查原因 `Reason` | 纳入条件 | 回查线索 |
|---|---|---|
| `unlinked_action` | L1 行为未出现在任何 L2 模式，且已有行为分类 | `action/<ID>`、行为状态、下令类型或观测行 |
| `unknown_command` | 指令在 L1 映射为 `unclassified`，当前规则下也未进入模式 | `action/<ID>`、原始 `CommandKind` 及指令行，未知下令者仍保留 |
| `unresolved_pattern` | L2 模式的 L3 模拟初筛状态为 `unresolved` | `pattern/<ID>`、`PatternID`、`FindingID`、成员 `ActionIDs` 以及模式引用的全部行 |

同一 L1 行为可被多个模式引用。按 ID 的并集计算已关联行为，初筛未解的模式逐个保留。旧报告的 30 秒未分类指令分组还可能包含已有行为分类或已进入模式的指令，只用于检索，不另计待查项。例如同方连续三次移动可能产生一个未解模式，三个行为都记作已关联，队列只增加一条模式记录。

## 对账和证据边界

- `Actions = LinkedActions + UnlinkedActions`。后者与 `study/1` 的未关联计数一致，包含未知指令。
- `UnknownCommands = RawUnknownCommands + UnmappedCommands`。前者只计原始类型恰为 `unknown` 的指令，后者保留其他未映射名称，例如 `unknowncommand`、`game` 和 `aiorder`。两类都计入 `Commands`。下令者未知、指令类型未识别是两个独立条件。
- `Items = UnlinkedActions + UnresolvedPatterns`。未知指令逐条使用专属原因，避免重复。按起始毫秒、参与方和待查 ID 排序，不设数量上限。空队列保留零计数、视角和来源限制。
- 系统按同一比赛的事实重新提取 L1 和 L2，核对输入集合、成员、证据、初筛状态与引用。缺行、重号、跨局、错配及漏项会报错。首次生成和读取研究缓存都执行这一步，因此单点命令也包含整局核验的开销。
- `Start` 和 `End` 含两端，允许同一毫秒。取证的 `From` 与 `To` 是请求范围，起点最低为零。允许 `-pad` 为 0 至 120000 游戏毫秒。范围可延伸到末条观测之后，系统只返回已有记录。每个 `Evidence` 按自己的时间、轨道和一基行号解析。生产进度的首末行可跨帧，短时建筑生命周期按删除时刻索引。附近双方的 `Events`、`Frames` 和 `Transients` 只提供上下文。

## 验证范围

`go test -count=1 ./internal/engine -run '^TestReviewQueue'` 可运行[合成用例](../../internal/engine/review_queue_test.go)。测试包含同刻 4097 条未知指令、跨块移动、共享生产行为、两帧之间的建筑、漏项及错引。

程序在构造队列时对比赛标识、待查项和它引用的证据内容计算 SHA-256。即使时间和行号不变，把移动指令换成建造指令或只改目标对象，也会导致取证失败。修改附近未引用的指令不影响该项。摘要仅用于进程内校验，不写入 JSON。命令行每次从本地事实重建队列，不能把旧 JSON 当作已验证的证据。

本机按 `sage-de-4` 重新读取 [V1 开发样本](../V1.md)，对每局每种出现的行为或模式类型与状态组合抽取首项核对零扩展取证。样本未随仓库提供。

| 输入 | 行为 | 未关联行为 | 模式 | 未解模式 | 指令 | 原始 unknown | 其他未映射 | 队列项 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 7 局 SAGE | 65,050 | 42,071 | 17,637 | 6,851 | 51,906 | 0 | 139 | 48,922 |
| 3 局普通录像 | 15,745 | 9,866 | 1,086 | 869 | 15,745 | 950 | 0 | 10,735 |

初筛采用 `offline-study-v1`，结果带 `Mock=true` 和 `View=spectator`，没有调用真实模型。未读到的轨道、未被提取的动作及模式已命中但判断有误的情况都可能留下盲区。**这些计数不能换算为战术召回率。** R03 仍需从原始时间轴独立抽窗和盲标，另核误报、漏报与证据不足。
