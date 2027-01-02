"""009 r1 T075、T076 · 第五版纯合成验算。python3.12 -IBS 11D2-training.py"""
from collections import Counter
from fractions import Fraction as Q
from itertools import permutations, product
from pathlib import Path
from copy import deepcopy
from hashlib import sha256
import csv
import json


def catalogue():
    def rows(pattern):
        for name in sorted(Path(__file__).parent.glob(pattern)):
            with name.open(encoding="utf-8") as handle:
                yield from csv.DictReader(handle)
    keys = """k0.domain k0.signal k0.scale k0.trigger k0.cash k0.mapframe
    k1.subject k1.opportunities k1.latency k1.steps k1.terminal k1.completion
    k1.parallel k1.switch k1.visit k1.recognition k1.notice k1.repair k1.recovery
    k1.stability k1.loss k1.load k1.trend k1.novel k1.transfer k2.capacity k2.funding
    k3.visible k3.admissible k3.lesson k3.deviation k4.confidence k6.promise k6.joint""".split()
    questions = Counter(r["维度"] for r in rows("11C1-K??.csv"))
    features = Counter(r["键"] for r in rows("11C2-K??.csv"))
    for key in keys:
        assert questions["q."+key] == features[key] == 1, key
    edges = [(r["端口"], r["输入"]) for r in rows("11C3-X??.csv")]
    for port, provider in zip("X06.b.4 X06.b.5 X18.d.1 X18.d.4 X18.d.5".split(),
                              "P06.1 P06.5 X18.c X18.a X18.b".split(), strict=True):
        assert edges.count((port, provider)) == 1
    return len(keys)


# 字段是同题同代已验原证的投影，时间为精确游戏毫秒。
BASE = dict(camera=True, shown=True, blind=None, order=159000, a=162000, b=152000,
            cut=160000, start=140000, broken=None, shared=False, right=True,
            inclusive=False, edition="T1")


def combine(values):
    if len(values) == 3 and any(type(v) is not bool for v in values):
        return "U"
    if any(v is False for v in values):
        return "F"
    return "S" if all(v is True for v in values) else "U"


def scene(x):
    ca, cb = x["cut"], 155000
    a, b, pause = x["a"], x["b"], x["broken"]
    overlap = max(0, min(ca, cb)-max(x["start"], 144000))
    def timely(t, cut):
        if t is not None:
            return t < cut or (x["inclusive"] and t == cut)
    joint = combine((timely(a, ca), timely(b, cb)))
    if not overlap or x["shared"] is True or x["right"] is False:
        joint = "-"
    elif x["right"] is not True or x["shared"] is not False:
        joint = "U"
    return dict(response=146000-144000, visit=5000 if x["camera"] else None,
                back=156000 if x["camera"] else None, orderA=ca-x["order"],
                A=ca-a if a is not None else None, B=cb-b if b is not None else None,
                both=joint, overlap=overlap,
                recognition=x["blind"] if x["camera"] and x["shown"] else None,
                recovery=a-pause if None not in (a, pause) and pause < a else None)


def scene_trials():
    def test(**patch):
        return scene(BASE | patch)
    original = test()
    assert original == dict(response=2000, visit=5000, back=156000, orderA=1000,
                            A=-2000, B=3000, both="F", overlap=11000,
                            recognition=None, recovery=None)
    assert test(camera=False) == original | dict(visit=None, back=None)
    assert test(a=None) == original | dict(A=None, both="U")
    assert test(b=None)["both"] == "F" and test(a=None, b=None)["both"] == "U"
    assert test(broken=148000)["recovery"] == 14000
    assert test(broken=163000)["recovery"] is None
    assert test(camera=False, a=159500)["both"] == "S"
    assert test(camera=False, broken=148400, a=159800)["recovery"] == 11400
    assert test(start=155000)["both"] == test(shared=True)["both"] == "-"
    assert test(right=None)["both"] == "U"
    assert test(a=160000)["both"] == "F" and test(a=160000, inclusive=True)["both"] == "S"
    assert test(blind=True)["recognition"] and test(blind=True, shown=False)["recognition"] is None
    assert [160000-t-1 for t in [3000,6000]] == [156999,153999]
    assert [6000-3000-1000-r for r in [1000,3000]] == [1000,-1000]
    return original | {"keys":catalogue()}


def stats(counts):
    s, f, u = counts[:3]
    n, e = s+f, s+f+u
    return [Q(s,n) if n else None, Q(n,e) if e else None,
            Q(s,e) if e else None, Q(s+u,e) if e else None]


def loss(first, second, paired=True):
    a,b = stats(first),stats(second)
    if paired is True and None not in (a[0], b[0]):
        return [100*(a[i]-b[j]) for i,j in [(0,0),(2,3),(3,2)]]


def c04(window=(405000,410000), cut=407000, expiry=None, full=True, recognition=None,
        feasible=None, superior=None, idle=None, *, right=True):
    """C04 单路课堂题。默认仅供已核权、同钟且截止事件顺序已知的固定样例。"""
    if right is not True:
        return {"state":"UNAVAILABLE"}

    def empty(state):
        return [None,None,None,None,state,None,False]

    def ms(t):
        return type(t) is int and 0 <= t < 2**63

    def flag(v):
        return v is None or type(v) is bool

    # 先验原窗。不得先按目标或截止裁剪，再用空交集掩盖时序矛盾。
    if window is not None and (type(window) not in (tuple,list) or len(window)!=2):
        return empty("拒收")
    start,end = window if window is not None else (None,None)
    if any(t is not None and not ms(t) for t in (start,end)):
        return empty("拒收")
    if start is not None and end is not None and start>end:
        return empty("冲突")
    if (any(t is not None and not ms(t) for t in (cut,expiry))
            or not all(map(flag,(full,feasible,superior,idle)))):
        return empty("拒收")
    if recognition is not None:
        if type(recognition) not in (tuple,list) or len(recognition)!=3:
            return empty("拒收")
        stimulus,lock,answer = recognition
        if not flag(answer) or any(t is not None and not ms(t) for t in (stimulus,lock)):
            return empty("拒收")
    if None in (start,end,cut):
        return empty("待核")

    # 合法的 [t,t) 为空。本题已证同刻事件先于锁题，故 cut 本身可取。
    lo, hi = max(400000,start), min(460000,end,cut+1)
    if lo >= hi:
        return empty("未见" if full is True else "待核")
    state = ("现见" if hi == cut+1 else "时效待核" if expiry is None else
             "仍有效" if cut < expiry else "历史已过期")
    hit = None
    if recognition is not None and stimulus is not None and lock is not None:
        if lo <= stimulus < hi and stimulus < lock <= cut:
            hit = answer
    blame = state in ("现见","仍有效") and all(v is True for v in (feasible,superior,idle,hit))
    return [lo if full is True else None, lo, hi-1, cut-hi+1, state, hit, blame]


def report(delivered, duty, alternative, matters, omitted):
    if delivered is True or alternative is True:
        return "辨识"
    if delivered is False and alternative is False and all(v is True for v in (duty,matters,omitted)):
        return "报点"
    return "补证"


def c04_trials():
    # 独立逐毫秒数点，在对象起止和锁题处各取五点。先送原窗，再比全部七格。
    counts = Counter()
    for anchor in (400000,407000,460000):
        points = range(anchor-2,anchor+3)
        for start,end,cut in product(points,repeat=3):
            seen = [t for t in range(start,end) if 400000<=t<460000 and t<=cut]
            for full,expiry in product((True,False,None),(None,cut,cut+1)):
                want = [None,None,None,None,None,None,False]
                if start>end:
                    want[4] = "冲突"
                elif not seen:
                    want[4] = "未见" if full is True else "待核"
                else:
                    want[:4] = [seen[0] if full is True else None,seen[0],seen[-1],cut-seen[-1]]
                    want[4] = ("现见" if cut in seen else "时效待核" if expiry is None
                               else "历史已过期" if expiry==cut else "仍有效")
                assert c04((start,end),cut,expiry,full)==want
                counts[want[4]]+=1
    assert counts.total()==3375 and counts["冲突"]==1350

    # 倒置、半缺、类型错误及撤权都不能以空充答，恢复原件后才重算。
    known = dict(recognition=(405000,406000,True),feasible=True,superior=True,idle=True)
    def check(reason,**change):
        assert c04(**(known|change))==[None,None,None,None,reason,None,False]
    for window in (None,(405000,None),(None,404999),(None,None)):
        check("待核",window=window)
    check("待核",cut=None)
    check("冲突",window=(405000,404999),cut=None,full=False)
    for bad in (-1,2**63,True,0.0,"405000",[],{}):
        check("拒收",window=(bad,None))
        check("拒收",window=(None,bad))
        check("拒收",cut=bad)
        check("拒收",expiry=bad)
        check("拒收",recognition=(bad,406000,True))
    for bad in ((),(405000,),[405000,406000,407000],{},1,"ab"):
        check("拒收",window=bad)
    for k in ("full","feasible","superior","idle"):
        check("拒收",**{k:1})
    for bad in ([],1,(405000,None,1),(405000,False,True)):
        check("拒收",recognition=bad)
    for partial in ((None,406000,True),(405000,None,True),(405000,406000,None)):
        assert c04(**(known|dict(recognition=partial)))==[405000,405000,407000,0,"现见",None,False]
    for right in (False,None,1):
        for window in (None,(405000,404999),(405000,410000),object()):
            assert c04(window,right=right,**known)=={"state":"UNAVAILABLE"}
    check("冲突",window=(405000,404999))
    check("未见",window=(405000,405000))
    check("待核",window=(405000,405000),full=False)
    assert c04([405000,410000],**known)==[405000,405000,407000,0,"现见",True,True]
    return dict(counts)


def coach():
    c04_trials()
    narrow = (405000,406000)
    cases = [c04(narrow,expiry=t) for t in (407000,408000)]
    cases += [c04((405000,405000)), c04(None), c04((407000,408000)),
              c04((408000,409000)), c04(narrow,full=False)]
    assert [r[4] for r in cases] == ["历史已过期","仍有效","未见","待核","现见","未见","时效待核"]
    assert cases[-1][:2] == [None,405000]
    assert c04(narrow) == [405000,405000,405999,1001,"时效待核",None,False]
    known = dict(feasible=True, superior=True, idle=True, recognition=(405000,406000,True))
    variants = [c04(narrow,recognition=r) for r in
                (known["recognition"],(405000,406000,False),(404999,406000,True),(405000,407001,True),None)]
    assert [v[5] for v in variants] == [True,False,None,None,None] and not any(v[6] for v in variants)
    assert [c04(narrow, **(known | dict(expiry=408000) | patch))[6] for patch in
            ({},dict(expiry=407000),dict(superior=None),dict(recognition=None))] == [True,False,False,False]
    assert [report(*args) for args in [(True,True,False,True,False),(False,True,False,True,True),
        (None,True,False,True,True),(False,None,True,True,None),(False,None,False,True,True),
        (False,True,False,False,True),(False,True,False,True,False)]] == ["辨识","报点","补证","辨识","补证","补证","补证"]
    assert [cash >= 50 for cash in (50,49)] == [True,False]

    losses = [loss(a,b) for a,b in [((19,1,0),(15,5,0)),((8,2,0),(9,1,0)),((9,1,0),(6,0,4)),
                                     ((9,1,0),(3,7,0)),((1,9,0),(3,7,0)),((8,2,0),(6,2,2))]]
    assert losses == [[20]*3,[-10]*3,[-10,-10,30],[60]*3,[-20]*3,[5,0,20]]
    assert loss((1,0,0),(1,0,0),False) is loss((1,0,0),(0,0,2)) is None
    assert stats((0,0,2))[:2] == [None,0] and stats((0,0,0))[:2] == [None,None]
    def trend(same=True,complete=True):
        rows = [[2000]*8+[4000,5000],[3000]*8+[8000,9000]]
        if same and complete and all(len(r)>=10 for r in rows):
            before,after = [sorted(r)[(9*len(r)-1)//10] for r in rows]
            return after-before
    assert [trend(),trend(False),trend(complete=False)] == [4000,None,None]
    return dict(loss_pp=[[str(q) for q in r] for r in losses], C04=c04(narrow), p90_delta=trend())


# 一题一轮的服务端字段投影及屏障，授权为逐渠道已验的当前许可。
def view(role, phase, channel, right, future, private=True):
    if right is not True or role=="访客" or (phase==0 and role!="备课"):
        return {}
    if channel in ("分享","导出","书签") and phase<3:
        return {}
    projection = {"prefix":(140000,144000,146000,149000)}
    if role=="备课" and channel=="题面":
        projection["answer"] = future
    elif phase>=3 and channel in ("题面","分享","导出","书签"):
        projection["review"] = future
    if phase>=3 and role=="甲" and channel=="题面" and private is True:
        projection["private"] = "甲的反馈"
    return projection


def grade(checks, known=True):
    if known is not True:
        return "待复评"
    if any(v is False for v in checks):
        return "否决"
    return "通过" if len(checks)==4 and all(v is True for v in checks) else "待补证"


def ancestors(item,parents,trail=()):
    if item in trail or item not in parents:
        return None
    result={item}
    for name in parents[item]:
        branch=ancestors(name,parents,trail+(item,))
        if branch is None:
            return None
        result.update(branch)
    return result


def exposed(candidate,seen,parents):
    roots=ancestors(candidate,parents)
    if roots is None or seen is None:
        return None
    unknown=False
    for item in seen:
        source=ancestors(item,parents)
        if source is None:
            unknown=True
        elif source & roots:
            return True
    return None if unknown else False


def hint(received, locked, before=None):
    if received is None:
        return "待核"
    if received == locked:
        return "辅助" if before is True else "独立" if before is False else "待核"
    return "辅助" if received < locked else "独立"


def classroom():
    roles = ["甲","乙","投屏","备课","访客"]
    channels = "题面 请求 缓存 缩略图 提示 分享 导出 书签".split()
    checked = 0
    for r,p,c,a in product(roles,range(5),channels,[False,True]):
        row = view(r,p,c,a,1)
        if not a or r=="访客":
            assert not row
        if p<3 and r!="备课":
            assert row == view(r,p,c,a,2) and set(row)<={"prefix"}
        if "private" in row:
            assert p>=3 and r=="甲" and c=="题面" and "private" not in view(r,p,c,a,1,False)
        checked += 1

    assert not view("甲",3,"题面",1,7) and checked==400
    assert [set(view(r,p,"题面",True,1)) for r,p in
        [("甲",1),("投屏",2),("甲",3),("乙",3)]] == [
        {"prefix"},{"prefix"},{"prefix","review","private"},{"prefix","review"}]
    locked = {}
    rooms={"一":{"甲"},"二":{"甲","乙"}}
    def submit(room,user,key,answer,t=2,right=True):
        person = {"旧号":"甲"}.get(user,user)
        if right is not True or person not in rooms[room]:
            return "拒读"
        if person in locked:
            return "回执" if locked[person]==(key,answer) else "拒改"
        if t>=10 or opened:
            return "拒迟"
        locked[person]=(key,answer)
        return "已锁"
    signed={}
    def reveal(closed,permit=True):
        expected={(room,p) for room in rooms for p in rooms[room]}
        return (permit is True and closed==rooms.keys() and signed.keys()==expected and
                all(p in locked and signed[room,p]==locked[p][0] for room,p in expected))
    opened = False
    assert [submit("一","甲",1,"查"),submit("二","旧号",1,"查"),submit("二","甲",1,"改"),
            submit("二","甲",2,"查"),submit("一","甲",1,"查",right=False)] == [
            "已锁","回执","拒改","拒改","拒读"]
    signed["一","甲"]=1
    full={"一","二"}
    assert not reveal({"一"}) and not reveal(full)
    assert submit("二","乙",3,"答",10)=="拒迟" and len(locked)==1
    # 另一路课前回放，乙在截止前已交。
    assert submit("二","乙",3,"答",9)=="已锁"
    signed["二","乙"]=3
    assert not reveal(full)
    signed["二","甲"]=3
    assert not reveal(full)
    signed["二","甲"]=1
    assert not reveal({"一"}) and not reveal(full,False)
    opened=reveal(full)
    assert opened and len(locked)==2
    initial = (True,True,False,True)
    revised = (True,)*4
    assert [grade(initial),grade(revised,False),grade(revised),grade(initial),grade((True,)*3+(1,))] == [
        "否决","待复评","通过","否决","待补证"]
    source=Path(__file__).resolve().parents[1]/"12-wiki-data"/"12C-roots.json"
    parents=json.loads(source.read_text(encoding="utf8"))["parents"]
    def offer(log,q="FG-02/B"):
        return all(exposed(q,log.get(p),parents) is False for p in ("甲","乙"))
    assert [offer(d) for d in ({"甲":[],"乙":[]},{"甲":["FG-02"],"乙":[]},{"甲":[],"乙":["bankB/q9"]},
                                {"甲":[]},{})] == [True,False,False,False,False]
    assert offer({"甲":["bankB/q9"],"乙":[]},"FG-04/A")
    assert exposed("FG-01/A",["bankB/multi"],parents)
    assert exposed("FG-02/B",["未知","FG-03/A"],parents)
    assert exposed("FG-02/B",["未知"],parents) is None
    assert exposed("FG-02/B",[],parents|{"FG-02":["FG-02/B"]}) is None
    assert not exposed("FG-01/A",["FG-02/B"],parents)
    chronology=[hint(t,14000,order) for t,order in [(13999,None),(14000,None),(14000,True),
                                                       (14000,False),(14001,None),(None,None)]]
    assert chronology==["辅助","待核","辅助","独立","独立","待核"]
    assert hint(14001,16000)=="辅助"
    # COA5 另五位独立可判四中。锁后是否影响未完成操作及后题须单查。
    def independent(receipt,others_clear):
        state=hint(receipt,14000)
        n=5+int(state=="独立")
        return n-1,n,(state=="独立" and others_clear is True)
    assert [independent(t,clear) for t,clear in [(13999,True),(14000,True),(14001,True),
                                                (14001,False)]]==[
        (4,5,False),(4,5,False),(5,6,True),(5,6,False)]
    return dict(projections=checked,locked=len(locked),hints=chronology,
                first=grade(initial),review=grade(revised),transfer=None)


def profile():
    pool = [("反证","判断",1,2,True,"胜"),("返回","恢复",1,1,True,"败"),
            ("双线","恢复",2,3,True,"胜"),("越权","判断",1,4,False,"败")]
    def schedule(goal,stable=False,limit=2,bank=pool,diagnosis=True):
        if limit<=0:
            return ["停止"]
        if diagnosis is not True:
            return ["补诊"]
        choices=[(-n,cost,key) for key,target,cost,n,allowed,_ in bank if
                 allowed is True and target==goal and cost<=limit and (cost==1 or stable is True)]
        if not choices:
            return ["缺题"]
        return [min(choices)[2]]*(2 if goal=="恢复" and stable is True and limit==1 else 1)
    plans=[schedule("判断"),schedule("恢复"),schedule("恢复",True),schedule("恢复",True,1)]
    assert plans==[["反证"],["返回"],["双线"],["返回","返回"]]
    assert schedule("恢复",limit=0)==["停止"] and schedule("恢复",bank=[])==["缺题"]
    assert schedule("恢复",diagnosis=1)==["补诊"]
    tie=[("练习0","判断",1,2,True,0),("练习1","判断",1,2,True,1)]
    assert all(schedule("判断",bank=items)==["练习0"] for items in
               (tie, list(reversed(tie)), [r[:-1]+(1-r[-1],) for r in tie]))
    old=dict(source="甲局",build="旧构建",observer="甲",cutoff=(149000,2),facts=(140,144,146,149),
             solutions=("返镜","远程"),rubric="R1",hints=())
    assert sum((old | {k:None})!=old for k in old)==8
    grades=[(True,None)]*3+[(False,Q(9,10))]
    bias=[c-v for v,c in grades if c is not None and c>=Q(9,10)]
    assert bias == [Q(9,10)]
    return dict(judgment=[sum(v for v,c in grades),len(grades)],completed=[sum((1,0)),2],
                bias_pp=100*int(bias[0]*10)//10,bias_n=len(bias),transfer=None,plans=plans,
                targets=["判断","恢复","异局"])


DAY=86400000
PEOPLE={"甲":"甲","旧号":"甲","评一":"评一","评一副":"评一","评二":"评二",
        "评三":"评三","作者":"作者","乙":"乙"}
PLAN=range(1,5)
# 预分派与 N30 的独立原答登记。接收时不可从首到行生成。
ORIGINAL={i:(f"答{i}", f"题{i}.1", f"轮{i}", "旧三项") for i in PLAN}
REVIEWERS={"评一","评二","评三"}


def sample():
    return [dict(slot=i, order=i, key=f"答{i}", learner="甲", period="甲期", phase=1 if i<3 else 2,
                 time=0 if i<3 else 9*DAY, skill="恢复", series=f"组{i}", match=f"图{i}",
                 known=True, exposure_ok=True, shown=True, approved=True, mode="未见迁移",
                 locked_first=True, live=True, opportunity=True, hint=False, matched=True,
                 equivalent=True, absent=False, feedback=True, correct=True, done=True, restored=True,
                 edition=f"题{i}.1", round=f"轮{i}", rubric="旧三项")
            for i in PLAN]


def valid_mark(row):
    i=row.get("slot")
    if (type(i) is not int or i not in ORIGINAL or
            tuple(row.get(k) for k in ("key","edition","round","rubric"))!=ORIGINAL[i] or
            type(row.get("learner")) is not str or PEOPLE.get(row["learner"])!="甲"):
        return None
    if "appeal" not in row:
        return row.get("correct") if type(row.get("correct")) is bool else None
    case=row["appeal"]
    if not isinstance(case,dict) or case.get("evidence") is not True:
        return None

    binding=(row["key"], row["edition"], row["rubric"], "申诉1")
    bound=case.get("binding")
    if not isinstance(bound,(list,tuple)) or tuple(bound)!=binding:
        return None
    votes=case.get("votes",())
    if not isinstance(votes,(list,tuple)) or len(votes)!=2:
        return None
    actors={"作者",PEOPLE[row["learner"]],None}
    def read(ballot):
        if not isinstance(ballot,(list,tuple)) or len(ballot)!=3 or type(ballot[0]) is not str:
            return None
        name,decision,authorized=ballot
        if authorized is not True:
            return None
        actor=PEOPLE.get(name)
        if actor not in REVIEWERS or actor in actors or type(decision) is not bool:
            return None
        actors.add(actor)
        return decision
    a,b=map(read,votes)
    if a is None or b is None:
        return None
    if a==b:
        return a
    return read(case["chair"]) if case.get("chair") else None


def typed(x):
    return json.dumps(x,sort_keys=True,ensure_ascii=False)


def eligibility(i, row):
    key, edition, lesson, rule = ORIGINAL[i]
    if row.get("key") != key:
        return "答卷错绑"
    if (row.get("edition"),row.get("round"),row.get("rubric")) != (edition,lesson,rule):
        return "题轮错版"
    if type(row.get("phase")) is not int or row["phase"] != (1 if i<3 else 2):
        return "批次不符"
    if not (0<=row["time"]<DAY if i<3 else 7*DAY<=row["time"]<=14*DAY):
        return "时距不符"
    for name,expected,fail in (("skill","恢复","技能不符"),("period","甲期","期次不符"),
                               ("mode","未见迁移","模式不符")):
        if row.get(name)!=expected:
            return fail
    for name,expected,fail,missing in [
            ("locked_first",True,"非首答","首答待核"),
            ("live",True,"非实操","实操资格待核"),
            ("absent",False,"失访","出席待核"),
            ("opportunity",True,"无机会","机会待核"),
            ("hint",False,"辅助","提示待核"),
            ("matched",True,"异难","难度待核"),
            ("equivalent",True,"机制不等价","机制待核")]:
        value=row.get(name)
        if value is not expected:
            return fail if type(value) is bool else missing


def authorized_ballot(value, canonical):
    if not isinstance(value,(tuple,list)) or len(value)!=3 or value[2] is not True:
        return None
    name,decision,_=value
    if canonical and type(name) is str and PEOPLE.get(name) in REVIEWERS:
        name=PEOPLE[name]
    return [name,decision,True]


def permitted_case(value, canonical):
    # 已登记而无获权证据仍保留键，不得将它投回“没有申诉”。
    if type(value) is not dict or value.get("evidence") is not True:
        return None
    case={k:v for k,v in value.items() if k not in ("votes","chair")}
    votes=value.get("votes")
    if isinstance(votes,(tuple,list)):
        case["votes"]=[authorized_ballot(v,canonical) for v in votes]
    elif "votes" in value:
        case["votes"]=None
    if "chair" in value:
        case["chair"]=authorized_ballot(value["chair"],canonical)
    return case


def project(row, coverage=True, score=True, canonical=True):
    # 按位置核准展示和评分，裁好原票再转换账号。未获权分支只查许可内栏目。
    coverage=coverage is True and row.get("exposure_ok") is True
    score=score is True and row.get("approved") is True
    fields=("slot","order","time")
    if coverage:
        fields+=("learner","shown","series","match")
    if coverage and score:
        fields=tuple(k for k in row if k!="appeal")
    out={k:row[k] for k in fields if k in row}
    out.update(approved=score,exposure_ok=coverage)
    learner=out.get("learner")
    if canonical and type(learner) is str:
        out["learner"]=PEOPLE.get(learner,learner)
    if coverage and score and "appeal" in row:
        out["appeal"]=permitted_case(row["appeal"],canonical)
    return out


def register(rows):
    queues={i:[] for i in PLAN}
    broken=False
    for row in rows:
        i=row.get("slot")
        if type(i) is not int or i not in PLAN:
            broken=True
        else:
            queues[i].append(row)
    return queues,broken


def slot_rights(batch):
    return (all(x.get("exposure_ok") is True for x in batch),
            all(x.get("approved") is True for x in batch))


def provenance(rows):
    # 仅授予审计用途。只存许可交集内、尚未替换账号的可读内容指纹。
    queues,_=register(rows)
    log=[]
    for batch in queues.values():
        coverage,score=slot_rights(batch)
        accounts=set()
        receipts=set()
        if coverage:
            for row in batch:
                view=project(row,coverage,score,False)
                name=view.get("learner")
                if type(name) is str and name:
                    accounts.add(name)
                receipts.add(sha256(typed(view).encode("utf8")).hexdigest())
        log.append({"accounts":sorted(accounts),"receipts":sorted(receipts)})
    return log


def evaluate(rows):
    queues,broken=register(rows)
    slots={i:{} for i in PLAN}
    for i,batch in queues.items():
        coverage,score=slot_rights(batch)
        for receipt in batch:
            row=project(receipt,coverage,score)
            slots[i][typed(row)]=row

    results=[]
    history=set()
    gaps=set()
    previous=None
    for i,submissions in slots.items():
        if not submissions:
            gaps.add(i)
            results.append(("-","缺位",None,sorted(gaps)))
            continue
        # 同位不同评分只暂停该答。曝光据独立确认的开题回执；
        # 展示本身也有冲突时，不能按来件顺序选一份。
        exposures={typed({k:r.get(k) for k in ("order","time","learner","shown","series",
                                                "match","exposure_ok")}) for r in submissions.values()}
        if len(exposures)>1:
            gaps.add(i)
            results.append(("-","同位冲突",None,sorted(gaps)))
            continue
        r=next(iter(submissions.values()))
        now=r.get("time")
        ordered=(not broken and type(r.get("order")) is int and r["order"]==i and
                 type(now) is int and (previous is None or previous<=now))
        if ordered:
            previous=now
        person=PEOPLE.get(r["learner"]) if type(r.get("learner")) is str else None
        shown=r.get("shown")
        roots={(k,r[k]) for k in ("series","match")
               if (type(r.get(k)) is str and r[k]) or (type(r.get(k)) is int and r[k]>0)}
        has_access=r.get("exposure_ok") is True
        seen=bool(roots & history)
        if not ordered or not has_access or person is None or (person=="甲" and
                (type(shown) is not bool or (shown and len(roots)<2))):
            gaps.add(i)
        if ordered and has_access and person=="甲" and shown is True:
            history.update(roots)  # 即使另一条链缺证，已合法核到的根仍独立有效。
        missing=sorted(gaps)
        if len(submissions)>1:
            reason="同位冲突"
        elif not ordered:
            reason="时序待核"
        elif r.get("approved") is not True:
            reason="成绩停用"
        elif not has_access:
            reason="曝光待核"
        elif person is None:
            reason="主体待核"
        elif person!="甲":
            reason="主体不符"
        elif seen:
            reason="已见"
        elif shown is False:
            reason="未展示"
        elif missing or r.get("known") is not True:
            reason="曝光待核"
        else:
            reason=eligibility(i,r)
        if reason:
            results.append(("-",reason,None,missing))
            continue
        done=r.get("done")
        recovery=r.get("restored") if r.get("feedback") is True else None
        evidence=[valid_mark(r), done if type(done) is bool else None,
                  recovery if type(recovery) is bool else None]
        status=combine(evidence)
        if evidence[0] is None:
            reason="申诉待核" if "appeal" in r else "判断待核"
        elif evidence[1] is None:
            reason="实操待核"
        elif evidence[2] is None:
            reason="恢复待核"
        else:
            reason="达标" if status=="S" else "未达"
        results.append((status,reason,evidence,missing))
    return results


def positions(rows):
    return [[status,reason] for status,reason,_,_ in evaluate(rows)]


def audit(rows):
    results=[[state,why if state=="-" else items] for state,why,items,_ in evaluate(rows)]
    def count(start):
        return [sum(v==s for v,_ in results[start:start+2]) for s in "SFU-"]
    return count(0),count(2),results


def summary(rows):
    first,delay,_=audit(rows)
    return {"first":[first[0],sum(first[:2])],"delay":[delay[0],sum(delay[:2])],
            "pass":first[0]==delay[0]==2}


def transfer():
    frozen=sample()
    def change(i=4,**patch):
        return [r if i!=r["slot"] else r|patch for r in sample()]
    def outcome(**patch):
        return audit(change(**patch))[1]
    base=summary(frozen)
    assert base=={"first":[2,2],"delay":[2,2],"pass":True}
    skip,undecided,failed,passed = ([1,0,0,1],[1,0,1,0],[1,1,0,0],[2,0,0,0])
    disqualify=[dict(series="组1"),dict(match="图3"),dict(known=False),dict(opportunity=False),dict(hint=True),
         dict(matched=False),dict(equivalent=False),dict(absent=True),dict(time=6*DAY),dict(approved=False),
         dict(learner="乙"),dict(skill="识别"),dict(period="乙期"),dict(phase=1),dict(mode="复习"),
         dict(live=False),dict(locked_first=False),dict(opportunity=None),dict(equivalent=None),
         dict(edition="题4.2"),dict(round="轮3"),dict(rubric="新两项"),dict(phase=2.0)]
    assert all(outcome(**patch)==skip for patch in disqualify)
    unjudged=[dict(correct=m) for m in ("待裁决",None,1)]+[dict(restored=None),dict(done=None),dict(feedback=False)]
    assert all(outcome(**patch)==undecided for patch in unjudged)
    assert outcome(restored=False)==failed and outcome(restored=True)==passed
    assert outcome(done=None,restored=False)==undecided
    days=[(1,-100),(2,50),(2,100),(1,1000),(3,699),(3,700),(4,1400),(4,1401)]
    assert [summary(change(i,time=d*DAY//100))["pass"] for i,d in days]==[
        False,True,False,False,False,True,True,False]
    assert summary(change(2,time=DAY-1))["pass"] and not summary(change(4,time=14*DAY+1))["pass"]

    tail=frozen[-1]
    swapped=change(order=3)
    swapped[2]["order"]=4
    assert [summary(rs)["pass"] for rs in (frozen[::-1],frozen+[tail],swapped,change(time=8*DAY),
        change(key="答3"),frozen+[tail|dict(correct=False)],frozen[:-1],frozen+[tail|dict(correct=1)])] == [
        True,True,False,False,False,False,False,False]
    for k in tail:
        assert not summary(change(**{k:None}))["pass"],k
        assert not summary(frozen[:-1]+[{a:b for a,b in tail.items() if a!=k}])["pass"],k
    yes=("评一",True,True)
    no=("评二",False,True)
    case=dict(binding=("答4","题4.1","旧三项","申诉1"),evidence=True,votes=(yes,no))
    def appeal(**patch):
        return outcome(correct=False,appeal=case|patch)
    assert [appeal(chair=v) for v in (None,yes,("评三",True,True),("评三",False,True))]==[
        undecided,undecided,passed,failed]
    assert appeal(binding=("答3","题4.1","旧三项","申诉1"))==undecided
    assert appeal(votes=(yes,))==appeal(evidence=False)==undecided
    assert appeal(votes=(yes,("评二",True,True)))==passed
    for name in ["甲","旧号","评一副","未登记","作者","评一"]:
        assert appeal(chair=(name,True,True))==appeal(votes=(yes,(name,True,True)))==undecided
    assert appeal(chair=("评三",True,False))==appeal(votes=(yes,("评二",True,False)))==undecided
    prior=change(series="组1")
    withdrawn=deepcopy(prior)
    withdrawn[0]={k:prior[0][k] for k in "learner slot order time exposure_ok series match shown".split()}
    withdrawn[0]["approved"]=False
    assert audit(prior)[:2]==(passed,skip)
    assert audit(withdrawn[::-1])[:2]==(skip,skip)
    withdrawn[0]=dict(slot=1,order=1,time=0,approved=False,exposure_ok=False)
    assert audit(withdrawn)[:2]==([0,0,0,2],[0,0,0,2])
    assert audit(change(exposure_ok=False))[:2]==(passed,skip)
    for patch in [dict(skill="识别"),dict(period="乙期"),dict(hint=True),dict(learner="旧号")]:
        assert audit([prior[0]|patch]+prior[1:])[1]==skip
    for patch in [dict(learner="乙"),dict(shown=False)]:
        assert audit([prior[0]|patch]+prior[1:])[1]==passed
    assert outcome(series="图1")==passed
    assert frozen==sample()
    return base,dict(seen=outcome(series="组1"),conflict=appeal(),fail=outcome(restored=False),
                     unknown=outcome(restored=None))


def course_review(rows, *, private=True, schedule=True, diagnosis=True):
    # 仅限同时获权查「预定复测后如何处理」的教练。普通课程另走 profile。
    if private is not True:
        return {"status":"不可用"}
    rows=list(rows)
    records=evaluate(rows)
    report=summary(rows)
    report["positions"]=[[state,why] for state,why,_,_ in records]
    report["gaps"]=[gaps for *_,gaps in records]
    report["actions"]=[]
    for state,why,evidence,_ in records:
        if why=="已见":
            action="换独立题"
        elif why=="曝光待核":
            action="补曝光权与覆盖"
        elif why in {"答卷错绑","题轮错版","同位冲突","缺位"}:
            action="核原答登记"
        elif why=="申诉待核":
            action="复核申诉"
        elif why=="成绩停用":
            action="停用"
        elif state=="F":
            action="复核失守分项"
        elif state=="S":
            action="留档"
        else:
            action={
                "主体待核":"核本人映射","主体不符":"另核本人原卷","未展示":"核分派及展示",
                "时序待核":"核同钟开题记录","时距不符":"按保持窗另测","批次不符":"核原分派批次",
                "非首答":"另取未见首试","首答待核":"核服务器原答和揭晓顺序",
                "非实操":"另取独立实操","实操资格待核":"核新局实操身份",
                "无机会":"另选有机会的新局","机会待核":"核可控任务窗",
                "辅助":"另测无辅助任务","提示待核":"核提示实收先后",
                "异难":"按同难另测","难度待核":"核同难同设备档",
                "机制不等价":"重选同机制局","机制待核":"核地图通行目标和时限",
                "失访":"保留缺位并安排回访","出席待核":"核出席回执",
                "判断待核":"补原判依据","实操待核":"补同根完成反馈","恢复待核":"补中断及首次恢复反馈",
                "技能不符":"核原技能题组","期次不符":"核本期档案","模式不符":"另核未见迁移首试",
            }[why]
        report["actions"].append(action)
    report["course"]=("不可用" if schedule is not True else
                      "补诊" if diagnosis is not True else
                      "可排需本关的课" if report["pass"] else "限另有依据的课")
    return report


def binding_trials():
    original=sample()
    good=course_review(original)
    assert course_review(original,private=False)=={"status":"不可用"}
    assert course_review(original,schedule=False)["course"]=="不可用"
    assert course_review(original,diagnosis=None)["course"]=="补诊"
    counted=missing=0
    for n in range(4):
        row=original[n]
        for k in row:
            for blank in (True,False):
                edited=sample()
                if blank:
                    edited[n][k]=None
                else:
                    del edited[n][k]
                assert not course_review(edited)["pass"],(n,k)
                missing+=1
        for key in ("异卷", None, "", 1, True):
            edited=sample()
            edited[n]["key"]=key
            error=course_review(edited)
            assert error["positions"][n]==["-","答卷错绑"]
            assert error["actions"][n]=="核原答登记" and not error["pass"]
            assert error["course"]=="限另有依据的课"
            edited[n]=row
            assert course_review(edited)==good
        assert course_review(original+[row])==good
        # 同一原号的两个异文不得选一，即使分数可视为相等。
        for replacement in (False,1,None):
            for batch in (original+[row | dict(correct=replacement)],
                          [row | dict(correct=replacement)]+original):
                assert positions(batch)[n]==["-","同位冲突"]
                assert not summary(batch)["pass"]
                assert all(s=="S" for i,(s,_) in enumerate(positions(batch)) if i!=n)
        assert positions(original[:n]+original[n+1:])[n]==["-","缺位"]
        for other in range(4):
            if n==other:
                continue
            offset=sample()
            offset[other]["correct"]=False
            offset[n]["key"]=offset[other]["key"]
            expected=deepcopy(good["positions"])
            expected[n]=["-","答卷错绑"]
            expected[other]=["F","未达"]
            for batch in permutations(offset):
                assert positions(batch)==expected and not summary(batch)["pass"]
                counted+=1
            offset[n]=row
            assert positions(offset)[other]==["F","未达"]
    assert counted==288 and missing==232
    return {"permutations":counted,"missing":missing}


def exposure_trials():
    refused=0
    original=course_review(sample())
    variants=[
        ("live",False,"非实操","实操资格待核"),
        ("locked_first",False,"非首答","首答待核"),
        ("equivalent",False,"机制不等价","机制待核"),
        ("matched",False,"异难","难度待核"),
        ("opportunity",False,"无机会","机会待核"),
        ("hint",True,"辅助","提示待核"),
        ("absent",True,"失访","出席待核"),
        ("learner","乙","主体不符","主体待核")]
    for n in range(4):
        for field,bad,reason,unknown in variants:
            for value,why in ((bad,reason),(None,unknown),(0,unknown)):
                rows=sample()
                rows[n][field]=value
                assert positions(rows)[n]==["-",why]
                assert not summary(rows)["pass"]
                refused+=1
        rows=sample()
        rows[n]["exposure_ok"]=False
        blocked=course_review(rows)
        assert blocked["positions"]==[["S","达标"]]*n+[["-","曝光待核"]]*(4-n)
        assert blocked["actions"][n]=="补曝光权与覆盖"
        rows[n]["exposure_ok"]=True
        assert course_review(rows)==original
        rows[n]["approved"]=False
        assert positions(rows)[n]==["-","成绩停用"]
        assert positions(rows)[n+1:]==[["S","达标"]]*(3-n)
    # 缺失一份回执，已合法展示的其他位仍可提供肯定交集。
    for gap,seen_at in permutations(range(3),2):
        rows=sample()
        rows[gap]["exposure_ok"]=False
        rows[3]["series"]=rows[seen_at]["series"]
        blocked=course_review(rows)
        assert blocked["gaps"][3]==[gap+1] and blocked["positions"][3]==["-","已见"]
        assert blocked["actions"][3]=="换独立题"
        rows[gap]["exposure_ok"]=True
        assert positions(rows)[3]==["-","已见"]
        rows[seen_at]["approved"]=False
        assert positions(rows)[3]==["-","已见"]
        rows[seen_at]["exposure_ok"]=False
        assert positions(rows)[3]==["-","曝光待核"]
    return refused


def ruling_trials():
    changes=0
    for n in range(4):
        rows=sample()
        row=rows[n]
        yes=("评一",True,True)
        no=("评二",False,True)
        chair=("评三",True,True)
        case=dict(binding=(row["key"],row["edition"],row["rubric"],"申诉1"),
                  evidence=True,votes=(yes,no),chair=chair)
        for old in (True,False):
            row["correct"]=old
            assert positions(rows)[n][0]==("S" if old else "F")
            for incomplete in (None,{},case|dict(evidence=False),case|dict(votes=None),
                               case|dict(votes=(yes,{})),case|dict(votes=(yes,("乙",True,True))),
                               case|dict(chair=None),case|dict(chair=True),
                               case|dict(binding=case["binding"][:-1]+("申诉2",))):
                row["appeal"]=incomplete
                blocked=course_review(rows)
                assert blocked["positions"][n]==["U","申诉待核"]
                assert blocked["actions"][n]=="复核申诉" and not blocked["pass"]
                changes+=1
            row["appeal"]=case|dict(chair=("评三",False,True))
            assert positions(rows)[n]==["F","未达"] and not summary(rows)["pass"]
            row["appeal"]=case
            assert positions(rows)[n]==["S","达标"] and summary(rows)["pass"]
            del row["appeal"]  # 独立构造下一对历史题，不模拟删除现场申诉
    return changes


def aliases():
    # 第二轮退回，单凭号不同不能失去首答或覆盖。独立核原账号对照，原件不可写。
    counts=Counter()
    expected=course_review(sample())
    for i in range(4):
        rows=sample()
        copied=rows[i] | {"learner":"旧号"}
        full=rows+[copied]
        origins=provenance(full)
        assert origins[i]["accounts"]==sorted(["甲","旧号"]) and len(origins[i]["receipts"])==2
        assert provenance(full+full)==origins and provenance(full[::-1])==origins
        for batch in permutations(full):
            assert course_review(batch)==expected
            counts["retransmit"]+=1
        assert rows==sample() and copied["learner"]=="旧号"

    for (i,j),root,allowed,diff,reverse in product(
            [(a,b) for a in range(4) for b in range(a+1,4)],
            ["match","series"],[True,False],[False,True],[True,False]):
        rows=sample()
        rows[i]["approved"]=allowed
        rows[j][root]=rows[i][root]
        copy=rows[i] | {"learner":"旧号","done":not diff}
        batch=([copy]+rows) if reverse else (rows+[copy])
        result=course_review(batch)
        assert result["positions"][j]==["-","已见"]
        assert result["actions"][j]=="换独立题"
        here=(["-","成绩停用"] if not allowed else
              ["-","同位冲突"] if diff else ["S","达标"])
        assert result["positions"][i]==here
        assert not any(result["gaps"])
        assert course_review(rows)["positions"][j]==["-","已见"]
        counts["prior"]+=1
    assert counts==dict(retransmit=480,prior=96)
    return dict(counts)


def mixed_authority():
    # 不允许异常包在同一轮为旧件补权。按同位来源交集核，真实性由授予方另验。
    count=0
    for i,a,b,c,d,changed in product(range(4),*[([True,False,None])]*4,[False,True]):
        rows=sample()
        rows[i].update(approved=a,exposure_ok=b)
        newer=rows[i] | dict(learner="旧号",approved=c,exposure_ok=d,done=not changed)
        score=a is c is True
        coverage=b is d is True
        own=(["-","成绩停用"] if not score else ["-","曝光待核"] if not coverage else
             ["-","同位冲突"] if changed else ["S","达标"])
        expected=[["S","达标"]]*4
        expected[i]=own
        if not coverage:
            expected[i+1:]=[["-","曝光待核"]]*(3-i)
        orders=(rows+[newer],[newer]+rows)
        for batch in orders:
            assert positions(batch)==expected
            trace=provenance(batch)[i]
            assert trace["accounts"]==(sorted(["甲","旧号"]) if coverage else [])
            assert len(trace["receipts"])==(2 if coverage else 0)
            if not score or not coverage:
                altered=[r if r["slot"]!=i+1 else r|dict(correct=False,appeal=None) for r in batch]
                assert provenance(altered)==provenance(batch)
                assert positions(altered)==expected
            count+=1
        repaired=sample()
        assert positions(repaired+[repaired[i]|dict(learner="旧号")])==[["S","达标"]]*4
    assert count==1296
    return count


def different_receipts():
    count=0
    for i in range(4):
        rows=sample()
        recipient=rows[i] | dict(learner="旧号")
        for field,value in [("learner","乙"),("learner","未知"),("learner",None),("shown",False),
                            ("time",rows[i]["time"]+1),("order",i+2),("series","其他组"),
                            ("match","其他局")]:
            other=recipient | {field:value}
            for batch in (rows+[other],[other]+rows):
                assert positions(batch)==[["S","达标"]]*i+[["-","同位冲突"]]+[["-","曝光待核"]]*(3-i)
                count+=1
        for k in ("learner","shown","time","order","series","match"):
            partial={name:value for name,value in recipient.items() if name!=k}
            assert positions(rows+[partial])==[["S","达标"]]*i+[["-","同位冲突"]]+[["-","曝光待核"]]*(3-i)
            count+=1
        for key in ("correct","done","restored","key","round","edition","skill"):
            partial={name:value for name,value in recipient.items() if name!=key}
            assert positions(rows+[partial])==[["S","达标"]]*i+[["-","同位冲突"]]+[["S","达标"]]*(3-i)
            count+=1
    # 中间有人名冲突，末位仍与另一份独立展示命中。
    rows=sample()
    rows[-1]["match"]=rows[0]["match"]
    mixed=course_review(rows+[rows[1]|dict(learner="乙")])
    assert mixed["positions"]==[["S","达标"],["-","同位冲突"],["-","曝光待核"],["-","已见"]]
    assert mixed["gaps"][-1]==[2]
    return count


def alias_rulings():
    for i in range(4):
        rows=sample()
        row=rows[i]
        case=dict(binding=(row["key"],row["edition"],row["rubric"],"申诉1"),evidence=True,
                  votes=(("评一",True,True),("评二",False,True)),chair=("评三",True,True))
        row.update(appeal=case)
        def repeat(name,mark,right):
            votes=((name,mark,right),("评二",False,True))
            return row | dict(learner="旧号",appeal=case|dict(votes=votes))
        assert summary(rows+[repeat("评一副",True,True)])["pass"]
        assert positions(rows+[repeat("评一副",False,True)])[i]==["-","同位冲突"]
        for auth in (None,False,1):
            a=repeat("评一副",True,auth)
            b=repeat("不许读",False,auth)
            assert provenance([a])==provenance([b])
            alternate=rows[:i]+[a,b]+rows[i+1:]
            assert positions(alternate)[i]==["U","申诉待核"]
        row.update(restored=False,appeal=None)
        assert audit(rows)[2][i]==["U",[None,True,False]]
        assert course_review(rows)["course"]=="限另有依据的课"
        row.update(appeal=case)
        assert positions(rows)[i]==["F","未达"]
    return 4


def matrix():
    answer={}
    for n,name in [(2,"two"),(3,"three")]:
        tally=Counter()
        for values in product([True,False,None],repeat=n):
            expected=("F" if n==2 and False in values else "U" if None in values else
                      "S" if all(values) else "F")
            verdict=combine(values)
            assert verdict==expected
            tally[verdict]+=1
        answer[name]=dict(tally)
    assert answer==dict(two={"S":1,"F":5,"U":3},three={"S":1,"F":7,"U":19})
    assert [combine((None,t-10000<=5000)) for t in (15000,15001)]==["U","F"]
    assert [combine((v,t)) for v,t in [(None,None),(True,True),(False,None)]]==["U","S","F"]
    assert 100*(stats((1,1,0))[0]-stats((2,0,0))[0])==-50
    return answer


# 直接证据逐口拉取，投影及完整读取账分别核对。不按值相等复用。
def source():
    return {k:["a1",v] for k,v in dict(camera=True, blind=True, a=162000, b=152000,
                                       cutoff=160000, edition="T1", absence=True).items()}


def consume(key,inputs):
    reads={}
    def get(k):
        reads[k]=inputs.get(k,["查空",None])
        return reads[k][1]
    if key=="visit":
        value=5000 if get("camera") else None
    elif key=="recognition":
        value=get("blind") if get("camera") else None
    elif key=="B":
        b=get("b")
        value=155000-b if b is not None else None
    elif key=="exposure":
        value="已见" if get("exposure") else ("未见" if get("absence") is True else "待核")
    elif not get("edition"):
        value=None
    else:
        t,cut=get("a"),get("cutoff")
        a=None if t is None else cut-t
        status="U" if a is None else "S" if a>0 else "F"
        if key=="both":
            b=get("b")
            value=combine((a>0 if a is not None else None,b<155000 if b is not None else None))
        else:
            value={"A":a,"a":status,"practice":{"U":"补证","S":"下轮","F":"返回"}[status]}[key]
    return [value,reads]


def replay():
    columns=["visit","recognition","B","exposure","A","a","both","practice"]
    x=source()
    all_scores=lambda data:{k:consume(k,data) for k in columns}
    baseline=all_scores(x)
    affected={"A","a","both","practice"}
    counts={}
    cases=[("camera",["b1",False],{"visit","recognition"}),("a",None,affected),
           ("cutoff",["b1",163000],affected),("edition",None,affected),
           ("exposure",["b1",True],{"exposure"}),("a",["b2",162000],set())]
    assert baseline["exposure"][1]["exposure"]==["查空",None]
    # 手列原题实读清单，防止全量与复用共同遗漏某条源。
    receipt=dict(visit={"camera"},recognition={"camera","blind"},B={"b"},
                 exposure={"exposure","absence"},A={"a","cutoff","edition"},
                 a={"a","cutoff","edition"},both={"a","b","cutoff","edition"},
                 practice={"a","cutoff","edition"})
    def ledger(table):
        return {col:set(reads) for col,(_,reads) in table.items()}
    assert ledger(baseline)==receipt
    both_bad=deepcopy(baseline)
    del both_bad["exposure"][1]["exposure"]
    assert ledger(both_bad)!=receipt
    for key,next_row,expected in cases:
        current=deepcopy(x)
        if next_row is None:
            del current[key]
        else:
            current[key]=next_row

        touched={k for k in columns if key in baseline[k][1]}
        local=baseline | {k:consume(k,current) for k in touched}
        full=all_scores(current)
        expected_reads=deepcopy(receipt)
        if key=="edition":
            for item in affected:
                expected_reads[item]={"edition"}
        if key=="camera":
            expected_reads["recognition"]={"camera"}
        if key=="exposure":
            expected_reads["exposure"]={"exposure"}
        assert ledger(local)==ledger(full)==expected_reads
        assert typed(local)==typed(full)
        assert {k for k in columns if local[k][0]!=baseline[k][0]}==expected
        assert touched==(expected or affected)
        assert all(local[k][1]!=baseline[k][1] for k in touched)
        # 故意漏读一个受影响的键。即便答案同值，源账或缺证仍须发现。
        victim=min(touched)
        corrupt=local | {victim:baseline[victim]}
        assert typed(corrupt)!=typed(full)
        recovered=local | {k:consume(k,x) for k in columns if key in local[k][1]}
        assert typed(recovered)==typed(baseline)
        counts[key if expected else "equal_source_change"]=[sorted(touched),sorted(expected)]
    assert [rev==2 and valid is True and published is True for rev,valid,published in
            [(1,True,True),(2,False,False),(2,True,False),(2,True,True)]]==[False]*3+[True]
    return counts


def cross():
    # X03 在时效、改判、余额及退路上的四项。合成断言为“补侦符合这四项准入”。
    answers=[]
    for actions,duration,budget,exit_ok in [
            (("外",None),4000,0,True),((None,None),4000,0,True),((),4000,0,True),
            (("外","外"),4000,0,True),(("外","短"),4000,0,True),
            (("外","短"),5999,0,True),(("外","短"),6001,0,True),
            (("外","短"),None,-1,None),(("外","短"),4000,-1,False)]:
        difference=(actions[0]!=actions[1]) if len(actions)==2 and None not in actions else None
        verdict=grade([None if duration is None else duration<=6000,difference,budget>=0,exit_ok])
        decision={"通过":True,"否决":False,"待补证":None}[verdict]
        rows=sample()
        rows[-1]["correct"]=decision
        answers.append(audit(rows)[1])
    assert answers==[[1,0,1,0]]*3+[[1,1,0,0]]+[[2,0,0,0]]*2+[[1,1,0,0]]*3
    return answers


def run():
    base,alternatives=transfer()
    repairs=binding_trials() | dict(eligibility=exposure_trials(),appeals=ruling_trials())
    repairs.update(aliases(),grants=mixed_authority(),differences=different_receipts(),
                   appeals_by_alias=alias_rulings())
    test=coach()
    test["scout"]=cross()
    return dict(scene=scene_trials(),coach=test,classroom=classroom(),profile=profile(),
                transfer=base,transfer_cases=alternatives,repairs=repairs,matrix=matrix(),replay=replay())


if __name__=="__main__":
    print(json.dumps(run(),sort_keys=True,ensure_ascii=False))

