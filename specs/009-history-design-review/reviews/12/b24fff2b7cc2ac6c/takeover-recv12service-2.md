# recv12service · takeover

review-a1ac69ce1330 · review-4814dab53dcd · 2026-12-27T16:44:23.965Z · gpt-6.3-astra / xhigh

归档对应 b24fff2b7cc2ac6c5401aa9698527eced7dc7beaa5c48152b939d1ed0b34920c

---

**T053 服务岗第二轮结论为通过。阻断 0 项，必要依赖缺口 0 项。**

H=`b24fff2b7cc2ac6c5401aa9698527eced7dc7beaa5c48152b939d1ed0b34920c`。首尾均核到 12 阶段 120 件同摘要。额度 32%→31%，同周期。独立执行 `12EF-check.py`、`bridge.py`、`12CD-check.py`，均退出 0。以下另以标准库在内存重建请求、变更题设、核对实际回执。未写文件，未运行旧试点。

### 一、首轮差异与接手判定

|首轮假定或疑问|同版正式判据与复算结果|
|---|---|
|检索响应拟返回名称、原码、匹配词及三个位置|修正为仅给 `facts.candidates` 和实用的 `aliases1` 证据。释义通过选定后 `entry` 单查。`12F.md:69–87`、`12F-cases.json`|
|完整发布组合与全空五项，错侧可能触发缺版|两次实测均 `unavailable`。同侧合法 s2 才分别 `ok`、`build_required`。部分空为结构错。`12F.md:40–57`|
|续研缺进度保守放宽到 1～12000 剩余毫秒|本题明确游戏零点前不能启动，进度 ∈[0,5000]，剩余 ∈[7000,12000]。假设的排程只入 `hypothesis`。`extension.md:7–24`|
|原单及新单的编号、可省附件、状态是自拟的|正式 d0、N26、`renew`、`correction`、D/1、N27、N28 分工明确。另开单仍须 O9、B9、C5，不能从已选旧批删掉失权附件继续办。`12C.md:228–246`、`12D.md:139–205`|
|同值重复请求复用原回执|读请求每次重新验权、取得独立内部凭据。编辑、投放重试分别按自己的键查原处理与当前状态，旧签收不恢复资格。`12C.md:47–60`、`12E.md:187–231`、`12F.md:273–309`|
|I 的 1 可能只是无依据编辑输入|按变题直接替换受托教学原件，重新生成 19/65/66。1 对应 500ms 可送审，固定课堂原批准不适用，读者仍不可读。`12C.md:143–180`、`12D.md:109–124`、`12E.md:117–125`|

以上疑点均可由包内文稿、原件和同次试算确定，无需作者补充。

### 二、读契约和实算

以 `S1` 表示 `12F-cases.json` 第 1 条原样的 scopes[0]，`R(k,i)` 展开为 `{kind:k,id:i,revision:1}`。以下为实际结构的等价缩写。

```text
{schema:1,request:"find-first",op:"wiki",ref:null,scopes:[S1],
 reader:"session-A",epoch:7,purpose:"wiki",language:"zh-CN",
 query:{mode:"search",term:"外圈",type:null,examples:false},
 sort:"code,ref",page_size:10,cursor:null,return_to:null}
→ {schema:1,request:"find-first",status:"ok",ref:null,scopes:[S1],
 epoch:7,historical:false,
 data:{facts:{candidates:[R("GameRule","outer1")]}},
 proof:[{ref:R("Evidence","aliases1"),side:0,
 locator:"/teaching/aliases1",track:"rules",precision:"exact",
 nature:"synthetic",supports:["/data/facts/candidates/0"]}],
 return_key:null,next:null}
```

撤权点查实返 `{schema:1,request:"denied-case",status:"unavailable"}`，有权但旧代实返 `{schema:1,request:"find-first",status:"refresh_scope"}`，无正文、无返回点、无消费凭据。按结构→所有显式主体与授权→预期版本→缺版及身份→逐项适用性、冲突和缺证的顺序处理。历史另核权限，当前变化不能改写合法历史。权限、发布、主体修订、可知截止和视图代次在发出、续页、回跳时再核。原契约见 `0002/out/contracts.md:5–35`、`ports.md:9–21,38–58`。

实测“转运”返回 `choose_identity` 和 Technology/goal、UnitType/goal 两个首修订。选择科技后 t1 新开单、双槽 62000、42000，扣 90 食 60 金；已生效 A 列 completed、余额 50/60，分别 50000、30000。续研附已付 40/0、占槽1、drill-a 第1代、checked_ms=5000、有效进度5000，分别余 57000、37000，绝对结束 62000、42000，余费 50/60。缺进度分别 `[62000,67000]`、`[42000,47000]`，两者 `unverified`，前者必迟，后者未定。双槽进度 1999/2000 实返 45001/45000。输出每个推演字段有 `supports`，`parameters` 指向 `/query/context`、`/ref`。余额不足另给 `ok`、不可行与费用缺口，不编造完工时刻。

**依赖反查。** `invoke(req,given)` 同步给公开答复和内部 receipt，`read66(req,reply,given,receipt=...)` 只能解出其原冻结请求、环境、读取及输出。独立复算 coast1 标准三人、四人，两份公开答复相同，均 wide、96×80、160 食，内部 selector 分别为 3、4，互换凭据抛 `invalid_request`。一人、五人均空，hits=0 各自保留条件。由读取记录反查原件、定位、用途、时窗、授权、实际使用和空查，命中新增材料后从原选择器重算。拒绝未扫不记成空查。见 `12F.md:273–309`、`12E.md:156–170`。

### 三、编辑 U、异议重开与投放

实际编辑入口依 `12D.md:141–145`：

```text
{schema:1,key:"c5",op:"correct",base:"d0",field:"G1.U.duration",
 scope:"G1.standard",proof:["C5","O9"],cutoff_ms:7100,issue:"queue_or_work"}
→ {key:"c5",finding:"N26/c5@1",status:"pending"}
```

服务器取得身份与登记。原始 U 经 alpha 的 1.1、3.1 与 beta 的 4.1 归一为 2000ms，2 重传不增证。B9/v3/para2 仅标准包，T8/v1/line7 不增根。C5/v1/line1 报三秒。O9/tasks/4 对应 G1、A方、tasks、第2代、原行4，排队4000、实启5000、完成7000、7100已知。总时3000、等待1000、执行2000。实际 `correction` 作者 Ada 回 `review_required`，独立 Lee 回 `clarify_only`，错 prior=d1 回 `stale`。只能另拟释义，不能由此发布。

变题撤 alpha，从 beta 重建 U，明细为 `19/1ac58bf330bcf22ed179fd49739d5ecd20ac18d9df024793aec6ad351eb422f4@1`。O9 的 `known_ms=7101`，原窗 `[0,7101)` 实测观察为空，只有一条 negative、两条权限 66，无观察 65。系统 18 取得、20 可用、30 选择，`renew` 生成另单，`correction` 为 `pending`，`submission` 拒 `unresolved`。实际所需许可为 actor、beta、bulletin、correction、match、translation。本题 31 撤 match，旧批再开和 31 重取再开均拒 `unavailable`。另试仅撤 gamma，30、31 均可受理，内部编号相同，仍待补。T8 原单必核，另单仅按实际取用；无关资料不连坐。

若同域冲突已证，N26 先停相关格，C 双用途登记 holds、E 阻止在途签发、11 停旧投影，另审 N27 后净重建、换新代次并重发。独立 U 定义与异议审查分轨。12→11 首包 `schema=1,stream=class/U.duration,event=D/1,seq=1,prev=null,op=submit,scope=[G1,standard,wiki,teach]`，锁 19、路径、摘要、正反 65、依赖、实际复核材料、时刻和许可代。实测撤销决定2先于正文，随后原件、限域1、撤销2、重复2依次得到 `blocked→received→blocked→blocked→duplicate`，投影始终为空。新件须另发新事件和新决定。见 `12D.md:150–205`。

登记、暂存、准备、转交分别用 register、stage、prepare、forward。空间+主体+操作+请求号幂等，租约与水位并发核验，分区原子提交，失败回上次水位。报告、冻结、审批、切换、撤权、确认按 `12E.md:193–213` 独立登记。纯内容锁导出19、检验19、N27、N28，分析另核 63/64、留出及68。按域序持锁，先验 prior、fence、epoch、摘要、审批、许可及索引。N28、读指针、切前映像、待投递同事务。

复算 Switch，第5次故障后 A4 停用、H1 可用，重核新号6一起切到 A6、H3。迟到5仍失败，重复6不增加事件。撤 a 后回退至 A1 被拒，原 b/h2 保留。另回退至 A4 停用映像和合法 H1 成功，事件序 A8/H5。撤一项配套授权先封整组，失败不复用序号，清理未确认持续阻断。

### 四、路线、案例与新增反例

G1/G2 外距 84/100、近距各36，耗时42000/50000/18000/18000，余量6000/−2000/30000/30000。w1 有配对才给 +16，耗时净差8000。w5 只换右距离保留左规则，原局 +6000，推演 −2000。新例外6001使 G1 外耗时48001、最迟1511999、余量−1。撤 M.G2.outer 后独立三支仍可取，全部外路差及替换停用。撤 M 后四路均停，独立 G1 事后观察仍为1540000启动、1582000到达、晚22000。I 只有距离仍可取84，须全证重审另发才能恢复42000。见 `12A.md:179–183`、`12F.md:125,186–193,247–255`。

案例十一条全部原样复算相符。session-A/7 的外圈检索、案例、回位绑定 `example-0` 与 FG-01/A、seat1、1512000、lead 第2代、map1，回位第13行。只换第3代实返 `refresh_scope`。撤权原窗及回位均 `unavailable`，session-B/9 重走获得 `example-4`，旧键仍须刷新。见 `12F.md:264–271`。

**新增组合反例。** 同时重复 G1 外路词录、移除外路配对，保持独立原件。实测原词搜索 `ok []`，原词入口、回位、带原词来处的 w1/w3 均拒。去掉来处后 w1 得 `unverified/mapping`，只留两值，w3 正常。w2、w4、m1、m2 正常，w5 仅保留 +6000 并报 `mapping_missing`。单独修配对可恢复无来处的 +16，单独修词录可恢复案例。近路用 A.layout 后 A.pair 仍得0。两项复原后原业务答案恢复，真实环境必须新验权和新签入口。

I 的唯一支路在撤 M 后独立实测如下。

|输入|受托处置|提议及读者|
|---|---|---|
|0|distance/conflict/wrong_value，N26，1条65、5条66|不读 I.R，无提议，读者不可用|
|删除距离键|distance/unverified/absent，supplement，0条65、5条66|不读 I.R，无提议，读者不可用|
|1|取得 I.R，500ms|冻结距离及耗时，固定课堂对照未放行，读者不可用|
|84|取得 I.R，42000ms|模拟另审新代9，读者可用|

每次先核 actor、I、I.G1.outer 的许可与母子件，再取 `/layouts/G1/outer_u`，合法才取同族 I.R。有效整数区间 1 至 2⁶³−1，零、布尔和缺失分处置。原件恢复不能借旧定位或旧批准复活。

**未验范围** 仅签本岗设计可接手及离线教学行为。未验证真实数据与授权、生产并发和持久化、跨服务撤回延迟、外部模型或真实留出、实际 11 审议及页面发布。上述按 `README.md:69–83` 另有工程前提，不构成本次设计对照缺件。
