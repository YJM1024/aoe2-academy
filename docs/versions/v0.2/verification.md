# V0.2 接入验证与证据复算

本页和 [静态必跑清单](../../../tests/v02/required.json)、[端到端映射](../../../scripts/v02/gate.py) 共同规定 G4 入口。按[逐项约定](trace.csv)核对 17 个原始 ID。自动检查不签发 G5 或 G6。基线没有 `cmd/intake`，构建入口应返回非零。开发验证、失败和恢复分次保留。

## 执行条件

在获准的本机工作区使用 Git、[Go 工具链和模块](../../../go.mod)、Python 3.10 或更高版本及 DuckDB。开发核对环境为 macOS arm64、Python 3.12、DuckDB 2.0.1。可用 `ACADEMY_QA_PYTHON` 指定能导入 DuckDB 的解释器，默认优先使用 `.venv/bin/python`。需可写 Go 缓存、已装模块及可运行竞态检测的本机工具链。离线执行。不得公开样本、账号、主机路径、参考摘要及私有运行记录。

| 受控环境变量 | 必跑输入 |
|---|---|
| `AOE2_NEW_RECORDING` 与 `ACADEMY_E2E_ZIP` | 188329 / 0x44e666 的完整单章原件和同内容单件 ZIP |
| `AOE_PLAYBACK_KOTD4` 和 `ACADEMY_DES05_CANCEL` | [甲乙独立导出目录](../../architecture/des-05.md#sources)，含原始 Parquet 表 |
| `AOE2_RECORDINGS` 和 `AOE2_HOLDOUT` | [三件公开输入和十一件兼容回归](../../../internal/recording/SOURCES.md) |
| `ACADEMY_CORPUS`、`ACADEMY_BASELINE`、`ACADEMY_STUDY_STORE`、`ACADEMY_OBSERVATION_STORE` | [七件样本清单](../../ANALYZER.md)及回归、抽窗与归档测试所需本机材料库 |

仓库根目录执行以下命令。第二条必须使用首条交付的运行号和收据摘要，不能临时从待查目录重取摘要。凭证和运行输出保留在受控本机。旧库须处于关闭状态，普通 Go 回归先复制到一次性目录，再由旧入口打开副本。

```sh
python3 scripts/v02/verify.py run
python3 scripts/v02/verify.py check RUN_ID --sha256 RECEIPT_SHA256
```

### 核对同一候选

`run` 将 Git 父提交、候选文件内容、工具版本、输入、独立参考、随机抽样种子、直接依赖及分组清单写入 `outputs/v02-qa/RUN_ID/freeze.json`。候选按 Git 已跟踪及未忽略的新文件取 SHA-256，排除本机 `.codex/` 和独立裁决 `docs/versions/v0.2/assurance.md`。源摘要为文件名与摘要字典按键排序、无额外空白、UTF-8 JSON 的 SHA-256。收据记录各步命令、起止、退出状态、日志和制品摘要。执行失败保留同一目录，重试另起运行号。原始记录、独立参考与路径均不进入仓库。

`check` 在提交前复查收据、重算参考和候选、逐名核对日志并另目录重建程序比对制品。发布后 HEAD 已变化，原检查应拒绝直接复用。授权复验者可在原受控环境以冻结父提交为 HEAD、恢复候选工作区内容和原运行路径后再查。发布树另与冻结文件逐项比对，独立裁决单列。

本轮普通 Go 组预列 219 个主测试，另以竞态检测重跑其中 65 个。3 个隔离端口测试清空输入和会话环境后单独以竞态检测执行。Go 子测试按实际日志另计，只有无测试文件的 `internal/store` 包允许包级跳过。CLI/S2 组要求 11 个命名测试全部命中，另核 8 个真实命令用例的逐次记录。任一组缺失、重复、跳过、失败、包未结束或制品变化均拒收。

## 预先冻结的端到端判据

真实 Go 程序每次调用都重新启动。账户和授权在运行时创建，仅在本机受控临时库使用。键盘测试用本机伪终端发送按键，检查 `TERM=dumb` 时的可读结果。独立复核仍需从用户入口重走正反路径。

| 测试名 | 成功证据 | 应拒收 |
|---|---|---|
| test_material | 原件逐包与独立字节读取对照，逐行抽查同刻、未知、建造，重命名和 ZIP 复用 | 任何缺包、静默丢未知、同名异局合并、封装摘要冒充原件 |
| test_tracks | 精确版本、指令、缺轨、保留可读事实与无引擎回退 | 邻码、错规则、越权视角或损坏前缀被声明完整 |
| test_reference | 两份导出逐表核数量、间隔、真实行及各自重导，另读同局原表对照。甲指令第 2、1527 行区分空值与空列表。甲乙事件第 36、32 行各与唯一非镜像实体的生存期及代次核对 | 负编号丢代次、空值错读、换局被挂接、观测点冒充连续重演 |
| test_invalid_export | 在原表副本去列、交换窗口并核对错误范围。只删玩家 1 第 10 窗，核查玩家缺口和完整世界时钟 | 以零补齐、静默重排、漏报单玩家缺口 |
| test_recovery | 实件限时 1 ns 后另启进程查询超时原因，复验排队、领取、可见解析、进程中止、取消后迟到、重试、待分析 | 超时仍发布、旧尝试复活或排队后内容被替换仍发布 |
| test_isolation | 多进程并发重导、坏件及超限时健康任务继续 | 重复发布、异常拖垮健康件 |
| test_access | 独立登录、私有拒读、定向分享、旧链接撤回、删除、重导与已读再查 | 直接读取、在途发布或重启后恢复旧授权 |
| test_text | 仅键盘完成帮助、任务操作、检查缺轨、读失败和恢复说明 | 只能用 JSON、颜色或未说明的状态码 |
| test_recompute、test_evidence、test_scope | 独立读取原件和原表后重算，同候选逐名查漏，按来源反查 17 行及依赖 | 改摘要仍通过、跳过、缺测、日志截断、缺依赖、伪造例外 |

真实生产路径另核 `TestProductionRecording`、`TestProductionClosed` 和 `TestExportAlignment`。后者在同局实表的解析副本改两个值、删中段并查首差，另核缺参考。只有 `internal/replayport` 的 `TestFakeContract`、`TestStubFailures`、`TestMockCancellation` 计入引擎端口隔离联测，不能接触真实样本。真实引擎命中为零，保留 F07、E1 的真实接入缺口以及 E2、R01，两项分支和两项整行均未签。正式路径、端口联测或其余适用项有任何跳过、超时、首败未复核、未命中或未完成则拒收。

## 开发阶段的拒收和恢复

首轮整合的 Go 日志有 425 次通过，两个入口包均报无测试文件。预列的 TestTerminal、TestAccounts、TestRejectedInput 和 TestIntakeRecording 没有运行，拒收。文件就位后两包复验 4/4 通过。恢复期追加 TestIntakeExports 和状态包的 TestNullableLists、TestPerPlayerGaps、TestSignedClockAndLimits、TestSignedObjectReferences，清单只增未减。

独审发现事件中的负编号未关联代次。扩展独立参考时首次调用 DuckDB 关系的单行读取接口报错，改成按原始行号查出结果集再取值。旧开发制品在甲事件第 36 行返回代次 0，独立读取给出唯一非镜像实体、代次 1，入口用例复现失败。修复后甲乙连查及开发组 11 项通过。随后将乙表 38/7499 条未知指令的独立查询和缺口文字核对纳入正式检查。上述开发日志与首败仅供定位，正式结果取停笔后的整套执行和复算。
