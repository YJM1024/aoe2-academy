# 16C 作者自查 · 012 r3 · T007、T008

## 先固定拒收例

以 [16A](../decisions.md) 和 [公共输入](../contracts/fixtures.json) 为基准。下列是制作前约定，后附复算。作者设计的模拟双标仅测试计算，不作独立参考或真实质量证明。

|编号|输入干预|应有差异或不变量|
|---|---|---|
|C01|去掉 T1 后续命令、改首令时刻、改位置或隐藏前史，改 T2 后效、F 结局、S 或乙隐藏位置|14 对获准前缀与 C 答前投影分别相同。若无令版停点消失，即使题干相同也拒收。只改正式题设起始必须使 48 格变 42 格|
|C02|T1 删除地形掩码、证实无任务、必建锁定至 726000、731000、731001，允许提前承诺|依次缺证、空窗、等待、等待、无解。前两种锁定改许承诺时分别有 36、4 个准时格。不得提前开工。格距与作用半径不可互代|
|C03|T1 同一后验空表分别给全窗证明、截止刻只盖一组、缺段，另改控制人、明示保留、迟令|无令、未定、未定、未定、明示保留、窗内无令另记迟令。揭晓补格仍计候选漏失。禁止从无令推失误|
|C04|T2 只见五人离开。再加核查任务并改切线耗时。F 误差跨界|仅离开不触发核查题。时间余量 +2000、0、−1000 ms，均不报可执行机会。F 外路余量仅另授可算，越界撤回|
|C05|乙 4944 左界移到 259337。S 从 1500/1 读，另看缺段和换代。乙工地只见首条，后加取消移除|前见消失时题与标记同时撤回。缺段不能算空窗，7#2 不续 7#1。施工任何后验都不触发此前建设题|
|C06|同信号重传、同刻不同问、相邻不重叠、断窗与重开。按整数毫秒测起点前至终点后，另测同刻前组|同文重放一次，同刻异问各算，决策时段不连通时不合成一段。闭末点可行，晚 1 ms 必漏。真实展示第二遍算重复|
|C07|独立小题六类各 8 份，分别改硬条件、删条件、改锁定、改触发或只改后验|48 份中可选 18，唯一、只能等待、缺证、无解、空窗各 6。另验 16A 的六类小题。双人分歧须有裁决，不能用系统答案裁决。无命令与命令轨缺段各 6|
|C08|对 18 个阳性注入弃答、迟报、错代各一，另在空窗和缺证各强报一。呈现时挡住迟报和缺证，再筛去一真、拖晚一真、重复一真|发现 19 条命中 15，呈现 17 条命中 13。漏报 3、5，误报 4、4。无令 6 例各命中 5、4。样本和阳性分母不得随系统输出改变|
|C09|同刻交叉配对让贪心少一条，另测异组、错版、位置不合、迟报、空分母和重复导入|最大命中 2，稳定破同分。错锚和无交集不能相配。空分母不可判，同源重导不增量|
|C10|替换已登记空查询、撤权、迟到响应或把后验交给盲端|空窗能变有题，旧结果清场且旧响应无效。无权不给任何记录，不能把拒绝记作空查询。局部重算与全量一致|

## 按同一输入复算

在项目根执行。先复用 T003 受限投影和 A 的 54 份逻辑题。每段在同一进程独立编译。此处的固定数字仅是算例断言。受限端只在投影后判题，不把双标标签作为发现程序的输入。错报计数使用故障副本，独立于真实运行。

```sh
python3 -B - <<'PY'
from pathlib import Path
for sourceName in ('proof/preflight.md','reviews/self-A.md','reviews/self-C.md'):
    block=(Path('specs/012-ar-decision-review')/sourceName).read_text().split(chr(96)*3+'python\n',1)[1].split('\n'+chr(96)*3,1)[0]
    exec(compile(block,sourceName,'exec'),dict(globals()) if sourceName.endswith('self-A.md') else globals())
PY
```

```python
from collections import Counter
from itertools import combinations
import csv
root=Path("specs/012-ar-decision-review")
trace=list(csv.DictReader((root/"trace.csv").open()))
getC=lambda n: json.loads((root/"contracts"/(n+".json")).read_text())
ca,cb,cc=getC("decisions"),getC("overlays"),getC("opportunities")
assert (cc["uses"]["A"],cc["uses"]["fixtures"])==(ca["edition"],pack["schema"])
assert cb["records"]["prompt"]==cc["records"]["offer"]
obligations={"16C","F39","F41","A4","B1"}
for field,name in [("任务","T007"),("专题","16C"),("设计交付","opportunities.md"),
                   ("设计交付","contracts/opportunities.json"),("结论入口","reviews/self-C.md")]:
    assert {r["条目"] for r in trace if name in r[field].split("|")}==obligations
assert set(next(r for r in trace if r["条目"]=="16C")["验收"].split("|"))==obligations
assert len(cc["rules"])==12 and {r["issue"] for r in cc["rules"]}=={r["id"] for r in ca["issues"]}
byC=lambda z: (z["input"],z["issue"],tuple(z["cut"]))
assert {byC(z):z["read"] for z in ca["shared"]}=={byC(z):z["signals"] for z in cc["handoff"]}
assert len(cc["handoff"])==7
# 供方先验权，按题裁剪。下游只收当前已准的题设和投影，未知数据不以基准值补齐。
needC={"site@1":{"t.signal":"brief","t.grid":"terrain","t.crew":"staff","t.stock":"ledger"},
       "check@1":{"t.leave":"sight","t.check":"brief"},
       "Exercise/Q1@1":{"receipt":"intel","ready":"brief","route":"brief"},
       "lost@1":{"y.seen":"sight","y.lost":"sight"}}
unreadyC=("unknown",None,None)
deniedC=("denied",None,None)
def natC(v): return type(v) is int and 0<=v<2**53
def actorC(v):
    return (type(v) is list and len(v)==2 and type(v[0]) is int and abs(v[0])<2**53
            and natC(v[1]) and v[1]>0)
fixedC={}
def projectC(a):
    if type(a) is not dict or a.get("issued"): return None,None
    ident=a.get("key")
    if type(ident) is not str or ident not in pack["inputs"]: return None,None
    scope=pack["inputs"][ident]
    if a.get("frozen") is not (ident in pack["requests"]["frozen"]): return None,None
    if not same(a.get("material"),pack["sources"][scope["source"]]["material"]): return None,None
    approved=view(a)
    if approved is None: return None,None
    ctx=a["input"]
    if ident in ("T1","T2"):
        if not all(same(ctx.get(k),v) for k,v in scope.items() if k!="terms"): return None,None
        declared=ctx.get("terms")
        if (type(declared) is not dict or not natC(declared.get("start_ms"))
            or not same(declared.get("scope"),scope["terms"]["scope"])): return None,None
    fields=("question","seat","observer","source","from","through","terms")
    t={k:deepcopy(ctx[k]) for k in fields if k in ctx}
    targets=needC.get(t.get("question"),{})
    # 先按真实许可判整组，不因后续字段投影而略过本域时刻不确定的额外记录。
    if scopedErrors(a): return t,[]
    if ident=="T1":
        # 空窗只需已核同轨同组的穷尽信号。未通过该入口时不可从其他行猜空窗。
        signal=exactInputs(a,("t.signal",))
        if signal is None: return t,[]
        if signal[0].get("kind")=="verifiedNoTask": targets={"t.signal":"brief"}
    visible=[]
    for at,k,d in approved:
        if k not in targets: continue
        if a["rows"][k].get("track")!=targets[k]: return t,[]
        if t["question"] in fixedC and type(d) is dict:
            fields=fixedC[t["question"]][1][k][1]
            if k=="t.signal" and d.get("kind")=="verifiedNoTask": fields=("kind","scope","complete")
            d={f:d[f] for f in fields if f in d}
        visible.append((deepcopy(at),k,deepcopy(d)))
    return t,visible
# 仅用已核过的公开题设冻结各自的固定规则及必填字段。实际值仍从每次新投影取得。
for entryC in ("T1","T2","YV","F"):
    tc,rc=projectC(base[entryC])
    fixedC[tc["question"]]=(tc,{k:(at,d) for at,k,d in rc})
def mathC(t,values):
    clock={"through":t["through"],"terms":{"start_ms":t["terms"]["start_ms"]}}
    x={"input":clock,"rows":{k:{"data":values[k]} for k in needC["site@1"]}}
    return gridFromProjection(x)
def previewC(t,rows):
    if rows is None or type(t) is not dict: return deniedC
    name=t.get("question")
    if type(name) is not str or name not in fixedC: return unreadyC
    original,expected=fixedC[name]
    if not all(same(t.get(k),v) for k,v in original.items() if k not in ("terms","from")): return deniedC
    if not validPoint(t.get("from")) or not original["from"]<=t["from"]<=t["through"]: return deniedC
    terms=t.get("terms")
    if type(terms) is not dict or not all(same(terms.get(k),v) for k,v in original["terms"].items() if k!="start_ms"):
        return unreadyC
    if "start_ms" in original["terms"] and not natC(terms.get("start_ms")): return unreadyC
    values={}
    if type(rows) is not list: return unreadyC
    for row in rows:
        if type(row) not in (tuple,list) or len(row)!=3: return unreadyC
        at,k,d=row
        if (type(k) is not str or k not in expected or k in values or not validPoint(at)
            or not t["from"]<=at<=t["through"] or not same(at,expected[k][0])):
            return unreadyC
        values[k]=d
    if name=="site@1" and same(values.get("t.signal"),{"kind":"verifiedNoTask","scope":"front-site","complete":True}):
        return "empty",None,0
    if set(values)!=set(needC[name]) or any(type(v) is not dict for v in values.values()): return unreadyC
    if name=="site@1":
        q,g,c,b=[values[k] for k in ("t.signal","t.grid","t.crew","t.stock")]
        if not same(g,expected["t.grid"][1]) or not same(c.get("cell"),[1,3]): return unreadyC
        if not all(same(q.get(k),expected["t.signal"][1][k]) for k in ("kind","task","owner","objective","allowSubstitute")):
            return unreadyC
        if not all(type(q.get(k)) is bool for k in ("required","allowQueue","allowCommit","allow_equal")): return unreadyC
        if not actorC(c.get("object")) or type(c.get("owner")) is not str or not c["owner"]: return unreadyC
        if not same(c["object"],[-7,1]) or c["owner"]!=q["owner"] or q["owner"]!=t["seat"]: return "unknown",None,0
        measures=[q.get("due_ms"),c.get("free_ms"),c.get("count"),c.get("required"),
                  b.get("stock"),b.get("locked"),b.get("cost")]
        if not all(map(natC,measures)) or c["required"]!=1 or c["count"]>1 or b.get("unit")!="教学单位":
            return unreadyC
        exhausted=("none" if q["required"] else "unknown"),None,0
        if c["count"]<c["required"] or b["stock"]-b["locked"]<b["cost"]: return exhausted
        result=mathC(t,values)
        if result is None: return unreadyC
        feasible=result[3]
        if not feasible: return exhausted
        if c["free_ms"]>t["through"][0] and not (q["allowQueue"] or q["allowCommit"]):
            return ("wait" if q["required"] else "unknown"),None,0
        if feasible+int(not q["required"])>=2: return "open","choice",feasible
        return "sole",None,feasible
    if name=="check@1":
        if not same(values["t.leave"],expected["t.leave"][1]): return unreadyC
        q=values["t.check"]
        if not all(same(q.get(k),expected["t.check"][1][k]) for k in ("kind","objective","candidate","other","observerAvailable","newBudget")):
            return unreadyC
        times=[q.get(k) for k in ("check_ms","issue_ms","switch_ms","due_ms")]
        if type(q.get("allow_equal")) is not bool or not all(map(natC,times)): return unreadyC
        finish=max(terms["start_ms"],t["through"][0])+sum(times[:3])
        if not natC(finish): return unreadyC
        return "unknown","timing",q["due_ms"]-int(not q["allow_equal"])-finish
    if name=="Exercise/Q1@1":
        # 路线保障缺项时仍可问已给定单题，但不给承诺或推导。
        if terms["start_ms"]!=t["through"][0]: return unreadyC
        for k,d in values.items():
            if not all(same(d.get(f),v) for f,v in expected[k][1].items() if f!="outer_guaranteed_to_due"):
                return unreadyC
        return "unknown","given",None
    if name=="lost@1" and all(same(d,expected[k][1]) for k,d in values.items()):
        return "unknown","evidence",None
    return unreadyC
def checkC(a):
    return previewC(*projectC(a))
for x in cc["handoff"]:
    u=deepcopy(base[x["input"]])
    if not u["frozen"]: u["input"]["at"]=x["cut"]
    assert checkC(u)[:2]==(x["status"],x.get("kind"))
    assert view(u)[-1][0]==x["cut"]
for name in pack["sealed"]["sameBefore"]:
    a,b=base[variants[name]["base"]],cases[name]
    assert same(view(a),view(b)) and same(projectC(a),projectC(b)) and checkC(a)==checkC(b)
assert len(pack["sealed"]["sameBefore"])==14
assert checkC(base["T1"])==("open","choice",48)
assert [checkC(cases[k])[0] for k in ("T.empty","T.unknown","T.wait","T.exact","T.noPlan")]==["empty","unknown","wait","wait","none"]
for key,count in (("unlockQueue",36),("exactQueue",4)):
    for flag in ("allowCommit","allowQueue"):
        q=deepcopy(controls[key])
        data(q,"t.signal")[flag]=False
        assert checkC(q)==("open","choice",count)
for labelC,laterC in (("T.wait",36),("T.exact",4)):
    assert checkC(cases[labelC])==("wait",None,0)
    pt,pr=projectC(cases[labelC])
    assert mathC(pt,{k:d for _,k,d in pr})[3]==laterC
    optC=deepcopy(cases[labelC])
    data(optC,"t.signal")["required"]=False
    assert checkC(optC)==("unknown",None,0)
    data(optC,"t.signal")["allowCommit"]=True
    assert checkC(optC)==("open","choice",laterC)
for fieldC,valueC in (("count",0),("owner","blue"),("object",[-7,2]),("count",True)):
    staffC=deepcopy(base["T1"])
    data(staffC,"t.crew")[fieldC]=valueC
    assert checkC(staffC)[1] is None and not checkC(staffC)[2]
assert checkC(cases["T.delay"])[2]==42
poorC=deepcopy(base["T1"])
data(poorC,"t.stock")["stock"]=79
assert checkC(poorC)[2]==0 and checkC(poorC)[1] is None
# 只在核卷副本中故意让后令决定是否暂停，同前缀测试必须失败。
leakC=lambda a: checkC(a)[1] if "t.order" in a["rows"] else None
assert leakC(base["T1"])!=leakC(cases["T.noOrder"])
assert checkC(base["T1"])==checkC(cases["T.noOrder"])
assert checkC(cases["Y.left"])==unreadyC and projectC(cases["Y.left"])[1]==[]
assert view(controls["missingSight"])==[] and world(base["S"],[4000,0]) is None
assert checkC(cases["F.uncertain"])[1] is None
assert all(checkC(cases[n])[0]=="denied" for n in ("F.old","F.expire","F.revision"))
assert [checkC(a)[2] for a in [base["T2"],cases["T.switchExact"],cases["T.switch"]]]==[2000,0,-1000]
tOnlyC,rOnlyC=projectC(base["T2"])
assert not previewC(tOnlyC,rOnlyC[:1])[1]
assert not any(checkC(cases[n])[1] for n in ("Y.partial","Y.full","Y.noCancel","Y.wrongLife"))
# R2 投影负控。操作供方测试副本，不重签请求。删任一必要行或字段，不能出题。
trialC=Counter()
for inputC in ("T1","T2","F","YV"):
    clean=base[inputC]
    public=projectC(clean)
    expectedC=checkC(clean)
    assert expectedC[1] and not any(k in public[0] for k in ("returnKey","identity","grant","epoch"))
    for atC,rowC,valC in public[1]:
        for keyC in [None,*valC]:
            if keyC=="outer_guaranteed_to_due": continue
            a=deepcopy(clean)
            if keyC is None: del a["rows"][rowC]
            else: del data(a,rowC)[keyC]
            assert checkC(a)[1] is None,(inputC,rowC,keyC)
            trialC["row" if keyC is None else "field"]+=1
        x=deepcopy(clean)
        x["error"][rowC]=[atC[0]-1,atC[0]+1]
        assert checkC(x)==unreadyC and view(x)!=view(clean),(inputC,rowC)
        del x["error"][rowC]
        assert same(projectC(x),public) and checkC(x)==expectedC
        trialC["crossRestore"]+=1
    for keyC in public[0]:
        partialC=deepcopy(public[0])
        partialC.pop(keyC)
        assert not previewC(partialC,public[1])[1]
        trialC["incomplete"]+=1
    for keyC in public[0]["terms"]:
        partialC=deepcopy(public[0])
        partialC["terms"].pop(keyC)
        assert not previewC(partialC,public[1])[1]
        trialC["incomplete"]+=1
    for keyC,valueC in (("identity","他人"),("observer","other"),("grant",False),("epoch",0)):
        x=deepcopy(clean)
        x["input"][keyC]=valueC
        assert checkC(x)==deniedC and projectC(x)==(None,None)
        trialC["denied"]+=1
for labelC in ("T.empty","T.wait"):
    for prop in data(cases[labelC],"t.signal"):
        a=deepcopy(cases[labelC])
        q=data(a,"t.signal")
        v=q.pop(prop)
        assert checkC(a)==unreadyC
        q[prop]=v
        assert checkC(a)==checkC(cases[labelC])
        trialC["withdrawSignal"]+=1
for labelC,n in (("T.wait",36),("T.exact",4),("T.noPlan",0)):
    for required in (True,False):
        for queue in (True,False):
            for commit in (True,False):
                a=deepcopy(cases[labelC])
                data(a,"t.signal").update(required=required,allowQueue=queue,allowCommit=commit)
                status,count=classifyLock(a)
                assert n==count and checkC(a)==(status,"choice" if status=="open" else None,n if queue or commit else 0)
                trialC["lockMode"]+=1
for valueC in ([-7,True],[-7,False],[-7.0,1],[-7,1.0],["-7",1],[-7,"1"],[-7,0],
               [-7,2**53],[True,1],[-7],[-7,1,2],None):
    x=deepcopy(base["T1"])
    data(x,"t.crew")["object"]=valueC
    assert checkC(x)==unreadyC
    trialC["badActor"]+=1
for rowC,fieldC in (("t.crew","count"),("t.crew","required"),("t.crew","free_ms"),("t.stock","stock"),
                    ("t.stock","locked"),("t.stock","cost"),("t.signal","due_ms"),("t.check","switch_ms"),
                    ("t.check","issue_ms"),("t.check","check_ms"),("t.check","due_ms")):
    for valueC in (True,False,1.0,"1",-1,None,2**53):
        x=deepcopy(base["T2" if rowC=="t.check" else "T1"])
        data(x,rowC)[fieldC]=valueC
        assert checkC(x)==unreadyC,(rowC,fieldC,valueC)
        trialC["badNumber"]+=1
for rowC,fieldC,valueC in (("t.crew","cell",[True,3]),("t.crew","owner",1),("t.stock","unit","木"),
                           ("t.signal","required","false"),("t.signal","allowSubstitute",0),
                           ("t.signal","allow_equal",1),("t.signal","allowQueue","false"),
                           ("t.signal","allowCommit",1),("t.check","allow_equal",1),("t.leave","kind","other")):
    x=deepcopy(base["T2" if rowC in ("t.check","t.leave") else "T1"])
    data(x,rowC)[fieldC]=valueC
    assert checkC(x)==unreadyC
    trialC["badType"]+=1
for inputC,rowC,correctC in (("T1","t.signal",("open","choice",42)),("T.switchExact","t.check",("unknown","timing",-1))):
    x=deepcopy(cases.get(inputC,base.get(inputC)))
    data(x,rowC)["allow_equal"]=False
    assert checkC(x)==correctC
assert checkC(cases["F.route"])==("unknown","given",None)
# 使用合法安全整数但结束时刻超界，纯算返回 None，判题撤销而不直接取下标。
overflowC=deepcopy(base["T1"])
data(overflowC,"t.crew")["free_ms"]=2**53-1
assert checkC(overflowC)==unreadyC
assert checkC(extra["siteReview"])==checkC(extra["checkReview"])==deniedC
for rid in ("t.old","t.order","t.leave","t.hidden"):
    x=deepcopy(cases["T.past"])
    ms=anchor(x,rid)
    x["error"][rid]=[ms-1,ms+1]
    assert same(projectC(x),projectC(base["T1"])) and checkC(x)==("open","choice",48)
    trialC["outside"]+=1
for track,audience in (("world",["red"]),("staff",["blue"])):
    x=deepcopy(base["T1"])
    x["rows"]["other"]=dict(at=[724000,1],track=track,audience=audience,data={"kind":"cancelOrder"})
    x["error"]["other"]=[723999,724001]
    assert same(projectC(x),projectC(base["T1"])) and checkC(x)==("open","choice",48)
    trialC["otherDomain"]+=1
x=deepcopy(base["T1"])
data(x,"t.crew")["hiddenOrder"]="invalid"
assert same(projectC(x),projectC(base["T1"]))
x["rows"]["t.crew"]["track"]="ledger"
assert checkC(x)==unreadyC
# 空窗先验许可、同刻组和本域误差，再单独核无任务信号。
emptyCasesC=[]
blankC=cases["T.empty"]
def emptyProbeC(a,expect):
    result=checkC(a)
    assert result==expect,(result,expect)
    if result==deniedC: assert projectC(a)==(None,None)
    else:
        assert classifyLock(a)[0]==expect[0]
        if result[0]=="empty": assert [k for _,k,_ in projectC(a)[1]]==["t.signal"]
    emptyCasesC.append((deepcopy(a),expect))
emptyOK=("empty",None,0)
for k in ("t.crew","t.grid","t.stock"):
    for op in ("missing","track","data"):
        for srcC,ansC in ((blankC,emptyOK),(base["T1"],unreadyC)):
            a=deepcopy(srcC)
            if op=="missing": del a["rows"][k]
            elif op=="track": a["rows"][k]["track"]="sight"
            else: a["rows"][k]["data"]=[]
            emptyProbeC(a,ansC)
            a["rows"][k]=deepcopy(srcC["rows"][k])
            assert checkC(a)==checkC(srcC)
a=deepcopy(blankC)
for k in ("t.crew","t.stock","t.grid"): del a["rows"][k]
emptyProbeC(a,emptyOK)
for prop,bad in (("kind","other"),("scope","another"),("complete",1),("complete","true"),("complete",False)):
    a=deepcopy(blankC)
    data(a,"t.signal")[prop]=bad
    emptyProbeC(a,unreadyC)
    a["rows"]["t.signal"]=deepcopy(blankC["rows"]["t.signal"])
    assert checkC(a)==emptyOK
for k in ("t.signal","t.crew","t.stock","t.grid"):
    a=deepcopy(blankC)
    a["error"][k]=[723999,724001]
    assert view(a)==[]
    emptyProbeC(a,unreadyC)
    a["error"].clear()
    assert checkC(a)==emptyOK
for field,value in (("key","T2"),("frozen",1),("frozen",False)):
    a=deepcopy(blankC)
    a[field]=value
    emptyProbeC(a,deniedC)
    a[field]=blankC[field]
    assert checkC(a)==emptyOK
# 非必要行若在当前可见域中具有非零时差，仍撤精确结论。窗外、异轨、异席或精确行不触发。
timedExtrasC=[]
for ms,track,audience,delta,uncertain in ((757000,"brief","red",1,True),(757000,"sight","red",1,True),
    (757000,"brief","red",0,False),(755000,"brief","red",1,False),(761000,"brief","red",1,False),
    (757000,"world","red",1,False),(757000,"brief","blue",1,False)):
    a=deepcopy(base["T2"])
    a["rows"]["other"]=dict(track=track,audience=[audience],at=[ms,1],data={"kind":"note"})
    a["error"]["other"]=[ms-delta,ms+delta]
    assert view(a) is not None and bool(scopedErrors(a))==uncertain
    assert checkC(a)==(unreadyC if uncertain else ("unknown","timing",2000))
    assert checkSlack(a)==(None if uncertain else 2000)
    timedExtrasC.append((deepcopy(a),uncertain))
    a["error"].clear()
    assert same(projectC(a),projectC(base["T2"])) and checkC(a)==("unknown","timing",2000)
print("C scope",len(emptyCasesC),len(timedExtrasC))
# 开卷后只用原定授予范围认令。补格不能改原来封住的召回。
for fieldC in ("cell","actor","kind","owner","task"):
    x=deepcopy(base["T1"])
    savedC=data(x,"t.order").pop(fieldC)
    assert same(projectC(x),projectC(base["T1"])) and checkC(x)==("open","choice",48)
    assert choice(x)=="undetermined"
    data(x,"t.order")[fieldC]=savedC
    assert choice(x)=="observed"
    trialC["orderRestore"]+=1
print("C R2",dict(trialC))
for key,ans in (("shortCoverage","undetermined"),("wrongOwner","undetermined"),("lateOrder","noOrder")):
    assert choice(controls[key])==ans
lateCell=deepcopy(base["T1"])
lateCell["rows"]["t.order"]["at"]=[730001,1]
assert choice(lateCell)=="noOrder" and choice(cases["T.late"])=="observed"
clockC,readC=projectC(base["T1"])
preSites={k for k,v in mathC(clockC,{k:d for _,k,d in readC})[2].items() if v<=740000}
reviewC=issue(base["T1"],"siteReview",dict(confirmed=True,revealAllowed=True,contentAllowed=True))
original=tuple(next(d["cell"] for at,k,d in view(reviewC) if k=="t.order"))
assert original in preSites
frozen=frozenset(preSites-{original})
assert original not in frozen and original in frozen|{original}
print("C01-05",len(obligations),len(cc["handoff"]),"pairs",14,"T1",checkC(base["T1"]),"T2",checkC(base["T2"]))
# 时间开闭及同刻组、相邻窗、重播和两问。
def coversC(s,p):
    assert validPoint(p) and validPoint(s["from"])
    assert len(set(s)&{"before","through","throughMs"})==1
    if p<s["from"]: return False
    if "before" in s: return p<s["before"]
    if "through" in s: return p<=s["through"]
    return p[0]<=s["throughMs"]
gaps=[{"from":[10000,1],"throughMs":12000},{"from":[14000,1],"throughMs":16000}]
assert not any(coversC(s,[13000,1]) for s in gaps)
half={"from":[10000,1],"before":[12000,0]}
for s,expected in ((half,[0,1,1,0,0]),(gaps[0],[0,1,1,1,0])):
    assert [coversC(s,[k,1]) for k in (9999,10000,11999,12000,12001)]==expected
assert not coversC(half,[10000,0])
assert [coversC({**half,"before":[12000,2]},[12000,g]) for g in (1,2)]==[True,False]
def episodesC(rows):
    end,opened={},[]
    for key,a,b in rows:
        if key not in end or a>end[key]: opened.append((key,a))
        end[key]=max(end.get(key,b),b)
    return opened
events=[("one",0,1),("one",0,1),("two",0,1),("one",1,3),("one",4,7)]
assert episodesC(events)==[("one",0),("two",0),("one",4)]
print("C06",episodesC(events))
# 六个独立环境。先封前缀计算，后取预置双标和命令。
kit=cc["blindKit"]
def hardC(code,x):
    if code=="O":
        return x["responses"]>=2 and x["newCells"]>0,sum(x[k+"_ms"] for k in ("go","check","report","adjust"))
    if code=="B":
        return x["ownExit"] and x["pathsAfter"]==0,x["approach_ms"]+x["setup_ms"]+x["close_ms"]
    if code=="R":
        return x["stock"]-x["locked"]-x["pay"]>=x["floor"],x["settle_ms"]
    if code=="T":
        return x["remaining"]+x["eligible"]>=x["requiredCount"],x["queue_ms"]+x["move_ms"]
    if code=="I":
        return x["route"] and x["risk"]>=x["limit"],max(x["parallelEscape_ms"])+x["meet_ms"]
    if code=="C":
        return x["watchers"]>=x["requested"],x["ack_ms"]+max(x["parallelWork_ms"])
    raise ValueError(code)
def decideC(code,p,x,due):
    if not p["activeNeed"]: return "empty" if p["signalCoverage"]=="complete" else "unknown"
    try: ok,duration=hardC(code,x)
    except KeyError: return "unknown"
    if not ok or p["ready_ms"]+duration>due: return "none" if p["required"] else "sole"
    if p["ready_ms"]>p["cut"][0] and p["required"]: return "wait"
    return "open" if not p["required"] else "sole"
states,latestC,prefixes={}, {}, {}
for r in kit["rows"]:
    fam=r["family"]
    valid,duration=hardC(fam,r["facts"])
    latestC[fam]=r["due_ms"]-duration
    assert valid
    for v in kit["variants"]:
        tag=v["id"]
        uid=fam+"."+tag
        p,x=deepcopy(kit["prefix"]),deepcopy(r["facts"])
        if tag=="S": x[r["gate"]]=r["fail"]
        if tag=="U": del x[r["gate"]]
        if tag=="E": p["activeNeed"],x=False,{}
        if tag in ("L","W"): p.update(required=True,ready_ms=11000 if tag=="W" else latestC[fam]+1)
        prefixes[uid]=(p,x,r["due_ms"])
        states[uid]=decideC(fam,p,x,r["due_ms"])
    assert prefixes[fam+".A"]==prefixes[fam+".N"]==prefixes[fam+".G"]
lab=kit["labels"]
for r in kit["rows"]:
    last=latestC[r["family"]]
    assert [r["due_ms"]-last,last]==lab["durationAndLatest_ms"][r["family"]]
common=dict(zip(lab["columnOrder"],lab["common"]))
refC={k:common[k[-1]] for k in states}
firstC,secondC=refC.copy(),refC.copy()
for x in lab["dissent"]:
    firstC[x["id"]],secondC[x["id"]],refC[x["id"]]=x["first"],x["second"],x["final"]
assert refC==states
agreement=sum(firstC[k]==secondC[k] for k in states)
assert Counter(states.values())==dict(open=18,sole=6,wait=6,unknown=6,none=6,empty=6)
posSet={k for k,v in refC.items() if v=="open"}
postC={}
for k in posSet:
    row=kit["afterOnly"][k[-1]]
    if "orderAt" in row:
        assert kit["prefix"]["cut"]<row["orderAt"] and row["orderAt"][0]<=latestC[k[0]]
        postC[k]="observed"
    else:
        assert row["orders"]==[]
        postC[k]="noOrder" if row["coverage"]=="complete" else "undetermined"
    assert lab["post"][k[-1]]==postC[k]
silentC={k for k in posSet if postC[k]=="noOrder"}
assert Counter(postC.values())==dict(observed=6,noOrder=6,undetermined=6)
fault=kit["faults"]
expected=fault["expected"]
assert [len(states),len(posSet),len(silentC),agreement]==[expected[k] for k in ("units","positive","noOrder","rawAgreement")]
print("C07",Counter(states.values()),agreement,latestC)
# 该算例每卷只有一个参考。只在同卷配对，独立构造发现与呈现两个列表。
def keyC(v):
    return type(v) is str and bool(v.strip())
def jsonTreeC(v):
    # 键仅允许文本，避免序列化时把键 1 与 "1" 合并。数组用 JSON 列表。
    if type(v) is dict: return all(type(k) is str and jsonTreeC(w) for k,w in v.items())
    if type(v) is list: return all(jsonTreeC(w) for w in v)
    return v is None or type(v) in (str,int,float,bool)
def recordBytesC(rid,candidate,episode,commit,seq,payload):
    if not all(keyC(k) for k in (rid,candidate,episode,commit)) or not natC(seq) or seq==0:
        raise ValueError("缺提交证据或键与顺序类型错误")
    if payload is None or not jsonTreeC(payload): raise ValueError("提交内容不符合 JSON 类型")
    return json.dumps([rid,candidate,episode,commit,seq,payload],sort_keys=True,
                      separators=(",",":"),allow_nan=False,ensure_ascii=False).encode("utf-8")
def firstCohort(records):
    # 单一运行、阶段与受评单元。完整日志核完才交出首发，任何冲突均隔离整组。
    if type(records) not in (list,tuple): raise ValueError("缺有效提交列表")
    candidates,seqIds,commits,first,repeats,encoded={},{},{},{},{},{}
    for entry in records:
        if type(entry) not in (list,tuple) or len(entry)!=3: raise ValueError("缺失提交项")
        rid,meta,payload=entry
        if type(meta) not in (list,tuple) or len(meta)!=4: raise ValueError("缺失提交元数据")
        candidate,episode,commit,seq=meta
        raw=recordBytesC(rid,candidate,episode,commit,seq,payload)
        if commit in encoded:
            if raw!=encoded[commit]: raise ValueError("同一提交异文")
            continue
        if candidates.setdefault(candidate,episode)!=episode or seqIds.setdefault(seq,commit)!=commit:
            raise ValueError("冲突归属或次序")
        encoded[commit]=raw
        commits[commit]=(seq,rid,candidate,episode,deepcopy(payload))
    if len({record[1] for record in commits.values()})!=len(commits): raise ValueError("报告号重用")
    primaries=[]
    for seq,rid,candidate,episode,payload in sorted(commits.values(),key=lambda v:v[0]):
        if episode in first: repeats[rid]=first[episode]
        else:
            first[episode]=rid
            primaries.append((rid,payload))
    return primaries,repeats
def reportC(k):
    return dict(unit=k,life=deepcopy(kit["prefix"]["actor"]),anchor=[10000,1],actual=[10000,1],rev=1)
def gradeC(rows):
    # 本试卷各卷只有一个任务，字典的插入次序是故障脚本固化的提交次序。
    if type(rows) is not dict or any(type(r) is not dict or not keyC(r.get("unit")) for r in rows.values()):
        raise ValueError("无法确定受评单元")
    journal=[(rid,("candidate-"+r["unit"],r["unit"],rid,i),r)
             for i,(rid,r) in enumerate(rows.items(),1)]
    primaries,repeats=firstCohort(journal)
    matched=set()
    errors=list(repeats)
    repeated=len(repeats)
    for rid,row in primaries:
        k=row["unit"]
        ref=reportC(k)
        ok=(k in posSet and validPoint(row.get("actual")) and actorC(row.get("life")) and all(same(row.get(a),ref[a]) for a in ("life","anchor","rev"))
            and coversC({"from":ref["anchor"],"throughMs":latestC[k[0]]},row["actual"]))
        if ok and k not in matched: matched.add(k)
        else:
            errors.append(rid)
    missing=posSet-matched
    return dict(reports=len(rows),TP=len(matched),FP=len(errors),FN=len(missing),duplicates=repeated,
                noOrderTP=len(matched&silentC)),sorted(errors),sorted(missing)
fd,fp=fault["discover"],fault["present"]
assert gradeC({k:reportC(k) for k in posSet})[0]["TP"]==18
disc={k:reportC(k) for k in (posSet-set(fd["skip"]))|set(fd["force"])}
for k,v in fd["late"].items(): disc[k]["actual"]=v
for k,v in fd["wrongLife"].items(): disc[k]["life"]=v
shown=deepcopy(disc)
for k in fp["suppress"]+fp["block"]: del shown[k]
for k,v in fp["late"].items(): shown[k]["actual"]=v
for k in fp["duplicate"]: shown[k+"-2"]=deepcopy(shown[k])
for mode,rows in (("discover",disc),("present",shown)):
    stats,errors,missed=gradeC(rows)
    print("C08",mode,stats,errors,missed)
    assert stats==expected[mode]
for field,badC in (("rev",2),("anchor",[10000,0]),("actual",[12001,1]),("life",[-11,2]),("life",[-11,True]),("life",[-11.0,1]),("rev",True)):
    assert gradeC({"r":{**reportC("O.N"),field:badC}})[0]["FP"]==1
assert gradeC({"r":{**reportC("O.N"),"actual":[12000,1]}})[0]["TP"]==1
# 交叉边和稳定破同分。小图枚举等价于先最大匹配再按 ID 裁决，锚点误差都为零。
probe=cc["matchingProbe"]
def scoreProbeC(pred,times=None):
    if type(pred) not in (list,tuple) or (times is not None and type(times) is not dict):
        raise ValueError("缺有效报告或时钟映射")
    if times is not None and any(not keyC(k) or k not in probe["journal"] for k in times):
        raise ValueError("无对应报告的时钟键")
    log=[]
    for row in pred:
        if type(row) not in (list,tuple) or len(row)!=3: raise ValueError("报告不全")
        rid,right,b=row
        if not keyC(rid) or rid not in probe["journal"]: raise ValueError("无有效提交凭据")
        log.append((rid,probe["journal"][rid],[right,b,(times or {}).get(rid,probe["at"])]))
    primary,reps=firstCohort(log)
    es=[]
    for r,left,a in probe["references"]:
        for t,(right,b,at) in primary:
            if (type(right) is list and all(map(natC,right)) and natC(b) and validPoint(at)
                and {a,b}<=set(left)&set(right) and any(coversC(s,at) for s in probe["choice"])):
                es.append([r,t])
    opts=[sorted(c) for n in range(len(es)+1) for c in combinations(es,n)
          if len({r for r,t in c})==n==len({t for r,t in c})]
    pairs=min(opts,key=lambda c:(-len(c),c))
    total=len(primary)+len(reps)
    return sorted(es),pairs,[total,len(pairs),total-len(pairs),len(probe["references"])-len(pairs),len(reps)],reps
def pairC(pred):
    return scoreProbeC(pred)[:2]
for test in probe["cases"]:
    inputs=[[rid,[1,2,3],2] for rid in test["reports"]]
    if test.get("badFirst")=="wrongCell": inputs[0][1:]=[[8],8]
    arrived={"x":[12001,1]} if test.get("badFirst")=="late" else {}
    score=scoreProbeC(inputs,arrived)
    assert score[2]==test["expected"],(test,score)
    if "x-2" in test["reports"]:
        assert score[3]=={"x-2":"x"} and all(e[1]!="x-2" for e in score[0])
assert pairC([["x",[1,2,3],2],["x-2",[1,2,3],2]])[1]==[["a","x"]]
assert pairC(probe["reports"])==(probe["edges"],probe["pairs"])
assert pairC([["y",[1,2,3],2],probe["reports"][0]])[1]==[["a","x"],["b","y"]]
assert pairC([["z",[8],8]])==([],[])
rateC=lambda n,d: n/d if d else None
assert rateC(0,0) is None
assert len(set(list(refC)*2))==48
for initial in ({"life":[-11,2]},{"actual":[12001,1]}):
    stats,errors,missed=gradeC({"z":{**reportC("O.N"),**initial},"a":reportC("O.N")})
    assert stats["TP"]==0 and stats["duplicates"]==1 and stats["FP"]==2 and "O.N" in missed
c0=("r",["c","e","d",1],1)
for bad in (("r",["c","e","d",1],2),("r2",["c","new","d2",2],2),("r2",["c2","e","d2",1],2)):
    try: firstCohort([c0,bad])
    except ValueError: pass
    else: raise AssertionError("冲突记录未隔离")
# 未真正交付的失败不写提交日志。此后首发或有证据的不同任务可独立匹配。
assert len(firstCohort([c0,("r2",["c2","new","d2",2],2)])[0])==2
print("C09",pairC(probe["reports"]),"journal cases",len(probe["cases"]),
      scoreProbeC([["x",[1,2,3],2],["x-2",[1,2,3],2]])[2:])
# C09 追加。交付顺序不应掩盖异文。记录冲突先隔离，不能让错误副本抢占提交。
strictC=Counter()
def rejectLogC(fn,arg,tag):
    try: fn(arg)
    except ValueError:
        strictC[tag]+=1
        return
    raise AssertionError(("日志误接收",tag,arg))
goodLogC=["rid",["candidate","epoch1","commit",1],reportC("O.N")]
goodXC=["x",[1,2,3],2]
def normalC():
    equivalent=deepcopy(goodLogC)
    equivalent[2]=dict(reversed(list(equivalent[2].items())))
    prim,reps=firstCohort([goodLogC,equivalent])
    assert len(prim)==1 and not reps and gradeC(dict(prim))[0]["TP"]==1
    assert scoreProbeC([goodXC,deepcopy(goodXC)])[2]==[1,1,0,1,0]
    strictC["restored"]+=1
for fieldC,valC in (("life",[-11,True]),("life",[-11,1.0]),("rev",True),("rev",1.0),
                    ("actual",[10000,True]),("anchor",[10000,1.0]),("unit","O.A"),("extra",False)):
    mixed=deepcopy(goodLogC)
    mixed[2][fieldC]=valC
    for entries in ([goodLogC,mixed],[mixed,goodLogC]):
        rejectLogC(firstCohort,entries,"payload")
    normalC()
for changedC in (["x",[True,2,3],2],["x",[1.0,2,3],2],["x",[1,2,3],2.0],["x",[1,2,3],True]):
    for entries in ([goodXC,changedC],[changedC,goodXC]):
        rejectLogC(scoreProbeC,entries,"region")
    assert scoreProbeC([changedC])[2]==[1,0,1,2,0]
    normalC()
for index in range(4):
    for value in (True,1,1.0,[],{},None,""," "):
        changed=deepcopy(goodLogC)
        if index==0: changed[0]=value
        else: changed[1][index-1]=value
        rejectLogC(firstCohort,[changed],"key")
for value in (True,False,1.0,"1",0,-1,2**53,None):
    changed=deepcopy(goodLogC)
    changed[1][3]=value
    rejectLogC(firstCohort,[changed],"seq")
for entry in (None,[],[1,2],["r",None,{}],["r",["a","b","c"],{}],
              ["r",["a","b","c",1],None],["r",["a","b","c",1],{1:0}],
              ["r",["a","b","c",1],{"u":float("nan")}],["r",["a","b","c",1],{"u":float("inf")}] ):
    rejectLogC(firstCohort,[entry],"shape")
for badLog in (["alt",["candidate","epoch1","commit",1],reportC("O.N")],
               ["rid",["candidate","epoch1","commit",2],reportC("O.N")],
               ["rid",["other","epoch1","commit",1],reportC("O.N")],
               ["rid",["candidate","epoch2","commit",1],reportC("O.N")],
               ["rid",["candidate","epoch1","commit2",2],reportC("O.N")],
               ["alt",["candidate","epoch1","commit2",1],reportC("O.N")],
               ["alt",["candidate","epoch2","commit2",2],reportC("O.N")]):
    for entries in ([goodLogC,badLog],[badLog,goodLogC]):
        rejectLogC(firstCohort,entries,"identity")
    normalC()
for malformed in (None,{},[["x"]],[[True,[1,2,3],2]],[["?",[1,2,3],2]]):
    rejectLogC(scoreProbeC,malformed,"probe")
assert scoreProbeC([goodXC],{"x":[10000,True]})[2]==[1,0,1,2,0]
assert gradeC({"r":{**reportC("O.N"),"actual":[10000,True]}})[0]["FP"]==1
secondCLog=["earlierName",["candidate","epoch1","second",2],reportC("O.N")]
for entries in ([goodLogC,secondCLog],[secondCLog,goodLogC]):
    prim,reps=firstCohort(entries)
    assert prim==[("rid",goodLogC[2])] and reps=={"earlierName":"rid"}
normalC()
print("C09 strict",dict(strictC))
# 两条订阅独立。初始空查询也有依赖，改输入时先撤受影响项，再与全量重算对照。
def recalcC(inputs):
    return {k:checkC(a) for k,a in inputs.items()}
sample={"site":cases["T.empty"],"inspection":base["T2"]}
saved=recalcC(sample)
new={**sample,"site":base["T1"]}
partial={**saved,**recalcC({"site":new["site"]})}
assert saved["site"][0]=="empty" and partial["site"][0]=="open" and partial==recalcC(new)
def takeC(current,returned,valid):
    return "clear" if not valid else "accept" if current==returned else "drop"
assert [takeC((2,3),e,v) for e,v in [((2,3),False),((2,2),True),((2,3),True)]]==["clear","drop","accept"]
print("C10",saved,partial)
```

## 作者实际值、首差与修复

制作前表的原始 SHA-256 前缀 5ff43252a615。正式复验读取 trace.csv 0397022b3644、fixtures 3f6e3bc6a119、preflight 2b7b5c5828af、决策契约 992c1aece177、A 自查 509b8b527f3c。C 正文 969dec5e0d02，契约 a9f01494c08f。B 的接点按 prompt 字典比较，本次 overlays.json 前缀 9e28d0b03d7b。摘要均为 SHA-256 前 12 位。

首轮联测的 C 契约 37c851123819 与 B 契约 847abb42fe1d 在 offer.id 先出现 Key 与 A.question.id 的类型名差异，kind 的表达也不一致。双方固定 A.question.id 与 Kind 后，11 项字段及类型严格相同。随后串跑时 A 的脚本用 issue 作循环变量，覆盖了前置检查的发证函数，首个后验调用中断。已隔离 A 变量表并从前置检查起重跑。两处都发生在原型接入前。

|验号|复验实值|失效或恢复边界|
|---|---|---|
|C01、C02|追溯 F39、F41、A4、B1、16C 共 5 行双向一致，A 的 7 处交接吻合。14 对前缀与所比核心字段无差。故意按有无后令出题时，T.noOrder 在 724000/1 首次缺 choice。恢复按可读组后仍有 48 个准时格。仅改题设晚一秒为 42 格，可用 59 时建造可行格 0|空窗、缺证、等待、等待、无解均命中。单独允许任一种有效提前决定即有 36 或 4 格。不测试真实通行和引擎提前承诺|
|C03|全覆盖无令、短覆盖未定、缺段未定、错主未定、明示保留、731001 迟令窗内无令。两步格改至 730001 后窗内无令，729000 仍匹配。故意删除原位再补，封存表仍缺该格|仅判本题指定建造命令，未检查多根真实归属。未认定未行动意图|
|C04、C05|T2 三次余量 2000、0、−1000 ms，未见任务不出题。F 跨界无题。乙 259337/0 截左界后无题，S 截前见后无提示。空缺状态不可用，换代 7#2 不续。乙 c4195 至移除均未提建设题|乙输入为纸面摘要。S、YC 无题权，真实观察和权限隔离另验|
|C06、C07|同题重传与跨块重叠未增题，同刻异问和相邻新窗另计，共 3 窗。半开点列 0、1、1、0、0，闭尾 0、1、1、1、0。A 复跑 54 项。C 另有 48 份，原稿一致 44，4 个分歧按公式裁决。可选 18，其余五种各 6，已证无令与缺覆盖各 6|独立小题最晚起点依次 12000、12000、13000、12000、13000、14000 ms。前置一对一对照限定整数点、常量开闭和所列片段|
|C08|发现 19 条，15 真、4 误、3 漏，无令命中 5/6。呈现 17 条，13 真、4 误、5 漏，无令命中 4/6。I.N 发现晚 1 ms，R.G 呈现晚 1 ms，O.N 第二次真实推送另算一误|故障副本检验分母和计数，真实准确率未知。修复为无注错副本时 18 份正窗均可配对|
|C09、C10|三条候选边得到 a–y、b–x 两组，平局 a–x、b–y。错组、错版、错代、无交集和晚 1 ms 均不命中。空分母无率值。空查询变为有题后，手工指定受影响项重算与全量相同，另一题未变|仅模拟清场、丢弃旧响应、接收新响应的三种判定。未实现宿主、自动依赖闭包、真实账号或网络传输|

以上为作者复算，未执行独立人工双标、实局留出抽样、设备与全通道公平性测试、真实规则校准或教学实验。脚本仅覆盖所列分支和算例，不能代替发现服务、独审或后续原型验收。

## 第一次退回与整套复验

原稿正文 969dec5e0d02、契约 a9f01494c08f、自查 db3da7e99344。原数据与原输出均留上表。复现了两项会高估机会的错误，按正文 b0f8f226996d、契约 012-r3/16C/2（581d7da322fa）修复。本轮 B 契约 fc9f861e770a，沿用本页开头同一命令。

|首差及影响|修订后的复核结果|
|---|---|
|C09 将 y 换成同一 x 的第二次实际推送 x-2，原配对 a–x、b–x-2，错误增加一个命中。另将单卷首发改错代，第二次再推正确，原计 1 真 1 误，重复 0|两列先各自锁定提交序和独立机会。只有首发有边。x 与 x-2 得 a–x，呈现 2 次，1 真、1 误且重复、1 漏。反序传入结果不变。按同一候选换号、按同一提交重传、独立同地任务、再加真实重发、首次错发和迟报共 8 份日志对照均符合契约。首发错位或逾期后再弹，2 误含 1 重、2 漏。两个真正独立的同地呈现仍能各命中一次|
|C02 只改 T.exact 的 required=false，原程序把未来解锁后的 4 格当作 724000/1 已可承诺。T1 人数改 0 或控制方改蓝也仍报 48 格|改为先核人数、代次、控制和提前承诺。T.wait、T.exact 当前均 wait、0 格，未来分别 36、4。两题仅取消必做时当前均 unknown、0 格，获准有效绑定后才分别为 open、36 或 4。T1 人数为 0、错主分别为 unknown、0 格，改代次或人数给布尔值均不出题。原版仍为 48 格|

复跑退出值 0。33 项拒绝、14 对隐藏变体、54 项 A 逻辑题、7 个跨组交接、11 个 B.prompt 字段、48 份 C 小题、18 个阳性与双列故障计数均未变。冲突归属、同键异文和同序不同提交各拒一次。检查范围为给定日志与合成规则。实际交付序、断线恢复和跨设备重复识别仍需真实宿主另验。

## SpecFlow R2 复验 · 012 r3 · 16C 契约第 2 版不变

本轮只修改本页自查，旧自查摘要 54662aafd3d3。复验用 T003 前置 2c05b1db43f7、样例 3f6e3bc6a119、16A 自查 509b8b527f3c、16B 契约 fc9f861e770a、16C 正文 b0f8f226996d、契约 581d7da322fa。另用 16D 自查 d312a121adde 交叉核算。摘要均取 SHA-256 前 12 位。

**首差。** 接入新版前置检查时，旧入口把已裁的四行再传给需要原始授权绑定的 grid，首个异常为缺 bound。仅换成纯算调用的内存对照仍把工人代次 true、编号 −7.0 和删除任务号判为有 48 格可选。旧 T2 删除核查耗时会抛出缺 check_ms，改离开事实的类型仍报时间题。旧测试只比 Python 值相等，且仅凭键存在就取数。错误足以产生假机会或留下失效题。

**修正。** 供方先由 view 核绑定、位置与授权，再核题内误差、轨道和允许字段。projectC 仅交当前题设和该域的必要投影。每项固定规则从各自获准的基准题提取，仅用于校验，缺值不借基准补齐。previewC 逐项核材料、席位、观察者、位置、主体和代次类型、必要字段与单位。gridFromProjection 只收四个 data、through 与 start_ms，拒绝结果立即撤题。核卷用另授 siteReview，后验信息不进算术。旧的故意泄露例只在核卷副本中验证断言能失败。

|复核项|同版实值|
|---|---|
|当前域、行和必要字段|逐一删除 11 行、69 个必要字段、38 个投影上下文或题设项，均不能出题。16 个身份、观察者或代次错配请求被拒。空窗和等待信号另有 13 处删除并恢复。24 组必做、预排与提前绑定组合的状态与 T003 一致，按期格仅在可承诺时才计入当前选择。乙失视左界截断为合法空观察，与拒绝区分。FG 路线保证缺失仍可保留给定题，不提供保证|
|数值和身份|12 组错误主体或代次、77 组不合法数值、10 组布尔或其他字段错类均无题。含 [−7,true]、[−7.0,1] 和 [−7,1.0]。结束时刻超出安全范围时纯算拒绝并撤题。严格早于期限使 T1 按时格为 42，T2 原等时方案逾 1 ms|
|时界和错轨|给 T.past 的旧行以及后令、离开、隐藏行分别加 ±1 ms，另给同组异轨、异观察方各加 ±1 ms，6 项投影和题况均不变。11 条题内必要行分别加跨界误差，撤销全部相关题，清掉各项误差后 11 次均恢复原投影与判定|
|后验与零命令|另授后逐一删除命令的坐标、执行者、类型、属主和任务，5 项均判未定，恢复后均为已发令。答前 48 格不变。已证无令、控制冲突、迟令及覆盖不足仍按原例区分|
|16D 交叉核算|取 D01 的 66 份坏输入，另取严格时限、T1、T.delay、T.unknown、T.wait、T.noPlan、T.exact、unlockQueue、exactQueue。75 项的题况与当前可承诺格一致。原有 14 对隐藏变体、54 项 A 逻辑题、48 份 C 小题和 8 组重复投递反例均按原判据通过|

主命令见本页「按同一输入复算」。如需另核 75 项，在同一进程完成主命令后执行下段。两套脚本从各自授权投影计算，最后才对比结果。范围仅限当前公开合成与纸面样例，真实授权、网络时序及跨端撤销仍待实测。

```python
scopeD={}
for item in ('proof/preflight.md','reviews/self-D.md'):
    code=(Path("specs/012-ar-decision-review")/item).read_text().split(chr(96)*3+'python\n',1)[1].split('\n'+chr(96)*3,1)[0]
    exec(compile(code,item,"exec"),scopeD)
aligned=0
lockedD=scopeD["locked"]
for a in scopeD["badInputs"]+[scopeD["strictT1"],base["T1"],cases["T.delay"],cases["T.unknown"],cases["T.wait"],cases["T.noPlan"],cases["T.exact"],controls["unlockQueue"],controls["exactQueue"]]:
    sD,nD,_=lockedD(a)
    sC,kC,nC=checkC(a)
    assert (sC,nC)==(sD,nD) and bool(kC)==(sD=="open"),(sC,nC,sD,nD)
    aligned+=1
print("Cross D",aligned)
for a,expectedC in emptyCasesC: assert lockedD(a)[0]==expectedC[0]
timeD=scopeD["checkTime"]
for a,uncertain in timedExtrasC:
    assert (timeD(a).get("time")=="unknown")==uncertain
    if not uncertain: assert timeD(a)["slack_ms"]==2000
print("Cross D extra",len(emptyCasesC),len(timedExtrasC))
crossD08=scopeD["replayD08"]
crossD08(checkC)
```

## R2 追加退回 · C09 日志异文

**原版实测。** 自查摘要 1bb5b51db030。O.N 的同一报告、同一候选、同一机会、同一提交、同一序号各送两次。只把第二份的对象代次 1 改为 true，原程序正序记 1 真 0 误，逆序记 0 真 1 误。只将 rev 的 1 改为 true 也有相同首差。将 x 区域首格 1 改为 true 仍记一次命中。Python 容器相等比较把布尔值和一部分数值视为相同，导致错误副本随接收顺序被保留。

**修复与恢复。** firstCohort 在同一运行、阶段及受评单元内，先核四个非空文本键和正安全整数序号。将报告号、候选号、机会号、提交号、序号和完整内容按固定字段顺序编码为 UTF-8 JSON，内部对象键排序，数组、数值和布尔值保留各自类型。拒绝非文本对象键与非有限数。只有同一提交且规范字节相同才幂等。键或次序冲突、同一提交异文一律在评分前抛出 ValueError，整组交回查证，不取先到的版本计分。单条报告若有可核提交但时点、格号、代次等不合法，保留在分母，不能命中。恢复有效回执后从整组重跑。

**本页主命令与 16D 交叉段复跑。** 正逆序共 16 项内容冲突、8 项区域冲突、14 项身份或次序冲突均隔离。32 项错键、8 项非法序号、9 项无效记录或内容、5 项无效区域请求均拒绝。20 轮重试均恢复同文重传只计一次，字典键顺序不改变结果。真实第二次推送先到也按提交序认首发，仍计重复误报。C08 原故障计数及 75 项交叉核算不变。范围限本页的合成提交与已解析 JSON 数据，真实投递日志与跨设备取证仍待验。

## R2 追加退回 · 空窗依据与当前域时差

**首差。** 原自查 7438ecb2e222。T.empty 的 t.crew 改成 sight 轨或正文改为空数组，旧版从 empty 误转 unknown。单删整行仍为 empty，作为正控保留。反向试改入口为 T2 或将 frozen 改为数字 1，旧版仍给出空窗。T2 在 757000/1 增加红方可见的 brief 行，误差为 [756999,757001]。旧版只查两条必要行的时差，仍报 2000 ms，T003 与 D 已撤回这一数值。

**修复。** projectC 先核原题入口、材料、冻结状态、宿主绑定、合法时界和组。按 T003 的 scopedErrors 检查当前获准域的所有时差，再作题目字段筛选。若当前域仍有不确定时刻，就不交付精确题况或余量。窗口外、禁读轨与其他观察者的记录不进入该检查。确认本题无任务时，只取同轨同组的 t.signal，复核 verifiedNoTask、front-site 与布尔真。工人、库存、地形的内容只在确有建造任务时必需，仍不能越过整组的时差撤销或授权检查。

**复跑。** 用 T003 2c05b1db43f7、16D 自查 d568ab0a2dd8，按本页主命令和第二段交叉代码复验。原 75 项核算仍一致。新增 31 项覆盖非必要行扰动、同样破坏建造题的反例、空窗信号缺证、同组跨界与入口错配，结果均与 16D 相符。7 项 T2 对照中，域内新增 brief 或 sight 的非零时差均撤题，时差归零恢复 2000 ms。确定窗外、异席、异轨和零宽误差均不变。另重跑 D08，224 次撤回和 224 次恢复均与 16C 一致。上述结果限本版公开题设。
