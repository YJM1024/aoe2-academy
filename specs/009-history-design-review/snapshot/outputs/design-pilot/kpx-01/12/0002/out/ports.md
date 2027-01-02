# 12.6　按实际输入选择操作

[公共消息与失败优先级](contracts.md) · [请求和完整应答](ports.json) · [再验](evidence.md#ports)

所有操作沿用 schema=1。公共请求固定 op、query.mode、ref、scopes，其余字段见公共表。下文给条件必填项，未定义模式、未知入参、缺结构键、错类型、相互矛盾的模式要求均拒 invalid_request，仅回 schema、request、status。它是语法错误，不能用来探测对象是否存在。通过结构检查后，先验权和时界，才处理身份与缺失。缺业务依据可返回 unverified，混版不予拼合。只在有权看到字段或对象时说明阻断原因。

## 一　Wiki 查询

| mode | 入口和 query 必需项 | 输出和失败 |
|---|---|---|
| search | ref=null。term 为非空检索词。type 为一个 r3 英文类型或 null 表示不限类型。examples=false | 先过滤合法范围。无匹配返回 ok 空列表；唯一匹配返回单元素列表；多义返回 choose_identity 和带类型 Ref，用户指定后读 entry。未知类型号拒绝 |
| entry | ref 为已选成员，term、type、field、examples。type 与 ref.kind 相同，term 可为已核别名 | 查基础属性或仅依赖条目就能算出的条件值，列定义前提。例如 w0 的通畅同速路线。若还需外部状态，不能补默认值，返回条件和缺口，转 evaluate |
| evaluate | ref 为要评价的条目。field 为注册问题键，context 是下表的有类型输入。无需再传检索词 | 只做定义求值或明示假设，逐项核依据，未知条件按 12.2 枚举。明确假设所得值归 hypothesis，不写单局。实际命中和实局判断走 match |

**context 的字段约束。** 场景 scenario_mode 固定 hypothetical。主体 actor 必须与所求问题一致。攻击场景 actor 为本侧 UnitType 且与入口一致，科技场景为 Civilization，缺文明可传 null。at_ms 为假设从情境起点经过的整数毫秒。未核的可变条件显式 null；可以无此条件的字段由端口定义，不能用 null、空集合或 0 互相替代。所有引用与本侧构建、模式和配置匹配，游戏定义和例外由服务端读，拒绝请求直接指定结论。实局的时刻、状态、代次和视角只能由已核 Scope 与来源提供，不能把假设当已知。

| field | 输入约束与模拟条件 | 证据、输出、界限 |
|---|---|---|
| hit.hp | target 为 BuildingType、UnitType 或 null。state 含 tech 为 Technology，effective_ms 为明确生效时点或 null，hits 为已设定的非负整数单弹命中数。样例限定 1 次，其余弹体模式需受支持的专门规则 | 从 N04、目标分类及护甲读精确参数，按 12.2 C4。相同攻击者在 4999 对建筑、单位分别 13、7，生效 5000 后分别 16、10。时点未知时不默认为尚未升级。缺目标不能假定所有目标护甲相同 |
| research.route | 入口为 Technology 目标。state 含 facilities（已核空闲设施规格的槽列表，slot 为局部编号，type 为 BuildingType，free_ms 为释放时点）、food、gold 非负本单位整数，completed 为明确已生效 Technology 数组，deadline_ms 为目标毫秒或 null。演示包限制在同一时代、无在研与未来收入 | 读 10 及先修、费用、槽条件。甲仅允许 B+C，乙的 B/C 互斥而可选 D。两槽初始 90 食 60 金时甲可在 42 秒达成，乙还差 40 金，缺文明报待核。增至 100 金乙走 D 45 秒。删 deadline_ms 的值用 null 表达不问时限。没有可用资源证明不等于文明禁止 |
| route.travel_ms | actor 为 UnitType，target 为 Map，state 给路线键、TerrainType、通行条件和有据队形或显式未知 | 读 09、N07、N04。只算指定路径，实际障碍走 match。若所需速度或通行条件不明则 unverified，已证封路为 inapplicable |

对另外的规则族按 12.2 A 的每个注册端口声明字段名、类型、来源类别、单位、可空性与依赖。context.state 只收该版该问题允许的端口；精确完成度、余额、生产槽与当前所有权等实局状态必须用 match 轨道。前置假设缺项可补问，严禁外推。样例按问题结果展示最小字段，端口注册确定输出类型，量均保留单位和步长。可展开过程通过同版 ref、query 及 proof 回查。

**请求隔离。** 规范化 op、mode、两侧顺序和完整 Scope、ref、query 全部输入（含 null、类型过滤、目标、时点、数组、配置和前提）、语言、用途、会话权限、读到的规则与方法修订作为计算缓存身份及游标绑定。返回锚点按请求重新核发。证据用 supports 指向可见值，用户提供的前提用 parameters 从响应字段指向请求路径；复合参数引用锁定该子树全部字段。改变任意条件重新求值，不能用同条目缓存。即使请求参数指定“某科技已生效”也不能替代命中证据。

## 二　比较版本

两侧各有独立合法数据包和发布修订。每侧 data 指已发布的 19 有序清单。**已发布的清单不等于独立的完整目录证明**。缺独立目录时仍可查已核条目。如连一侧发布包也无法访问，双侧操作不可用，不得猜测目录成员。

| mode | ref 与 query | 处理 |
|---|---|---|
| endpoints | 左成员 ref、query.right 为右成员 Ref，field、unit 必填 | 精确两端有据再按原契约求差。未配对不相减。点查缺失统一 unavailable，不能据此推定新增 |
| catalog | ref 为左侧 data，right 为右侧 data。type 为同一 r3 英文类型，focus 为 null 或 {side,member}，side 取 0 或 1，member 仅指已知侧真实 Ref | null 为双向全目录，单侧焦点只筛与已核成员相交的差异。对侧不要求虚设 Ref。显式选择不可见成员或必要目录无权则 unavailable |

先核两侧同类、同域、同口径、独立目录及读权限完整性，再按 06 谱系有据配对，不能以名称做等号。双向扫描**先**求配对和缺口**再**筛选分页。返回 data.facts.changes 数组，每项含左右 Ref 数组与 change。缺席的一侧为空数组，仅表示无可给出的对应成员。每个成员和 change 分别有 65 定位；证明缺席的完整目录或退出说明也要连接 change，66 固定旧空查询、完整性报告和作用域。空列表不配虚设证据。稳定次序按类型、首个实际成员码、完整 Ref、另一侧和关系键，跨页不拆一组拆并关系。

| 证据条件 | change 与应答 | 严格边界 |
|---|---|---|
| 同义连续或已证更名、拆分、合并 | continued、renamed、split、merged，返回各自成员 | 不按改名制造一增一减，不把两支数值相加 |
| 仅右侧有，左侧完整、谱系覆盖及无前身已证，或有明确新增声明且无冲突 | added | 单有完整目录而缺谱系仍不能断定 |
| 仅左侧有，右侧满足相同缺席条件或有明确退出声明且无冲突 | removed | 同上。名称缺失不等于退出 |
| 有合法发布清单但应有目录缺件或覆盖不全 | coverage_unknown，unverified | 仅报可见项和覆盖缺口，不断言删除 |
| 两侧合法，谱系未证或存在未核别名 | unpaired，unverified | 不能因同名强配。矛盾证据按 conflict |
| 另侧访问受限，无法授权完整差分 | unavailable | 不显示缺失、候选数或哪侧受限。若只需两端已授权值，另发 endpoints |

## 三　比赛与战术的生成顺序

[20、21](../../../source/docs/architecture/entities/04-match.md#e-20) 与 [35](../../../source/docs/architecture/entities/05-tactics.md#e-35) 按先后读取。20 固定同局、来源和轨，21 通过 manifest 指向 20，35 通过 facts 指向已有 21。任何生成中的产物不作为自己的输入。服务端从请求版本与会话授权取得已有分析清单，不能从裸编号找最新评估。

| mode | 最小请求 | 返回与禁止项 |
|---|---|---|
| raw | ref=Scope.source 的 Recording，query 给 field 及 DataTrack 型 track_ref。尚无 20、21、35 时仅核合法原件、来源摘要、原轨、已核局号与同版规则；若 20 已有可选给 manifest 再验成员。单局 Scope 仍含时刻、可知截止、视角、轨道及揭晓。仅查定义不需局内对象或实例地图 | 从获准原轨和包取生成所需值，写入暂存结果与证据。如运动问题依赖成员或地图，缺者不能推时长。未知构建仅保留合法原码。不得引用将产生的 21 或 35 |
| facts | ref 为 21 内已核主体，query 给 fact 及 field，不接受 tactic | 按 21.manifest 核 20、来源和成员。独立取 M 有效值与证据，未做 35 不妨碍 M。不能倒推选择、事后获知或假设 |
| options | 在 facts 输入上指定所需选项问题及其可知截止，必要时给 deadline_ms，不能传 tactic | 按当时信息生成 L 的规则输入、可行条件或待补，不称为已有 35 的实际判断。可在此基础上形成 35。没有冻结所需证据时不补假结论 |
| joined | fact、field、tactic 键必填。tactic 为已存 AssessmentRevision 或 null 请求同时报告缺项 | 先独立求 M，再核 35.facts 等于输入 21 且同局、视角、时界、方法和覆盖相容。无 35 或已获权但引用不相容，仅留 M，L 记 unverified 与可见缺口，禁止退到旧版或重算假冒既有结论。显式请求的受限对象无权先拒整单，可另发 facts |

field=outer_u 只读本包布局属性，field=duration 需四人同速、可动和路线通行证据。field=decision.slack_ms 才需要训练目标 deadline_ms 和初始可动依据。原轨可知截止 cutoff_ms 与业务目标绝不互代。每种非时限查询不得要求占位截止目标。缺必要对象属性、轨道空窗或工作版本不兼容时阻断相关派生项，原始有权字段和无依赖 M 项可以保留。w2 是已获权且 35 所含同域机会有据的 joined 正例，查询本身不创建 35。w2 的 build_missing 是模拟接收侧原件缺映射，客户端的期待版本不能建立映射。原件仅有局号而无合法原轨或构建时不提供有效计算。

图谱、复盘与战情室的已存对象读取沿各自端口。构造知识候选、生成报告和创建推演分支分别依[双向交接](claims.md)、既有复盘设计和 74 的写入职责，不能用已存对象的查询反向要求上游先产生输出。


## 四　教学向量的环境和返回投影

[ports.json](ports.json) 各项给出独立输入环境 given、实际消息 request 和完整预期 expect。given 由测试端布置，不从客户端读。各项分别从空环境构造，同名占位标识不跨用例共用缓存。除交互对照 w8、w9 携带返回点外，其余为无界面返回点的契约测试。w8 缺证时不签出可恢复的返回凭据，w9 重新核验后核发新凭据。其余交互式返回见 [六端基准](requests.json)。目录中给定完整、缺失、不可访问等情形为本地测试设定，不能因入参声称完整而豁免查证。

- h1–6 和 t1–4 的依据取 [12.2](rules.md) C4 与 C1。HP 的 /teaching/attack、armorBuilding、armorUnit、order、tech 分别定位基值和建筑额外分量、两类目标防护、执行顺序与升级量。/teaching/tech-a、tech-b、route-a、route-b、slots 分别指文明开关、路线和槽规则。各项位于该例假定的已核教学清单。hit.hp 以 damage 量返回，research.route 返回 feasible 及条件成立时的路线和完成耗时 finish，或不成立时的缺口。完成耗时从 context.at_ms 起算，和绝对 deadline_ms 比较时先加起点。可行性为假也可成功求值。
- s1、s2 的 aliases2 读有证更名关系及另一独立科技，按码 t1、u2 排列。d1–7 的 directory0、directory1 加例号分别为已授权左、右侧覆盖核验和成员定位，pair 加例号为谱系证明，其中 d7 另带变更项下标。d3 所缺为完整性，仍有右方清单。d4 确有对应性资料缺口。d6 的左目录不可见，拒绝时不返回标识。d7 使用完整的三个变化组，先合并后分页，已核不变项在本例为空。
- m1 的 position 是原件 fg1 下已登记且 track_key=observed 的 DataTrack 身份，查该局绑定的固定布局，不读尚未创建的对象。m2–7 另取 FactRevision/facts@1 及其已核 MatchManifest、同代领队、地图和成员。/teaching/formation 为四人同速、通畅的原轨前提证明。/teaching/choice35 为 35 所用原决策快照和机会的证据，发生和可知以当时事实为准，事后汇编时间不作当局可知时点。m6 的 different@1 合法可见但 facts 指向另一修订，只保留兼容的 M。m7 无权查看所点表示的战术版本，整单拒绝。独立 M 另走 m2。m3 的 input 是生成依据，不得作为已存 L 或实际选择输出。


**两种入口的依赖必须相同。** w2 是交互，m4 是无返回点的批处理。相同请求语义、权限、范围和输入版本下，两者除请求号与返回凭据外的结果字段、证据、限制和参数相同。此处 M.duration 是具体时点整队可执行的行程，最小证明组同时需要 layout1、speed、formation 和 ready。前两项给定义，后两项分别证同一队伍和通行条件、该时点所有成员可动。35 不能替代上述任一项。w0 的条目行程只回答规则条件值，不依赖某局可动。

w8、m8 删除整队可动证明，主体和其余证据仍有权。所问的 M 行程与 L 时间判断均 unverified。返回 gap=group_ready 和空证明列表，独立的距离属性可另查。w9、m9 重新取得同一证明的合法访问并刷新会话和代次，重新核四项后才能恢复。若原始字节、报告或依赖已变，按新修订另发请求，不能套用此恢复样例。

