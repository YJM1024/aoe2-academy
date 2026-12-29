# 16F 作者自查 · 012 r3

T013、T015。作者的契约演算，独立联审另见 b4。先按[原验法](../../../archive/decisions/v2.1/verification.md)的 TEST-product.F42、TEST-SUP-05、[A](../decisions.md)与[D](../evaluation.md)锁定以下反例，后制讲解样例。复算均用公开合成输入，验收端保留完整数据，观看端无整包读权。

## 制作前的判错条件

|编号|只改变这一项|首个应报差异或保持项|
|---|---|---|
|N01|T1 换将来命令、删令、换隐藏前史，T2 换未见占用或将来人数|答前公开原值与中性答复不变，无调用。若改 T2 可读切换时间，原值必须变|
|N02|已确认却缺揭晓许可、内容许可、曝光回执之一，或错题次、过期、撤权、换窗口|拒读、拒回填。旧响应不得清掉新屏。T1 合法讲评也不得含后题作业点身份，T2 不得含 T1 令或隐藏值|
|N03|仅把 t.leave 当作业点 (5,1) 无人的证明，或把 t.seen 当成五人去向证据。交换支持与反证，跨组或旧引用，演练冒认真实|按主张、极性、原行、任务逐项拒收。原始获准观测仍在。将 t.seen 的 0 改为 3，证据对“该点当时有人”的极性须翻转|
|N04|只改 E 分支版或撤回后迟到|旧讲解无效。T1 起算晚一秒，按时格 48→42，旧分撤下。T2 切换 0、2、3 秒的余量依次为 2、0、−1 秒|
|N05|90 单位，除数 30→50。刻意漏登旧空查询、只查高分、误算无关项、覆盖旧报告、换版沿用旧引用或把缺测当零|精确比值 3→1.8，小于 2 从空到命中，大于等于 2 的旧命中消失。低优先级、未分类、空窗依赖都可追。局部与独立全量逐列一致，重算集合另核|
|N06|首读后无新证据仍重读、深析另起限额、已知未受理重试与未知受理重发混作一类、本地复用重复入账、把已含推理再计|语义读最多三次，取证至多两轮。未知受理保留预留，禁止自动重发。模拟仅报次数与字节。计算题与模拟、实调、账单各自隔离|

## 复算入口

在 specs/012-ar-decision-review 运行，Python 3 标准库，无文件写入。下面的脚本是契约判例的读者侧算器。它只检查列出的样例、合同交集和预期差异，不调用产品、模型、真实计费或外部服务。

```sh
python3 -B - <<'PY'
from pathlib import Path
s=Path("reviews/self-F.md").read_text().split("```python\n")[1].split("\n```")[0]
exec(compile(s,"self-F","exec"))
PY
```

```python
import json
from pathlib import Path
from copy import deepcopy as cp
from fractions import Fraction as Q
from collections import deque
def unique(pairs):
    out=dict(pairs)
    assert len(out)==len(pairs),"duplicate JSON key"
    return out
def load(name):
    return json.loads(Path("contracts",name+".json").read_text(),object_pairs_hook=unique)
def diff(actual,expected,path="root"):
    # 严格比较固定算例的结构和原始类型，返回第一处差异。True 不等于 1。
    if type(actual)!=type(expected): return path
    if type(expected) is dict:
        for k in sorted(actual.keys()^expected.keys()): return path+"."+k
        for k in expected:
            found=diff(actual[k],expected[k],path+"."+k)
            if found: return found
    elif type(expected) is list:
        if len(actual)!=len(expected): return path+".length"
        for i,x in enumerate(expected):
            found=diff(actual[i],x,path+"."+str(i))
            if found: return found
    elif actual!=expected: return path
def same(a,b): return diff(a,b) is None
def check(key,a,b):
    bad=diff(a,b,key)
    assert bad is None,bad
f=load("commentary")
files=dict(zip(["fixtures","A","B","C","options","evaluation","E","G"],
    ["fixtures","decisions","overlays","opportunities","options","evaluation","branches","training"]))
j={k:load(v) for k,v in files.items()}
for k,d in j.items():
    assert f["uses"][k]==d.get("schema",d.get("edition")),k
assert f["uses"]["optionsRevision"]==j["options"]["revision"]
T,G,E=j["fixtures"],j["G"],j["E"]
raw=T["sources"]["TWR-01"]["rows"]
g=f["gates"]
assert f["schema"]=="012-r3/16F/1"
check("material",T["sources"]["TWR-01"]["material"],dict(match="TWR-01",facts="TF1",
    rules="grid-1",build="lesson-1",source="012",revision=1,map="local-9x7"))
baseFlags=["confirmed","revealAllowed","contentAllowed"]
branchFields=["root","node","parentRev","revision","conditions","option","slot","edit"]
check("gates",g,dict(both=baseFlags+["exposureRecorded"],branch=branchFields,
    refusal="本次不能回答这个问题。可回看当前题面。",
    T1=dict(question="site@1",start=[724000,1],review="siteReview",grant=3,through=[740000,0],
            prefix=["t.crew","t.grid","t.signal","t.stock"],later=["t.order"]),
    T2=dict(question="check@1",start=[760000,1],review="checkReview",grant=4,through=[772000,1],
            prefix=["t.check","t.leave"],later=["t.seen"])))
for i,base in enumerate(("T1","T2"),1):
    b=g[base]
    permit=dict(base=base,action="reveal",grant=b["grant"],through=b["through"],requires=baseFlags)
    if i==1: permit["lesson"]="sites"
    check("grant."+base,T["additionalGrants"][b["review"]],permit)
    scope=("按单人单格最短路演算。非必建时可先查、保留或不投。必建子题仅能由指定工人按期建造，不能换人、改任务、延期或放弃。"
           "锁定期间不得下令、排队或承诺落点，除非独立对照明示允许预排和承诺。" if i==1 else "只核时间可行性，人员和预算另查。")
    exercise=dict(source="TWR-01",identity="学员甲",space="格图课",seat="red",observer="red",purpose="练习",
        grant=i,epoch=i,returnKey="back-"+base.lower(),question=b["question"],through=b["start"],
        terms=dict(start_ms=b["start"][0],scope=scope),
        tracks=["brief","terrain","staff","ledger","order","sight"] if i==1 else ["sight","brief"])
    exercise["from"]=b["start"] if i==1 else [756000,1]
    check("exercise."+base,T["inputs"][base],exercise)
    if i==1: assert G["projections"][base]["lesson"]==permit["lesson"]
freeze=G["bench"]["freeze"]
receipt=G["bench"]["lockedExample"]
check("freeze",freeze,dict(space="格图课",principal="学员甲",learner="L1",action="submit",
      attempt_key="a1",round="R1",exercise=g["T1"]["question"],freeze="N17-T1@1",expected=1))
for k in ("attempt_key","round","exercise","learner"): check("receipt."+k,receipt[k],freeze[k])
assert receipt["locked"] is True and receipt["revealed"] is False
assert receipt["id"]=="ExerciseAttempt/"+freeze["attempt_key"]+"@1" and G["bench"]["round"]["id"]==freeze["round"]
assert g["both"]==G["binding"]["reviewRequires"]
assert g["branch"]==list(j["B"]["records"]["branch"])
assert set(g["both"] + ["delivery","receipt","round","attempt_key","phase","pathRev","stateRev"])==set(G["records"]["gate"])
assert {"delivery","branch","pathRev","stateRev","valid","assumptions","refs","counter","unknown","nextCheck"}<=set(E["records"]["export"])
def projected(base,variant=None,review=False,at=None):
    p=T["inputs"][base]
    rows=cp(raw)
    v=T["variants"].get(variant,{})
    for key in v.get("drop",[]): rows.pop(key.split("/")[1])
    rows.update(v.get("add",{}))
    for k,x in v.get("set",{}).items():
        if k=="coverage/orders/complete": continue  # 仅影响后验覆盖，本检查比较允许原行
        keys=k.split("/")[1:]
        t=rows
        for a in keys[:-1]: t=t[a]
        t[keys[-1]]=x
    end=T["additionalGrants"][g[base]["review"]]["through"] if review else p["through"]
    if at is not None: end=min(end,at)
    return {k:r for k,r in rows.items() if p["from"]<=r["at"]<=end
        and r["track"] in p["tracks"] and p["observer"] in r["audience"]}
for base,case in zip(("T1","T2"),("E01","E02")):
    b=g[base]
    h=E["bench"][case]
    tr=G["projections"][base]
    assert b["question"]==T["inputs"][base]["question"]
    assert b["start"]==tr["at"]==T["inputs"][base]["through"]
    assert b["review"]==tr["review"]==h["review"]
    a=T["additionalGrants"][b["review"]]
    assert (a["grant"],a["through"])==(b["grant"],b["through"])
    P=projected(base)
    assert sorted(P)==b["prefix"]==sorted(tr["signals"])==sorted(h["rootRows"])
    assert b["later"]==h["comparison"]==tr["after"]
    assert sorted(projected(base,review=True))==sorted(list(P)+b["later"])
    assert P==projected(base,review=True,at=b["start"])
    for v in h["unchanged"]: assert P==projected(base,v),v
    print("prefix",base,len(h["unchanged"]),sorted(P))
assert projected("T2","T.switch")!=projected("T2")
# 交付的最小逻辑对照，未模拟存储事务。current 从外部持有，不能取自本次回包。
def granted():
    out=dict.fromkeys(g["both"],True)
    # 原锁答样本本身未揭晓。此为另授后投影，时限是独立检查用刻度。
    out.update(phase="review",round=freeze["round"],attempt_key=freeze["attempt_key"],receipt=receipt["id"],
        grant=g["T1"]["grant"],epoch=5,windowId="w",request="q",viewKey="v",expiresAt=10,
        pathRev="p",stateRev="s",branch=dict(root="r",node="n",parentRev="p1",revision=1,
        conditions="c",option="C",slot="s1",edit=1))
    return out
current=granted()
old=cp(current)
def publish(reply,live,now=9):
    return (same(reply,live) and same(live,granted()) and type(now) is int and 0<=now<live["expiresAt"])
assert publish(old,current) and not publish(old,current,10)
for k in g["both"]:
    no=dict(current,**{k:False})
    assert not publish(no,no)
for k in current.keys()-set(g["both"])-{"expiresAt","branch"}:
    assert not publish(old,dict(current,**{k:"other"}))
for k in g["branch"]:
    for value in (True,2,1.0,None):
        now=cp(current)
        now["branch"][k]=value
        assert not publish(old,now) and not publish(now,current) and not publish(now,now)
assert not publish(old,dict(current,stateRev="withdrawn"))
assert not publish(old,current,True)
assert set(f["edges"])=={"one","two"}
edge=f["edges"]["one"]
check("edge.one",edge,dict(assertion="（5,1）在 772000/1 有人",base="T2",requires=g["T2"]["review"],
    field="t.seen/data/people",when=[772000,1],operator="gt(0)",baseValue=0,basePolarity="counter",
    variant="T.result",altValue=3,altPolarity="support",notEvidence=["t.leave","t.hidden","t.order"]))
def polarity(rec,ref,at,claim=None):
    c=edge if claim is None else claim
    # 仅判该题该断言。引用身份错误拒收，合法观测缺读数时不判正反。
    expected=dict(assertion="（5,1）在 772000/1 有人",base="T2",requires="checkReview",
                  field="t.seen/data/people",when=[772000,1],operator="gt(0)")
    if not isinstance(c,dict) or any(not same(c.get(k),v) for k,v in expected.items()): return "reject"
    if ref!="t.seen" or not isinstance(rec,dict) or not same(at,expected["when"]): return "reject"
    r=rec.get(ref)
    if not isinstance(r,dict) or not same(r.get("at"),at) or r.get("track")!="sight": return "reject"
    d=r.get("data")
    if (not isinstance(d,dict) or d.get("kind")!="inspection"
            or not same(r.get("audience"),["red"]) or not same(d.get("cell"),[5,1])): return "reject"
    count=d.get("people")
    if count is None: return "unknown"
    if type(count) is not int or not 0<=count<2**53: return "reject"
    return "support" if count>0 else "counter"
for v,expected in [(None,"counter"),("T.result","support")]:
    rec=projected("T2",v,True)
    actual=polarity(rec,"t.seen",edge["when"])
    assert actual==expected==edge["altPolarity" if v else "basePolarity"],("t.seen",v,actual,expected)
    assert same(rec["t.seen"]["data"].get("people"),edge["altValue" if v else "baseValue"])
    for s in edge["notEvidence"]: assert polarity(rec,s,edge["when"])=="reject"
    assert polarity(rec,"t.seen",[772000,0])=="reject"
    for value in (None,-1,False,True,0.5,"0",2**53):
        sample=cp(rec)
        sample["t.seen"]["data"]["people"]=value
        assert polarity(sample,"t.seen",edge["when"])==("unknown" if value is None else "reject")
    sample=cp(rec)
    del sample["t.seen"]["data"]["people"]
    assert polarity(sample,"t.seen",edge["when"])=="unknown"
    assert polarity({},"t.seen",edge["when"])=="reject"
    for key,value in (("cell",[4,5]),("kind","leftMain")):
        sample=cp(rec)
        sample["t.seen"]["data"][key]=value
        assert polarity(sample,"t.seen",edge["when"])=="reject"
    for key,value in (("operator","eq(0)"),("assertion","（5,1）在 772000/1 无人"),
                      ("field","t.leave/data/people"),("requires","siteReview")):
        assert polarity(rec,"t.seen",edge["when"],dict(edge,**{key:value}))=="reject"
print("t.seen absent/null unknown; invalid count, source and predicate rejected")
# 格图从原障碍重算，按时包括等时。手给五项独立换权重。
rules=raw["t.grid"]["data"]
start=tuple(raw["t.crew"]["data"]["cell"])
queue=deque([start])
distance={start:0}
while queue:
    x,y=queue.popleft()
    for dx,dy in rules["moves"]:
        cell=(x+dx,y+dy)
        if (cell not in distance and all(0<=p<n for p,n in zip(cell,rules["size"]))
            and list(cell) not in rules["blocked"]):
            distance[cell]=distance[(x,y)]+1
            queue.append(cell)
cost={p:d*rules["step_ms"]+rules["prepare_ms"]+rules["build_ms"]
      for p,d in distance.items() if p!=start and list(p) not in rules["jobs"]}
due=raw["t.signal"]["data"]["due_ms"]
timely=[sum(t+v<=due for v in cost.values()) for t in (724000,725000)]
assert timely==[48,42]==E["expect"]["E01"]["timely"]
L=T["lesson"]["sites"]
def scores(w):
    return [sum(x*y for x,y in zip(L["weights_pct"][w],v["values"]))/100 for v in L["table"].values()]
assert scores("balanced")==[80,91,95,84]
assert scores("growth")==[77.7,87.5,90.15,93.25]
e=f["edges"]["two"]
assert e["assertion"]=="原题按相同起点和时刻开动，C 比 A 更早完工"
assert e["requires"]=="siteReview" and e["operator"]=="lt(C.finish_ms,A.finish_ms)"
assert [cost[tuple(L["table"][p]["cell"])]+724000 for p in "CA"]==[e["left"],e["right"]]==[736000,734000]
assert e["polarity"]=="counter" and e["left"]>e["right"]
t=raw["t.check"]["data"]
slack=[t["due_ms"]-760000-t["check_ms"]-t["issue_ms"]-x for x in E["bench"]["E02"]["switch_ms"]]
assert slack==[2000,0,-1000]==E["expect"]["E02"]["slack_ms"]
print("D/E",timely,slack,scores("balanced"),scores("growth"))
# 原样例的来源、条件和演算严格分开。两题各自从已授权前缀取原行。
D,V=j["options"]["bench"],j["evaluation"]["bench"]
def read_row(name,base,track,at,review=False):
    source=projected(base,review=review,at=at)[name]
    check(name+".header",{k:v for k,v in source.items() if k!="data"},dict(at=at,track=track,audience=["red"]))
    return source["data"]
signal=read_row("t.signal","T1","brief",[724000,1])
crew=read_row("t.crew","T1","staff",[724000,1])
stock=read_row("t.stock","T1","ledger",[724000,1])
assert signal["owner"]==crew["owner"]=="red" and signal["task"]=="front-site"
assert signal["allow_equal"] is True and signal["required"] is False and due==740000
check("crew",crew,dict(object=[-7,1],owner="red",cell=[1,3],free_ms=724000,count=1,required=1))
check("stock",stock,dict(stock=100,locked=20,cost=60,unit="教学单位"))
check("grid",read_row("t.grid","T1","terrain",[724000,1]),dict(size=[9,7],origin=[0,0],
    axes=["east","south"],mask="allExcept",blocked=[[2,2],[4,4],[5,4],[2,5],[6,1]],jobs=[[6,3],[5,1],[4,5]],
    no_site=["originOfCrew","jobs"],moves=[[0,-1],[1,0],[0,1],[-1,0]],step_ms=1000,prepare_ms=2000,
    build_ms=6000,footprint=1,radius_L1=2))
order=read_row("t.order","T1","order",[725000,1],True)
check("order",order,dict(kind="buildOrder",task=signal["task"],owner=crew["owner"],actor=crew["object"],cell=[3,3]))
check("leave",read_row("t.leave","T2","sight",[756000,1]),dict(kind="leftMain",cell=[6,3],people=5))
check("check",read_row("t.check","T2","brief",[760000,1]),dict(kind="checkWindow",
      objective="追加投入前是否先查替代点",candidate=[5,1],other=[4,5],due_ms=776000,allow_equal=True,
      check_ms=12000,issue_ms=2000,switch_ms=0,observerAvailable="unknown",newBudget="unknown"))
seen=read_row("t.seen","T2","sight",[772000,1],True)
check("seen",seen,dict(kind="inspection",cell=t["candidate"],people=0))
for base,version,target in (("T1","V1","sites"),("T2","V3","probe")):
    assert V[version]["base"]==base and V[version]["check"]=="options.json#/bench/"+base+"/"+target
    check("D.read."+base,D[base]["read"],G["projections"][base]["signals"])
check("T1.weights",L["weights_pct"],dict(balanced=[20]*5,growth=[5,5,15,60,15]))
points=L["table"]
assert list(points)==V["V1"]["order"]==list("ABCD")
check("T1.cells",[v["cell"] for v in points.values()],[[3,3],[4,2],[5,3],[3,5]])
check("T1.loads",[v["load"] for v in points.values()],["中","中","高","低"])
finish={}
for name,p in points.items():
    row=D["T1"]["sites"][name]
    pos=tuple(p["cell"])
    finish[name]=max(crew["free_ms"],T["inputs"]["T1"]["terms"]["start_ms"])+cost[pos]
    check(name+".seal",[row[k] for k in ("tableKey","cell","steps","attempt","land","achieved","finish_ms","remaining")],
          [name,p["cell"],distance[pos],"pass","unknown","unknown",finish[name],stock["stock"]-stock["locked"]-stock["cost"]])
orderRefs=["options.bench.T1.sites."+p for p in "CA"]
check("edges.two",e,dict(assertion="原题按相同起点和时刻开动，C 比 A 更早完工",requires=g["T1"]["review"],
    operator="lt(C.finish_ms,A.finish_ms)",left=finish["C"],right=finish["A"],
    polarity="support" if finish["C"]<finish["A"] else "counter",derivation=D["T1"]["read"]+orderRefs,
    notEvidence=["t.order","lesson.sites.table.C.values.1"]))
assert set(e["derivation"][:-2])==set(projected("T1")) and not set(e["notEvidence"]).intersection(e["derivation"])
check("T2.switch",V["V3"]["switch_ms"],[0,2000,3000])
check("T2.probe",[[p[k] for k in ("switch_ms","slack_ms","attempt")] for p in D["T2"]["probe"]],
      [[sw,v,"fail" if v<0 else "unknown"] for sw,v in zip(V["V3"]["switch_ms"],slack)])
assert E["bench"]["E01"]["delay"]=="T.delay" and T["variants"]["T.delay"]["set"]["input/terms/start_ms"]==725000
assert projected("T2","T.switch")["t.check"]["data"]["switch_ms"]==3000
def best(weight,cap):
    values=dict(zip(points,scores(weight)))
    eligible=[k for k,p in points.items() if "低中高".index(p["load"])<="低中高".index(cap)]
    assert len(eligible)>=1
    k=max(eligible,key=values.get)
    x,y=points[k]["cell"]
    return f"{k}（{x},{y}）",format(values[k],"g")
def clock(ms):
    assert type(ms) is int and ms%1000==0
    return "%d:%02d"%divmod(ms//1000,60)
hi,hv=best("balanced","高")
mid,mv=best("balanced","中")
growth,gv=best("growth","高")
budget=(t["due_ms"]-g["T2"]["start"][0])//1000
probe,issue=t["check_ms"]//1000,t["issue_ms"]//1000
extra=V["V3"]["switch_ms"][-1]//1000
siteRefs=sorted(D["T1"]["read"])
siteCalc=["options.bench.T1","evaluation.V1","lesson.sites"]
def card(base,domain,kind,refs,text,**details):
    return dict(base=base,domain=domain,kind=kind,refs=refs,text=text,**details)
expectedCards={
 "pre1":card("T1","frozen","rule",["t.signal"],f"题设允许在 {clock(due)} 整完成。",ask="恰在截止时完成算按时吗？"),
 "pre2":card("T2","frozen","rule",["t.check"],f"题设给出的核查时间为 {probe} 秒。",ask="题目给的核查耗时是多少？"),
 "site":card("T1","review","rule",siteRefs,
     f"若现在建，四个有教学分的点中，{hi}以 {hv} 分居首。它需要高负荷。另有 {timely[0]-len(points)} 格按时可试，但没有同口径评分，仍可保留资源。",
     calc=siteCalc,when="原题，均衡，试用高负荷上限，比较四点"),
 "order":card("T1","review","observation",["t.order"],
     f"{clock(raw['t.order']['at'][0])}，红方向（{order['cell'][0]},{order['cell'][1]}）下达建造令。是否开工或建成，现有记录无法确认。",
     min=raw["t.order"]["at"],ask="原局选了哪里？"),
 "cap":card("T1","review","rule",siteRefs,
     f"C 的要求超过这次设定的中负荷上限。均衡目标下，四点中能承担的方案以 {mid}的 {mv} 分最高。",
     calc=siteCalc,when="原题，均衡，试用中负荷上限，个人四点表",ask="为什么不选分数更高的 C？"),
 "growth":card("T1","review","rule",siteRefs,
     f"发展一项占 {L['weights_pct']['growth'][3]}% 时，{growth}得 {gv} 分，在这四点中居首。",
     calc=siteCalc,when="原题，发展优先，四点价值表"),
 "delay":card("T1","branch","hypothesis",siteRefs,
     f"假设 12:05 才开始，原先刚好按时的 {timely[0]-timely[1]} 格都会迟 1 秒，按时格从 {timely[0]} 减到 {timely[1]}。原教学分在这个条件下失效。",
     when="E01，T.delay",ask="晚一秒开动有什么代价？"),
 "time":card("T2","review","rule",["t.check"],
     f"到 {clock(t['due_ms'])} 还剩 {budget} 秒。核查用 {probe} 秒，下令用 {issue} 秒，切换最多可用 {slack[0]//1000} 秒。人员和预算仍待确认。",
     calc=["options.bench.T2","evaluation.V3"],when="原题，切换 0 秒"),
 "seen":card("T2","review","observation",["t.seen"],
     f"{clock(raw['t.seen']['at'][0])} 看到（{seen['cell'][0]},{seen['cell'][1]}）当时无人。这一眼无法确定另一处的情况或五人的去向。",
     min=raw["t.seen"]["at"],when="人数为零",ask="查到的地方还有人吗？",contextRefs=D["T2"]["read"]),
 "switch":card("T2","branch","hypothesis",["t.check"],
     f"按这个假设，{probe}＋{issue}＋{extra}＝{probe+issue+extra} 秒，会晚 {-slack[-1]//1000} 秒。先保留。改查近点前，要重新核实所需时间。",
     when="E02，T.switch",ask="切换要 3 秒还来得及吗？")}
check("cards",f["cards"],expectedCards)
for k,c in f["cards"].items():
    b=c["base"]
    refs=set(c["refs"]+c.get("contextRefs",[]))
    if c["kind"]=="observation":
        at=c["min"]
        assert not refs<=set(projected(b,review=True,at=[at[0],at[1]-1]))
        assert refs<=set(projected(b,review=True,at=at))
    else:
        assert refs<=set(projected(b))
    for key in c:
        missing=cp(c)
        del missing[key]
        assert not same(missing,expectedCards[k])
print("gate/cards/edge",len(f["cards"]),len(g["branch"]),edge["basePolarity"],edge["altPolarity"])
# 增量沿已登记依赖传播。独立全算从原始字段重组答案，不用增量函数。
s=f["sup"]
assert set(s)=={"scope","rows","editions","columns","definitions","plans","expect"}
check("sup.scope",s["scope"],dict(space="核验",principal="演算甲",seat="independent",purpose="特征复算",
      rules="lab",snapshot="S-wood",subject="store#1",track="ledger",window=[[1000,1],[1001,0]],end="exclusive",
      coverage="列明的 wood、aux、tag、extra 字段完整。yield 未采集。",precision="有理数，无取整"))
left,right=s["scope"]["window"]
check("sup.rows",s["rows"],dict(w=dict(at=left,wood=90,unit="木材单位"),
      a=dict(at=left,aux=4,unit="项"),u=dict(at=left,tag="未分类样本",unit="条")))
for key,row in s["rows"].items(): assert left<=row["at"]<right,key
expectedEditions=[dict(report=f"R{i}",ratioRev=f"r{d}",denominator=d) for i,d in enumerate((30,50),1)]
check("sup.editions",s["editions"],expectedEditions)
check("sup.columns",s["columns"],"key inputs priority role unit field operator class".split())
# 固定算题的独立算子清单。按角色核全部有向输入，不能仅凭受影响键数判定。
catalog=[
    ["ratio",["w","divisor"],"P0","primary","1","wood","divide","known"],
    ["low",["ratio"],"P4","check","次","wood","lt2","known"],
    ["high",["ratio"],"P1","secondary","次","wood","ge2","known"],
    ["judge",["low","high"],"P1","primary","布尔","wood","under2","known"],
    ["detail",["judge"],"P3","secondary","布尔","wood","copy","known"],
    ["aux",["a"],"P4","secondary","项","aux","identity","known"],
    ["uncat",["u"],"P3","check","条","tag","count","unclassified"],
    ["missing",["yield"],"P2","check","项","yield","noCoverage","unknown"],
    ["empty",["extra"],"P4","check","次","extra","scan","known"]]
check("sup.definitions",s["definitions"],catalog)
check("sup.plans",s["plans"],dict(program=[x[0] for x in catalog],details="program",modelInput="program",AR="program"))
defs={k:r for k,*r in s["definitions"]}
assert len(defs)==len(s["definitions"])==9
def closure(key,D):
    changed={key}
    result=[]
    for k,(deps,*_) in D.items():
        if changed.intersection(deps):
            result.append(k)
            changed.add(k)
    return result
work=closure("divisor",defs)
assert work==s["expect"]["work"]==["ratio","low","high","judge","detail"]
assert sorted(set(defs)-set(work))==sorted(s["expect"]["reuse"])
def full(div,extra=None):
    covered={k:v for k,v in s["rows"].items() if left<=v["at"]<right}
    w=covered["w"]["wood"]
    under=w<2*div
    hits=[k for k,r in (extra or {}).items() if left<=r["at"]<right and "extra" in r]
    return dict(ratio=str(Q(w,div)),low=["w"] if under else [],high=[] if under else ["w"],
                judge=under,detail=under,aux=covered["a"]["aux"],uncat=sum("tag" in row for row in covered.values()),
                missing="unknown",empty=hits)
r1=full(30)
before=cp(r1)
r2=cp(r1)
ops=dict(divide=lambda x,d:str(Q(x,d)),lt2=lambda x:["w"] if Q(x)<2 else [],
    ge2=lambda x:["w"] if Q(x)>=2 else [],under2=lambda lo,hi:bool(lo and not hi),copy=lambda x:x)
for k in work:
    deps,_,_,_,field,op,_=defs[k]
    inputs=dict(r2,divisor=s["editions"][1]["denominator"],w=s["rows"]["w"][field])
    r2[k]=ops[op](*(inputs[d] for d in deps))
check("sup.local",r2,full(50))
check("sup.immutable",r1,before)
insert=dict(source="v",field="extra",at=left,unit="项",value=1,work=closure("extra",defs),result=["v"])
check("sup.expect",s["expect"],dict(R1=full(30),R2=full(50),work=work,
      reuse=[k for k in defs if k not in work],onInsert=insert))
assert insert["work"]==["empty"]
check("insert",dict(r2,empty=["v"]),full(50,{"v":dict(at=left,extra=1)}))
check("outside",r2,full(50,{"v":dict(at=right,extra=1)}))
def first(keys,actual,expected):
    return next((k for k in keys if not same(actual.get(k),expected.get(k))),"none")
bad=cp(defs)
bad["low"][0]=[]
leak=closure("divisor",bad)
badRun={k:(r2 if k in leak else r1)[k] for k in defs}
assert first(defs,badRun,full(50))=="low"
assert first(defs,dict(r2,missing=0),full(50))=="missing"
assert first(defs,r2,full(50))=="none"
assert (work+["aux"])!=s["expect"]["work"]
print("SUP",r2,"missing subscription",first(defs,badRun,full(50)),"unchanged",r1==before)
# 两版按已核计划分别展开，独立目录用来构造对照。仍只核静态投影。
def expand(key,state,rev,reference=False):
    catalogDefs={k:r for k,*r in catalog} if reference else defs
    versions=expectedEditions if reference else s["editions"]
    deps,priority,role,unit,field,op,kind=catalogDefs[key]
    val=state[key]
    status="no_hit" if val==[] else ("unknown" if val=="unknown" else "known")
    source={"aux":["a"],"uncat":["u"],"missing":[],"empty":[]}.get(key,["w"])
    if key in ("low","high"): source=val
    version=next(v["ratioRev"] for v in versions if v["report"]==rev) if key in work else "1"
    edges=[state["low"],state["high"]] if key in ("judge","detail") else [[],[]]
    at=left if not source else s["rows"][source[0]]["at"]
    return dict(report=rev,key=key,definition=version,at=at,unit=unit,
      priority=priority,role=role,field=field,op=op,kind=kind,subject=s["scope"]["subject"],
      value=val,status=status,source=source,deps=deps,edges=edges,window=s["scope"]["window"])
def compare(rows,rev="R2"):
    div={"R1":30,"R2":50}[rev]
    expected={k:expand(k,full(div),rev,True) for k in defs}
    if set(rows)!=set(expected): return "keys"
    return first(defs,rows,expected)
def read_plan(k,rev="R2"):
    keys=s["plans"][k]
    if keys=="program": keys=s["plans"][keys]
    assert len(keys)==len(set(keys))
    return {item:expand(item,{"R1":r1,"R2":r2}[rev],rev) for item in keys}
for k in s["plans"]:
    assert compare(read_plan(k,"R1"),"R1")=="none"
    packet=read_plan(k)
    assert compare(packet)=="none"
    packet["low"]["report"]="R1"
    assert compare(packet)=="low"
    del packet["uncat"]
    assert compare(packet)=="keys"
ins=s["expect"]["onInsert"]
assert [ins["source"] for k in [ins] if k["field"]=="extra" and
        s["scope"]["window"][0]<=k["at"]<s["scope"]["window"][1]]==ins["result"]==["v"]
P0=f["provenanceProbe"]
assert set(P0)=={"scope","task","uses","negative","rebind"}
check("provenance.scope",P0["scope"],"独立 SUP 演练，原程序判断每版都可复读。旧模型原句只在原任务 R1 历史范围内可核。此为缩写判例，不给学员。")
check("provenance.negative",P0["negative"],dict(mode="live",id="sim2",at=[1000,0],source="a",
      unit="木材单位",version="r50",report="R2",input="ratio=1.8",support=[],counter=["high"]))
prevAux,newAux=[read_plan("program",v)["aux"] for v in ("R1","R2")]
check("rebind.equivalence",dict(prevAux,report="R2"),newAux)
expectedRebind={"from":prevAux["report"]+"/aux","to":newAux["report"]+"/aux",
    "definition":"aux@"+newAux["definition"],"field":newAux["source"][0]+"/"+newAux["field"],
    "value":newAux["value"],"status":newAux["status"],"unit":newAux["unit"],"newAttempts":[]}
check("provenance.rebind",P0["rebind"],expectedRebind)
R=f["route"]
assert set(R)=={"readCap","queryCap","retryCeilingPerRead","simulated","probe","arithmeticOnly"}
S=R["simulated"]
def discrepancy(task,sim,uses):
    # 核固定 R1 演练。按原值独算命题，不能把回包自身当作预期。
    row=s["rows"]["w"]
    edition=s["editions"][0]
    if (not same(row.get("at"),[1000,1]) or row.get("unit")!="木材单位"
            or not same(row.get("wood"),90) or not same(edition.get("denominator"),30)
            or edition.get("report")!="R1" or edition.get("ratioRev")!="r30"): return "source"
    ratio=Q(row["wood"],edition["denominator"])
    if not (ratio>=2 and str(ratio)==r1["ratio"] and r1["high"]==["w"] and not r1["low"]
            and defs["high"][5]=="ge2" and defs["low"][5]=="lt2" and defs["ratio"][3]=="1"
            and r1["judge"] is False): return "predicate"
    # 同一个 high 对 judge 为反证，对 sim1 原句为支持。
    expected=dict(id="sim1",mode="simulate",stage="preread",point="@all",lineage="test1",
        report=edition["report"],item="judge",source="w",feature="ratio",version=edition["ratioRev"],
        at=row["at"],unit="1",input="ratio="+str(ratio),assertion="比值大于等于 2",
        support=["high"],counter=[])
    if not isinstance(task,dict) or set(task)!=set(expected): return "task.keys"
    for key,value in expected.items():
        if not same(task[key],value): return "task."+key
    if not isinstance(sim,dict): return "sim"
    if set(sim)!={"route","promptRev","input","reply","attempts","distinctReads",
                 "requestBytes","replyBytes","localReuse"}: return "sim.keys"
    for key,value in dict(route="fixture-light@1",promptRev="p1",input=expected["input"],reply="ratio>=2").items():
        if sim.get(key)!=value: return "sim."+key
    # 先验整条尝试链，再允许引用。未知受理不能重发。确认受理且成功才能复用。
    attempts=sim.get("attempts")
    if not isinstance(attempts,list) or len(attempts)!=2: return "attempts.count"
    for i,row in enumerate(([0,1,"timeout","notAccepted"],[0,2,"ok","accepted"])):
        if not isinstance(attempts[i],list) or len(attempts[i])!=4: return "attempts.shape"
        for col,field in enumerate(("round","ordinal","result","acceptance")):
            if not same(attempts[i][col],row[col]): return "attempts.%d.%s"%(i+1,field)
    ref="%s/%d/%d"%(task["id"],attempts[1][0],attempts[1][1])
    if not same(uses,[["first","fresh",task["id"],ref,"judgeText"],
                      ["second","local",task["id"],ref,"detailText"]]): return "uses"
    metrics=dict(distinctReads=len({a[0] for a in attempts}),localReuse=sum(u[1]=="local" for u in uses),
        requestBytes=[len(sim["input"].encode())]*len(attempts),replyBytes=[None,len(sim["reply"].encode())])
    for key,value in metrics.items():
        if not same(sim.get(key),value): return "sim."+key
    return None
def valid(task):
    return discrepancy(task,f["route"]["simulated"],P0["uses"]) is None
assert valid(P0["task"]),discrepancy(P0["task"],S,P0["uses"])
for key,value in P0["negative"].items(): assert not valid(dict(P0["task"],**{key:value})),key
for key,value in dict(assertion="比值小于 2",point="other",stage="deep",lineage="test2",
                      feature="aux",item="detail").items():
    assert discrepancy(dict(P0["task"],**{key:value}),S,P0["uses"])=="task."+key
for key in P0["task"]:
    sample=cp(P0["task"])
    del sample[key]
    assert not valid(sample),key
for key,value in dict(input="ratio=4",reply="ratio<=2",route="other",promptRev="p2",
                      localReuse=2,distinctReads=True,requestBytes=[7,8],replyBytes=[0,8]).items():
    assert discrepancy(P0["task"],dict(S,**{key:value}),P0["uses"])=="sim."+key
attemptFaults=[
    (0,3,"uncertain","1.acceptance"),(0,3,"accepted","1.acceptance"),(0,2,"ok","1.result"),
    (1,3,"notAccepted","2.acceptance"),(1,3,"uncertain","2.acceptance"),(1,2,"refused","2.result"),
    (1,2,"timeout","2.result"),(1,2,"cancelled","2.result"),(1,2,"invalid","2.result"),
    (1,0,1,"2.round"),(1,1,1,"2.ordinal"),(1,1,2.0,"2.ordinal")]
for i,col,value,reason in attemptFaults:
    sample=cp(S)
    sample["attempts"][i][col]=value
    assert discrepancy(P0["task"],sample,P0["uses"])=="attempts."+reason,reason
for attempts in ([],S["attempts"][:1],S["attempts"]*2,list(reversed(S["attempts"]))):
    assert discrepancy(P0["task"],dict(S,attempts=attempts),P0["uses"]).startswith("attempts.")
for i,col,value in [(0,3,"sim1/0/1"),(1,3,"sim1/0/1"),(1,2,"sim2"),(1,1,"fresh"),(1,4,"judgeText")]:
    sample=cp(P0["uses"])
    sample[i][col]=value
    assert discrepancy(P0["task"],S,sample)=="uses"
print("sim1 rejected: task.assertion, sim.reply, attempts.2.acceptance, attempts.2.result, uses")
assert [x[1] for x in P0["uses"]]==["fresh","local"]
assert set(x[3] for x in P0["uses"])=={"sim1/0/2"}
assert r1["aux"]==r2["aux"]==P0["rebind"]["value"] and not P0["rebind"]["newAttempts"]
print("projections",len(s["plans"]),"rejected",len(P0["negative"]),"attemptRefs",len(set(x[3] for x in P0["uses"])))
# 路由算题与模拟字节分开核。
check("route.caps",[R["readCap"],R["queryCap"],R["retryCeilingPerRead"]],[3,2,1])
check("route.probe",R["probe"],[
    ["initial","gapChangesDecision","conflictChangesDecision","deepAgain",3,2,"stop"],
    ["initial","unchanged","stop","stop",1,1,"stop"],
    ["initial","unknownAcceptance","stop","stop",1,0,"hold"]])
for _,a,b,c,n,m,h in R["probe"]:
    reads,queries,status=1,0,"stop"
    for event in (a,b,c):
        if event=="unknownAcceptance":
            status="hold"
            break
        if event=="stop" or queries>=2: break
        queries+=1
        if event=="unchanged": break
        reads+=1
    assert (reads,queries,status)==(n,m,h)
assert [len(S["input"].encode())]*2==S["requestBytes"]
assert [None,len(S["reply"].encode())]==S["replyBytes"]
assert len(set(x[0] for x in S["attempts"]))==S["distinctReads"]==1
assert S["attempts"][0][-1]=="notAccepted" and S["localReuse"]==1
P=R["arithmeticOnly"]
paper=dict(unit="虚拟计价单位/千单位用量",rates=dict(input=2,cached=1,output=5),
    maximum=dict(input=2000,output=400),receipt=dict(input=1500,cached=500,output=300,reasoningIncluded=100),
    reserve=6,calculated="4",doubleCountWrong="4.5",currency="无",billed="未验")
check("paper",P,paper)
assert discrepancy(P0["task"],dict(S,billed=1),P0["uses"])=="sim.keys"
assert not same(dict(P,billed=4),paper)
p,t,lim=P["rates"],P["receipt"],P["maximum"]
assert 0<=t["cached"]<=t["input"]<=lim["input"] and 0<=t["reasoningIncluded"]<=t["output"]<=lim["output"]
hold=Q(lim["input"]*p["input"]+lim["output"]*p["output"],1000)
amount=Q((t["input"]-t["cached"])*p["input"]+t["cached"]*p["cached"]+t["output"]*p["output"],1000)
wrong=amount+Q(t["reasoningIncluded"]*p["output"],1000)
assert hold==P["reserve"]==6 and amount==Q(P["calculated"])==4 and wrong==Q(P["doubleCountWrong"])==Q(9,2)
print("sim bytes",S["requestBytes"],S["replyBytes"],"paper",hold,amount,wrong)
```

## 首差与本次实值

首次执行在 projected 读取 T.gap 的 coverage/orders/complete 时发生 KeyError 'orders'，位置为原算器第 31 行。原因是把后验覆盖变更当成原行路径。已将这一个字段从答前原行取值操作中分开，保留 T.gap 整例。后验无令必须有完整覆盖的判定仍按 A、C。修订并补入四端投影与任务错配负控后，从头执行上方命令，退出码 0。JSON 重键检查和本文及正文的相对目标文件存在性检查通过。

|编号|本次读数|实际判错位置或边界|
|---|---|---|
|N01|T1 六个变体仍为 t.crew、t.grid、t.signal、t.stock。T2 两个变体仍为 t.check、t.leave。T.switch 改可读值有差|仅核前缀和 10 张卡的合法来源范围。答前固定释义两条，未测浏览器通道|
|N02、N04|G 四项逐一关闭均拦住。旧请求到有效期右端拒绝。B.branch 八字段逐项换代与 pathRev、stateRev 过期均拒旧答。按时格 48、42，余量 2000、0、−1000 毫秒|以独立当前绑定做相等性和到期检查，未做服务事务、并发、界面清场或真实撤权|
|N03|（5,1）人数 0、3 对同一主张分别为 counter、support。错组及三条无关来源均拒。A 比 C 早 2000 毫秒。A～D 均衡值 80、91、95、84，发展值 77.7、87.5、90.15、93.25|演练的模式、任务、时刻、原行、单位、版本、报告、输入、支持、反证十项逐一篡改均拒，两处展示同一尝试|
|N05|九键对比无差。ratio=9/5，low=[w]，high 为空，judge、detail 为真。重算五项，另四项复用。插入 v 仅影响 empty。旧值表未变|删订阅首差 low，缺测写零首差 missing，无关 aux 多算在工作清单即失败。静态四端按共同字典投影，旧引用首差 low，漏未分类报 keys。只独立复算数值及影响集合，未独立重建生产摘要、持久引用和真实查询器|
|N06|三组路线依次为 3 读 2 轮停止、1 读 1 轮停止、1 次发起后待核。模拟入文 7、7 字节，回文未知、8 字节。纸面预留 6、试算 4，重复计推理误得 4.5|仅核计数、回执样文和互斥计价，未发真实或模拟网络请求。真实费用、重试、取消、账单和模型效果未验|

**留给独审。** 用独立原行逐句反查，同一许可换将来，再换可见条件。另试过期和撤分支时恰好有旧文返回、原任务用途错配、低优先级和空窗删边。作者记录不代替 T015 联审、H 的实走记录或真实环境验收。

## 第四批退回修复 · N03、N06

退回前本文件 SHA-256 为 `32dfdf2ff3f5ac925ba7ca7634d55d3c80741db7e2da4d5a4d382d62ae149909`。上节原始实值按旧范围保留。核验输入 [commentary.json](../contracts/commentary.json) 的 SHA-256 为 `d19fda3107ef101763bfe3253dd996db5788df3364fdf97e13807e024a86efad`。只改本页复算器与记录，沿用原契约、原题和原验收判据。

**复现办法。** 对上方算器加载的合同或观测逐项作内存副本，每次只改表中一个字段，重跑再恢复。正常输入直接运行本页命令即逐项执行这些负控。若把变体当作基准整包输入，预期会指出第一处不符。缺测时单条判定仍应正常返回 unknown，整包基准中的“0 人构成反证”不再成立。

|变体|原算器实值|修订后首差或返回|
|---|---|---|
|sim1 的 assertion 改为“比值小于 2”，其余不动|误过|task.assertion。按原行 90÷30＝3 复核，high 支持原句“比值大于等于 2”，反驳 judge|
|第 2 次尝试 acceptance 改为 notAccepted，保留 ok|误过|attempts.2.acceptance。没有可用的 sim1/0/2，两处使用均撤|
|仅将原回复改为等长的 ratio<=2，或仅将第 2 次结果改为 refused|两次均误过|分别为 sim.reply、attempts.2.result|
|仅将观测主张改成“（5,1）在 772000/1 无人”|误过|原命题身份不符，返回 reject|
|删 t.seen.data.people，保留时刻、可见位置与观测身份|KeyError 'people'|返回 unknown。显式空值也为 unknown，不能给“当时无人”的句子提供依据|

**相邻故障。** 按轮号、尝试序号、结果、受理状态核首笔及重试。首笔已受理或受理未明、第二笔受理未明、拒答、取消、超时、坏结果、错轮、重复号、缺笔、超次数和倒序均不能支持既有的成功回执。两处引用须逐一核任务、尝试、展示对象和使用方式。另将两笔尝试的 8 个字段逐个置空，逐项替换两处使用的 10 个字段，全部拒绝，恢复原件后再次通过。观测为 0 返回 counter，1 或 3 返回 support。负数、布尔、非整数、字符串、越界值、错格、错事件或错题权均拒收。

**复验范围。** 从头运行本页完整命令退出码 0。原有 6＋2 个答前变体、10 卡、分支八字段、48→42、余量 2000／0／−1000 毫秒、九键与四端静态投影、三组限轮和纸面 6／4／4.5 仍满足原判据。核的是固定合成回执的有效性和给定观测的极性。未验证真实服务的接收、撤回、账务或页面交互，独立复验另记。

## 第四批再次退回 · 授权、展示、证据与账务

上次自查文件 SHA-256 为 `06b376e1b43d48223f8acf64c745162e3c95dee76f177c606f5b9145cde6d020`。保留上述原记录及未验项。只加强本页对**固定样例**的校验。上方命令从原题、规则、同版授权与局部记录计算预期显示，再逐字段比较。题文、拒答句、算子清单和参考输入按本版固定，其他练习不继承这套固定值。

|复验组|只改一项时的首差与依据|
|---|---|
|题与授权|checkReview 的 base 改为 T1、action 改为 derive、requires 清空、siteReview.lesson 改为 three，均在 grant 对应项拒绝。核 T1、T2 题版与轨道、G 锁答示例的 learner、attempt_key、round 和原回执。另授后才按新投影放行。发回的 branch.edit=true 与当前 1 即使数值比较相等，类型仍不同，拒绝呈现|
|十卡与两条反证|删 order.min 或 seen.min 首差为该卡 min，另核同刻前一组尚不可读。pre1 改为“应选C”、改引 t.crew、site.calc 引 t.hidden、delay 伪装为 review、改固定拒答句、删 seen 的上下文或偷换追问均拒。四点及时间文案从格图、上限、权重和时限复算。edges.two.derivation 改成 t.hidden 时拒绝，原表必须先含四项冻结依据，再依次引 D 的 C、A 行。核排除证据全集|
|SUP-05|R2.report 改 R1、ratioRev 改 r30 各自触发版本差。aux 移到右端 1001/0 失去窗口依据。ratio 变乘法、judge 改 over2 或漏 high、detail 跳过 judge 均在定义对应列失败。即使影响集合相同也须验证父项与算子。四个静态投影均对 R1、R2 验九键。重绑先比未变业务列，再验 from、to、原行、定义、值、单位、状态及无新增尝试。to 改 R1/aux 时差在 provenance.rebind.to|
|演练与纸面账|模拟多带 billed=1 触发 sim.keys，纸面 billed 改成 4 触发 paper.billed。虚价币种、计量含项、三组事件顺序与费用上限单独再核。纸面算得 4 不能替代外账|

**实值。** 首轮在旧算器的内存副本上复现 16 个字段误过，另复现 edit=true 被接纳。修订后同一批 17 项、补充的 12 项授权与关系变更均被拒绝。再按下列命令逐个改动 480 个样例叶值。首次 479 个被拒，provenanceProbe.scope 的说明变更曾漏检。补核演练用途与历史展示范围后全量重跑，10 组各拒绝 35、93、29、162、47、57、22、18、9、8 项，总计 480。无非断言异常。恢复基准，前述 N01～N06 原算例及上一轮反例全量复跑退出码 0。

**逐字段复算。** 仍在本功能目录运行。每次只替换内存中的一个样例叶值。非空文本加一个字符、整数加一、布尔翻转、空数组改为非空、空值改为零。每项应触发合同断言，异常退出和误过均阻断。此数只覆盖列出的十组静态样例，不能据此推断其他输入、生产接口或浏览器表现。

```sh
python3 -B - <<'PY'
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
from copy import copy
s=Path("reviews/self-F.md").read_text().split("```python\n")[1].split("\n```")[0]
base={}
with redirect_stdout(StringIO()): exec(compile(s,"baseline","exec"),base)
data={k:base["load"](k) for k in list(base["files"].values())+["commentary"]}
code=compile(s.replace('f=load("commentary")','load=variant\nf=load("commentary")',1),"single-change","exec")
def change(x,path,new):
    if not path: return new
    y=copy(x)
    y[path[0]]=change(x[path[0]],path[1:],new)
    return y
def cases(x,path):
    if isinstance(x,(list,dict)) and x:
        for key in (range(len(x)) if isinstance(x,list) else x):
            yield from cases(x[key],path+[key])
    else:
        yield path,(x+"#" if type(x)==str else not x if type(x)==bool else x+1 if type(x)==int
                    else ["invalid"] if x==[] else 0)
topics={"commentary":["gates","cards","edges","sup","provenanceProbe","route"],
        "fixtures":["inputs/T1","inputs/T2","additionalGrants/siteReview","additionalGrants/checkReview"]}
total=0
for source,groups in topics.items():
    for group in groups:
        subtree=data[source]
        for key in group.split("/"): subtree=subtree[key]
        n=0
        for path,value in cases(subtree,group.split("/")):
            def variant(name):
                return change(data[name],path,value) if name==source else data[name]
            try:
                with redirect_stdout(StringIO()): exec(code,{"variant":variant})
            except AssertionError: n+=1
            else: raise AssertionError(("unexpected pass",source,path))
        print(group,n)
        total+=n
assert total==480
print("rejected",total)
PY
```
