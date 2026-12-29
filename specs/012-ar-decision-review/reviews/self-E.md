# 16E 作者自查 · 012 r3 · T012、T015

对照 [V2.1 F46](../../../docs/delivery/v2.1.md#f46)、[A6、B2 与 B3 消费](../../../archive/decisions/v2.1/verification.md)、[多线沙盘](../../../docs/product/DECISION-LAB.md)及 [FR-008](../spec.md)。本项先定负控，再写[分支流程](../branches.md)和[逻辑契约](../contracts/branches.json)。仅测设计及合成输入。独立复审与原型另验。

## 核前约定

|组|正向目标|单项变动与应拒结果|
|---|---|---|
|E01|首题从四条独立前缀行试 A～D，四个根各余 20，保留余 80。C 上移晚 1 秒，另一根与原局不动|改后续命令、第二问、遮挡格内物体不改可见判断。延迟 1 秒应从 48 变 42，撤旧分。C 与 B 同时起动拒绝，哪怕放宽预算仍争同一工人|
|E02|次题只算时间，切线 0、2、3 秒依次余 2、0、−1 秒|改全图与后效不影响计算。不得带入首题账本、承诺人手或把一次观察当全图|
|E03|独立 V5 跟两种选择、三项策略。收到加延迟恰及 11000 才可响应|10999 动作过早，延迟加 1 则错过。无收报证据与确认无信号分开。未知同刻顺序改变结果时保留多解|
|E04|独立 B3 两个 60 互斥各余 20，同一前缀并行超 40。次项改 20 后恰余 0。两路等价汇合可分别撤销|故意加余额得 40，应为 20。环、孤点、跨源、跨版、换行、同队换席、根差 1 ms、同刻异组、以晚窗重置均拒。等余额异记忆也不汇合|
|E05|三线逐项核所有组合，前线与本家完整、侧面等候可行|钱和人同时够仍须查观察员。延后要计赶路，未到账不可用，超窗不自动放行|
|E06|分主体核预约、转支、释放、退款、损失、到账、转移。逐步回读余额|重复支出、超额退款、转移单边、无据退款、同刻争用不得提交，不可动用别人库存|
|E07|同版复制、编辑、撤销、由每个父恢复。已确认、已揭晓且获准才发布|首答缺回执、分支修订、题次变化、旧响应、撤权、过期、读旧根、冷恢复失败均不得交付。旧回执不能清掉新结果|

## 复跑

项目根执行，Python 3 标准库、开启断言。先复用 [T003](../proof/preflight.md) 生成受限信息，再对当时投影和各独立试题分开演算。E07 在独立变量空间运行同版 [G](self-G.md) 原命令并直接取其发放判定，故下方命令会额外打印 T003 与 G 的核验结果。脚本是这些有限反例的参考计算，采用内存状态。D 的表与本题 expect 只用来核对输出。

```sh
python3 -B - <<'PY'
from pathlib import Path
root=Path("specs/012-ar-decision-review")
for name in ("proof/preflight.md","reviews/self-E.md"):
    src=(root/name).read_text().split(chr(96)*3+"python\n",1)[1].split("\n"+chr(96)*3,1)[0]
    exec(compile(src,name,"exec"))
PY
```

```python
from itertools import product
from datetime import timezone
assert __debug__
def numE(x):
    return type(x) is int and 0<=x<2**53
def keyE(x):
    return type(x) is str and bool(x.strip())
def exactE(x,y):
    if type(x) is not type(y): return False
    if type(x) is dict:
        return x.keys()==y.keys() and all(keyE(k) and exactE(v,y[k]) for k,v in x.items())
    if type(x) in (tuple,list):
        return len(x)==len(y) and all(exactE(a,b) for a,b in zip(x,y))
    return type(x) in (int,str,bool,type(None)) and x==y
def uniqueE(pairs):
    assert len(pairs)==len(dict(pairs))
    return dict(pairs)
def readE(s):
    return json.loads((root/"contracts"/(s+".json")).read_text(),object_pairs_hook=uniqueE)
def sig(v):
    return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
e=readE("branches")
be,ex=e["bench"],e["expect"]
for key,name in zip(("A","B","C","D","V","G","fixtures"),
                    ("decisions","overlays","opportunities","options","evaluation","training","fixtures")):
    item=readE(name)
    assert e["uses"][key]==item.get("schema",item.get("edition"))
assert exactE(readE("options")["revision"],2) and exactE(e["uses"]["Drevision"],2)
assert e["schema"]=="012-r3/16E/1" and exactE(readE("training")["revision"],2)
badN=(True,False,None,"1",1.0,-1,2**53,[],{})
assert grid(base["T1"]) is not None and grid(cases["T.delay"]) is not None
assert exactE([checkSlack(base["T2"]),checkSlack(cases["T.switchExact"]),checkSlack(cases["T.switch"])],[2000,0,-1000])
def visible(a):
    return {k:d for at,k,d in view(a)}
for code in ("E01","E02"):
    j=be[code]
    source=load(j["input"])
    grant=j["review"]
    ok={k:True for k in pack["additionalGrants"][grant]["requires"]}
    assert set(visible(source))==set(j["rootRows"])
    assert set(visible(issue(source,grant,ok)))==set(j["rootRows"]+j["comparison"])
    for key in ok: assert issue(source,grant,{**ok,key:False}) is None
    for variant in j["unchanged"]:
        assert not exactE(cases[variant]["rows"],source["rows"]) and exactE(view(cases[variant]),view(source))
j,x=be["E01"],ex["E01"]
first=load("T1")
late=patch({"base":"T1","set":j["laterOnly"]})
assert visible(issue(first,"siteReview",ok))==visible(issue(late,"siteReview",ok))
g,q,worker,cash=(visible(first)[k] for k in ("t.grid","t.signal","t.crew","t.stock"))
start=first["input"]["terms"]["start_ms"]
assert exactE([worker["object"],worker["free_ms"],worker["owner"],start], [[-7,1],724000,"red",724000])
assert exactE(cash,dict(stock=100,locked=20,cost=60,unit="教学单位")) and q["allow_equal"] is True
cells=set(product(*map(range,g["size"])))
origin=tuple(worker["cell"])
dist={origin:0}
queue=deque(dist)
while queue:
    u,v=queue.popleft()
    for dx,dy in g["moves"]:
        z=u+dx,v+dy
        if z not in dist and z in cells and list(z) not in g["blocked"]:
            dist[z]=dist[u,v]+1
            queue.append(z)
duration={z:n*g["step_ms"]+g["prepare_ms"]+g["build_ms"] for z,n in dist.items()
          if z!=origin and list(z) not in g["jobs"]}
free=cash["stock"]-cash["locked"]
siteBindings=deepcopy([g,q,worker,cash])
def propose(z,t,covered=False,occupied=False):
    if type(z) is not tuple or len(z)!=2 or not all(map(numE,z)) or not numE(t) or t<start: return "fail"
    if not exactE([g,q,worker,cash],siteBindings) or type(covered) is not bool: return "fail"
    if z not in duration or t+duration[z]>q["due_ms"]: return "fail"
    if covered: return "unknown"
    if type(occupied) is not bool: return "unknown"
    if occupied: return "fail"
    return dict(at=t,actor=deepcopy(worker["object"]),finish=t+duration[z],left=free-cash["cost"],target=z)
def zone(z):
    return {(a,b) for a,b in cells if abs(a-z[0])+abs(b-z[1])<=g["radius_L1"]}
roots={k:propose(tuple(t["cell"]),start) for k,t in pack["lesson"]["sites"]["table"].items()}
old=sig([first,roots])
assert list(roots)==x["sites"] and free==x["hold"]
assert [r["left"] for r in roots.values()]==x["remaining"]
assert [r["finish"] for r in roots.values()]==x["finish_ms"]
times=[start,cases[j["delay"]]["input"]["terms"]["start_ms"]]
assert [sum(t+n<=q["due_ms"] for n in duration.values()) for t in times]==x["timely"]
c,b=roots[j["moveFrom"]],roots["B"]
m=propose(tuple(j["move"]),start)
assert m["finish"]==x["move_ms"] and m["target"] not in [r["target"] for r in roots.values()]
zc,zm=zone(c["target"]),zone(m["target"])
assert [len(zc-zm),len(zm-zc)]==x["areaChanges"]
assert [propose(m["target"],start,True,i) for i in j["occluded"]["occupants"]]==[x["occluded"]]*2
assert propose(m["target"],start,False,True)=="fail" and propose((6,3),start)=="fail"
def parallel(left,right,budget):
    if not numE(budget): return False
    for r in (left,right):
        if type(r) is not dict or not exactE(r,propose(r.get("target"),r.get("at"))): return False
    sameActor=exactE(left["actor"],right["actor"])
    overlap=max(left["at"],right["at"])<min(left["finish"],right["finish"])
    return not (sameActor and overlap) and budget>=cash["cost"]*2
assert not any(parallel(c,b,k) for k in (free,200))
assert not parallel(dict(c,actor=[-7,2]),b,200) and not parallel(dict(c,finish=start),b,200)
assert propose((True,2),start)=="fail" and propose(m["target"],start-1)=="fail"
cond=j["conditional"]
def check(cue,ms):
    if cue not in ("confirmed","clear","unknown") or not numE(ms): return "pause"
    if cue=="unknown": return "pause"
    done=cond["holdUntil_ms"]+(ms if cue=="confirmed" else 0)+duration[c["target"]]
    return done if numE(done) else "pause"
end=[check("confirmed",d) for d in cond["dutyAtStartCell_ms"]]
assert end==x["conditional"]["confirmed"] and end[0]==q["due_ms"]<end[1]
assert [check(k,0) for k in cond["cue"][1:]]==[x["conditional"]["clear"],"pause"]
assert sig([first,roots])==old
print("E01",len(duration),x["timely"],m["finish"],end,"original+roots",old[:12])

j,x=be["E02"],ex["E02"]
t2=load("T2")
checkData=visible(t2)["t.check"]
bound2=deepcopy(checkData)
def slack(switch):
    if not numE(switch) or not exactE(checkData,bound2) or view(t2) is None: return None
    end=t2["input"]["terms"]["start_ms"]+checkData["check_ms"]+checkData["issue_ms"]+switch
    return checkData["due_ms"]-end if numE(end) else None
assert all(slack(t) is None and check("confirmed",t)=="pause" for t in badN)
margin=list(map(slack,j["switch_ms"]))
assert margin==x["slack_ms"] and checkData["observerAvailable"]==checkData["newBudget"]=="unknown"
assert ["fail" if n<0 else "unknown" for n in margin]==x["attempt"] and x["claim"] is False
assert visible(cases["T.switch"])["t.check"]["switch_ms"]==3000 and slack(3000)==-1000
assert visible(issue(t2,j["review"],ok))["t.seen"]["people"]==0
print("E02",margin)

j,x=be["E03"],ex["E03"]
v5=readE("evaluation")["bench"]["V5"]
methods3=deepcopy(v5["methods"])
assert exactE(v5["signal"],dict(event="approach",received_ms=8000,delay_ms=3000,slot_ms=11000,capacity=1,route=True))
assert exactE(v5["policies"],["stay","avoid","counter"])
def reactions(method,signal,at):
    reject=["reject"]*3
    if not numE(at) or not any(exactE(method,m) for m in methods3.values()): return reject
    if signal!="confirmedNone":
        if type(signal) is not dict or signal.get("event")!="approach" or not set(signal)<=set(v5["signal"]): return reject
        if any(signal.get(k) is not None and not numE(signal[k]) for k in ("received_ms","delay_ms","slot_ms","capacity")): return reject
        if signal.get("route") is not None and type(signal["route"]) is not bool: return reject
        if signal.get("slot_ms") not in (None,11000): return reject
        if all(signal.get(k) is not None for k in ("received_ms","delay_ms")) and not numE(signal["received_ms"]+signal["delay_ms"]): return reject
    out=[]
    for policy in v5["policies"]:
        if policy=="stay" or method["trigger"]=="none" or signal=="confirmedNone": value="stay"
        elif any(signal.get(k) is None for k in ("received_ms","delay_ms","route","capacity","slot_ms")): value="unknown"
        elif not signal["route"] or not signal["capacity"]: value="stay"
        elif signal["received_ms"]+signal["delay_ms"]>signal["slot_ms"]: value="stay"
        elif at!=signal["slot_ms"] or at<signal["received_ms"]+signal["delay_ms"]: value="reject"
        else: value=policy
        out.append(value)
    return out
s3=v5["signal"]
at=s3["slot_ms"]
p3=v5["methods"]["P"]
for k,method in v5["methods"].items():
    assert reactions(method,s3,at)==x[k]
for t in (j["preReceipt_ms"],v5["tests"]["earlyAct_ms"]):
    assert reactions(p3,s3,t)[1:]==[x["early"]]*2
for s in (j["noSignal"],dict(s3,delay_ms=v5["tests"]["lateDelay_ms"])):
    assert reactions(p3,s,at)==x["late"]
for key in j["unknown"]:
    assert reactions(p3,dict(s3,**{key:None}),at)[1:]==[x["missing"]]*2
wrong3=[("route",1),("route",0),("slot_ms",11000.0),("slot_ms",10999),("event","other")]
wrong3.extend((k,v) for k in ("capacity","received_ms","delay_ms","slot_ms") for v in badN if v is not None)
for k,v in wrong3: assert reactions(p3,dict(s3,**{k:v}),at)==["reject"]*3
assert all(reactions(p3,s3,t)==["reject"]*3 for t in (*badN,11000.0))
assert reactions(p3,dict(s3,route=False),at)==["stay"]*3
assert reactions(p3,dict(s3,capacity=0),at)==["stay"]*3
rows=[v5["rows"]["P."+r] for r in reactions(p3,s3,at)]
assert [r.get("workFrom_ms",at+r.get("resumeAfter_ms",0)) for r in rows]==x["Pwork_ms"]
assert [r["returned"] for r in rows]==x["Pkit"]
print("E03",x["K"],x["P"],x["Pwork_ms"])

j,x=be["E04"],ex["E04"]
p4=pack["lesson"]["parallel"]
src=j["base"]
event=j["plan"]
assert exactE(src,dict(match="budget",facts="bf1",source="u",revision=1,rules="cash-1",build="lesson-1",
    domain="solo",seat="red",team="A",owner="red",inventory="stock.1",ledgerRev="r1",at=[1000,1],prefix="P"))
assert exactE([p4["stock"],p4["locked"],p4["branches"],p4["replaceSecond"]],[100,20,[60,60],20])
assert exactE([event[k] for k in ("prefix","roots","operation","at","replace","settleAt","targets")],
              ["P",["L","R"],["l","r"],[1100,1],"r2",[1200,1],[[1,1],[2,1]]])
bound4,plan4,cash4=deepcopy((src,event,p4))
claims4=dict(zip(plan4["operation"]+[plan4["replace"]],cash4["branches"]+[cash4["replaceSecond"]]))
def graph(edges):
    if type(edges) is not list or any(type(edge) not in (list,tuple) or len(edge)!=2 or
                                     not all(map(keyE,edge)) for edge in edges): return False
    nodes={t for edge in edges for t in edge}
    seen=set()
    while nodes:
        ready={t for t in nodes if all(a in seen for a,b in edges if b==t)}
        if not ready or (not seen and ready!={src["prefix"]}): return False
        seen.update(ready)
        nodes-=ready
    return seen!={src["prefix"]} and len(edges)==len(set(map(tuple,edges)))
assert graph([("P","L"),("P","R"),("L","M"),("R","M")])
assert not any(map(graph,j["invalidGraphs"]))
P={"base":deepcopy(src),"entries":{"P":p4["locked"]},"at":deepcopy(src["at"])}
prefix4=deepcopy(P)
def valid4():
    return exactE(src,bound4) and exactE(P,prefix4) and exactE(event,plan4) and exactE(p4,cash4)
def newRoot(operation,amount):
    if not valid4() or not keyE(operation) or not numE(amount) or claims4.get(operation)!=amount: return None
    return dict(deepcopy(prefix4),entries={**prefix4["entries"],operation:amount},at=deepcopy(plan4["at"]))
L,R=[newRoot(k,n) for k,n in zip(event["operation"],p4["branches"])]
small=newRoot(event["replace"],p4["replaceSecond"])
def validAt4(pt):
    # 题设只有两次状态变化。中间无事件的毫秒可定位到组 0。
    return validPoint(pt) and (pt in (plan4["at"],plan4["settleAt"]) or
            (plan4["at"][0]<pt[0]<=plan4["settleAt"][0] and pt[1]==0))
def claim4(path):
    if type(path) is not dict or set(path)!={"base","entries","at"}: return None
    if not valid4() or not exactE(path["base"],bound4) or not validAt4(path["at"]): return None
    for op,amount in claims4.items():
        if exactE(path["entries"],{**prefix4["entries"],op:amount}): return op
    return None
def left4(path):
    if not valid4() or (not exactE(path,prefix4) and claim4(path) is None): return None
    return cash4["stock"]-sum(path["entries"].values())
def future(path):
    if claim4(path) is None: return None
    # 预约一直有效至转支组。只抵达该毫秒而尚未读完该组时，仍须区分两条预约。
    holds=path["entries"] if path["at"]<plan4["settleAt"] else prefix4["entries"]
    return deepcopy(dict(clock=path["at"],available=left4(path),holds=holds))
def merge(a,b,how):
    if how not in ("equal","joint") or not valid4(): return "stale"
    if any(type(path) is not dict or not exactE(path.get("base"),bound4) or
           not validAt4(path.get("at")) for path in (a,b)) or not exactE(a["at"],b["at"]): return "stale"
    # 本题没有可扩展的额外状态。出现任何未建模依赖，均无资格合并。
    if "extra" in a or "extra" in b: return "different"
    oa,ob=claim4(a),claim4(b)
    if not oa or not ob or oa==ob: return "conflict"
    if how=="equal":
        return left4(a) if exactE(future(a),future(b)) else "different"
    if plan4["operation"][0] not in (oa,ob): return "conflict"   # R 与 R′ 互为替换
    book=deepcopy(a["entries"])
    for k,v in b["entries"].items():
        if k in book and book[k]!=v: return "conflict"
        book[k]=v
    n=cash4["stock"]-sum(book.values())
    return ("over",-n) if n<0 else n
old4=sig([P,L,R,small])
assert [left4(L),left4(R)]==x["exclusive"]
assert merge(L,R,"joint")==("over",x["over"])
assert merge(L,small,"joint")==x["jointAfterReplace"]
assert merge(L,R,"equal")=="different"
assert merge(L,dict(R,entries={"P":21,"r":60}),"joint")=="conflict"
assert event["settleAt"]==[1200,1]
for pos in ([1100,1],[1150,0],[1199,0],[1200,0]):
    beforeL,beforeR=[dict(path,at=pos) for path in (L,R)]
    assert [left4(beforeL),left4(beforeR)]==x["exclusive"]
    assert future(beforeL)["holds"]==L["entries"] and future(beforeR)["holds"]==R["entries"]
    assert merge(beforeL,beforeR,"equal")=="different"
Y,Z=[dict(path,at=event["settleAt"]) for path in (L,R)]
assert future(Y)["holds"]==future(Z)["holds"]==P["entries"]
assert merge(Y,Z,"equal")==x["equal"]
print("E04 settle",beforeL["at"],merge(beforeL,beforeR,"equal"),Y["at"],merge(Y,Z,"equal"))
assert left4(Y)+left4(Z)==x["wrongSum"]!=x["equal"]
assert [left4(node) for node in (L,small)]==x["undoToOtherOnly"]
for history in ([P,L,Y],[P,R,Z]):
    assert list(map(left4,history[::-1]))==[20,20,x["backToPrefix"]]
changes=list(j["mutate"].items())+[("at",cut) for cut in j["otherCuts"]]
for key,value in changes:
    wrong=dict(src,**{key:value})
    assert merge(Y,dict(Z,base=wrong),"equal")=="stale"
    assert merge(L,dict(small,base=wrong),"joint")=="stale"
for name in ("vision","policy","rng","queue","tasks","claims","pending","objects"):
    assert merge(Y,dict(Z,extra={name:1}),"equal")=="different"
assert merge(Y,dict(Z,at=[1200,0]),"equal")=="stale"
fault4=[("base",dict(src,**{k:v})) for k,v in
        [("revision",True),("revision",1.0),("owner",""),("ledgerRev",1),("at",[1000,True]),("at",[1000.0,1])]]
fault4.extend(("at",pt) for pt in ([1099,0],[1100,0],[1100,True],[1101,1],[1200,True],[1200,1.0],[1200,2],[1201,0],None))
fault4.extend(("entries",d) for d in ({"P":20},{"P":20,"r":60,"x":-60},{"r":60},{"P":20.0,"r":60},
        {"P":20,"r":59},{"P":20,"r":60.0},{"P":20,"r":True},{"P":20,"r":0},{"P":20,"r":-1},{"P":20,"r":2**53},None))
for k,v in fault4:
    for l,r,how in ((L,small,"joint"),(Y,Z,"equal")):
        bad=dict(r,**{k:v})
        assert claim4(bad) is None and left4(bad) is None
        for pair in ((l,bad),(bad,l),(dict(l,**{k:v}),bad)):
            assert merge(*pair,how) in ("stale","conflict")
assert merge(R,small,"joint")==merge(L,L,"joint")=="conflict"
assert merge(L,small,"other")=="stale"
assert all(newRoot("r",v) is None for v in (*badN,60.0,59))
for ms in range(1101,1201):
    a4,b4=(dict(path,at=[ms,0]) for path in (L,R))
    assert merge(a4,b4,"equal")=="different" and merge(a4,b4,"joint")==("over",40)
assert merge(Z,Y,"equal")==20 and merge(small,L,"joint")==0
assert sig([P,L,R,small])==old4
size=j["countsExample"]
n=size["perPlace"]**size["places"]
assert [n,n**size["sides"]]==x["combinations"]
print("E04",x["exclusive"],merge(L,R,"joint"),merge(L,small,"joint"),merge(Y,Z,"equal"),len(changes),"pairs",old4[:12])

j,x=be["E05"],ex["E05"]
pool=pack["lesson"]["three"]
assert exactE(j["watcher"],[9,1]) and j["lines"]==["front","home","side"]
assert exactE([pool["capacity"],pool["window_ms"],pool["income"]],[[120,6,1],30000,0])
assert all(numE(n) for k in j["lines"] for row in pool["options"][k] for n in row)
assert all(numE(j[k]) for k in ("travel_ms","sideDuration_ms","deadline_ms"))
total={}
for bits in product(range(2),repeat=3):
    demand=[pool["options"][k][i] for k,i in zip(j["lines"],bits)]
    total["".join(map(str,bits))]=list(map(sum,zip(*demand)))
accepted=[k for k,row in total.items() if all(u<=v for u,v in zip(row,pool["capacity"]))]
assert total==x and accepted==["001","011","101","111"]
ext=j["extension"]
assert exactE(ext,dict(case="100",allowArrival_ms=34000,finishBy_ms=64000,extraIncome=0,travelCost=0))
def slot5(released,travel,work,arriveBy,finishBy):
    if not all(map(numE,(released,travel,work,arriveBy,finishBy))) or not work: return False
    return released+travel<=arriveBy and released+travel+work<=finishBy
arrival=pool["window_ms"]+j["travel_ms"]
finish=arrival+j["sideDuration_ms"]
assert arrival==ext["allowArrival_ms"]>j["deadline_ms"] and finish==ext["finishBy_ms"]<finish+1
assert slot5(30000,4000,30000,34000,64000)
assert all(not slot5(30000,t,30000,34000,64000) for t in (*badN,4001))
assert pool["capacity"][0]-total[ext["case"]][0]==20
print("E05",accepted,arrival,finish)

j,x=be["E06"],ex["E06"]
assert exactE([j["owners"],j["initial"]],[["red","blue"],[100,15]])
# 仅此独立题。可信试验台明确本次允许的时点、动作、主体、单笔凭据金额与去向。
owners6,stock6=deepcopy((j["owners"],j["initial"]))
permit6={r[1]:deepcopy(r) for r in j["events"]}
assert len(permit6)==len(j["events"])==9 and list(permit6)==list("phsuflida")
def replay(log,allow=True):
    if type(log) is not list or not log or type(allow) is not bool: return None
    bal=dict(zip(owners6,stock6))
    held,paid,flight,seen={},{},{},set()
    rows,last=[], -1
    for record in log:
        if type(record) is not list or len(record)!=7: return None
        ms,key,owner,op,n,against,peer=record
        if not numE(ms) or not last<ms<=9 or not numE(n) or not n: return None
        if not all(map(keyE,(key,owner,op))) or owner not in bal or key in seen: return None
        if (key not in permit6 or (against is not None and not keyE(against))
            or (peer is not None and (not keyE(peer) or peer not in bal))): return None
        if (against is not None)!=(op in ("convert","release","refund","receive")): return None
        if (peer is not None)!=(op in ("dispatch","receive")): return None
        last=ms
        seen.add(key)
        origin=(owner,against)
        if op=="reserve": held[owner,key]=n
        elif op in ("convert","release"):
            if held.get(origin,0)<n: return None
            held[origin]-=n
            if op=="convert":
                bal[owner]-=n
                paid[owner,key]=n
        elif op=="refund":
            if allow is not True or paid.get(origin,0)<n: return None
            paid[origin]-=n
            bal[owner]+=n
        elif op=="loss": bal[owner]-=n
        elif op=="income": bal[owner]+=n
        elif op=="dispatch":
            if peer not in bal or peer==owner: return None
            bal[owner]-=n
            flight[key]=(owner,peer,n)
        elif op=="receive":
            if flight.pop(against,None)!=(peer,owner,n): return None
            bal[owner]+=n
        else: return None
        free=[bal[a]-sum(v for (u,k),v in held.items() if a==u) for a in owners6]
        if not all(map(numE,free+list(bal.values()))): return None
        # 临时账校验后才核这笔原始凭据。缺失前项、错时、伪造收款或金额变动都不发布。
        if key!=list(permit6)[len(rows)] or not exactE(record,permit6[key]): return None
        rows.append((free,sum(v for u,w,v in flight.values())))
    return rows
log=j["events"]
rows=replay(log)
assert rows==list(zip(x["available"],x["inTransit"]))
assert replay(log,False) is None
for i,col,value in ((1,4,81),(2,4,61),(2,2,"blue"),(3,4,11),(4,4,51),(7,6,None),(8,4,21),(8,5,"absent")):
    wrong=deepcopy(log)
    wrong[i][col]=value
    assert replay(wrong) is None and replay(log)==rows
assert replay(log+[log[-1]]) is None
assert replay(log[:3]+[[3,"again","red","convert",50,"h",None]]) is None
assert replay(log[:-1])==rows[:-1] and rows[-2]==([30,15],20)
fault6=[(8,0,n) for n in (*badN,6,7,8,9.0,10)]
fault6.extend((2,4,n) for n in (*badN,0,49,50.0))
fault6.extend([(0,2,"ally"),(0,2,[]),(5,2,"blue"),(6,1,""),(7,6,{}),(8,5,False),(1,5,"p"),(6,4,20)])
for idx,col,v in fault6:
    wrong=deepcopy(log)
    wrong[idx][col]=v
    assert replay(wrong) is None
assert all(replay(log,a) is None for a in (1,0,None,"yes",[]))
assert replay(log)==rows
s6=j["sameGroup"]
assert exactE(s6,dict(initial=5,income=3,pay=8))
def simultaneous(order):
    b=s6["initial"]
    for t in order:
        if t=="income": b+=s6[t]
        elif b>=s6[t]: b-=s6[t]
    return b
assert [simultaneous(s) for s in (("income","pay"),("pay","income"))]==x["sameGroup"]
print("E06",rows,"order",x["sameGroup"])

j,x=be["E07"],ex["E07"]
G,F,B=map(readE,("training","commentary","overlays"))
assert set(G["records"]["gate"])<=set(e["records"]["session"])
assert G["binding"]["reviewRequires"]==F["gates"]["both"]==j["withdraw"][:-1]
assert set(j["change"])==set(B["records"]["branch"])==set(F["gates"]["branch"])==set(j["branch"])
assert F["uses"]["E"]==e["schema"] and F["records"]["request"]["branchExport"]=="E.export?"
for code in ("E01","E02"):
    z=be[code]
    gate=F["gates"][z["input"]]
    g7=pack["additionalGrants"][z["review"]]
    permit=dict(base=z["input"],grant=gate["grant"],action="reveal",through=gate["through"],requires=j["withdraw"][:3])
    if code=="E01": permit["lesson"]="sites"
    assert exactE(g7,permit) and gate["review"]==z["review"]
    assert sorted(z["rootRows"])==sorted(gate["prefix"]) and z["comparison"]==gate["later"]
    qp=G["projections"][z["input"]]
    assert exactE(gate["start"],qp["at"]) and exactE(gate["start"],base[z["input"]]["input"]["through"])
    assert sorted(qp["signals"])==sorted(z["rootRows"]) and qp["after"]==gate["later"]
# G08 的锁记录、G09 的题面和获准行由宿主单独保管。当前包与来包均不能自签。
gBench=G["bench"]
freeze=deepcopy(gBench["freeze"])
assert exactE(freeze,dict(space="格图课",principal="学员甲",learner="L1",action="submit",
                         attempt_key="a1",round="R1",exercise="site@1",freeze="N17-T1@1",expected=1))
def answer7():
    r=G["bench"]["round"]
    dates={k:datetime.fromisoformat(r[k]).astimezone(timezone.utc).isoformat(timespec="milliseconds")
           for k in ("opens","due")}
    return deepcopy({**G["bench"]["freeze"],**G["bench"]["answers"]["build"],**dates})
locked7=deepcopy(gBench["lockedExample"])
assert exactE(locked7,dict(id="ExerciseAttempt/a1@1",operationKey="k1",attempt_key="a1",learner="L1",
    exercise="site@1",round="R1",mode="复习",digest="841ddae5fc19d9ce0c34966a37f236ebd83f224fb310edf88a0857ed01cb30e4",
    submitted="2026-12-29T10:00:18+08:00",locked=True,revealed=False,assisted=False,elapsed_ms=8000,submission="bench.answers.build"))
assert sig(answer7())==locked7["digest"] and set(locked7)==set(G["records"]["receipt"])
def prefix7(a):
    if a.get("key")!="T1" or a.get("frozen") is not True or "issued" in a: return None
    t=deepcopy(a["input"])
    cursor=t.pop("at",t["through"])
    if not exactE(t,a["bound"]) or not exactE(cursor,t["through"]): return None
    offered={k:v for k,v in G["projections"]["T1"].items() if k not in ("review","after","lesson","derive")}
    projected=view(a)
    if not projected or {k for _,k,_ in projected}!=set(offered["signals"]): return None
    evidence={}
    for at,k,payload in projected:
        row=a["rows"][k]
        if not exactE(row,a["source"]["rows"][k]) or not exactE(payload,row["data"]): return None
        evidence[k]=dict(row=row,local=at,error=[a["error"][k]] if k in a["error"] else [])
    return deepcopy(dict(input=t,material=a["material"],at=cursor,prompt=offered,evidence=evidence))
frozen7=prefix7(load("T1"))
assert sig(frozen7)=="54251ee4730b1e44a926f8c9a0e3082f259c24363f7113759c8efcb97d17533e"
flags7=tuple(j["withdraw"])
review7=deepcopy(pack["additionalGrants"]["siteReview"])
resolved7=deepcopy(locked7)
# 直接复用同版 G09。重建它保管的锁记录和授权基准后，共享 E 本轮待检查的实际输入。
def isolatedG7():
    env={"groot":root}
    for nameG in ("proof/preflight.md","reviews/self-G.md"):
        program=(root/nameG).read_text().split(chr(96)*3+"python\n",1)[1].split("\n"+chr(96)*3,1)[0]
        exec(compile(program,nameG,"exec"),env)
    return env
ns7=isolatedG7()
assert exactE(ns7["sealedInputsG"]["T1"],frozen7) and exactE(ns7["bookG"]["T1"],locked7)
assert exactE(ns7["answersG"]["T1"],answer7())
def issue7(k,flags,receipt):
    ns7.update(base=base,pack=pack,G=G,P=G["projections"])
    return ns7["releaseG"](k,flags,receipt,ns7["bookG"][k]["id"])
def snapshot7(k,fresh):
    if fresh is None: return None
    name,permit=ns7["reviewGrantsG"][k]
    meta=G["projections"][k]
    if fresh.get("issued")!=name or fresh["input"]["question"]!=ns7["bookG"][k]["exercise"]: return None
    if not exactE(fresh["input"]["at"],permit["through"]) or not exactE(fresh["input"]["through"],permit["through"]): return None
    visible7=view(fresh)
    if visible7 is None or scopedErrors(fresh): return None
    # 本次 E 交付已用到明确后验，必需的行不得缺失。另签的无令讲评不复用该快照。
    if sorted(n for _,n,_ in visible7)!=sorted(meta["signals"]+meta["after"]): return None
    evidence={}
    for at,n,payload in visible7:
        r=fresh["rows"][n]
        if not exactE(r,fresh["source"]["rows"][n]) or not exactE(r["data"],payload): return None
        if not validRowPoint(r) or not validPoint(at) or not fresh["input"]["from"]<=r["at"]<=permit["through"]: return None
        if r["track"] not in fresh["input"]["tracks"] or fresh["input"]["observer"] not in r["audience"]: return None
        evidence[n]=dict(row=r,local=at,error=[fresh["error"][n]] if n in fresh["error"] else [])
    return deepcopy(dict(input=fresh["input"],material=fresh["material"],evidence=evidence,
                         orders=fresh["coverage"]["orders"] if k=="T1" else None))
signed7={k:snapshot7(k,issue7(k,ns7["allG"],ns7["bookG"][k]["id"])) for k in ("T1","T2")}
assert all(signed7.values())
assert exactE(signed7["T1"]["evidence"]["t.order"]["row"],dict(at=[725000,1],track="order",audience=["red"],
    data=dict(kind="buildOrder",task="front-site",owner="red",actor=[-7,1],cell=[3,3])))
assert exactE(signed7["T2"]["evidence"]["t.seen"]["row"],dict(at=[772000,1],track="sight",audience=["red"],
    data=dict(kind="inspection",cell=[5,1],people=0)))
def sameReview7(k,flags,receipt):
    try:
        if k not in ("T1","T2"): return False
        fresh=issue7(k,flags,receipt)
        return fresh is not None and exactE(snapshot7(k,fresh),signed7[k])
    except (AttributeError,KeyError,IndexError,TypeError,ValueError,OverflowError):
        return False
# 与 F 相同，此处另用 [0,10) 的整数测试刻度，起点表示 G 已签讲评许可。
host=dict(phase="review",receipt=locked7["id"],attempt_key=freeze["attempt_key"],round=freeze["round"],
          exercise=freeze["exercise"],learner=freeze["learner"],principal=freeze["principal"],space=freeze["space"],
          seat="red",observer="red",grant=3,request="req1",at=[740000,0],snapshot="snap1",windowId="w1",
          epoch=2,viewKey="v1",branch=deepcopy(j["branch"]),stateRev=j["stateRev"],pathRev=j["pathRev"],
          **{k:True for k in j["withdraw"]})
assert exactE(host["branch"],dict(root="C",node="C1",parentRev="p0",revision=1,conditions="base",
                                  option="siteC",slot="copy",edit=0))
assert exactE([host["pathRev"],host["stateRev"]],["p1","s1"])
origin7=deepcopy(host)
active7=deepcopy(origin7)
noNoticeE=object()
def allowed7(current):
    try:
        if type(current) is not dict or not exactE(current,active7): return False
        if any(current.get(k) is not True for k in flags7): return False
        if not exactE(resolved7,locked7) or not exactE(G["bench"]["lockedExample"],locked7): return False
        if not exactE(current["receipt"],locked7["id"]) or sig(answer7())!=locked7["digest"]: return False
        if any(current[k]!=locked7[k] for k in ("attempt_key","learner","exercise","round")): return False
        if not exactE(prefix7(base["T1"]),frozen7) or not exactE(pack["additionalGrants"]["siteReview"],review7): return False
        if not exactE(signed7["T1"]["input"]["through"],current["at"]): return False
        return sameReview7("T1",current,current["receipt"])
    except (AttributeError,KeyError,IndexError,TypeError,ValueError,OverflowError):
        return False
def accept(packet,current,now=9,deleted=False,*,authority=True,revoke=noNoticeE):
    if authority is not True or deleted is not False or not numE(now) or now>=10: return "deny"
    if not allowed7(current): return "deny"
    if revoke is not noNoticeE and (not numE(revoke) or revoke==current["grant"]): return "deny"
    if not exactE(packet,current): return "discard"
    return "ok"
assert accept(host,host)=="ok"
assert accept(host,host,10)==x["expired"] and accept(host,host,deleted=True)==x["deleted"]
for k in j["withdraw"]:
    no=dict(host,**{k:False})
    assert accept(no,no)=="deny"
assert accept(host,dict(host,phase="frozen"))=="deny"
assert accept(host,dict(host,receipt=None))=="deny"
for k in j["change"]:
    v=host["branch"][k]
    wrong=dict(host,branch=dict(host["branch"],**{k:v+1 if type(v) is int else v+"x"}))
    assert accept(wrong,host)=="discard"
for k in ("grant","request","epoch","attempt_key","round","receipt","viewKey","pathRev","stateRev"):
    assert accept(dict(host,**{k:"old"}),host)=="discard"
fault7=[{k:v for k,v in host.items() if k!=missing} for missing in host]
fault7.extend(dict(host,**{k:"old"}) for k in host)
fault7.extend(dict(host,receipt=v) for v in (None,False,1,"","   ",{},"ExerciseAttempt/a2@1"))
fault7.extend(dict(host,**{k:1}) for k in flags7)
fault7.extend(dict(host,branch=dict(host["branch"],**{k:v})) for k in j["change"] for v in (True,False,1.0,""))
fault7.extend((dict(host,epoch=2.0),dict(host,grant=3.0),dict(host,at=[740000,False]),dict(host,extra=0)))
for bad in fault7:
    assert accept(bad,bad)=="deny" and accept(bad,host)=="discard" and accept(host,bad)=="deny"
for bad in (*badN,9.0,10): assert accept(host,host,bad)=="deny"
for bad in (1,0,None,"false",[],{}):
    assert accept(host,host,deleted=bad)=="deny" and accept(host,host,authority=bad)=="deny"
for bad in (*badN,3): assert accept(host,host,revoke=bad)=="deny"
assert accept(host,host,0)=="ok" and accept(host,host,revoke=7)=="ok"
defects7=[{k:v for k,v in locked7.items() if k!=drop} for drop in locked7]
defects7.extend(dict(locked7,**{k:v}) for k,v in (("locked",1),("revealed",0),("elapsed_ms",8000.0),
              ("attempt_key","a2"),("round","R0"),("learner","L2"),("exercise","other"),("digest","old")))
for resolved7 in defects7: assert accept(host,host)=="deny"
resolved7=deepcopy(locked7)
prior7=base["T1"]
try:
    for fault in ("grant","row","value","subject","period"):
        base["T1"]=a7=deepcopy(prior7)
        if fault=="grant": a7["current"]["grant"]=True
        if fault=="row": del a7["rows"]["t.grid"]
        if fault=="value": a7["rows"]["t.stock"]["data"]["stock"]=101
        if fault=="subject": a7["input"]["identity"]=a7["bound"]["identity"]="乙"
        if fault=="period": a7["input"]["through"]=a7["bound"]["through"]=[724000,True]
        assert accept(host,host)=="deny" and accept({},host)=="deny"
finally:
    base["T1"]=prior7
def nextPacket(old,option):
    branch=old["branch"]
    n=branch["edit"]+1
    return dict(old,request="step"+str(n),pathRev="step"+str(n),stateRev="s"+str(n+1),
                branch=dict(branch,node="node"+str(n),option=option,parentRev=old["pathRev"],
                            revision=branch["revision"]+1,edit=n))
def display7(screen,msg,current,**kw):
    status=accept(msg,current,**kw)
    if status=="deny": return None
    return screen if status=="discard" else current["snapshot"]
# 分开核冻结身份、按 G 重新取讲评的资格和 E 旧快照。每次变形都还原同一测试基线。
def reviewProbe7(k,a,*,expectedG=None,oldOK=False):
    original=base[k]
    base[k]=a
    try:
        rec7=ns7["bookG"][k]["id"]
        eligible=issue7(k,ns7["allG"],rec7) is not None
        if expectedG is not None: assert eligible is expectedG
        assert sameReview7(k,ns7["allG"],rec7) is oldOK
        assert not oldOK or eligible
        if k=="T1":
            assert ns7["receiveG"](ns7["boundG"])==("show" if eligible else "clear")
            assert accept(host,host)==("ok" if oldOK else "deny")
            assert display7("screen",{},host)==("screen" if oldOK else None)
            assert display7(None,host,host)==(host["snapshot"] if oldOK else None)
        return eligible,oldOK
    finally:
        base[k]=original
matrix7={}
postTests7=0
for code in ("E01","E02"):
    spec7=be[code]
    k=spec7["input"]
    for key in spec7["unchanged"]:
        a=cases[key]
        assert exactE(ns7["frozenInputG"](k,a),ns7["sealedInputsG"][k])
        matrix7[key]=reviewProbe7(k,a,expectedG=(key!="T.keep"),oldOK=key in ("T.past","T.hidden"))
    name7=spec7["comparison"][0]
    gName=spec7["review"]
    assert reviewProbe7(k,base[k],expectedG=True,oldOK=True)==(True,True)
    explicit7=deepcopy(base[k])
    explicit7["input"]["at"]=deepcopy(explicit7["input"]["through"])
    assert reviewProbe7(k,explicit7,expectedG=True,oldOK=True)==(True,True)
    for bits in product((False,True),repeat=4):
        f7=dict(zip(ns7["gateKeys"],bits))
        assert sameReview7(k,f7,ns7["bookG"][k]["id"]) is all(bits)
    other7="T2" if k=="T1" else "T1"
    assert not sameReview7(k,ns7["allG"],ns7["bookG"][other7]["id"])
    # 后验轨、时组、证据内容及误差范围不能静默改变旧投影。
    upper7=signed7[k]["input"]["through"]
    for field7,v in (("track","brief"),("track","world"),("audience",["blue"]),("data",{}),
                     ("at",[upper7[0]+1,1]),("at",[upper7[0],upper7[1]+1]),("at",[upper7[0],True])):
        test7=deepcopy(base[k])
        test7["rows"][name7][field7]=v
        reviewProbe7(k,test7)
        postTests7+=1
    test7=deepcopy(base[k])
    test7["error"][name7]=[test7["rows"][name7]["at"][0],upper7[0]+1]
    reviewProbe7(k,test7)
    test7=deepcopy(base[k])
    del test7["rows"][name7]
    reviewProbe7(k,test7)
    postTests7+=2
    for extra7 in ("t.fake","t.keep"):
        test7=deepcopy(base[k])
        test7["rows"][extra7]=deepcopy(test7["rows"][name7])
        reviewProbe7(k,test7,expectedG=False)
        postTests7+=1
    # 讲评名称、后验白名单、教材和另签许可逐字段替换。
    for obj7,name,edits7 in (
            (G["projections"],k,{"review":"other","after":["t.keep"],"lesson":"bad"}),
            (pack["additionalGrants"],gName,{"base":other7,"grant":True,"through":[999999,1],
                "action":"derive","requires":[],"identity":"other","lesson":"other"})):
        original7=obj7[name]
        try:
            for f,v in edits7.items():
                obj7[name]=dict(original7,**{f:v})
                reviewProbe7(k,base[k],expectedG=False)
                postTests7+=1
        finally:
            obj7[name]=original7
    assert sameReview7(k,ns7["allG"],ns7["bookG"][k]["id"])
assert choice(cases["T.keep"])=="explicitHold" and choice(cases["T.noOrder"])=="noOrder"
assert choice(cases["T.gap"])=="undetermined"
assert reviewProbe7("T1",late,expectedG=True,oldOK=True)==(True,True)
print("R4 G grant / E prior snapshot",matrix7,"posterior faults",postTests7)
# 下列每次切换在试验台端演算并登记，不能拿来件修改受信状态。
try:
    move=nextPacket(host,"moved")
    active7=nextPacket(origin7,"moved")
    assert accept(move,move)=="ok" and accept(host,host)=="deny"
    undo=nextPacket(move,host["branch"]["option"])
    active7=nextPacket(active7,origin7["branch"]["option"])
    assert undo["branch"]["edit"]==x["undoEdit"]
    delivered7=[accept(msg,undo) for msg in (undo,move,host)]
    assert delivered7==["ok",x["late"],x["late"]]
    assert accept(move,move)==accept(host,host)=="deny"
    assert display7("screen",move,undo)=="screen"
    assert display7("screen",move,undo,revoke=3) is None
    active7=None
    assert display7(None,undo,undo) is None
    active7=dict(deepcopy(origin7),grant=8,epoch=3,snapshot="snap2",request="req2",viewKey="v2")
    fresh7=deepcopy(active7)
    assert display7(None,fresh7,fresh7,revoke=3)=="snap2"
    assert display7("snap2",host,fresh7,revoke=3)=="snap2"
    assert display7("snap2",host,fresh7,revoke=8) is None
finally:
    active7=deepcopy(origin7)   # 还原独立样例，供外部逐例注入。
# E04 是独立账本，恢复权不取自 T1。模拟宿主保管的私有存档登记及撤销标志。
archive7={op:dict(owner=bound4["owner"],grant=1,live=True,deleted=False,digest=sig(path))
          for op,path in zip(plan4["operation"],(Y,Z))}
saved7=deepcopy(archive7)
def restore(info,operation,authority=True,deleted=False,*,now=9,owner="red",grant=1):
    if authority is not True or deleted is not False or not numE(now) or now>=10: return None
    if not keyE(operation) or operation not in saved7 or not keyE(owner) or not numE(grant): return None
    if not exactE(archive7.get(operation),saved7[operation]) or claim4(info)!=operation: return None
    permit=saved7[operation]
    if permit["owner"]!=owner or permit["grant"]!=grant or permit["live"] is not True or permit["deleted"] is not False: return None
    recovered=dict(newRoot(operation,claims4[operation]),at=deepcopy(plan4["settleAt"]))
    return recovered if exactE(info,recovered) and sig(recovered)==permit["digest"] else None
for path,op in zip((Y,Z),event["operation"]):
    assert restore(path,op)==path and left4(restore(path,op))==20
    assert restore(path,op,False) is None and restore(path,op,deleted=True) is None
    assert restore(dict(path,base=dict(src,revision=2)),op) is None
    assert restore(dict(path,entries={**path["entries"],op:59}),op) is None
    for k,v in fault4: assert restore(dict(path,**{k:v}),op) is None
    for bad in (*badN,0,1,9.0,10):
        if bad is not True: assert restore(path,op,authority=bad) is None
        if bad is not False: assert restore(path,op,deleted=bad) is None
        if not numE(bad) or bad>=10: assert restore(path,op,now=bad) is None
        if not exactE(bad,1): assert restore(path,op,grant=bad) is None
    assert restore(path,op,owner="ally") is None
    for k,v in (("deleted",True),("live",False),("grant",2),("owner","ally"),("digest","old")):
        archive7[op]=dict(saved7[op],**{k:v})
        assert restore(path,op) is None
    archive7[op]=deepcopy(saved7[op])
    assert exactE(restore(path,op),path)
assert restore(Y,"r") is None
assert all(restore(Y,k) is None for k in (""," ","x",None,1,[],{}))
print("E07",len(j["withdraw"]),len(j["change"]),delivered7,"cold",2)
print("R3 reaction,merge,ledger,delivery,receipt",len(wrong3),len(fault4)*6,len(fault6),len(fault7),len(defects7))
# 对所有末级字段逐一换型或变值。以正常联合、汇合和交付为正控。
def leavesE(obj):
    if type(obj) in (dict,list):
        for k in (obj if type(obj) is dict else range(len(obj))):
            for tail in leavesE(obj[k]): yield [k,*tail]
    else: yield []
countsE=[]
for obj,verdict,expected in [(L,lambda t:merge(t,small,"joint"),0),
                             (Y,lambda t:merge(t,Z,"equal"),20),(host,lambda t:accept(t,t),"ok")]:
    assert exactE(verdict(obj),expected)
    countE=0
    for clipE in leavesE(obj):
        for v in (False,True,0,1,1.0,-1,None,[],{},""," ",2**53,20.0,60.0):
            trial=deepcopy(obj)
            d=trial
            for i in clipE[:-1]: d=d[i]
            if exactE(d[clipE[-1]],v): continue
            d[clipE[-1]]=v
            assert verdict(trial) in ("stale","conflict","different","deny"),(clipE,v)
            countE+=1
    countsE.append(countE)
print("R3 field faults",countsE)
```

## 实际结果与首差

核前约定原段摘要 ee296dceeabb。输入采用 fixtures/2（3f6e3bc6a119）、options/1 修订 2（e1903c97e20f）、evaluation/2（5d1fcd264373）。A～C、E～G 具体版本由脚本与各自契约交叉核对。摘要均为 SHA-256 前 12 位。独审以同批实际冻结件为准。

|组|本次复跑的实际值|
|---|---|
|E01|54 格，按时 48 → 42。C 上移至 737000 完工。值守两种时长得 740000、740001。原材料和四根算例前后合并摘要 b5966dd98f11。可见前缀 6 对无差，另改第二题地点，首题讲评五行无差|
|E02|余 2000、0、−1000 ms。前两项未知，第三项失败。另 2 对前缀无差|
|E03|K 三行均维持，P 维持、规避、反制下的恢复时点分别 20000、14000、12000。10999 被拒。延迟 3001 时只余维持|
|E04|互斥各 20，联合超 40，改额后联合 0，结清汇合 20。两条反向路径均为 20 → 20 → 80。15 项根条件变动分别拒绝联合与汇合，8 项状态差异与异组均拒汇合。P、L、R、R′ 前后合并摘要 a306019c1f23|
|E05|八种组合仅 001、011、101、111 通过。100 延后至 34000 到、64000 完成，原窗失败|
|E06|九步可用与在途均逐笔吻合。转出后 30、15、在途 20，到达后 30、35、在途 0。同组顺序分歧得 0 与 8，不能无条件答应付款|
|E07|交叉核 G.gate、F 分支请求与两题许可范围。5 项许可逐项撤回均拒。8 个 B.branch 字段与 9 个请求或题次字段逐项变更均丢弃。按 2、1、0 次序交付，只有 2 通过。两路冷恢复正确，删件、失权、换版、改额、错路均拒|

**故障定位。** 在上面命令的 exec 前，仅对 reviews/self-E.md 加入 `src=src.replace("return left4(a) if exactE(future(a),future(b))", "return left4(a)+left4(b) if exactE(future(a),future(b))")`。实际退出 1，首差在 E04 的 `merge(Y,Z,"equal")`，两路已结清且各余 20，错误实现返回 40。取消内存注入后只取一份状态，原命令全量通过。另在校对时按 D 的起点准备规则将“离开起点 12 秒”改为“从准备到完工占用 12 秒”，返岗时间仍未知。对接时补齐 G 的路径版、状态版与许可引用，B.branch 实核八项。

**独审扩测修订。** 旧自查 a87d00bcb004 只在预约发生组保留各支的锁。复现两路同时停在 1200/0 时，脚本错误地允许汇合并返回 20。现按完整的毫秒和同刻组与 settleAt 比较。1100/1、1150/0、1199/0、1200/0 均各余 20，但预约身份不同，返回 different。1200/1 转支后才只剩共同锁，汇合得 20。异组仍拒绝。E01～E07 已全量重跑。

## 第三轮 · 类型、账本与许可

旧自查 72903cd0c145 在数值比较中混用了布尔与整数，只核对来件和本地镜像，未查独立持有的回执。另有两项函数在整页执行后会误取后一题的变量。以下补测均可用上方原命令重跑。明示输入和预期保持不变。

|组|复现的旧结果|修订和本轮复测|
|---|---|---|
|E01～03|路线填 1、容量或收到时刻填 true、延迟与应对时刻填浮点，均放行规避和反制|核 T003 原行与时限，按同代工人、占用起止和库存复验。37 项异常信号拒绝。合法无信号仍维持，三种缺证仍未知。反应函数独立于后续试题|
|E04|根修订 true、根 1000/true、钟 1200/true 可错误地汇合得 20。早至 1099/0 可承诺两笔余 0。漏一笔或再添负 60 也能余 20|独立核登记基准、合法组和金额。26 项异常各测两种操作及三种来路组合，156 次均拒。1101～1200 每个组前点均拒汇合。1200/1 仍汇合余 20|
|E05～06|第 7 毫秒发出，到账改为 6、false 或 9.0，蓝方仍余 35|分开约束换线窗口与逐笔时序。凭据逐项核主体、金额、预约、转移双方、单位账及时点，34 项异常不提交。合法在途末步仍余 20，合法收讫后归零。回读不再取 E07 数据|
|E07|来件与本地同传旧回执或空白仍返回 ok。now 为 true、−1、9.0 也通过。authority 为 1 或 deleted 为 null、0 时仍能恢复|按 [G08、G09](self-G.md) 核单独登记的锁答、题次、适用原行及当前许可，与 [F](self-F.md) 共用独立测试刻度 [0,10)。98 项交付异常、22 项锁记录异常均拒。已撤代清场，获准重签后旧响应只丢弃。复原另核 B3 本人存档、权限和未删状态|

逐字段替换另测联合 263、汇合 263、交付 454 次，均挡住。补测中先未登记撤销后的新交付，原本合法的 edit 2 也被拒。试验台补齐每次可信签发后，2 通过，1 和 0 丢弃，不能从旧回复倒推新绑定。重新注入互斥余额相加仍在 E04 退出 1，撤注入后七组通过。

## 第四轮 · 讲评许可与旧快照

旧自查 927cad77514a 在 E07 放行了与基准同前缀的全部变体。复现 T.keep 时，G09 的冻结核对通过，但 releaseG 拒绝、receiveG 清场，E.accept 却返回 ok。原因是 E 只比较了讲评中的四条前缀行，忽略另外一条实际送达的明示保留记录。

修订后，先按 [G09](self-G.md)（5fd0a1c34fef）核原题、回执和另授条件，直接调用该版 releaseG。再按已签发的 E 快照核实际可见行、游戏毫秒与组、轨道、可见对象、证据内容、误差和适用的命令覆盖。首题基准快照依赖 t.order，次题依赖 t.seen。失效立即撤旧讲评与关联分支，迟到旧响应也不能恢复。重新申请时由 G 判断可签范围，不能把原快照的必需行强加给新的无令讲评。

|对照|冻结凭据|基准 G 许可允许重新取讲评|原 E 快照仍可用|
|---|---|---|---|
|T.keep|相同|否，基准白名单不含 t.keep|否。原始变体明示保留 explicitHold，须另授该变体。拒绝不代表无行动|
|T.noOrder、T.gap|相同|是|否。前者有覆盖证实窗内无令，后者证据不足，不能由缺行自行下结论|
|T.late、T.other、T.result|相同|是|否。下令时刻、落点或次题观察人数改变，旧证据不再适用|
|T.past、T.hidden|相同|是|是。未获准前史或全图内容没有进入实际讲评|

两题共 32 组讲评开关，仅各自四项全真时可继续核旧快照。额外 42 组变更全部拒用旧快照，覆盖错轨、越时、错误组、误差跨窗、缺行、追加 t.fake 或 t.keep、改 review、after、lesson 或许可。两题均验证显式同一冻结点与省略游标等效，错用对方回执拒绝。只改第二题地点仍可读原首题讲评。按上方项目根命令复跑 E01～07、同版 G 全套及第三轮回归，退出 0。

**边界。** 只验证上述试题的明示约束、局部投影、引用形状、内存账和回读。E04 只核一个共享前缀及两条已知来路，E07 只核选定绑定字段与结果过滤。生产图遍历、可见性全通道、真实时钟及鉴权、并发事务、跨进程恢复、私人删除、真实 B3、随机与引擎续演均未实测。未运行浏览器或外部服务。
