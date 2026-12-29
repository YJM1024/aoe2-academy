# 16A 作者自查 · 012 r3 · T004、T005

## 制作前锁定的反例

仅作者记录。依据 [V2.1 §3～5](../../../docs/delivery/v2.1.md)、[教学例 §1～4](../../../docs/product/DECISION-LAB.md)、[共同条件](../contracts/README.md)及 008 [F01～F17](../../008-browser-replay/contracts/cases.json)、[SG-02](../../008-browser-replay/contracts/world.json)。不给后验标签参与出题。表中是预期，实际核算另记。

|验号|干预|最早可判的差异，出现相反结果即拒|
|---|---|---|
|A01|FG 收报观测改为更早，收报组不变。再加 F12 误差|前者只改消息年龄，U 的可知点仍是 1512000/1。原版推导另授余 6000 ms。后者撤收报及依赖余量|
|A02|FG 换等待或删破口，不改同席题内记录|盲题输入不变。核卷仅撤受影响的后验主张。删破口后行程与相对计划迟到仍为 42000、22000 ms|
|A03|SG U 从 2100/3 退到组 2，后见取消|退回仅受理，90 木、等待。原版实启到取消 550 ms，不能从退款推出从未启动。4000～5000 半开缺窗内禁止续轨，5000 不接旧代|
|A04|首问未来改无令、迟一秒、换结果，另只改题设起始|仅未来改动不改出题与格图。八步格按 724000 起算恰好，若题设明确改 725000 则逾 1000 ms。删除通行证据不得仍报必达|
|A05|同一第二问把换线从 0 改为 3000 ms，或只换隐藏地点|前者从余 2000 转到逾 1000 ms，后者红方答前不变。看到一处不能排除另一处|
|A06|有机会未下令、明示保留、只能等待、无解、缺证、空窗逐一互换|先核可见触发和可行动集，再独立核动作覆盖。缺覆盖不判未下令。仅取消或无指令不能反推机会、意图|
|A07|逐一改六类中一项主要条件，保持一个无关项变化作对照|能撤对应结论，独立特征照留。每类有五种评估分组，空窗另验。分组归属可回查|
|A08|乙 4944 左界截至 259337，施工仅读同刻第一条|撤失视触发和末见。施工不透后序，移除相隔 819 ms 不能证建成或移除原因|
|A09|旧代授权或旧版结论随迟到响应回来，或两根共用一人|旧结果不落到新域。共用资源查占用区间，互斥可分支，不能合账。不同人的资源不能合池|

## 补充核算方法

在项目根先执行 [T003 前置检查](../proof/preflight.md) 第 4 节的 Python 块，再在同一 Python 进程执行下块。前者读三类样例和历史摘录。下块用领域公式算六行小题，再与作者预设答案逐项比对。只核所列判据，不是生产发现器。

```python
import csv, math
root = Path("specs/012-ar-decision-review")
d = json.loads((root/"contracts/decisions.json").read_text())
doc = (root/"decisions.md").read_text()
trace = list(csv.DictReader((root/"trace.csv").open()))
assert len(set(r["条目"] for r in trace))==len(trace)==28
linked = [r for r in trace if "T004" in r["任务"].split("|")]
linked_ids = {r["条目"] for r in linked}
for artifact in ("decisions.md","contracts/decisions.json"):
    assert linked_ids == {r["条目"] for r in trace if artifact in r["设计交付"].split("|")}
assert all("reviews/self-A.md" in r["结论入口"].split("|") for r in linked)
a_scope = {r["条目"] for r in trace if "16A" in r["专题"].split("|")}
a_targets = next(r for r in trace if r["条目"]=="16A")["验收"].split("|")
assert a_scope == set(a_targets) and linked_ids <= a_scope
assert a_scope-linked_ids == {"F38","F41","A4"}
assert all("T003" in r["任务"].split("|") for r in trace if r["条目"] in a_scope-linked_ids)
print("trace",len(trace),"16A",len(a_scope),"T004",len(linked_ids))
ids = {issue["id"] for issue in d["issues"]}
assert len(ids)==12 and all(k in doc for k in ids)
assert all(sum(k.startswith(c+".") for k in ids)==2 for c in d["families"])
for item in d["shared"]:
    key = item["input"]
    assert item["issue"] in ids
    if key in actual and key != "S":
        assert {r[1] for r in actual[key]}==set(item["read"])
    src = base[key]["rows"]
    for rid in item["read"] + item["review"]:
        if rid=="signals[0]":
            assert base[key]["source"]["signals"][0]["at_ms"]==item["cut"][0]
            continue
        assert (src[rid]["at"]<=item["cut"]) == (rid in item["read"])
# 退回后按独立的边界谓词核对试验台的结果。
def pos(v):
    return type(v)==list and len(v)==2 and all(type(n)==int and 0<=n<2**53 for n in v)
def contains(t,v):
    if not pos(v) or not pos(t.get("from")) or v<t["from"]:
        return False
    if ("before" in t)==("through" in t):
        return False
    if "before" in t:
        return pos(t["before"]) and v<t["before"]
    return pos(t["through"]) and v<=t["through"]
ctx = d["records"]["context"]
assert ctx["from"]=="Pos" and ctx["through"]==ctx["before"]=="Pos?"
assert {tuple(rule["required"]) for rule in d["bounds"]["oneOf"]}=={("from","through"),("from","before")}
assert all(set(rule["required"]+rule["forbidden"])=={"from","through","before"} for rule in d["bounds"]["oneOf"])
assert d["records"]["read"]["at"]=="Pos"
for check in pack["requestChecks"].values():
    altered = deepcopy(base[check["base"]])
    for k in check.get("drop",[]): altered["input"].pop(k)
    altered["input"].update(check["set"])
    assert view(altered) is None,check
clip = d["bounds"]["clip"]
grant = pack["additionalGrants"]["sClip"]
assert grant["from"]==clip["from"] and grant["before"]==clip["before"]
assert not contains({**clip,"through":clip["before"]},[2100,2])
assert not contains({"from":[2100,2]},[2100,2])
assert all(not pos(v) for v in ([2100,True],[2100,1.5],[2100,2**53],[-1,1],["2100",1]))
assert contains(f["input"],[1512000,1]) and not contains(f["input"],[1512000,2])
assert issue(sg,"sClip",{}) is None
cut = issue(sg,"sClip",{"independentClipGrant":True})
assert "through" not in cut["input"]
pairs = clip["sourceToLocal"]
for src,loc in pairs:
    assert contains(clip,src) and contains(clip["local"],loc)
    cut["input"]["at"]=src
    assert view(cut)[-1][0]==loc
assert [r[1] for r in view(cut)]==["queue-accept","queue-start","queue-progress"]
for src in clip["rejectSource"]:
    cut["input"]["at"]=src
    assert view(cut) is None
for loc in clip["rejectLocal"]:
    assert not contains(clip["local"],loc) or loc not in [pair[1] for pair in pairs]
assert [v for v in pairs if v[0]==[2100,2]][0][1]==[2100,1]
assert [v for v in pairs if v[1]==[2100,2]][0][0]==[2100,3]
for name,m in (("unlockQueue",36),("exactQueue",4)):
    rule = pack["controls"][name]
    original = cases[rule["fromVariant"]]
    alt = patch(rule)
    hard = data(original,"t.signal")
    assert hard["required"] and all(hard[k] is v for k,v in d["lockedTask"]["blockedNow"].items())
    assert data(original,"t.crew")["free_ms"]>anchor(original,"t.signal")
    assert classifyLock(original)==["wait",m] and classifyLock(alt)==["open",m]
    assert data(alt,"t.signal")["allowQueue"] and data(alt,"t.signal")["allowCommit"]
    assert data(alt,"t.signal")["allowSubstitute"] is False
    field,steps,finish,count = grid(original)
    assert grid(alt)[2]==finish and count==m
    areas = {frozenset((u,v) for u,v in field if abs(x-u)+abs(y-v)<=2)
             for (x,y),k in finish.items() if k<=hard["due_ms"] and steps[x,y]==1}
    assert len(areas)==4
assert data(base["T2"],"t.leave")["people"]==5
assert [r[1] for r in actual["T2"]]==["t.leave","t.check"]
print("rejected",len(pack["requestChecks"]),"clip",len(pairs),"queue",36,4)
assert f["input"]["grant"]==7 and f["input"]["epoch"]==1
assert observed["F.old"] is None and observed["F.expire"] is None
assert observed["F.revision"] is None
first = anchor(f,"receipt")
assert first-(data(f,"receipt")["observed_ms"]-1000)==3000
assert first==1512000 and observed["F.uncertain"]==[]
without = deepcopy(f)
del without["rows"]["breach"]
assert anchor(without,"arrive")-anchor(without,"start")==42000
assert anchor(without,"arrive")-without["input"]["terms"]["due_ms"]==22000
assert anchor(sg,"queue-cancel")-anchor(sg,"queue-start")==550
assert observed["Y.left"]==[] and observed["Y.partial"][-1][1]=="n3187281"
assert 929995-920995==9000 and 930997-929995==1002
assert [90/divisor<2 for divisor in (30,50)]==[False,True]

def active(issue,x):
    if issue=="O.queue":
        return x["slotFree"] and x["popFree"]>=x["popNeed"], x["production_ms"]
    if issue=="B.site":
        return x["ground"], x["walkSteps"]*x["msPerStep"]+x["build_ms"]
    if issue=="R.post":
        return x["stockAtSource"]>=x["batch"], x["travel_ms"]+x["collect_ms"]+x["deposit_ms"]
    if issue=="T.switch":
        return x["permitted"], max(x["tech_ms"],x["workshop_ms"])+x["train_ms"]
    if issue=="I.probe":
        return x["distinctAnswers"]>=2, x["check_ms"]+x["order_ms"]+x["switch_ms"]
    if issue=="C.relief":
        return x["guaranteed"], math.ceil(x["length_u"]*1000/x["speed_u_s"])+x["prep_ms"]
    raise ValueError(issue)

def classify(issue,x,due,ready,keep,need,action,full):
    if not need:
        return ["empty","notApplicable"]
    try:
        legal,cost = active(issue,x)
    except KeyError:
        return ["unknown","notApplicable"]
    reachable = legal and ready+cost<=due
    if not reachable:
        return ["sole" if keep else "none","notApplicable"]
    if ready>0 and not keep:
        return ["wait","notApplicable"]
    if not keep:
        return ["sole","notApplicable"]
    answer = {"issue":"observed","recordedKeep":"explicitHold"}.get(action)
    return ["open",answer or ("noOrder" if full else "undetermined")]

panel = d["panel"]
checked = 0
for issue,x,due,duration,last,only,missing in panel["rows"]:
    ok,cost = active(issue,x)
    assert ok and (cost,due-cost)==(duration,last)
    for variant in panel["variants"]:
        v = variant["id"]
        cur = x.copy()
        if v=="one": cur.update(only)
        if v=="missing": del cur[missing]
        ready = {"locked":1000,"impossible":due-cost+1}.get(v,0)
        choiceRow = {"yes":"issue","keep":"recordedKeep"}.get(v)
        out = classify(issue,cur,due,ready,v not in ("locked","impossible"),
                       v!="blank",choiceRow,v!="gap")
        assert out == variant["expect"], (issue,v,out)
        checked += 1
    print(issue,cost,due-cost)
print("T004",[r["条目"] for r in linked],"checks",checked,"shared",len(d["shared"]))
```

## 运行结果与边界

本版作者自查完成。项目根用 python3 -B 顺序运行两段，退出值 0。复验命令如下。

```sh
python3 -B - <<'PY'
from pathlib import Path
for path in ('proof/preflight.md','reviews/self-A.md'):
    src=(Path('specs/012-ar-decision-review')/path).read_text().split(chr(96)*3+'python\n',1)[1].split('\n'+chr(96)*3,1)[0]
    exec(compile(src,path,'exec'))
PY
```

|验号|实值与首差|处置、恢复和边界|
|---|---|---|
|A01、A02|收报点 1512000/1，原年龄 2000，提前观察 1000 后年龄 3000 ms。F12 越界同组交付 0 行。删破口保留 42000、22000 ms。F.wait 与 F 的答前原行相同|原行核算符合预期。时限、推导权限另查，收报不全撤依赖。尚未测真实传输|
|A03|失视前末见 1000/1。2100 组 2 与组 3 均为 90 木、0%，状态分别为 waiting 和 active。实启 550 ms。4000 与 4999 缺状态，5000 另为 7#2|首个可判差在队列状态，不能用木量或进度区别。只核合成状态重建|
|A04、A05|54 个可选址格，按时 48，等时 6，显式推迟后按时 42。必建工人 731000 释放尚有 4 格，731001 则 0 格、最近逾 1 ms。删掩码得未知。第二问余量按 0、2000、3000 切换分别为 2000、0、−1000 ms|由题设重算而非读取后令。第二问仅时间结论。真实可建、视野和新增资源未验|
|A06|T.noOrder、T.gap、T.keep 分别为 noOrder、undetermined、explicitHold。T.empty 信号改成确认无任务。T.wait 锁至 726000。T.noPlan 超限。14 对同前缀变体在前置脚本所比字段无差|仅验证受限数据子集。声画、缓存、读屏、时间侧信号等全通道尚未测|
|A07|六行的耗时与最晚起点依次为 4000/2000、8000/2000、6000/3000、9000/3000、14000/2000、42000/6000 ms。六类五情形 30 项，附加四列 24 项，合计 54 项符合表中预期|每行更改专属条件后只剩维持。更改后验记录不改变 open。十二问各有专业判据，每类选择一问做数字小题。其余六问仅审设计。没有实局覆盖率或独立盲标结论|
|A08|Y.left 无可读前见。故意以 YC 整刻替代第 1 条，首差第 2 项 c4196。重新按组投影只余 c4195。逐组进退 0、1、2、3、4、3、1 均合预期。施工至移除 819 ms|对照 [甲局摘要](../../../docs/architecture/des-05.md#sources) 另核 2737 完工至双命中 9000、到下一次读数再 1002 ms。甲、乙仅纸面，未查真实数据库或坐标|
|A09|F.old、F.expire、F.revision 均无交付。互斥各余 20，并用缺 40，改一项为 20 后余 0。三线 100/4/2 与 120/6/1 相比仍缺一个观察单位|旧代与过期只核输入判定，未验宿主清场。人、观察单位和资源不可互抵。同队异库存与真实多方承诺由后批另验|

**交叉核对产生的修订**　草稿将 epoch 写作“本次可用代次”，无法区分授权和请求。以 F 为首例，授权代次应为 7，请求代次为 1。按 [008 引擎](../../008-browser-replay/engine.md) 和 [T003](../proof/preflight.md) 改正正文与契约，并加断言复核 7 和 1。首次检查使用 T002 旧表（SHA-256 前缀 0aece3a97896），28 个唯一条目中 T004 当时仅关联 F37、F40、A1、A3、SUP-05 和 16A。该计数仅保留作修订前记录。初稿未单列甲局与旧空查询依赖，已补两项历史接口。90÷30＝3，90÷50＝1.8，查小于 2 的命中从无到有。只验算式，依赖闭包、真实用量及账款仍待后续核验。T003 六入口、35 个变体、14 对同前缀及本契约 7 处证据引用复核无新增首差。

### T002 关系修订后复验

对照[新表](../trace.csv)（SHA-256 前缀 0397022b3644）重跑上述两段，退出值 0。28 个唯一条目中，T004 的任务列、decisions.md 和 contracts/decisions.json 两个交付路径分别反查，三者得到相同的 **14 行**。逐行均指回本自查。依表序为 F37、F40、F42、F44、F45、F46、A1、A3、A6、B1、B2、B4、SUP-05、16A。按新旧关联集比较，首个新增项为 F42，新增共 8 项，原 6 项均保留。

16A 专题列和专题行的验收条目双向核对均为 17 行，含专题自身。与 T004 的差集 F38、F41、A4 由 T003 提供样例，不能再计入 T004。新表只改变追溯关系的覆盖说明。本次仅换追溯表时，16A 正文与领域契约的摘要分别为 38b4b6283c65、3a8aa01bffe9，后续时界修订另记。复跑仍为 6 个入口、35 个变体、14 对同前缀、54 个可选址格、48 个按时格，故意放开整刻时首差仍为 c4196。六类小题 54 项与 7 处源引用均符合预期。

|新增关联|16A 本次可核证据|后批另验|
|---|---|---|
|F42|原行、特征、反证与空查询重算例|真实讲解、调用、复用及账款|
|F44、A6、B1|格图的可建范围、按时格数、作用区及条件变化|交互、拖动、撤销、完整候选和各项生产约束|
|F45、B4|四点教学表的权重与负荷例|完整评价及双点反转，实局效果|
|F46、B2|独立和并行的预算算例、人员占用边界|多根分支、汇合、撤回及同版回程|

### 独审退回后的 T004 复验

首次退回所涉契约为 012-r3/16A/1，正文和 JSON 的摘要前缀分别为 38b4b6283c65、3a8aa01bffe9。以下核对 012-r3/16A/2。沿用原问题、题面、样例分域及交付边界。

|首差及影响|修正与输入|复验实值和未验边界|
|---|---|---|
|records.context 只收必填 through。sClip 只有 before，旧表不能表达排尾|上界改成含尾和排尾二选一，源窗从 2100/2 到 2650/0 前。另验两界同时给出、同时缺失、组错误、伪造身份、越权游标|源 2100/1、2100/4、2650/0、2650/1 均拒绝。源 2100/2、2100/3、2400/1 映射片内 2100/1、2100/2、2400/1。2649/0 尚见三条，无旧末见和退款。试验台检查 33 项拒绝与 6 份另授输入，未测真实授权|
|T.wait 和 T.exact 仅有人员释放时刻就判只能等，未排除提前选址|核 required、唯一工人、不可替代、禁止预排和禁止提前承诺，再单改两项提前许可|解锁时刻 726000 和 731000 对应 36 格和 4 格。原条件均 wait，准许提前决定均 open。四个一步格的作用集合有四种，实际开动和完工时刻不变。原游戏能否预排另验|
|I.probe 将五人离开主金误写成观察到作业中止|只读 t.leave 和 t.check，主张限人数、地点、可见动作和获准任务|756000/1 仅见五人离开。760000/1 才能提核查问题。未证明停工、转采、因果或全部人手可用|
|后验无令要排除覆盖不足、窗外迟令和控制方冲突|按受查方法的截止、任务、控制方、对象和穷尽覆盖认定|shortCoverage、lateOrder、wrongOwner 依次为 undetermined、noOrder、undetermined。连同两项提前选择及一项片内空记忆，共 6 项补充对照|

**本次复验版本**　SHA-256 前缀为追溯表 0397022b3644、样例 3f6e3bc6a119、前置检查 2b7b5c5828af、正文 6f3ff9eefa11、决策契约 992c1aece177。按该版再次顺序执行前置检查和自查，退出值 0。上表新增对照与先前 35 个变体、14 对同前缀、54 项小题均符合预期。追溯仍为 28 行，专题 17 行，T004 双向一致 14 行。拒绝数只统计 requestChecks，未将额外时界负控重复计入。

本检查限设计材料与作者复算，不替代主审、独审或后续实现验收。验收方仍须从不含答案的获准输入另算，真实引擎、账户权限、专业归因、用户学习和实战效果均未验证。
