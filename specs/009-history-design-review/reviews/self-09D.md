# T012　09D 作者自查与修复

2026-12-27 · 009 r1 · US1 · 作者 `/root/facts09/author_d` · T011 选择与反证，T012 自查。只记录本专题的合成设计验证。独立结论、任务勾选、整包指纹由对应负责人记录。

## 输入、范围和候选

依据 [009 规格](../spec.md) FR-001、002、007、008 与 SC-001～003、[计划](../plan.md)、[任务](../tasks.md) 第 09 段、[共用交接](../contracts/README.md)、[首验范围](../snapshot/specs/009-history-design-review/09-ai-review/scope.md) 与交接 §6.2。按 [r14.1 九件锁定清单](../snapshot/specs/009-history-design-review/history/sources.json) 重算 SHA-256，9/9 一致。对照[归档 003 规格](../snapshot/outputs/design-pilot/kpx-01/source/specs/003-design-pyramids/spec.md) US15～18，保留第三人称、双方完整选择和反例。此专题不改变上游、原稿、验收规则或其他阶段。

|候选件|自查时 SHA-256|
|---|---|
|[09D.md](../snapshot/specs/009-history-design-review/09-ai-review/09D.md)|`09d9076a181a6426bdd54448c0d1775e64280f0d3d42fdf3f952de714d07c030`|
|[09D-vectors.json](../snapshot/specs/009-history-design-review/09-ai-review/09D-vectors.json)|`e01212c4a18eeb54683d711efea532d1b6873db1cceb1bdaff367f251233d5d8`|
|[09D-replay.py](../snapshot/specs/009-history-design-review/09-ai-review/09D-replay.py)|`66481b4699da865a47afeb442d85175ecdc1de664a014138af4e9c63040be2bf`|

## 一　从需求和用例反查

按 [09D §1](../snapshot/specs/009-history-design-review/09-ai-review/09D.md) 的六类问题和历史 04a～f 六单元固定本专题分母。6/6 类有设计、限制、正反验法，6/6 单元可从下表回查。旧 FR 指 003，当前任务 T011/T012，09E、09F 的完整服务和报告由各自作者另核。不能将这里的数量用于宣称全阶段或专业质量合格。

|旧义务与用户问题|设计与依据|预期、实际及不应接受的解释|
|---|---|---|
|FR-060、063，04a 先知道什么|D §2，C1/C4，两席，E06.d、E07|A 的已收时间 1512000，B 事前无对方交接期限。删送达、同刻无序、过期、越截点均得 unknown/na。未将观察或确认代替送达|
|FR-061、064，04b 什么算一次|D §2.1、§4，M4.02、X3.19～21、C5、E08/E12|同根四人只计一次。空窗两别名无窗内命中。另据 G 的独立信号和任务核第二次投入，未凭成员拆机会|
|FR-061、063、064，04c 何时原可做|D §3、§5，T1.04～06、E06.a～d|最晚 1518000，余 6000。延后拟启仍 yes，延后首次可动为 no。删送达不再可判。证实释放超限即使缺送达亦 no，余量仍未知|
|FR-061、066，04d 要牺牲什么|D §4，E06.b/c、E07、E08 的对照|A 和 B 各有可反驳建议，若西坡不可撤或正面保护不足分别重评。可复算 112 骑兵秒和少三骑，不能换算损兵或推定净优|
|FR-064、065、067，04e 哪一步未达|D §4～5，E08、C2/C5、M4.03|同毫秒三项分别有证。窗内令晚启、窗内启晚到、部分人、改路和缺轨分别得到 outside、in_window、none、none、unknown。无轨不填零|
|FR-061、066、067，04f 结果是否推翻解释|D §4～6，E07～10、C3|实测两差、重合和后段反击分列。删除破口差保留交接差，删计划反向成立。改胜者或后效不回写选择。后效、建议和训练分别反查到原证|

反向抽查 [引句](../snapshot/specs/009-history-design-review/09-ai-review/09F-sentences.csv) F601 → F404 → E06.a/b/c/d，F602 → F416 → E08.query/start 与 E06.c/d，F605～607 → E07 与 E09。F516～517 对照 C5、E12。删除送达后，撤依赖该送达的六秒评价、分母和训练，保留合法的到场、破口和 B 侧独立判断。等价新证据重新验证后恢复，晚到的新证据重新核时限。

## 二　实际执行与边界

在仓库根执行下列只读复算，原始教学轨无实战身份。

```sh
python3 -B specs/009-history-design-review/09-ai-review/09D-replay.py
python3 -B specs/009-history-design-review/09-ai-review/09D-replay.py --case missing_delivery
python3 -B specs/009-history-design-review/09-ai-review/09CD-check.py
python3 -B specs/009-history-design-review/09-ai-review/09EF-check.py
```

- 先独立按原秒值核 1560−42＝1518，1518−1512＝6，1582−1560＝22，1582−1570＝12，1522＋42−1560＝4，1518−1522＝−4，4×(1540−1512)＝112。B 的交长为 min(1590,1570)−max(1534,1550)＝20 秒。逐项和脚本对照一致。
- D 的 34/34 个预期断言组含错父、过早拟启、倒序拒收三例。另验区间 3/3、G 的木材与工期、掩护 7→0、恢复余量 +1→−1、求援 3/5/12、重合 13、净缺 12 木。删送达后前两差未知。模拟授权五通道的撤权、旧代拒绝和限权恢复全部符合预期。历史示例的 12 秒只能证实承诺至到场。
- 运行负责人提供的 [C→D 联调](../snapshot/specs/009-history-design-review/09-ai-review/09CD-check.py)，A 39、B 11 个输入字段一致。972 组离散上下界均与枚举一致。追加复跑三态组合 4374 组，yes 1、no 4118、unknown 255。换成员、未来破口混入、泄露对方期限、仅有终止、换路线 5 项拒收。运行 [EF 交叉核查](../snapshot/specs/009-history-design-review/09-ai-review/09EF-check.py) 覆盖公共字段、拒收与改判。以上是作者复跑，不能替代独立联审。
- 独立内存比对 D 与 [09E-v1](../snapshot/specs/009-history-design-review/09-ai-review/09E-v1.json) 的 BASE、SIM_START、SIM_RELEASE、SIM_SIGNAL、SIM_EQUAL、WITHDRAW、WITHDRAW_FULL、NO_PLAN。对 branch、opportunity、response、ready_ms、latest_ms、slack_ms、arrival_delta_ms、breach_delta_ms、projected_delta_ms 共 8×9 项均一致。w/x 两张撤回票据与对应 diff 一致。
- 在原向量副本更换胜者 A/B、改后续全图封路及确认轨、改破口，4 次前缀判据与时界均保持。仅用于测后续字段隔离，不认可互相矛盾的材料可直接发稿。另分别篡改预期输出，missing_delivery 误判 no、release 误判 yes、proposed 把预计差当实测、boundary 误判窗外、missing_order 误判 none、other_route 与 late_start 误判窗内、slow_trip 误判窗外，逐一调用 solve，8/8 触发断言。
- 检查正文相对链接 40/40 个文件和其中显式锚点 24/24 可定位。对照 [阶段入口](../snapshot/specs/009-history-design-review/09-ai-review/README.md) 与 [追溯表](../snapshot/specs/009-history-design-review/09-ai-review/trace.csv) 中 T011，具体任务状态由主会话统一维护。

## 三　失败、修改与复验

|检查时发现的问题|处理与复验结果|
|---|---|
|初稿称“录像”，并把玩家二不知对方交接期限泛化为不知计划。两句均超出原记录|改为教学记录及期限，重查 E01、E07、C4。原稿和新稿引用分开，003 条款改连归档副本。按旧措辞搜索无残留|
|首轮 25 题缺独立时限否决、原截点与新送达截点对照及双撤。仅看初轮全绿会漏差异|补至 34 题。after_cut 为 unknown，late_signal 在新截止为 no，time_veto 为 no 且精确余量未知。复跑三脚本与 8 组接口对照|
|原权限试算在恢复时会让新导出同时成功，与 E 的只恢复阅读矛盾|改为 D-g3 仅恢复读，D-g1 旧句柄、D-g2 全部访问和 D-g3 导出均拒。复跑五通道检查|
|早稿把侦察单位时钟留在程序前缀，整队仅列 c，易产生越界引用。首轮相邻票据对删除粒度的表达不同|将 seen_ms 移至前置审计，确认不在 PREFIX。team 兼列 a/c。只撤送达和双撤分别对齐 w、x，独立 E06.open 不受影响。C→D、D→E 重新核对。分母措辞限定为备选方案不能另增样本，已证未响应的机会照计|
|旧求援例直接称 12 秒为行程，未见实启|核 108 秒为承诺，120 秒为到达。改成承诺至到场，去回执后此差保留。G、求援与 FG 分开复验|

## 四　查漏和边界

实施与查漏分别在显式 009 目录、禁持久化下运行 Spec Kit 前置检查，识别规格、计划、任务、对象、契约、研究与快速验证，需求检查 15/15 已勾选。按 009 的 US1、范围及宪法八项原则检查本专题增补，未发现需另建本专题任务的空项。既有 T017～T020 的内审、独立复审与联审、接手和整审不在作者结论内，本轮未代签。

- **未执行**　生产并发、真实鉴权、模型调用、全量解析、真局迁移、教学效果。脚本仅示范有限教学输入，并未实现通用多段求解器或发布系统。
- **缺证**　普通录像的独立训练计划、最早可知覆盖、同代整队移动归并、替班与守备门槛、提前到达的对照战果。最弱处是生产方能否逐局证明首次有效收报和同根空窗。未满足时保留有据部分，冻结对应机会、画像、练习和研究分母。实际供给按 09C 核版本、时基、覆盖与权限后全链复验。
- **不适用**　FG-01 为单挑，团队求援另用独立示例。09D 无独立产品页面，当前通过数据、引句与追问接口接手。第 13 阶段和工程实测另验。

T011、T012 交专题负责人核验。此记录只覆盖上列三件内容，阶段与全局裁决均未在此作出。

## 五　T018 第一轮退修后的 T012 自查

2026-12-27 · 作者 `/root/facts09/author_d` · 仍属 009 r1 T011/T012。上方为旧候选记录，保留其原结论、适用范围与缺陷。退回的全包摘要为 `621c77db29796892d26531376d9bfc20b4fbe5769ac1fd2eb6b966678fdf8226`。收到事实与时界（本地存档）、服务与 AI（本地存档）、职业教练（本地存档）的独立原意见。按本专题职责核同版交接，不覆盖原稿或原自查。其他专题与后续验收另计。

|当前返验件|SHA-256|
|---|---|
|[09D.md](../snapshot/specs/009-history-design-review/09-ai-review/09D.md)|`3d1c313c466cf9ff19ce3b85c027fbda4456125fc34dbb0bdb563c66dfcf7221`|
|[09D-vectors.json](../snapshot/specs/009-history-design-review/09-ai-review/09D-vectors.json)|`08575cca37ab94c076a898214f0e15aa4601247f0c06f17544e262d471206b58`|
|[09D-replay.py](../snapshot/specs/009-history-design-review/09-ai-review/09D-replay.py)|`7d91dabff3574a71ccec45be8da4e0c7efd8c852a1f058d44ee8ad2fab212b01`|

### 复现、修复及反证

退修前以旧 calculate 对独立输入逐项更改，确认旧脚本会对三种缺扫输出 outside [0,1]，对 25:22 才形成的计划输出 yes/6000，对 25:11 的收报推演借用 25:12 路线表，对迟释放又未知端点给 unknown。仅把 unlocked 改否仍会报可动 1512000 和余量 6000。原自查没有检出这些错误。按 §6.2 重核前述六类问题，尤其是下列变化。

|触发与受影响单元|返修与实际结果|验法和下游影响|
|---|---|---|
|04e、05j，C5.1～4 的阴性资格|D §4 传完整扫描裁决、原因、查询窗及覆盖。gap、unscanned、interrupted、ambiguous 均 yes/unknown [0,0]，另留 1540000 的窗外启动和实测两差|C→D 重建四种缺扫和两种独立正证。F516、F518 中依赖空窗的否定失效，出站不得按未采用入分母。真实新证入窗后重验|
|内审新增同窗矛盾|首轮返修仍会将同窗完整空扫和 1518000 正证直接判 in_window。增加 point_conflict，确认 scan_conflict=true、yes/unknown [0,0]，仅留候选定位，启动及依赖两段时延清空，保留独证到场和实差|完整空读相斥和缺扫的含义不同。重复对照 positive_in_gap，独立有效点仍可入分子。对 4 种状态、5 种原因、3 个窗、3 个覆盖和有无独立点做 360 组内存对照，符合正文判据|
|04a/c，计划和路线投影|D §2～3 把目标形成、有效送达、表已知、路线就绪、人员释放共同取最大值。late_plan 为 no/na、−4000，late_by_one 为 −1。plan_tie 待核，plan_ordered 可确认单点|只改送达为 1511000 或 1511999，推演拒 PREFIX_UNAVAILABLE。实况路线表迟到时可保留局部观察。C1.route/open 只引 E06.b，M3.13 最短路须另核条件|
|04c，未知端点和有效期|unknown_endpoint_late 为 no/na，精确最晚界空、余量 −4000。恰等待核，提前则可确认部分窗。short_guarantee 未知，short_guarantee_late 仍 no|独立界枚举含未知端点。保证止于 1554000 仅证起点 1512000，后续未决。未知未抹去独立否决|
|04b～e、07b/c，补计划及独占异议|从 F1-no-plan 父件取得缺计划的 C1，按用户假设 1560000 含等试排，yes/in_window，预计 1554000、差 −6000。ISSUE_LOCK 与 exclusive 只核实原窗独占，no/na，最晚 1518000，下一可动与余量空，保留 +22000/+12000|核 SIM_DEADLINE 无 E06.a、无实测分母，父件复读未变。交换主体、解释、派生父样例、报告、未知父字段、范围、配置版、缺计划遮罩共 8 个内存变体均拒 VERSION_CONFLICT|
|04d/f、06a，B 侧练习|D §4 增补七道独立截击小题。如四骑经近路最晚 25:30 已通过，25:34 才封渡即使早于攻门 16 秒、重合 20 秒也无法截住这队|控制时刻、通过界与实际受阻反馈分核。边界无序、区间交错、缺目标反馈保持待核。推演不回填 B 的已知条件|

### 同版复跑与未验证项

仓库根重跑 §二 所列四条命令，另跑 `python3 -B specs/009-history-design-review/09-ai-review/09E-check.py`。D 76/76 组、区间 3/3、B 7/7 组，G、求援和五通道撤权恢复均通过。CD 按 44 个 A 字段和 11 个 B 字段重建，1458 组时界、4374 组三态、正证、矛盾、拒收和父版复查符合预期。D 与 E 同一基线逐项对照，原八项再加四项 SCAN、LATE_GOAL、MISSING_ENDPOINT、ISSUE_LOCK、SIM_DEADLINE 共 16 组各 16 个公共字段，加四项 SCAN 的 5 个审计字段和目标来源，共 277/277 处相同。EARLY_SIGNAL 独立核 422 与 PREFIX_UNAVAILABLE。联调时 EF 曾报 prefix 和 C5.proof 不匹配，已转交原作者，同轮再跑 EF 及 E 通过，非作者独审仍待安排。

核 [阶段入口](../snapshot/specs/009-history-design-review/09-ai-review/README.md)、问题 04a～f、C5、D→E 变参、F516/F518 和训练更新，正文 42/42 文件定位、25/25 显式锚点有效，原九件摘要一致。按 Spec Kit 指定 009 且禁持久化复核规格、计划、任务与本专题差异，未发现须新建本专题任务的遗漏。外部真实路线、计划、归并、扫描完整性、鉴权及教学迁移仍无生产证据。正文的通用多段算法未作工程实现，不能用本次恒定单段教学复算证明生产就绪。此版仅交负责人重新内审与同版独立复验。

**同轮来源定位更正。** 负责人复看发现 §2.2 曾把成员和路径等一并归到 E06.b。已按 E01 路径及门内集合点、E06.a 目标、E06.b 时长与条件、E06.c 成员及原岗、E06.open 近路现况分开。09D.md 最新摘要为 `952c404ce59917ca1c29a4e14fb69c42c221beb70347415bd652139caea3b479`，替代本节表中该文件的修前摘要。其余两件未变。复查定位和 09D、09CD、09EF，结果一致。

## 六　T018 第二轮关联修订 · 行军与路线证据

2026-12-27，原作者 `/root/facts09/author_d`。对照候选 `36484358d7b8200c081e9f88494c3011957dd10b3d51c35867e6ac4e4cc7f30b` 的事实复审（本地存档）和编辑复审（本地存档）。本轮只修 09D.md 文字和追加本记录，既有两轮不覆盖。原先开头及执行示例直接写行军符合表值，D 的读数不足以支撑该断言。

- 从 09D §2、§3、§4、§5 核至 [09F 分句](../snapshot/specs/009-history-design-review/09-ai-review/09F-claims.csv) 与 [09E 授权口径](../snapshot/specs/009-history-design-review/09-ai-review/09E.md)。C2.move 证明同队同根实启时选 S。D 的 lag_ms 末项仅为两端差 42000 ms。单撤 E08.journey 仅回查相应连续性、实测行军比较和训练，八条直接受影响分句分属七句。实启选路、同队抵达与相差 42000 ms 保留，有效计划和破口各自支持 22000、12000 ms 的到场差。
- 作者按支持字段独立筛出 F310.6、F411.2、F414.2/.3、F510.1、F513.2、F611.2、F612.2。另以 runpy 加载 [09F-recompute.py](../snapshot/specs/009-history-design-review/09-ai-review/09F-recompute.py) 后执行 check_journey(original())。撤途中、实证中断、异根均只保留端点差。持续移动仍可改道，轨迹少 1 ms 仍不能肯定全程路径。只有另补完整同队记录才可确认全程走 S。抵达改晚 1000 ms 后时差与有据的连续行军均随之改变，事前表值不变。
- BASE、NO_PLAN、WITHDRAW、WITHDRAW_FULL 逐项核 refs 均含 E08.query/start/arrive 而无 E08.journey。09D 76 组、CD 1458 时界与 4374 三态、EF 复算完成。另抽 base、no_arrival、missing_order、missing_plan、slow_trip，缺启动时保留独证两项到场差，缺计划只撤交接差，slow_trip 的 66000 ms 也只能作两端间隔。未接入实际路线轨迹、模型和生产服务。该次修订仍待同版独立复核。

09D.md 本次 SHA-256 为 `c31244e8e3d9a68b7838ec6bd1eb5815713b161a6818b20ba534e802bf2be03a`。09D-replay.py、09D-vectors.json 摘要与 §五相同，未改写。
