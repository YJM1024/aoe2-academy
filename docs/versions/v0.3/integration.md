# V0.3 实施与复验交接

[范围](README.md) · [任务](tasks.md) · [九行核对](trace.csv) · [实样判据](samples.md) · [用户使用说明](usage.md) · [命令手册](../../../cmd/intake/README.md)

## 设计与派工

2026-12-15，`r02audit` 独立退回 r1 的未知动作统计口径，复核 r2 通过 G1/G2。原始发令槽位从独立字节读取，未识别包可按原编号和字节范围回查。生效的设计合并 SHA-256 为 `5445142c0ad907444807bc26ec6a25b46662dc9ad506b549dfc41b6ad656d2f9`。整合岗复核了 9 个 ID、所有设计入口和依赖、F08 三条直接关系、各行主责及 40 条本地链接，接手 G3 重算摘要相符。仅本批设计获准实施。

```sh
cd docs/versions/v0.3
cat README.md plan.md samples.md trace.csv tasks.md | shasum -a 256
```

主会话随后授权[接单表](tasks.md)中的九个实施、性能与质量岗位进入 G3。唯一写区补充发生在测试内部。七局原表的独立核对由主会话授权 `v03samples` 从只读清点转为测试支持，独占 `tests/v03/oracle/`，其余 `tests/v03` 仍归 `v03qa`，后者负责整体验证、执行和复算。未增加生产写入范围。提供参考者不签收自身证据。应用岗维护命令手册，版本岗只写本版交接与用户说明。原五件、旧版裁决与受控实样保持冻结。

## 依赖和回归路径

| 用户看到的问题 | 首查与联动验证 |
|---|---|
| 同存档码却给出另一构建的能力 | compat 对照真实字节、能力键和首差，再查 history、support、replay 的同组、错组和缺证。保留版本、数据包、模式组合的独立结论 |
| 同局两轨差一段或短事件消失 | synctime 核配对依据与中段漂移，statefeed 用原行对照生灭、取消和事件，replaypack 与 playclock 复验跨块、同刻及倒查 |
| 未见的变化进入视角 | 先核掩码与实体同毫秒证据，再查 projection 的历史记忆、时钟游标、应用输出和 access 的会话及授权重验。撤销后检查旧链接、分块、缓存、迟到、重新授权和重导 |
| 跳转卡住、坏块或旧件迁移失败 | 检查旧件独立摘要、索引及块校验、预取代次和授权。对同一实件顺读、随机读取、旧新双读、隔离环境离线及恢复分别复测。性能岗记录首个可用结果、峰值和缓存分母 |
| 实际运行和报告不同 | 质量岗逐名核对旧回归、新测、实样、参考、平台与制品，整合岗从变更点回查直接和间接消费者，独审另取原始证据。新候选不得继承旧收据 |

## 阶段自查和首败

- 接入岗用旧程序运行 `intake -json history -build 188329 unauthenticated`，退出 1，错误码 usage，未识别新增命令。
- 协议岗先写调用，首败为 Open 未定义。数据岗的 TestSlice 首次缺 Event 和 Slice，补定义后复跑通过。视角岗首次缺 newProjector 与 ErrUnavailable。上述均为开发过程，不能代替带真实输入的整合验证。
- 整合岗在受限授权初版执行 `go test -count=1 -run '^TestViewGrant' -v ./internal/access`，TestViewGrantIsolation 和 TestViewGrantRace 通过。用户入口仍须分别验证过期、撤销、输出中止和删除。
- 七局的动作开始列存在但实读值全空。朝向、停止与中断列缺失。按轨保留原因，不能据动作原码补推起止时刻或执行结果。
- 整合岗复跑 `go test -count=1 -v ./internal/compat ./internal/synctime`。兼容组 A、B、107882、两个历史回归样本及 160062 同码异构建均命中。首次校时 TestClock 和 TestCheckCorpus 暴露删除中段施工事件后仍报匹配。甲乙未配对新生均为已建成建筑。增加未建成及建成状态不明时的缺失检查后，复跑校时 3/3 通过，含乙中段偏移 1 ms 和删事件。其余来源的未配对不能自动认作正常。
- 播放时钟的命令、倍率、边界和排序四项先行通过。视角联编当时受 replaypack 的 chunk 定义尚未完成影响，真实包与投影待联调。

## 组件交接和入口联查

性能岗复算时曾将最后两件倒置，得 `a4543b0be104fca960cfaedc6f36d8404dcd24ee7b04b9f9e0438f0b5c03aa50`。按[接单表](tasks.md)及质量脚本的顺序，trace.csv 先于 tasks.md，两个结果均可复现。性能岗恢复正序核对通过，原设计未改动。

| 交付 | 开发阶段复验与局限 |
|---|---|
| E3 · v03compat | 普通及竞态各 4 个主测、13 个子测，vet 通过。A、B、107882 及 B、107882 的另两份回归样本分别有 575、297、309、261、136 个未识别动作，原始槽位越界均为 0。160062 仅头。3 个清除实件环境的端口隔离用例另跑通过。真实入口无批准提供方。 |
| I5 · v03time | 修复后普通和竞态各 3/3，vet 通过。结论仅对应甲乙有效锚点，不能外推未证明的同局关系。 |
| D2 · v03data | 七局初轮共 18034 窗、53011197 条实体原行、2968534 条动作原码、24204 次创建、110278 次移除、218709 条事件、51906 条指令、259790400 条视野格记录。实体含镜像、瞬态和移除，不能与旧格式的筛选分母直接比较。交付前普通全组 93.826 秒、单元竞态 1.568 秒、vet 与包边界均通过。实件竞态和归档后的独立原表校验由质量岗统一执行。 |
| V5 · v03clock | 5 个主测与 CrossBlock、Restricted、Superseded 三个子测通过。实建乙包并联测受限投影，普通组 14.620 秒、竞态组 276.437 秒，vet 和格式检查通过。 |
| D6 · v03view | 5 个主测和 2 个实件子测通过，普通 24.244 秒、竞态 486.747 秒，含独立查甲乙及双观察者、时限、重见、冲突和坏包。整合岗在依赖齐备后再跑投影记忆、身份与截止、无据值拒绝、受限源四项和 TestPackageBoundaries，均通过。受限源按次从首窗重建记忆，事件为空。 |
| S4 · v03perf | 四项普通、竞态、vet 通过。开发轮采集七局耗时 336.8 秒，复算 7/7。30 分钟组、60 分钟组、甲的包体中位分别为 61.9、175.1、54.3 MiB，命令首读中位分别为 65.8、70.4、61.7 毫秒。该轮与其他开发并发，不能用作正式性能结论或容量承诺。损坏时段修正后另核七局的错误范围、零缓存命中和后续恢复。 |
| V3、V7 · v03pack | 联编阶段曾缺 Compare、Migrate 和 CompareLegacy。交付前五项普通组 65.687 秒，三项协议竞态 1.601 秒，vet 通过。甲 56957690 字节 237 块，乙 73377454 字节 226 块。旧件迁移、异步预取迟到、跨块早事件恢复、重签无效增量、缺行、重复和类型替换均有实测。早期包的竞态结果不能代替本候选。 |
| F08 与应用 · v03app | 最后普通入口及授权 16/16，包边界 1/1，vet 通过。TestControlledPack 含注销后禁止迟到发布，TestStagedExportRecovery 覆盖验证、封存、外部链接完成三处进程中断。早期 access 全包及部分入口竞态通过。最终整组竞态由质量岗统一跑。 |

整合岗另用 `go build -trimpath -buildvcs=false` 的开发制品，在临时私有库按[用户说明](usage.md)新建两账户。158041 历史对照相符，160062 过滤拒绝，重演降级。乙 sync 匹配 176 对，建包和全块校验后核三条跨窗原行、空区间与取消命令所在的 1 ms 区间。2 倍速推进 450 ms，从 1008085 到 1008985 ms。席位 2 对象 4944 在 258336、259337、260338 ms 分别为可见、保留旧位置、重见。全权重叠、受限直读、越界、撤销后读取与同名导出均拒绝。独立文件的事件与受控结果逐条相等，播放终点相同。用独立清单核甲旧包后迁移并读取 4946 ms 首窗。该轮同机开发检查未代替第二环境隔离实测。

新版入口再走上述流程，补核乙建包前历史未核验、建包后转录相符及迁移件查询缺失事件轨被拒。整合岗另用 `go test -count=1 -v -run '^(TestStagedExportRecovery|TestViewGrantIsolation|TestViewGrantRace|TestPackageCorruption|TestPrefetchSuperseded|TestHistoryVersions)$' ./internal/intake ./internal/access ./internal/replaypack` 实过六项。撤权、导出和当前修订的全套结果以正式执行为准。

## 参考与开发反例

1. 原表岗用 DuckDB 直读，与 Go 顺读每局导出包分轨比较。七局覆盖 18034 个世界窗、54102 条玩家行、100800 条地图行及上表 D2 分母。派生生灭 134482 条，合并离散事件 405097 条。逐项核物理行、顺序、浮点位、动作、代次、视野格和三个末见槽。仅对已定义的归档字段作证。甲首窗交换前两玩家次序定位到 4946 毫秒、行 1。开发首败是 waypoints 含非有限值，参考按 D1 的规则转为空值。首轮完整输出后计时工具读取系统信息被拒，退出 1，该轮未计为通过。
2. 整合岗查原表发现，检查其他时刻下的单一对象可能根本没有命中冲突。质量岗改核同窗全部可见与记忆实体的原值，包含甲席位 1 的 1909997 毫秒六例、乙席位 2 的 1011088 毫秒两例。旧值最后双证分别在 1909529、1010087 毫秒。仅已核实的实体字段可交给对应主体，送达、额外玩家视野、帧间位置及主观认知均无此证明。
3. 质量岗曾在辅助导入函数要求仅头样本可播放，改核仅头能力及错组拒绝。隔离初轮嵌套沙箱被拒，最小配置缺系统加载支持又失败。获准单层隔离后仅开放程序、独立包与必要运行库，七局实查 707 点，逐局核 9 项文件或目录及网络拒绝。另对七局逐块边界比较 13545 点。旧件迁移独立核 120 × 120 地图及 1893 个窗口中的 3388046 条实体记录。
4. 开发走查发现包对照只给整帧摘要、损坏起点漏掉块首世界窗之前的记录、外部暂存可能提前暴露数据。应分别核原行与字段首差、重复或遗漏、最大误差，损坏区间从前块末刻加一算起，首块从零算起。导出暂存限制在私有库，同卷发布前重验授权，核崩溃后的清理和已交付文件。代码走查与实际失败分记。

## 变更白名单

下表各目录只接收所列文件，花括号逐项展开。含独审共 73 项，7 项改动、66 项新增。质量运行产物、受限输入和本机配置不得发布。

| 目录 | 文件 |
|---|---|
| docs/versions/v0.3 | README.md、plan.md、samples.md、trace.csv、tasks.md、usage.md、integration.md、verification.md。独审另交 assurance.md |
| cmd/intake | README.md、main.go |
| internal/academy | boundaries_test.go |
| internal/access | {material,view,view_test}.go |
| internal/intake | {archive,archive_test,cli,export,export_test,files,link_other,link_unix,play,storage,text}.go |
| internal/compat | {compare,compare_test,reference}.go |
| internal/synctime | {check,check_test,read}.go |
| internal/statefeed | {compare,corpus_test,events,feed,feed_test,rows,types}.go |
| internal/projection | {history_test,projection,projection_test,source_test}.go |
| internal/replaypack | README.md、{codec,compare,format,migration,pack_test,read,real_test,tracks}.go |
| internal/playclock | {clock,clock_test,command,command_test}.go |
| scripts/v03perf | {main,metrics,metrics_test,reader}.go |
| tests/v03perf | README.md |
| scripts/v03 | quality.py、verify.py |
| tests/v03 | boundary/main.go、legacy/main.go、offline.sb、oracle/check.py、oracle/compare.go、probe/main.go、required.json、subtests.json、terminal.py、visibility.py |

## 冻结和复算顺序

先核实件、授权和独立参考，完成命令手册、使用说明、分包回执及质量执行说明。各岗停笔后，质量岗在同一候选跑完整清单。整合岗逐项核过源文件中的 257 个普通主测和 3 个隔离端口测试，另按清单核 103 个竞态主测、旧入口 11 项与新增入口及证据检查 10 项。静态核名不计执行。根目录入口如下，第二条使用正式运行交付的运行号和收据摘要。运行及重建依据见[验法](samples.md)和[质量执行说明](verification.md)。

```sh
python3 scripts/v03/verify.py run
python3 scripts/v03/verify.py check RUN_ID --sha256 RECEIPT_SHA256
```

提交前核对冻结的父提交、文件及模式、原始记录、独立参考和制品。候选排除本机私有配置与本版独审报告。质量执行说明属于受测文件，正式运行号、收据和独立结论交验收岗另记。任何返工均保留失效轮次与原因，重新取候选复跑。发布后不得在变更后的 HEAD 上引用前次 check 为当前通过。原收据仅在原环境恢复原父提交、工作树及对应记录核验。发布后沿历史逐提交匹配前版公开树再重建旧程序，避免依赖仅在公开仓库存在的对象。全新实测使用 `run --retest` 与 `check --retest`，新旧运行号和结论分开。未核实的用量、费用与峰值并发记未知。
