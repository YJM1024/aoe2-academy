# 16B 作者自查 · 012 r3 · T006、T008

## 制作前冻结的易错例

[验收原条](../../../archive/decisions/v2.1/verification.md)和[本版判据](../../../docs/delivery/v2.1.md)分开核。与 C 先约定 T1、T2、F、YV 的问题投影，核卷人可见下表。首差沿输入域、毫秒与组、证据、输出通道定位。

|编号|正例与单一变动|必须识别的首差与恢复|
|---|---|---|
|B01|T1 同一红方 724000/1，换未来落点、取消命令行或增未见前史。另删可见地形依据|前者地图、镜头、排序、读屏与命中无差且无答案。后者撤确定通行，不能补地形。回基准重建|
|B02|乙 4944 于 259337 失视。左界改为该刻。再给原窗及另授重见|只留 258336 末见。截左后观察为空、无题无标。恢复后重见另起段，不跨失视连线|
|B03|乙施工只过 4195。读至四条后退一。甲 2737 从 930997 回 929995|第 1 条不能见 4196。4→3 撤动工与事后层。甲撤读数上升，保留任务行。无原格拒贴图|
|B04|SG U 于 1000 跟随、1500 失视，保留副镜工坊。另换缺窗、旧号新代、裁片|撤全部实时斥候关联，另选的工坊仍在。5000 重新选。片内 2100/2 实启，源域同数字仅受理|
|B05|同一点经双镜、平移、缩放、密集展开再拾取。故意用错镜或只查顶面|格号或原行一处不符即拒。回镜头本地坐标，按最终可见面重算，键盘列表可逐条查|
|B06|有向边耗时 1000 ms。只把有效尾从到达后一毫秒改为到达时。另断路、缺速或离开可视域|排尾失效，撤确定可达。作用区与通行分列。恢复同版证据再算，不能沿用旧高亮|
|B07|T1 揭晓后 C 向右一格，撤销。另试占地越边、遮蔽区内有无占用与迟到结果|改动占地和差集，新格无原分。遮蔽两包均未知。原局和 B 不动，旧响应不能重画|
|B08|六类扩展分别开关。只换槽冲突、越界引用、重复意图、失权或故障|冲突新件零交付。旧件不能再命中、播读或步进。故障仅停对应实例，整域失权清场并重开|
|B09|FG 全图按准备、执行、后效前进回退。删受理、换 U 或错版返回|缺中段不得跳过。U 不给破口差。合法回程恢复同一组、两镜与焦点，错版重选|
|B10|同一教练两页基于同版改同条，落败页再撤旧稿。另换作者、来源或重交|恰一胜，旧撤回不能删新版。现版重读后另交，撤回仅作者按许可查史。删源或失权不得复活|

## 作者复算

验前表到空白行含换行的 SHA-256 前 12 位为 `0ff8b515c020`。在项目根、普通 Python 模式按末尾命令依次执行 [T003 前置块](../proof/preflight.md)和下块。复用其受限读取与补授权验算，另算空间投影、改格影响、回跳次序和修订竞争。该脚本仅用于设计核卷。

**B01 复算范围。** 在另一命名空间运行[16C 自查首个 Python 块](self-C.md)，复用供方 projectC 与 previewC 及其固定题设。T003 的 view 先验权和裁剪，C 再验轨、字段和出题条件。neutral 只模拟成功发题之后的中性几何，None 表示 B 没有可呈现的题面，不向观察者区分拒绝、失效、空窗或资料不全。S 和 YC 无题时仍有独立的观看与回跳核对。脚本不模拟真实投递回执、暂停指令、读屏树或盲端隔离。

```python
import csv, math
root = Path("specs/012-ar-decision-review")
def readj(name):
    return json.loads((root/"contracts"/name).read_text())
B = readj("overlays.json")
V = B["cases"]
C = readj("opportunities.json")
assert B["records"]["prompt"]==C["records"]["offer"]
rows = list(csv.DictReader((root/"trace.csv").open()))
def linked(col,text):
    return {r["条目"] for r in rows if text in r[col].split("|")}
scope = linked("任务","T006")
assert scope==linked("专题","16B")==linked("设计交付","overlays.md")
assert scope==linked("设计交付","contracts/overlays.json")==linked("结论入口","reviews/self-B.md")
assert scope==set(next(r["验收"] for r in rows if r["条目"]=="16B").split("|"))
def ids(a):
    return [k for at,k,d in view(a)]
q = V["B01"]
assert ids(base["T1"])==q["rows"] and ids(base["T2"])==q["T2"] and ids(base["F"])==q["given"]
assert not q["answerLayers"] and not q["selection"]
# 复用同版 C 的供方投影与判题。隔离测试变量，B 不另写决定出题的规则。
cScope=dict(globals())
cFile="reviews/self-C.md"
cBlock=(root/cFile).read_text().split(chr(96)*3+"python\n",1)[1].split(chr(96)*3,1)[0]
exec(compile(cBlock,cFile,"exec"),cScope)
projectB,permitB=cScope["projectC"],cScope["previewC"]
# 限当前合成例。只传中性地图/位置卡所需信息，排除身份、后令、原始行号、全局代次和核卷引用。
allowedB={
    "choice":{"t.grid":("size","origin","axes","blocked","jobs"),"t.crew":("cell",)},
    "timing":{"t.leave":("cell",),"t.check":("candidate","other")},
    "evidence":{"y.seen":("positionRef",)},
    "given":{"receipt":("observed_ms",)}
}
def neutral(a):
    t,signals=projectB(a)
    kind=permitB(t,signals)[1]
    if kind not in allowedB: return None
    allowed=allowedB[kind]
    geom={}
    for at,k,d in signals:
        if k not in allowed: continue
        if type(d) is not dict or any(f not in d for f in allowed[k]): return None
        geom[k]={f:deepcopy(d[f]) for f in allowed[k]}
    if set(geom)!=set(allowed): return None
    if kind!="choice": return kind,geom
    # 只在 C 已核过的 site@1 上演算格序。片内局部行名留在核卷端。
    size=geom.get("t.grid",{}).get("size")
    if not validPoint(size) or size!=[9,7]: return None
    m,n=size
    return geom,[m/2,n/2,1],[(x,y) for y in range(n) for x in range(m)],[],[]
for key in pack["sealed"]["sameBefore"]:
    clean=base[variants[key]["base"]]
    assert same(view(cases[key]),view(clean)) and same(neutral(cases[key]),neutral(clean))
initialB=neutral(base["T1"])
assert initialB[1]==q["camera"] and len(initialB[2])==63 and initialB[-2:]==([],[])
assert neutral(None) is None and neutral(extra["siteReview"]) is None
assert all(neutral(base[k]) is None for k in ("S","YC"))
assert all(neutral(cases[k]) is None for k in ("T.empty","T.unknown","T.wait","T.exact","T.noPlan","Y.left","F.uncertain","F.expire"))
assert all(neutral(x) is not None for x in (cases["T.delay"],controls["unlockQueue"],controls["exactQueue"],cases["F.route"]))
# 不改请求的绑定，先改窗外原行，再按必要行逐一越界、清除误差、恢复。
for rid in ("t.old","t.order","t.leave","t.hidden"):
    trial=deepcopy(cases["T.past"])
    ms=anchor(trial,rid)
    trial["error"][rid]=[ms-1,ms+1]
    assert not scopedErrors(trial) and same(neutral(trial),initialB)
    assert grid(trial)[3]==48
# T.past 同时有片外误差和题内误差时，先撤题。只清题内误差即能恢复，片外误差仍在。
pastB=deepcopy(cases["T.past"])
oldMs=anchor(pastB,"t.old")
pastB["error"]["t.old"]=[oldMs-1,oldMs+1]
pastB["error"]["t.crew"]=[723999,724001]
assert neutral(pastB) is None and grid(pastB) is None
del pastB["error"]["t.crew"]
assert same(neutral(pastB),initialB) and grid(pastB)[3]==48
pastB["rows"]["t.crew"]["track"]="ledger"
assert neutral(pastB) is None and grid(pastB) is None
pastB["rows"]["t.crew"]["track"]="staff"
assert same(neutral(pastB),initialB)
checksB=dict(cross=0,missing=0,wrongTrack=0,missingField=0,extraField=0,revoked=0)
for entry in ("T1","T2","F","YV"):
    a=base[entry]
    originalB=neutral(a)
    assert originalB is not None
    lost=deepcopy(a)
    lost["current"]["grant"]+=1
    assert neutral(lost) is None
    checksB["revoked"]+=1
    for at,rid,fields in projectB(a)[1]:
        trial=deepcopy(a)
        ms=at[0]
        trial["error"][rid]=[ms-1,ms+1]
        assert neutral(trial) is None
        if entry=="T1": assert grid(trial) is None
        del trial["error"][rid]
        assert same(neutral(trial),originalB)
        checksB["cross"]+=1
        removed=trial["rows"].pop(rid)
        assert neutral(trial) is None
        trial["rows"][rid]=removed
        checksB["missing"]+=1
        old=removed["track"]
        removed["track"]=next(k for k in trial["input"]["tracks"] if k!=old) if len(trial["input"]["tracks"])>1 else "other"
        assert neutral(trial) is None
        removed["track"]=old
        assert same(neutral(trial),originalB)
        checksB["wrongTrack"]+=1
        for field in fields:
            if field=="outer_guaranteed_to_due": continue
            savedField=data(trial,rid).pop(field)
            assert neutral(trial) is None
            data(trial,rid)[field]=savedField
            checksB["missingField"]+=1
        data(trial,rid)["hiddenOrder"]="B-FORBIDDEN"
        assert same(neutral(trial),originalB) and "B-FORBIDDEN" not in repr(neutral(trial))
        checksB["extraField"]+=1
assert checksB==dict(cross=11,missing=11,wrongTrack=11,missingField=69,extraField=11,revoked=4)
print("B01 R2",checksB,"outside",4)
assert grid(cases["T.unknown"]) is None
assert ids(cases["Y.left"])==V["B02"]["leftCut"]==[]
assert data(base["YV"],"y.seen")["positionRef"]==V["B02"]["reference"]
assert ids(extra["yReview"])[-1]=="y.again" and ids(base["YV"])==["y.seen","y.lost"]
print("B01/02",len(scope),"links",len(pack["sealed"]["sameBefore"]),"pairs",q["camera"],"left",ids(cases["Y.left"]))

yc = V["B03"]["YC"]
arr = []
for i,post in zip(yc["walk"],yc["post"]):
    trial = load("YC")
    trial["input"]["at"]=[yc["ms"],i]
    arr.append(ids(trial))
    assert arr[-1]==yc["ordered"][:i] and post==(len(arr[-1])==4)
a,b,c = (anchor(trial,k) for k in ("e2604","c4198","x3187281"))
assert [b-a,c-b,c-a]==yc["intervals_ms"]
h = V["B03"]["historyA"]
assert [row for table,row,ms in h["rows"] if ms>h["backTo"]]==h["remove"]
assert (arr[4][1],arr[4][-1])==("c4196","e2604") and arr[-1]==["c4195"]
s4 = V["B04"]
for ms,x,y in s4["samples"]:
    w = world(base["S"],[ms,int(ms>0)])
    assert "7#1" in w["views"]["U"]["visible"] and w["objects"]["7#1"]["xy"]==[x,y]
def sight(a):
    u = world(a,s4["lost"])["views"]["U"]
    rec = u["last_seen"]["7#1"]
    return u["visible"],[rec["at_ms"],rec["prefix"]],rec["xy"]
assert sight(base["S"])==sight(cases["S.hidden"])==(["1#1","2#1"],s4["memory"],[5.5,3.5])
assert "7#2" in world(base["S"],s4["resume"])["views"]["U"]["visible"]
assert V["B04"]["sourceToClip"]==readj("decisions.json")["bounds"]["clip"]["sourceToLocal"]
print("B03/04",[len(z) for z in arr],yc["intervals_ms"],h["remove"],sight(base["S"]))

t = V["B05"]["grid"]
def flat(t,cell):
    k = t["zoom"]*min(t["size"][0]/9,t["size"][1]/7)
    return [s/2+k*(u+0.5-v) for s,u,v in zip(t["size"],cell,t["center"])]
assert flat(t,t["cell"])==t["q"] and flat(t,[5,2])==t["qUp"]
assert flat(dict(t,center=t["at2x"],zoom=2),t["cell"])==t["q"]
assert flat(dict(t,center=t["panned"]),t["cell"])==[x+y for x,y in zip(t["q"],t["panDelta"])]
m = V["B05"]["marsh"]
def project(point,center,size,zoom):
    x,y,h = point
    u,v = center
    k = zoom*min(size[0]/1120,size[1]/608)
    return [size[0]/2+52*k*(x-y-u+v),size[1]/2+k*(26*(x+y-u-v)-12*h)]
count = 0
for cam in ("A","B"):
    assert project(m["foot"],m[cam],m["size"],1)==m["q"+cam]
    for size in ([560,304],[320,114]):
        for zoom in (1,1.5,2,3,4,6,8):
            k=zoom*min(size[0]/1120,size[1]/608)
            for j,row in enumerate(base["S"]["source"]["map"]["height_tiles"]):
                for i in range(6):
                    h=int(row[i])
                    u,v=project((i+.5,j+.5,h),m[cam],size,zoom)
                    a=(u-size[0]/2)/(52*k)
                    b=((v-size[1]/2)/k+12*h)/26
                    assert [math.floor(m[cam][0]+(a+b)/2),math.floor(m[cam][1]+(b-a)/2)]==[i,j]
                    count+=1
assert project(m["heightTest"],m["B"],m["size"],1)==m["heightInB"]
u,v=m["wallP"]
x=3
y=x-(u-456)/52
bottom=36+26*(x+y)
a,b=(u-456)/52,(v-36)/26
wrong=[math.floor((a+b)/2),math.floor((b-a)/2)]
assert wrong==m["wrongTop"] and bottom-12<=v<=bottom and [x-1,math.floor(y)]==m["wallCell"]
z=V["B06"]
e=z["edge"]
arrival=z["depart_ms"]+e["duration_ms"]
assert arrival==z["arrival_ms"]==z["inclusiveDue_ms"]<e["before_ms"]
assert [e["from_ms"]<=u<e["before_ms"] for u in z["observe_ms"]]==z["edgeOpen"]
assert (arrival<z["expiryAtArrival"])==z["canProveWhenShortened"]==False
print("B05/06",count,"projected centers",wrong,"wall",m["wallCell"],z["edgeOpen"])

g=V["B07"]
f=base["T1"]
ground,dist,finish,good=grid(f)
first,second=map(tuple,g["move"])
assert [dist[first],dist[second]]==g["steps"] and [finish[first],finish[second]]==g["finish_ms"]
def radius(v):
    return {(x,y) for x,y in ground if abs(x-v[0])+abs(y-v[1])<=data(f,"t.grid")["radius_L1"]}
r1,r2=radius(first),radius(second)
assert list(map(len,(r1,r2)))==g["count"]
assert r1-r2==set(map(tuple,g["loss"])) and r2-r1==set(map(tuple,g["gain"]))
limit=g["reviewBoundary"]
site=deepcopy(extra["siteReview"])
assert site["input"]["through"]==limit["through"] and ids(site)==limit["rows"]
def covered(a):
    rows={key:data for at,key,data in view(a)}
    return [[xy for xy in rows["t.grid"]["jobs"] if tuple(xy) in region] for region in (r1,r2)]
assert covered(site)==[limit["coveredBeforeAndAfter"]]*2
swap=limit["changeOutside"]
def changeLeave(a):
    b=deepcopy(a)
    assert b["rows"][swap["row"]]["at"]==swap["at"]>limit["through"]
    assert data(b,swap["row"])["cell"]!=swap["cell"]
    data(b,swap["row"])["cell"]=swap["cell"]
    return b
assert view(site)==view(changeLeave(site)) and covered(site)==covered(changeLeave(site))
assert view(base["T1"])==view(changeLeave(base["T1"]))
assert view(base["T2"])!=view(changeLeave(base["T2"]))
assert ids(extra["checkReview"])==["t.leave","t.check","t.seen"]
assert ids(extra["derive"])==q["given"]
doc=(root/"overlays.md").read_text()
part=doc.split("## 5　",1)[1].split("## 6　",1)[0]
assert "主金" not in part and "仍覆盖 (6,3)、(5,1) 两个作业点" in part
assert tuple(g["forbidden"]) in dist and tuple(g["forbidden"]) not in finish
x,y=g["offBoard"]["origin"]
assert sum((x+i,y+j) not in ground for i,j in g["offBoard"]["offsets"])==3
assert g["occluded"]["target"]==g["move"][1]
def occupancy(exposed,occupied):
    if not exposed: return "unknown"
    return "fail" if occupied else "pass"
for exposed,want in [(False,["unknown","unknown"]),(True,["pass","fail"])]:
    assert [occupancy(exposed,o) for o in g["occluded"]["worldOccupants"]]==want
score={tuple(v["cell"]):sum(v["values"])/5 for v in pack["lesson"]["sites"]["table"].values()}
assert score[first]==95 and second not in score
def saved(o): return hashlib.sha256(json.dumps(o,sort_keys=True).encode()).hexdigest()
def rootAndOther(): return saved(view(site)),saved(pack["lesson"]["sites"]["table"]["B"])
before=rootAndOther()
slot=(0,first,score[first])
edits=[]
for sequence,cell in enumerate((second,first),1):
    slot=(sequence,cell,score.get(cell))
    edits.append(slot)
late=edits[0]
if late[0]==slot[0]: slot=late
assert slot==edits[1] and rootAndOther()==before
print("B07",len(dist),len(finish),good,g["finish_ms"],len(r1-r2),len(r2-r1),edits,[v[:12] for v in before])

ext=readj(B["uses"]["extension"])
catalog={s["id"]:s for s in ext["catalog"]}
sample={s["send"]["ticket"]:s for s in ext["samples"]}
for row in B["plugins"]["cases"]:
    kind,id_,slot,after,ticket,req,opt,out=row[:8]
    item,example=catalog[id_],sample[ticket]
    assert [item[k] for k in ("kind","slot","required","optional","emit")]==[kind,slot,req,opt,[out]]
    assert item["revision"]==1 and item["protocol"]==["1.0"]
    expected={"ticket",*req,*opt}
    if kind not in ("input","control"): expected.add("at")
    assert example["id"]==id_ and example["after"]==after and set(example["send"])==expected
    assert set(example["reply"])=={"ticket",out} and example["reply"]["ticket"]==ticket
assert len({row[0] for row in B["plugins"]["cases"]})==6
assert sample["ta"]["send"]["notice"]["kind"]=="continuousBlock"
assert sample["tc"]["send"]["notice"]["kind"]=="received"
assert sample["td"]["reply"]["hpRow"]["value"]==12
assert sample["te"]["reply"]["phaseMark"]["label"]=="accepted"
assert sample["tf"]["reply"]["differenceRow"]["value"]==22000
assert sample["tg"]["reply"]["selectOnce"]=="item" and sample["th"]["reply"]["seekOnce"]=="next"
d=V["B09"]
guide=[(at,k) for at,phase,A,Bslot,ks in d["walk"] for k in ks]
audit=[(at,k) for at,k,_ in view(extra["fAudit"])]
assert guide==audit and len(set(k for at,k in guide))==len(guide)
fields=d["firstAvailable"]
assert {key.partition(".")[0] for key in fields}=={k for at,k in audit}
def toStation(a,at):
    b=deepcopy(a)
    b["input"]["at"]=at
    visible=view(b)
    rows={name:payload for tick,name,payload in visible}
    available={}
    for key in fields:
        row,_,name=key.partition(".")
        if row in rows: available[key]=rows[row][name]
    return [(time,key) for time,key,_ in visible],available
fg=extra["fAudit"]
changed=deepcopy(fg)
data(changed,"ready")["duty"]="其他任务"
for at,phase,main,side,ks in d["walk"]+d["walk"][::-1]:
    prefix,got=toStation(fg,at)
    assert prefix==[(time,key) for time,key in audit if time<=at]
    assert set(got)=={key for key,t in fields.items() if t<=at}
    assert (got==toStation(changed,at)[1])==(at<[1512000,1])
    if at<[1512000,1]: assert side=="W" and "ready.duty" not in got
assert toStation(fg,[1512000,1])[1]["ready.duty"]=="W警戒"
assert "警戒" not in doc.split("|1488000/1|",1)[1].split("|1512000/1|",1)[0]
times={k:at[0] for at,k in audit}
assert times["arrive"]-data(extra["fAudit"],"plan")["due_ms"]==d["goal_ms"]
assert times["arrive"]-times["breach"]==d["breach_ms"]
gap=deepcopy(extra["fAudit"])
del gap["rows"]["accept"]
for at,_,_,_,_ in d["walk"]:
    gap["input"]["at"]=at
    if view(gap) is None: break
    last=at
assert at==[1540000,2] and last==d["missingAcceptStops"]
print("B08/09",len(catalog),"plugins",len(d["walk"]),"stops",len(guide),"refs, last",last)

test=V["B10"]
def applySteps(steps):
    history,ops,status=[],{},[]
    for actor,key,action,prev,body,allowed,expect,current in steps:
        content=(action,prev,body)
        if not allowed or actor!=test["author"]: result="rejected"
        elif key in ops:
            canonical,outcome,decidedAt=ops[key]
            result=outcome if content==canonical else "conflict"
        elif history and history[-1][0]=="withdraw": result="rejected"
        else:
            if prev!=len(history): result="conflict"
            else:
                history.append(content)
                result="accepted"
            ops[key]=(content,result,len(history))
        status.append((key,result,len(history)))
    return status,history,ops
steps=test["steps"]
status,history,ops=applySteps(steps)
beforeWithdraw=steps[:next(i for i,r in enumerate(steps) if r[1]=="h")]
prior,versions,decisions=applySteps(beforeWithdraw)
assert len(versions)==3
assert prior[-2:]==[("c","conflict",3),("b","accepted",3)]
for key,receipt in test["receiptsAtHead3"].items():
    assert list(decisions[key][1:])==receipt and decisions[key]==ops[key]
assert decisions["c"][0]==("revise",1,"直接投入")
assert decisions["d"][0]==("withdraw",1,None)
assert status==[(r[1],r[-2],r[-1]) for r in steps]
assert list(range(1,len(history)+1))==test["history"] and history[-1]==("withdraw",3,None)
assert applySteps([steps[0],steps[4],steps[1]])[0][-1]==("b","conflict",2)
print("B10",len(status),"steps",len(history),"versions",status[-2:])
```

执行命令如下。

```sh
python3 -B - <<'PY'
from pathlib import Path
root = Path("specs/012-ar-decision-review")
for part in ("proof/preflight.md","reviews/self-B.md"):
    src = (root/part).read_text().split(chr(96)*3+"python\n",1)[1].split(chr(96)*3,1)[0]
    exec(compile(src,part,"exec"))
PY
```

## 首差、修订和实际结果

- **首轮失败。** 契约摘要前缀 `847abb42fe1d`。B05 的 grid.panned 填成 (4,3.5)，代入 1 倍会把格 (5,3) 的中心从 (330,210) 送到 (360,210)，只平移 30，少 30 CSS 像素。正文公式与约定输入不变，镜心 x 应为 4.5−60/60＝3.5。修正样例后同一断言得到 (390,210)，从项目根重跑全部块。
- **B01～04。** 追溯表 T006、16B、两件设计和本自查相同 13 条。C.offer 与 B.prompt 字段相同。前置块拒 33 请求、核 6 种另授和 6 个控制。14 对同前缀的受限行及脚本内中性投影零差。乙左界改到 259337 时为空。施工往返可读条数 0、1、2、3、4、3、1，故意取整刻首多 c4196，4 退到 3 首撤 e2604。806＋13＝819。甲退回 929995 排除 1625105、1625149。SG U 失视时仍见 1#1、2#1，末见斥候 1000/1、(5.5,3.5)。片内 2100/2 读实启。
- **B05～07。** 两镜 × 两尺寸 × 七档 × U 地表 48 格共 1344 个格心，按几何正逆变换还原格号无差，包含离屏点，仅验数学映射。反例只验顶面取 (2,0)，侧壁覆盖时为 (2,1)。边在六个观察时点为关、开、开、开、关、关，排尾移至 1100 不能证明到达。格图 58 格通行、54 可选、48 按时。B07 先按预定反例右移，(6,3) 是作业点，不能作为可落地正例。另上移，736000 变 737000，增减各 5，95 变缺值，撤销恢复 95。模拟旧回复未更新撤销后节点。siteReview 获准五行与 B 分项摘要前缀 `0811a94a3df7`、`2c285dbaf960` 前后相同，仅核脚本中的局部编辑。
- **B08～10。** 逐个比对原目录、六票输入与输出。FG 核卷 11 站覆盖 13 行，1510000 的 spot 另列背景，晚 22000 与 12000 毫秒。删受理停在 1540000/1。修订按 16 步重放，受理版本 1、2、3、4，版 4 为撤回，无现行内容。交换 b、c 后 b 失败，仍仅一条写到 2。

## 独审退回后的复验

原件摘要前缀依次为正文 `09529dcb17e0`、契约 `9e28d0b03d7b`、自查 `01292d40fbe3`。首轮核卷只对全路径点名，漏查了两处逐点文字依据和一处冲突键重试。修订后按上述同一命令从头执行。

|首差|修改与反例|实际值|
|---|---|---|
|B07 把作业点擅自称为主金|只用 t.grid.jobs 的坐标作标签。改 756000/1 的 t.leave.cell 为 (4,5)，同时查首问、首问讲评和第二问|T1 及截至 740000/0 的 siteReview 五行不变。C 上移前后均覆盖 (6,3)、(5,1)。T2 可读内容随之改变。源摘要改核授权切片，整包摘要不进讲评|
|B09 首站合写了后续编队职责|按每站逐行核字段首个可用位置。只改 ready.duty，正走和倒查都比较|首站仅 plan，第二站加 spot。前两站的 W 仅取景，改职责零差。1512000/1 才能看到职责变化，退一步撤掉。11 站正反共 22 次前缀相符|
|B10 原脚本仅记成功键|复现 c 基于 1 冲突后，改前版为 2 再交，旧脚本误报 accepted 并推进到 3。现同时保留成功与冲突的原请求和裁决时版本|修订版 c、d 换前版重投均冲突，头版仍 2。g 新键才得 3，此后 c、b 同文重投仍分别返回原冲突与原受理，两原回执均属裁决时版本 2，核卷头版仍为 3。16 步仅 4 次追加|

**限度。** B01～B10 为作者核算，预期公开。脚本只核上述字段、样例数值和简化状态转移。密集视觉避让与逐帧遮挡、键盘焦点、真实读屏和声音、跨窗口并发与撤回、导出删除、恢复备份、授权及全通道不可辨、插件隔离、真机性能尚未实测。甲乙只对照纸面，未查原表或补坐标。真实引擎、模型原文与账单、学习成效均未验证。后续离线演示和独审另留证。

## R2 复验 · B01 题面输入

本轮只修订自查，保留上次退回记录。旧自查摘要 `1c958240c2f4`。复验输入为 T003 前置 `2c05b1db43f7`、公共样例 `3f6e3bc6a119`、C 契约 `581d7da322fa`、B 正文 `d2da139d77e0` 与 B 契约 `fc9f861e770a`。运行时直接读取同包 C 自查首个 Python 块，使用同一判题结果。摘要取 SHA-256 前 12 位。

- **旧稿首差。** t.crew 的误差为 [723999,724001] 时，T003 已撤整组。旧 neutral 仍取 t.grid，抛出 KeyError。单删 t.grid 也同样异常。t.crew 错放 ledger 仍有几何，另添 hiddenOrder 时多余字段进入结果。原测试只看正常前缀，没有覆盖撤题路径。
- **修订。** 先由 C 派发判据核 T003 的受限投影，只继续处理获准题型。抽取专用几何字段，不返回原记录。无题时不给图层、选区或命中输入。合法空窗和无权在供方分开核。额外对照保留 F.route 缺外路全程保证时的给定题，不把未知当成保证。
- **时界复验。** 在 T.past 的 t.old、t.order、t.leave、t.hidden 上各加 ±1 ms，4 次投影都与 T1 相同，仍有 48 个准时格。保留 t.old 误差再给 t.crew 加 ±1 ms，A 的格图和 B 的题面均撤去。只清 t.crew 误差即恢复原题面和 48 格。改该行到 ledger 时再撤，改回 staff 时恢复。
- **完整性复验。** T1、T2、F、YV 共 11 条必要行。逐行越界、缺失、错轨各 11 次，逐项删 69 个必要字段，4 次改授权代次，均无题面、无异常。11 次去掉跨界误差均恢复，11 行各加 hiddenOrder 均与原投影相同。14 对受限前缀和 B02～B10 同程序重跑通过。结论仅限本页声明的几何与文字定位样例。
