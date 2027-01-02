# recv12service · takeover

review-a1ac69ce1330 · review-17d9b48d68b3 · 2026-12-27T16:36:27.874Z · gpt-6.3-astra / xhigh

归档对应 b24fff2b7cc2ac6c5401aa9698527eced7dc7beaa5c48152b939d1ed0b34920c

---

**T053 服务岗第一轮独立作业，未签验收**

H=`b24fff2b7cc2ac6c5401aa9698527eced7dc7beaa5c48152b939d1ed0b34920c`。复核 12 阶段 120 件，服务投影 28762 字节，SHA-256=`4d4e50fd67bc09a1c2673947c1e639cceb329c2ecd945cf4a28537727e006e13`。只据个人题目及投影推演，未运行业务程序。末次额度 32%，同周期。

### 1. 读服务、响应和权限

先实现消息严格解码、身份与范围重建、按侧成员核验、可见投影、逐字段求值、证据和返回点、发出前再验权，最后做并发与撤权测试。以下用 `R(k,i)={kind:k,id:i,revision:1}` 及 `S1=t1.scopes[0]`、`S2=s2.scopes[0]` 作无损展开记号。S1 是 G1、standard1、book1、pub1、64 个 1、layout1、导出、64 个 a、catalog/rules/public、synthetic/current，各实体沿用题给类型和修订。

一次具体读请求和预期业务响应如下。候选行、proof 内部键名及局部证据标识是拟议实现，待对照。

```text
{schema:1,request:"read-11",op:"wiki",ref:null,scopes:[S1],
 reader:"session-A",epoch:7,purpose:"wiki",language:"zh-CN",
 query:{mode:"search",term:"外圈",type:null,examples:false},
 sort:"code,ref",page_size:10,cursor:null,return_to:null}
→ {schema:1,request:"read-11",status:"ok",ref:null,scopes:[S1],epoch:7,
 historical:false,data:{facts:[{ref:R("GameRule","outer1"),code:"outer",
 name:"外路",matched:"外圈"}],derived:[],hypothesis:[],limitations:[],gap:[]},
 proof:[{field:"facts[0].matched",side:0,locator:"/commonAliases/0",
 track:"rules",precision:"exact",nature:"alias"},
 {field:"facts[0].name",side:0,locator:"/words/G1/3",
 track:"rules",precision:"exact",nature:"definition"},
 {field:"facts[0].ref",side:0,locator:"/vocabulary/3",
 track:"rules",precision:"exact",nature:"index"}],return_key:null,next:null}
```

各定位实际须经本侧 book1 对应的 65 解析到授权原件与摘要，包含 code、身份交叉核对。若原件位置或授权不可证，不生成上述成功响应。批式读无返回点。若点查不可见或撤权，`{schema:1,request:"read-12",status:"unavailable"}`。若主体仍可见，期望代 7 已变成 8，`{schema:1,request:"read-13",status:"refresh_scope"}`。两者同遇先拒，均不可带计数、正文、原值、原因或返回点。集合只检索有权子集。未知结构、重复键、越界和负时间先拒无效请求。业务顺序为验权、范围、构建、消歧，再按适用域逐项判断冲突和缺证。旧版标志独立。

`转运` 不限类型时显示授权的 Technology/goal/1、UnitType/goal/1，待显式选择。t1 整侧换成 S2、其余保留，不能凭 G1 的登记查 G2；组合齐全但目标不可见，点查 `unavailable`。五项 build/ruleset/data/event/config_sha256 全空也不能从 layout2 取得该主体，按题中“主体不可见优先”仍 `unavailable`。如果独立有权原码确实证明主体可见，仅求规则缺构建，才给 `build_required` 并保留可见原码。s2 本身搜索 Technology/斥候 可命中 G2 的 t1，与 `Technology/goal` 无关。**待对照** 五项全空时原码主体核验与缺构建的优先级。

会话、工作空间、目的、操作、委托、许可代、取得与可用时刻、有效期、保留期、撤销、原件及父级逐次核。视图代、请求号、规范版本、发布组合、截止、揭晓状态变化时清旧页，丢迟到响应，游标及返回点受控重建。`return_to` 不接受任意地址。服务端只重放有权的原视图，无法复原给空，禁止借返回点提升权限。

### 2. 规则推演及双端差分

t1 的 `research.route` 和 `resume-01` 的 `research.resume` 分端口。题设设施与余额放 `hypothesis`，核准定义放 `facts`，有条件的计算放 `derived` 并注明假设，不能写回实局。下表为毫秒，A→B→C 或 A 后 B、C 并行，先扣 A 一次，后扣 B、C 各一次。

|初态|槽|A 生效|B、C 生效|余耗时|余费食/金|截止余量|
|---|---:|---:|---|---:|---|---:|
|新开|1|12000|32000、62000|62000|90/60|−17000|
|新开|2|12000|32000、42000|42000|90/60|3000|
|A 已生效|1|此前|20000、50000|50000|50/60|−5000|
|A 已生效|2|此前|20000、30000|30000|50/60|15000|
|5000 续研|1|12000|32000、62000|57000|50/60|−17000|
|5000 续研|2|12000|32000、42000|37000|50/60|3000|

续研绑定题、对象、task=drill-a、generation=1、A/1、槽1、paid=40/0、progress_ms=5000、checked_ms=5000，槽1空闲时点未知，由剩余工作求出。若缺进度，令余工作 r，保守按未完成整数计 `1≤r≤12000`，一槽完成 `55000+r` 必迟，双槽 `35000+r`，仅 `r≤10000` 按期。若另证从游戏零点起单倍速、当前最早 5000 工作上限，可收紧 `r≥7000`。不由付款反推进度。新开和续研两槽同得 42000，但依赖、费用、时点与缓存键不同。

w1 各自核 outer1、outer2 在本侧成员表的位置、单位、角色、程序、模式、两侧许可和对应关系，差取右减左 `100−84=16`，耗时差 8000，余量差 −8000。近路两侧均 36、差 0，仍保留两份来源。d1 目录两端完整且确无前身时可称端点新增，不推定中间某次补丁导致。w5 只给父快照、分支、替换差分与条件结果，单局盲态按席位、地图、对象代和截止过滤，事后信息另揭晓。

按 `ceil(距离×1000/2)+准备`，四人同速，均从 1512000 出发：

|路线|耗时|到达|最迟启动|余量|
|---|---:|---:|---:|---:|
|G1 外|42000|1554000|1518000|6000|
|G2 外|50000|1562000|1510000|−2000|
|G1、G2 近各自畅通|18000|1530000|1542000|30000|
|G1 外新增准备 6001|48001|1560001|1511999|−1|

新增例外命中原先全域空查，须使旧结论失去当前效力，历史与新批分开。实际 G1 开始、抵达 1540000、1582000 是事后观测，超截止 22000，不能供 1512000 的盲答使用。

### 3. 编辑 U 的消息和状态机

拟议写端公共头 `schema,request,command,workspace,actor_session,purpose,epoch,expected_head,ticket,expected_ticket_revision,idempotency_key`，服务器重建作者和许可，附规范载荷摘要、系统判定时间及审计号。举例：

```text
1,e30,open,class,Ada-session,wiki,7,d0,c5,0,open-c5-1
body={field:"G1.U.duration",package:"standard",symptom:"queue_or_work",
 cutoff_ms:7100,window:"O9/tasks/4",
 selection:["B9/v3/para2","T8/v1/line7","C5/v1/line1"],
 case:{match_id:"O9",track:"tasks",view:"A",generation:2,
 build:"G1",locator:"O9/sideA/row4",precision_ms:1,nature:"observation"}}
→ {request:"e30",ticket:"c5",revision:1,base:"d0",state:"pending",
 selection_id:"sel-30",receipt:"rc1",published:false}
```

服务端核题给 register 与原件，系统 18 取得、20 可用、30 选取，许可代 7、class/editor/teacher、有效区间 10–1000、保留至 1000，核具体用途与 read/derive/teach。Ada 与 editor 的实际绑定、写审及发布权限需另证，不能据读权直接放行。按原题 beta 第4条 2000ms，alpha 1/2/3 同根，复制件不加票，2s 归一为 2000ms，独立根另计。英文 B9 限 standard，整份文档按 UTF-8 排序紧凑 JSON 复算摘要 `4279d150240f783e4a62b00983ce22b3b7713f8c1b2277d3feb002dc1b1e9217` 与 T8 指回相符。译文不另加独立证据。C5 的 3 秒是争议陈述。O9 原题 7100 可知，含等，排队 1000、实做 2000、总计 3000，可解释差异，单局不替代规范。

```text
e31 propose c5@1 base=d0 key=p1 selection=sel-30
{keep_ms:2000,distinguish:["queued→started","started→observed"],
 rationale:"标准包工作耗时不含排队",proof:[beta4,B9,T8,O9,C5]}
→ c5@2 proposed proposal=p1 digest=h1 published=false
e32 review c5@2 reviewer≠Ada expected_head=d0 proposal_digest=h1 decision=approve
→ c5@3 approved approval=a1 published=false
e33 publish c5@3 expected_head=d0 proposal_digest=h1 approval=a1 key=pub1
→ c5@4 released batch=d1 previous=d0
```

只解释且定义不改时可经审结案，不强造数值改版。上列发布分支假设确需发布释义并获授权。重复 e30 同身份同键同载荷重验权返回原 rc1，不增票；同键异载荷拒冲突。迟到 e31 若已换基线、票修订、材料、许可或审批摘要即拒重取，旧审批失效。按工作空间、主体、操作、键约束唯一，比较并交换票与发布头。投放前同事务再验原件、许可、完整性、独立审批、预期头，原子登记批、审计、依赖、幂等回执和投放通知。失败无半批，通知可去重重发；撤权先封读，回退重核旧材料并另发新代，不把旧权限和游标带回来。

**变题** 只取 beta，不把 alpha 视为必要根。7101 才知的完成信息不进 7100 选择，不能以 7000 已发生为由算出实做或总计。30 新开仅可记录可见异议、标准与补证待办，不能证明排队解释；若入口强制完整 O9 则该项缺证，不能生成完整提议。31 撤 O9 后，显式携带原 O9 定位的新开或重入先拒 `unavailable`，不得透露撤前内容。只依赖 beta、公告、译文与反馈的独立异议可另立，不引用该定位。撤无关 gamma 或未用 alpha 不应阻断；若授权代统一变化则先刷新再按实际依赖重取。**待对照** 新开是否强制 O9、截止外材料是否仍作为定位许可依赖、编辑返回码与票状态的准确拼写。

### 4. 依赖、案例、撤源、教学 I

按规范查询身份和侧别记录范围、条件、参数、结果字段、证据修订与摘要、许可、命中集合、空查域及快照、实际采用边，建立原件→查询→字段→派生物→批/缓存/导出/案例的反查。空查要有检索边界与完整性证明，新增匹配项可反查。相同值不同输入不共用证据。撤 M.G2.outer 仅阻断 G2 外、外路差与替换，G1 外、两近、独立观测仍可读；撤 M 整体阻断全部 M 派生，独立合法 G1 观测可留。I 仅有长度不能恢复时耗，须新验 I、I.R、I.G1.outer 的同条件完整依据、许可与新批，旧定位不自动复活。11 可引用有权条件、范围、版本、时耗和缺口，不能据此称实局采用或因果已证。

case1/1→FG-01/A→G1/book1/outer1/1 与 fg1、seat1、1512000、map1、lead/1 第2代、observed 同验 wiki/match 双权。第3代同号对象不能代第2代，回取原代独立授权快照，否则停用回查并重建关联。字段可独立保留，旧选择集、相机或入口不能安全还原则返回点空。

- G1 外路词录重复，停用受影响的检索、别名、名称解释及依赖该词录的返回/案例展示，不任取第一项。独立原布局、成员、主体及规则仍可按精确 Ref 求 84、42000；独立有效配对可做定向比较。修复词录唯一性、索引和别名后重新取证。
- 仅外路配对撤销，两端单侧各可读，外路跨版差、右换左及其下游停用，近路配对和原局独立有效。重建双侧成员、角色、程序、单位、模式及配对授权再计算。禁止靠同名或同距离猜配对。
- I 的 0 和缺失均不能成为正整数距离。可收录原始问题、留待补正，禁止有效提议与读者派生，不能默认 0 或回填 M。1 合法但与原 84 有异，须核 I 原件及修订，不能把编辑输入直接当原件。若确有独立新证且审发通过，耗时 500、到达 1512500、余量 47500；若原件仍为 84 则退回不一致。原值 84 与原件相符方可受理、提议及审发，结果 42000、1554000、6000。每次分别核 I 父、I.G1.outer 原始距离与起终点、I.R 规则、成员、授权及批，不借其他路或 M 补证。**待对照** 非法上传在入口即拒还是留隔离待办、1 是否代表更换原始凭据、同值是否需新发、精确 65 结构与发布事务边界。

以上是独立拆解与预期断言，未与设计正文或参考答案对照。
