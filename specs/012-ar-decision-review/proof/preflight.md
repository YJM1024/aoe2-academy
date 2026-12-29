# 16A · 公共样例的开卷顺序与前置复算

T003 对应 FR-002、SC-002。先取[输入](../contracts/fixtures.json)算一份受限结果，封存版本、输入引用、输出和首差，再由持卷人打开 `sealed`。这里检验题设能否判错。作者预置的答案不计作双人盲标或非作者验收。涉及原局的数字分属三类材料，四个来源互不借值。

|取数键|来源与许可|首次截断与后续核对|
|---|---|---|
|T1、T2|[共同格图](../contracts/README.md)和[历史教学例](../../../docs/product/DECISION-LAB.md)上的原创两题。格图、红方一名工人、两处核查结果都是练习参数|T1 在 724000 第 1 组只看任务、地形、工人和库存。T2 独立从 756000 开始，用五人离开和 760000 核查任务。不得从任一题读另一题的题号、停点、首答或结果|
|F|[008 事件表](../../008-browser-replay/contracts/cases.json)与[单题授权第 3、6 节](../../008-browser-replay/access.md)。甲、教学空间、A 席、U、授权第 7 代|仅 1512000 第 1 组。26:00 含等时是题设，不开放早期计划。可读、可推导、可作答、可揭晓各须单独授权|
|S|[008 状态表](../../008-browser-replay/contracts/world.json)及[状态重建](../../008-browser-replay/state.md)。U 看本方与现见敌方白名单|从合法基准恢复到指定点，首次核 1500 第 1 组，另核裁片、队列、缺窗及旧号新代。没有实体坐标的渡口例不能补入|
|YV、YC|[逐项标准](../../../docs/delivery/v2.1.md)、[乙的原序与授权](../../../archive/decisions/v2.1/verification.md)、[施工来源](../../../docs/architecture/des-05.md#sources)、[代次](../../../docs/delivery/v1.0.md)和[时间原值](../../../research/references/one_second_audit_result.json)|YV 按观察席 2 三窗采样。YC 按独立的赛后研究轨读 4 条同刻记录。两者是纸面回归，未读取原数据库、真实账号或原图。构建、规则与 4944 原坐标等未证信息禁止补写|

## 1　把输入交给各方

1. 可信取数方以 `inputs` 的单个键定位 `sources`。局、事实、规则、构建、来源、修订、地图共同构成材料身份。008 的相对路径以 fixtures.json 为基准，核原字节 SHA-256 和材料头再取 `take`，不读上游 checks 作输入。008 事件主键是 id，取 `at=[at_ms,prefix]`，其余业务字段放 data，缺 track 的 SG 事件归 events。内嵌行用字典键。其余字段如 coverage、frames、signals 留在供方。原始行、摘要、原序、角色清单、全局代次均不随题下发。
2. 每次从干净副本开始。变体 base 指向输入键。变体名只在 variants 下解析，例如 T.switch 指核查切线用时，与专业问题表中的同名转型条目分开。对 `{input,rows,coverage,error,current}` 依次 drop 指定路径、set 指定值、add 新行。路径按斜杠拆分，数组下标从 0 起，点是键名字符。current 初始取受理时的授权代次和事实版。error 缺省表示时刻精确。变体为隔离试验，重编内部修订，不能覆盖历史或让变体名、内部版本差异进入答前内容。F.wait 仅删指定回援链并另给该窗穷尽声明，不能推出等待意图。F.late 整链平移 1 秒保留时长，首令延迟的单变量对照取 T.late。
3. 按[共同实体](../data-model.md)和[领域字典](../contracts/decisions.json)绑定。identity 对应 principal，grant 是当前授权代次，epoch 是请求代次，returnKey 仅宿主用。对象二元组为有符号原号和代次，引用含局版、轨、原键、字段、时刻及组。无代次只留证据内别名。真实 expiresAt、许可动作、投影修订、快照和回执由宿主另供。除显式时间例外，本卷假设在有效期内测试已列动作，不能作现实许可。
4. 可信宿主在 bind 留存请求之外的许可副本，先核主体、空间、用途、席位、版本、授权、现实时间，再交集游戏时界。只读请求仅能给本域游标。脚本将其换算为源位置 at 后核验，不能以请求改许可。from 含起点，through 含终点或 before 不含终点，必须二选一。T1、T2、F、YV 冻结在 through，省略 at 时也只读这一点。S、YC 和 sClip 明传 at。时间和组号各取 0 至 9007199254740991 的整数，非法类型、缺值、越界、无该组或组不连续均拒。误差上下界均须落窗。组不可拆，组内排序只为比对。先按席、轨、字段和授权裁剪，再从空记忆重建可见对象、连续段和片内代次。无权内容不占本域组号。YV 的 y.lost 是核验方对本窗空观察的记号。只从片内先见后失的变化生成提示，截掉前见时不能传这个记号。不因未知补零。缺可用记录或字段时撤去依赖的判断。切片起点已含的事件不重复应用。
5. `additionalGrants` 是另立授权的测试条件。base 只标材料来源，须重核并绑定新域。siteReview、checkReview、yReview 均须确认首答和揭晓、内容双许可。额外域不得越过各自终点。derive 是另授的解题辅助。fAudit 是独立全图核验身份，不沿用甲的单题资格。sClip 另签，以 before 取代 through。逐项模拟核验时先用 issue 从已核入口和完整回执建新域，再用 view 核对源位置，片内定位用 localClipRead。手改输入字段不构成新许可。教学表、独立账本及核卷结果不能当作盲题输入。演示文件有明文答案，仅验证投影逻辑，正式端应物理分发最小投影。
6. B 取时空锚与可见状态，C 同读前缀独立发现机会。D 按格图、人员、任务列全表，先封候选再查原位召回。E 分别取 parallel 和 three，禁止两本账混扣。F 讲解按引用与推导许可取数，G 按题版、身份、题次和回执另验。H 保持每题与返回键分离。第二题先开或跨页曝光时由 G 重核首题未见资格，不改原首答。

## 2　先填观察表，再比对预期

按[公平性成对检验](../../../docs/delivery/v2.1.md#acceptance)在同一席位、设置、顺序和设备先后播放基准与 `sameBefore` 14 个变体。另换顺序从空缓存重复。固定测量条件，屏蔽独立产生的随机关联号，同时保留原始记录。逐步比较请求与响应、异常与码长、分配与停点、题号和候选数序、默认焦点、图层与命中、键盘与读屏、缩略图、字幕与声音、模型输入与提示、导出、缓存、旧房和并行账号。首个可观察差异即拒。响应时延另做重复盲判，不能用字段相等替代。每对还要确认内部原件确实改变。

|正例与同前缀对照|必须能判错的观察|恢复后重查|
|---|---|---|
|T1 与 T.noOrder、T.gap、T.late、T.other、T.keep、T.past|首个可见组始终是 724000/1。无令却跳过题、以 725000 或 729000 为停点、预置 (3,3)、提前占 60 或显示高分点均拒。事后有覆盖的无令、缺段不明、明示保留应分别记 noOrder、undetermined、explicitHold|清旧推断，从许可左界重取。仅凭 t.order 不能宣称开工或完成。负编号 -7 有 t.crew 原证，不能取绝对值或按未知删掉|
|T.empty、T.wait、T.exact、T.noPlan、T.unknown、T.delay 是可见变更|有证无任务应空窗。必建子题只有一人，禁换人、替代、预排和提前承诺，锁至 726000 只能等。锁至 731000 仍有四格可等时完成，731001 已无解。若允许预排或绑定承诺，则现在已有选择。移除通行依据只能报未知。改起算只影响假设|重核人员释放和许可掩码，不能借后来下令补地形。重试回基准应恢复 48 格|
|T2 与 T.hidden、T.result，另试 T.switch、T.switchExact|只知五人离开和核查任务，不能断定主金作业中止。768000 世界轨不能进红方。另授 772000 只知 (5,1) 当时无人，改成 3 人仅此处更新。(4,5) 状态、离开原因、是否转采、可用人手及续投资金仍未知|到 776000 含等时。核查 12000 加下令 2000 后余 2000，切换 2000 恰好，3000 晚 1000。撤及时建议，保留不投入及补查。不得由后来的核查成功证明当时必能派人|
|F 与 F.wait、F.late、F.ending，另试 F.uncertain、F.route|收报到达时年龄 2000，不能从 1510000 出题。同组 receipt、ready、route 全部核实才放。收报误差跨截止不放该组，撤余量。删外路保障后只能算名义耗时，不能保证按期|补齐同版时间或通行依据后再查。失去题权、10:30 整到期、转授他人、换 F2 均不可用。撤第 7 代的迟到消息只清旧代，新签第 8 代须新入口|
|S 与 S.hidden|1500 仅有失视提示和 1000/1 的 [5.5,3.5] 末见。隐藏移动从 [6,3.5] 改到 [6.5,3.5] 不影响 U。不能从失视推死亡或传敌令|清两镜现见、跟随、拾取、声音。4000～4999 缺测，5000 独立基准须重选 7#2。旧 7#1 和猜测对象统一不可用。6000 末点可读|
|YV 与 Y.hidden、Y.past，另试 Y.left|259337 只能指向 258336 的 P，选“当前未知”。许可左界改成 259337 时连末见及其所触发的盲题都撤。不得由隐藏前史改变局部编号与载荷|另授 260338 才可见 R，不跨失视连线。不能证明坐标差或可派人复查。回题重取原窗，不保留 R|
|YC 与 Y.partial、Y.full、Y.noCancel、Y.wrongLife|1008202 的序号 0～4 依次只开放前 n 条。第 4 条后才准同刻事后功能。缺序号、负值、小数、5 或前后域错配拒绝。第 4 条倒退至 3 时先撤 e2604 与依赖项|查 1009008 命令与 1009021 移除，删命令或改代次不再关联取消。禁止从移除推出原因、竣工或可供盲答的建设机会|

**单项纠错**　controls 中 unlockQueue、exactQueue 只放开可生效预排和绑定承诺。按同一释放时间分别得 36、4 个可选格。shortCoverage 将无令证据截至 724001/0，改判未定。仅覆盖最晚毫秒的第 1 组也未证明整刻封口。本卷以覆盖至更晚毫秒作为充分条件。lateOrder 的指令在 731001/1，原行保留为窗外迟令，规定行动窗内仍无令。wrongOwner 发生归属冲突，不能计红方行动或断言无令。missingSight 从 1500/1 空记忆开片，不发 lost。脚本利用本例的可见移动取前见，不能替代生产中完整视野重建。

**首差记录示例**　按“输入版 → 权限 → 毫秒与组 → 轨及行 → 字段 → 输出端”登记首次不符、实际、预期、影响范围和恢复点。故意把 YC 的整刻结果交给 [1008202,1]，首差是列表第 2 项 c4196，本应无此项。拒该结果，撤下后序条目、统计、可访问节点、详情和迟到响应。重取该组只剩 c4195，再正走至第 4 条、回退并复核。授权或来源已失效则封闭原域，从合法入口重新发现。仅旧请求过时丢该响应，不清新域。

## 3　算式和封卷顺序

- T1 在 9×7 格内剔除五个阻挡，起点和三个作业格只排除选址，仍可通行。按最短步数分层。完工毫秒等于可开动时刻加 2000、步数乘 1000 和 6000。最短一格最晚 731000 启动。八步格在 724000 起算正好 740000。作用域按图内曼哈顿距离不超过 2 计，含不可走格。与通行表分开。
- 只在核完原位召回后取四点表。每点分项乘百分权重之和除以 100，保留未舍入值。中负荷排除高负荷推荐，保留其局面值。未知格不给分。每支余额 100−20−60＝20，两支并用超 40，第二支改耗 20 则恰好用完。三线另以 120、6、1 为上限，位串依次选前线、本家、侧面，0 完整、1 低负担。
- F 另授推导后外路 84÷2＝42 秒，最晚 1518000，余 6000 毫秒。近路 36÷2＝18 秒，只证现在开放。另授全图核验，以到达 1582000 分别减目标 1560000 和破口事件 1570000，得 22000 和 12000。U 即使另获本方到场也不能据此看全图破口。删破口或时钟不齐只撤相应差值。
- S 的 2100 第 2 组为受理、90 木、等待 0%，第 3 组才在产。2400 为 50%，2650 取消退至 120 木。另签片段 [2100/2,2650/0) 从受理基准开始，本地组 1、2 对应受理、实启，不带原下令、旧末见或退款。YC 的 806 毫秒到取消下令，再 13 毫秒移除，819 毫秒都在两个世界采样之间。

### 3.1　按当前许可收窄误差与命令归属

- `scopedErrors(a)` 只在 `view(a)` 已核绑定和时界的核验域内使用。先选该观察席和轨道，再选名义锚在当前可读前缀内的记录。按原组号检查误差闭区间，省略和与原时刻相同的零宽区间都不扣证。它以行键返回非零区间，畸形时标记为 None。名义锚在范围外的行既不补进来也不参与截断。另开讲评时依新域重取，不能借任一域的误差表判另一域。
- 在本域的行跨界或误差无效时，从该组开始撤回其后依赖。早先完备组可查。窗内有非零误差的原行仍可按来源和误差范围核读，依赖精确时刻的本题核卷不强判。T1、F 各自的同刻必要行须整组提交。缺了核查任务或合法收报时，T2、F 的相应余量不可用。原条件恢复后重新取数。原行、误差详情和无权原因均留在可信侧。
- `grid(a)` 先从完整授权上下文取合法四行。已经生成投影的 C 可单独调用 `gridFromProjection(x)` 做算术，x 只需 input 的 through、terms.start_ms 及 rows 的四个 data。纯函数拒绝缺行、额外行、字段错类及不适用本格图的输入，不能从该结果取得任何原局读取能力。中间复验曾把四行投影送回需绑定的入口并报缺 bound，现两个入口分别验证。
- `choice(a)` 按[原位核验](../options.md)检查单任务命令。先查主体、任务、动作种类、同代执行者、时间和格点。错类、缺字段、畸形坐标、错代、互相冲突的动作或讲评命令缺合法时标均记未定。明示保留若给执行者也要核同代。合法但非选址格的原令、晚于该格可行动时段的原令仍在记录中。只有全部方法窗已核完、命令轨覆盖充分且无合格发令，才能说窗内无令。不能从这个结论推断玩家没有下令或决定等待。

## 4　可重复的前置检查

在项目根运行以下 Python 代码，或用下一节命令提取执行。只用标准库。先重建输入和对照，再读预期。requestChecks 对输入副本直接 set 或 drop 顶层字段，绑定不变。controls 可用 fromVariant 指定先套用一个登记变体，再按路径修改源条件。view 返回 None 表示拒绝，空数组表示没有可交付记录。SG 缺口另取 coverage 和 world 判 gap，不以空事件表推断没有对象。检查限于源行、受限可见内容子集、时间与数字。代码中的比对记录留在核验端，不构成客户端字段白名单。

```python
from pathlib import Path
from copy import deepcopy
from collections import deque
from datetime import datetime
import json, hashlib
p = Path("specs/012-ar-decision-review/contracts")
pack = json.loads((p/"fixtures.json").read_text())
variants = pack["variants"]
def load(key):
    t = deepcopy(pack["inputs"][key])
    s = deepcopy(pack["sources"][t["source"]])
    if "file" in s:
        b = (p/s["file"]).read_bytes()
        assert hashlib.sha256(b).hexdigest() == s["sha256"]
        raw = json.loads(b)
        for k,v in s["material"].items():
            assert (raw[k]["id"] if k=="map" else raw[k]) == v
        s.update({k:raw[k] for k in s["take"]})
        rows = {}
        for e in s["events"]:
            data = {k:v for k,v in e.items() if k not in ("at_ms","prefix","audience","id","track")}
            rows[e["id"]] = dict(at=[e["at_ms"],e["prefix"]],track=e.get("track","events"),audience=e["audience"],data=data)
        s["rows"] = rows
    a = dict(key=key,input=t,rows=s["rows"],coverage=s["coverage"],error={},source=s)
    return bind(a,key in pack["requests"]["frozen"])
def bind(a,frozen):
    # 可信试验台签发独立副本，调用者只提交 input，不接收或修改以下快照。
    t = a["input"]
    a["bound"] = deepcopy({k:v for k,v in t.items() if k!="at"})
    a["material"] = deepcopy(a["source"]["material"])
    a["current"] = dict(grant=t["grant"],facts=a["material"]["facts"])
    a["frozen"] = frozen
    return a
def patch(v):
    a = patch(variants[v["fromVariant"]]) if "fromVariant" in v else load(v["base"])
    for path in v.get("drop",[]):
        parent,name = path.rsplit("/",1)
        d = a
        for x in parent.split("/"): d = d[x]
        del d[name]
    for path,val in v.get("set",{}).items():
        d = a
        *parts,name = path.split("/")
        for x in parts: d = d[int(x) if isinstance(d,list) else x]
        assert name in d or d is a["error"]
        d[name] = val
    for name,row in v.get("add",{}).items():
        assert name not in a["rows"]
        a["rows"][name] = row
    # 仅登记的条件变更允许另签。不能把任意请求重新登记成授权。
    if any(same(v,row) for row in (variants["Y.left"],variants["T.delay"],variants["F.expire"],pack["controls"]["missingSight"])):
        bind(a,a["frozen"])
    return a
def validPoint(v):
    return type(v) is list and len(v)==2 and all(type(n) is int and 0<=n<2**53 for n in v)
def same(x,y):
    return json.dumps(x,sort_keys=True)==json.dumps(y,sort_keys=True)
def seatRows(a):
    t = a["input"]
    return {k:r for k,r in a["rows"].items() if type(r) is dict and type(r.get("audience")) is list
            and t["observer"] in r["audience"] and r.get("track") in t["tracks"]}
def validRowPoint(r):
    at = r.get("at")
    # 0 是基准或首组前状态，不能用来证实发令。
    return validPoint(at) and (r["track"]!="order" or at[1]>0)
def scopedErrors(a):
    # 仅在 view 验过绑定和界限的供方域使用。返回非零时差闭区间，None 项表示无法核时。
    t = a["input"]
    lo,hi = t["from"],t.get("at",t.get("through"))
    out = {}
    for k,r in seatRows(a).items():
        if not validRowPoint(r):
            if a.get("issued")=="siteReview" and r["track"]=="order": out[k]=None
            continue
        ms,group = r["at"]
        if not lo<=r["at"]<=hi or k not in a["error"]: continue
        span = a["error"][k]
        if not validPoint(span) or not span[0]<=ms<=span[1]: out[k]=None
        elif span[0]!=span[1]: out[k]=span
    return out
def view(a):
    if a is None: return None
    t = a["input"]
    if not same({k:v for k,v in t.items() if k!="at"},a["bound"]): return None
    if not same(a["source"]["material"],a["material"]): return None
    if not same(a["current"],dict(grant=t["grant"],facts=a["material"]["facts"])): return None
    if "valid" in t and not (datetime.fromisoformat(t["valid"][0]) <= datetime.fromisoformat(t["now"]) < datetime.fromisoformat(t["valid"][1])): return None
    if ("through" in t)==("before" in t): return None
    lo,limit = t.get("from"),t.get("through",t.get("before"))
    hi = t.get("at",limit if a["frozen"] else None)
    if not all(validPoint(v) for v in (lo,hi,limit)): return None
    if hi<lo or hi>limit or ("before" in t and hi==limit) or (a["frozen"] and hi!=limit): return None
    bySeat = seatRows(a)
    # 只对已进入本域的证据核误差。越界时撤同组及后继，不能让片外旧行成为截断点。
    bad = []
    for k,span in scopedErrors(a).items():
        r = bySeat[k]
        if not validRowPoint(r): continue
        at = r["at"]
        if span is None or [span[0],at[1]]<lo or [span[1],at[1]]>hi: bad.append(at)
    rec = [(r["at"],k,r.get("data")) for k,r in bySeat.items() if validRowPoint(r) and lo<=r["at"]<=hi]
    if a["key"]=="F" and a["frozen"]:
        if {k for _,k,_ in rec}!={"receipt","ready","route"}: return None
    emptyBase = False
    if t["source"]=="SG-02":
        # 按本样例中 U 可见的移动记录和对象代次查前见，排除同组、未来、断段和误差越界。
        prior = [(at,d["actor"]) for at,k,d in rec if d.get("kind")=="move" and at not in bad]
        rec = [(at,k,d["kind"]) for at,k,d in rec]
        for r in a["source"]["signals"]:
            at = [r["at_ms"],r["prefix"]]
            if r["observer"]!=t["observer"] or "signals" not in t["tracks"] or not lo<=at<=hi: continue
            left = max(x for x in a["coverage"]["independent_bases_ms"] if x<=at[0])
            if any(left<=prev[0] and prev<at and obj==r["subject"] for prev,obj in prior):
                rec.append((at,"signal",r["kind"]))
            elif at==lo==hi: emptyBase = True
        if any(x<=hi[0]<y for x,y in a["coverage"]["gap_half_open_ms"]):
            return [] if hi[1]==0 else None
        start = max(x for x in a["coverage"]["independent_bases_ms"] if x<=hi[0])
        rec = [r for r in rec if r[0][0]>=start]
    if t["source"]=="00123" and not any(k=="y.seen" for _,k,_ in rec):
        rec = [r for r in rec if r[1]!="y.lost"]
    # 只按本域可见证据核组。无前见的左端失视锚可转为独立空基准。
    if hi[1] and not any(at==hi for at,k,d in rec):
        if emptyBase and not rec: return []
        return None
    groups = {}
    for at,k,d in rec:
        if at[1]: groups.setdefault(at[0],set()).add(at[1])
    for ms,seq in groups.items():
        first = max(1,lo[1]) if ms==lo[0] else 1
        if min(seq)!=first or len(seq)!=max(seq)-first+1: return None
    def local(at):
        return [at[0],sorted(groups[at[0]]).index(at[1])+1] if at[1] else at
    return sorted((local(at),k,d) for at,k,d in rec if not bad or at<min(bad))
def issue(a,name,receipts):
    # receipts 是核验方在另一域显式设定的布尔回执。本函数不处理真实账号。
    g = pack["additionalGrants"][name]
    if a["key"]!=g["base"] or view(a) is None or a.get("issued"): return None
    if not all(receipts.get(k) is True for k in g["requires"]): return None
    b = deepcopy(a)
    t = b["input"]
    for k in ("from","through","at","identity","space","seat","observer","purpose","question","tracks","grant"):
        if k in g: t[k]=deepcopy(g[k])
    if "before" in g:
        t.pop("through",None)
        t["before"]=deepcopy(g["before"])
    if "at" not in g: t["at"]=deepcopy(t["through"])
    if "terms" in g: t["terms"].update(g["terms"])
    if g["action"]=="audit":
        for k in ("terms","valid","now"): t.pop(k,None)
    t["epoch"]+=1
    t["returnKey"]="back-"+name
    b["issued"]=name
    return bind(b,g["action"]=="derive")
def world(a,at):
    s = a["source"]
    if any(x<=at[0]<y for x,y in a["coverage"]["gap_half_open_ms"]): return None
    start = max(t for t in a["coverage"]["independent_bases_ms"] if t<=at[0])
    w = deepcopy(next(f for f in s["frames"] if f["at_ms"]==start))
    for r in sorted(a["rows"].values(),key=lambda r:r["at"]):
        if not [start,0]<r["at"]<=at: continue
        for key,value in r["data"]["set"].items():
            *parts,last = key.split(".")
            d = w
            for x in parts: d = d[x]
            d[last] = value
    return w
base = {k:load(k) for k in pack["inputs"]}
cases = {k:patch(v) for k,v in variants.items()}
def data(a,k): return a["rows"][k]["data"]
def anchor(a,k): return a["rows"][k]["at"][0]
def exactInputs(a,keys):
    # 撤出越界或时刻不确定的依赖，避免从原行绕过投影重算精确值。
    projected = view(a)
    if projected is None or scopedErrors(a): return None
    values = {k:d for _,k,d in projected}
    if any(type(values.get(k)) is not dict for k in keys): return None
    if a["input"]["source"]=="TWR-01":
        for k in keys:
            rule = pack["sources"]["TWR-01"]["rows"][k]
            if any(not same(a["rows"][k].get(f),rule[f]) for f in ("at","track")): return None
    return [values[k] for k in keys]
siteFields = ("t.grid","t.crew","t.signal","t.stock")
def frozenSite(a):
    # 原题入口另核登记的身份、事实版本、许可范围和题设，不凭一次 bind 替换原题。
    if type(a) is not dict or a.get("key")!="T1" or a.get("frozen") is not True or a.get("issued"): return False
    if not all(type(a.get(k)) is dict for k in ("input","source","material","current","rows","error","bound")): return False
    ref = pack["inputs"]["T1"]
    given = a["input"]
    if not all(same(given.get(k),v) for k,v in ref.items() if k!="terms"): return False
    if not same(a["material"],pack["sources"][ref["source"]]["material"]): return False
    terms = given.get("terms")
    if type(terms) is not dict or not validPoint([terms.get("start_ms"),0]): return False
    if not same(terms.get("scope"),ref["terms"]["scope"]): return False
    return same(a["source"].get("material"),a["material"]) and view(a) is not None
def grid(a):
    if not frozenSite(a): return None
    inputs = exactInputs(a,siteFields)
    if inputs is None: return None
    # 同一 grid-1 只能用已冻结的地形和时长。变更试算走下方纯函数，不能给原题签结论。
    terrain = pack["sources"][a["input"]["source"]]["rows"]["t.grid"]["data"]
    g = inputs[siteFields.index("t.grid")]
    if not all(k in g and same(g[k],v) for k,v in terrain.items()): return None
    t = a["input"]
    clock = {"through":t["through"],"terms":{"start_ms":t["terms"]["start_ms"]}}
    return gridFromProjection(dict(input=clock,rows={k:dict(data=v) for k,v in zip(siteFields,inputs)}))
def gridFromProjection(x):
    # C 已在 previewC 内核过投影。此纯函数只做题设算术，不查原行也不发证。
    if type(x) is not dict or set(x)!={"input","rows"}: return None
    if type(x["rows"]) is not dict or set(x["rows"])!=set(siteFields): return None
    t = x["input"]
    if type(t) is not dict or type(t.get("terms")) is not dict or not validPoint(t.get("through")): return None
    if not all(type(v) is dict and set(v)=={"data"} and type(v["data"]) is dict for v in x["rows"].values()): return None
    g,c,q,stock = (data(x,k) for k in siteFields)
    if any(type(q.get(k)) is not bool for k in ("required","allowQueue","allowCommit","allowSubstitute","allow_equal")): return None
    if q.get("kind")!="siteWindow" or q.get("task")!="front-site" or q.get("owner")!="red" or q["allowSubstitute"]: return None
    if q.get("objective")!="选择是否投入及建造位置" or not same(c.get("cell"),[1,3]): return None
    if not same(c.get("object"),[-7,1]) or c.get("owner")!=q["owner"]: return None
    if not validPoint([c.get("count"),c.get("required")]) or c["required"]!=1 or c["count"]>1: return None
    if not validPoint([stock.get("stock"),stock.get("locked")]) or not validPoint([stock.get("cost"),0]): return None
    if stock.get("unit")!="教学单位": return None
    staffOK = c["count"]>=c["required"]
    fundsOK = stock["stock"]-stock["locked"]>=stock["cost"]
    if g.get("mask")!="allExcept" or not same(g.get("origin"),[0,0]) or g.get("axes")!=["east","south"]: return None
    if g.get("no_site")!=["originOfCrew","jobs"] or not same([g.get("footprint"),g.get("radius_L1")],[1,2]): return None
    if not validPoint(g.get("size")) or g["size"]!=[9,7] or not validPoint(c.get("cell")): return None
    if not validPoint([q.get("due_ms"),c.get("free_ms")]): return None
    if not validPoint([g.get("prepare_ms"),g.get("build_ms")]) or not validPoint([g.get("step_ms"),x["input"]["terms"].get("start_ms")]): return None
    for field in ("blocked","jobs"):
        if type(g.get(field)) is not list or not all(validPoint(v) for v in g[field]): return None
    if not same(g.get("moves"),[[0,-1],[1,0],[0,1],[-1,0]]): return None
    cells = {(i,j) for i in range(g["size"][0]) for j in range(g["size"][1])}
    start = tuple(c["cell"])
    walk = cells - set(map(tuple,g["blocked"]))
    if start not in walk or not set(map(tuple,g["blocked"]))<=cells or not set(map(tuple,g["jobs"]))<=walk: return None
    dist,queue = {start:0},deque([start])
    while queue:
        i,j = queue.popleft()
        for dx,dy in g["moves"]:
            v = i+dx,j+dy
            if v in walk and v not in dist:
                dist[v] = dist[i,j]+1
                queue.append(v)
    sites = set(dist) - {start} - set(map(tuple,g["jobs"]))
    init = max(x["input"]["terms"]["start_ms"],c["free_ms"],x["input"]["through"][0])
    end = {v:init+g["prepare_ms"]+g["build_ms"]+g["step_ms"]*dist[v] for v in sites}
    if any(e>=2**53 for e in end.values()): return None
    limit = q["due_ms"]-int(not q["allow_equal"])
    return cells,dist,end,sum(staffOK and fundsOK and e<=limit for e in end.values())
actual = {k:view(a) for k,a in base.items()}
observed = {k:view(a) for k,a in cases.items()}
cells,dist,end,n = grid(base["T1"])
def checkSlack(a):
    values = exactInputs(a,("t.leave","t.check"))
    if values is None: return None
    q = values[1]
    expected = pack["sources"]["TWR-01"]["rows"]
    if not same(values[0],expected["t.leave"]["data"]): return None
    for k in ("kind","objective","candidate","other","observerAvailable","newBudget"):
        if not same(q.get(k),expected["t.check"]["data"][k]): return None
    if not validPoint([q.get("due_ms"),q.get("check_ms")]) or not validPoint([q.get("issue_ms"),q.get("switch_ms")]): return None
    if type(q.get("allow_equal")) is not bool or q.get("kind")!="checkWindow": return None
    begin = max(a["input"]["terms"]["start_ms"],a["input"]["through"][0])
    finish = begin+sum(q[k] for k in ("check_ms","issue_ms","switch_ms"))
    return q["due_ms"]-int(not q["allow_equal"])-finish if finish<2**53 else None
slack = {"T2":checkSlack(base["T2"])}
for key in ("T.switch","T.switchExact"): slack[key]=checkSlack(cases[key])
# 先封前缀，后取讲评与核卷。
s = pack["sealed"]
assert set(variants)==set(s["variants"])
for k,ids in s["prefix"].items(): assert [r[1] for r in actual[k]]==ids,k
for k in s["sameBefore"]:
    ref = variants[k]["base"]
    assert cases[k]!=base[ref] and observed[k]==actual[ref],k
for k in ("T.empty","T.wait","T.noPlan","T.unknown","T.switch","F.uncertain","F.route","Y.left","Y.full"):
    assert observed[k]!=actual[variants[k]["base"]],k
assert all(observed[k] is None for k in ("F.expire","F.old","F.revision"))
assert observed["F.uncertain"]==observed["Y.left"]==[]
assert "outer_guaranteed_to_due" not in data(cases["F.route"],"route")
assert "order" not in cases["F.wait"]["rows"] and "end" not in cases["F.ending"]["rows"]
assert anchor(cases["F.late"],"order")==1541000
def emptyVerified(a):
    signal = exactInputs(a,("t.signal",))
    return (signal is not None and a["key"]=="T1" and signal[0].get("kind")=="verifiedNoTask"
            and signal[0].get("scope")=="front-site" and signal[0].get("complete") is True)
def classifyLock(a):
    if not frozenSite(a): return ["denied",None]
    if emptyVerified(a): return ["empty",0]
    signal = exactInputs(a,("t.signal",))
    if signal is None: return ["unknown",None]
    q = signal[0]
    g = grid(a)
    if g is None: return ["unknown",None]
    n = g[3]
    if not n: return ["none" if q["required"] else "unknown",0]
    if data(a,"t.crew")["free_ms"]>a["input"]["through"][0] and not (q["allowQueue"] or q["allowCommit"]):
        return ["wait" if q["required"] else "unknown",n]
    return ["open" if n>1 or not q["required"] else "sole",n]
def choice(a):
    # T1 单任务。先判当前承诺窗，再核获准建造令的时间与归属。
    status,_ = classifyLock(a)
    if status=="denied": return None
    if status=="unknown": return "undetermined"
    if status!="open": return "notApplicable"
    q,c,g,stock = exactInputs(a,("t.signal","t.crew","t.grid","t.stock"))
    # 本卷未提供预排或提前承诺轨的独立穷尽证明。
    if q["required"] or q["allowQueue"] or q["allowCommit"] or c["free_ms"]>a["input"]["through"][0]:
        return "undetermined"
    cells,dist,end,n = grid(a)
    lo = max(a["input"]["through"],[a["input"]["terms"]["start_ms"],0],[c["free_ms"],0])
    latest = {v:q["due_ms"]-int(not q["allow_equal"])-g["prepare_ms"]-g["build_ms"]-dist[v]*g["step_ms"] for v in end}
    hi = max(latest.values())
    b = issue(a,"siteReview",dict(confirmed=True,revealAllowed=True,contentAllowed=True))
    evidence = view(b)
    if evidence is None or scopedErrors(b): return "undetermined"
    count,hold = 0,False
    for at,k,d in evidence:
        if b["rows"][k]["track"]!="order": continue
        if not validPoint(at) or type(d) is not dict: return "undetermined"
        if at<lo or at[0]>hi: continue
        if d.get("owner")!=q["owner"] or d.get("task")!=q["task"]: return "undetermined"
        if d.get("kind")=="recordedHold":
            if "actor" in d and not same(d["actor"],c["object"]): return "undetermined"
            hold = True
            continue
        if d.get("kind")!="buildOrder" or not same(d.get("actor"),c["object"]): return "undetermined"
        if not validPoint(d.get("cell")) or tuple(d["cell"]) not in cells: return "undetermined"
        v = tuple(d["cell"])
        if v in latest and at[0]<=latest[v]: count+=1
    if count: return "observed" if count==1 and not hold else "undetermined"
    if hold: return "explicitHold"
    cov = a["coverage"].get("orders") if type(a.get("coverage")) is dict else None
    full = (type(cov) is dict and cov.get("complete") is True and cov.get("actor")==q["owner"]
            and cov.get("scope")=="首问建造命令" and validPoint(cov.get("from"))
            and validPoint(cov.get("through")) and cov["from"]<=lo
            and cov["through"][0]>hi and b["input"]["through"][0]>hi)
    return "noOrder" if full else "undetermined"
for k in ("T.noOrder","T.gap","T.keep"):
    assert choice(cases[k])==s["variants"][k]["choice"]
assert anchor(cases["T.late"],"t.order")==729000 and data(cases["T.other"],"t.order")["cell"]==[4,2]
assert data(cases["T.empty"],"t.signal")["complete"] and data(cases["T.wait"],"t.crew")["free_ms"]==726000
for k,a in (("T.hidden",cases["T.hidden"]),("T.result",cases["T.result"])):
    after = issue(a,"checkReview",{"confirmed":True,"revealAllowed":True,"contentAllowed":True})
    assert [r[1] for r in view(after)]==["t.leave","t.check","t.seen"]
    assert view(after)[-1][2]["people"]==(3 if k=="T.result" else 0)
z = s["T1"]
assert [len(cells),len(dist),len(end),n,sum(e==740000 for e in end.values())]==[z[k] for k in ("cells","walk","site","onTime","equal")]
assert [sum(dist[v]==i for v in end) for i in range(1,11)]==z["histogram_1_to_10"]
assert grid(cases["T.unknown"]) is None
assert [grid(cases[k])[3] for k in ("T.delay","T.exact","T.noPlan")]==[42,4,0]
assert 740000-min(grid(cases["T.noPlan"])[2].values())==-1
assert slack=={"T2":2000,"T.switch":-1000,"T.switchExact":0}
lesson = pack["lesson"]
table = lesson["sites"]
sites = [table["table"][k] for k in z["bySite"]["order"]]
points = [tuple(r["cell"]) for r in sites]
assert tuple(data(base["T1"],"t.order")["cell"]) in end
assert data(base["T1"],"t.crew")["object"]==data(base["T1"],"t.order")["actor"]==[-7,1]
assert [dist[v] for v in points]==z["bySite"]["steps"]
assert [end[v] for v in points]==z["bySite"]["finish_ms"]
assert [sum(abs(x-i)+abs(y-j)<=2 for i,j in cells) for x,y in points]==z["bySite"]["area"]
for tag,w in table["weights_pct"].items():
    assert sum(w)==100
    scores = [sum(x*y for x,y in zip(r["values"],w))/100 for r in sites]
    assert scores==z["bySite"][tag]
    for level in ("Medium","High"):
        k = tag+level
        if k in z["bestInTable"]:
            eligible = [i for i,r in enumerate(sites) if level=="High" or r["load"]!="高"]
            assert z["bySite"]["order"][max(eligible,key=scores.__getitem__)]==z["bestInTable"][k]
b = lesson["parallel"]
assert b["stock"]-b["locked"]-sum(b["branches"])==-40
assert b["stock"]-b["locked"]-b["branches"][0]-b["replaceSecond"]==0
for bits,expected in z["three"].items():
    rows = [lesson["three"]["options"][k][int(bit)] for k,bit in zip(("front","home","side"),bits)]
    assert list(map(sum,zip(*rows)))==expected
f = base["F"]
def reliefMetrics(a):
    if not a or a.get("issued")!="derive": return None
    rows = exactInputs(a,("receipt","ready","route"))
    if rows is None: return None
    receipt,ready,route = rows
    if ready.get("hard_lock") is not False or route.get("outer_guaranteed_to_due") is not True: return None
    if not validPoint([route.get("outer_u"),route.get("prep_ms")]) or not validPoint([route.get("speed_u_s"),0]) or not route["speed_u_s"]: return None
    speed = route["speed_u_s"]
    outer = (1000*route["outer_u"]+speed-1)//speed+route["prep_ms"]
    latest = a["input"]["terms"]["due_ms"]-outer
    return [outer,latest,latest-anchor(a,"receipt")]
deriveOK = dict(deriveAllowed=True,exposureRecorded=True)
assert reliefMetrics(f) is None
assert reliefMetrics(issue(f,"derive",deriveOK))==[42000,1518000,6000]
assert all(reliefMetrics(issue(cases[k],"derive",deriveOK)) is None for k in ("F.uncertain","F.route"))
route = data(f,"route")
assert anchor(f,"receipt")-data(f,"receipt")["observed_ms"]==s["F"]["age_ms"]
assert route["short_requires_clear"] and route["short_u"]*1000/route["speed_u_s"]==18000
assert [anchor(f,"arrive")-v for v in (f["input"]["terms"]["due_ms"],anchor(f,"breach"))]==[22000,12000]
sg = base["S"]
for a in (sg,cases["S.hidden"]):
    w = world(a,[1500,1])["views"]["U"]
    assert "7#1" not in w["visible"] and w["last_seen"]["7#1"]["xy"]==s["S"]["lastXY"]
for i,at in enumerate(s["S"]["queueAt"]):
    w = world(sg,at)
    q = w["objects"]["2#1"]["queue"]
    assert w["players"]["A"]["resources"]["wood"]==s["S"]["wood"][i]
    assert (q[0]["state"] if q else "empty")==s["S"]["queue"][i]
    assert (q[0]["progress_pct"] if q else "na")==s["S"]["progress_pct"][i]
for k in ("S.beforeStart","S.gap","S.reuse"):
    a = cases[k]
    w = world(a,a["input"]["at"])
    if k=="S.beforeStart": assert w["objects"]["2#1"]["queue"][0]["state"]=="waiting"
    if k=="S.gap": assert w is None
    if k=="S.reuse": assert "7#2" in w["views"]["U"]["visible"] and "7#1" not in w["objects"]
assert world(sg,[3999,0]) and world(sg,[4000,0]) is None and world(sg,[4999,0]) is None
assert "7#2" in world(sg,[5000,0])["views"]["U"]["visible"]
y = deepcopy(base["YC"])
for i in (0,1,2,3,4,3,1):
    y["input"]["at"]=[1008202,i]
    assert [r[1] for r in view(y)]==s["YC"]["order"][:i]
u,v,w = [anchor(y,k) for k in ("e2604","c4198","x3187281")]
assert [v-u,w-v,w-u]==[806,13,819]
assert "c4198" not in cases["Y.noCancel"]["rows"]
assert data(cases["Y.wrongLife"],"c4198")["object"]!=data(y,"e2604")["object"]
assert len(observed["Y.partial"])==3
bad = observed["Y.full"]
assert bad[1][1]=="c4196" and len(actual["YC"])==1
# 越界、错主体、漏序、独立发证与左界重编均有拒绝和可恢复的正控。
refused = []
for name,r in pack["requestChecks"].items():
    a = load(r["base"])
    a["input"].update(r["set"])
    for field in r.get("drop",[]): del a["input"][field]
    if view(a) is None: refused.append(name)
    assert view(load(r["base"]))==actual[r["base"]]
assert refused==s["requestChecks"]["reject"]
extra = {}
for name,g in pack["additionalGrants"].items():
    a = base[g["base"]]
    receipts = {k:True for k in g["requires"]}
    for k in g["requires"]: assert issue(a,name,{**receipts,k:False}) is None
    extra[name]=issue(a,name,receipts)
    assert view(extra[name]) is not None and view(a)==actual[g["base"]]
assert "t.order" in [k for at,k,d in view(extra["siteReview"])]
assert "breach" in [k for at,k,d in view(extra["fAudit"])]
assert "y.again" in [k for at,k,d in view(extra["yReview"])]
assert view(extra["derive"])==actual["F"]
clip = extra["sClip"]
for i,sourcePoint in enumerate(s["requestChecks"]["sClipSource"],1):
    clip["input"]["at"]=sourcePoint
    projected = view(clip)
    assert [r[1] for r in projected]==s["requestChecks"]["sClipKeys"][:i]
    assert [r[0] for r in projected]==s["requestChecks"]["sClipLocal"][:i]
for at in ([2100,1],[2650,0],[2650,1]):
    clip["input"]["at"]=at
    assert view(clip) is None
clip["input"]["at"]=[2649,0]
assert len(view(clip))==3
# 源片和本域分别查组，不能把本地第 2 组解释成源第 2 组。
def localClipRead(a,at):
    if not validPoint(at) or a.get("issued")!="sClip": return None
    lo = a["input"]["from"]
    if at<[lo[0],1] or at>=a["input"]["before"]: return None
    b = deepcopy(a)
    b["input"]["at"]=[at[0],at[1]+lo[1]-1] if at[0]==lo[0] else at
    return view(b)
assert localClipRead(clip,[2100,1])[-1][1]=="queue-accept"
assert localClipRead(clip,[2100,2])[-1][1]=="queue-start"
assert all(localClipRead(clip,at) is None for at in ([2100,0],[2100,3],[2650,0]))
for member in ("receipt","ready","route"):
    split = deepcopy(base["F"])
    del split["rows"][member]
    assert view(split) is None
mist = deepcopy(base["YC"])
mist["input"]["at"]=[1008202,4]
mist["error"]["c4196"]=[1008202,1008203]
assert [r[1] for r in view(mist)]==["c4195"]
assert classifyLock(cases["T.wait"])==["wait",36]
assert classifyLock(cases["T.exact"])==["wait",4]
assert classifyLock(cases["T.noPlan"])==["none",0]
controls = {k:patch(v) for k,v in pack["controls"].items()}
for k,a in controls.items():
    probe = view(a) if k=="missingSight" else classifyLock(a) if k.endswith("Queue") else choice(a)
    assert probe==s["controls"][k],(k,probe)
narrow = deepcopy(cases["T.noOrder"])
narrow["coverage"]["orders"]["through"]=[731000,1]
assert choice(narrow)=="undetermined"
# 只提供同刻或较晚的记录，也不能触发此前失视。
for moved,who in (([1500,1],"7#1"),([1600,1],"7#1"),([1451,1],"7#2")):
    probe = deepcopy(base["S"])
    probe["input"]["at"]=[1600,0] if moved[0]<1600 else [1600,1]
    del probe["rows"]["step-1"]
    probe["rows"]["step-2"]["at"]=moved
    data(probe,"step-2")["actor"]=who
    assert not any(r[1]=="signal" for r in view(probe))
# R1/R2 回归。每次从新副本改一项，先核盲窗，再看可授讲评，恢复原件重试。
def preflightRegression():
    step = {"input":{"terms":{"start_ms":724000},"through":[724000,1]},
            "rows":{k:{"data":v} for _,k,v in view(base["T1"])}}
    assert grid(step) is None and gridFromProjection(step)==grid(base["T1"])
    damaged = 0
    for key,row in step["rows"].items():
        short = deepcopy(step)
        del short["rows"][key]
        assert gridFromProjection(short) is None
        damaged += 1
        for prop in row["data"]:
            for remove in (True,False):
                badInput = deepcopy(step)
                record = badInput["rows"][key]["data"]
                if remove: del record[prop]
                else: record[prop] = None
                assert gridFromProjection(badInput) is None,(key,prop)
                damaged += 1
    for field,value in (("through",[724000,True]),("terms",{}),("terms",{"start_ms":724000.0})):
        broken = deepcopy(step)
        broken["input"][field]=value
        assert gridFromProjection(broken) is None
        damaged+=1
    assert gridFromProjection(step)[3]==48

    unknown = 0
    for case,expected in (("T.empty",["empty",0]),("T.wait",["wait",36])):
        a=deepcopy(cases[case])
        q=data(a,"t.signal")
        for prop in list(q):
            value=q.pop(prop)
            assert classifyLock(a)==["unknown",None] and choice(a)=="undetermined",prop
            q[prop]=value
            assert classifyLock(a)==expected and choice(a)=="notApplicable"
            unknown+=1
    for prop,badValue in (("kind","noTask"),("scope","other"),("scope",None),("complete","false"),
                          ("complete",1),("complete",False),("complete",None)):
        a=deepcopy(cases["T.empty"])
        q=data(a,"t.signal")
        value=q[prop]
        q[prop]=badValue
        assert classifyLock(a)==["unknown",None] and choice(a)=="undetermined"
        q[prop]=value
        assert classifyLock(a)==["empty",0] and choice(a)=="notApplicable"
        unknown+=1
    for row in ("t.leave","t.check"):
        a=deepcopy(base["T2"])
        q=data(a,row)
        for prop in list(q):
            value=q.pop(prop)
            assert checkSlack(a) is None,prop
            q[prop]=value
            assert checkSlack(a)==2000
            unknown+=1

    toggles=0
    for variant,n in (("T.wait",36),("T.exact",4),("T.noPlan",0)):
        a=deepcopy(cases[variant])
        q=data(a,"t.signal")
        for required in (True,False):
            for queue in (True,False):
                for commit in (True,False):
                    q.update(required=required,allowQueue=queue,allowCommit=commit)
                    status="open" if n and (queue or commit) else "unknown" if not required else "wait" if n else "none"
                    assert classifyLock(a)==[status,n]
                    assert choice(a)==("undetermined" if status in ("open","unknown") else "notApplicable")
                    toggles+=1
        q.update(required=True,allowQueue=False,allowCommit=False)
        assert classifyLock(a)==["wait" if n else "none",n] and choice(a)=="notApplicable"
    for key,n in (("unlockQueue",36),("exactQueue",4)):
        assert classifyLock(controls[key])==["open",n] and choice(controls[key])=="undetermined"
    print("withdrawRestore",unknown,"lockModes",toggles)

    invalid = 0
    def checkOrder(a):
        assert view(a)==actual["T1"] and choice(a)=="undetermined"
    for key in ("kind","task","owner","actor","cell"):
        a=deepcopy(base["T1"])
        cmd = data(a,"t.order")
        value = cmd.pop(key)
        checkOrder(a)
        invalid+=1
        cmd[key]=value
        assert choice(a)=="observed"
    for key,value in (("kind","accepted"),("kind","cancelOrder"),("task","other"),("owner","blue"),
                      ("actor",[-7,True]),("actor",[-7,2]),("actor",[-7.0,1]),("actor",None),
                      ("cell",[True,3]),("cell",[3,3.0]),("cell",["3",3]),("cell",None),
                      ("cell",[3]),("cell",[9,0]),("cell",[-1,3]),("cell",[2**53,1])):
        a=deepcopy(base["T1"])
        data(a,"t.order")[key]=value
        checkOrder(a)
        invalid+=1
    for at in (None,[725000],[725000,True],[725000,0],[725000,1.2],[725000.0,1],[-1,1],[2**53,1]):
        a=deepcopy(base["T1"])
        a["rows"]["t.order"]["at"]=at
        checkOrder(a)
        invalid+=1
    for key,value in (("actor",[-7,2]),("actor",[-7,True]),("kind","started"),("task","other"),("owner","blue")):
        a=deepcopy(cases["T.keep"])
        data(a,"t.keep")[key]=value
        checkOrder(a)
        invalid+=1
    for key in ("t.keep","t.order"):
        a=deepcopy(base["T1"])
        a["rows"]["other"]=deepcopy((cases["T.keep"] if key=="t.keep" else base["T1"])["rows"][key])
        checkOrder(a)
        invalid+=1
    for ms,expected in ((730000,"observed"),(730001,"noOrder"),(731001,"noOrder")):
        a=deepcopy(base["T1"])
        a["rows"]["t.order"]["at"]=[ms,1]
        assert choice(a)==expected
    for cell in ([2,2],[6,3]):
        a=deepcopy(base["T1"])
        data(a,"t.order")["cell"]=cell
        assert choice(a)=="noOrder"   # 有可读原令，未命中任何可行方法窗
    assert choice(base["T1"])=="observed" and choice(cases["T.noOrder"])=="noOrder"

    def review(a):
        return issue(a,"siteReview",dict(confirmed=True,revealAllowed=True,contentAllowed=True))
    # 隐藏前史、未来、不同轨道、不同席位和零时差不能撤掉合法前缀。
    ignored = 0
    for key,interval in (("t.old",[719999,720001]),("t.leave",[755999,756001]),
                         ("t.order",[725000,725000]),("t.crew",[724000,724000])):
        a=deepcopy(cases["T.past"])
        a["error"][key]=interval
        b=review(a)
        assert not scopedErrors(a) and not scopedErrors(b)
        assert view(a)==actual["T1"] and view(b)==view(review(base["T1"])) and choice(a)=="observed"
        ignored+=1
    for track,seat in (("world","red"),("order","blue")):
        a=deepcopy(base["T1"])
        a["rows"]["outside"]=dict(at=[724000,1],track=track,audience=[seat],data={})
        a["error"]["outside"]=[723999,724001]
        assert view(a)==actual["T1"] and not scopedErrors(review(a)) and choice(a)=="observed"
        ignored+=1
    # 同一行先在冻结点外，再在揭晓域内。误差判定随域重做。
    for interval in ([724999,725001],[725001,724999],[725000,740001]):
        a=deepcopy(base["T1"])
        a["error"]["t.order"]=interval
        b=review(a)
        assert view(a)==actual["T1"] and not scopedErrors(a) and set(scopedErrors(b))=={"t.order"}
        assert len(view(b))==(5 if interval==[724999,725001] else 4)
        assert choice(a)=="undetermined"
        a["error"].clear()
        assert choice(a)=="observed"
    for key in siteFields:
        a=deepcopy(base["T1"])
        a["error"][key]=[723999,724001]
        assert view(a)==[] and grid(a) is None and choice(a)=="undetermined"
        a["error"].clear()
        assert view(a)==actual["T1"] and grid(a)[3]==48
    q=deepcopy(base["T2"])
    q["error"]["t.check"]=[759999,760001]
    assert [r[1] for r in view(q)]==["t.leave"] and checkSlack(q) is None
    q["error"].clear()
    assert checkSlack(q)==2000
    for row in ("ready","receipt","route"):
        a=deepcopy(base["F"])
        a["error"][row]=[1511999,1512001]
        assert view(a)==[] and reliefMetrics(issue(a,"derive",deriveOK)) is None
        a["error"].clear()
        assert reliefMetrics(issue(a,"derive",deriveOK))==[42000,1518000,6000]
    print("R1/R2 gridReject",damaged,"orderUnknown",invalid,"irrelevant",ignored,
          "restored",len(view(base["T1"])),grid(base["T1"])[3],checkSlack(q),reliefMetrics(issue(a,"derive",deriveOK))[2])
preflightRegression()
def strengthCheck():
    short,healthy,blocked = 0,0,0
    scenarios = {**{k:cases[k] for k in ("T.wait","T.exact","T.noPlan")}, "T1":base["T1"]}
    for label,original in scenarios.items():
        for required in (False,True):
            a = deepcopy(original)
            data(a,"t.signal")["required"] = required
            baseline = (classifyLock(a),choice(a))
            for k,prop,low,edge in (("t.stock","stock",79,80),("t.stock","cost",81,80),
                                    ("t.stock","locked",41,40),("t.crew","count",0,1)):
                row = data(a,k)
                saved = row[prop]
                for val in (low,edge,2 if prop=="count" else 0,None,False,-1,"0","missing"):
                    if val=="missing": del row[prop]
                    else: row[prop]=val
                    if val=="missing" or type(val) is not int or val<0 or (prop=="count" and val>1):
                        expect=(["unknown",None],"undetermined")
                        blocked+=1
                    elif val==low or (val==0 and prop in ("stock","count")):
                        expect=(["none",0],"notApplicable") if required else (["unknown",0],"undetermined")
                        assert grid(a)[3]==0
                        short+=1
                    else:
                        expect=baseline
                        healthy+=1
                    assert (classifyLock(a),choice(a))==expect,(label,prop,val,expect)
                    row[prop]=saved
                    assert (classifyLock(a),choice(a))==baseline
    assert classifyLock(base["T1"])==["open",48] and choice(base["T1"])=="observed"
    # 同一处变更可用于独立算术，但不得继承已签发的同版图和后验。
    terrain = (("blocked",[]),("jobs",[]),("prepare_ms",0),("build_ms",0),("step_ms",0))
    for k,val in terrain:
        a=deepcopy(base["T1"])
        data(a,"t.grid")[k]=val
        calc = {"input":a["input"],"rows":{key:{"data":v} for _,key,v in view(a)}}
        assert gridFromProjection(calc) is not None
        assert grid(a) is None and classifyLock(a)==["unknown",None] and choice(a)=="undetermined"
        data(a,"t.grid")[k]=deepcopy(data(base["T1"],"t.grid")[k])
        assert grid(a)[3]==48 and choice(a)=="observed"
    for key,val in (("seat","blue"),("identity","乙"),("from",[723000,1]),("through",[725000,1]),
                    ("question","site@2"),("grant",2),("terms",{"scope":"other","start_ms":724000})):
        a=deepcopy(base["T1"])
        a["input"][key]=val
        bind(a,True)
        assert grid(a) is None and classifyLock(a)==["denied",None] and choice(a) is None
    print("R1 supply",short,healthy,blocked,"restored",short+healthy+blocked,"map",len(terrain),"binding",7)
strengthCheck()
print("rejected",len(refused),"extra",len(extra),"controls",len(controls),"clip",[r[0] for r in view(clip)])
print("inputs",len(base),"variants",len(cases),"pairs",len(s["sameBefore"]),"sites",len(end),"onTime",n,"firstExtra",bad[1][1])
```

## 5　作者自查记录

执行入口如下。只取本页第一段 Python，需保持断言开启。

```sh
python3 -B - <<'PY'
from pathlib import Path
p = Path("specs/012-ar-decision-review/proof/preflight.md")
code = p.read_text().split('```python\n',1)[1].split('\n```',1)[0]
exec(compile(code,str(p),"exec"))
PY
```

首轮独审退回后，作者在原稿（fixtures 摘要前缀 63853b446536，preflight 前缀 00842f538931）复现了错误。T1 请求越过冻结点读到 t.order，F 读到 confirm，改为乙仍读到三行。YC 组号 5 和 2.4 分别读到 4 条和 2 条。sClip 删 through 后出现 KeyError。原稿未分开保存授权与请求，也未完整核对同刻序号。现按独立绑定、现实和游戏时界、可见组及片内编号逐项复测。上述未授权请求均无返回行，合法裁片读到受理、实启、进度。

本版作者运行得到 `rejected 33 extra 6 controls 6 clip [[2100, 1], [2100, 2], [2400, 1]]` 和 `inputs 6 variants 35 pairs 14 sites 54 onTime 48 firstExtra c4196`。两个 008 文件均按摘要校对。对照先验扰动确实生效，再查基准时刻的许可行、SG 的可见事件提示和指定末见值。未见这些字段随 14 组隐藏变化改变。可见变更对照撤回了跨界收报、左界前见与逾期格。故意加入 YC 未读项时第一个越界引用为 c4196。

独立评审应另按本页第 2、3 节从原表复算。此处只核静态输入、指定字段与公式，未跑真实鉴权、持久化、传输字节、浏览器操作、时延盲判、实局、模型或学习实验，不能据此签收全通道公平性。

### 框架首轮退回后的复验

复查对象为前置脚本 SHA-256 前缀 `2b7b5c5828af`，输入契约 `3f6e3bc6a119` 保持原版。原件上复现两处首差，修订后按第 4 节末尾的 preflightRegression 在新副本上逐项扰动。

|单项扰动|原稿首差|修订后实际结果|
|---|---|---|
|从 T1 的 t.order.data 删除 cell|choice 因查不到期限而回落到 noOrder，D 独算未定|undetermined，补回 [3,3] 恢复 observed。下令改为 730000 恰好及时，730001 对该格为迟令|
|给 T.past 的 t.old 加 [719999,720001]，其余不变|724000/1 题面从 4 行变 0 行，讲评也从 observed 变未定|仍为 4 行。题面、讲评投影与原例相同，choice 仍为 observed|
|给 724000/1 四行中任意一行加 ±1 毫秒，另测 F 三行与 T2 核查任务|正向检验越界确会撤去对应证据|T1、F 撤整组。T2 只留五人离开，不能报余量。恢复后 T1 有 4 行、48 格按期，T2 余 2000 毫秒，F 另授推导后余 6000 毫秒|

作者运行输出 `R1/R2 gridReject 73 orderUnknown 36 irrelevant 6 restored 4 48 2000 6000`。前三项分别是 73 个缺损或错类格图输入拒绝、36 个命令歧义判未定、6 个异域或零宽误差对照保持一致。另对同一输入依次联跑 [A](../reviews/self-A.md)、[B](../reviews/self-B.md)、[C](../reviews/self-C.md)、[D](../reviews/self-D.md) 的自查与[评价](../evaluation.md)独立算式，原格图、14 对变体和 33 个拒绝均复算通过。本页只留作者复验结果，全审与框架签收另查。

**追加退回与恢复。** 在中间稿 `f1a26a14b3be` 复现了空窗误判。T.empty 删除 scope 或换成其他任务仍报 empty。complete 为字符串 “false” 或数字 1 也报 empty。删 complete 或 T.wait 的 kind 会抛出 KeyError。现仅当 t.signal 属于本题已核轨和组、kind 为 verifiedNoTask、scope 为 front-site、complete 为布尔真，方可据此确认空窗。缺任一条件均记 unknown，后验记 undetermined，恢复原字段后重算。T2 的离开与核查条件也逐项删除再恢复。

承诺条件与下令查询另行核验。classifyLock 的第二项是按实际释放时刻起算的按期格数，不能直接当成此刻可承诺的格数。T.wait、T.exact 只改成非必建，仍禁预排、提前承诺且没有其他有证替代，分别保留 36、4 个解锁后按期格，当前题况均为 unknown，后验未定。任一项提前决定生效后已有选择。unlockQueue、exactQueue 均为 open。本卷只给原可选建造题的即时建造命令覆盖，不能核实预排或提前承诺，故后验仍为 undetermined。不能因题目必建直接判为没有选择。恢复必建、禁预排和禁提前承诺后，T.wait、T.exact 回到 wait，T.noPlan 仍为 none。

本页追加运行输出 `withdrawRestore 34 lockModes 24`。34 组覆盖空窗、必建字段与第二题依据的撤判和恢复，24 组为三个释放时刻分别组合是否必建、能否预排、能否提前承诺。与 A～D 的自查联跑，原契约和预期向量未改。

### 第四轮全审 · 已知短缺和同版地形

**原稿首差。** 在本页 `2c05b1db43f7` 上，分别将 T.wait、T.exact、T.noPlan 的库存改成 79，或将可用人数改成 0。六次都在 classifyLock 首先得到 unknown，choice 随后为 undetermined。C 与 D 均判该必建任务无解，D 的后验为 notApplicable。原稿在解析阶段就把已知短缺视为缺数，因而错过了按任务判断的步骤。仅把原图阻挡清空、作业点清空、准备时长归零、建造时长归零、单步时长归零，原稿还分别按 53、51、54、54、54 格认定原题仍可选择，沿用了原局后验。

**判据与恢复。** 先核原题及授权，再逐项验证类型和取值范围。人数与库存的零值可以是实测。缺字段、空值、负数、布尔假、文本数字或超出单工人题设的读数均不能证明可用量。有效输入分别比较人数与需求、库存扣预留与成本。格图纯算式保留地形距离与假设完成时刻，只有通过人员、材料及时间约束的格才计入第四个返回值。该值为 0 时，禁止替代的必建任务无解，后验不适用。可选任务仍需查明其他做法，题况未知，后验未定。输入本身缺证时返回 None，不报告可行格数。

80 单位减预留 20 恰好够支付 60，79 则差 1。恢复库存或归还工人后仍须看能否按期释放。T.wait、T.exact 各恢复为等待，释放后分别有 36、4 格可按时完成。T.noPlan 仍晚 1 毫秒。原题的 `grid` 核登记过的题版、授权范围和 grid-1 全部地形字段。未重签的改图不能给原题或后验背书，原格图恢复后仍有 48 格。独立的 `gridFromProjection` 保留假设试算能力。

**本轮实测。** 第 4 节的 strengthCheck 只依赖本页和原输入，输出 `R1 supply 40 48 168 restored 256 map 5 binding 7`。依次为 40 次已证短缺、48 次满足人员材料条件、168 次读数无效或缺失。每次恢复后复核题况和后验，另测五个改图及七个入口错配。再从独立命名空间联跑 A、B、C、D 作者自查和评价算式，在 T1、T.delay、T.wait、T.exact、T.noPlan 各切换必建与可选，针对人数、库存、成本、预留各取八值，针对阻挡、作业点和三项耗时各取四值，共 520 组。比对三方题况、A 与 D 的按期格数及后验首栏，差异为 0。未改原样例及契约。该项只验证题设内口径，不能作为实局判定证据。
