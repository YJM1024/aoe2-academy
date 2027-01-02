"""例五六课堂推演。只有合成参数，未开放真实业务读写。"""
from itertools import combinations, product
from hashlib import sha256
import json

if not __debug__:
    raise RuntimeError("请保留断言运行")


def wire(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def edge_stamp(edges):
    """课堂图的传输校验，不替代正式来源审核与授权。"""
    return sha256(wire(edges).encode("utf-8")).hexdigest()


def dependencies(previous, delta):
    """从变更的输入反推所有消费者。映射的序列化顺序不属于图语义。"""
    dirty = set(delta)
    if not previous:
        return dirty
    edges = previous["edges"]
    if (set(edges) != set(previous["result"]) or "answer" not in edges or
            edge_stamp(edges) != previous.get("edge_stamp")):
        raise ValueError("旧图与登记不合，丢弃后从合法原件重建")
    parents = {}
    for node, deps in edges.items():
        for dep in deps:
            parents.setdefault(dep, set()).add(node)
    queue = list(dirty)
    while queue:
        for node in parents.get(queue.pop(), ()):
            if node not in dirty:
                dirty.add(node)
                queue.append(node)
    return dirty


def run_graph(src, graph, previous=None, delta=()):
    """旧实读边给出失效集合。只在新请求可达时取旧值或执行分项。"""
    dirty = dependencies(previous, delta)
    data, edges, reuse, read = {}, {}, [], set()
    active = set()

    def visit(k):
        if k in src:
            read.add(k)
            return src[k]
        if k not in data:
            assert k not in active
            active.add(k)
            deps = set()

            def need(x):
                deps.add(x)
                return visit(x)

            if previous and k in previous["result"] and k not in dirty:
                for x in previous["edges"][k]:
                    need(x)
                data[k] = previous["result"][k]
                reuse.append(k)
            else:
                data[k] = graph[k](need)
            edges[k] = sorted(deps)
            active.remove(k)
        return data[k]

    visit("answer")
    return dict(result=data, edges=edges, edge_stamp=edge_stamp(edges), read=sorted(read),
                empty=sorted(k for k in read if src[k] is None or src[k] == ())), reuse, dirty


def joint(jobs, cap, name=None):
    items, errors, gaps, shortages = [], [], [], []
    for task in jobs or ():
        goal, start, end, units = task
        if name and goal!=name:
            continue
        if cap is not None and len(set(units))>cap:
            shortages.append((goal,len(set(units))-cap))
        pair, issues = interval((start,end),goal+"占用时段")
        if issues:
            errors.extend(issues)
        elif None in pair or start==end:
            gaps.append(goal+("占用时段缺端" if None in pair else "占用时段为空"))
        else:
            items.append(task)
    times = sorted({t for _, l, h, _ in items for t in (l, h)})
    bad = []
    for l, h in zip(times, times[1:]):
        sets = {}
        for goal, start, stop, units in items:
            if start <= l < stop:
                sets.setdefault(goal, set()).update(units)
        for n in range(1, len(sets)+1):
            conflict = []
            for keys in combinations(sorted(sets), n):
                groups = [sets[k] for k in keys]
                total = sum(map(len, groups))
                repeated = total - len(set.union(*groups))
                short = None if cap is None else max(0, total-cap)
                if short or repeated:
                    conflict.append((keys, total, short, repeated))
            if conflict:
                bad.append((l, h, conflict))
                break
    if cap is None:
        gaps.append("容量")
    return dict(state="否" if bad or shortages else "冲突" if errors else "待" if not items or gaps else "可",
                conflicts=bad,conflict=sorted(set(errors)),missing=sorted(set(gaps)),short=sorted(set(shortages)))


def margin(r):
    data = r("progress")
    if data["conflict"]:
        return "冲突", None
    a, b, d = data["ours"], data["enemy"], r("band")
    if d is None:
        return "未知", None
    if type(d) is not int or d<0:
        return "冲突", None
    x = None if None in (a[0],b[1]) else a[0]-b[1]
    y = None if None in (a[1],b[0]) else a[1]-b[0]
    return ("领先" if x is not None and x>d else "落后" if y is not None and y < -d
            else "相持" if None not in (x,y) and -d<=x<=y<=d else "未知"), (x,y)


def consent(r):
    if r("comms_ok") is not True:
        return [], ["确认待核"]
    if r("recipient") is not True:
        return [], ["本席回执待核"]
    fail, pending = [], []
    for k, good in (("cancelled", False), ("authorized", True), ("exclusive", False)):
        v = r(k)
        if v is not good:
            (pending if v is None else fail).append(k)
    if r("expires") is None:
        pending.append("覆盖")
    elif r("expires") < r("end"):
        fail.append("覆盖")
    if r("accept_at") is None or r("accept_at") > r("cut"):
        pending.append("确认")
    return fail, pending


def interval(raw, label, *, signed=False, exact=False):
    """两端分别可缺。校验先于差值计算，冲突只封本字段。"""
    if raw is None:
        return (None,None), []
    if exact and type(raw) is int:
        raw = (raw,raw)
    if type(raw) not in (tuple,list) or len(raw)!=2:
        return None, [label+"格式冲突"]
    if any(t is not None and (type(t) is not int or (not signed and t<0)) for t in raw):
        return None, [label+"格式冲突"]
    if None not in raw and raw[0]>raw[1]:
        return None, [label+"冲突"]
    return tuple(raw), []


def arrival_evidence(r):
    if r("arrival_ok") is not True:
        return dict(bounds=None,conflict=[],state="不可用",missing=[])
    raw = r("arrival")
    pair, conflict = interval(raw,"到达界")
    gaps = [] if conflict else [k for k,v in zip(("最早界","最晚界"),pair) if v is None]
    return dict(bounds=pair,raw=raw,conflict=conflict,missing=gaps,
                state="冲突" if conflict else "缺证" if gaps else "已知")


def two_intervals(r, labels, signed=False):
    record = dict(raw={},conflict=[],missing=[])
    for key,label in labels:
        raw = r(key)
        record["raw"][key] = raw
        pair, errors = interval(raw,label,signed=signed)
        record[key] = pair
        record["conflict"].extend(errors)
        if pair is not None:
            record["missing"].extend(label+side for side,t in zip(("下端","上端"),pair) if t is None)
    return record


def physical(r):
    pair = r("timing")["bounds"]
    if pair is None:
        return None
    earliest, latest = pair
    deadline = r("end")-r("overlap")
    return tuple(None if t is None else deadline-t for t in (latest, earliest))


MONEY = ("pay","receipt","gain","fee","reserved_a","reserved")
FLOORS = ("personal_floor","partner_floor","team_floor")


def account(r):
    """一期、无期初在途、同一笔甲付乙收。None 作为边界表示该方向无界。"""
    transfer = r("transfer")
    errors = []
    if transfer is None:
        transfer = (None,)*3
    elif type(transfer) not in (list,tuple) or len(transfer)!=3:
        errors.append("转账结构")
        transfer = (None,)*3
    values = (*transfer,r("fee"),r("reserved_a"),r("reserved"))
    missing = [k for k,v in zip(MONEY,values) if v is None]
    errors.extend(k for k,v in zip(MONEY,values) if v is not None and (type(v) is not int or v<0))
    pay, receipt, gain, fee, sa, sb = values
    bounds = {}
    evidence = dict(given=dict(zip(MONEY,values)), missing=missing, conflict=errors, bounds=bounds)
    if errors:
        return evidence
    f0, r0, g0, a0, b0 = fee or 0, receipt or 0, gain or 0, sa or 0, sb or 0
    if pay is not None and f0+r0>pay:
        errors.append("费超实付" if f0>pay else "实收超净款")
        return evidence
    # 支付未知时，实收与已认费是最低实付。净款与未清额不得重复相加。
    p0 = pay if pay is not None else f0+r0
    f1 = fee if fee is not None or pay is None else pay-r0
    r1 = receipt if receipt is not None or pay is None else pay-f0
    trail0 = 0 if None in (pay,receipt,fee) else pay-fee-receipt
    # 直接求 pay-receipt 的范围，不能拼接相互不相容的最大实收与最小实付。
    loss0 = f0 if pay is None else pay-r1
    bounds.update(
        pay=(p0,pay), fee=(f0,f1), receipt=(r0,r1),
        net=(r0 if pay is None else pay-f1, None if pay is None else pay-f0),
        transit=(trail0,None if pay is None else pay-f0-r0),
        gain=(g0,gain), reserved_a=(a0,sa), reserved=(b0,sb),
        assets=(None if f1 is None else g0-f1,None if gain is None else gain-f0),
        a=(None if None in (pay,sa) else -pay-sa, -p0-a0),
        b=(None if sb is None else r0+g0-sb,None if None in (r1,gain) else r1+gain-b0),
        team=(None if None in (pay,sa,sb) else r0+g0-pay-sa-sb,
              None if gain is None else gain-loss0-a0-b0))
    return evidence


def ledger(r):
    bounds = r("account")["bounds"]
    return tuple(lo if lo==hi else None
                 for lo,hi in (bounds.get(k,(None,None)) for k in ("a","b","team")))


def money_witness(given, floors, seek_pass):
    """构造共同可行的过线或未过线补全。实付、实收和三项差额共用同一组取值。"""
    p, x, g, f, a, b = [given[k] for k in MONEY]
    A,B,C = floors
    fee, take, gain, sa, sb = f or 0, x or 0, g or 0, a or 0, b or 0
    if seek_pass and x is None and g is not None:
        # 固定费与预约为最小值。乙/团队的最低实收；实付未知时取费加实收。
        if B is not None:
            take = max(take,B+sb-gain)
        if C is not None and p is not None:
            take = max(take,C+p+sa+sb-gain)
    paid = p if p is not None else take+fee
    if seek_pass and g is None:
        if B is not None:
            gain = max(gain,B+sb-take)
        if C is not None:
            gain = max(gain,C+paid+sa+sb-take)
    if not seek_pass:
        # 任一未知支出都能向上调整至至少一条已知底线以下，无须虚拟上限。
        if p is None:
            if A is not None:
                paid = max(paid,1-sa-A)
            if C is not None:
                paid = max(paid,1+take+gain-sa-sb-C)
        if a is None:
            if A is not None:
                sa = max(sa,1-paid-A)
            if C is not None:
                sa = max(sa,1+take+gain-paid-sb-C)
        if b is None:
            if B is not None:
                sb = max(sb,1+take+gain-B)
            if C is not None:
                sb = max(sb,1+take+gain-paid-sa-C)
    trail = paid-fee-take
    if trail<0:
        return None
    personal, partner = -paid-sa, take+gain-sb
    usable = personal+partner
    assert usable==gain-fee-trail-sa-sb
    points = (personal,partner,usable)
    lines = [v if v is not None else point+int(not seek_pass) for v,point in zip(floors,points)]
    if all(value>=line for value,line in zip(points,lines))!=seek_pass:
        return None
    return dict(pay=paid,fee=fee,net=paid-fee,receipt=take,transit=trail,gain=gain,
                reserved_a=sa,reserved=sb,assets=gain-fee,a=personal,b=partner,team=usable,
                floors=dict(zip(FLOORS,lines)))


def funding(r):
    data = r("account")
    lines = tuple(r(k) for k in FLOORS)
    invalid = [k for k,v in zip(FLOORS,lines) if v is not None and type(v) is not int]
    conflict = data["conflict"]+invalid
    missing = data["missing"]+[k for k,v in zip(FLOORS,lines) if v is None]
    fails, undecided, results = [], [], {}
    for name, line, field in zip(FLOORS,lines,("a","b","team")):
        if data["conflict"] or name in invalid:
            results[name]="冲突"
            continue
        lo,hi = data["bounds"][field]
        if line is not None and lo is not None and lo>=line:
            results[name]="可"
        elif line is not None and hi is not None and hi<line:
            results[name]="否"
            fails.append(name)
        else:
            results[name]="待"
            undecided.append(name)
    good = bad = None
    if not conflict:
        good = money_witness(data["given"],lines,True)
        bad = money_witness(data["given"],lines,False)
        assert good or bad
        if not good and not fails:
            fails.append("联合底线")
        assert (bad is None)==(not fails and not undecided)
    return dict(state="冲突" if conflict else "否" if not good else "可" if not bad else "待",
                fail=fails, missing=missing, conflict=conflict, pending=undecided,
                tests=results, passing=good, failing=bad)


def support(r):
    no, wait = map(list, r("promise"))
    evidence, margin = r("timing"), r("relay")
    gaps = evidence["missing"]
    timing = []
    if r("overlap")>r("end"):
        no.append("同步")
    elif evidence["state"]=="不可用":
        timing.append("同步不可用")
    elif margin is not None:
        low, high = margin
        if high is not None and high < 0:
            no.append("同步")
        elif low is None or low < 0:
            timing.append("同步跨界" if not gaps else "同步待核")
    west = r("west")
    solo = west["state"]
    if solo=="否":
        no.append("单派")
    if solo=="待" or west["missing"]:
        wait.append("单派")
    r("ledger")
    funds = r("funding")
    no += funds["fail"]
    pending = wait+timing+funds["pending"]
    conflict = evidence["conflict"]+funds["conflict"]+west["conflict"]
    return dict(fail=no, missing=gaps+wait+funds["missing"]+west["missing"], conflict=conflict, pending=pending,
                state="否" if no else "冲突" if conflict else "待" if pending else "可")


def window(r):
    data = r("pressure_time")
    if data["conflict"]:
        return None
    x, y = data["effect"],data["recovery"]
    return (None if x[1] is None else (y[0] or 0)-x[1],
            None if y[1] is None else y[1]-(x[0] or 0))


def sequence(r):
    times = r("window")
    net, back = r("net"), r("reserve")
    no, wait = [], []
    for name, v, threshold in (("净增", net, 1), ("后线", back, 0)):
        if v is None:
            wait.append(name)
        elif v < threshold:
            no.append(name)
    if times is not None:
        lo, hi = times
        if hi is not None and hi<=0:
            no.append("时机")
        elif lo is None or lo<=0:
            wait.append("时机")
    return "停压" if no else "冲突" if times is None else "待核" if wait else "续压", no, wait


def convert(r):
    base = r("spendable") - r("floor")
    worst = r("response")
    surplus = None if worst is None else base-max(0,worst)
    if base < 0 or (surplus is not None and surplus < 0):
        return "收缩", surplus
    if surplus is None:
        return "保底待核", surplus
    mode = r("press")
    if mode is False:
        return "锁定", surplus
    if mode is True:
        return r("sequence")[0], surplus
    if mode is not None:
        return "开关错型", surplus
    return "方案待核", surplus, ("锁定", r("sequence")[0])


def backup(r):
    end, duration = r("retreat_end"), r("retreat_cost")
    trig, ready, ok = r("signal"), r("ready"), r("fallback_ok")
    no, wait = [], []
    if ok is not True:
        (no if ok is False else wait).append("独守")
    for k, v in (("末限",end),("触发",trig),("释放",ready)):
        if v is None:
            wait.append(k)
    pair, conflict = interval(duration,"撤改耗时",exact=True)
    seen = [t for t in (trig, ready) if t is not None]
    # 触发、首可动、耗时都非负。缺证或坏界不消灭其他字段已证的迟到。
    if end is not None and max(seen,default=0)+(0 if conflict else (pair[0] or 0))>end:
        no.append("必迟")
    if conflict:
        return dict(state="否" if no else "冲突", latest=None,slack=None,
                    raw=duration,fail=no,missing=wait,conflict=conflict)
    low, high = pair
    if high is None:
        wait.append("耗时上界")
    last = end-high if None not in (end, high) else None
    slack = None if None in (last,trig,ready) else last-max(trig,ready)
    if "必迟" not in no and last is not None and seen and max(seen)>last:
        wait.append("不能保证")
    return dict(state="否" if no else "待" if wait else "可", latest=last, slack=slack,
                raw=duration,fail=no, missing=wait+([] if low is not None else ["耗时下界"]), conflict=[])


def dispatch(r):
    state = r("situation")[0]
    r("joint")
    modes = {}
    if state in ("领先","相持"):
        modes["X11.c"] = r("convert")[0] in ("锁定","续压")
    if state in ("落后","相持"):
        modes["X12.c"] = r("repair_gap") == 0
    mode = r("mode")
    status = r("cooperation")["state"] if mode == "团队" else "关闭" if mode == "单挑" else "待核"
    back = r("fallback")
    return [k for k in modes if modes[k] and status == "可" and back["state"] == "可"]


T = dict(situation=margin, promise=consent, timing=arrival_evidence, relay=physical, ledger=ledger, account=account,
         progress=lambda r:two_intervals(r,(("ours","己方进度界"),("enemy","敌方进度界")),signed=True),
         pressure_time=lambda r:two_intervals(r,(("effect","起效界"),("recovery","恢复界"))),
         funding=funding, cooperation=support,
         joint=lambda r:joint(r("jobs"),r("capacity")), west=lambda r:joint(r("jobs"),r("capacity"),"西"),
         response=lambda r:max(a-b for a,b in r("responses")) if r("responses") else None,
         net=lambda r:r("flows")[0]-r("flows")[1] if r("flows") else None,
         window=window, sequence=sequence, convert=convert, fallback=backup, rank=dispatch,
         repair_gap=lambda r:None if r("repair") is None else max(0,r("gap")-r("repair")+r("switch_cost")))
FOUR = ("A@1","B@1","C@1","D@1")
W, E = ("西",20000,32000,FOUR), ("东",28000,36000,FOUR)
A, B = W[:3]+(FOUR[:2],), W[:3]+(FOUR[2:],)
TEAM = dict(ours=(10,11), enemy=(6,7), band=2, jobs=(W,W,E), capacity=4, mode="团队",
            cut=20000, comms_ok=True, recipient=True, authorized=True, exclusive=False, cancelled=False,
            accept_at=19000, expires=35000, end=30000, arrival=(24000,25000), arrival_ok=True, overlap=5000,
            transfer=(10,9,7), fee=1, reserved_a=0, reserved=0, personal_floor=-10, partner_floor=0, team_floor=0,
            spendable=9, floor=6, responses=((0,-3),(0,-1)), press=False, reserve=1, flows=(12,9),
            effect=(1222000,1226000), recovery=(1228000,1235000), gap=5, repair=6, switch_cost=1,
            retreat_end=30000, retreat_cost=4000, signal=20000, ready=20000, fallback_ok=True)


def wings(r):
    l, g = r("shelter"), r("gold_idle")
    if l is not None and type(l) is not bool:
        raise ValueError("驻扎须为布尔或缺证")
    if g is not None and (type(g) is not int or g < 0):
        raise ValueError("本题停工须为非负整数秒")
    left = [(0,20),(3,0)] if l is None else [(0,20) if l else (3,0)]
    right = (0, None if g is None else 4*g)
    outcomes = set()
    for deaths,idle in left:
        if deaths != right[0]:
            outcomes.add("左" if deaths > right[0] else "右")
        elif right[1] is None:
            # 左可驻扎时停工 20 人秒。右时长未知，5 秒两侧及等值均可能。
            outcomes.update(("左","并列","右"))
        else:
            outcomes.add("左" if idle > right[1] else "右" if idle < right[1] else "并列")
    gaps = [k for k,v in (("shelter",l),("gold_idle",g)) if v is None]
    return dict(left=left,right=right,orders=sorted(outcomes),missing=gaps)


def rescue(r):
    group, left, right = r("joint"), r("left"), r("right")
    possible = r("losses")["orders"]
    if "否" in (left,right):
        return "单派不足"
    if group["conflict"]:
        return "冲突"
    if "待" in (left,right) or group["state"] != "否" or len(possible) != 1:
        return "待核"
    return possible[0]


def relic(r):
    rule = r("relic_rule")
    if rule is not True:
        return ("关闭" if rule is False else "规则待核"), None
    actual = r("all_stored")
    if actual is None or not actual:
        return ("入藏待核" if actual is None else "运输"), None
    start, timer, keep = r("stored_at"), r("timer"), r("keep")
    if keep is False:
        return "中断", None
    return "已入藏", None if None in (start,timer,keep) else start+timer


def intercept(r):
    mode, target = r("routes")
    if mode == "已入藏":
        return "另查破门", None if None in (target,r("breach")) else target-r("breach")
    if mode != "运输":
        return mode, None
    delivery, timer, hit, works, alt, keep = (r(k) for k in
        ("predicted_storage","timer","hit","stops_loss","breach","keep"))
    limit = None if None in (delivery,timer) else delivery+timer
    if keep is False or works is False:
        return "无保胜理由", limit
    if None not in (hit,delivery) and hit>=delivery:
        return "截击不及", limit
    if None not in (alt,limit) and alt<limit:
        return "可破门", limit
    if None in (limit,hit,works,alt,keep):
        return "待核", limit
    return "仅条件截击", limit


def pool(r):
    return [None if events is None else not any(t<3 and x=="甲" for t,x in set(events))
            for events in r("drafts")]


def series(r):
    possible, actual = r("pool"), r("appearances")
    if len(possible)!=len(actual) or len(actual)!=5 or None in actual:
        return "局位待核"
    if any(p is False and a for p,a in zip(possible,actual)):
        return "冲突"
    if None in possible:
        return [sum(actual),None]
    return [sum(actual),sum(possible)] if any(possible) else "无机会"


def axis(r):
    if r("ability") is not True:
        return "能力待核"
    obs, rows = {}, r("trials")
    if not rows or any(None in v or type(v[2]) is not bool for v in rows):
        return "缺答"
    if len({risk for _,risk,_,_ in rows})>1:
        return "风险变动"
    for n,_,ans,i in rows:
        if obs.setdefault((n,i),ans) != ans:
            return "冲突"
    ns = sorted(set(t[0] for t in rows))
    if any(obs.get((n,1)) is None or obs[n,1]!=obs.get((n,2)) for n in ns):
        return "反序待核"
    yes, no = ([n for n in ns if obs[n,1] is b] for b in (True,False))
    if not yes or not no:
        return "单边"
    return (max(yes),min(no)) if max(yes)<min(no) else "非单调"


def allowed(r):
    token, generation = r("grant"), r("required_generation")
    return type(token) is int and token>0 and token==generation and type(generation) is int


def autonomous(r):
    pools, shared = {}, r("shared")
    for key, options, complete in r("options"):
        if key in shared and not r("allowed"):
            pools[key] = "待核"
            continue
        kinds = set(options or "")
        state = "自主" if len(kinds)>1 else "待核" if options is None or not complete else "被迫" if kinds else "无"
        if key in pools and pools[key] != state:
            state = "冲突"
        pools[key] = state
    return pools


def behavior(r):
    roots = {v:[] for v in ("攻","守","未决")}
    for k, flag in r("free").items():
        if flag=="自主":
            action = r("choice."+k)
            roots[action or "未决"].append(k)
    a, b, u = map(len, roots.values())
    total = a+b+u
    return dict(groups=roots, rate=(a,a+b) if a+b else None,
                bounds=((a,total),(a+u,total)) if total else None)


def verify(r):
    selected = r("preference")["groups"]
    yes, no = (selected[k] for k in (("攻","守") if r("practice")=="攻" else ("守","攻")))
    return ((len(yes),len(yes)+len(no)),no) if yes or no else None


def personal(r):
    pos = r("position") if r("ask_quote") is True else None
    history = r("matches") is True
    request = r("manual") if r("manual_ok") is True else None
    if not history and request is None and not r("ask_menu"):
        return "仅归档" if pos else "不可用"
    stats = r("preference") if history else None
    test = r("concordance") if history and pos else None
    menu = r("hard_pass") if r("ability_ok") is True else None
    return dict(behavior=stats, quote=pos, test=test, request=request,
                feasible=menu, practice=None if menu is None else bool(request and request in menu))


def prefix(r):
    if r("observer") != "甲":
        return None
    t = r("signal_at")
    return t<=r("cut") if t is not None else None


RIGHTS = dict(grant=1, required_generation=1)
SAY = dict(allowed=allowed, position=lambda r:r("stated") if r("allowed") else None)
OPTIONS = tuple((k,"攻守",True) for k in "ABCDEA")+(("F","守",True),("G",None,False),("H","",True))
CHOICE = {"choice."+k:v for k,v in zip("ABCDEFG",("攻","攻","攻","守","未决","守","守"))}
U = ((2,1,True,1),(2,1,True,2),(3,1,False,1),(3,1,False,2))
BAN = ((1,"甲"),(1,"甲"))
START = {
    "T":(TEAM,T),
    "P02-":(dict(jobs=(W,E),capacity=4,shelter=True,gold_idle=20),
            dict(joint=T["joint"], left=lambda r:joint(r("jobs"), r("capacity"), "西")["state"],
                 right=lambda r:joint(r("jobs"),r("capacity"),"东")["state"],losses=wings,rank=rescue)),
    "P04-":(dict(relic_rule=False,all_stored=False,stored_at=9000,timer=60000,predicted_storage=9000,
                 hit=8000,stops_loss=True,breach=80000,keep=True),dict(routes=relic,rank=intercept)),
    "R03-":(dict(appearances=(1,1,0,0,0),drafts=((),)*5),dict(pool=pool,rank=series)),
    "S":(dict(**RIGHTS,**CHOICE,options=OPTIONS,matches=True,stated=("S@1","守"),
              shared=(),manual=None,hard_pass=("攻","守"),manual_ok=True,ability_ok=True,
              ask_quote=True,ask_menu=False),
         dict(**SAY,free=autonomous,preference=behavior,practice=lambda r:r("position")[1],
              concordance=verify,rank=personal)),
    "U":(dict(trials=U,ability=True),dict(rank=axis)),
    "E04-":(dict(**RIGHTS,signal_at=39000,cut=40000,observer="甲",observed=("撤村","击杀追兵"),
                 stated=("I@1","自称预设诱敌")),
            dict(**SAY,visible=prefix,diagnosis=lambda r:("预设","临机") if r("visible") else (),
                 rank=lambda r:(r("observed"),r("diagnosis"),r("position"),"事前意图未证"))),
}


def gate(r):
    if r("permit") is not True:
        return "不可用"
    if r("build") != "课1":
        return "错版"
    if r("budget") is not True:
        return "超时"
    return r("rank")


def check_money(row):
    """从见证独立对账。所有通过或不通过都要有整组、同源、满足原已知项的账。"""
    if "funding" not in row:
        return
    funds, evidence = row["funding"],row["account"]
    for key, wanted in (("passing",True),("failing",False)):
        witness = funds[key]
        needed = funds["state"] in ("待", "可" if wanted else "否")
        assert (witness is not None)==needed
        if not needed:
            continue
        for k,v in evidence["given"].items():
            assert type(witness[k]) is int and witness[k]>=0 and (v is None or witness[k]==v)
        for k,(lo,hi) in evidence["bounds"].items():
            assert (lo is None or lo<=witness[k]) and (hi is None or hi>=witness[k])
        assert witness["pay"]==witness["fee"]+witness["net"]
        assert witness["net"]==witness["receipt"]+witness["transit"] and witness["transit"]>=0
        assert witness["a"]+witness["reserved_a"]==-witness["pay"]
        assert witness["b"]+witness["reserved"]==witness["receipt"]+witness["gain"]
        assert witness["team"]==witness["a"]+witness["b"]
        assert witness["assets"]==witness["gain"]-witness["fee"]
        assert witness["assets"]==witness["team"]+witness["transit"]+witness["reserved_a"]+witness["reserved"]
        assert all(witness[k]>=witness["floors"][name] for k,name in zip(("a","b","team"),FLOORS))==wanted


def money_matrix(base):
    graph = dict(T,answer=gate)
    def sample(**delta):
        row = run_graph(base|delta,graph)[0]["result"]
        check_money(row)
        assert (row["answer"]==["X11.c"])==(row["funding"]["state"]=="可")
        for name in ("passing","failing"):
            proof = row["funding"][name]
            if proof is not None:
                assert all((base|delta)[k] in (None,proof["floors"][k]) for k in FLOORS)
        return row

    counts = {"否":0,"可":0,"待":0}
    for lock,line,partner in product((0,6,7),(-3,0,6,7),(0,7,16,17)):
        rules = dict(reserved=lock,team_floor=line,partner_floor=partner)
        verdicts = []
        for receipt in range(10):
            want = 7+receipt>=partner+lock and receipt-3>=line+lock
            concrete = sample(**rules,transfer=(10,receipt,7))
            assert concrete["ledger"]==(-10,7+receipt-lock,receipt-3-lock)
            assert bool(concrete["answer"])==want
            verdicts.append(want)
        expected = "可" if all(verdicts) else "待" if any(verdicts) else "否"
        incomplete = sample(**rules,transfer=(10,None,7))
        assert incomplete["cooperation"]["state"]==expected
        counts[expected]+=1
    assert counts=={"否":33,"可":2,"待":13}

    # 固定实付三木，逐笔枚举所有合法费用与实收。禁止同时取互斥的两个最优端点。
    exact = 0
    for fee,x in product((0,1,3,4,None),repeat=2):
        feasible = [(f,k) for f in range(4) for k in range(4-f)
                    if fee in (None,f) and x in (None,k)]
        for a,b,line,partner in product((0,1),(0,1),(-2,0),(1,3)):
            out = sample(transfer=(3,x,2),fee=fee,reserved_a=a,reserved=b,
                         personal_floor=-3,team_floor=line,partner_floor=partner)
            outcomes = [a==0 and 2+k-b>=partner and 2-f-(3-f-k)-a-b>=line for f,k in feasible]
            expected = ("冲突" if not feasible else "可" if all(outcomes) else
                        "待" if any(outcomes) else "否")
            assert out["funding"]["state"]==expected
            if feasible:
                for key,vector in (("net",[3-f for f,k in feasible]),
                                   ("transit",[3-f-k for f,k in feasible]),
                                   ("team",[k-1-a-b for f,k in feasible])):
                    assert out["account"]["bounds"][key]==(min(vector),max(vector))
            exact+=1
    assert exact==400

    # 已知分笔、同刻顺序或共序须按上游可共存的完整情景分别查询。
    independent = [sample(transfer=(10,4*x+5*y,7))["ledger"][2] for x,y in product((0,1),repeat=2)]
    assert independent==[-3,2,1,6] and independent[::3]==[-3,6]
    shared = [sample(transfer=(10,received,7),reserved_a=owner,reserved=1-owner)
              for owner,received in product((0,1),(3,4))]
    assert [s["ledger"] for s in shared]==[(-10,9,-1),(-10,10,0),(-11,10,-1),(-11,11,0)]
    assert [s["funding"]["state"] for s in shared]==["否","可","否","否"]
    assert all(s["account"]["bounds"]["assets"]==(6,6) for s in shared)
    # 遮住六项金额、三项底线的所有组合，复核每份判定都能回到合法账。
    for mask in product((False,True),repeat=9):
        v = [None if masked else x for masked,x in zip(mask,(10,9,7,1,0,0,-10,0,0))]
        out = sample(transfer=tuple(v[:3]),fee=v[3],reserved_a=v[4],reserved=v[5],
                     personal_floor=v[6],partner_floor=v[7],team_floor=v[8])
        assert out["funding"]["passing"]
    return dict(review=counts, complete=480, fee_receipt=exact, masks=512,
                split=independent, shared=[s["ledger"] for s in shared])


def review_matrix(inputs):
    """按原始参数与独立期望表查 D-04。与复审同类，具体取值由本版另定。"""
    counts = dict(team=0, team_yes=0, rescue=0, history=0, manual=0)
    states = [((6,7),"兑"), ((14,15),"修"), ((9,12),"兑修"), ((7,9),"")]
    times = [((None,25000),"可"), ((None,25001),"待"), ((25001,None),"否"),
             ((25000,None),"待"), ((24999,25001),"待"), ((25000,25000),"可"),
             ((25001,25002),"否"), ((None,None),"待"), ((24000,24999),"可")]
    for (enemy,sides),(arrival,sync),cost,lock,end,receipt,cap,press,net in product(
            states,times,(None,10000,10001),(0,7),(29999,30000),(None,20000),
            (3,4),(False,None,True),(-1,3)):
        params = dict(inputs["T0"],enemy=enemy,arrival=arrival,retreat_cost=cost,reserved=lock,
                      expires=end,accept_at=receipt,capacity=cap,press=press,flows=(9+net,9))
        out = run_graph(params,dict(T,answer=gate))[0]["result"]
        fails = set()
        if sync=="否":
            fails.add("同步")
        if end==29999:
            fails.add("覆盖")
        if lock==7:
            fails.add("team_floor")
        if cap==3:
            fails.add("单派")
        ok = not fails and receipt==20000 and sync=="可"
        assert set(out["cooperation"]["fail"])==fails
        assert out["cooperation"]["state"]==("否" if fails else "可" if ok else "待")
        expected = []
        if ok and cost==10000:
            if "兑" in sides and (press is False or (press is True and net==3)):
                expected.append("X11.c")
            if "修" in sides:
                expected.append("X12.c")
        assert out["answer"]==expected
        counts["team"]+=1
        counts["team_yes"]+=bool(expected)
    for shelter,idle,capacity in product((None,True,False),(None,0,4,5,6,20),(None,3,4)):
        params = dict(inputs["P02-0"],shelter=shelter,gold_idle=idle,capacity=capacity)
        out = run_graph(params,dict(START["P02-"][1],answer=gate))[0]["result"]
        # 右停工小于、等于、大于五秒已穷尽排序。各取一个代表。
        expected = {"左" if not safe or t<5 else "并列" if t==5 else "右"
                    for safe in ((True,False) if shelter is None else [shelter])
                    for t in ((4,5,6) if idle is None else [idle])}
        assert set(out["losses"]["orders"])==expected
        assert out["answer"]==("单派不足" if capacity==3 else "待核"
                               if capacity is None or len(expected)>1 else next(iter(expected)))
        counts["rescue"]+=1
    graph = dict(START["S"][1],answer=gate)
    for grant,shared,a,d in product((1,2,None),((),("A",),("D",)),("攻","守",None),("守","攻")):
        params = inputs["S0"]|{"grant":grant,"shared":shared,"choice.A":a,"choice.D":d}
        frame = run_graph(params,graph)[0]
        excluded = set(shared) if grant!=1 else set()
        chosen = [act for k,act in zip("ABCD",(a,"攻","攻",d)) if k not in excluded and act]
        assert frame["result"]["preference"]["rate"]==(chosen.count("攻"),len(chosen))
        assert all("choice."+k not in frame["read"] for k in excluded)
        assert ("stated" in frame["read"])==(grant==1)
        counts["history"]+=1
    for present,grant,manual,menu,ability in product((False,True),(None,1,2),("攻","守",None),
                                                 (("攻","守"),("守",),()),(False,True)):
        params = dict(inputs["S0"],matches=present,grant=grant,manual=manual,hard_pass=menu,
                      ability_ok=ability,ask_menu=True)
        frame = run_graph(params,graph)[0]
        answer = frame["result"]["answer"]
        assert answer["request"]==manual and answer["feasible"]==(menu if ability else None)
        assert answer["practice"]==(manual in menu if ability else None)
        assert ("options" in frame["read"])==present and ("stated" in frame["read"])==(grant==1)
        assert ("hard_pass" in frame["read"])==ability and ("concordance" in frame["result"])==(present and grant==1)
        counts["manual"]+=1
    assert [counts[k] for k in ("team","rescue","history","manual")]==[10368,54,54,108]
    return counts


def run():
    cases, inputs = {}, {}
    originals = {}
    def case(i, parent=None, **change):
        group = next(g for g in START if i.startswith(g))
        base, model = START[group]
        graph = dict(model, answer=gate)
        prior = cases.get(parent)
        if parent is not None:
            assert prior and parent.startswith(group)
        else:
            originals[group] = i
        old = inputs[parent] if parent else dict(base, permit=True, build="课1", budget=True)
        given = dict(old,**change)
        assert old.keys() == given.keys() and i not in cases
        assert all(wire(old[k])!=wire(v) for k,v in change.items())
        inputs[i] = given
        inc,reused,invalid = run_graph(given,graph,prior,change)
        full = run_graph(given,graph)[0]
        assert wire(inc)==wire(full), i
        if prior:
            # 运行顺序、展示 JSON 的键顺序和逆序均须给出相同实读及失效。
            ordered = json.loads(wire(prior))
            reversed_edges = dict(reversed(list(prior["edges"].items())))
            for restored in (ordered, dict(ordered, edges=reversed_edges)):
                again, kept, stale = run_graph(given,graph,restored,change)
                assert wire(again)==wire(full) and set(kept)==set(reused) and stale==invalid, i
        original = prior["result"] if prior else {}
        result = inc["result"]
        check_money(result)
        cases[i] = dict(**inc, parent=parent, delta=sorted(change),
            changed=sorted(k for k,v in result.items() if k not in original or wire(original[k])!=wire(v)),
            reused=sorted(reused), closed=sorted(original.keys()-result.keys()),
            computed=sorted(set(result)-set(reused)), invalid=sorted(invalid & original.keys()))
        return result["answer"]

    for g in START:
        case(g+"0")
    def peek(k):
        return cases[k]["result"]

    # 原题变动与承诺期望，列次即 T 号。0 为空，1 兑现，2 修复，3 两侧分列。
    def team(start, entries):
        for n,(p,key,v,mask) in enumerate(entries,start):
            expected = [k for bit,k in ((1,"X11.c"),(2,"X12.c")) if bit&mask]
            assert case("T"+str(n),"T"+str(p),**{key:v})==expected, n
    down, tie, unknown = (14,15),(9,12),(7,9)
    team(1,[
        (0,"jobs",(W,W,("东",32000,36000,FOUR)),1),(0,"capacity",8,1),
        (0,"mode","单挑",0),(0,"mode",None,0),(0,"accept_at",None,0),(0,"accept_at",20001,0),
        (0,"exclusive",True,0),(0,"expires",29999,0),(0,"arrival",(24000,29000),0),
        (0,"arrival",(26000,28000),0),(0,"personal_floor",-8,0),(0,"cancelled",True,0),
        (0,"comms_ok",False,0),(13,"signal",26000,0),(13,"signal",26001,0),
        (0,"enemy",down,2),(0,"enemy",tie,3),(0,"enemy",unknown,0),
        (0,"responses",((0,-4),(0,-1)),0),(0,"press",True,1),(20,"reserve",-1,0),
        (20,"flows",(8,9),0),(20,"flows",None,0),(20,"recovery",(1218000,1225000),0),
        (20,"recovery",(1222000,1222000),0),(20,"enemy",down,2),(20,"enemy",tie,3),
        (20,"enemy",unknown,0),(0,"accept_at",20000,1),(0,"expires",30000,1),
        (0,"arrival",(25000,25000),1),(0,"responses",((0,2),(0,1)),1)])
    team(33,[
        (0,"retreat_cost",10000,1),(0,"retreat_cost",10001,0),(0,"retreat_cost",None,0),
        (0,"ready",26001,0),(0,"signal",26000,1),(0,"signal",26001,0),(0,"signal",None,0),
        (0,"ready",None,0),(0,"retreat_end",None,0),(0,"fallback_ok",False,0),
        (0,"fallback_ok",None,0),(0,"retreat_end",24000,1),(34,"retreat_cost",4000,1),
        (34,"arrival",(26000,28000),0),(34,"signal",None,0),(0,"partner_floor",17,0),
        (0,"team_floor",7,0),(0,"team_floor",6,1),(0,"transfer",(10,9,None),0),
        (0,"transfer",(11,None,None),0),(0,"personal_floor",None,0),(0,"authorized",False,0),
        (0,"expires",None,0),(0,"arrival",(24000,None),0),(0,"arrival",(26000,None),0),
        (0,"capacity",3,0),(0,"capacity",None,0),(0,"arrival",None,0),
        (0,"floor",7,0),(0,"responses",None,0),(20,"reserve",-1,0),(20,"reserve",None,0),
        (20,"flows",(9,9),0),(20,"recovery",None,0),(0,"enemy",None,0),
        (0,"enemy",tie,3),(68,"repair",3,1),(68,"floor",7,2),(68,"retreat_cost",10001,0),
        (68,"repair",None,1),(0,"capacity",3,0)])


    team(74,[(73,"jobs",(A,B,E),0),(0,"jobs",(A,B,E),1),(73,"jobs",(A,A,E),1),
             (73,"jobs",(A,("西",32000,34000,FOUR[2:]),E),1),
             (73,"jobs",(A,("西",31999,34000,FOUR[2:]),E),0),
             (73,"jobs",(("东",18000,19000,FOUR),B,A),0),
             (22,"press",None,0),(0,"press",None,0),(24,"press",None,0),
             (80,"press",True,0),(80,"press",False,1),(80,"enemy",down,2),
             (80,"flows",(12,9),0),(80,"floor",7,0)])
    for n,x in enumerate((0,-1,None,-1,0,-1,None,None,None,6000,6000,0),33):
        key = f"T{n}"
        assert peek(key)["fallback"]["slack"]==x
        assert cases[key]["computed"]==["answer","fallback","rank"]
    assert peek("T0")["joint"]["conflicts"]==[(28000,32000,[(("东","西"),8,4,4)])]
    assert peek("T0")["answer"]==["X11.c"] and peek("T0")["ledger"]==(-10,16,6)
    assert not peek("T1")["joint"]["conflicts"] and peek("T2")["joint"]["state"]=="否"
    assert peek("T20")["window"]==(2000,13000) and peek("T24")["window"]==(-8000,3000)
    assert "net" in cases["T24"]["reused"] and peek("T32")["response"]==-1
    assert peek("T45")==peek("T0") and peek("T47")["fallback"]["fail"]==["必迟"]
    assert peek("T52")["cooperation"]["fail"] and peek("T52")["cooperation"]["missing"]
    assert [peek(f"T{n}")["convert"][2] for n in (80,81,82)]==[("锁定",x) for x in ("停压","续压","待核")]
    assert all("sequence" not in peek(f"T{n}") for n in (0,26,28,85,87))
    assert all("accept_at" not in cases[f"T{n}"]["read"] for n in (3,4,13))

    def group(id, variants, correct):
        for step,(par,delta) in enumerate(variants,1):
            case(id+str(step),id+str(par),**delta)
        for n,expected in enumerate(correct):
            observed = peek(id+str(n))["answer"]
            assert (observed[0] if id=="P04-" else observed)==expected,(id,n,observed,expected)
        assert len(correct)==len(variants)+1

    group("P02-",[(0,dict(shelter=False)),(0,dict(shelter=None)),(0,dict(gold_idle=5)),
        (0,dict(capacity=3)),(0,dict(capacity=None)),(0,dict(gold_idle=None)),(0,dict(gold_idle=4))],
        ["右","左","待核","并列","单派不足","待核","待核","左"])
    group("P04-",[(0,dict(relic_rule=True)),(1,dict(all_stored=True)),(1,dict(relic_rule=None)),
        (1,dict(all_stored=None)),(1,dict(hit=9000)),(1,dict(breach=68000)),
        (1,dict(stops_loss=False)),(1,dict(stops_loss=None)),(1,dict(breach=None))],
        ["关闭","仅条件截击","另查破门","规则待核","入藏待核","截击不及","可破门","无保胜理由","待核","待核"])
    assert peek("P04-1")["routes"]==("运输",None) and peek("P04-2")["rank"][1]==-11000
    group("R03-",[(0,dict(drafts=d)) for d in (((),())+(BAN,)*3,(None,)*5,
          ((),())+(((4,"甲"),),)*3,(BAN,)+((),)*4,((),)*3+(BAN,)*2,((),)*4)],
          [[2,5],[2,2],[2,None],[2,5],"冲突",[2,3],"局位待核"])
    group("U",[(0,dict(trials=t)) for t in (U[:-1],U[:2]+((3,2,False,1),(3,2,False,2)),U[:2],
        U+((2,1,False,1),),U[:2]+((3,1,None,1),(3,1,None,2)))],
        [(2,3),"反序待核","风险变动","单边","冲突","缺答"])


    for n,(p,d) in enumerate([
        (0,dict(matches=False)),(0,dict(options=OPTIONS[6:8])),
        (0,{"choice."+k:None for k in "ABCDE"}),(0,dict(required_generation=2)),
        (4,dict(manual="攻")),(1,dict(required_generation=2)),(0,dict(stated=None)),
        (7,dict(stated=("S@2","攻"))),(0,{"choice.A":"守"}),(4,dict(matches=False)),
        (5,dict(hard_pass=("守",))),(0,{"choice.E":()}),(0,dict(grant=None)),
        (13,dict(required_generation=None))],1):
        case("S"+str(n),"S"+str(p),**d)
    assert peek("S0")["concordance"]==((1,4),["A","B","C"])
    assert "free" not in peek("S1") and peek("S1")["rank"]=="仅归档"
    assert peek("S2")["preference"]["bounds"] is None and peek("S2")["concordance"] is None
    assert peek("S3")["preference"]["bounds"]==((0,5),(5,5))
    assert peek("S4")["preference"]==peek("S0")["preference"] and "preference" in cases["S4"]["reused"]
    assert peek("S4")["preference"]["bounds"]==((3,5),(4,5))
    assert peek("S5")["rank"]["practice"] and not peek("S11")["rank"]["practice"]
    assert peek("S6")["rank"]==peek("S10")["rank"]=="不可用"
    assert "stated" in cases["S7"]["empty"] and peek("S8")["concordance"]==((3,4),["D"])
    assert peek("S9")["preference"]["rate"]==(2,4) and peek("S9")["concordance"][0]==(2,4)
    assert peek("S12")==peek("S0") and "choice.E" in cases["S12"]["empty"]
    assert all("stated" not in cases[f"S{n}"]["read"] for n in (4,5,6,10,11,13,14))
    case("E04-1","E04-0",stated=("I@2","自称漏看后反打"))
    case("E04-2","E04-1",required_generation=2)
    case("E04-3","E04-0",observed=("撤村",))
    case("E04-4","E04-0",signal_at=40001)
    case("E04-5","E04-0",signal_at=None)
    assert all("diagnosis" in cases["E04-"+str(n)]["reused"] for n in (1,2,3))
    assert peek("E04-2")["rank"][2] is None and "stated" not in cases["E04-2"]["read"]
    assert not peek("E04-4")["diagnosis"] and peek("E04-5")["visible"] is None
    sizes = {k:sum(id.startswith(k) for id in cases) for k in START}
    assert list(sizes.values())==[88,8,10,7,15,6,6]
    extra = len(cases)

    # 独立新反例
    assert not case("T88","T0",retreat_cost=(None,10001))
    assert peek("T88")["fallback"]["state"]=="待"
    assert not case("T89","T0",transfer=(10,0,7))
    assert peek("T89")["ledger"]==(-10,7,-3)
    assert not case("T90","T0",reserved=7)
    assert not case("T91","T0",recipient=False)
    assert case("T92","T13",comms_ok=True)==["X11.c"]
    assert "accept_at" not in cases["T91"]["read"]
    assert not case("T93","T0",press=1) and "sequence" not in peek("T93")
    assert not case("T94","T34",fallback_ok=False)
    assert peek("T94")["fallback"]["fail"]==["独守","必迟"]
    assert case("P02-8","P02-2",capacity=3)=="单派不足"
    assert case("P04-10","P04-2",keep=False)==("中断",None)
    assert case("P04-11","P04-1",breach=69000)==("仅条件截击",69000)
    assert case("R03-7","R03-5",drafts=(BAN,)+ ((),)*2 + (BAN,)*2)=="冲突"
    assert case("R03-8","R03-5",drafts=((),(),BAN,(),BAN))==[2,3]
    assert peek("R03-8")["pool"]!=peek("R03-5")["pool"]
    assert case("U6","U0",ability=None)=="能力待核"
    assert case("E04-6","E04-0",observer="乙")[1]==()
    assert case("E04-7","E04-0",signal_at=40000)[1]==("预设","临机")
    case("S15","S0",shared=("A",))
    assert case("S16","S15",required_generation=2)["behavior"]["rate"]==(2,3)
    assert "choice.A" not in cases["S16"]["read"]
    assert case("S17","S4",stated=("S@3","守"))["quote"] is None
    assert case("S18","S17",grant=2)["quote"]==("S@3","守")
    assert case("S19","S0",stated=("S@4","守"))["test"]==peek("S0")["concordance"]
    assert "concordance" in cases["S19"]["computed"]
    assert case("S20","S0",options=(("A","攻守",False),("F","守",False)))["behavior"]["rate"]==(1,1)
    assert peek("S20")["free"]["F"]=="待核"

    # D-04 接力。界不完整、确定能保、确定不能和跨零分开。
    for num, parent, arrival, verdict in (
        (95,0,(None,25000),"可"), (96,95,(None,25001),"待"),
        (97,96,(25001,25001),"否"), (98,97,(24999,25001),"待"),
        (99,98,(24999,25000),"可"), (100,99,(25001,25000),"冲突"),
        (101,100,(24000,25000),"可"), (102,95,(None,None),"待")):
        k = "T"+str(num)
        assert bool(case(k,"T"+str(parent),arrival=arrival)) == (verdict=="可")
        assert peek(k)["cooperation"]["state"]==verdict
        assert "fallback" in cases[k]["reused"]
    assert peek("T95")["relay"]==(0,None)
    assert peek("T95")["cooperation"]["missing"]==["最早界"]
    assert peek("T57")["cooperation"]==dict(state="否",fail=["同步"],missing=["最晚界"],pending=[],conflict=[])
    assert peek("T98")["cooperation"]["pending"]==["同步跨界"]
    assert peek("T100")["cooperation"]==dict(state="冲突",conflict=["到达界冲突"],pending=[],fail=[],missing=[])
    assert peek("T100")["relay"] is None and peek("T100")["timing"]["raw"]==(25001,25000)
    assert peek("T101")==peek("T0")
    assert not case("T103","T95",retreat_cost=10001)
    assert peek("T103")["cooperation"]["state"]=="可" and peek("T103")["fallback"]["state"]=="否"
    assert not case("T104","T95",capacity=3)
    assert peek("T104")["cooperation"]["fail"]==["单派"]

    # 三版退回。每次只换一项来源或阈值，自动反改同一输入回到原父题。
    financial = [
        (90,"transfer",(10,None,7),"否"), (0,"team_floor",-3,"可"),
        (106,"transfer",(10,None,7),"可"), (90,"transfer",(10,10,7),"冲突"),
        (108,"transfer",(10,9,7),"否"), (0,"transfer",(10,None,7),"待"),
        (110,"transfer",(10,3,7),"可"), (110,"transfer",(10,2,7),"否"),
        (0,"fee",None,"可"), (110,"fee",None,"待"),
        (0,"fee",2,"冲突"), (0,"fee",11,"冲突"),
        (0,"transfer",(None,9,7),"待"), (117,"personal_floor",-9,"否"),
        (0,"transfer",(None,None,0),"否"), (119,"team_floor",-1,"待"),
        (120,"partner_floor",10,"否"), (121,"personal_floor",-11,"待"),
        (0,"reserved_a",1,"否"), (0,"reserved_a",None,"待"),
        (0,"reserved",None,"待"), (51,"team_floor",-1,"可"),
        (52,"team_floor",None,"否"), (90,"personal_floor",None,"否"),
        (0,"partner_floor",None,"待"), (0,"team_floor",None,"待"),
        (0,"transfer",None,"待"), (105,"reserved",None,"待"),
        (110,"fee",10,"否"), (0,"fee",-1,"冲突"),
        (0,"reserved",True,"冲突"), (0,"transfer",(10,-1,7),"冲突"),
        (0,"transfer",(10,9,7.0),"冲突"), (51,"team_floor",10**80,"待"),
        (110,"team_floor",-10**80,"可"), (108,"fee",0,"可")]
    for n,(parent,key,value,expect) in enumerate(financial,105):
        k,origin = "T"+str(n),"T"+str(parent)
        answer = case(k,origin,**{key:value})
        row = peek(k)
        assert row["funding"]["state"]==expect and row["cooperation"]["state"]==expect, (k,row)
        assert answer==(["X11.c"] if expect=="可" else [])
        assert {"fallback","promise","relay","joint"}<=set(cases[k]["reused"])
        if key in FLOORS:
            assert {"account","ledger"}<=set(cases[k]["reused"])
        original_inputs = inputs[origin]
        restored = run_graph(original_inputs,dict(T,answer=gate),cases[k],[key])[0]
        assert all(wire(v)==wire(cases[origin][name]) for name,v in restored.items())
    assert peek("T105")["account"]["bounds"]["team"]==(-10,-1)
    assert peek("T107")["account"]["bounds"]["team"]==(-3,6)
    assert peek("T108")["ledger"]==(None,None,None) and peek("T108")["cooperation"]["conflict"]
    assert peek("T109")==peek("T90")
    assert peek("T113")["account"]["bounds"]["fee"]==(0,1)
    assert peek("T117")["account"]["bounds"]["pay"]==(10,None)
    assert peek("T121")["cooperation"]["fail"]==["联合底线"]
    assert peek("T121")["funding"]["passing"] is None
    assert peek("T122")["funding"]["passing"]["pay"]==11
    assert peek("T127")["cooperation"]["fail"]==["personal_floor"]
    assert peek("T128")["cooperation"]["fail"]==["team_floor"]
    assert peek("T133")["account"]["bounds"]["receipt"]==(0,0)
    assert peek("T138")["funding"]["passing"]["gain"]==10**80+1
    assert peek("T140")["ledger"]==(-10,10,0)

    # D-04 救援。列缺口，比较所有可能的首选。
    assert case("P02-9","P02-1",gold_idle=None)=="左"
    assert peek("P02-9")["losses"]["right"]==(0,None)
    assert case("P02-10","P02-7",shelter=None)=="左"
    assert peek("P02-10")["losses"]["left"]==[(0,20),(3,0)]
    assert case("P02-11","P02-10",gold_idle=5)=="待核"
    assert set(peek("P02-11")["losses"]["orders"])=={"左","并列"}
    assert case("P02-12","P02-11",gold_idle=None)=="待核"
    assert case("P02-13","P02-12",shelter=False)=="左"
    assert case("P02-14","P02-13",gold_idle=20)=="左" and peek("P02-14")==peek("P02-1")
    assert case("P02-15","P02-9",capacity=3)=="单派不足"
    assert case("P02-16","P02-10",capacity=None)=="待核"
    assert case("P02-17","P02-10",shelter=True)=="左" and peek("P02-17")==peek("P02-7")
    assert all("joint" in cases["P02-"+str(i)]["reused"] for i in (9,10,11,12,13,14,17))

    # D-04 手选、已核可行集与行为、引文分别开闭。
    assert case("S21","S5",matches=False)["practice"] is True
    assert case("S22","S21",hard_pass=("守",))["practice"] is False
    assert case("S23","S1",manual="攻")["quote"]==("S@1","守")
    assert case("S24","S23",required_generation=2)==peek("S21")["rank"]
    assert case("S25","S21",ability_ok=False)["practice"] is None
    assert case("S26","S25",ability_ok=True)==peek("S21")["rank"]
    assert case("S27","S21",manual_ok=False)=="不可用"
    assert case("S28","S27",ask_menu=True)["feasible"]==("攻","守")
    assert case("S29","S23",ask_quote=False)==peek("S21")["rank"]
    assert case("S30","S23",stated=None)==peek("S21")["rank"]
    assert case("S31","S22",hard_pass=("攻","守"))==peek("S21")["rank"]
    for n in range(21,32):
        k = f"S{n}"
        assert {"free","preference","practice","concordance"}.isdisjoint(peek(k))
        if n not in (23,30):
            assert "stated" not in cases[k]["read"]
    assert "hard_pass" not in cases["S25"]["read"] and "manual" not in cases["S28"]["read"]
    assert "position" not in peek("S29") and "stated" in cases["S30"]["empty"]
    assert all(peek(f"S{n}")["rank"]["request"]=="攻" for n in (21,22,23,24,25,26,29,30,31))

    # 四版。每一步只换一个输入，反向还原父题，再比实读和旧图。
    before = set(cases)
    double = ["到达界冲突","实收超净款"]
    west_bad = ("西",32000,20000,FOUR)
    east_bad = ("东",36000,28000,FOUR)
    team(141,[
        (100,"transfer",(10,10,7),0), (141,"transfer",TEAM["transfer"],0),
        (141,"arrival",TEAM["arrival"],0), (143,"transfer",TEAM["transfer"],1),
        (142,"arrival",TEAM["arrival"],1), (141,"capacity",3,0),
        (146,"accept_at",None,0), (147,"arrival_ok",False,0), (148,"arrival_ok",True,0),
        (148,"arrival",TEAM["arrival"],0), (150,"arrival_ok",True,0),
        (141,"mode","单挑",0), (141,"mode",None,0),
        (0,"retreat_cost",(10001,9999),0), (154,"fallback_ok",False,0),
        (154,"retreat_cost",(None,10000),1), (154,"retreat_cost",(10001,None),0),
        (154,"retreat_cost",[10000,10000],1), (154,"signal",30001,0),
        (154,"ready",30001,0), (154,"signal",30000,0),
        (20,"effect",(1226000,1222000),0), (20,"recovery",(1235000,1228000),0),
        (162,"recovery",(1235000,1228000),0), (164,"press",False,1), (164,"reserve",-1,0),
        (162,"effect",(None,1226000),1), (20,"recovery",(None,0),0),
        (168,"effect",(None,1226000),0), (164,"enemy",tie,2),
        (0,"ours",(11,10),0), (0,"enemy",(7,6),0), (171,"enemy",(7,6),0),
        (171,"ours",(10,None),1), (172,"enemy",(14,None),2),
        (0,"jobs",(west_bad,west_bad,E),0), (176,"capacity",3,0),
        (0,"jobs",(W,W,east_bad),1), (176,"jobs",(W,west_bad,east_bad),0),
        (0,"jobs",(("西",20000,20000,FOUR),E),0), (0,"jobs",(("西",None,32000,FOUR),E),0),
        (100,"comms_ok",False,0), (100,"arrival",(None,25000),1),
        (100,"arrival",(25001,None),0), (100,"arrival",(25000,25000),1),
        (100,"arrival",(25001,25001),0), (102,"overlap",30001,0), (100,"overlap",30001,0),
        (0,"band",-1,0), (0,"band",2.5,0), (0,"arrival",(0,-1),0),
        (0,"arrival_ok",None,0)])
    assert case("T193","T141",permit=False)=="不可用"
    team(194,[(39,"ready",None,0), (194,"retreat_cost",(30001,None),0),
              (194,"retreat_cost",(30000,None),0)])
    assert case("P02-18","P02-0",jobs=(west_bad,E))=="冲突"
    assert case("P02-19","P02-0",jobs=(W,east_bad))=="冲突"
    assert case("P02-20","P02-18",capacity=3)=="单派不足"
    assert case("P02-21","P02-18",jobs=(W,E))==peek("P02-0")["answer"]
    def c(i):
        return peek("T"+str(i))["cooperation"]
    def b(i):
        return peek("T"+str(i))["fallback"]
    assert c(141)["conflict"]==double and c(142)["conflict"]==double[:1] and c(143)["conflict"]==double[1:]
    assert peek("T144")==peek("T145")==peek("T0") and peek("T149")==peek("T147")
    assert c(147)==dict(state="否",conflict=double,fail=["单派"],pending=["确认"],missing=["确认"])
    assert c(148)["conflict"]==double[1:] and c(148)["pending"]==["确认","同步不可用"]
    assert peek("T148")==peek("T150") and c(151)["pending"]==["确认"] and c(151)["conflict"]==double[1:]
    assert all("arrival" not in cases[f"T{i}"]["read"] for i in [148,150,152,153,192,193])
    assert all("transfer" not in cases[f"T{i}"]["read"] for i in [152,153,193])
    assert all(b(i)["conflict"] and b(i)["latest"] is b(i)["slack"] is None for i in (154,155,159,160,161))
    assert b(154)["state"]==b(161)["state"]=="冲突" and b(155)["fail"]==["独守"]
    assert b(159)["fail"]==b(160)["fail"]==b(157)["fail"]==b(195)["fail"]==["必迟"]
    assert b(196)["state"]=="待" and b(158)["slack"]==b(156)["slack"]==0
    assert peek("T164")["pressure_time"]["conflict"]==["起效界冲突","恢复界冲突"]
    assert peek("T164")["window"] is None and "effect" not in cases["T165"]["read"]
    assert peek("T166")["sequence"][1]==["后线"] and peek("T169")["sequence"][1]==["时机"]
    assert peek("T173")["progress"]["conflict"]==["己方进度界冲突","敌方进度界冲突"]
    assert c(176)["conflict"]==c(177)["conflict"]==["西占用时段冲突"] and c(177)["fail"]==["单派"]
    assert peek("T178")["joint"]["conflict"]==["东占用时段冲突"] and c(178)["state"]=="可"
    assert len(peek("T179")["joint"]["conflict"])==2 and c(180)["state"]==c(181)["state"]=="待"
    assert c(182)["conflict"]==double[:1] and "accept_at" not in cases["T182"]["read"]
    assert c(184)["fail"]==c(186)["fail"]==c(187)["fail"]==c(188)["fail"]==["同步"]
    assert c(188)["conflict"]==double[:1] and c(191)["conflict"]==["到达界格式冲突"]
    assert peek("P02-18")["right"]==peek("P02-19")["left"]=="可" and peek("P02-20")["joint"]["conflict"]
    restored_count = 0
    for k in sorted(cases.keys()-before):
        parent = cases[k]["parent"]
        graph = dict(START["T" if k.startswith("T") else "P02-"][1],answer=gate)
        prior = json.loads(wire(cases[k]))
        prior["edges"]=dict(reversed(list(prior["edges"].items())))
        restored = run_graph(inputs[parent],graph,prior,cases[k]["delta"])[0]
        assert all(wire(v)==wire(cases[parent][name]) for name,v in restored.items()), k
        restored_count+=1
    assert restored_count==60
    rejected = 0
    for k, field in (("S0","allowed"),("T0","fallback")):
        damaged = json.loads(wire(cases[k]))
        damaged["edges"][field].pop()
        try:
            run_graph(inputs[k],dict(START[k[0]][1],answer=gate),damaged,())
        except ValueError as exc:
            assert "旧图" in str(exc)
            rejected+=1
    assert rejected==2

    for root in originals.values():
        for key,bad,expect in (("permit",False,"不可用"),("build","课2","错版"),("budget",False,"超时")):
            trial = root+"."+key
            assert case(trial,root,**{key:bad})==expect
            assert set(peek(trial))=={"answer"}
            assert case(trial+".restore",trial,**{key:inputs[root][key]})==peek(root)["answer"]
            assert peek(trial+".restore")==peek(root)
    counts = []
    for balance,received,cost,trigger,release in product((8,9),(None,20000,20001),
                 (None,9999,10000,10001),(None,20000,20001),(None,20000,20001)):
        params = dict(inputs["T0"],spendable=balance,accept_at=received,retreat_cost=cost,
                      signal=trigger,ready=release)
        check = run_graph(params,dict(T,answer=gate))[0]
        assert {"signal","ready","retreat_cost","retreat_end","fallback_ok"} <= set(check["read"])
        expected = balance>=9 and received==20000 and None not in (cost,trigger,release) and (
            trigger+cost<=30000 and release+cost<=30000)
        assert bool(check["result"]["answer"])==expected
        counts.append(expected)
    assert len(counts)==216 and sum(counts)==5
    more = 0
    for press,flow,cap,accept,retreat in product((True,False,None),(None,(8,9),(9,9),(12,9)),
                                         (3,4),(None,20000),(None,9999,10000,10001)):
        params = dict(inputs["T0"],press=press,flows=flow,capacity=cap,accept_at=accept,retreat_cost=retreat)
        got = run_graph(params,dict(T,answer=gate))[0]["result"]
        wanted = (press is False or (press is True and flow==(12,9))) and cap==4 and (
            accept==20000 and retreat in (9999,10000))
        assert bool(got["answer"])==wanted and ("sequence" in got)==(press is not False)
        more+=1
    assert more==192
    return dict(cases=cases, checks=dict(historical=sizes, historical_total=extra,
                added=len(cases)-extra, aligned=len(cases), fields=sum(len(c["result"]) for c in cases.values()),
                cross=len(counts), passed=sum(counts), pressure=more, matrix=review_matrix(inputs),
                reordered=2*(len(cases)-len(originals)), corrupt_rejected=rejected,
                money=money_matrix(inputs["T0"]), financial_restore=len(financial), interval_restore=restored_count))


if __name__=="__main__":
    print(wire(run()))

