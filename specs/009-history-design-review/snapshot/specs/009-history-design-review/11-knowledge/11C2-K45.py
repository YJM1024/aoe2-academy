"""009 r1 · T068/069。11C2-K45.csv 逐键教学复算，单次运行无写入。

每个函数接收题内已经核过许可、身份、同版、单位及范围的投影，不是受理服务。
None 是核后缺证。业务先后序与游戏毫秒分开。各题的已知率用未约分计数
保留分子分母，代数用精确分数。输入均是独立小题，不把不同练习拼成原局。
"""
from collections import defaultdict
from csv import DictReader
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from math import ceil, isqrt
from pathlib import Path
import json

K = Path(__file__).resolve().parent
P = K.parents[2]/"outputs/design-pilot/kpx-01"
T = K.parent/"10-cross-match"


def table(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(DictReader(f))


def ratio(p, n):
    return F(p, n) if n else None


def mean(xs):
    return ratio(sum(xs), len(xs))


def count(xs):
    return sum(x is True for x in xs), sum(type(x) is bool for x in xs)


def protocol(lock, sample, reveal, complete, exposed):
    return ("可验" if complete and not exposed and all(type(t) is int for t in (lock,sample,reveal))
            and lock < min(sample, reveal) else "探索")


def partition(matches, links, target):
    # 身份已经归一。先并关系，再排目标或已污染组。
    groups = {m: {m} for m in matches}
    for a,b in links:
        merged = groups[a] | groups[b]
        for m in merged:
            groups[m] = merged
    return sorted({tuple(sorted(g)) for g in groups.values() if g.isdisjoint(target)})


def exposure(seal, contact, decision, done):
    # STU5 两个已隔离根，另一个有独立时间线。本题全部是同历法小时。
    prior = None if None in (seal, contact) or seal == contact else seal < contact
    if None in (decision, done, contact) or contact in (decision, done) or done < decision:
        return prior, "待核"
    return prior, ("前" if done < contact else "后" if decision > contact else "跨界")


def millis(x, minimum=0):
    if type(x) is not int or x < minimum:
        raise ValueError("游戏毫秒错形或越域")
    return x


def population_detail(receipt, release, deadline, travel, excluded=False):
    """10A 渡口。前两项可为0，已证外路为正耗时。独立阻断也不遮蔽各字段缺口。"""
    if type(excluded) is not bool:
        raise ValueError("否决标识错形")
    fields = dict(receipt=receipt,release=release,deadline=deadline,travel=travel)
    gaps = []
    for name,t in fields.items():
        if t is None:
            gaps.append(name)
        else:
            millis(t,1 if name in ("travel","deadline") else 0)
    ready = None if None in (receipt,release) else max(receipt,release)
    latest = None if None in (deadline,travel) else deadline-travel
    slack = None if None in (ready,latest) else latest-ready
    # 0 和 1 是开局、正路程的可证下界，不能补进 ready 或 slack。
    known = [t for t in (receipt,release) if t is not None]
    late = deadline is not None and max(known,default=0) > deadline-(1 if travel is None else travel)
    status = "BLOCKED" if excluded else "TOO_LATE" if late else "PREFIX_GAP" if gaps else "ELIGIBLE"
    return dict(status=status,ready=ready,latest=latest,slack=slack,gaps=tuple(gaps))


def population(receipt, release, deadline, travel, excluded=False):
    s = population_detail(receipt,release,deadline,travel,excluded)["status"]
    return None if s=="PREFIX_GAP" else s=="ELIGIBLE"


def support(layers):
    common = {s for s,arms in layers.items() if True in arms and False in arms}
    return common, ratio(sum(len(layers[s]) for s in common), sum(map(len,layers.values())))


def closed_segments(windows):
    merged = []
    for a,b in sorted(windows):
        if millis(a)>millis(b):
            raise ValueError("及时闭段倒序")
        if merged and a <= merged[-1][1]+1:
            merged[-1] = (merged[-1][0], max(b,merged[-1][1]))
        else:
            merged.append((a,b))
    return merged


def adoption(windows, starts, exhaustive):
    """已将各时窗按各段端点与期限折算为离散的及时闭段，starts 为已核本任务外路启动界。"""
    merged = closed_segments(windows)
    overlap = False
    for lo,hi in starts:
        assert type(lo) is type(hi) is int and lo <= hi
        if any(a <= lo <= hi <= b for a,b in merged):
            return True
        overlap |= any(lo <= b and hi >= a for a,b in merged)
    return False if exhaustive and not overlap else None


def presence(xs, closed=True):
    if any(x is True for x in xs):
        return True
    return False if closed and xs and all(x is False for x in xs) else None


def gameweight(games, fixed=True):
    out = []
    for seats in games:
        assert all(w >= 0 for w,p in seats)
        if fixed and any(w and p is None for w,p in seats):
            continue
        total = sum(w for w,p in seats if p is not None)
        if total:
            out.append(sum(w*p for w,p in seats if p is not None)/F(total))
    return mean(out), len(out)


def execution(attempts):
    """按已去重的有权尝试根，输入实启点或闭界、及时闭段、已证未启、任务半开界。

    缺实启读数与确有实启但时刻未明分开。后者须有独立同根任务归属证明，
    以“已启”传入。旧三元组只有最晚界，不足以判时序，拒收。
    """
    phases = []
    for start,windows,no_start,task in attempts:
        if type(no_start) is not bool or (no_start and start is not None):
            raise ValueError("核实终止、未启与无重启凭证")
        if start is None:
            phases.append("未启" if no_start else "执行未知")
            continue
        if start=="已启":
            phases.append("时界未定")
            continue
        if type(start) is int:
            lo = hi = millis(start)
        elif type(start) in (list,tuple) and len(start)==2 and millis(start[0])<=millis(start[1]):
            lo,hi = start
        else:
            raise ValueError("实启界错形")
        if task is None:
            phases.append("归属未定")
            continue
        opened,until = task
        millis(opened)
        if until is not None and millis(until)<=opened:
            raise ValueError("任务界倒序")
        segments = closed_segments(windows or ())
        if hi<opened or (until is not None and lo>=until):
            phase = "OUTSIDE_TASK"
        elif lo<opened or (until is not None and hi>=until):
            phase = "归属未定"
        elif not segments:
            phase = "时界未定"
        elif hi<segments[0][0]:
            phase = "早启"
        elif lo>segments[-1][1]:
            phase = "迟发"
        elif any(a<=lo<=hi<=b for a,b in segments):
            phase = "及时"
        elif all(hi<a or lo>b for a,b in segments):
            phase = "窗洞"
        else:
            phase = "时界未定"
        phases.append(phase)
    unknown = sum(p in ("OUTSIDE_TASK","归属未定","执行未知") for p in phases)
    known = len(phases)-unknown
    return dict(started=(known-phases.count("未启"),known),unknown=unknown,phases=tuple(phases))


def outcome(arrival, end, inclusive=True, closed_absence=False):
    if arrival is None:
        return False if closed_absence else None
    lo,hi = arrival
    a,b = end
    if hi < a or inclusive and hi == a:
        return True
    if lo > b or not inclusive and lo == b:
        return False
    return None


def audit_detail(rows, plan, repeats=None):
    # Audit-1 仅有五个小窗，直接枚举同类锚配对。
    def items(seq):
        by_id = {}
        for key,kind,t in seq:
            if type(key) is not str or type(kind) is not str or type(t) is not int:
                raise ValueError("标注错形")
            if by_id.setdefault(key,(kind,t))!=(kind,t):
                raise ValueError("标注同号异体")
        return [(k,*v) for k,v in sorted(by_id.items())]

    def canonical(r):
        if type(r["pi"]) is not str:
            raise ValueError("概率错形")
        try:
            prob = F(r["pi"])
        except (ValueError,ZeroDivisionError) as e:
            raise ValueError("概率错形") from e
        if not 0<prob<=1:
            raise ValueError("概率越界")
        return dict(r,pi=str(prob),pred=items(r["pred"]),
                    ref=None if r["ref"] is None else items(r["ref"]))
    if set(plan)!={"W1","W2","W3","W4","W5"}:
        raise ValueError("须取独立完整登记")
    frozen = [canonical(plan[key]) for key in sorted(plan)]
    if digest(frozen)!="86b23b2968f98d9f1e7abea7d645bf521ece2d01297e152208669277eeb0fcb9":
        raise ValueError("不能更换Audit-1登记")
    book = {}
    for packet in rows:
        r = canonical(packet)
        key = r["id"]
        if key not in plan or r != canonical(plan[key]):
            raise ValueError("窗件不符")
        book[key] = r
    if book.keys() != plan.keys():
        raise ValueError("漏窗")
    if repeats is not None and (type(repeats) is not dict or not repeats.keys()<=book.keys()
                                or any(type(n) is not int or n<0 for n in repeats.values())):
        raise ValueError("抽次错形")
    counts = {k:1 if repeats is None else repeats.get(k,0) for k in sorted(book)}
    tp = fn = fp = unknown = unchecked = unscanned = F(0)
    pending = []
    for key,n in counts.items():
        r = book[key]
        pi = F(r["pi"])
        w = n/pi
        if r["state"]=="UNSCANNED":
            unscanned += w
        if r["ref"] is None:
            unknown += w
            unchecked += w*len(r["pred"])
            pending.extend([key]*n)
            continue
        def match(refs, used=()):
            if not refs:
                return (0,0,())
            i,c,t = refs[0]
            options = [match(refs[1:],used)]
            for j,d,u in r["pred"]:
                if c == d and j not in used and abs(t-u) <= 1:
                    n,dt,pairs = match(refs[1:],used+(j,))
                    options.append((n-1,dt+abs(t-u),((i,j),)+pairs))
            return min(options)
        size = -match(sorted(r["ref"]))[0]
        tp += w*size
        fn += w*(len(r["ref"])-size)
        fp += w*(len(r["pred"])-size)
    return dict(kind="FULL" if repeats is None else "REPLICATE",design="Audit-1",
                counts=counts,pending=pending,
                metrics=(tp,fn,fp,unknown,unchecked,unscanned,ratio(fn,tp+fn),ratio(fp,tp+fp)))


def audit(rows, plan, repeats=None):
    detail = audit_detail(rows,plan,repeats)
    m = detail["metrics"]
    return *m[:3],m[6],detail["pending"]


def quantile(xs, p, target=None):
    if not xs:
        return None,None
    ys = sorted(xs)
    assert 0 <= p <= 1
    pos = (len(ys)-1)*p
    i = int(pos)
    q = ys[i]+(pos-i)*(ys[ceil(pos)]-ys[i])
    if target is None or len(ys) < 2 or ys[0] == ys[-1]:
        return q,None
    mu = mean(ys)
    variance = F(sum((x-mu)**2 for x in ys),len(ys)-1)
    # 小值优，z 的平方先精确求值，根向外界定到百万分之一。
    z2 = (mu-target)**2/variance
    scale = 10**6
    low = F(isqrt(int(z2*scale**2)),scale)
    high = low if low**2==z2 else low+F(1,scale)
    return q, (low,high) if target <= mu else (-high,-low)


def contrast(layers, weights):
    assert len(layers) == len(weights) and min(weights) >= 0 and sum(weights) == 1
    def delta(a,n,b,m):
        return F(a,n)-F(b,m) if n and m else None
    ds = [delta(*r) for r in layers]
    standard = None if None in ds else sum(w*d for w,d in zip(weights,ds))
    return ds,delta(*map(sum,zip(*layers))),standard


def association(a,b):
    return a-b,ratio(a-b,b)


def arms(pairs):
    return tuple(z for arm in (True,False) for z in count([y for a,y in pairs if a is arm]))


def bounds(pairs, legal=lambda x:True):
    # 按同根联合可行域选分配、终点，再检跨根共享约束。只演示小域。
    choices = [(True,False) if x is None else (x,) for row in pairs for x in row]
    estimates = {}
    empty = 0
    for values in product(*choices):
        rows = tuple(zip(values[::2],values[1::2]))
        if not legal(rows):
            continue
        d = contrast([arms(rows)],[1])[2]
        if d is None:
            empty += 1
        else:
            estimates[d] = rows
    return ((min(estimates),max(estimates)) if estimates else None),empty,estimates


def adoption_bounds(xs, people=0, threshold=0):
    yes,known = count(xs)
    if not xs or min(people,known)<threshold:
        return None
    return F(yes,len(xs)),F(yes+len(xs)-known,len(xs))

def interval(groups, statistic, min_groups, min_repeats, alpha=F(1,20), *, cells=None):
    # 只供小型教学题，按输入序穷举所有有序抽次，非 10B Bench-1 的抽样登记。
    n = len(groups)
    assert 0 < n <= 5 and 0<alpha<1
    values = []
    for draw in product(groups,repeat=n):
        members = [v for cluster in draw for v in cluster]
        missing = cells and any(not any(valid(r) for r in members) for valid in cells.values())
        values.append(statistic(members) if members and not missing else None)
    used = [d for d in values if d is not None]
    if cells is None:
        # 此分支仅供已配对损失、单格单值和单率。比较多格须明给各格入组谓词。
        effective = sum(bool(g) and statistic(g) is not None for g in groups)
        least = effective
    else:
        effective = {k:sum(any(valid(r) for r in g) for g in groups) for k,valid in cells.items()}
        least = min(effective.values())
    shown = (type(min_groups) is int and type(min_repeats) is int and
             least>=min_groups>0 and len(used)>=min_repeats>0)
    ci = tuple(quantile(used,p)[0] for p in (alpha/2,1-alpha/2)) if shown else None
    if ci is not None and ci[0]==ci[1]:
        ci = None
    return values,effective,ci


def weakest(groups, floor, coverage_floor=0):
    if any(not 0<=h<=n<=t for h,n,t in groups.values()) or not 0<=coverage_floor<=1:
        raise ValueError("计数或覆盖门槛越界")
    coverage = {s:F(n,t) for s,(hits,n,t) in groups.items() if t}
    hits = {s:F(h,n) for s,(h,n,t) in groups.items()
            if n and n>=floor and coverage[s]>=coverage_floor}
    def lows(r):
        return {s for s in r if r[s] == min(r.values())}
    return lows(coverage),lows(hits),set(groups)-set(hits)


def sensitivity(a,b,weights):
    root = F(-b,a-b) if a!=b else None
    return (root if root is not None and 0<=root<=1 else None),[a*w+b*(1-w) for w in weights]


def stability(groups, tolerance):
    # 单层合成例。其余条件已锁为通过，组为甲成功、甲数、乙成功、乙数。
    def diff(rows):
        return contrast([tuple(map(sum,zip(*rows)))],[1])[2]
    base = diff(groups)
    ds = [diff(groups[:i]+groups[i+1:]) for i in range(len(groups))]
    if None in [base]+ds:
        return ds,None,None
    distance = max(abs(d-base) for d in ds)
    return ds,distance,distance<=tolerance and all(d*base>0 for d in ds)


def limits(rows, outer, inner, expected, closed, authorized=True):
    # 11A2 §4 已核三项 K4Q/1 绑定的投影。e 代表完整依据版本。
    if authorized is not True:
        return "不可用"
    if any(type(x) is not bool for x in (outer,inner,closed)) or (outer and inner):
        raise ValueError("非本题绑定")
    unique = {}
    for key,q,y,e in rows:
        if key not in expected or any(v is not None and type(v) is not bool and v!="冲突" for v in (q,y)):
            raise ValueError("异题或错形")
        if key in unique and unique[key] != (q,y,e):
            return "冲突"
        unique[key] = q,y,e
    violations = False
    complete = closed and unique.keys()==expected
    valid = 0
    for q,y,_ in unique.values():
        if q=="冲突" or q is True and y=="冲突":
            return "冲突"
        if q is None or q is True and y is None:
            complete = False
        elif q is True:
            valid += 1
            violations |= (y == inner)
    if violations:
        return outer
    if not complete:
        return None
    return not outer if valid else "不适用"


def advantage(sampling, missing, line, supported):
    return supported and None not in (sampling,missing) and min(sampling,missing)>line


def mechanism(joint,block,draw,neither,tests):
    return (joint-block, None if neither is None else joint-block-draw+neither,
            [k for k,required,ok in tests if required is False and ok is True])


def transfer(pred, test, tolerance, comparable):
    if not comparable:
        return None
    lo,hi = test[0]-pred[1],test[1]-pred[0]
    return (lo,hi), ("保留" if -tolerance<=lo<=hi<=tolerance else
                     "限域" if lo>tolerance or hi < -tolerance else "待验")


def gate(distance,seen):
    pred = 89000+(distance+1)//2
    return pred,pred<100000,(transfer((pred,pred),(seen,seen),0,True)[1]=="保留"
                             and (seen<100000)==(pred<100000))


def recurrence(pairs, threshold):
    # C/W/R 为已裁决的正确、错答和误拒，固定应答名册。
    changes = {tag:pairs.count(tuple(tag)) for tag in ("WC","CW","WW","CR","WR","RW")}
    answer = sum(y!="R" for x,y in pairs)
    correct = sum(y=="C" for x,y in pairs)
    return changes,answer,correct,bool(pairs) and ratio(answer,len(pairs))>=threshold


def confidence(rows):
    eligible = [(p,y) for p,y,lock,received in rows if type(y) is bool and
                (received=="独立" or type(received) is int and lock<received)]
    paired = [(p,y) for p,y in eligible if p is not None]
    return len(eligible),len(paired),mean([100*(p-int(y)) for p,y in paired])


def state(observed, received, cutoff, ttl, first=False):
    if (any(type(x) is not int or x<0 for x in (observed,received,cutoff,ttl))
            or not observed<=received<=cutoff
            or received==cutoff and first is not True or cutoff-observed>ttl):
        return None
    return cutoff-observed,cutoff-received


def drivers(funded,slots):
    return {(i,j): min(funded+i,slots+j)-min(funded,slots)
            for i,j in product((0,1),repeat=2) if i or j}


def pathway(income,cost):
    return {cause for cause,possible in (("少入",income is None or income<10),
                                        ("多付",cost is None or cost>5)) if possible}


def transition(stock, steps, price):
    # 本题明定不足即停且无其他收入。保留停线分支。
    states = {(stock,True)}
    for choices in steps:
        states = {(s+x-price,True) if s+x>=price else (s+x,False)
                  for s,live in states if live for x in choices} | {(s,False) for s,l in states if not l}
    return states


def feedback(pulse, net, when, spend, step_ms):
    if when<=1 or (spend is not None and spend<when) or not net:
        return None
    return (when-1)*step_ms,net,("增强" if net*pulse>0 else "抑制")


def models(assumptions):
    candidates = {k for k,requirements in assumptions.items() if False not in requirements}
    return candidates,len(candidates)>1


def opponent(allowed, seen, decision, min_adjust=None, first=None):
    """只验本轮信号尚可影响锁定的必要条件。first 指同刻调整已完成在先。"""
    if len(set(allowed))<2:
        return False
    if None in (seen,decision):
        return None
    if millis(seen)>millis(decision):
        return False
    if min_adjust is None:
        return None
    earliest = seen+millis(min_adjust)
    if earliest==decision:
        return first if type(first) is bool else None
    return earliest<decision


def latent(distances, age, max_speed, full_misses, positive=None):
    possible = {k for k,d in distances.items() if d<=age*max_speed}-full_misses
    return possible if positive is None else possible & positive


def timing(scenarios):
    # 互斥情景分别列出，本题每条路上准备及移动段各自独立。
    return {None if path is None else tuple(map(sum,zip(*path))) for path in scenarios}


def projection(lo, hi, baseline, tol):
    if baseline is None:
        return None
    flags = {"增":hi>baseline+tol,"减":lo<baseline-tol,
             "平":lo<=baseline+tol and hi>=baseline-tol}
    return {k for k in flags if flags[k]}


def time_sensitivity(travel, preparation, due):
    results = {v:preparation+v<=due for v in sorted(travel)}
    return results, next((v for v in results if not results[v]),None)


def discriminator(predictions, x, error_ms=0):
    return {k for k,(lo,hi) in predictions.items() if lo-error_ms<=x<=hi+error_ms}


def scout(reports, no_report=False, chase=(0,6)):
    # 红方题，0 复工、1 停工。输入为每种观测可相容的真实状态。净保底只供K3接口核对。
    # 独立固定应答名册。R1～4 均允许真报，R2 另有无报情景。
    expected = {"复","停","无"} if no_report else {"复","停"}
    if (type(no_report) is not bool or type(reports) is not dict or set(reports)!=expected
            or any(type(s) is not set or not s or any(type(i) is not int or i not in (0,1) for i in s)
                   for s in reports.values())
            or 0 not in reports["复"] or 1 not in reports["停"]
            or no_report and reports["无"]!={0,1}):
        return None
    wins = {}
    net = []
    for report,states in reports.items():
        # 无报只获准发展退路。收到报告但两态仍相容时仍在两项中比较。
        choices = {"发":(4,2)} if report=="无" else {"追":chase,"发":(4,2)}
        values = {name:min(pay[i] for i in states) for name,pay in choices.items()}
        top = max(values.values())
        wins[report] = {a for a,v in values.items() if v==top}
        net.append(top-1)
    return wins,min(net)


def forecast(lock, submit, visible, reveal, window, pred):
    return (None not in (lock,submit,visible,reveal,window,pred) and
            lock<=submit and lock<min(visible,reveal) and window[0]<=pred[0]<=pred[1]<window[1])

def error(pred, truth):
    # 单段闭界。失配距离区间，不用中点。
    if truth is None:
        return None
    a,b = pred
    lo,hi = truth
    near,far = max(0,a-hi,lo-b),max(0,a-lo,hi-b)
    hit = True if far==0 else (False if near>0 else None)
    return hit,b-a,near,far


def validation(events):
    # 每行同一独立组的一次预测，真值为点。本题预注册损失为到闭区间的距离。
    pairs, clusters = [], []
    for a,b,x in events:
        clusters.append([])
        if a is not None and b is not None and x is not None:
            pairs.append((error(a,(x,x)),error(b,(x,x))))
            clusters[-1].append(pairs[-1][0][2]-pairs[-1][1][2])
    if not pairs:
        return None
    metrics = []
    for i in (0,1):
        metrics.append((count([p[i][0] for p in pairs]),mean([p[i][1] for p in pairs]),
                        mean([p[i][2] for p in pairs]),sum(p[i][0] and not p[1-i][0] for p in pairs)))
    # 本算例另锁共同覆盖全数、有效组至少3、有效抽次至少20，仅作算法验算。
    ci = interval(clusters, mean, 3, 20)[2]
    if len(pairs)<len(events):
        ci = None
    return metrics, len(events)-len(pairs),ci


def calibration(pairs, cuts):
    bins = []
    for lo,hi in zip(cuts,cuts[1:]):
        ds = [p-int(y) for p,y in pairs if type(y) is bool and p is not None and
              (lo<=p<hi or p==hi==1)]
        bins.append((len(ds),mean(ds)))
    total = sum(n for n,_ in bins)
    return bins,ratio(sum(n*abs(d) for n,d in bins if n),total),len(pairs)-total


def update(hits, loss_lower=None, tolerance=None, enough=False):
    keep = {k for k,h in hits.items() if h is not False}
    downgrade = enough and loss_lower is not None and loss_lower>tolerance
    return keep,downgrade


ACTION_WINDOWS = dict(zip("abcdefg",[(1488000,None),(1499000,1749000),(1749000,None),
                                     (1499000,None),(1489000,None),(1508000,None),(1509000,None)]))


def ferry_replay(c_start=1758000, *, c_receipt=1754000, c_free=1750000,
                 c_arrival=1803000, c_full=True, result_enabled=True):
    """C-05 单变参。a 固定09研究映射，b～g 分轨。只改 c，给定同版凭据。
    时间字段为整数游戏毫秒。c_full 仅表示穷尽了及时启动，不证从未执行。
    """
    reg = json.loads((T/"10A-data.json").read_text(encoding="utf-8"))
    bridge = json.loads((K.parent/"09-ai-review/bridge.json").read_text(encoding="utf-8"))
    assert reg["protocol"]["id"]=="N19/R-FERRY/V1" and reg["route_binding"]["task_root"]==bridge["task_root"]
    assert reg["route_binding"]["members"]==bridge["members"] and bridge["clock"]=="game-ms"
    assert reg["prior_binding"]["question"]==bridge["question"]
    assert type(c_full) is type(result_enabled) is bool
    src = bridge["research_alias"]
    assert reg["decisions"][0]==[bridge["match"],src["actor"],src["slot"],src["source"],src["window"]]

    def read(phase):
        records = {}
        for r in table(T/("10A-"+phase+".csv")):
            s = r["source"]
            key = [r["match"],r["actor"],int(r["slot"]),s,int(r["window"])]
            assert key in reg["decisions"][1:] and s not in records
            records[s] = r
        assert set(records)==set("bcdefg")
        return records

    prior = bridge["prior"]
    facts = {"a":(prior["delivered_ms"],prior["release_ms"],prior["deadline_ms"],prior["travel_ms"])}
    for s,r in read("prefix").items():
        assert r["path"]=="open"
        facts[s] = tuple(1000*int(r[k]) for k in ("receipt","free","deadline","travel"))
    if c_receipt is not None and millis(c_receipt)<reg["window_goals"]["c"]["formed_ms"]:
        raise ValueError("先存目标未证，超出本例。与目标同刻时本例另给形成在先凭据")
    facts["c"] = (c_receipt,c_free,*facts["c"][2:])
    before = {s:population_detail(*facts[s]) for s in facts}
    eligible = {s for s,v in before.items() if v["status"]=="ELIGIBLE"}

    # 完整证明按本题另给。a 的 q2 / C5 查空仅覆盖已冻结的原时窗。
    assert (before["a"]["ready"],before["a"]["latest"])==(1512000,1518000)
    acts = {"a":(bridge["after"]["started_ms"],src["route"],src["orders"],True)}
    for s,r in read("action").items():
        roots = {reg["order_parent"].get(k,k) for k in r["orders"].split("+") if k}
        assert len(roots)<=1
        start = int(r["start"])*1000 if r["start"] else None
        acts[s] = (c_start if s=="c" else start,r["route"],next(iter(roots),None),
                   c_full if s=="c" else s in {"b","d","e","f"})  # 题内另给全扫，非命令覆盖
    attempts,adopts,actions = {},{},{}
    for s,(t,route,root,full) in acts.items():
        opened,until = ACTION_WINDOWS[s]
        in_task = t is not None and millis(t)>=opened and (until is None or t<until)
        windows = [(before[s]["ready"],before[s]["latest"])] if s in eligible else None
        outside = t is not None and not in_task
        actions[s] = (t,"OUTSIDE_TASK" if outside else None)
        if root and route=="outer":
            attempts[s] = (t,windows,False,(opened,until))
        if s in eligible:
            starts = [(t,t)] if in_task and route!="short" else []
            hit = adoption(windows,starts,full)
            adopts[s] = None if hit is True and route=="unknown" else hit

    by_game = defaultdict(list)
    for m,_,_,s,_ in reg["decisions"]:
        if s in eligible or before[s]["status"]=="PREFIX_GAP":
            by_game[m].append(adopts.get(s))
    out = dict(prefix=before,actions=actions,adoption=count(adopts.values()),
               presence=count([presence(v) for v in by_game.values()]),
               execution=execution(attempts.values()),
               eligible_execution=execution([v for s,v in attempts.items() if s in eligible]))
    if not result_enabled:
        return out

    # 独立 q8 和结果轨，本题中的 task_windows 是已核同版结果登记。
    arrivals = {"a":bridge["after"]["arrived_ms"]}
    for s,r in read("result").items():
        arrivals[s] = int(r["arrival"])*1000 if r["arrival"] else None
    arrivals["c"] = c_arrival
    conflict,results,allowed = {},{},{}
    blocked = False
    for key in reg["decisions"]:
        s = key[3]
        task = reg["task_windows"][s]
        assert task["key"]==key
        goal = prior["goal_ms"] if s=="a" else reg["window_goals"][s]["formed_ms"]
        low = max(x for x in (task["open_ms"],goal,*facts[s][:2]) if x is not None)
        high = task["next_ms"]
        d = facts[s][2]
        t,start_conflict = actions[s]
        x = arrivals[s]
        outside = t is not None and (t<low or high is not None and t>=high)
        if x is not None:
            if millis(x)<low:
                conflict[s] = "BEFORE_WINDOW"
            elif high is not None and x>=high:
                conflict[s] = "AFTER_WINDOW"
            elif outside:
                conflict[s] = "START_OUTSIDE"
            elif t is not None and x<t:
                conflict[s] = "BEFORE_START"
        if s not in eligible:
            continue
        actual = None if x is None or s in conflict else x
        results[s] = outcome(None if actual is None else (actual,actual),(d,d))
        blocked |= bool(start_conflict or outside or high is not None and low>=high)
        # 只对入组机会补全。本题选择未判仅可能由 g 缺轨或 c 去除全扫引起。
        last = before[s]["latest"]
        if high is not None:
            last = min(last,high-1)
        if actual is not None:
            last = min(last,actual)
        earliest_arrival = low if t is None else max(low,t)
        may_adopt = adopts[s] is True or (not acts[s][3] and low<=last)
        allowed[s] = (may_adopt,earliest_arrival<=d)
    ordered = list(adopts)
    pairs = [(adopts[s],results[s]) for s in ordered]
    def legal(rows):
        return all((not a or allowed[s][0]) and (not y or allowed[s][1])
                   for s,(a,y) in zip(ordered,rows))
    detail = (None,0,{}) if blocked else bounds(pairs,legal)
    return dict(out,conflict=conflict,outcome=count(results.values()),
                delta=contrast([arms(pairs)],[1])[2],bounds=detail[0],
                unavailable="unresolved_task_binding" if blocked else None)


def ferry():
    # 下段保留第一版的历史七行固定统计题。10A 独立口径见 ferry_replay。
    # 10A 题内各秒值先转整数游戏毫秒。七窗实启查遍的资格按本变参独立给定。
    reg = json.loads((T/"10A-data.json").read_text(encoding="utf-8"))
    assert digest(reg["protocol"])=="6e8bd77252965bddd0418d72a53cfac368c8fdafd8e0f1ddb36335005f79191c"
    assert reg["protocol"]["purpose"]=="discovery"
    rows = table(P/"10/0001/out/signals.csv")
    assert [[r["match"],r["actor"],int(r["slot"]),r["source"],int(r["window"])] for r in rows]==reg["decisions"]
    # 单独给出所在选择窗的穷尽证明。order_covered 仅描述命令流。
    scanned = {"a","b","c","d","e","f"}
    attempts, choices, results, strict = [],[],[],[]
    for row in rows:
        def ms(field):
            return 1000*int(row[field]) if row[field] else None
        receipt,release,d,travel,start,end = map(ms,["receipt","free","deadline","travel","start","arrival"])
        assert population(receipt,release,d,travel)
        window = [(max(receipt,release),d-travel)]
        actual = []
        if row["route"]=="outer" and start is not None:
            actual.append((start,start))
            attempts.append((start,window,False,ACTION_WINDOWS[row["source"]]))
        exhausted = row["source"] in scanned
        choices.append(adoption(window,actual,exhausted))
        event = (end,end) if end is not None else None
        results.append(outcome(event,(d,d)))
        strict.append(outcome(event,(d,d),False))
        if row["source"]=="c":
            new = [(window[0][0],d-travel-1)]
            assert adoption(new,actual,True) is False and adoption(new,actual,False) is None
            assert adoption(new,window,True) is None
    assert count(choices)==(4,6) and count(results)==(3,6) and count(strict)==(2,6)
    assert count([*choices[:2],False,*choices[3:]])==(3,6)
    assert execution(attempts)==dict(started=(5,5),unknown=0,phases=("迟发",)+("及时",)*4)
    extra = execution(attempts+[(None,[],True,None),(None,[],False,None)])
    assert extra["started"]==(5,6) and extra["unknown"]==1
    groups = defaultdict(list)
    for r,v in zip(rows,choices):
        groups[r["match"]].append(v)
    assert count([presence(xs) for xs in groups.values()])==(3,5)
    groups["FG-02"]=[False,None]
    assert count([presence(xs) for xs in groups.values()])==(2,4)
    assert adoption_bounds(choices)==(F(4,7),F(5,7))
    pairs = list(zip(choices,results))
    assert contrast([arms(pairs)],[1])[2]==F(1,6)
    assert bounds(pairs)[:2]==((F(-1,10),F(5,12)),0)
    # 单独取12原分类，不向其添加实启点。
    data = table(P/"12/0002/out/opportunities.csv")
    cards = [(r["match"]+"/"+r["opportunity"],True,
              int(r["arrive_rel_s"])<=0 if r["arrive_rel_s"] else None,"V1")
             for r in data if r["adopt"]=="yes"]
    keys = {"FG-02/A","FG-02/B","FG-03/A","FG-04/A"}
    assert {r[0] for r in cards}==keys
    def judge(rows):
        return [limits(rows,a,b,keys,True) for a,b in [(True,False),(False,True),(False,False)]]
    assert judge(cards)==[True,False,False]
    assert judge([r for r in cards if r[0]!="FG-02/B"])==[None,False,None]
    clash = [("FG-04/A",None,x,"V1") for x in (True,False)]
    assert judge(cards[:-1]+clash)==judge(cards[:-1]+clash[::-1])==["冲突"]*3
    assert judge(cards[:-1]+[("FG-04/A",None,"冲突","V1")])==judge(cards)
    assert judge([(k,False,None,"V1") for k in keys])==["不适用"]*3
    assert limits(None,1,None,None,None,False)=="不可用"
    assert advantage(F(1,5),F(1,8),F(1,10),True)
    assert not advantage(F(1,5),F(-1,10),0,True)


def digest(data):
    from hashlib import sha256
    return sha256(json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()


def check4():
    ferry()
    assert protocol(1,2,3,True,False)=="可验"
    assert protocol(2,2,3,True,False)==protocol(1,2,3,True,True)=="探索"
    assert partition("aabc",[("a","b")],"a")==[("c",)]
    assert partition("aabc",[("a","b"),("c","b")],"a")==[]
    for day,n in [(2,3),(4,2)]:
        before,when = exposure((day-3)*24,12,9,15)
        assert (2+before,when)==(n,"跨界")
    assert exposure(12,12,15,16)==(None,"后")
    assert [population(1512000,t,1560000,42000) for t in [1512000,1518000,1518001,1522000,None]]==[True,True,False,False,None]
    assert support({"开":[True,False],"闭":[True,False]})==({"开","闭"},1)
    assert support({"开":[True,False],"闭":[True]})==({"开"},F(2,3))
    for lo in range(11):
        for hi in range(lo,11):
            truths = {x<4 or 8<=x<10 for x in range(lo,hi+1)}
            assert adoption([(0,3),(8,9)],[(lo,hi)],True) is (truths.pop() if len(truths)==1 else None)
    assert adoption([(1,3),(4,7)],[(3,4)],False) is True
    assert gameweight([[(1,1)],[(1,1)],[(1,0)]])==(F(2,3),3)
    assert mean([F(2,2),F(0,2)])==F(1,2)
    assert gameweight([[(1,None),(1,0)]])==(None,0)
    assert gameweight([[(1,None),(1,0)]],False)==(0,1)
    rows = json.loads((T/"10C.json").read_text(encoding="utf-8"))["audit"]
    assert digest(rows)=="86b23b2968f98d9f1e7abea7d645bf521ece2d01297e152208669277eeb0fcb9"
    plan = {r["id"]:r for r in rows}
    assert audit(rows,plan)==(4,8,4,F(2,3),["W4"])
    assert audit(rows+[dict(rows[0],pi="2/4",pred=rows[0]["pred"][::-1])],plan)==audit(rows,plan)
    assert audit(rows,plan,dict(dict.fromkeys(plan,1),W1=2))[3]==F(5,9)
    try:
        audit(rows[:1]+rows[:1]+rows[2:],plan)
    except ValueError:
        pass
    else:
        raise AssertionError("误收缺窗")
    xs = [10000,20000,30000]
    p = F(3,4)
    assert quantile(xs,p,15000)==(25000,(F(1,2),F(1,2)))
    assert xs[ceil(len(xs)*p)-1]==30000 and quantile([10000]*3,p,15000)==(10000,None)
    layers = [(8,10,63,90),(36,90,3,10)]
    assert contrast(layers,[F(1,2)]*2)==([F(1,10)]*2,F(-22,100),F(1,10))
    assert contrast([layers[0],(36,90,0,0)],[F(1,2)]*2)[2] is None
    assert association(F(4,5),F(7,10))==(F(1,10),F(1,7))
    assert association(F(1,10),0)==(F(1,10),None)
    mine = [True]*6+[False]*3+[None]
    assert adoption_bounds(mine,10,8)==(F(3,5),F(7,10))
    assert adoption_bounds(mine[2:],8,8) is None
    assert bounds([(True,None)])[1]==2
    assert interval([[1],[-1]],mean,3,4)==([1,0,0,-1],2,None)
    assert interval([[1],[-1]],mean,2,4,F(1,2))[2]==(F(-1,4),F(1,4))
    assert interval([[1],[]],mean,1,1)[0][-1] is None
    g = {"甲":(3,4,8),"乙":(4,8,8)}
    assert weakest(g,4)==({"甲"},{"乙"},set())
    assert weakest(dict(g,丙=(0,0,0)),4)==({"甲"},{"乙"},{"丙"})
    a,b = contrast([(18,30,4,10),(2,10,12,30)],[F(1,2)]*2)[0]
    assert sensitivity(a,b,[F(1,4),F(1,2),F(3,4)])==(F(1,2),[F(-1,10),0,F(1,10)])
    assert sensitivity(a,a,[0,F(1,2),1])==(None,[a,a,a])
    assert sensitivity(1,-2,[0,F(2,3),1])==(F(2,3),[-2,0,1])
    assert stability([(62,100,50,100),(58,100,50,100)],F(3,100))[1:]==(F(2,100),True)
    assert stability([(74,100,50,100),(46,100,50,100)],F(3,100))[1:]==(F(14,100),False)
    assert mechanism(4000,-1000,-2000,-3000,[])==(5000,4000,[])
    assert mechanism(4000,-1000,-2000,-7000,[("乙",False,True)])==(5000,0,["乙"])
    assert mechanism(4000,-1000,-2000,None,[])==(5000,None,[])
    assert transfer((10,10),(8,12),3,True)==((-2,2),"保留")
    assert transfer((10,10),(12,16),3,True)==((2,6),"待验")
    assert [gate(d,t) for d,t in [(21998,99999),(21999,100000),(24000,101000),(24000,101001)]]==[
        (99999,True,True),(100000,False,True),(101000,False,True),(101000,False,False)]
    for n in [9,8]:
        ch,ans,ok,passed = recurrence([("C","C")]*n+[("C","R")]*(10-n),F(9,10))
        assert (ch["CR"],ans,ok,passed)==(10-n,n,n,n==9)
    scores = [(F(9,10),y,14,"独立") for y in (True,False)]
    assert confidence(scores)==(2,2,40)
    assert confidence(scores+[(None,False,14,"独立")])==(3,2,40)
    for receipt,accepted in [(12,False),(14,False),(15,True),(None,False)]:
        assert confidence([(F(9,10),True,14,receipt)])[0]==int(accepted)


def check5():
    assert state(110000,118000,120000,10000)==(10000,2000)
    assert all(state(110000,r,120000,10000) is None for r in (120000,120001,None))
    assert state(110000,118000,120000,9999) is None
    assert state(110000,118000.0,120000,10000) is None
    assert drivers(2,1)[0,1]==1 and drivers(1,1)=={(1,0):0,(0,1):0,(1,1):1}
    assert pathway(8,5)=={"少入"} and pathway(None,None)=={"少入","多付"}
    assert transition(100,[(20,)]*3,40)=={(40,True)}
    assert transition(100,[(20,),(20,),(0,20)],40)=={(20,True),(40,True)}
    assert transition(0,[(0,),(60,)],40)=={(0,False)}
    assert feedback(10,4,3,None,1000)==(2000,4,"增强")
    assert feedback(10,4,3,2,1000) is None
    assert models({"过路":[True],"封路":[None]})==({"过路","封路"},True)
    assert models({"过路":[True]})==({"过路"},False)
    assert opponent(["甲","乙"],3,4,0) and not opponent(["甲"],3,4,0)
    assert opponent(["甲","乙"],20000,24000,3000)
    assert not opponent(["甲","乙"],22000,24000,3000)
    assert opponent(["甲","乙"],20000,24000) is None
    for first in (True,False,None):
        assert opponent(["甲","乙"],21000,24000,3000,first) is first
    distances = {"甲":0,"乙":2,"丙":8}
    assert latent(distances,2,1,{"甲"})=={"乙"}
    assert latent(distances,2,1,set())=={"甲","乙"}
    route = [(2000,3000),(5000,7000)]
    assert timing([route])=={(7000,10000)}
    assert timing([route,None])=={(7000,10000),None}
    assert projection(60,65,50,5)=={"增"} and projection(48,60,50,5)=={"平","增"}
    assert time_sensitivity([7999,8000,8001],2000,10000)==({7999:True,8000:True,8001:False},8001)
    assert time_sensitivity([7999,8000,8001],2000,10001)==({7999:True,8000:True,8001:True},None)
    pred = {"设防":(6000,10000),"经过":(0,6000)}
    assert discriminator(pred,6001)=={"设防"}
    assert discriminator(pred,6000)==discriminator(pred,6001,1)=={"设防","经过"}
    assert scout({"复":{0},"停":{1}})==({"复":{"发"},"停":{"追"}},3)
    assert scout({"复":{0},"停":{1},"无":{0,1}},True)[1]==1
    assert scout({"复":{0},"停":{1},"无":{0,1}},True,(3,6))==({"复":{"发"},"停":{"追"},"无":{"发"}},1)
    assert scout({"复":{0,1},"停":{1}},False,(3,6))==({"复":{"追"},"停":{"追"}},2)
    assert scout({"复":{0},"停":{0,1}})==({"复":{"发"},"停":{"发"}},1)
    assert scout({"复":{0,1},"停":{1}})==({"复":{"发"},"停":{"追"}},1)
    assert scout({}) is None and scout({"复":{0},"停":None}) is None
    assert scout({"复":{0}}) is None and scout({"复":{False},"停":{1}}) is None
    assert scout({"复":{0},"停":{1}},True) is None
    assert scout({"复":{0},"停":{1},"无":{0}},True) is None
    assert forecast(1,1,2,3,(105000,120000),(110000,115000))
    assert not forecast(2,2,1,3,(105000,120000),(110000,115000))
    a,b = (2000,5000),(6000,9000)
    assert [error(p,(4000,4000)) for p in (a,b)]==[(True,3000,0,0),(False,3000,2000,2000)]
    assert all(error(p,(4000,7000))[0] is None for p in (a,b))
    events = [(a,a,4000),(a,a,5000),(a,b,4000),(b,b,4000)]
    scored,excluded,ci = validation(events)
    assert (scored[0][0],scored[1][0],scored[0][3],excluded)==((3,4),(2,4),1,0)
    assert ci and ci[0]<0 and ci[1]==0
    events[2] = (a,None,4000)
    scored,excluded,ci = validation(events)
    assert scored[0][0]==scored[1][0]==(2,3) and excluded==1 and ci is None
    prob = F(4,5)
    for y,d,n in [(False,F(1,20),4),(None,F(-1,5),3)]:
        bins,ece,missing = calibration([(prob,x) for x in (True,True,True,y)],[0,prob,1])
        assert bins==[(0,None),(n,d)] and ece==abs(d) and missing==4-n
    assert (prob-0)**2==F(16,25)
    for upper,kept in [(5000,{"乙"}),(8000,{"甲","乙"})]:
        hits = {k:error((0,u),(8000,8000))[0] for k,u in [("甲",upper),("乙",8000)]}
        assert update(hits)==(kept,False)
    assert update({},F(1,4),F(1,5),True)[1] and not update({},F(1,5),F(1,5),True)[1]


def retest_c05():
    points = (None,0,1518000,1518001,1560000)
    n = 0
    for s,f,d,t in product(points,points,(None,1560000),(None,42000,1560001)):
        p = population_detail(s,f,d,t)
        earliest = max(s or 0,f or 0)+(t or 1)
        wanted = False if d is not None and earliest>d else None if None in (s,f,d,t) else True
        assert population(s,f,d,t) is wanted
        assert (p["ready"] is None)==(s is None or f is None)
        assert (p["latest"] is None)==(d is None or t is None)
        assert (p["slack"] is None)==(None in (s,f,d,t))
        n += 1
    assert n==150
    assert population(None,None,None,None,True) is False
    assert population_detail(1560000,None,1560000,None)==dict(
        status="TOO_LATE",ready=None,latest=None,slack=None,gaps=("release","travel"))
    for bad in [(True,None,None,None),(0,0,0,1),(0,0,1,0),(0,None,10,2.0)]:
        try:
            population(*bad)
        except ValueError:
            continue
        raise AssertionError("误收错形时点")

    task = ACTION_WINDOWS["c"]
    windows = [(1754000,1758000)]
    for t,phase in [(1748999,"OUTSIDE_TASK"),(1749000,"早启"),(1753000,"早启"),
                    (1753999,"早启"),(1754000,"及时"),(1758000,"及时"),(1758001,"迟发")]:
        r = ferry_replay(t)
        ok = phase=="及时"
        assert r["execution"]["phases"][2]==phase
        assert r["execution"]["started"]==((4,4) if t<1749000 else (5,5))
        assert r["execution"]["unknown"]==int(t<1749000)
        assert r["adoption"]==(3+ok,6) and r["presence"]==(3,5)
        if t<1754000:
            assert r["outcome"]==(3,5) and r["delta"]==F(1,2)
            assert r["conflict"]=={"c":"START_OUTSIDE"}
            assert r["bounds"] is None and r["unavailable"]=="unresolved_task_binding"
        else:
            assert r["outcome"]==(3,6) and not r["conflict"]
        assert ferry_replay(t,c_full=False)["adoption"]==((4,6) if ok else (3,5))
        partial = ferry_replay(t,result_enabled=False)
        assert "outcome" not in partial and partial=={k:r[k] for k in partial}
    assert ferry_replay(1753000)["execution"]["phases"]==("迟发","及时","早启","及时","及时")
    assert ferry_replay(1753000,c_receipt=1753000)["execution"]["phases"][2]=="及时"
    assert ferry_replay(1753000,c_arrival=None)["conflict"]=={}
    assert ferry_replay(1753000,c_arrival=None)["bounds"] is None
    assert ferry_replay(c_arrival=1757000)["conflict"]=={"c":"BEFORE_START"}
    assert ferry_replay(c_arrival=1753000)["conflict"]=={"c":"BEFORE_WINDOW"}
    assert ferry_replay(c_arrival=None)["bounds"]==(F(-1,10),F(2,3))
    for t,status in ((1758000,"PREFIX_GAP"),(1758001,"TOO_LATE")):
        r = ferry_replay(c_receipt=t,c_free=None)
        assert r["prefix"]["c"]["status"]==status and r["execution"]["started"]==(5,5)
        assert r["eligible_execution"]["started"]==(4,4) and r["adoption"]==(3,5)
    assert ferry_replay()["bounds"]==(F(-1,10),F(5,12))
    for t,phase in [((1748999,1749000),"归属未定"),((1753999,1754000),"时界未定"),
                    ((1754000,1758000),"及时"),((1758000,1758001),"时界未定"),
                    ("已启","时界未定"),(None,"执行未知")]:
        assert execution([(t,windows,False,task)])["phases"]==(phase,)
    assert execution([(1749000,[(0,1754000)],False,ACTION_WINDOWS["b"])])["started"]==(0,0)
    for t,phase in [(6000,"窗洞"),((3999,6000),"时界未定"),((4000,7999),"窗洞"),(8000,"及时")]:
        assert execution([(t,[(0,3999),(8000,9999)],False,(0,None))])["phases"]==(phase,)
    assert execution([(1754000,None,False,task)])["phases"]==("时界未定",)
    for bad in [(1754000,1758000,False),(1754000,windows,True,task),(False,windows,False,task)]:
        try:
            execution([bad])
        except ValueError:
            continue
        raise AssertionError("只有上界、未启冲突、布尔错形应拒绝")


def retest_statistics():
    rows = json.loads((T/"10C.json").read_text(encoding="utf-8"))["audit"]
    plan = {r["id"]:r for r in rows}
    w1 = rows[0]
    retry = dict(w1,ref=w1["ref"]*2,pred=w1["pred"]*2,pi="2/4")
    full = audit_detail([retry]+rows,plan)
    assert full==audit_detail(rows,plan) and full["metrics"]==(4,8,4,1,1,2,F(2,3),F(1,2))
    for n,f in ((1,F(2,3)),(2,F(5,9)),(3,F(1,2))):
        repeats = dict(dict.fromkeys(plan,1),W1=n)
        rep = audit_detail(rows,plan,repeats)
        assert rep["kind"]=="REPLICATE" and rep["metrics"][6]==f
    assert audit(rows,plan,{"W2":1})==(0,4,0,1,[])
    assert audit_detail(rows,plan,{"W3":2,"W4":3})["metrics"]==(0,4,0,3,3,4,1,None)
    assert audit_detail(rows,plan,{})["metrics"]==(0,0,0,0,0,0,None,None)
    for records,counts in [([dict(w1,pred=w1["pred"]+[["i","A",103]])]+rows,None),
                           (rows[1:],{"W4":1}),(rows,{"W1":False}),(rows,{"W1":-1}),
                           (rows,{"W6":1}),([dict(w1,pi="5/8")]+rows,None)]:
        try:
            audit(records,plan,counts)
        except ValueError:
            continue
        raise AssertionError("抽样或登记错形应停发")
    values,n,ci = interval([[10]*3]*4+[[100]],lambda xs:quantile(xs,F(1,2))[0],3,20)
    assert n==5 and len(values)==3125 and values.count(10)==3104 and values.count(100)==21 and ci is None
    cells = {arm:(lambda row,k=arm:row[0] is k and row[1] is not None) for arm in (True,False)}
    groups = [[(a,y)] for a,y in product((True,False),repeat=2)]
    def diff(rows):
        return contrast([arms(rows)],[1])[2]
    values,n,ci = interval(groups,diff,2,20,cells=cells)
    assert n=={True:2,False:2} and values.count(None)==32 and ci==(-1,1)
    assert interval(groups,diff,3,20,cells=cells)[2] is None
    assert interval([[1],[]],lambda rows:min(rows),1,1)[0]==[1,1,1,None]
    groups = {"甲":(1,4,9),"乙":(3,8,8),"丙":(3,8,8),"丁":(0,0,0)}
    assert weakest(groups,4,F(1,2))==({"甲"},{"乙","丙"},{"甲","丁"})
    groups["甲"] = (1,4,8)
    assert weakest(groups,4,F(1,2))==({"甲"},{"甲"},{"丁"})
    assert sensitivity(F(1,3),F(-1,6),[F(1,4),F(1,3),F(1,2)])==(F(1,3),[F(-1,24),0,F(1,12)])
    assert not stability([(3,5,1,5),(1,5,2,5)],F(3,4))[2]
    assert calibration([(F(9,10),False),(F(1,10),True)],[0,F(1,2),1])[1]==F(9,10)
    assert calibration([(F(9,10),True),(F(1,10),False)],[0,F(1,2),1])[1]==F(1,10)


def boundary_checks():
    # 以逐点真值对照并集和闭界。此处六个毫秒点的64种分段不依赖上面的求并算法。
    for mask in range(64):
        good = {v for v in range(6) if mask >> v & 1}
        spans = [(x,x) for x in reversed(sorted(good))]
        for lo,hi in combinations_with_replacement(range(6),2):
            covered = set(range(lo,hi+1))
            for exhaustive in (True,False):
                expected = True if covered<=good else (False if not covered&good and exhaustive else None)
                assert adoption(spans,[(lo,hi)],exhaustive) is expected
    for values in product((True,False,None),repeat=4):
        for closed in (False,True):
            for outer,inner in ((False,False),(True,False),(False,True)):
                rows = [(i,True,x,"v1") for i,x in enumerate(values)]
                valid = [x is not inner for x in values if x is not None]
                expected = outer if not all(valid) else (not outer if closed and len(valid)==4 else None)
                assert limits(rows,outer,inner,set(range(4)),closed) is expected
    for l,h in combinations_with_replacement(range(8),2):
        for a,b in combinations_with_replacement(range(8),2):
            distances = [min(abs(y-x) for y in range(l,h+1)) for x in range(a,b+1)]
            hit = False if min(distances)>0 else True if max(distances)==0 else None
            assert error((l,h),(a,b))==(hit,h-l,min(distances),max(distances))


if __name__ == "__main__":
    old = table(P/"11/0002/out/features.csv")
    new = table(Path(__file__).with_suffix(".csv"))
    keys = [r["键"] for r in old if r["键"].startswith(("k4.","k5."))]
    assert len(set(keys))==40 and keys==[r["键"] for r in new]
    assert all(len(r)==8 and all(r.values()) for r in new)
    check4()
    check5()
    boundary_checks()
    retest_c05()
    retest_statistics()
    print("C-05 资格150格、七个实启点及缺轨/撤证。Audit-1 单条重传、复抽，3125抽退化停发。")
    print("K4 23，K5 17。七窗采用 4/6、出现 3/5、差界 −1/10 至 5/12。R3、R4 净保底同为 1，首选映射不同。")
