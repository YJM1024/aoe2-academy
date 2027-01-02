"""009 r1 · 10B。合成样例演算及故障注入，不实现服务。参见 10B.md。"""
from collections import defaultdict
from copy import deepcopy
from decimal import Decimal, localcontext
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from random import Random
import csv
import hashlib
import json
import re

P = Path(__file__).resolve().parent
H = P.parents[2] / "outputs/design-pilot/kpx-01/10/0001/out"
V = json.loads((P / "10B-vectors.json").read_text(encoding="utf-8"))


def table(name):
    with (H / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def pair(q):
    return [q.numerator, q.denominator] if q is not None else None


def seats(values, weights, complete=False):
    if len(values) != len(weights) or any(type(w) != int or w <= 0 for w in weights):
        raise ValueError("weights")
    observed = [(v, w) for v, w in zip(values, weights) if v is not None]
    if not observed or (complete and len(observed) != len(weights)):
        return None
    return sum(v*w for v, w in observed) / F(sum(w for _, w in observed))


def occurrence(v, full=True):
    if 1 in v:
        return 1
    return 0 if full and v and all(t == 0 for t in v) else None


def ferry(change="base"):
    # 只演算已判矩阵。单局资格由 10A → 10D 独立取证。
    overrides = {"base": {}, "once": {"B":0}, "mixed":{"A":0,"B":None}, "partial":{"B":None}}
    cases = defaultdict(list)
    for r in table("opportunities.csv"):
        t = {"yes":1, "no":0, "unknown":None}[r["adopt"]]
        if r["match"] == "FG-02":
            t = overrides[change].get(r["opportunity"], t)
        cases[r["match"]].append(t)
    def count(values):
        return [values.count(1), len(values)-values.count(None)]
    rates = [F(x,n) if n else None for x,n in map(count, cases.values())]
    mean = seats(rates, [1]*len(rates))
    return dict(adoption=count(sum(cases.values(), [])),
                appearance=count(list(map(occurrence, cases.values()))), equal_match=pair(mean))


def quantile(values, p):
    vs = sorted(values)
    if not vs or not 0 <= p <= 1:
        return None
    k = (len(vs)-1)*F(p)
    i = int(k)
    return vs[i] + (k-i)*(vs[min(i+1, len(vs)-1)] - vs[i])


def bootstrap(groups, measure, seed=10021, reps=1000):
    units = [groups[k] for k in sorted(groups)]
    n, draws = len(units), []
    rng = Random(seed)
    def select():
        while True:
            i = rng.getrandbits((n-1).bit_length())
            if i < n:
                return units[i]
    for _ in range(reps if n else 0):
        value = measure([select() for _ in range(n)])
        if value is not None:
            draws.append(value)
    ci = [quantile(draws, F(a,40)) for a in [1,39]]
    return {"groups":n, "valid":len(draws), "invalid":reps-len(draws),
            "audit":[pair(v) for v in ci], "degenerate":ci[0] == ci[1]}


# 地形、参照、系列三题均不能由供料改写登记。
T = {"strata":["open","closed"], "arms":["X","Y"], "weights":[[1,2],[1,2]],
     "fixed":{"slot":"1","opportunity":"A","map":"river","build":"G1","role":"defender",
              "own_civ":"A","opp_civ":"B","opponent_band":"high","unit":"riders","stage":"castle"},
     "opponent_test":{"strong":[[0,2],[1,10]],"weak":[[8,10],[2,2]]}}
CELLS = [".".join(x) for x in product(T["strata"], T["arms"])]
# 两版水位沿用同一批已审局位。独立核对局号与登记格，不能从实收行推导应收范围。
CROSS_MEMBERS = {cell:tuple(f"C{i:03}" for i in range(lo,hi+1))
                 for cell,lo,hi in (("open.X",1,10),("open.Y",11,100),
                                    ("closed.X",101,190),("closed.Y",191,200))}
CROSS_CELL = {k:cell for cell,keys in CROSS_MEMBERS.items() for k in keys}


def grid(observations):
    # 每次调用从头按抽次累加，输入为已去重的成员或有重复抽次的成员。
    cells = {cell:[0,0,0] for cell in CELLS}  # 满足、可判、入组
    for name, endpoint in observations:
        cell = cells[name]
        cell[0] += int(endpoint == 1)
        cell[1] += int(endpoint is not None)
        cell[2] += 1
    return cells


def delta(a,b):
    return F(a[0],a[1])-F(b[0],b[1]) if a[1] and b[1] else None


def diffs(cells):
    by = {s:delta(cells[s+".X"], cells[s+".Y"]) for s in T["strata"]}
    combined = None if None in by.values() else sum(w*d for w,d in
                    zip([F(*w) for w in T["weights"]], by.values()))
    return by, combined


def cross(rows=None):
    if not registered(V.get("terrain"),T):
        raise ValueError("plan")
    records = {}
    for r in table("cross.csv") if rows is None else rows:
        if type(r) is not dict:
            raise ValueError("columns")
        k = r.get("match")
        if type(k) != str or k not in CROSS_CELL:
            raise ValueError("identity")
        if set(r) != set(T["fixed"]) | {"match","terrain","arm","on_time"}:
            raise ValueError("columns")
        if any(r[field] != want for field, want in T["fixed"].items()):
            raise ValueError("incompatible")
        if r["terrain"] not in T["strata"] or r["arm"] not in T["arms"] or r["on_time"] not in ("1","0",""):
            raise ValueError("field")
        cell = r["terrain"]+"."+r["arm"]
        if cell!=CROSS_CELL[k]:
            raise ValueError("membership")
        obs = cell, None if not r["on_time"] else int(r["on_time"])
        if records.setdefault(k,obs) != obs:
            raise ValueError("conflict")
    cells = grid(records.values())
    by, common = diffs(cells)
    totals = {arm:[sum(cells[s+"."+arm][i] for s in by) for i in range(3)] for arm in T["arms"]}
    raw = delta(totals["X"], totals["Y"])
    def weakest(num):
        # 空格另列。其余格的覆盖分母取登记局数，避免漏交局后覆盖率反升。
        ratios = {k:F(v[num],len(CROSS_MEMBERS[k]) if num==1 else v[1])
                  for k,v in cells.items() if v[num+1]}
        return [k for k,v in ratios.items() if v == min(ratios.values())]
    members = {c:[k for k in ids if k in records] for c,ids in CROSS_MEMBERS.items()}
    missing = {c:[k for k in ids if k not in records] for c,ids in CROSS_MEMBERS.items()}
    unknown = {c:[k for k in ids if records[k][1] is None] for c,ids in members.items()}
    gaps = []
    for c in CELLS:
        if missing[c]:
            gaps.append(c+(".missing" if members[c] else ".absent"))
        if unknown[c]:
            gaps.append(c+".endpoint")
    standardized = None if common is None else {
        a:pair(sum(F(*w)*F(*cells[s+"."+a][:2]) for w,s in zip(T["weights"],by))) for a in T["arms"]}
    result = dict(raw=pair(raw), standard=pair(common), by={s:pair(d) for s,d in by.items()},
                  cells=cells, totals=totals, rates=standardized, members=members, weakCoverage=weakest(1),
                  weakPerformance=weakest(0), absent=[k for k,v in cells.items() if not v[2]])
    if gaps:
        # 可判粗差仍只描述实收样本。独立标注缩域算术，撤受影响的原层差和原总体标准化。
        observed = {f:result[f] for f in ("by","standard","rates")}
        result.update(gaps=gaps,same_domain=False,missing=missing,unknown=unknown,
                      observed=observed,standard=None,rates=None,
                      by={s:pair(d) if all(not missing[s+"."+a] and not unknown[s+"."+a]
                                         for a in T["arms"]) else None for s,d in by.items()})
    return result


def z(value,mean,variance,direction=-1):
    if not variance:
        return None
    with localcontext() as ctx:
        ctx.prec = 34
        num = (value-mean)*direction
        return (Decimal(num.numerator)/Decimal(num.denominator) /
                (Decimal(variance.numerator)/Decimal(variance.denominator)).sqrt())


# 冻结的研究登记不从供料复制。教学反事实通过显式 rows、edges 传入，不可替换 b3 登记。
BENCH = {
    "target":"T", "closed_window_ms":[0,60000], "min_groups":8, "min_valid":950,
    "columns":["match","deviations","seat_elapsed_ms"],
    "dimensions":["build","rules","map","terrain","role","band","opponent_band","anchor","unit","method"],
    "expected":["G1","play-1","river","open","defender","high","high","castle","ms","clock-1"],
}
BENCH_LINKS = [["T","TA","series"],["TA","TB","material"],["TB","TC","series"]]
BENCH_MATCHES = {
    "T":{}, "TA":{}, "TB":{"build":"G2"}, "TC":{}, "A":{}, "B":{}, "C":{},
    "D":{"band":None}, "E":{"opponent_band":"mid"}, "F":{"rules":"other"},
    "G":{"role":"support"}, "H":{"terrain":"closed"}, "I":{}, "J":{"unit":"s"},
    "K":{"map":"forest"}, "L":{"anchor":None}, "M":{"method":"clock-2"},
}


def registered(value, expected):
    # JSON 只允许同类型的登记值，拒绝 True == 1 或 8.0 == 8。
    if type(value) is not type(expected):
        return False
    if type(value) is list:
        return len(value)==len(expected) and all(registered(x,y) for x,y in zip(value,expected))
    if type(value) is dict:
        return value.keys()==expected.keys() and all(registered(value[k],v) for k,v in expected.items())
    return value==expected


def reference(rows=None, edges=None, direction=-1, source=None):
    v = V["reference"] if source is None else source
    extras = {"rows","links","multi_seat","seat_weights","interval_test_ms"}
    if (type(direction) != int or direction not in (-1,1) or type(v) is not dict
            or set(v)-BENCH.keys()-extras or any(not registered(v.get(k),x) for k,x in BENCH.items())):
        raise ValueError("plan")
    start,end = BENCH["closed_window_ms"]
    target, data, drops, group = BENCH["target"], {}, {}, {}
    expected = dict(zip(BENCH["dimensions"], BENCH["expected"]))
    records = v.get("rows") if rows is None else rows
    links = v.get("links") if edges is None else edges
    if type(records) is not list or type(links) is not list:
        raise ValueError("plan")
    for row in records:
        if type(row) is not list or len(row)!=3:
            raise ValueError("invalid")
        k,changes,elapsed = row
        if (type(k) != str or not k.strip() or type(changes)!=dict or set(changes) - set(expected)
                or type(elapsed)!=list or not elapsed
                or any(x is not None and (type(x) != int or x < 0) for x in elapsed)):
            raise ValueError("invalid")
        if data.setdefault(k, (changes,elapsed)) != (changes,elapsed):
            raise ValueError("duplicate")
        group[k] = k
    if target not in data:
        raise ValueError("target")
    if rows is None and not registered({k:c for k,(c,t) in data.items()},BENCH_MATCHES):
        raise ValueError("members")
    # 在删去异构建桥接局之前先求传递闭包
    if any(type(edge) is not list or len(edge)!=3 or any(type(x) is not str for x in edge) for edge in links):
        raise ValueError("links")
    if edges is None and sorted(links)!=sorted(BENCH_LINKS):
        raise ValueError("links")
    for a,b,_ in links:
        if a not in group or b not in group:
            raise ValueError("links")
        x,y = sorted([group[a], group[b]])
        group = {k:(x if g == y else g) for k,g in group.items()}
    keep,seat_gaps,blocks = {},{},defaultdict(list)
    for k,(changes,elapsed) in data.items():
        why = [label for label,want in expected.items() if changes.get(label,want) != want]
        # 先核单位和依赖，再逐席裁窗。只屏蔽分析值，原始到场证据仍保留。
        if k != target and group[k] == group[target]:
            why.append("dependent")
        if why and k!=target:
            drops[k] = why
            continue
        filtered = [t if t is not None and start<=t<=end else None for t in elapsed]
        if None in filtered:
            seat_gaps[k] = [[i+1,"missing" if elapsed[i] is None else "outside_window"]
                            for i,x in enumerate(filtered) if x is None]
        value = seats(filtered, [1]*len(filtered))
        if k == target:
            if why:
                raise ValueError("target")
            original = value
            why.append("target")
        else:
            blocks[group[k]].append(filtered)
        if value is None:
            why.append("empty")
        if why:
            drops[k] = why
        else:
            keep[k] = value
    x = list(keep.values())
    n = len(x)
    mean = sum(x)/n if n else None
    variance = sum((t-mean)**2 for t in x)/(n-1) if n >= 2 else None
    relative = z(original,mean,variance,direction) if original is not None else None
    def median(draws):
        values = [seats(xs,[1]*len(xs)) for block in draws for xs in block]
        return quantile([x for x in values if x is not None], F(1,2))
    sampling = bootstrap(blocks,median)
    eligible = sum(map(len,blocks.values()))
    effective = len({group[k] for k in keep})
    barriers = [tag for tag,failed in (
        ("target_missing",original is None), ("coverage",not eligible or n*4 < eligible*3),
        ("groups",effective < BENCH["min_groups"]), ("variance",not variance),
        ("valid",sampling["valid"] < BENCH["min_valid"]),("degenerate",sampling["degenerate"])) if failed]
    enough = not barriers
    return dict(values=keep, excluded=drops, groups=effective, sampling=sampling, eligible=eligible,
                target=original, seat_gaps=seat_gaps, barriers=barriers,
                position=([sum(t<original for t in x), x.count(original), sum(t>original for t in x)]
                          if original is not None and n else None),
                mean=mean, variance=variance, quantiles=[quantile(x,F(i,4)) for i in (1,2,3)],
                audit_z=relative, score=str(relative) if enough else None)


def civ_history(s, game, rules, earlier, facts, games):
    """仅查本系列本局之前的正式选择，不按颜色、席位或姓名猜同一参赛者。"""
    mode = rules.get("repeat_scope")
    if mode not in ("player","party","none") or rules.get("no_repeat") is not (mode != "none"):
        return None,"rule_gap"
    if any(type(game.get(f)) != str or not game[f].strip() for f in ("party","player")):
        return None,"identity_gap"
    if mode == "none":
        return set(),None
    used = set()
    for prior in earlier:
        if prior not in games or games[prior]["gap"]:
            return None,"draft_gap"
        g = facts[prior]
        if mode=="party" and game["party"]!=g["party"]:
            continue
        if mode=="player" and g["player"]==game["player"]:
            used.add(g["civ"])
            continue
        # 当前人不是前一局的焦点选手时，也要查其是否曾以队友身份出场。
        t = s.get("teammate_picks",{}).get(prior)
        if (not isinstance(t,dict) or t.get("party")!=g["party"] or t.get("scan")!="full"
                or type(t.get("picks"))!=list):
            return None,"teammate_gap"
        players = {g["player"]:g["civ"]}
        for row in t["picks"]:
            if (type(row)!=list or len(row)!=2 or type(row[0])!=str or not row[0].strip()
                    or row[1] not in s["pools"]["civ"]):
                return None,"teammate_gap"
            if row[0]==g["player"] or players.setdefault(row[0],row[1])!=row[1]:
                return None,"teammate_conflict"
        # 锁到 scenarios.roster 的 E/R/1/blue 实际出场证明，不按题内 full 自证完整。
        if prior=="R1" and g["party"]=="blueR" and players!={"uR":"A","vR":"B"}:
            return None,"teammate_conflict"
        used.update(c for p,c in players.items() if mode=="party" or p==game["player"])
    return used,None


def direction_test(a,b,valid):
    """只比较可行金额。合法性不足保留实付及差额，不推断是否有替代。"""
    fields = ("other_amount","can_hold_or_raise","can_hold_or_cut","alternative","forced_direction")
    if not valid or a["legal_gap"] or b["legal_gap"]:
        return dict.fromkeys(fields)
    now, before, options = b["paid"],a["paid"],b["legal"]
    higher = max(options) >= before
    lower = min(options) <= before
    other = any(v != now for v in options)
    alternative = higher if now < before else lower if now > before else other
    forced = "cut" if not higher else "raise" if not lower else "none"
    return dict(zip(fields,[other,higher,lower,alternative,forced]))


# 本题量纲独立于可修改的观测表。两份记录碰巧同错也不能改变登记。
MEASURE = {"unit":"wood","anchor":"feudal","window_ms":120000,"method":"paid-1","purpose":"defense"}
SERIES_CONTEXT = {"build":"G1","rule":"play-1","opp_civ":"C","opp_role":"wing","band":"high",
                  "opp_band":"high","terrain":"flat","spawn":"equivalent-1",**MEASURE}
SERIES = {
    "event":"E","stage":"qualifier","control_required":{"map":"open","role":"wing","civ":"B"},
    "columns":["slot","party","player","seat","role","map","civ","anchor_ms","coverage_ms",
               "payments","prior_observation","seen_wall_s","choice_wall_s","legal_wood"],
    "columns_draft":["turn","actor","field","operation","value"],
    "pools":{"map":["forest","open"],"civ":["A","B"]},
}
SLOTS = {"R":[1,2,3],"Q":[1,2]}
READ = {"draft-1":["R1","R2"],"draft-2":["R1","R2","R3","Q1","Q2"]}
PARTICIPANTS = {"R":("blueR","uR"),"Q":("blueQ","uQ")}


def measure_errors(context):
    return [key for key,want in MEASURE.items()
            if type(context.get(key)) is not type(want) or context[key] != want]


def series_plan(s,plan):
    extras = {"schedule","plans","drafts","facts","common","context_changes",
              "observation_scan","wood_scan","teammate_picks"}
    if (type(s) is not dict or plan not in READ
            or set(s)-SERIES.keys()-extras
            or any(not registered(s.get(k),v) for k,v in SERIES.items())
            or any(type(s.get(k)) is not dict for k in ("plans","schedule","drafts"))
            or any(type(s.get(k,{})) is not dict for k in ("observation_scan","wood_scan","teammate_picks"))
            or type(s.get("facts")) is not list):
        raise ValueError("plan")
    rules = s["plans"].get(plan)
    if (type(rules) is not dict or not registered(rules.get("read"),READ[plan])
            or set(rules)-{"read","no_repeat","repeat_scope"}
            or (plan=="draft-1" and rules.get("repeat_scope")=="none")
            or (plan=="draft-2" and rules.get("repeat_scope") in ("player","party"))):
        raise ValueError("plan")
    for key,slots in s["schedule"].items():
        if (key not in SLOTS or type(slots) is not list
                or any(type(i) is not int or i not in SLOTS[key] for i in slots)
                or len(slots)!=len(set(slots))):
            raise ValueError("schedule")
    return rules


def scope_errors(key,game,context):
    # 实付依赖计量。局间解释还需已登记的构建、规则、参赛方和焦点身份。
    errors = [field for field in ("build","rule") if context.get(field)!=SERIES_CONTEXT[field]]
    errors.extend(field for field,value in zip(("party","player"),PARTICIPANTS[key])
                  if game[field]!=value)
    if game["seat"] not in ("left","right"):
        errors.append("seat")
    return errors


def sequence(plan, source=None):
    s = source if source is not None else V["series"]
    rules = series_plan(s,plan)
    facts, gaps, games, pairs = {}, [], {}, {}
    for line in s["facts"]:
        if type(line) is not list or len(line) != len(SERIES["columns"]):
            raise ValueError("columns")
        r = dict(zip(SERIES["columns"], line))
        if r["slot"] not in READ["draft-2"]:
            raise ValueError("slot")
        if r["slot"] not in rules["read"]:
            continue
        if not registered(facts.setdefault(r["slot"],r),r):
            raise ValueError("duplicate")
    schedule = {key+str(i) for key,slots in s["schedule"].items() for i in slots}
    gaps.extend(k for k in rules["read"] if k not in schedule)
    for key,slots in s["schedule"].items():
        for i in sorted(slots):
            k = key+str(i)
            if k not in rules["read"]:
                continue
            if k not in facts:
                gaps.append(k)
                continue
            game = facts[k]
            draft = s["drafts"].get(k)
            pools = {f:set(v) for f,v in s["pools"].items()}
            picks = {}
            used,problem = civ_history(s,game,rules,[key+str(j) for j in range(1,i)],facts,games)
            if used is not None:
                pools["civ"] -= used
            before = sorted(pools["civ"]) if used is not None else None
            if not problem and not pools["civ"]:
                problem = "empty_civ_pool"
            if not problem and not draft:
                problem = "draft_gap"
            if not problem and type(draft) is not list:
                problem = "draft_conflict"
            if not problem:
                expected = ([("map","ban")] if k in ("R2","Q1") else [])+[("map","pick"),("civ","pick")]
                observed = {}
                for row in draft:
                    if type(row) is not list or len(row)!=5 or any(type(v) is not str for v in row[1:]):
                        problem = "draft_conflict"
                        break
                    turn,actor,field,op,val = row
                    if type(turn)==int and turn in observed:
                        if observed[turn]==row:
                            continue
                        problem = "draft_conflict"
                        break
                    step = len(observed)+1
                    if type(turn) != int or turn != step or step>len(expected) or (field,op)!=expected[step-1]:
                        problem = "draft_order"
                    elif actor != (game["party"] if op == "pick" else "red"+key) or val not in pools[field] or field in picks:
                        problem = "draft_conflict"
                    if problem:
                        break
                    observed[turn] = row
                    if op == "pick":
                        picks[field] = sorted(pools[field])
                        if game[field] != val:
                            problem = "missing_actual" if game[field] is None else "draft_conflict"
                            break
                    pools[field].remove(val)
                if not problem and set(picks) != {"map","civ"}:
                    problem = "draft_gap"
            if problem:
                picks = {}
            base = s.get("common")
            overrides = s.get("context_changes",{})
            change = overrides.get(k,{}) if type(overrides) is dict else None
            context = ({**base,**change} if type(base) is dict and type(change) is dict else {})
            if set(context)-SERIES_CONTEXT.keys():
                raise ValueError("context")
            errors = measure_errors(context)
            anchor = game["anchor_ms"]
            if ((anchor is not None and (type(anchor) != int or anchor < 0))
                    or type(game["payments"]) is not list
                    or any(type(row) is not list or len(row)!=2 for row in game["payments"])
                    or any(type(v) != int or type(t) != int or min(t,v)<0 for t,v in game["payments"])):
                raise ValueError("unit")
            full = (not errors and anchor is not None and type(game["coverage_ms"]) is int
                    and game["coverage_ms"] == MEASURE["window_ms"])
            paid = ([(t-anchor,v) for t,v in game["payments"] if 0 <= t-anchor < MEASURE["window_ms"]]
                    if full else [])
            total = sum(v for t,v in paid) if full else None
            choices = game.get("legal_wood")
            legal_gap = None
            if errors:
                legal_gap = "measure"
            elif s.get("wood_scan",{}).get(k)!="full" or type(choices)!=list or not choices:
                legal_gap = "incomplete"
            elif any(type(v)!=int or v<0 for v in choices):
                legal_gap = "invalid"
            elif total is not None and total not in choices:
                legal_gap = "payment_conflict"
            games[k] = dict(pools=picks, gap=problem, map=game["map"], civ=game["civ"],
                            repeat_scope=rules.get("repeat_scope"),civ_before=before,
                            context=context,role=game["role"],legal=sorted(set(choices)) if not legal_gap else None,
                            legal_gap=legal_gap,
                            player=game["player"], seat=game["seat"],
                            start=min((t for t,v in paid),default=None) if full else None,
                            paid=total)
            issues = scope_errors(key,game,context)
            if issues:
                games[k]["scope_gap"] = issues
            prior = key+str(i-1)
            if prior not in games:
                continue
            a,b = games[prior],games[k]
            g = facts[prior]
            who = ["party","player","role"]
            same = all(type(g[f]) is str and g[f].strip() and game[f] == g[f] for f in who)
            valid = (same and not a.get("scope_gap") and not b.get("scope_gap")
                     and a["paid"] is not None and b["paid"] is not None)
            seen = g["seen_wall_s"]
            exposure = None
            if (type(seen) == int and type(game["choice_wall_s"]) == int and type(g["choice_wall_s"]) == int
                    and g["choice_wall_s"] < seen < game["choice_wall_s"]):
                if g["prior_observation"] in ("pressure","slow"):
                    exposure = True
                elif g["prior_observation"] == "no_slow" and s.get("observation_scan",{}).get(prior) == "full":
                    exposure = False
            scope = bool(valid and not a["gap"] and not b["gap"] and a["map"]==b["map"]
                         and not a["legal_gap"] and not b["legal_gap"] and registered(a["context"],b["context"])
                         and set(context)==set(SERIES_CONTEXT)
                         and all(type(context[f]) is str and context[f].strip()
                                 for f in SERIES_CONTEXT if f not in MEASURE))
            pairs[prior+"-"+k] = dict(wood=b["paid"]-a["paid"] if valid else None,
                first_ms=b["start"]-a["start"] if valid and None not in (a["start"],b["start"]) else None,
                exposed=exposure, observation=g["prior_observation"], comparable=scope,
                forced_civ=(len(picks["civ"])==1 if picks else None), **direction_test(a,b,valid))
    return dict(games=games,pairs=pairs,gaps=gaps)


def interpretation(result):
    a,b = [result["pairs"].get(k) for k in ["R2-R3","Q1-Q2"]]
    if not a or not a["comparable"] or not a["alternative"] or not a["exposed"] or a["observation"] != "slow":
        return "no_link"
    if (not b or not b["comparable"] or not b["alternative"] or b["observation"] != "no_slow"
            or b["exposed"] is not False):
        return "need_control"
    # 两次配对必须在各自时点跨系列复核，不能只看各系列内部的两份付账单。
    for left,right in [("R2","Q1"),("R3","Q2")]:
        x,y = [result["games"][k] for k in (left,right)]
        if (x.get("scope_gap") or y.get("scope_gap")
                or not registered(x["context"],SERIES_CONTEXT) or not registered(y["context"],SERIES_CONTEXT)
                or x["legal"] != y["legal"] or x["pools"] != y["pools"]
                or (x["player"],y["player"])!=(PARTICIPANTS["R"][1],PARTICIPANTS["Q"][1])
                or (left=="R2" and (x["paid"],x["start"]) != (y["paid"],y["start"]))
                or any(x[k] != v or y[k] != v for k,v in SERIES["control_required"].items())):
            return "need_control"
    if a["wood"]>=0:
        return "no_drop"
    return "also_without" if b["wood"] < 0 else "candidate_only"


def explanation_input(result):
    # 本题仅说明一个已经可比的反向样本，前置投影和模型调用的授权另验。
    if interpretation(result) != "also_without":
        return None
    rows = []
    for before,after in [("R2","R3"),("Q1","Q2")]:
        p = result["pairs"][before+"-"+after]
        for k in (before,after):
            game = result["games"][k]
            rows.append([f"b.{len(rows)+1}",game["role"],game["context"]["window_ms"],
                         game["legal"],game["paid"],p["observation"] if k==before else None,
                         True if k==before else None,p["wood"] if k==after else None])
    return {"matched_map_and_civs":True,"rows":rows}


def compatible_body(body):
    return (type(body) is dict and all(type(v) is str and v.strip() for v in body.values())
            and ((body.get("view") == "summary" and set(body) == {"plan","view"})
                 or (body.get("view") == "member" and set(body) == {"plan","view","id"})))


def series_flags(seq):
    reasons = list(seq["gaps"])
    for k,g in seq["games"].items():
        if g["gap"]:
            reasons.append(k+"."+g["gap"])
        reasons.extend(k+".scope."+field for field in g.get("scope_gap",()))
        errors = measure_errors(g["context"])
        reasons.extend(k+".measure."+field for field in errors)
        if g["legal_gap"] and not errors:
            reasons.append(k+".legal."+g["legal_gap"])
        if g["paid"] is None and not errors:
            reasons.append(k+".window")
        if not g["role"]:
            reasons.append(k+".role")
    for k,p in seq["pairs"].items():
        if p["exposed"] is None:
            reasons.append(k+".exposure")
        if not p["comparable"]:
            reasons.append(k+".incomparable")
    return reasons


# 模块内缺省服务一次受理、跨调用查账。seen={} 只用于显式隔离的合成服务实例。
_accepted = {}
_namespace = ("demo","researcher","study","compare")
_registered = {
    ("R-CROSS","Cross-1"): (1,("terrain-1",)),
    ("R-CROSS","Cross-2"): (2,("terrain-1",)),
    ("R-BENCH","Bench-1"): (1,("reference-1",)),
    ("R-SERIES","Series-1"): (1,("draft-1","draft-2")),
}
_access = {1: frozenset(_registered),
           2: frozenset({("R-CROSS","Cross-1"),("R-CROSS","Cross-2")})}


def authorized_target(req, epoch):
    target = (req.get("study"),req.get("snapshot"))
    if any(type(v) is not str for v in target) or target not in _access[epoch]:
        return False
    # 客户端不能授予或更换授权域。即使与服务端相同，多余字段也仍受封闭报文校验。
    for fields in (req,req.get("body")):
        if type(fields) is not dict:
            continue
        for k,v in (("tenant","demo"),("subject","researcher"),("purpose","study"),("use","study"),("epoch",epoch)):
            if k in fields and (type(fields[k]) is not type(v) or fields[k]!=v):
                return False
    return True


def valid_envelope(req):
    return (set(req)=={"key","study","rev","snapshot","op","wire","body"}
            and compatible_body(req["body"])
            and all(type(v) is str and v.strip() for k,v in req.items() if k!="body")
            and req["op"]=="compare" and req["wire"]=="study/1")


def fingerprint(x):
    encoded = json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False)
    return hashlib.sha256(encoded.encode("ascii")).hexdigest()


def receipt_authorized(entry,key,epoch):
    # 先验键归属和当前凭据。摘要只用于比对，绝不能替代原范围及其授权记录。
    if type(entry) is not tuple or len(entry)!=5:
        return False
    old,issued,proof,binding,owner = entry
    if type(issued) is not int or issued!=epoch or owner!=_namespace+(key,):
        return False
    if type(old) is not tuple or len(old)!=6 or any(type(v) is not str or not v for v in old):
        return False
    study,snapshot,rev,plan,manifest,request_digest = old
    if (study,snapshot) not in _access[epoch]:
        return False
    admitted,plans = _registered[(study,snapshot)]
    return (epoch==admitted and plan in plans and rev=="V1" and manifest in ("compare-1","compare-2")
            and all(type(v) is str and re.fullmatch("[0-9a-f]{64}",v) for v in (proof,binding,request_digest)))


def answer(q=None, rights=True, live=True, seen=None, epoch=1, source=None, *,
           tenant="demo", subject="researcher", purpose="study"):
    # 服务端参数是题内授权凭据，调用方只能提交 q。未模拟跨事务或真实鉴权。
    req = q if type(q) is dict else {}
    key = req.get("key")
    if type(key) is not str or not key.strip():
        key = None
    def response(status,code,data=None):
        return dict(wire="study/1", key=key, status=status, code=code,
                    snapshot=req["snapshot"] if status == 200 else None, data=data)
    seen = _accepted if seen is None else seen
    if (rights is not True or type(epoch) is not int or epoch not in _access or type(seen) is not dict
            or (tenant,subject,purpose)!=_namespace[:3]
            or not authorized_target(req,epoch)):
        return response(403,"DENIED")
    if key is not None and key in seen and not receipt_authorized(seen[key],key,epoch):
        return response(403,"DENIED")
    if type(live) is not bool:
        return response(403,"DENIED")
    if live is not True:
        return response(410,"RETIRED")
    if not valid_envelope(req):
        return response(422,"INVALID")
    if key in seen:
        old,_,_,_,_ = seen[key]
        if old[4]!="compare-2":
            return response(410,"RETIRED")
        if old[5]!=fingerprint(req):
            return response(409,"CONFLICT")
    b = req["body"]
    # 两版跨地形教学范围都能核权，只有当前一版可取。登记独立于请求样例。
    current,plans = _registered[(req["study"],req["snapshot"])]
    if epoch!=current or req["rev"]!="V1" or b["plan"] not in plans:
        return response(409,"CONFLICT")
    plan = b["plan"]
    if source is None:
        source = (table("cross.csv") if plan=="terrain-1" else
                  V.get("reference") if plan=="reference-1" else V.get("series"))
    # 先核整件授权和来源修订，再按计划选取证据。缺件与无权须分判。
    try:
        binding = fingerprint([V.get("terrain"),source] if plan=="terrain-1" else source)
    except (TypeError,ValueError):
        return response(409,"CONFLICT")
    if key in seen and seen[key][3]!=binding:
        return response(410,"RETIRED")
    if type(source) is not (list if plan=="terrain-1" else dict):
        return response(409,"CONFLICT")
    data = dict(plan=plan, use="describe", gaps=[], epoch=epoch, study=req["study"], rev=req["rev"],
                manifest="compare-2", branch="observed", build="G1")
    if plan == "terrain-1":
        rows = source
        try:
            projection = cross(rows)
        except ValueError:
            return response(409,"CONFLICT")
        records = {r["match"]:r for r in rows}
        if b["view"] == "summary":
            data.update(projection)
            data["weights"] = T["weights"]
            data["groups"] = len(records)
            data["limits"] = ["synthetic","self_selection","no_recommendation"]
            data["counter"] = sorted(k for k,r in records.items() if r["arm"]=="X" and r["on_time"]=="0")
        else:
            data["rows"] = [records[b["id"]]] if b["id"] in records else []
            if not data["rows"] and b["id"] in CROSS_CELL:
                data["gaps"] = ["missing"]
            elif data["rows"] and data["rows"][0]["on_time"] == "":
                data["gaps"] = ["endpoint"]
    elif b["view"] == "member":
        return response(422,"INVALID")
    elif plan == "reference-1":
        try:
            r = reference(source=source)
        except ValueError:
            return response(409,"CONFLICT")
        issues = r["barriers"]+(["seat_gaps"] if r["seat_gaps"] else [])
        data.update(values={k:pair(v) for k,v in r["values"].items()}, dropped=r["excluded"],
                    position=r["position"], quartiles=list(map(pair,r["quantiles"])),
                    groups=r["groups"], all_groups=r["sampling"]["groups"], eligible=r["eligible"],
                    score=r["score"], gaps=issues, target_ms=pair(r["target"]),seat_gaps=r["seat_gaps"],
                    interval=r["sampling"]["audit"] if not r["barriers"] else None, valid=r["sampling"]["valid"])
    else:
        try:
            seq = sequence(plan,source)
        except ValueError:
            return response(409,"CONFLICT")
        data["series"] = seq
        data["gaps"] = series_flags(seq)
        if plan == "draft-2":
            data["interpretation"] = interpretation(seq)
            if data["interpretation"] in ("no_link","need_control"):
                data["gaps"].append(data["interpretation"])
        else:
            data["gaps"].append("no_control")
    out = response(200,"PARTIAL" if data["gaps"] else "OK",data)
    # 纯读重算。即使原料摘要相同，也不从账中拼装投影，须比对实际输出。
    target = (req["study"],req["snapshot"],req["rev"],plan,data["manifest"],fingerprint(req))
    entry = (target,epoch,fingerprint(out),binding,_namespace+(key,))
    if key in seen and seen[key]!=entry:
        return response(410,"RETIRED")
    seen[key] = entry
    return deepcopy(out)


def rejects(fn, reason):
    try:
        fn()
    except ValueError as exc:
        assert str(exc) == reason
    else:
        raise AssertionError(reason)


def verify_matrix(h):
    rows = table("cross.csv")
    b = cross(rows)
    assert len(rows) == len(set(r["match"] for r in rows)) == 200
    assert b["cells"] == {s+"."+a:[x,n,n] for s,v in h["rates"].items() for a,(x,n) in v.items()}
    assert b["raw"] == [-11,50] and b["standard"] == [1,10]
    assert b["rates"] == {"X":[3,5],"Y":[1,2]} and b["weakCoverage"] == CELLS
    assert b["weakPerformance"] == ["closed.Y"] and b["by"] == {"open":[1,10],"closed":[1,10]}
    assert b == cross(rows[::-1]+rows[:2])
    for field,x,why in [("match","","identity"),("slot","2","incompatible"),("build","G2","incompatible"),
                        ("on_time","2","field"),("on_time","0","conflict")]:
        rejects(lambda:cross(rows+[dict(rows[0],**{field:x})]),why)
    absent = rows[:-10]
    assert cross(absent)["absent"] == ["closed.Y"] and cross(absent)["raw"] == [-13,50]
    assert cross(absent)["standard"] is None and cross([])["raw"] is None
    unobserved = absent+[dict(r,on_time="") for r in rows[-10:]]
    m = cross(unobserved)
    assert m["standard"] is None and not m["absent"] and m["weakCoverage"] == ["closed.Y"]
    # 原先查遍而无匹配的层得到新成员，从冻结的有权清单按键替换。
    local = {r["match"]:r for r in absent}
    for r in rows[-10:]+rows[-10:]:
        local[r["match"]] = r
    assert cross(list(local.values())) == b
    altered = deepcopy(rows)
    altered[0]["on_time"],altered[136]["on_time"] = "0","1"
    x = cross(altered)
    assert x["raw"] == b["raw"] and x["standard"] == [1,18] and x["by"]["open"] == [0,1]
    s,w = T["opponent_test"].values()
    assert delta(*s) == F(-1,10) and delta(*w) == F(-1,5)
    assert (delta(*s)+delta(*w))/2 == -F(3,20)
    assert delta(*[[a+c,b+d] for (a,b),(c,d) in zip(s,w)]) == F(5,12)
    sx,sy,wx,wy = (F(*x) for x in (*s,*w))
    assert ((sx-wy)*100+(wx-sy)*20)/120 == -F(43,60)
    units = {r["match"]:(r["terrain"]+"."+r["arm"],int(r["on_time"])) for r in rows}
    audit = bootstrap(units, lambda draw:diffs(grid(draw))[1])
    assert audit["valid"] == 1000 and audit["audit"] == [[-21124039,185404800],[1434401,4848800]]
    print("B1 cross",b["raw"],b["standard"],"missing / changed / restored",None,x["standard"],b["standard"])
    print("B2 independent draws, diagnostics only",audit)


def verify_reference(h):
    expected = {"base":([4,6],[3,5],[3,5]),"once":([3,6],[3,5],[1,2]),
                "mixed":([2,5],[2,4],[2,5]),"partial":([3,5],[3,5],[3,5])}
    for name,answer_values in expected.items():
        assert tuple(ferry(name).values()) == answer_values
    assert occurrence([0],False) is None and occurrence([1],False)==1
    for n in range(1,5):
        for values in product([1,0,None],repeat=n):
            possible = {int(any(d)) for d in product(*[[x] if x is not None else [0,1] for x in values])}
            assert occurrence(values) == (possible.pop() if len(possible)==1 else None)
    v = V["reference"]
    vals = [F(*x) if x else None for x in v["multi_seat"]]
    assert seats(vals,v["seat_weights"]) == F(1,3)
    assert seats(vals,v["seat_weights"],True) is None
    a = reference()
    assert list(a["values"].values()) == [x*1000 for x in h["reference"]]
    assert a["position"] == [1,0,2] and a["quantiles"] == [15000,20000,25000]
    assert a["groups"] == 3 and a["score"] is None and a["audit_z"] == F(1,2)
    assert a["sampling"]["groups"] == a["eligible"] == 4
    assert reference(direction=1)["audit_z"] == -F(1,2)
    assert a["excluded"]["TC"] == ["dependent"]
    assert a["excluded"]["D"] == ["band"]
    assert "TC" in reference(edges=v["links"][:-1])["values"]
    rejects(lambda:reference(v["rows"][2:]),"target")
    rejects(lambda:reference(v["rows"]+[["T",{},[999]]]),"duplicate")
    def sample(x):
        return reference([["T",{},[15000]]] + [[f"U{i:02}",{},[y]] for i,y in enumerate(x,1)],[])
    skew = sample([x*1000 for x in h["reference_skewed"]])
    assert skew["mean"] == 30000 and skew["quantiles"][1] == 20000
    assert skew["variance"] == 700000000 and F(566,1000) < skew["audit_z"] < F(568,1000)
    for x in [[],[10000],[10000]*3,[10000]*12]:
        r = sample(x)
        assert r["score"] is None and r["audit_z"] is None
    positive = sample(v["interval_test_ms"])
    assert positive["sampling"]["audit"] == [[13500,1],[19500,1]] and positive["score"].startswith("0.416025")
    edge = sample(v["interval_test_ms"]+[None]*4)
    assert edge["score"] == positive["score"] and edge["groups"]==12
    assert edge["sampling"]["groups"] == edge["eligible"] == 16
    assert edge["sampling"]["audit"] == [[26975,2],[20000,1]]
    assert sample(v["interval_test_ms"][:7]+[None])["score"] is None
    assert sample(v["interval_test_ms"]+[None]*5)["score"] is None
    units = [((1,1),(0,1)), ((0,1),(1,1))]
    def estimate(draw):
        return delta(*[[sum(t[i][0] for t in draw),len(draw)] for i in [0,1]])
    assert [estimate(d) for d in product(units,repeat=2)] == [1,0,0,-1]
    partial = bootstrap({"A":"X","B":"Y"},lambda d:F(0) if len(set(d))==2 else None)
    assert partial["valid"]==495 and partial["invalid"]==505 and partial["degenerate"]
    print("B3 opportunities / occurrence / equal matches",expected)
    print("B4 target",a["position"],"score",a["score"],"synthetic interval",positive["sampling"],partial)


def verify_series(h):
    s = V["series"]
    def change(index, field, value):
        changed = deepcopy(s)
        changed["facts"][index][s["columns"].index(field)] = value
        return sequence("draft-2",changed)
    a,b = sequence("draft-1"),sequence("draft-2")
    assert a["games"]["R2"]["pools"] == {"map":["open"],"civ":["B"]}
    assert a["pairs"]["R1-R2"]["forced_civ"] and not b["pairs"]["R1-R2"]["forced_civ"]
    assert b["games"]["R2"]["player"] != b["games"]["Q2"]["player"]
    for e,k,party,i,p,civ,band,seat in h["roster"]:
        if p=="U":
            g = b["games"][k+str(i)]
            assert (e,party,civ,band,seat)==("E","blue",g["civ"],"high",g["seat"])
    assert [b["games"][k]["paid"] for k in ["R1","R2","R3"]] == [60,140,100]
    assert [t["wood"] for t in b["pairs"].values()] == [80,-40,-40]
    assert [t["first_ms"] for t in b["pairs"].values()] == [-8000,20000,20000]
    assert interpretation(b) == "also_without"
    expected = {"matched_map_and_civs":True,"rows":[
        ["b.1","wing",120000,[60,100,140],140,"slow",True,None],
        ["b.2","wing",120000,[100,140],100,None,None,-40],
        ["b.3","wing",120000,[60,100,140],140,"no_slow",True,None],
        ["b.4","wing",120000,[100,140],100,None,None,-40]]}
    assert explanation_input(b) == expected
    assert explanation_input(a) is None and explanation_input(change(1,"seen_wall_s",None)) is None
    assert explanation_input(change(1,"seen_wall_s",1721)) == expected
    assert explanation_input(change(1,"seat","left")) == expected
    missing = deepcopy(s)
    missing["facts"].pop(1)
    missing["facts"].append(missing["facts"][0])
    gap = sequence("draft-2",missing)
    assert set(gap["pairs"]) == {"Q1-Q2"} and gap["gaps"] == ["R2"]
    missing["facts"].append(s["facts"][1])
    assert sequence("draft-2",missing) == b
    for field,x in [("anchor_ms",None),("coverage_ms",119999),("player",None),("role","rear")]:
        z = change(1,field,x)
        assert z["pairs"]["R1-R2"]["wood"] is None and z["pairs"]["R2-R3"]["wood"] is None
    assert change(1,"map",None)["games"]["R2"]["gap"] == "missing_actual"
    assert interpretation(change(1,"seen_wall_s",2000)) == "no_link"
    assert interpretation(change(1,"seen_wall_s",None)) == "no_link"
    assert interpretation(change(2,"legal_wood",[100])) == "no_link"
    assert interpretation(change(3,"seen_wall_s",None)) == "need_control"
    assert interpretation(change(3,"payments",[[583000,140]])) == "need_control"
    changed = deepcopy(s)
    changed["observation_scan"]["Q1"] = "gap"
    assert interpretation(sequence("draft-2",changed)) == "need_control"
    assert interpretation(change(4,"payments",[[642000,140]])) == "candidate_only"
    for field,value in [("role","middle"),("map","forest"),("civ","A"),("opp_civ","Z")]:
        changed = deepcopy(s)
        for i,k in [(3,"Q1"),(4,"Q2")]:
            if field in s["columns"]:
                changed["facts"][i][s["columns"].index(field)] = value
            else:
                changed["context_changes"][k] = {field:value}
            for row in changed["drafts"][k]:
                if row[2]==field:
                    row[4] = "open" if row[3]=="ban" else value
        test = sequence("draft-2",changed)
        assert test["pairs"]["Q1-Q2"]["wood"]==-40 and test["pairs"]["Q1-Q2"]["comparable"]
        assert interpretation(test) == "need_control"
    for index,j,x,expected in [(1,4,"forest","draft_conflict"),(2,4,"A","draft_conflict"),(0,0,3,"draft_order")]:
        changed = deepcopy(s)
        changed["drafts"]["R2"][index][j] = x
        assert sequence("draft-1",changed)["games"]["R2"]["gap"] == expected
    print("B5 schedule",gap["gaps"],"restored",list(b["pairs"]),"control",interpretation(b))


def verify_revision(h):
    b1,b2,b3,b4,b5 = V["requests"]
    def read(q,s):
        r = answer(q,source=s,seen={})
        assert r["status"]==200 and (r["code"]=="PARTIAL")==bool(r["data"]["gaps"])
        return r["data"]
    def games():
        return deepcopy(V["series"])
    def update(s,k,field,value):
        row, = [r for r in s["facts"] if r[0]==k]
        row[s["columns"].index(field)] = value

    # 本人的有效选择与全队已用项分开。转席、换人、缺件、同名他队都不套前人的禁重。
    assert [(r[4],r[5]) for r in h["roster"] if r[:4]==["E","R","blue",1]] == [("U","A"),("V","B")]
    s = games()
    update(s,"R2","player","new_player")
    assert read(b4,s)["series"]["games"]["R2"]["civ_before"]==["A","B"]
    update(s,"R2","player","vR")
    g = read(b4,s)["series"]["games"]["R2"]
    assert g["civ_before"]==["A"] and g["gap"]=="draft_conflict"
    s = games()
    del s["plans"]["draft-1"]["repeat_scope"]
    assert "R1.rule_gap" in read(b4,s)["gaps"]
    team = games()
    team["plans"]["draft-1"]["repeat_scope"]="party"
    r = read(b4,team)
    assert r["series"]["games"]["R2"]["civ_before"]==[] and "R2.empty_civ_pool" in r["gaps"]
    assert r["series"]["pairs"]["R1-R2"]["forced_civ"] is None
    for picks,why in [(None,"teammate_gap"),([],"teammate_conflict"),
                      ([["vX","B"]],"teammate_conflict"),([["vR","A"]],"teammate_conflict")]:
        s = deepcopy(team)
        if picks is None:
            s["teammate_picks"].clear()
        else:
            s["teammate_picks"]["R1"]["picks"]=picks
        assert "R2."+why in read(b4,s)["gaps"]
    s = deepcopy(team)
    update(s,"R2","party","different")
    for row in s["drafts"]["R2"][1:]:
        row[1]="different"
    assert read(b4,s)["series"]["games"]["R2"]["civ_before"]==["A","B"]

    for choices,expected in [([100,120],"no_link"),([100,139],"no_link"),
                             ([100,140],"also_without"),([100,141],"also_without")]:
        s = games()
        for k in ("R3","Q2"):
            update(s,k,"legal_wood",choices)
        r = read(b5,s)
        assert r["interpretation"]==expected
        for name in ["R2-R3","Q1-Q2"]:
            p=r["series"]["pairs"][name]
            assert p["wood"]==-40 and p["other_amount"]
            assert p["alternative"]==p["can_hold_or_raise"]==(choices[1]>=140)
            assert p["forced_direction"]==("cut" if choices[1]<140 else "none")
        assert bool(explanation_input(r["series"]))==(expected=="also_without")
    s = games()
    update(s,"Q2","legal_wood",[100,120])
    assert read(b5,s)["interpretation"]=="need_control"
    for lo in (59,60,61):
        s = games()
        update(s,"R2","legal_wood",[lo,140])
        p=read(b4,s)["series"]["pairs"]["R1-R2"]
        assert p["other_amount"] and p["alternative"]==p["can_hold_or_cut"]==(lo<=60)
        assert p["forced_direction"]==("raise" if lo>60 else "none")
    for opt,why in [([100,True],"invalid"),([100,140.0],"invalid"),([100,-5],"invalid"),
                    (None,"incomplete"),([],"incomplete"),([120,140],"payment_conflict")]:
        s = games()
        update(s,"R3","legal_wood",opt)
        r = read(b5,s)
        p = r["series"]["pairs"]["R2-R3"]
        assert p["wood"]==-40 and p["alternative"] is None and "R3.legal."+why in r["gaps"]
        assert explanation_input(r["series"]) is None
    for field in ("facts","schedule","drafts","wood_scan","anchor_ms","coverage_ms"):
        s = games()
        if field=="facts":
            s[field].pop(1)
        elif field=="schedule":
            s[field]["R"].remove(2)
        elif field in ("wood_scan","drafts"):
            del s[field]["R2"]
        else:
            update(s,"R2",field,None)
        r = read(b5,s)
        assert r["gaps"] and any(v.startswith("R2") for v in r["gaps"])
        assert explanation_input(r["series"]) is None
    assert read(b5,games())["gaps"]==[]
    s = games()
    s["drafts"]["R2"].append(s["drafts"]["R2"][0])
    assert read(b5,s)==read(b5,games())
    s["drafts"]["R2"][-1]=[1,"redR","map","ban","open"]
    assert "R2.draft_conflict" in read(b5,s)["gaps"]
    cache = {}
    assert answer(b5,seen=cache)["code"]=="OK"
    s = games()
    s["facts"].pop(1)
    assert answer(b5,source=s,seen=cache)["status"]==410
    assert answer(dict(b5,key="withdraw"),source=s,seen=cache)["code"]=="PARTIAL"
    s["facts"].append([*s["facts"][0][:-1],[60,100,140]])
    assert answer(b5,source=s,seen={})["status"]==409

    def benchmark(c, target=None, empty=False):
        v=deepcopy(V["reference"])
        for row in v["rows"]:
            if row[0]=="C":
                row[2]=c
            if row[0]=="T" and target is not None:
                row[2]=target
            if empty and row[0] in ("A","B","C"):
                row[2]=[None]
        return read(b3,v)
    r = benchmark([60001])
    assert "C" not in r["values"] and r["seat_gaps"]["C"]==[[1,"outside_window"]]
    assert r["groups"]==2 and r["all_groups"]==4
    r = benchmark([0,60000,60001,None])
    assert r["values"]["C"]==[30000,1] and r["seat_gaps"]["C"]==[[3,"outside_window"],[4,"missing"]]
    r = benchmark([30000,30001],[15000,15001])
    assert r["quartiles"][-1]==[100001,4] and r["values"]["C"]==[60001,2] and r["target_ms"]==[30001,2]
    r = benchmark([30000],[60001])
    assert r["position"] is r["score"] is r["target_ms"] is None and "target_missing" in r["gaps"]
    r = benchmark([None],empty=True)
    assert r["valid"]==r["groups"]==0 and r["quartiles"]==[None]*3 and r["position"] is None

    raw = table("cross.csv")
    assert read(b1,raw+[raw[8]])==read(b1,raw) and len(read(b2,raw+[raw[8]])["rows"])==1
    assert read(b1,raw[:-10])["gaps"]==["closed.Y.absent"]
    changed = deepcopy(raw)
    changed[8]["on_time"]=""
    assert read(b1,changed)["gaps"]==["open.X.endpoint"] and read(b2,changed)["gaps"]==["endpoint"]
    changed = deepcopy(raw)
    changed[0]["on_time"]=changed[1]["on_time"]="0"
    d = cross(changed)["by"]
    assert [F(*d["open"])*w+F(*d["closed"])*(1-w) for w in [F(4,5),F(1,5)]]==[-F(3,50),F(3,50)]
    print("B7 player vs party, forced direction, exact closed window, propagated gaps, restored")


def verify_measures():
    """按明示登记拒绝本题错误量纲，哪怕两局或整个批次同改。"""
    q = V["requests"][4]
    src = V["series"]
    base = answer(q)["data"]["series"]
    all_slots = tuple(base["games"])
    tests = [("unit","food"),("unit",None),("unit",""),("unit","unknown"),("unit",True),
             ("anchor","castle"),("anchor",None),("method","gross"),("purpose","attack"),
             ("window_ms",119999),("window_ms",120001),("window_ms",120000.0),
             ("window_ms",True),("window_ms",None)]
    def isolated(data,slots,field):
        out = answer(q,source=data,seen={})
        assert out["code"]=="PARTIAL"
        d = out["data"]
        r = d["series"]
        for k,g in r["games"].items():
            if k in slots:
                assert g["paid"] is g["start"] is g["legal"] is None
                assert g["legal_gap"]=="measure" and k+".measure."+field in d["gaps"]
                assert g["pools"]==base["games"][k]["pools"]
            else:
                assert g==base["games"][k]
        for name,pair_result in r["pairs"].items():
            if set(name.split("-")).intersection(slots):
                assert pair_result["comparable"] is False
                assert all(pair_result[tag] is None for tag in ("wood","first_ms","other_amount",
                           "can_hold_or_raise","can_hold_or_cut","alternative","forced_direction"))
            else:
                assert pair_result==base["pairs"][name]
        if set(slots).intersection(("R2","R3","Q1","Q2")):
            assert explanation_input(r) is None
        else:
            assert explanation_input(r)==explanation_input(base)
    for field,value in tests:
        for slots in [("Q2",),("R2",),("Q1","Q2"),("R1",),all_slots]:
            data = deepcopy(src)
            if slots==all_slots:
                data["common"][field]=value
            else:
                for k in slots:
                    data["context_changes"][k]={field:value}
            isolated(data,slots,field)
    data = deepcopy(src)
    del data["common"]["unit"]
    isolated(data,all_slots,"unit")
    data = deepcopy(src)
    data["context_changes"]["Q2"]=None
    isolated(data,("Q2",),"unit")
    # 恢复明确登记后才能再次形成差额与投影。
    assert answer(q)["data"]["series"]==base and base["pairs"]["Q1-Q2"]["wood"]==-40
    assert explanation_input(base)
    print("B8 measure isolation",len(tests)*5+2,"variants, unrelated evidence and restoration")


def verify_wire():
    b1,b2,b3,b4,b5 = V["requests"]
    suite = json.loads((P/"10B-responses.json").read_text(encoding="utf-8"))
    assert json.dumps([answer(q) for q in V["requests"]],sort_keys=True) == json.dumps(suite,sort_keys=True)
    cache = {}
    first = answer(b1,seen=cache)
    assert first == answer(b1,seen=cache)
    assert first["data"]["members"]["open.X"][8] == "C009"
    for unverified in (True, False, [], {}, 1.0, "1", None, 0, 3):
        for q in (b1,b2):
            r = answer(q,epoch=unverified,seen=cache)
            assert r == dict(wire="study/1",key=q["key"],status=403,code="DENIED",snapshot=None,data=None)
    assert answer(b2)["data"]["rows"][0]["on_time"]=="0"
    assert [answer(x)["code"] for x in [b3,b4,b5]]==["PARTIAL","PARTIAL","OK"]
    assert answer(dict(b2,key="no-member",body=dict(b2["body"],id="C999")))["data"]["rows"]==[]
    for query,opts,status in [
            (dict(b2,key="b1"),{},409),(dict(b1,rev="V2"),{},409),(dict(b1,snapshot="Cross-2"),{},409),
            (dict(b1,body=dict(b1["body"],limit=True)),{},422),(b1,{"live":False},410),
            (b1,{"rights":False,"live":False},403),(b1,{"epoch":2},403)]:
        r = answer(query,seen=cache,**opts)
        assert r["status"]==status and r["data"] is None and r["snapshot"] is None
    assert answer(dict(b1,key="b6"),seen=cache,epoch=2)["status"] == 409
    restored = answer(dict(b1,key="b7",snapshot="Cross-2"),seen=cache,epoch=2)
    assert restored["data"]==dict(first["data"],epoch=2) and restored["snapshot"]=="Cross-2"
    print("B6 study/1 replay, 403 / 410 / 409 / 422, authorized reload")


def verify_authority():
    """在受理后改变授权与其他条件。拒绝路径不得读源、暴露旧件或重写受理记录。"""
    codes = {403:"DENIED",409:"CONFLICT",410:"RETIRED",422:"INVALID"}
    denials = 0
    def reject(q, status=403, **options):
        nonlocal denials
        key = q.get("key") if type(q) is dict else None
        if type(key) is not str or not key.strip():
            key = None
        # 不可序列化的哨兵。若先取源而后拒绝，测试应报错。
        out = answer(q,source=object(),**options)
        assert out == dict(wire="study/1",key=key,status=status,code=codes[status],
                           snapshot=None,data=None), (q,out)
        denials += status==403

    q = dict(V["requests"][0], key="ledger-probe")
    for store in [None,{}]:
        first = answer(q,seen=store)
        assert first["code"]=="OK"
        renewal = dict(q,snapshot="Cross-2")
        changes = [q,renewal,dict(q,rev="V2"),dict(renewal,rev="V2"),
                   dict(q,body=None),dict(renewal,body=["bad"]),dict(renewal,op="other"),
                   dict(q,body={"view":"summary","plan":"unknown"}),dict(q,wire=False),
                   dict(q,snapshot="Cross-X"),dict(q,study="other"),{"key":q["key"]}]
        changes += [{k:v for k,v in renewal.items() if k!=field}
                    for field in ("study","rev","snapshot","body","op","wire")]
        for req,live in product(changes,(True,False)):
            reject(req,seen=store,epoch=2,live=live)
        fresh = dict(renewal,key="new-epoch")
        # 有权、已登记、未受理的新键，旧水位和失效的语义保持不变。
        reject(dict(q,key="old-watermark"),409,seen=store,epoch=2)
        reject(fresh,410,seen=store,epoch=2,live=False)
        recovered = answer(fresh,seen=store,epoch=2)
        assert recovered["status"]==200 and recovered["data"]==dict(first["data"],epoch=2)
        assert answer(fresh,seen=store,epoch=2)==recovered
        reject(dict(fresh,snapshot="Cross-1"),seen=store,epoch=1)
        reject(dict(fresh,rev="V2"),409,seen=store,epoch=2)
        reject(dict(fresh,body=None),422,seen=store,epoch=2)

    ledger = {}
    for req in V["requests"]:
        assert answer(req,seen=ledger)["status"]==200
    before = deepcopy(ledger)
    for req,live in product(V["requests"],(True,False)):
        reject(req,seen=ledger,live=live,epoch=2)
        for field in ("tenant","subject","purpose"):
            for value in (None,False,[],"anonymous"):
                reject(req,seen=ledger,live=live,**{field:value})
        for altered in (dict(req,purpose="review"),dict(req,body=dict(req["body"],use="export")),
                        dict(req,snapshot="not-registered"),dict(req,snapshot=[])):
            reject(altered,seen=ledger,live=live)
    assert ledger==before
    for req,live in product((None,[],{},False,"",{"key":"alone"}),(True,False)):
        reject(req,live=live)
    assert answer()["status"]==403
    for active in (True,False):
        reject(dict(V["requests"][2],key="new-bench"),epoch=2,live=active)
        reject(dict(q,key=[],snapshot="unlisted"),live=active)
        reject(q,seen=[],live=active)

    entry = answer(q,seen=ledger)
    original = ledger[q["key"]]
    # 同一受理记录缺项、代次类型漂移、权限域漂移都不得降级成可重放。
    faults = [None,{},(),original[:2]]
    meta = original[0]
    for index,value in [(0,None),(0,meta[:1]+("Cross-2",)+meta[2:]),(1,True),(1,1.0),(1,[]),
                        (2,None),(2,dict(entry,data={})),(3,"invalid-source"),
                        (4,("demo","anonymous","study","compare",q["key"]))]:
        faults.append(original[:index]+(value,)+original[index+1:])
    for bad,live in product(faults,(True,False)):
        reject(q,seen={q["key"]:bad},live=live)
    retired = {q["key"]:(meta[:4]+("compare-1",meta[-1]),)+original[1:]}
    reject(q,410,seen=retired)
    reject(q,seen=retired,epoch=2)
    assert not any(name in repr(ledger) for name in ("C009","C010","members","counter","cells"))
    # 变更调用方持有的回执不会改变来源或下次投影。篡改结果摘要也不能授权新投影。
    edited = deepcopy(entry)
    edited["data"]["counter"].clear()
    entry["data"]["weights"][0][0]=999
    assert answer(q,seen=ledger)["data"]["weights"]==[[1,2],[1,2]]
    divergent = {q["key"]:original[:2]+(fingerprint(edited),)+original[3:]}
    assert answer(q,seen=divergent)==dict(wire="study/1",key=q["key"],status=410,code="RETIRED",
                                         snapshot=None,data=None)
    reject(q,seen=divergent,epoch=2)
    assert ledger[q["key"]]==original
    print("B9 admission before replay",denials,"denied, default and isolated ledgers, fresh recovery OK")


def verify_frozen():
    """首读、在旧键上换料、重授之前撤权分别判定。夹带坏登记不产生正常投影。"""
    b1,b2,b3,b4,b5 = V["requests"]
    ledger = {}
    first = {q["key"]:answer(q,seen=ledger) for q in V["requests"]}
    initial = deepcopy(ledger)
    counts = defaultdict(int)
    def read(q,src,expect):
        a = answer(q,source=src,seen=ledger)
        assert a["status"]==410 and a["snapshot"] is a["data"] is None and ledger==initial
        a = answer(q,source=src,seen=ledger,rights=False)
        assert a["status"]==403 and a["snapshot"] is a["data"] is None and ledger==initial
        other = {}
        a = answer(q,source=src,seen=other)
        assert a["code"]==expect and bool(other)==(expect=="PARTIAL")
        if expect=="CONFLICT":
            assert a["status"]==409 and a["snapshot"] is a["data"] is None
        else:
            assert a["status"]==200 and explanation_input(a["data"]["series"]) is None
        counts[q["key"]+"."+expect] += 1
        return a["data"]

    v = V["reference"]
    for name in BENCH:
        src = deepcopy(v)
        del src[name]
        read(b3,src,"CONFLICT")
    for name,bad in (("min_groups",[0,3,True,8.0,"8",None]),("min_valid",[0,1,True,950.0,"950",None]),
                     ("closed_window_ms",[[False,60000],[0,60000.0],[1,60000],[0,60001]]),
                     ("target",["A"]),("columns",[v["columns"][::-1]]),("links",[v["links"][:-1]])):
        for value in bad:
            read(b3,dict(v,**{name:value}),"CONFLICT")
    for i,field in enumerate(BENCH["dimensions"]):
        src = deepcopy(v)
        src["expected"][i] = {"build":"G2","unit":"s","anchor":None,"method":"clock-2"}.get(field,"other")
        read(b3,src,"CONFLICT")
        src["dimensions"][i] = "other_"+field
        for _,deviations,_ in src["rows"]:
            if field in deviations:
                deviations["other_"+field] = deviations.pop(field)
        read(b3,src,"CONFLICT")
    for change in ("erase_unit","extra_members","relabel"):
        src = deepcopy(v)
        if change=="erase_unit":
            next(row for row in src["rows"] if row[0]=="J")[1].clear()
        elif change=="extra_members":
            src["rows"].extend([[f"U{i}",{},[t]] for i,t in enumerate(v["interval_test_ms"])])
        else:
            src["links"][-1][-1]="unverified"
        read(b3,src,"CONFLICT")
    shuffled = dict(v,rows=list(reversed(v["rows"])),links=list(reversed(v["links"])))
    assert answer(b3,source=shuffled,seen={})==first["b3"]

    def isolated(q,src,slots,field):
        d = read(q,src,"PARTIAL")
        r,normal = d["series"],first[q["key"]]["data"]["series"]
        for k,g in r["games"].items():
            if k in slots:
                assert k+".scope."+field in d["gaps"]
                assert all(g[f]==normal["games"][k][f] for f in ("paid","start"))
        for key,p in r["pairs"].items():
            if slots.intersection(key.split("-")):
                assert not p["comparable"] and key+".incomparable" in d["gaps"]
                assert all(p[f] is None for f in ("wood","first_ms","other_amount","forced_direction",
                                                  "can_hold_or_raise","can_hold_or_cut","alternative"))
            else:
                assert p==normal["pairs"][key]
        if q==b5:
            assert d["interpretation"]==("no_link" if slots.intersection(("R2","R3")) else "need_control")
    s = V["series"]
    for q,slots in ((b4,{"R1","R2"}),(b5,{"R2","R3"}),(b5,{"Q1","Q2"}),(b5,{"Q2"})):
        for field,value in (("build",None),("build","G2"),("build",False),("rule",None),("rule","play-2")):
            src = dict(s,context_changes={k:{field:value} for k in slots})
            isolated(q,src,slots,field)
        for field in ("party","player"):
            for value in (("blueQ" if "R2" in slots else "blueR") if field=="party" else
                          ("uQ" if "R2" in slots else "uR"),"unregistered"):
                src = deepcopy(s)
                for row in src["facts"]:
                    if row[0] in slots:
                        row[s["columns"].index(field)] = value
                if field=="party":
                    for k in slots:
                        for row in src["drafts"][k]:
                            if row[3]=="pick":
                                row[1]=value
                isolated(q,src,slots,field)
    for field in ("build","rule"):
        src = deepcopy(s)
        del src["common"][field]
        isolated(b5,src,set(READ["draft-2"]),field)
    for seat in (None,"",True,[]):
        src = deepcopy(s)
        src["facts"][3][s["columns"].index("seat")]=seat
        isolated(b5,src,{"Q1"},"seat")
    for field in SERIES:
        src = deepcopy(s)
        del src[field]
        read(b5,src,"CONFLICT")
    src = deepcopy(s)
    src["plans"]["draft-1"]["read"].append("Q2")
    read(b4,src,"CONFLICT")
    # 同时改实际文明和提交凭证。组内实付仍可比，不能连登记一起改成合格反证。
    src = deepcopy(s)
    for row in src["facts"]:
        row[s["columns"].index("civ")]="A"
        src["drafts"][row[0]][-1][-1]="A"
    d = read(b5,src,"PARTIAL")
    assert d["interpretation"]=="need_control" and d["series"]["pairs"]["Q1-Q2"]["wood"]==-40
    # 供料的共用条件、五局事实和提交凭证彼此一致，也不能把 G2 当成 G1。
    coordinated = deepcopy(src)
    coordinated["common"]["build"]="G2"
    isolated(b5,coordinated,set(READ["draft-2"]),"build")
    src["control_required"]["civ"]="A"
    read(b5,src,"CONFLICT")
    # 直接更改缺省观测表的深层值，不能借由共享引用同步修改登记。结束后原位归还。
    for q,obj,k,value,expect in ((b1,V["terrain"]["fixed"],"build","G2","CONFLICT"),
                                (b2,V["terrain"]["weights"][0],0,True,"CONFLICT"),
                                (b3,v["expected"],8,"s","CONFLICT"),
                                (b3,v,"min_groups",3,"CONFLICT"),
                                (b5,s["common"],"build","G2","PARTIAL"),
                                (b5,s["common"],"opp_civ","Z","PARTIAL")):
        old = obj[k]
        try:
            obj[k] = value
            d = read(q,None,expect)
            if d is not None:
                assert d["interpretation"]==("no_link" if k=="build" else "need_control")
        finally:
            obj[k] = old
    assert all(answer(q,seen=ledger)==first[q["key"]] for q in V["requests"]) and ledger==initial
    print("B10 independent registration, stale, denied and restored",dict(counts))


def verify_membership():
    """逐局对登记验收。缩域算术、域外查空、旧回执和补回各有单独判据。"""
    q,m,_,b4,b5 = V["requests"]
    rows = table("cross.csv")
    def fetch(req,s,code="PARTIAL"):
        a = answer(req,source=s,seen={})
        assert a["status"]==200 and a["code"]==code
        return a["data"]
    def member(k):
        return dict(m,body=dict(m["body"],id=k))
    for i,r in enumerate(rows):
        k,t = r["match"],r["terrain"]
        c = t+"."+r["arm"]
        # 少一局，复制邻局凑足二百行，仍须识别该唯一局号。
        src = rows[:i]+rows[i+1:]+[rows[i-1]]
        d = fetch(q,src)
        assert d["groups"]==199 and d["same_domain"] is False
        assert d["gaps"]==[c+".missing"] and d["missing"][c]==[k] and not any(d["unknown"].values())
        assert k not in d["members"][c] and k not in d["counter"] and d["weakCoverage"]==[c]
        assert d["standard"] is d["rates"] is d["by"][t] is None
        assert d["by"]["open" if t=="closed" else "closed"]==[1,10]
        assert d["observed"]["standard"] is not None
        detail = fetch(member(k),src)
        assert detail["rows"]==[] and detail["gaps"]==["missing"]
    short = rows[6:]+rows[6:12]
    a = fetch(q,short)
    assert a["groups"]==194 and a["cells"]["open.X"]==[2,4,4]
    assert a["missing"]["open.X"]==[f"C{i:03}" for i in range(1,7)]
    assert a["standard"] is a["rates"] is a["by"]["open"] is None
    assert a["observed"]==dict(by={"open":[-1,5],"closed":[1,10]},standard=[-1,20],
                               rates={"X":[9,20],"Y":[1,2]})
    assert fetch(m,short,"OK")["rows"]==[rows[8]]
    assert fetch(m,rows[10:])["gaps"]==["missing"]
    assert fetch(member("C201"),rows[10:],"OK")["rows"]==[]
    # 一格同时漏整行和终点，另一格仅漏行。两个 80% 按登记局数并列。
    mixed = [dict(rows[1],on_time="")]+rows[2:10]+rows[28:]
    a = fetch(q,mixed)
    assert a["gaps"]==["open.X.missing","open.X.endpoint","open.Y.missing"]
    assert a["missing"]["open.X"]==["C001"] and a["unknown"]["open.X"]==["C002"]
    assert a["weakCoverage"]==["open.X","open.Y"] and a["cells"]["open.X"]==[6,8,9]
    assert fetch(member("C002"),mixed)["gaps"]==["endpoint"]
    # 复查原独审的 4^4 种组合与 11 条缺终点。保留全部可判资料中的原算术。
    blocks = [rows[:10],rows[10:100],rows[100:190],rows[190:]]
    full = observed = 0
    for modes in product(("complete","absent","unknown","one_unknown"),repeat=4):
        src = [dict(r,on_time="") if mode=="unknown" or (mode=="one_unknown" and i==0) else r
               for mode,block in zip(modes,blocks) if mode!="absent" for i,r in enumerate(block)]
        s = cross(src)
        full += s["standard"] is not None
        observed += s.get("observed",s)["standard"] is not None
    assert (full,observed)==(1,16)
    eleven = rows[:10]+[dict(r,on_time="") for r in rows[10:21]]+rows[21:]
    d = fetch(q,eleven)
    assert d["cells"]["open.Y"]==[52,79,90] and d["weakCoverage"]==["open.Y"]
    assert d["standard"] is None and d["observed"]["standard"]==[191,1580]
    for i,j,field in ((0,10,"arm"),(0,100,"terrain"),(0,100,"match"),(9,199,"match")):
        other = deepcopy(rows)
        other[i][field],other[j][field] = other[j][field],other[i][field]
        rejects(lambda:cross(other),"membership")
        for req in (q,m):
            log = {}
            a = answer(req,source=other,seen=log)
            assert a["status"]==409 and a["snapshot"] is a["data"] is None and not log
    # 同一原件的合法重传、缺件、补回。受理对象与局部算术可以有不同依赖。
    for req in (q,m):
        log = {}
        first = answer(req,seen=log)
        assert answer(req,source=rows,seen=log)==first
        lost = rows[:8]+rows[9:]
        assert answer(req,source=lost,seen=log)["status"]==410
        assert answer(req,source=lost,seen=log,rights=False)["status"]==403
        new = dict(req,key="missing")
        partial = answer(new,source=lost,seen=log)
        assert partial["code"]=="PARTIAL" and answer(new,source=lost,seen=log)==partial
        assert answer(new,source=rows,seen=log)["status"]==410
        assert answer(dict(req,key="restored"),source=rows,seen=log)==dict(first,key="restored")
        renewed = dict(req,key="renew",snapshot="Cross-2")
        assert answer(req,source=rows,seen=log,epoch=2)["status"]==403
        assert answer(renewed,source=lost,seen=log,epoch=2)["code"]=="PARTIAL"
    s = deepcopy(V["series"])
    next(r for r in s["facts"] if r[0]=="Q2")[s["columns"].index("payments")]=[[642000,140]]
    log = {}
    before = answer(b4,seen=log)
    assert answer(b4,source=s,seen=log)["status"]==410
    assert answer(dict(b4,key="fresh"),source=s,seen=log)==dict(before,key="fresh")
    assert fetch(b5,s,"OK")["interpretation"]=="candidate_only"
    print("B11 missing keys 200, original/observed support",full,observed,
          "of 256, swapped cells held, recovery and whole-source replay OK")


if __name__ == "__main__":
    scenarios = json.loads((H / "scenarios.json").read_text(encoding="utf-8"))
    verify_matrix(scenarios)
    verify_reference(scenarios)
    verify_series(scenarios)
    verify_wire()
    verify_revision(scenarios)
    verify_measures()
    verify_authority()
    verify_frozen()
    verify_membership()

