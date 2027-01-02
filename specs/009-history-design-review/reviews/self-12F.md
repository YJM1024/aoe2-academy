# 12F 作者自查与修复记录

## 候选 1 · 初稿与组内修复留痕（已退回）

1. **任务号**　AOE09-13 · r1 Step 3/6，共用 Spec Kit 009 r1 Phase 5 US3，[T049、T050](../tasks.md)。
2. **责任人**　/root/wikief/f。仅本人负责的 [12F 正文](../snapshot/specs/009-history-design-review/12-wiki-data/12F.md)及[课堂验算](../snapshot/specs/009-history-design-review/12-wiki-data/12F.py)。上交 /root/wikief 核验。本记录不代替任何独立验收。
3. **候选版本**　009 r1 第 12 阶段 F 作者件。文件摘要见末表。没有修改正式基线与旧试点。合成材料按题隔离。
4. **原始依据**　[交接](../snapshot/specs/003-design-pyramids/history-review-handoff.md) §4～10，[原 US21](../snapshot/outputs/design-pilot/kpx-01/source/specs/003-design-pyramids/spec.md) 的 FR-075～077、SC-030，r17 T079～081 及 r18.1 时点，独立[试点 US27](../snapshot/outputs/design-pilot/kpx-01/work/specs/003-design-pyramids/spec.md) FR-092、SC-038、T106～108，[获批方案](../snapshot/outputs/design-pilot/kpx-01/第十二阶段设计方案.md) 三之 6、四，首次全局退回原件（本地存档）的三个阻断，0002/out 的 design、contracts、ports、evidence §2～6、fixture、opportunities、requests、ports.json 与本次 scope、trial、extension、resume.json。退回原件仅作历史核验，非执行依赖。
5. **检查方法**　先手算 84÷2、100÷2、双槽 12000−5000+30000、单槽再加 20000，核两类目标、同名词典、单侧增删和独立 M。再由程序从给定材料和登记产生投影，全响应与原预期按 JSON 值逐字段比对，数组顺序和布尔类型必须相同。逐个改关联号再验，任一有证明的结果改第一个支持为未定义路径须被拒。原程序未运行。按规格、计划、任务及 G2 逐项对照，追溯表反查命中 63 个 T049/T050，7 规则设计与 56 供给边界，32 处正文相对链接和显式锚点逐一定位。
6. **预期与实际**　[公共题](../snapshot/outputs/design-pilot/kpx-01/12/0002/out/requests.json)六端各成功、降级、撤权、恢复，24/24 同预期，18 项含数据，56 条 65、186 个支持、53 个参数。另[追加题](../snapshot/outputs/design-pilot/kpx-01/12/0002/out/ports.json) 30/30 同预期，28 项含数据，77、144、31。原退回逐项以 h1～6 的 13、7、16、10 及两缺口，t1～4 的 42000、差 40 金、未知、45000，s1～2 两种消歧，d1～7 的增删、缺口、更名、拒绝和全集，m1～7 的 84、42000、候选 6000、正式 6000、缺版本、错版本、受限复测。w8/m8 与 w9/m9 同验删证和重取。附题首个续排与 resume.json 完整一致，双槽 37000、单槽 57000，p 从 1999 增至 2000 恰翻转。p 未知时分别给 [42000,47000] 和 [62000,67000]，单槽即使确定迟到仍有缺证。附题 travel1 及整包换速分别得 42000/18000 和 +23000。仅单换距离仍 −2000。
7. **失败及修复**　首次全比 t1、t4 的 supports 顺序颠倒，已改为先 feasible。EF-F1 最后一侧未获历史权且 epoch=6 时六端均误返回刷新，改为先核全部历史权再核代次。EF-F2 旧点查定位套同键新批会给刷新，改为无权先拒并核受信任回执。EF-F3 在修前 12F.py（d73c5d9dffcce1f658a45b17b7108b065b6c33a6fbc679ab8d65dd9cee38e0f2）仅筛退出、改名时曾误连 pair-d7-0，改按原完整组定位，字段路径仅按输出序。EF-F4 修前 fb008ad9877150fc2eabf07141b6628f5352a51eea65ef28cc88bb4f362af41c 停用题面仍可见，共有揭晓权但未持有题面也可揭晓，改为先核在版、必需题面、名册和主持。AB 交叉发现 Evidence 或 GameObject 查词遇类型限制，已与 A 对齐为登记类型空集合，未登记仍拒。另自查修正续页起点、截止未绑定及跨空间返回语义，跨空间拒绝，跨代次刷新。
8. **复验**　Python 3.12.16 执行 `python3 -IBS specs/009-history-design-review/12-wiki-data/12F.py`，另从 / 用绝对路径执行，返回码 0。上述全部原题和附题通过作者检查。恢复 I 仅有长度读 84 不读时长，有全套时读 42000，但已撤 M 的旧 ref19 或 event 仍拒；撤 alpha 后 beta 重发同样处理。课堂改一人或主持权限后共同结果收窄，另一房锁定不能替代本室。103 秒页无受限行或迟到行，104 秒新读可见送达，不可旧游标续读。
9. **缺口**　仅登记的离线合成输入。最薄弱处为实际授权与撤销同时发生时所有在途读、分页、导出、答案和副本的一致性，须由工程联调。真实源、服务端时钟与许可、并发切换、性能、模型、页面均未实测。公共图谱和知识审定归 11，页面和可操作回位归 13，课堂系统、经验有效性和实际比赛执行不能从这些测试推出。当前专题没有页面义务。组审、联合及独立接手、整审、框架和用户验收均另记。
10. **证据位置**　12F.py 的 replay、audit、resume_test、edge_tests、editions、session_tests、partial_test、teaching，从同版原件可复验。程序输出含每例状态和连接数，标准输出 SHA-256 为 `a4d1c9b93bb6bcf757c22cabbdef43306c75bb7dd5bcc4d900ae794893df6702`。原文与端口逐段出处见 12F.md §1～9。仅 12F 两件构成作者候选，本记录外置避免自引用。

|作者件|SHA-256|
|---|---|
|12F.md|adb83f1882770c1471b098700752cbf7990e1857b88bc2977ee01032c6f16e12|
|12F.py|8f7c966dfbe20fd1b9e2bdbcaaff17ae96203cee1f14273f0cb4644ca5aa733c|


## 候选 2 · 作者修订与复验（已退回）

1. **任务与作者。** 009 r1 Step 3/6 Phase 5 T049、T050，按 T052 原作者返修要求执行。本人 /root/wikief/f，交 /root/wikief 复核。未转派、未改原件，独立复核另做。
2. **版次。** 适用完整候选 1 的 0524c6e593e63fe92ae84f75d9150594b14afa3020b2a10002f5814f3e7138d4 退回。修订后 F 为四件，末表取代上方候选 1 两件签注。本轮含配套 JSON，未更改公共旧题的任何期望。
3. **原始依据。** 复核修订分工（本地存档）、[六人专业意见及原件](12-expert.md)、原始四类反例（本地存档）、主会话实走（本地存档）。另回看原[产品范围 F47～52、F61～66](../snapshot/docs/capabilities/product-tree.md)和[技术 L2、L4](../snapshot/docs/capabilities/capability-tree.md)及原 T049 适用项。前版依据与责任保持不变。
4. **方法。** 先用原版 12F.py 在内存重建 m1/w2 空组合、d1 缺右成员、h1 与 t1 布尔错型、w0 原词、FG-02/B 已见根。再检查同类嵌套、当前与历史、失权、重发和错配。对照 12A 的词录、地图和更名，12B 的实际属性、时代与观察，12C 的题源和时钟，12D 与 12E 的许可提案与发布。每个新场景有独立预期、原始材料、实际调用及失败判据，原 54 题另作全量回归。
5. **失败再现。** m1 缺构建实出 KeyError('subject')，m1、w2 五键空被误拒结构。d1 改右侧 old 在 7/6 两代分别不可用、刷新。h1.tech.revision、t1.deadline_ms 改 true 后是结构错、刷新。原码 outer 点读不可用。Amy 已见整局仍被计未见。候选 1 t3 错误由专业意见与主会话留证，复现时 B 已改，不冒认原组合重跑。旧 E 授权时刻问题由同版退修原件锚定。
6. **修复与应得结果。** 结构先递归到底，核显式成员再查版本。完整 null 输出 build_required，无主体或无原码只给 gap=build。d1 均 unavailable，错误内层值一律 invalid_request。t3 已证缺 A 优先 conflict，保留 actor 缺口。四个合规原词均回 42000。先按人核查所有源根及完整同题名册，已见任一局根、同系列、同根衍生、缺历史都禁发盲题。缺任一室或一位原答、原答缺依据/方案/信心均不得揭晓。基础授权起点挪至 30、却在 18 取得的原件不能发，独立长度仍可取。
7. **二次自查所见与处理。** EF-F5 在中间稿 1c2b618b52fad8a1f1e48d1d669c0318f3750f8a317b593115d544ae9dd8b89d 实测同号换 h2 可给 h1 签出错误目标读边。改为按完整请求与原环境复算比对后才写 66。另将独立观察四个来源分开定位，旧默认时界不能校验加宽的窗口。回位最初沿原入口参数 /query/term，现场缺该路径（12c4ce0da086ac6d39f523605029c2442384828cf741469d7999b6f6a3ddcfd2）。修为 /query/key 回查 original，保留真实 open-first/open-new，重冻示例并复验。自定义包查询 GameRule 原提示刷新，已改为同一合法目录的空查。组审又发现 right_missing 仅影响战情室，更名仍给 +5。修后在更名和距离题分别撤去左右数值，均仅给有据项，复核无差值且无缺失项的支持路径，失权整单拒绝，恢复再算。
8. **复验实际。** Python 3.12.16 使用 -IBS 从仓库根与 / 执行 12F.py。原题 24/24、30/30 完整响应一致，证据与参数分母仍如候选 1。累计 1040 个整数字段出现位置逐个错填布尔，分别叠加旧代次和撤权，全为结构拒绝。四词各 11 步均为 4 成功、2 拒绝、4 成功、旧键刷新，8 个原位凭据及 66 原请求可回查。两地图八组配置、双端 30→35、属性 40/8/1 与 180/5/3、理论 16 与受控实损 16 或 15、局部缺证与错误时界均核。两用途各验使用 29、30、999、1000 及迟获权，前后边界为拒、取、取、拒。查全文 40 个相对链接和显式锚点可达，追溯 63 项的 F78.03 已指回第 2、7 节。
9. **剩余边界。** 仅核课堂授权、预置原件、已知完整名册和给定题的设计语义。实际票据、真实权限、跨服务并发和事务、写入答卷、真实学员跨库识别、在线录像访问、教学答案投送、现场性能、费用及 13 页面均未验证。最薄弱的是服务能否始终取得所有房间与来源当前状态。缺名册、曝光、身份、许可或回执不能以正例替代。自查不构成组审或交付。
10. **定位。** [正文](../snapshot/specs/009-history-design-review/12-wiki-data/12F.md) §§2～9，[脚本](../snapshot/specs/009-history-design-review/12-wiki-data/12F.py) 的 compound、misbound、dictionary_test、stats_test、routes_test、rooms_test 与 editions，[窗口依据](../snapshot/specs/009-history-design-review/12-wiki-data/12F-window.json)、[完整报文](../snapshot/specs/009-history-design-review/12-wiki-data/12F-cases.json)。报文为演算导出的冻结对照，同时用独立断言核事实、原词、位置、凭据及逐条回查。标准输出 SHA-256 为 `23644b2bca66d683ab28be35b26dba49d87905fac71647fb47166d9e7af66acb`。

|候选 2 作者件|SHA-256|
|---|---|
|12F-cases.json|7ac4461b3dcf68d122a0d7fa659e3167d905c208d68494ad8e453ed371e5ce43|
|12F-window.json|91f445d44f7c234483a1d79d1fd50ea67c1f479e07fb85679ca75cea6b065623|
|12F.md|bcbf67da2b7f6222a01776db33476fa6cfc0cb45f615bdb3f5552d44785df82c|
|12F.py|c52eb24b2f517257e6a80da6bc74174e2f2e20e01e165a95f7d62372228522ed|


## 候选 3 · 作者自查（已退回）

1. **任务和责任。** /root/wikief/f，AOE09-13 r1 Step 3/6，共用 Spec Kit [009 r1 T049～050](../tasks.md) 及 T052 退修。交 /root/wikief 复核。仅离线教学设计，未改 0002、公开消息和正式口径。
2. **本次版本。** 候选 2 整包 ec545a93a7c374b9894d8b517e4752bf9ad4e687db78cb2dd8aa723d50ccd046 的 F 脚本 c52eb24b… 有误，以上结论只保留为修订历史。见首轮退回（本地存档）、本轮六岗原文（本地存档）、主会话追加复现（本地存档）及分工（本地存档）。本次修改 12F.md、12F.py，两份 JSON 对照原文未动，均随新组合重验。
3. **依据与分母。** 续核候选 1 第 4 项的原要求、[0002 公共约定](../snapshot/outputs/design-pilot/kpx-01/12/0002/out/contracts.md)第 41～42 行、[观测时段](../snapshot/docs/architecture/entities/common.md)与[66](../snapshot/docs/architecture/entities/08-execution.md)、[跨局样例](../snapshot/outputs/design-pilot/kpx-01/source/docs/architecture/cross-match/cases.md)第 7、13、29、31 行及[七窗表](../snapshot/outputs/design-pilot/kpx-01/12/0002/out/opportunities.csv)。查 trace.csv 的 T049 计 7 项规则、56 项供给，逐项反向核 edges.csv 共 102 对，含双端 64、外部技术 21、外部功能 17。正文 43 处相对引用与锚点复核可达。
4. **原错实测。** 在改件前取 s2 的 t1 点查，隐藏时原 7 和 6 代均不可用，清空发布组合后却成 build_required、refresh_scope。地图修订改 2 同样失守。地图 1→5、3→4 人，h5 换目标、t1 改截止 44000、外圈撤别名后换 outer，都可将同号同值的旧答误记到新筛选。B 在并行修复，另从本轮封存包内存读取原 12B.py 与 12B-stats.json 配合未改的 F 再测，四种样本皆记空窗 [5000,5000] 为命中。stats_wider 生效点改 4999 时空查错误回到 5001 截止。
5. **读取身份与恢复。** 预期显式无权先拒，异次不可换证，重试可新签。rights_test 在空组合逐处错填 209 个修订，分别配旧代和当代，全部三键拒绝。另验合法入口、隐藏、来源目录、回位原词与别名撤销。invoke 同次取数并冻结请求、给定态、实际读边与输出。read66 用原凭据取副本。misbound 对 9 对同号同值作双向错配，另查无据、伪造、篡改、重试及原权限撤回和新授权。routes_test 四词各 11 步，另换打开请求号，读回 original 均为实际原单。
6. **受控观测。** 预期 4999、5000、5001 各占一个非空毫秒窗。observation_test 核九种给定态、三点和两个生效时刻共 54 组，实测同刻序缺失不投影。stats_wider 在生效 4999 记零命中与截止 5003，补 OBS1-late-fix 后命中且定位一致，退回原目录又空，旧记录未改写。无样本许可未扫与直接撤权拒绝另验。
7. **口径与实绩。** 先按原文手核。FG-02/B 采用表示在 [−46,−42] 秒内启动，已知途中受阻且晚到 3 秒。−43 加 4、−42 加 3 均可解，−41 加 2 与分类冲突。增加 1 毫秒前两者分列及时和迟。ferry_test 独立读七窗，分别按单窗、共享扫描和全域各九个增时值核 E.rejudge 的逐窗原分类、资格、及时性、实绩及凭据。全域 6001 原标记 3/4，新时限为 0 是、1 可判、3 待补。7001 原标记 3/3，新窗无可判分母。w3 的 counter_scan.choice 与 E 原选择取件一致，撤协议、选择、任务、抵达或案例授权不再给反例。独立前提仍可读。
8. **原件回归。** Python 3.12.16 分别从仓库根和 / 用 -IBS 执行 12F.py，退出均 0，标准输出 SHA-256 为 dd5202f12ed566163ec31a771daaa9b0b85b1c82b29e2129f2c5e4e9dfa519f0。原 24/24 和 30/30 逐字段相等，18、28 个带数据答复均可同次回查，拒绝无回执。65 及支持、参数分母仍为 56/186/53 与 77/144/31。1040 个整数位置各叠加旧代及撤权。另验在研、授权传播、跨房与曝光、地图、更名和属性，不计入原题数。
9. **残余风险。** 凭据仅在本次运行的受托上下文存在，旧边回查另需留存与审计许可。真实持久化、跨进程一致性、访问控制、外部票据、线上撤销、真实历史记录、模型和设备性能未测。真实名册和题源覆盖、跨系统授权与撤销最易失真。任何一项无法核验须按正文停止相应用途。此记录仅为作者自查。
10. **签注与交接。** F 作者按上述结果提交[正文](../snapshot/specs/009-history-design-review/12-wiki-data/12F.md)第 3～9 节、[演算](../snapshot/specs/009-history-design-review/12-wiki-data/12F.py)的 replay、rights_test、misbound、observation_test、routes_test、ferry_test、[原窗口](../snapshot/specs/009-history-design-review/12-wiki-data/12F-window.json)及[完整案例](../snapshot/specs/009-history-design-review/12-wiki-data/12F-cases.json)。AB、EF 与整合方按实际 invoke 凭据复验，专业审查及后续接手以重打包版本另行判定。

|候选 3 作者件|SHA-256|
|---|---|
|12F-cases.json|7ac4461b3dcf68d122a0d7fa659e3167d905c208d68494ad8e453ed371e5ce43|
|12F-window.json|91f445d44f7c234483a1d79d1fd50ea67c1f479e07fb85679ca75cea6b065623|
|12F.md|69e1761a5468d6922a4266134467fb0eeebd9075c077369886e945a3cb90f1d8|
|12F.py|0100ef0aabb37737f1594a463b3446ea2f4c9a453c199f06892247cf73ee2acf|


## 候选 4 · 作者自查（已退回）

1. **责任与任务。** /root/wikief/f，沿用 AOE09-13 r1 Step 3/6、[009 r1 T049～050](../tasks.md) 及 T052 退修。仅改本人教学设计、演算与本自查，提交 /root/wikief 复核。无发布、模型外发和旧试点执行。
2. **版本。** 候选 3 归档 ed9cdd9c18ef7d419ce5ea19b8fb1706b846478a248dcecc3e182b579017b711，F 原演算 0100ef0a… 的三项退回按本轮六岗（本地存档）、主会话复现（本地存档）与本轮分工（本地存档）重验。前版记录仅存历史。候选 4 改 12F.md 与 12F.py，JSON 两件内容未改，实际用新组合重读。
3. **原件。** 沿用首版第 4 项所列原始要求。核[六端](../snapshot/outputs/design-pilot/kpx-01/12/0002/out/contracts.md)授权次序、[操作约定](../snapshot/outputs/design-pilot/kpx-01/12/0002/out/ports.md)第 13～21 行、[本课词录](../snapshot/specs/009-history-design-review/12-wiki-data/12A-origin.json)、[科技目录](../snapshot/specs/009-history-design-review/12-wiki-data/12B-route.json)、[工费](../snapshot/outputs/design-pilot/kpx-01/12/0002/out/vectors.json)与[在研](../snapshot/specs/009-history-design-review/12-wiki-data/extension.md)。订正上轮自查第 3 项的跨局行号，[原文](../snapshot/outputs/design-pilot/kpx-01/source/docs/architecture/cross-match/cases.md)的定义、B 窗、判别与原局回查依次为 7、13、30、32 行，29、31 为空行。实际凭据使用的 7、13 行未变。
4. **原错复现。** 改件前 t1、h1、resume-01、stats1 换 layout2 与 layoutC1，清空发布组合。16 次错误中，第 6 代八次刷新，第 7 代八次要求补版且签出凭据。t3 补至 100 金，起点 3000 与 3001 均只得 actor 缺口，明示甲后却从按期变迟。完成项 B 与 ABCD 均冲突，旧内部凭据只见零命中与空依据，不能辨别共同先修与逐文明排除。
5. **来源核验。** 已将步骤改为先查实际 source 登记、再核所有成员、最后核授权代次与发布组合。side_test 逐侧替换来源，原发布组合、错组合、空组合各配当前与旧代，六端共 1008 次错源均仅三键拒绝、无凭据。另查清空回位的各端、历史、两图两模式、缺版与恢复。有权共享地图模式不合要求刷新，错误来源没有该成员先拒绝。
6. **排程与依据。** research_test 固定早期无在研，按已知时长手算双空槽完成与余额。288 组逐一核文明、起点、余额、完成项和截止。甲乙起点 3001 最早 45001 与 48001，穷尽时可同时否决综合可行性及及时性。3000 时甲恰到，甲缺 1 食与乙迟到并存则仅否决综合可行性。另验未穷尽目录、共同缺 A、各自禁用、补 A、已完成和两种同答错证。route_scan 来自实际求值。correction_test 从六份原凭据反查共同先修、乙限制、乙目标、工费和槽，分别影响 6、4、2、4、4 份。
7. **二次联查。** 集成时复现原历史条件加 current_changed，t1、t3、stats、地图原答误变为不可用。现按实际侧处理当前切换、右侧切换、历史失权与右侧失权。control_test 含当代与旧代、空与完整组合、当前与历史混合、左右及全撤共 1104 次，原 given 保留。再核两次重授。原预核与执行分取规则的做法改为一次性凭据，F 据同次 resume_scan 核实主体、登记、环境与实际应付，49 食仅报缺口，50 食足额后才调用 B.resume。
8. **实测结果。** Python 3.12.16 用 -IBS 分别从仓库根和 / 运行 12F.py，退出 0，标准输出 SHA-256 均为 565501ff63bd1dd7a9e1aa9c80586e098910c4e49257a9a166b7731de50beae2。原 24/24 与 30/30 各字段一致，18 与 28 份有数据，65、支持、参数分别 56/186/53、77/144/31。前轮 1040 错型、209 错修订、9 对同值错证、54 组 OBS1 窗、七窗两种分类及授课锁答随同回归。trace.csv 63 项与 edges.csv 的 102 对逐项相合，正文 45 处相对链接可达。
9. **边界。** 只对登记的合成题和固定版本原件核验。真实身份和许可、持久回执、服务间事务、撤销时延、真实排程与教材权属均未验证。最大的剩余风险是跨调用实际来源或许可变更，工程必须在使用前重新确认对应版本与授权。未穷尽目录不外推，未知文明不给选定路线。
10. **作者签注。** 已于[正文](../snapshot/specs/009-history-design-review/12-wiki-data/12F.md)第 3、4、7 节及[演算](../snapshot/specs/009-history-design-review/12-wiki-data/12F.py)的 source_side、research、reschedule、side_test、control_test、research_test、correction_test 固化结论。连同[窗口](../snapshot/specs/009-history-design-review/12-wiki-data/12F-window.json)与[完整报文](../snapshot/specs/009-history-design-review/12-wiki-data/12F-cases.json)交组审。此处只签作者自查，后续以同版组审及独立复验为准。

|候选 4 作者件|SHA-256|
|---|---|
|12F-cases.json|7ac4461b3dcf68d122a0d7fa659e3167d905c208d68494ad8e453ed371e5ce43|
|12F-window.json|91f445d44f7c234483a1d79d1fd50ea67c1f479e07fb85679ca75cea6b065623|
|12F.md|c7ff6e7a270e5b103fc5e6fe18f17523357fda59f4dc6989c521d311d6aeee9f|
|12F.py|5873d11caa4f4fb133dcc8a413aca407fa790292ad68a7ccfaf2dab06640d789|

## 候选 5 · 作者自查（整包退回）

1. **责任与版本。** /root/wikief/f，沿用 SpecFlow AOE09-13 r1 Step 3/6，Spec Kit [009 r1 T049～050](../tasks.md) 与 T052 退修。按本轮分工（本地存档）、六岗原审（本地存档）和主会话复现（本地存档）改 F 交件，交 /root/wikief 组审。原归档 1a2c7bfd1ef49ae739a98edcbb26853382946361c39e073b87be5c902e642e75 的意见只对该版有效。
2. **原件与义务。** 沿用首版第 4 项所列需求。核[接口](../snapshot/outputs/design-pilot/kpx-01/12/0002/out/ports.md)第 36～45、68 行、[公共约定](../snapshot/outputs/design-pilot/kpx-01/12/0002/out/contracts.md)第 43、48 行、[原目录](../snapshot/specs/009-history-design-review/12-wiki-data/12A-origin.json)的 units、words、aliases、vocabulary 及[名称裁决](../snapshot/specs/009-history-design-review/12-wiki-data/12A.py)。[追溯](../snapshot/specs/009-history-design-review/12-wiki-data/trace.csv)逐行核 T049 的 7 项规则、56 项供给和[对端](../snapshot/specs/009-history-design-review/12-wiki-data/edges.csv)的 102 对，双端 64、外部技术 21、外部功能 17。
3. **归档复现。** 在内存中分别给原 titleProof 左、右原名单条反例。d5、d7 和两端题均误报 unverified，和空证明同答。单改属性名时目录 ok、端点 unverified。全部改齐为同名有证时目录认延续，数差却消失。旧 66 不能指出相反材料。另核同文重复和异文重复，原本都能报冲突，仍需保留。
4. **裁决与同次证据。** 在[正文](../snapshot/specs/009-history-design-review/12-wiki-data/12F.md)第 4、7 节和[演算](../snapshot/specs/009-history-design-review/12-wiki-data/12F.py)的 name_input、name_read、renamed、directory、lookup 统一读同一份课堂材料。实际事件按 uses 定位。冲突、缺件、查空、未准读取分别记。名称相斥时只留独立事实，无差值、无虚设配对依据。单位错与原名相斥、右生命缺件叠加时仍报 conflict，并列 unit、mapping、profile。
5. **正反复验。** name_checks 实走 20 组，核 221 份有据读取，另查拒绝情况。手算原件更名与同名有证明均为 35 − 30 = +5 hp，仅同名不相减。再按原审两处原件入口同步替换，三题各试空数组、缺字段、左反证、右反证、同文重复、异文重复、属性名、登记名、两名同改但证明仍旧、有证延续及恢复共 33 次。前两种 unverified，中间七种 conflict，末两种 ok。空数组 present 为真，原件缺字段为假。
6. **二次修复。** 组内发现只删 old 或 new 后更名 65 随列表前移。改为按左右成员登记。directory_evidence_test 以独立原件副本删两项各一次，d5 与 d7 各取左、右、全册三种视角，逐页核 12 组。更名依据仍为 pair-d5、pair-d7-2，supports 指实际当页。再分别去掉 u1 或 u2，当前和过期的旧称与差值点查都拒绝。
7. **回位与授权。** name_pages_test 实测目录和词表 92 页，核四对同答异据、错领凭证、重发和换权。position66 的实际材料不同就刷新，失权先拒。另从 C.sample 的两用途分别将 M.R 的 valid 右端、revoked_at、retain_until 单独设为 31，经 C.derive、D.propose、E.publish、F.published 实查时点 30、31。共 12 对读数，30 为 42000 毫秒、84 单位，31 时前项不可用而后项仍在。
8. **同版全量。** Python 3.12.16 用 -IBS 从仓库根及 / 两处运行 12F.py，退出均 0，77 行标准输出 SHA-256 均 f2f03861cc75b1866862893136a6119976cf31c93a124ee5c07b4866f2d545b8。原 24 与 30 题逐字段相合，含数据 18 与 28，65、支持与参数分别 56/186/53、77/144/31。含上轮 1008 次错源、1104 次控制、288 组排程、原窗口、在研、观察时段和锁答回归。正文 47 处本地引用核验可达。
9. **边界。** 仅验登记的离线设计和合成题。name_ 给定态各自独立，真实改件必须另核发布范围、会话、授权与材料。当前进程内的句柄、课堂给定代次及定位不能证明实际权限系统、事务一致性或持久化。发布审批、在线撤销、真实地图和页面交互另验。未改历史原稿、未运行旧试点、无工程和外发。
10. **作者签注。** F 按下表当前字节完成作者自查，两个 JSON 原样留用并实际重读。旧版签注保留为问题轨迹，后续以同版组审和独立复核为准。

|候选 5 作者件|SHA-256|
|---|---|
|12F-cases.json|7ac4461b3dcf68d122a0d7fa659e3167d905c208d68494ad8e453ed371e5ce43|
|12F-window.json|91f445d44f7c234483a1d79d1fd50ea67c1f479e07fb85679ca75cea6b065623|
|12F.md|f6b59d810c81a46ad839fe5d05fd34916fff1c2be175e6cd86dfd75c80b272f2|
|12F.py|142eaf7dcbd704713e356f7dc58f88a15d91e00c6c59b6b855ec703e0c97e643|

## 候选 6 · 作者自查（整包退回）

1. **责任与版本。** /root/wikief/f 沿用 AOE09-13 r1 Step 3/6、[009 r1 T049～050](../tasks.md)及 T052 退修。按第六轮分工（本地存档）重核 F。上轮 F 专业结论只属于归档 65b0c6ab04f43ebeb2488e3ac956c9bfd62e9a9dc3d4e4d7486ced34f0b6da95。
2. **依据与范围。** 沿用首版第 4 项的原始义务，复查六岗原审（本地存档）、主会话复现（本地存档）、[A 词条登记](../snapshot/specs/009-history-design-review/12-wiki-data/12A.md)和[原料](../snapshot/specs/009-history-design-review/12-wiki-data/12A-origin.json)。trace.csv 按设计列含 12F.md 与 T049 两种筛法相同，7 项规则和 56 项供给。关联的 102 对按 edges.csv 位置为 64 双端、21 外部技术、17 外部功能。按端点落在 F 的 63 项内重分，41 对两端、38 对仅功能、23 对仅技术。
3. **失败复现。** 归档中抽取 A 和 F，在内存给 G1 海岸 coast1 第 5 号行拆分模式，加入区分释义，调换行序。检索合法但点读总取第一个，其中两次跨模式。标准行重复时自定义误取标准。前插布尔修订时两个模式都给错释义，空模式字段触发异常。缺行、共享单行另作对照。公开 65 原来只到整册。
4. **修复和交接。** [演算](../snapshot/specs/009-history-design-review/12-wiki-data/12F.py)的 dictionary_entry 与 word_locator 核原入口、回位和点读实际登记一致，定义 65 定位至选中原行。地图在同次调用中取原册、地图包及配置，公开 65 仍指对应地图，内部 66 有实际词行、配置行及选择条件。见[正文](../snapshot/specs/009-history-design-review/12-wiki-data/12F.md)第 4、7 节。
5. **独立正反对照。** mode_test 用原行组成 13 份输入，交叉两模式及原码、本名共 52 组。查两个同名模板并独立点读 A 和完整 F 请求。失配时连旧代一并核拒绝。合法时核来处、原行、模式、释义和配置。标准两人 small、wide 分别 100、160 食，自定义 c1 为 0。另对两册全部词条逐合法模式取原码与本名共 30 次，带回位的定义 65 与 66 路径逐行相等。英语两模式原码可定位时按原课堂刷新，中文名不在该语种中时拒绝。
6. **分页与恢复。** 现有分页覆盖地图配置。第一页 small，续页 wide，重复请求稳定。只把后页食物改到 167，旧页失效，首页重查后可读 167。行序变动时即使释义相同，原行定位变化也应刷新。模式变动、旧权、重复登记及恢复另测。
7. **联验退修。** 首跑时改默认定位误伤原外路案例的四次规则引用，恢复原册定位，仅定义题使用行定位。补正 mode_test 的启动参数。再现独立改名、别名撤销导致地图配置被拒，已按 23 个登记词情境、两种模式验 46 次。旧代遇未知地图给定曾只报刷新，改用 map_scenario 先辨许可，双模式、双代次、三种未知和地图失权共 16 次只给不可用。map_food_missing 旧代刷新，当代仅缺食物数据。
8. **组检追修与同版重验。** 首次自查后，组检发现布局错误依赖显示词条。复现只重复 G1 的 outer 词录就有 18 次异常，换 G2 有 5 次。原演算 3d1ae602 的自查作废。依[原约定](../snapshot/outputs/design-pilot/kpx-01/12/0002/out/ports.md)第 58、69、72、74 行和[原例](../snapshot/outputs/design-pilot/kpx-01/12/0002/out/evidence.md)第 93 行，与 A 重新核固定成员、布局、规则与对应。第 5 节和 fixed_read、explicit_layout 分开登记实际取用与来处。fixed_test 两册七种词面更动共 140 次并另查配对缺失、冲突、删成员、封路、仅反例、真实缺速和缺距离。缺速 w0 保留 84，右侧失配 w5 保留有证基线。再将 G1、G2 的词录各重复一次，各跑原 54 题，前者只影响带词条入口或来处的 9 份，余 45 份不变，后者 54 份不变。原题 24 份带 layout_scan，逐条回查 183 项实际定位，其中 member、layout、route、pair 的事件数为 52、37、16、5。

    组检再退回位适用范围。2586a541 中 w2 无词条记录时异常，w3 只撤反例或协议却未刷新。现 position66 只核实读词条的指定课堂请求，其他合法回执返回 None，空视图不能借用。补 position_test 验 7 个域外请求、5 个答复变化、同答换位、重发与撤权。第 7 节列其他业务回位的必要版本与验证边界。前次自查由本次替代。

   A 脚本 eb194fd8、词册 930caf93 与本次 F 同组，在仓库根和 / 串行用 Python 3.12.16 -IBS 运行 12F.py，退出 0，81 行标准输出 SHA-256 均为 a718ad9d2dfdb948ad4808487d28d2c9a408ea40965c2698aca6c5c3b7cb5edf。原 24、30 题逐字段相合，含数据 18、28，65、支持、参数仍为 56/186/53、77/144/31。前轮全部演练随同执行，含两用途时点、研究与在研、授权优先、词条 221 份、92 页和先序删件。正文 52 处链接核验可达。
9. **未验。** 本次只核固定课堂条件、合成原件及获准语言。真实词录、在线读权、并发快照与生产游标未验证。没有运行旧试点、外发或工程接入。
10. **签注。** F 仅签本次作者自查。正文与演算改动，两份 JSON 原样重读。交 /root/wikief 同版组验及后续独立复核。

|候选 6 作者件|SHA-256|
|---|---|
|12F-cases.json|7ac4461b3dcf68d122a0d7fa659e3167d905c208d68494ad8e453ed371e5ce43|
|12F-window.json|91f445d44f7c234483a1d79d1fd50ea67c1f479e07fb85679ca75cea6b065623|
|12F.md|72bbcb079ee189ffe239a0931e6fd66f8b2a49b481a2d1d530c95529b7016dc5|
|12F.py|d7c5971023b8d43202f3090891a59d55357d41e2b640d3e4099004f6c8cc591a|

## 候选 7 · 作者自查（整包退回）

1. **责任与范围。** /root/wikief/f 沿用 AOE09-13 r1 Step 3/6、[009 r1 T049～050](../tasks.md)及 T052 退修。按第七轮分工（本地存档）复查 F。上版整包 `dde4a1e2214ca0761ba5680a3a90cfbf6246b47c92ce78e081d04c4d65967cdc` 已退回，旧版结论不转签。
2. **原始依据。** 沿用候选 1 第 4 项和本轮六岗原审（本地存档）、主会话原样复现（本地存档）。按 T049 复查 trace.csv 的 7 项规则和 56 项供给，逐点核回 edges.csv 及对端清单，102 对按位置列为 64 双端、21 外部技术、17 外部功能。对照原 contracts 第 19、43、70 行与 ports、fixture、requests、ports.json，原有给定和两份 JSON 保持不变。
3. **复现。** 修前执行整合反例（本地存档）。w0 单删速度缺证，单改取整冲突，一起发生时只报缺速。六个条件交换错误与缺件，共 30 组十问。210 个应同时列两因的回答原只报未核，90 个独立回答正常。原件只在内存改副本。
4. **修订。** [正文](../snapshot/specs/009-history-design-review/12-wiki-data/12F.md)第 5～7 节及[离线演算](../snapshot/specs/009-history-design-review/12-wiki-data/12F.py)的 fixed_read、diagnoses、readiness、graph、branch 对应本轮变更。先核读权和登记，再选实际需读的距离与规则。A 逐项交回实际诊断，F 按构建和路线列可见缺项、矛盾与定位，B 仅用同件。整份速度依据不可用时不读规则。规则已取而缺速度时不丢其他冲突。状态、限制及诊断与业务取证分开。
5. **规则复验。** 原 300 次现为 w0、w2、w4、w5、m2～4 各 30 次 conflict，w1、w3、m1 各 30 次 ok。mixed_test 另用布尔错型交叉删除六项，逐个核 66 与公开诊断。同一课堂副本全部更换为距离 95、速度 3，w0、travel1 均得 31667 ms，w4 余 16333 ms。另手工给零速、布尔准备、错误人数、移动、取整、缺终点及错误近路条件，外路列六项，近路列七项。通路为假及未核均只取显式登记。恢复整件后两路均可读。
6. **取件、留值与撤权。** 单独清空规则后 w0 仍有 84。左距离 0、右距离空时 w1 列 left_conflict 与 right_missing。配对单位错且演习缺失，w1、w5 同报 pair.unit 冲突和 pair.program 缺证，恢复后重取正常。无权关闭，缺件按所问范围保留另有证的端值、反例和原基线。fields_only 只换右距离，ruleset 另核右规则，原附题余量分别 −2000 与 +23000。
7. **组检退修。** 局内时刻变动后曾沿用原 65 时刻，w4 布局错误时又遗漏时钟分项，第一版补件误伤缺构建原码，并曾使晚知与无值外显不同。修后原轨、编队和独立选择各按自身依据，缺构建另核原码。当前与历史、八问及三种布局共 48 组，逐组比对缺时、晚时、给定晚知、无整队可动及缺员的同一投影。另测错型冲突、错型遇已知晚知、撤权。可动改至 1511999，ready 和 formation 同改，choice35 仍为 1512000。
8. **图谱与回位。** 原 w3 每页一边，先取 requires 的 clause 与 layout1，再取 counter 的 clause 与反例。逐次核当前页与同次 66、末页复读、撤前提、撤反例、条件冲突、原行改序、空页与拒读。另测保留原来处、无来处、外圈来处三组，撤别名拒绝使用该来处。恢复到获准新代后重开可读两页。首屏不能据此宣称已穷尽。
9. **全量与证据。** 用 A 233cc877、B d29c0995、E 3f5b33c5 及下表 F，Python 3.12.16 在仓库根执行 `python3 -IBS specs/009-history-design-review/12-wiki-data/12F.py`，再从 / 以绝对路径串行运行，均退出 0。84 行标准输出 SHA-256 均为 `034d9f79bec7678363658ad5e61bcd75564677f22be1cf6e7550c8418da132d1`。原 24 和 30 题逐字段相同，18 和 28 带数据，65、支持、参数各 56/186/53 和 77/144/31。原有在研、研究、观测、授权、同次凭据、课堂、反例、历史和词典演练全跑，正文 53 处链接及锚点可达。
10. **未验与签注。** 仅签 F 课堂作者复验。真实原轨与授权系统、源文件并发切换、通用图遍历、线上游标、生产性能与页面体验未验证。未启动旧试点或外部服务。正文和脚本改动，两份 JSON 复读。交 /root/wikief 同版核验，专业与整包审查另行裁定。

|候选 7 作者件|SHA-256|
|---|---|
|12F-cases.json|7ac4461b3dcf68d122a0d7fa659e3167d905c208d68494ad8e453ed371e5ce43|
|12F-window.json|91f445d44f7c234483a1d79d1fd50ea67c1f479e07fb85679ca75cea6b065623|
|12F.md|8c0a3ea01c2bd12f900e9757dc94da4d0a1d1c74d8a04f58b1aaabba71bfafe2|
|12F.py|32f0ac01b7be85715aebbba5ff58706cfcf19cdb2ac2f9187269d51344c1f4be|

## 候选 8 · 作者自查

1. **责任与范围。** /root/wikief/f 沿用 AOE09-13 r1 Step 3/6、[009 r1 T049～050](../tasks.md)及 T052 退修。依第八轮分工（本地存档）复查 F。上版 `e77c74cf087a97dd3eae01fe0649e9cdff888d03521e82e1ab56da037c18fec6` 的本岗位评语仅属旧件，整包退回。
2. **依据。** 沿用首轮第 4 项，另核专业原审（本地存档）、编辑原审（本地存档）、发布原审（本地存档）、消费原审（本地存档）和主会话复现（本地存档）。按 trace.csv 的 T049 复查 7 项规则和 56 项供给，逐点核回 102 对直接关系，按 edges.csv 位置列为 64 双端、21 外部技术和 17 外部功能。
3. **失败与定位。** 原 F 已拦零距离，原编辑仍可取零并派生 0 ms。另用前台对照（本地存档）复现修 F 前 w0 取 H＝9223372036854775807、速度 2 时错误地给出 4611686018427387903500 ms。此前 C 取错型布局上层会抛异常。修改范围限固定演习，其他合法零及授权代次分别判定。
4. **修复。** [12F 正文](../snapshot/specs/009-history-design-review/12-wiki-data/12F.md)第 5～7 节与[演算](../snapshot/specs/009-history-design-review/12-wiki-data/12F.py)的 calculated、calculate、blocked_route、entry、evaluation、dispatch、branch 和 example_material。先验身份权限与合法距离，后取所需规则，耗时先验交付范围，再验每项终值。读者仅取有据值与缺口，同次 layout_scan.calculations 记录所问字段、条件、结果与相依阻断。原距错误归原件，算术越界归交付范围。旧证不得转签。
5. **条件与范围。** bounds_test 九类缺失或非法距离各十问，叠加速度 0 和人数 3，均未取规则。原距 1、速度 2 得 500 ms。距离和速度同为 H 得 1000 ms，速度 1000 恰得 H，速度 999 停耗时及相依项。仅余量少于 −2⁶³ 时 m3 保留 M，w4 保留最迟启动，w5 缺基线不替换。端点距离差及 w3 的布局关系不依赖时长。近路和外路明确封路不进入计算。
6. **替换与回位。** 整包和单换距分别核左右证据。右侧已配对且原值均核准，合成倍速或耗时超限时只留基线和有据假设距离，未得余量不发可行判断。原例曾可借同一规则 ID 对换后的材料继续取件。现[授权条件](../snapshot/specs/009-history-design-review/12-wiki-data/12F-window.json)增记 case-material，原 case-rule 及[报文对照](../snapshot/specs/009-history-design-review/12-wiki-data/12F-cases.json)不改。84、2 与 168、4 同得 42000 ms，后者不命中原案例。移动原登记行、仅换距离或速度也刷新旧案例与回位，恢复后重读。另核四种原词、撤权、重授及旧键。
7. **跨册与组检修订。** 独立执行编辑 90 组（本地存档），20 组缺距、60 组实值冲突均无相依规则与候选，10 组合法原距 1 得 500 ms。恢复其余三路不受影响，84 才回到原发布对照。首次 F 双跑后组检指出 A 171a8723 在上层损坏时仍登记不存在的子格。A 改为首个停点，F 修订正文并重读。另在内存替换 A 的 fixture 读取，依次改布局总表、G1 子表、外路单格为缺键、空值、数组、布尔假和字符串。每种取 w0～5、m1～4 共 150 次，实际原因只指停层，容器只记类型，未读下层见 skipped。另四次经 w0 查 A 输入整根为空值、数组、布尔假或字符串时的定位。前台对照再跑，H 原距速度 2 只报 duration_out_of_range，H+1 原距停在布局。
8. **全量复验。** B 31af2839 后补了独立 fg 的原档校验，旧跑不代签，按六件脚本首尾摘要一致的版本重验。最终 A b8c12f33、B e67a4dc1、C 2675bf67、D 0cb25bb0、E 2640d219 及下表 F，在仓库根执行 `python3 -IBS specs/009-history-design-review/12-wiki-data/12F.py`，再从 / 以绝对路径串行执行。Python 3.12.16，两次退出 0，均 87 行，标准输出 SHA-256 为 `5aafb7374caf5330591333566065552abbfa3426aaeb4e68a6996db5db9fee52`。原 24＋30 题逐字段一致，含数据 18、28，65、支持、参数分别为 56/186/53 和 77/144/31。原有授权、条件求值、研究与在研、课堂、历史、词典、图谱、同次凭据、换窗、300 组规则缺错与 48 组时钟对照一并重验。正文 58 处链接可达。
9. **未验。** 仅验证已登记的合成题和受托演算。真实源文件解码、跨服务精确整数传输、线上鉴权及撤回、并发换版、实际课程与页面未测。未启动旧试点或产品工程。
10. **签注。** 本人仅签 F 作者复验，正文、脚本与独立准入材料变更，11 条完整报文原样重验。交 /root/wikief 复核，专业与整包验收另行裁定。

|当前作者件|SHA-256|
|---|---|
|12F-cases.json|7ac4461b3dcf68d122a0d7fa659e3167d905c208d68494ad8e453ed371e5ce43|
|12F-window.json|b73340aea69abb873bfde168944ff3606ec54b2e265f8e8bc5f85ca83b9959da|
|12F.md|d7c910d5101ab15acf68f1ea14cd8e939ccde2167d3d80d0824340a64c4ecd21|
|12F.py|13345967ecfe55e3266082db1be601f766bc6fc468ea88517d9b4d1e72e9dacc|
