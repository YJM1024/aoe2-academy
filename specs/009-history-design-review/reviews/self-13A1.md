# 13A1 产品架构作者自查

009 r1 · AOE09-13 · T083／T084 · 候选第三轮。作者 /root/arch13a，2026-12-30，模型与推理配置未取得独立回执。依据[原交接 §6.2](../snapshot/specs/003-design-pyramids/history-review-handoff.md)、[规格](../spec.md)、[方案](../plan.md)、[任务截面](../snapshot/specs/009-history-design-review/13-product/tasks-at-scope.md)。本页只报告作者检查，未代签内审、独审、接手、框架或负责人验收。

|本次自查件|SHA256|
|---|---|
|[正文](../snapshot/specs/009-history-design-review/13-product/13A1.md)|d0b602532b3f0503d0f12a919ac7fac48a69cd524ed8b541e6cb156064e1648e|
|[逐页表](../snapshot/specs/009-history-design-review/13-product/13A1-pages.csv)|0a87d50a8140c325e0cae2279f8de5bd9e0d3166221d0e469ce04870c7cd6899|
|[逐层表](../snapshot/specs/009-history-design-review/13-product/13A1-layers.csv)|b3f30b4281e578f010a673fad54cb01ff89182c75745b8660f9299f474b22b41|
|[验算](../snapshot/specs/009-history-design-review/13-product/13A1-check.py)|2705210a41c634cc89dadb16227e4ac0eb21a6bf1cc6d7cc7c6111e99449a666|
|[步骤与费用验算](../snapshot/specs/009-history-design-review/13-product/13A1-execution.py)|ec7692dd25b8b4b32ad6da97dbf69ae7eea912530c3d8535ae5c893f917a22ea|

## 第三轮返修 · T083、T084

**版本与边界。** 首轮自查（本地存档）、第二轮自查（本地存档）、第二轮独审（本地存档）各限原轮。下方“原两轮记录”保留当时的失败、修复、数量和结论。本轮按先验（本地存档）、试读取舍（本地存档）和[框架退件 R4～6](all/acbc02e492c73f1d/returned.md)从头复查。核[11 第六轮清单](original/11.json) 586 件、摘要 dbe95e010f0f1f1fbb16586ae09463464e453d0c7729fd71981e5e5e19f9cdb3，其中 11-knowledge/ 内 112 件逐件核 SHA256 相符。13A1 本轮五件列于页首，逐层表和执行验算沿用第二版内容，其余三件修订。

**承诺与接手。** 按[任务](../tasks.md)、[依据](../snapshot/specs/009-history-design-review/13-product/basis.csv)、[验收](../snapshot/specs/009-history-design-review/13-product/acceptance.csv)反查 13H001、011～014、025 与 AC001～007、106，逐条回到正文 §六、页面表、层表和原件。六类用户、四个独立入口、20＋4 页与 24 层均在。职责为五保留一补充。没有新增分母或把 13C 的七组操作换作契约。原试点仅静态对照。[试题](../snapshot/specs/009-history-design-review/13-product/trial.md)、[预期](../snapshot/specs/009-history-design-review/13-product/trial-result.md)、[共同状态](../snapshot/specs/009-history-design-review/13-product/13A-state.md)、[操作](../snapshot/specs/009-history-design-review/13-product/13A2-S.md)与任务截面核名词、调用和退路。当前正文 59 个链接目标文件存在，九张表逐行列数一致。

**复现与修订。** 11D1 旧句误写抵达渡口，A1 早期首句也只写到东门。按 [09C](../snapshot/specs/009-history-design-review/09-ai-review/09C-vectors.json) C1.plan 与 C3 的 proof-arrival、[F411.1、412.2、413.1](../snapshot/specs/009-history-design-review/09-ai-review/09F-claims.csv)、[11D1 第七版](../snapshot/specs/009-history-design-review/11-knowledge/11D1.md)、[独立原证与讲解](../snapshot/specs/009-history-design-review/11-knowledge/11D-shared.md)和[分用途交付](../snapshot/specs/009-history-design-review/11-knowledge/exchange.md)重新对照。正文 §一、五与 M04 明确 G/inside，区分手选地图、目标、实到、选择和路径。仅改错句应停派生并送 S04，若原证错址则隔离该件及使用它的结果。实际回看只给时点和定位时不添地点。只撤比较和撤原件分别处理。

另一处失误是上版页面表只要求“回本人列表同类位置”。退件实录（本地存档）按宽度、任务及前态去重 30 行，按钮焦点、入屏和中心命中均对，直接点与只开别行各十次仍折叠，先开本人十次均展开。旧 AC002 验算只查底页、权限和焦点，不能排除此错。现由 §二、S02 与 M06、K01、K04、B01 各核原行去返。两条 B01 入口必须各回原动作。预存支另查 74 和基线，有计划才验 73，显式进 B02 后逐帧退。与 S02 详设和共同恢复判据逐项对照。W01 的 G2 斥候不得改写所存 G1 知识，返回须核本行展开和完整可见，清私注，关闭回合法工具键。

**复验。** 进入 `specs/009-history-design-review/13-product` 后分别用 `python3 -B` 运行 `trial.py`、`13A1-check.py`、`13A1-execution.py`、`13A-state.py`、`13A2-check.py` 及 `13A2-return.py ../reviews/13/preflight/round3/before.log`，均正常退出。预期与实际如下。

|重查项与判错点|本轮结果|
|---|---|
|AC001、002，扩验 AC101。不能用同名行或预先展开代验|四首页 × 四项操作分别对齐。A1 用五类记录 × 三前态 × 清单正倒序共 30 个逻辑例，拒同名代回。共同判据 320 组。A2 用 390 与 1440 的 30 个合成例拒绝 450 个同次反例。三组各有口径，不计作原型实测|
|AC003、106，改到场位置、时刻、任务及授权|E08 1582000−1560000＝22000，减 1570000 得 12000。只改手选点两差不动。改 F、G、门外、任务、定位、时刻、类型、成员八种到场凭据或另改对象代次，该到场不再可用，独立实启仍在。核单撤截止、破口、实启、到场及基线恢复。另验 47 个定位差异、564 个失权叠加、5 类单撤与 16 组缺证|
|AC003 分题与独立撤证|核两位置一主张、三口四证。只撤观察或审计关联，时限初余 6000 ms 不动。另改已授权审计观察至 1509000，间隔从 2000 变 3000，时限仍不动。仅有正文不补送达，撤送达不重放原答。只缺首报资格时已证同笔审计仍可算。分析 60 ms 与游戏时间分离。拟启、晚收、临界 0 到 −1、G2 −2000 及异局三分母重算同下表|
|AC004～007 及执行、费用|重复两套四步查例、代次冲突、两房确认、严格截止、同人多席、同支占用、七局选样、混版异议与原证独立撤回，数值同下表。再验 23 类型、两步 0 与 −1、净结 5。按原独审反例（本地存档）内存将甲乙同改为 1554001 并倒序，得两条各余 1，分别指回 s2 与 s1。单撤甲余乙，撤路线均停|

**故意改错。** 在内存中分别改为以拟启算初余、忽略 Wiki 代次、闭合严格截止，依次被 ferry、wiki、routes 拦下。另让到场对照忽略地点、强行把已撤观察还原为 1510000，均被 arrival_proof 拦下。将共同 personal 的展开集合从“保留项加原行”改成只留已有项，焦点仍对，personal_routes 因详情折叠拒绝。六次均未改原文件。原件重跑与上表一致。

**查漏。** 对 FR-001、006～008、010 和 SC-001～003 复核本岗范围。T083、T084 的设计与作者自查供负责人内审。T087、模块接收、原型操作、D 接手、框架与用户验收不在本次作者结论内。最弱处仍是浏览器前后退与异步失权交错时实际看见的内容。13C 需同次验证双宽三前态、终态、私注、完整可见和还焦，13D 核实测来源。真实签发、录像定位、运行账、协作和学习效果缺运行环境与授权证据。无相应实证不得宣称已用真局验证。

---

## 原两轮记录

### 从承诺查到页面，再从字段回原件

- 逐项对[依据表](../snapshot/specs/009-history-design-review/13-product/basis.csv)责任 A1 的 13H001、011～014、025，及[验收表](../snapshot/specs/009-history-design-review/13-product/acceptance.csv) topic A1 的 AC001～007、106。与原 003 r18、试点副本 US28 的 design、navigation、shared 静态比对。正文第六节覆盖 6/6 与 8/8，保留五项、补角色一项，未合并撤减义务。C1 需实走 7 项，AC007 核契约。未运行旧试点。
- 页面表对 [24 页归属](../snapshot/specs/009-history-design-review/13-product/ownership-pages.csv)，名称与页号 20/20 加 4/4，逐行反查所列用例的原 pages。按一页一个主问题分配，不能把页面覆盖换算成三树全量。层表每层一项。16/16 由 09C-map 的生产版、题号、特征、消费单元反查，8/8 由 11C1 的地址候选与同层 11C1、11C2 查定义。保留 M7。登记可用和实际读账分别核。
- 交接入口是 13A1.md。反向核对[题面](../snapshot/specs/009-history-design-review/13-product/trial.md)、[独立预期](../snapshot/specs/009-history-design-review/13-product/trial-result.md)、[状态](../snapshot/specs/009-history-design-review/13-product/13A-state.md)及[共同操作](../snapshot/specs/009-history-design-review/13-product/13A2-S.md)。正文 52 个相对链接的目标文件存在，七张 Markdown 表逐行分隔数相同。核对 T083、084，后续 T087、088～106 不由作者勾选。

### 预期、实际和修复

从项目根执行 `python3 -B specs/009-history-design-review/13-product/13A1-check.py`，再执行 `python3 -B specs/009-history-design-review/13-product/13A-state.py`。均以正常状态退出。前者读取 09 的 bridge、09F 子句、10 的 research、12 的 12F-window 与 12F-cases、11 的 11A1 及 13A-state 等合成向量。后者专查导航和代次。脚本不生成真实业务回执。

|检查动作及应见结果|本次实际|
|---|---|
|AC001、002 直达优先、公共页可退出|入口按 M01、W01、K01、B01，与 A2 的 16 项逐格核对任务及业务目标。合成回位演算查正常、切号安全入口、撤目标与控件失效。宽窄操作另验|
|AC003、106 双向走同局。本人前缀有 6 秒，实际晚 22 秒且晚破口 12 秒|手算 84×1000÷2＝42000，1560000−42000−1512000＝6000。E08 实启 1540000 与到场 1582000 分项核对，地图手选渡口。改拟启 1522000，初余不变、拟启余 −4000，保证不足不报到达。改首次收报至同刻，初余 −4000、旧拟启需重选。原 G1 与 G2 初余 6000 和 −2000 保持分离。共享演算另查 47 个差异、564 个叠加失权条件、五类撤回及 16 组缺证|
|核异局，取消 c 的采用依据不得按未采用处理|独立按行复算 4/6、3/5、3/6，c 第二窗 1758000 启、1803000 到，晚 3000。遮时采用 3/5。无权不得直接删一行复发原包|
|AC004 同代原词回位，AC005 无反馈待核|两套四步报文及两拒一刷新一致。lead 第 2 代与 a9 不互认。确认反馈 162 秒未过、缺失待核、159.5 过、160 未过。另题两人三房次确认|
|AC006 同支与互斥分算，AC007 拒混版及自审|同支木缺 10，分支各余 40、50，槽交叠 1 秒改接边为 0。七局四可比 3/4，撤正例改 2/3。独立编辑按 84、100 复算相差 8000 ms，退回混版。真撤母或子均停相关核验，独立 E06.b 保留。加环触发拒绝|

**失败与复验。** 初稿“以 B 的 E04.order … 与 E05.destroy …”有混淆动作主体的风险。按[原件 E05](../snapshot/docs/architecture/ai-review/evidence.md#e05)和 09F-claims F218.1、F218.3 复查，改为玩家二 24:18 续投下令，玩家一 a5～a8 于 24:24 摧毁玩家二的 r2。复验相差 6000 ms，02d 原句与 02c 结构定义分别标注。另把 E08 到达地明确为东门 G 内侧，与手选观察点分开。原始选择 S 和无中断须另取证。

另将脚本读取到内存，分别把 latest-ready 改为有拟启时减拟启、移除对 generation 的比对、把 a < 160000 改成 a <= 160000。各用独立副本执行，预期三次均被断言阻止，实际依次在 ferry、wiki、routes 拒绝。原文件未改。补齐实际录像入口和异局练习到计划的返回后，对首轮四件重跑当时的全部演算，结果与上表一致。

**查漏与待验。** 按 009 规格 FR-001、006～008、010 与 SC-001～003 核查本段交付，US5 任务沿用同一清单。没有删除或新增正式模块。最弱处是各供应方实际签发、跨域对象相容性和切换中可见性，本段样例只给预登记的教学身份。13B 仍需逐页核原件和字段，13C 需操作实走，13D 及 T103 需核全树和开发包，T087 及后续独立验收待主会话安排。真实鉴权、连续回放、产品性能、模型实发、协作与学习效果均未实测，缺供给不得提升结论。

### 第二轮返修 · T084 全验

**首轮失败。** 原始意见（本地存档）及旧轮记录（本地存档）保留。首轮正文第 51 行把步骤、方法错标成 54、55，原自查只核到层与问题，漏查执行实例身份。13A1-execution.py 在内存复现按同方法覆盖，两步仅剩 −1。按[定义](../snapshot/docs/architecture/entities/07-analysis.md)、[运行](../snapshot/docs/architecture/entities/08-execution.md)和[11C3 §2](../snapshot/specs/009-history-design-review/11-knowledge/11C3.md)逐项核身份，正文 §三及 §七和 S04 表改由 N21.nodes 按计划内步骤取 53 策略、54 方法、55 执行器，按运行、主体、维度、计划分支查 N22。

- **执行判例。** 从项目根另执行 `python3 -B specs/009-history-design-review/13-product/13A1-execution.py`。23 个类型与实体索引相符。与 11 的 timing.py 同值，闭点甲 1554000−42000−1512000＝0 可行，乙 1553999−42000−1512000＝−1 不可行。倒序仍可从 S04 分别查 s1／g1、s2／g2。重复步号、错方法与执行器、换目标或串尝试、错证均拒绝。单撤后只余获准独立项，撤共同依据两项资格停，恢复重算一致。
- **计费与相邻任务。** 两步规则不记实发。另按 AC014 合成分录从账追发送、执行尝试和任务，预留 10、结 7、释 3、冲 2 得剩余占用 0、净结 5。重复投递未增账，错任务、缺发送、超额或同号异体均被断言拦截。与 A2 逐格核 AC002 及 S04 读口。四首页 × 四共用操作各需在 1440、390 实走，尚无本轮浏览器证据。
- **同版重验。** 本页上列原始义务、路径、用例、字段、层表、三项故意改错、链接、任务和局限已按第二版重查。重跑 13A1-check.py、13A1-execution.py、13A-state.py，补跑 13A2-check.py，均正常退出。核五件完整摘要。最薄弱处仍为真实执行账、动态授权与跨服务撤回，未用合成结果代替。新一轮 T087 待独立评审。
