"""第七组离线设计验算。输入和裁决均为教学设定，未连接产品或模型。"""
from collections import defaultdict, namedtuple
from hashlib import sha256
from pathlib import Path
import csv
import json

BASE = next(p for p in Path(__file__).resolve().parents
            if (p / "10/0001/out/signals.csv").is_file()
            and (p / "12/0002/out/fixture.json").is_file())
TEN, TWELVE = BASE / "10/0001/out", BASE / "12/0002/out"


def table(path):
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def digest(obj):
    return sha256(json.dumps(obj, ensure_ascii=False, separators=(",", ":"),
                             sort_keys=True).encode()).hexdigest()


def require(test, message):
    if not test:
        raise ValueError(message)


def ms(value):
    return None if value == "" else int(value) * 1000


HERE = Path(__file__).resolve().parent
def pin(manifest, signature, folder, names):
    encoded = manifest.read_bytes()
    require(sha256(encoded).hexdigest() == signature, str(manifest))
    files = json.loads(encoded)["files"]
    for filename in names:
        require(sha256((folder / filename).read_bytes()).hexdigest() == files[filename], filename)


pin(TEN.parent / "sealed.json", "661a411d256cf638a7813fd0593f8a77b721491083f6ebac97ec03f6e36a292c",
    TEN, ["signals.csv", "opportunities.csv", "comparison.md", "discovery.md"])
pin(TWELVE.parent / "sealed.json", "9aeb99a7574d820b99b5e9c427917f00ed1397938d6222830e3d9911f1029227",
    TWELVE, ["fixture.json", "opportunities.csv", "rules.md", "release.md"])
pin(BASE / "11/0002/A3/manifest.json", "246133da619e16ffc95c370e996b87491fecd725a273f9c64721a7f5961581b9",
    HERE, ["layers.md", "design.md"])
pin(BASE / "11/0002/B4/manifest.json", "ea696757a0f75354b3fb2ad8838ad08288ac951c267a3de5b3a512c443a8b8d2",
    HERE, ["questions.csv", "dependencies.csv"])
pin(BASE / "11/0002/C6/manifest.json", "80934ffc9eea6230b7be4701c1bf5d180217b9177a411311b17576c50bcecf19",
    HERE, ["dimensions.csv", "dependencies.csv", "features.csv"])
q = {r["维度"]:r["主产物"] for r in table(HERE / "dimensions.csv")}
inputs = {(r["消费节点"], r["序"]):r["输入"] for r in table(HERE / "dependencies.csv")}
for name in ("k0.domain k0.signal k0.rule k0.version k0.mapframe k0.compute k0.response "
             "k2.variant k2.mechanism k3.margin k4.population k4.presence k4.adoption "
             "k4.outcome k4.limits k4.mechanism k4.audit k4.recurrence k4.transfer").split():
    require(q["q." + name] == name, name)
for node, group in {"X21.a":"P13.2 P13.3", "X21.b":"P02.4 P04.5 P03.5 P03.1", "X21.c":"X21.a X21.b P13.4 P14.3",
                    "X22.a":"X01.c P01.2 P14.1", "X22.b":"P08.4 P08.5 P13.0",
                    "X22.c":"X22.a X22.b P14.2 P13.1", "X22.d":"X22.c P14.4 P01.3"}.items():
    for i, origin in enumerate(group.split(), 1):
        require(inputs[node, str(i)] == origin, node)
signal = table(TEN / "signals.csv")
reference = table(TEN / "opportunities.csv")
fixture = json.loads((TWELVE / "fixture.json").read_text())
require(reference == table(TWELVE / "opportunities.csv"), "上下游教学机会不一致")
require(fixture["kind"] == "synthetic-design-only" and fixture["rules"]["party"] == 4
        and fixture["rules"]["speed_u_per_s"] == 2 and not fixture["rules"]["preparation_ms"]
        and fixture["rules"]["endpoint"] == "inclusive"
        and fixture["rules"]["rounding"] == "ceil_ms", "规则已改变，须重核向量")
cases = {r["match"] + "/" + {"1": "A", "2": "B"}[r["window"]]: r for r in signal}
roots = sorted(cases)
require(len(signal) == len(cases) == len(reference) == 7, "重复或缺失教学根")
first = "FG-01/A"
second = "FG-02/B"
channels = ("index", "cache", "export", "card")
distance = fixture["layouts"]
# 本试件固定相互独立授权的资料分区，变动时另给来源代号。
raw = {"G1": ("layout-G1@1", distance["G1"]["outer_u"], 2),
       "patch": ("bookA@1", []), "allow05": (1, True),
       "permit": (1, True, ("north", "old-map@1")), "north": ("old-map@1", 100, 2),
       "south": ("new-survey@1", 100, None), "scope": "研究", "mode": "route",
       "map1": (0, 1, 2, 2, 1, True), "map2": (2, 1, 0, 2, 1, True),
       "control": "同坡", "pov": "U", "family": "维持防线",
       "cut": ("A0", []), "next": ("A1", []), "review": "初读齐",
       "fixed": ("G1", distance["G1"]["short_u"], 2),
       "N27": None, "P14.4": ("A–D@1", "缺独立新样本"),
       "P13.4": ("G2/留出@1", "缺独立留出", None),
       "P14.3": ("G1→G2@1", "复审未结", channels)}
require(raw["north"][1] == distance["G2"]["outer_u"], "G2长度")
raw.update({"sig." + k: v for k, v in cases.items()})
# (任务,行动前缀,发令,四骑可动,明示撤回成本,未封路,任务所属发生根)
for k, goal in zip("ABCD", ["换防", "换防", "采集", "换防"]):
    raw["pre." + k] = (goal, ["转向", "走外路"], 105000, 4, 0, True, k)
    raw["end." + k] = {"A": 147000, "B": 151000, "C": 147000, "D": None}[k]
raw["B.receipt"], raw["C.receipt"], raw["D.receipt"] = 102000, 102000, None
raw["V.receipt"] = None

# 独立业务键。声明集合是上界。实际依赖由本次逐字段读取产生。
plans = {}
Record = namedtuple("Record", "value reads signature")


def add(name, possible, fn):
    require(name not in plans and name not in raw, "重名")
    require(set(possible) <= set(raw) | set(plans), name + "非前驱")
    plans[name] = (set(possible), fn)


def patch(get):
    book, rows = get("patch", "G1/outer/FG-01/A/terrain;有效于1512000", "scan")
    if not rows:
        return (book, 0, 0)
    require(len(rows) == 1 and rows[0][0] == "mud", "本例只接受唯一有据例外")
    return (book, 1, rows[0][1])


add("exception", ["patch"], patch)
def travel_ms(row):
    _, length, speed = row
    require(length >= 0 and speed > 0, "里程或速度失效")
    return (length * 1000 + speed - 1) // speed


add("g1.time", ["G1"], lambda g: travel_ms(g("G1")))
add("short", ["fixed"], lambda g: travel_ms(g("fixed")))


def timing(r, travel):
    receipt, release, due = ms(r["receipt"]), ms(r["free"]), ms(r["deadline"])
    ready = None if None in (receipt, release) else max(receipt, release)
    if r["travel"] != "42" or r["path"] != "open":
        travel = None  # 本批次只核过原轨 42 秒畅通外路及其指定参数修订
    margin = None if None in (ready, due, travel) else due - ready - travel
    return ready, due, travel, margin


def opportunity(g, key):
    if key == "FG-05/A" and not g("allow05", role="grant")[1]:
        return "不可用"
    r = g("sig." + key)
    require(r["actor"] == "U" and r["slot"] == "1", "本批次主体变化须另审")
    travel = g("g1.time") + (g("exception")[2] if key == first else 0)
    ready, deadline, travel, slack = timing(r, travel)
    arrival = ms(r["arrival"])
    lag = None if None in (arrival, deadline) else arrival - deadline
    if slack is None:
        return None, "资格待核", lag
    if slack < 0:
        return slack, "不合格", lag
    # 直接观测的实际启动足以证是。缺命令不可抹掉正证，反向判否才需穷尽。
    start = ms(r["start"])
    latest=deadline-travel
    # full 只保证及时窗已穷尽。时刻在窗内但所走路线未核，不能由覆盖代替路线。
    path_code = r.get('route')
    covered = r.get('order_covered')=='full'
    if start is not None and start<ready:
        adopted='unknown'
    elif start is not None and start<=latest and path_code=='outer':
        adopted='yes'
    elif covered and (start is None or start>latest or path_code=='short'):
        adopted='no'
    else:
        adopted='unknown'
    return slack, adopted, lag


for root in roots:
    add(root, ["sig." + root, "g1.time", "exception", "allow05"],
        lambda g, k=root: opportunity(g, k))


def sample(g):
    events = {}
    for key in roots:
        row = g(key)
        if row != "不可用" and row[1] != "不合格":
            events[key] = row[1:]
    return events


def numbers(events):
    groups = defaultdict(set)
    positive, decided, late, missing, pending = [], [], [], [], []
    for k, (adopt, lag) in events.items():
        groups[k.split("/")[0]].add(adopt)
        if adopt == "资格待核":
            pending.append(k)
            continue
        if adopt != "unknown":
            decided.append(k)
        if lag is None:
            missing.append(k)
        if adopt == "yes":
            positive.append(k)
            if lag is not None and lag > 0:
                late.append(k)
    yes = sorted(m for m, kinds in groups.items() if "yes" in kinds)
    known = sorted(m for m, kinds in groups.items() if "yes" in kinds or kinds == {"no"})
    return dict(adopt=[len(positive), len(decided)], presence=[len(yes), len(known)],
                choices=decided, games=known, violations=late, gaps=missing, pending=pending)


add("sample", roots, sample)
add("rates", ["sample"], lambda g: numbers(g("sample")))
add("limits", ["rates"], lambda g: ("否定必达" if g("rates")["violations"] else "未证",
                                    g("rates")["violations"]))

# 新战术。仅前缀进入候选。D的收报轨缺失与A完整窗空查不同。
def scan(g, key, lo):
    ref, hits = fields(g(key, f"U/risk/[{lo},{lo+4000})", "scan"),2)
    if not present(ref) or not isinstance(hits,list) or not all(map(number,hits)):
        return None
    require(all(lo <= t < lo + 4000 for t in hits), "跨窗")
    return sorted(set(hits))


add("scan0", ["cut"], lambda g: scan(g, "cut", 100000))
add("scan1", ["next"], lambda g: scan(g, "next", 104000))


def fields(row, n):
    return row if isinstance(row, (tuple,list)) and len(row)==n else (None,)*n


def present(x):
    return isinstance(x,str) and x.strip() not in ("", "未知", "unknown", "待核")


def number(x):
    return type(x) is int and x>=0


def identify(g, key):
    goal, actions, order, party, cost, open_now, root = fields(g("pre." + key),7)
    if not present(root):
        return "发生根待核"
    if goal not in ("换防","采集"):
        return "目标待核"
    if goal == "采集":
        return "近似异类"
    if key == "A":
        observer = g("pov")
        if observer == "V":
            seen = g("V.receipt")
        elif observer == "U":
            times = g("scan0")
            if times is None:
                return "收报未判"
            if not times:
                return "完整窗无命中"
            seen = times[0]
        else:
            return "视角待核"
    else:
        seen = g(key + ".receipt")
    if not number(seen):
        return "收报未判"
    if not 100000 <= seen < 104000 or (number(order) and not seen < order <= 105000) or (
            number(party) and party < 4) or (number(cost) and cost != 0) or open_now is False:
        return "条件不符"
    if not all(number(x) for x in (order,party,cost)) or open_now is not True:
        return "前提待核"
    if not isinstance(actions,list) or not actions or not all(map(present,actions)):
        return "前缀待核"
    if actions != ["转向", "走外路"]:
        return "未知结构"
    if party != 4:
        return "投入比例待核"
    return ("N18", root, seen, order, actions)


for k in "ABCD":
    choices = ["scan0", "pov", "V.receipt"] if k == "A" else [k + ".receipt"]
    add("find." + k, ["pre." + k] + choices, lambda g, i=k: identify(g, i))


def cluster(g):
    # 发生根是已核规范身份，不是任选一份证据的编号。先归原件，再核前缀。
    rows = {k: g("find." + k) for k in "ABCD"}
    aliases = defaultdict(list)
    for k in rows:
        root = fields(g("pre." + k),7)[-1]
        if present(root):
            aliases[root].append(k)  # 未知身份留在 find，不造根、不读其终点
    members, pending, prefixes = {}, {}, set()
    for root, ids in sorted(aliases.items()):
        accepted = [rows[k] for k in ids if isinstance(rows[k], tuple)]
        if not accepted:
            continue
        members[root] = tuple(ids)
        if len(accepted) != len(ids) or len({digest(r) for r in accepted}) != 1:
            pending[root] = {k: rows[k] for k in ids}
        else:
            prefixes.add(digest(accepted[0][2:]))
    if g("review") != "初读齐":
        state = "欠初读"
    elif pending:
        state = "前缀分歧待核"
    elif len(members) < 2:
        state = "不足两根"
    elif len(prefixes) != 1 or len(members) != 2:
        state = "需另算距离"
    else:
        state = "ER02"
    return members, state, pending


add("group", [p + k for p in ("find.", "pre.") for k in "ABCD"] + ["review"], cluster)


def hypothesis(g):
    _, state, _ = g("group")
    if state != "ER02":
        return state
    return {"维持防线": "触发变体候选", "封后解围": "相邻新族假说"}.get(g("family"), "竞争解释")


add("lineage", ["group", "family"], hypothesis)

# 题设中独立复核者核定的两份标注及原轨。只准当前有效、同根、同一组见证。
# N27 的主体为标注修订。选择 B 只纠正本次终点判读，不覆盖 A 或批准知识。
verified = ("N27/标注@1", "A", (("A", 147000), ("B", 170000)), "B", "原轨证A时钟错位")


def challenge(g):
    members, state, pending = g("group")
    if state == "欠初读":
        return "未运行"
    result = dict(witnesses={}, decisions={}, support=[], violations=[],
                  unknown=[], conflicts=[], prefix_pending=sorted(pending))
    for root, ids in members.items():
        if root in pending:
            continue
        observed = tuple((k, g("end." + k)) for k in ids)
        result["witnesses"][root] = observed
        times = {t for _, t in observed if t is not None}
        if not times:
            result["unknown"].append(root)
            continue
        if len(times) > 1:
            ruling = g("N27", root, "decision")
            if ruling != verified or ruling[1:3] != (root, observed):
                result["conflicts"].append(root)
                continue
            result["decisions"][root] = ruling[0]
            end = dict(observed)[ruling[3]]
        else:
            end, = times
        result["violations" if end > 150000 else "support"].append(root)
    return result


add("test", ["group", "N27"] + ["end." + k for k in "ABCD"], challenge)
add("X22.c", ["group", "lineage", "test"],
    lambda g: (g("lineage"), g("test"), "只供研究", g("group")[0]))
add("X22.d", ["X22.c", "P14.4"], lambda g: (g("X22.c"), g("P14.4"), "冻结提案，不自动命名"))

# 只模拟已固定的研究投影。四个入口的许可判定独立于原域历史。
def g2(g):
    generation, allowed, expected = g("permit", role="grant")
    if not allowed or g("scope", role="grant") != "研究":
        return "不可用"
    name, length, speed = g(expected[0])
    if name != expected[1]:
        return "待核来源修订"
    if not speed or length is None:
        return "待补同域证据"
    return (travel_ms((name, length, speed)), name, generation)


add("g2.time", ["permit", "scope", "north", "south"], g2)


def original(g):
    r = g("sig." + first)
    travel = g("g1.time") + g("exception")[2]
    return timing(r, travel)


add("G1.case", ["sig." + first, "g1.time", "exception"], original)


def principle(g):
    # P13.2 的单例边界、P13.3 的原协议与反例都在揭晓新域之前冻结。
    ready, due, travel, margin = g("G1.case")
    statement, refuting = g("limits")
    population = g("sample")
    return dict(protocol="R-FERRY/G1", necessary="R+T≤D（外路畅通、同速、启动已计）",
                case=(ready, due, travel, margin), parameter="外路耗时毫秒",
                claim="及时启动外路必达", finding=statement, violations=refuting,
                evidence={k: population[k] for k in refuting},
                positive=[k for k, (a, lag) in population.items()
                          if a == "yes" and lag is not None and lag <= 0],
                gaps=[k for k, (a, lag) in population.items() if a in {"资格待核", "unknown"} or lag is None])


add("X21.a", ["G1.case", "limits", "sample"], principle)


def version(g):
    row = g("g2.time")
    if not isinstance(row, tuple):
        return row
    ready, due, travel, margin = g("G1.case")
    if margin is None:
        return "原域前提待核"
    return row[0] - travel, due - ready - row[0]


add("version", ["g2.time", "G1.case"], version)


def frame(g):
    mode=g("mode")
    if mode == "route":
        return "未启用"
    if mode != "slope":
        return "模式待核"
    if not isinstance(g("version"), tuple):
        return "不可用"
    a, b = (fields(g(k),6) for k in ("map1","map2"))
    if not all(number(x) and x<3 for x in (*a[:3],*b[:3])) or any(len(set(t[:3]))!=3 for t in (a,b)):
        return "锚点待核"
    matches = [i for i, fn in enumerate((lambda x: x, lambda x: 2 - x))
               if tuple(fn(x) for x in b[:3]) == tuple(a[:3])]
    if len(matches) != 1:
        return "锚点待核"
    if not all(type(t[5]) is bool for t in (a,b)):
        path = "通行待核"
    elif b[5] != a[5]:
        path = "通路改变"
    else:
        path = "连通相同" if b[5] else "均不通"
    if not all(type(x) is int for x in (*a[3:5],*b[3:5])):
        return (matches[0], path, "高程缺测")
    return (matches[0], path, (b[3] - b[4]) - (a[3] - a[4]))


add("frame", ["mode", "version", "map1", "map2"], frame)


def shot(attack, armor, downhill):
    return max(1, max(0, attack - armor) * (3 if downhill else 2) // 2)


def contrast(g):
    if g("mode") not in ("route","slope"):
        return "模式待核"
    if g("mode") != "slope":
        return "未启用"
    v = g("frame")
    if not isinstance(v, tuple) or v[2] != 0:
        return "高地等价未证"
    old = g("map1")
    if old[3] <= old[4]:
        return "高地等价未证"
    control=g("control")
    if control not in ("同坡","平地"):
        return "对照待核"
    same = control == "同坡"
    return (shot(10, 3, True) - shot(8, 3, same), "可隔离" if same else "混有坡位")


add("slope", ["mode", "frame", "map1", "control"], contrast)


def transfer(g):
    diff = g("version")
    if not isinstance(diff, tuple):
        return diff
    v = g("mode")
    values = [diff]
    if v not in ("route","slope"):
        return [diff,"模式待核"]
    if v == "slope":
        values.append(g("frame"))
    if v == "slope":
        values.append(g("slope"))
    return values


add("X21.b", ["version", "mode", "frame", "slope"], transfer)


def decision(g):
    b = g("X21.b")
    if not isinstance(b, list):
        return b
    a = g("X21.a")
    holdout = g("P13.4")
    # 所有在算请求都是 G1→G2 修订，P14.3 在此分支必开。
    review = g("P14.3")
    require(a["case"][3] - b[0][0] == b[0][1], "原域参照与目标重估不相容")
    action = "时间重估"
    if len(b) > 1 and (not isinstance(b[1], tuple) or b[1][1:] != ("连通相同", 0)):
        action = "局部不等价或待补"
    elif len(b) > 2 and (not isinstance(b[2], tuple) or b[2][1] != "可隔离"):
        action = "对照混杂或待补"
    if review[1] == "回归失败":
        action = "暂停修订"
    # 题设只有留出缺失或已曝光的负向回执，不实现上线或签发。
    require(holdout[1] in {"缺独立留出", "已曝光"} and holdout[2] is None, "新增留出须重验")
    return dict(original=a, margin=b[0][1], action=action, holdout=holdout,
                review=review, boundary="不扩域", claim="禁用必达" if a["violations"] else "必达未证")


add("X21.c", ["X21.a", "X21.b", "P13.4", "P14.3"], decision)
for channel in channels:
    add(channel, ["X21.b", "X21.c"], lambda g: (g("X21.b"), g("X21.c"))
        if isinstance(g("X21.b"), list) else "不可用")

# 两个调度器独立构建。全量不读取旧缓存、反向索引、已判影响集合。
# 数值、时窗、成员等业务期望另以锁定的人工裁定和上游汇总检查。
def record(key, value, edges):
    refs = tuple(sorted(set(edges)))
    return Record(value, refs, digest([key, value, refs]))


def extent(row, role):
    if role != "scan":
        return 1
    ref,hits=fields(row,2)
    return len(hits) if present(ref) and isinstance(hits,list) and (not hits or isinstance(hits[0], tuple) or all(map(number,hits))) else -1


def normalized(data):
    # 试件串入时，这几种材料缺件一律显式缺失，字段数错误视为整件不可解释。
    return {**{k:None for k in ("pov","mode","map1","map2","control","cut","next","V.receipt",
                                 *(f"pre.{k}" for k in "ABCD"),*(f"{k}.receipt" for k in "BCD"))},**data}


def cold(data):
    data=normalized(data)
    fresh = {}
    def evaluate(key):
        if key in fresh:
            return fresh[key]
        refs = []
        def read(name, selector="", role="read"):
            if name in data:
                value, mark = data[name], digest([name, data[name]])
            else:
                other = evaluate(name)
                value, mark = other.value, other.signature
            count = extent(value,role)
            refs.append((name, selector, "missing" if count<0 else "empty" if not count else role, count, mark))
            return value
        value = plans[key][1](read)
        fresh[key] = record(key, value, refs)
        return fresh[key]
    for key in reversed(plans):
        evaluate(key)
    return fresh


def reverse(before, omit=None):
    links = defaultdict(set)
    for user, row in before.items():
        for item, *_ in row.reads:
            require(item in plans[user][0], "未声明的输入 " + item + " → " + user)
            if (item, user) != omit:
                links[item].add(user)
    return links


def index_diff(before, links):
    recorded = {(ref[0], key) for key, row in before.items() for ref in row.reads}
    indexed = {(origin, key) for origin, keys in links.items() for key in keys}
    return indexed ^ recorded


def local(before, data, touched, omit=None, incomplete=False):
    data=normalized(data)
    links = reverse(before, omit)
    if omit is None and not incomplete:
        require(not index_diff(before, links), "索引与实读不符，转全算")
    stack, dirty = list(touched), set()
    while stack:
        for user in links[stack.pop()] - dirty:
            dirty.add(user)
            stack.append(user)
    if incomplete:
        dirty = set(plans)
    # 撤权或纠错先阻断传播闭包，再以新代次计算，不从封锁的旧键回填。
    current = {k: v for k, v in before.items() if k not in dirty}
    for key, (declared, compute) in plans.items():
        if key not in dirty:
            continue
        refs = []
        def get(name, selector="", role="read"):
            require(name in declared, "读入未声明项 " + name)
            if name in current:
                v = current[name].value
                mark = current[name].signature
            else:
                v = data[name]
                mark = digest([name, v])
            n = extent(v,role)
            refs.append((name, selector, "missing" if n<0 else role if n else "empty", n, mark))
            return v
        result = compute(get)
        current[key] = record(key, result, refs)
    return current, dirty


def diff(left, right):
    return sorted(k for k in set(left) | set(right) if left.get(k) != right.get(k))


def report(name, candidate, facts, changed, dirty, before):
    mismatch = diff(candidate, facts)
    require(not mismatch, (name, mismatch))
    state = []
    for key in plans:
        old, row = before[key], candidate[key]
        mark = ("V" if old.value != row.value else "D" if old != row
                else "R" if key in dirty else ".")
        require(key in dirty or mark == ".", "脏项未重算")
        state.append(mark)
    print(name, ",".join(sorted(changed)), "".join(state), len(dirty),
          "差异", len(mismatch), "同版", digest({k: v.signature for k, v in candidate.items()})[:12])


version_no = 0
ledger = cold(raw)
checked = rebuilt = caught = 0


def step(name, patch, *, broken=None, fallback=False, refuting=(second,), gaps=("FG-04/A",)):
    global raw, ledger, version_no, checked, rebuilt, caught
    data = {**raw, **patch}
    touched = {k for k in patch if raw[k] != data[k]}
    expected = cold(data)
    if broken:
        require(index_diff(ledger, reverse(ledger, broken)) == {broken}, "未剔除指定实读边")
        wrong, _ = local(ledger, data, touched, omit=broken)
        mismatch = diff(wrong, expected)
        require(broken[1] in mismatch, "漏边未检出")
        if broken[1] == "X21.c":
            require(set(mismatch) == {"X21.c", *channels}, "未截住全部投影")
        if broken[1] == "test":
            require(set(mismatch) == {"test", "X22.c", "X22.d"}, "未截住全部反证")
        caught += 1
        proof_only = name in {"06", "13a"}
        if proof_only:
            require(not any(wrong[k].value != expected[k].value for k in mismatch), "本例只改证据")
        print("故障注入", "→".join(broken), "拦截", ",".join(mismatch),
              "仅凭据" if proof_only else "禁止切换")
    actual, dirty = local(ledger, data, touched, incomplete=fallback)
    report(name, actual, expected, touched, dirty, ledger)
    require(not index_diff(actual, reverse(actual)), "新索引有差异")
    require(actual["short"].value == 18000, "独立近路")
    verdict = ("否定必达" if refuting else "未证", list(refuting))
    require(actual["limits"].value == verdict, "全称反证未按前提或终点重判")
    require(actual["rates"].value["gaps"] == list(gaps), "未见终点不得补为失败")
    if isinstance(actual["X21.b"].value, list):
        require({e[0] for e in actual["X21.c"].reads} == {"X21.a", "X21.b", "P13.4", "P14.3"},
                "可评修订漏读必需端口")
        claim = actual["X21.c"].value
        require(claim["original"] == actual["X21.a"].value and
                (claim["original"]["finding"], claim["original"]["violations"]) == verdict,
                "迁移丢失原条件或反例")
        for channel in channels:
            require(actual[channel].value == (actual["X21.b"].value, claim), channel + "未同步")
    for k in sorted(dirty):
        gated = plans[k][0] - {a[0] for a in actual[k].reads}
        if k in ("g2.time", "X21.b", "X21.c", "test", "find.A") and (
                {e[0] for e in ledger[k].reads} != {e[0] for e in actual[k].reads}):
            print("  实读", k, ",".join(e[0] for e in actual[k].reads), "未读",
                  ",".join(sorted(gated)) or "-")
    raw, ledger = data, actual
    version_no += 1
    checked += len(expected)
    rebuilt += len(dirty)
    return dirty


def val(key):
    return ledger[key].value


def expect(key, answer):
    require(val(key) == answer, (key, val(key), answer))


def check_hidden():
    seen = {r[0] for r in ledger["g2.time"].reads}
    require(not seen & {"north", "south"}, "授权失效后继续读原件")
    for k in ["g2.time", "version", "X21.b", "X21.c", "index", "cache", "export", "card"]:
        expect(k, "不可用")
    require({r[0] for r in ledger["X21.c"].reads} == {"X21.b"}, "关闭后仍消费评审材料")


def check_witness(expected, support=(), violations=(), unknown=(), conflicts=(), decisions=None):
    expect("test", dict(witnesses=expected, support=list(support), violations=list(violations),
                        unknown=list(unknown), conflicts=list(conflicts), decisions=decisions or {},
                        prefix_pending=[]))
    require({r[0] for r in ledger["test"].reads if r[0].startswith("end.")} ==
            {"end." + k for obs in expected.values() for k, _ in obs}, "见证实读不齐")


def check_rates(adopt, presence):
    require((val("rates")["adopt"], val("rates")["presence"]) == (adopt, presence), "分母复核")


def change_second(**fields):
    return {"sig." + second: {**raw["sig." + second], **fields}}


print("离线内部验算。列号从1起，V值变 D凭据或依赖变 R复算不变 .留用")
print(" ".join(f"{i}={key}" for i, key in enumerate(plans, 1)))
print("基线", len(ledger), digest({k: v.signature for k, v in ledger.items()})[:12])
for row in reference:
    label = row["match"] + "/" + row["opportunity"]
    expect(label, (-ms(row["ready_rel_s"]) - ms(row["outer_s"]),
                   row["adopt"], ms(row["arrive_rel_s"])))
require(val("rates")["adopt"] == [4, 6] and val("rates")["presence"] == [3, 5], "基线分母")
expect("version", (8000, -2000))
expect("find.A", "完整窗无命中")
expect("find.C", "近似异类")
expect("find.D", "收报未判")
print("基线核对", val("rates"), "跨版(行程差,模拟余量)", val("version"))
print("初始空查", ledger["scan0"].reads[0][:4], ledger["exception"].reads[0][:4])
print("步骤 变化输入 逐键结果 重算数 全量差异 同版摘要")
before_edge = ledger["scan0"]
require(step("01", {"next": ("A2", [104000])}) == {"scan1"}, "右端越界")
require(ledger["scan0"] == before_edge, "下一窗污染上一窗")
step("02", {"cut": ("A3", [102000])}, broken=("cut", "scan0"))
expect("scan0", [102000])
two = ({"A": ("A",), "B": ("B",)}, "ER02", {})
one = ({"A": ("A", "B")}, "不足两根", {})
expect("group", two)
original_witnesses = {"A": (("A", 147000),), "B": (("B", 151000),)}
check_witness(original_witnesses, support=["A"], violations=["B"])
expect("X22.c", ("触发变体候选", val("test"), "只供研究", two[0]))
print("  N18", [val("find." + x) for x in "ABCD"], "命中", ledger["scan0"].reads[0][:4])
print("  提案", val("group"), val("X22.c"))
pair = ledger["group"]
step("03", {"end.B": 150000})
check_witness({"A": (("A", 147000),), "B": (("B", 150000),)}, support=["A", "B"])
require(pair == ledger["group"], "后效污染采用层")
step("04", {"end.B": 151000, "family": "封后解围"})
expect("lineage", "相邻新族假说")
check_witness(original_witnesses, support=["A"], violations=["B"])
step("05", {"pov": "V"}, broken=("pov", "find.A"))
expect("find.A", "收报未判")
expect("group", ({"B": ("B",)}, "不足两根", {}))
require(step("06", {"cut": ("A4", [102000])}, broken=("cut", "scan0")) == {"scan0"}, "关闭分支误读")
step("07", {"pov": "U", "review": "缺B"})
expect("lineage", "欠初读")
expect("test", "未运行")
require({r[0] for r in ledger["test"].reads} == {"group"}, "初读不足时偷读终点")
step("08", {"review": "初读齐", "pre.B": (*raw["pre.B"][:-1], "A")})
expect("group", one)
check_witness({"A": (("A", 147000), ("B", 151000))}, conflicts=["A"])
print("  并根", val("group"), val("test"))
merged = ledger["group"]
route_snapshot = {k: ledger[k] for k in ["rates", "X21.c", *channels]}
recheck = {"test", "X22.c", "X22.d"}
require(step("08a", {"end.B": 170000}, broken=("end.B", "test")) == recheck,
        "更改别名终点必须重审，不得改前缀")
aliases = {"A": (("A", 147000), ("B", 170000))}
check_witness(aliases, conflicts=["A"])
print("  换证", val("test"))
require(step("08b", {"N27": verified}, broken=("N27", "test")) == recheck, "漏复核")
check_witness(aliases, violations=["A"], decisions={"A": verified[0]})
print("  独立裁决", val("test"))
step("08c", {"end.A": 147001})
check_witness({"A": (("A", 147001), ("B", 170000))}, conflicts=["A"])
print("  换任一原票原裁决失效", val("test"))
step("08d", {"end.A": 147000, "N27": None})
check_witness(aliases, conflicts=["A"])
step("08e", {"end.A": 170000})
check_witness({"A": (("A", 170000), ("B", 170000))}, violations=["A"])
require(not reverse(ledger)["N27"], "无冲突时仍读裁决")
step("08f", {"end.A": None})
check_witness({"A": (("A", None), ("B", 170000))}, violations=["A"])
step("08g", {"end.B": None})
check_witness({"A": (("A", None), ("B", None))}, unknown=["A"])
require(ledger["group"] == merged, "裁决或后效污染前缀")
step("08h", {"end.A": 147000, "end.B": 151000, "B.receipt": 102001})
require(val("group")[1] == "前缀分歧待核" and val("test")["prefix_pending"] == ["A"]
        and not val("test")["witnesses"], "前缀分歧被覆盖或越窗")
step("08i", {"B.receipt": 102000})
expect("group", one)
check_witness({"A": (("A", 147000), ("B", 151000))}, conflicts=["A"])
step("09", {"pre.B": (*raw["pre.B"][:-1], "B"), "family": "维持防线"})
expect("group", two)
check_witness(original_witnesses, support=["A"], violations=["B"])
expect("lineage", "触发变体候选")
require(all(ledger[k] == v for k, v in route_snapshot.items()), "独立原局受并根影响")
print("  拆回独立根", val("group"), val("test"))
step("09a", {"B.receipt": 99999})
expect("find.B", "条件不符")
step("09b", {"B.receipt": 102000, "pre.B": (*raw["pre.B"][:2], 105001, *raw["pre.B"][3:])})
expect("find.B", "条件不符")
step("09c", {"pre.B": (*raw["pre.B"][:2], 105000, *raw["pre.B"][3:])})
expect("group", two)
require(step("09d", {"P14.4": ("A–D@2", "独立抽检未齐")}, broken=("P14.4", "X22.d"))
        == {"X22.d"}, "复测资料反写原命题")

step("10", {"patch": ("bookB@1", [("mud", 6000)])}, broken=("patch", "exception"))
expect(first, (0, "no", 22000))
expect("version", (2000, -2000))
check_rates([4, 6], [3, 5])
print("  边界", val("exception"), val(first), val("rates"))
step("10a", {"patch": ("bookB@2", [("mud", 5999)])})
expect(first, (1, "no", 22000))
expect("version", (2001, -2000))
check_rates([4, 6], [3, 5])
step("11", {"patch": ("bookC@1", [("mud", 6001)])})
expect(first, (-1, "不合格", 22000))
expect("version", (1999, -2000))
removed = val("rates")
require(removed["adopt"] == [4, 5] and removed["presence"] == [3, 4], "负余量")
print("  失效", val(first), removed)
step("12", {"patch": ("bookA@1", []), "allow05": (2, False)})
swap = val("rates")
require(swap["adopt"] == removed["adopt"] and swap["presence"] == removed["presence"]
        and swap["choices"] != removed["choices"], "相同比例掩盖换人")
expect("FG-05/A", "不可用")
print("  同率异集", swap)
step("13", {"allow05": (3, True)})
expect("FG-05/A", (7000, "no", -2000))
require(val("rates")["adopt"] == [4, 6], "重签后恢复")
original_case = {k: ledger[k] for k in ("limits", "rates", "X21.a", "X21.b", "X21.c", *channels)}
discovery = ledger["X22.d"]
step("13a", change_second(order_covered="gap"), broken=("sig." + second, second))
expect(second, (4000, "yes", 3000))
check_rates([4, 6], [3, 5])
require(ledger["X21.c"].value == original_case["X21.c"].value and
        ledger["X21.c"].signature != original_case["X21.c"].signature, "改覆盖不应改判或沿旧凭据")
print("  有实启正证", val(second), val("rates"))
step("13b", change_second(orders=""))
expect(second, (4000, "yes", 3000))
step("13c", change_second(start="1759"), refuting=())
expect(second, (4000, "unknown", 3000))
check_rates([3, 5], [3, 5])
step("13d", change_second(start=""), refuting=())
expect(second, (4000, "unknown", 3000))
step("13e", change_second(order_covered="full"), refuting=())
expect(second, (4000, "no", 3000))
check_rates([3, 6], [3, 5])
step("13f", {"sig." + second: cases[second]})
require(all(ledger[k] == v for k, v in original_case.items()), "恢复命令后未复原")

def check_projections(keys):
    require({"X21.c", *channels} <= keys and "X21.b" not in keys, "传播越界或遗漏")
    for k in ("X21.c", *channels):
        require(ledger[k].value != original_case[k].value and
                ledger[k].signature != original_case[k].signature, "未更新 " + k)


check_projections(step("13g", change_second(arrival="1799"), refuting=(), broken=("X21.a", "X21.c")))
expect(second, (4000, "yes", -1000))
check_rates([4, 6], [3, 5])
require(val("X21.c")["claim"] == "必达未证" and second in val("X21.a")["positive"],
        "反例消失不能证明全称")
print("  只改终点", val("limits"), val("X21.c"))
step("13h", change_second(arrival=""), refuting=(), gaps=(second, "FG-04/A"))
require(second in val("X21.a")["gaps"] and second not in val("X21.a")["positive"], "缺终点冒充正证")
# 同源还经 sample 直达 X21.a。即使结果相同，遗漏实读边也必须拦截。
redundant = ("limits", "X21.a")
restored = {**raw, **change_second(arrival="1803")}
damaged, _ = local(ledger, restored, {"sig." + second}, omit=redundant)
require(not diff(damaged, cold(restored)) and index_diff(ledger, reverse(ledger, redundant)) == {redundant},
        "漏边被并行路径掩盖")
print("索引单查", "→".join(redundant), "另路重算使逐键差异0，核对实读发现缺1边，拒绝该索引")
step("13i", change_second(arrival="1803"), broken=("rates", "limits"))
require(all(ledger[k] == v for k, v in original_case.items()), "恢复原反例后未复原")
check_projections(step("13j", {"P13.4": ("G2/留出@2", "已曝光", None)}, broken=("P13.4", "X21.c")))
require(val("X21.c")["holdout"][1] == "已曝光" and val("X21.c")["boundary"] == "不扩域",
        "污染留出不得支持迁移")
check_projections(step("13k", {"P14.3": ("G1→G2@2", "回归失败", channels)}, broken=("P14.3", "X21.c")))
require(val("X21.c")["action"] == "暂停修订", "未处置回归失败")
step("13l", {"P13.4": ("G2/留出@3", "缺独立留出", None), "P14.3": ("G1→G2@3", "复审未结", channels)})
require(ledger["X22.d"] == discovery and val("X21.c")["claim"] == "禁用必达", "调查与发现混用")
print("  修订实读", sorted(r[0] for r in ledger["X21.c"].reads), "原版见证", val("X21.a")["evidence"])
require(not step("14", {"control": "平地"}), "未启用坡位支路不应读对照")
expect("slope", "未启用")
step("15", {"mode": "slope"}, broken=("mode", "X21.b"))
expect("frame", (1, "连通相同", 0))
expect("slope", (5, "混有坡位"))
require(val("X21.c")["action"] == "对照混杂或待补", "误报可隔离")
step("16", {"control": "同坡"}, broken=("X21.b", "X21.c"))
expect("slope", (3, "可隔离"))
print("  镜像对照", val("X21.b"), val("X21.c"))
step("17", {"map2": (2, 1, 0, 1, 2, True)})
expect("frame", (1, "连通相同", -2))
expect("slope", "高地等价未证")
step("18", {"map2": (2, 1, 0, None, 1, True)})
expect("frame", (1, "连通相同", "高程缺测"))
step("19", {"map2": (2, 1, 0, 2, 1, False)})
expect("frame", (1, "通路改变", 0))
require(val("X21.c")["action"] == "局部不等价或待补", "断路仍判整体可迁移")
step("20", {"map2": (2, 1, 0, 2, 1, True)})
expect("slope", (3, "可隔离"))
step("20a", {"map1": (0, 1, 2, 2, None, True)})
expect("frame", (1, "连通相同", "高程缺测"))
expect("slope", "高地等价未证")
step("20b", {"map1": (0, 1, 2, 1, 1, True), "map2": (2, 1, 0, 1, 1, True)})
expect("frame", (1, "连通相同", 0))
expect("slope", "高地等价未证")
step("20c", {"map1": (0, 1, 2, 2, 1, True), "map2": (2, 1, 0, 2, 1, True)})
expect("slope", (3, "可隔离"))
step("21", {"scope": "推荐"})
check_hidden()
step("22", {"scope": "研究"})
expect("version", (8000, -2000))
old_permit = raw["permit"]
step("23", {"permit": (2, False, None)}, broken=("permit", "g2.time"))
check_hidden()
require(not step("24", {"permit": (2, False, None)}), "重复撤权")
check_hidden()
# 过期工作只能作被拒对照，不能写进重算水位。
def accepts(receipt):
    return receipt == raw["permit"] and receipt[1] and raw["scope"] == "研究"


require(not accepts(old_permit) and not accepts(raw["permit"]), "禁止线")
print("  旧代次1与当前代次2不符，拒绝旧结果和回退")
step("25", {"permit": (3, True, ("south", "new-survey@1"))})
expect("g2.time", "待补同域证据")
expect("export", "不可用")
step("26", {"south": ("new-survey@2", 100, 2), "permit": (4, True, ("south", "new-survey@2"))})
expect("g2.time", (50000, "new-survey@2", 4))
require(accepts(raw["permit"]) and not accepts(old_permit), "旧回执不得替代新批准")
require(not accepts((4, True, ("south", "new-survey@1"))), "同代次错修订不得使用")
expect("version", (8000, -2000))
require(reverse(ledger)["north"] == set() and reverse(ledger)["south"] == {"g2.time"},
        "恢复仍沿用失效来源")
require(not step("27", {"north": ("old-map@2", 120, 2)}), "恢复后仍依赖已撤旧源")
require(len(step("28", {"mode": "route"}, fallback=True)) == len(plans), "缺索引须全量")
expect("X21.b", [(8000, -2000)])
print("  恢复", val("g2.time"), val("X21.c"))
# 隔离复验等时启动的路线证据，局部与全量并行校验。源 FG-03/A 与其他项独立。
key="sig.FG-03/A"
for path in ("unknown","",None,"other","outer","short"):
    for coverage in ("full","gap"):
        data={**raw,key:{**raw[key],"route":path,"order_covered":coverage}}
        fresh=cold(data)
        incremental,_=local(ledger,data,{key})
        require(not diff(fresh,incremental),"路线漏传")
        unknown=path!="outer" and not (path=="short" and coverage=="full")
        expected=([3,5],[2,4]) if unknown else ([4,6],[3,5]) if path=="outer" else ([3,6],[2,5])
        rates=fresh["rates"].value
        require((rates["adopt"],rates["presence"])==expected,"完整窗不能证明路径")
        require(("FG-03/A" in fresh["X21.a"].value["gaps"])==unknown,"原域缺口未透传")
        for channel in channels:
            require(("FG-03/A" in fresh[channel].value[1]["original"]["gaps"])==unknown,"投影缺口漏传")
print("独立路线变体12组。等时实启路径未知仍为3/5、2/4，X21.a 至四投影留缺口。")

# 单独从相同基线全算，不计入逐步比较或漏边次数。
for k in (first, second):
    for field in ("receipt", "free", "travel", "path"):
        key = "sig." + k
        isolated = cold({**raw, key: {**raw[key], field: ""}})
        require(isolated[k].value == (None, "资格待核", val(k)[2]) and
                isolated["rates"].value["pending"] == [k], "缺前提冒充否或丢终点")
        if k == first:
            require(isolated["version"].value == "原域前提待核" and
                    all(isolated[ch].value == "不可用" for ch in channels), "原参照缺失仍投影")
        else:
            require(isolated["rates"].value["adopt"] == [3, 5] and
                    isolated["limits"].value == ("未证", []), "资格未核定仍保留反例")
early = cold({**raw, **change_second(start="1753")})
require(early[second].value == (4000, "unknown", 3000) and early["limits"].value == ("未证", []),
        "物理可动前的启动轨矛盾")
print("另验缺前提：两窗各去收报、释放、行程、通行依据，保留到场。1753 早于 1754 的实启待核。")
print("合成重放", version_no, "次，逐键", checked, "项一致，重算", rebuilt,
      "留用", checked - rebuilt, "逐键拦截", caught, "次漏边，另有1次仅查索引检出。无真实发布或迁移结论。")

# 隔离检查。每个场景从已知同坡和两根候选出发，按独立人工预期裁决，再查恢复。
base5={**raw,"mode":"slope","V.receipt":102000}
state5=cold(base5)
require(state5["group"].value==two and state5["slope"].value==(3,"可隔离"),"起点")
def probe5(edits, drop=False):
    data={**base5,**edits}
    if drop:
        for name in edits:
            del data[name]
    current,dirty=local(state5,data,set(edits))
    require(not diff(current,cold(data)) and not index_diff(current,reverse(current)),"缺失或反查")
    recovered,_=local(current,base5,set(edits))
    require(not diff(recovered,state5),"恢复未重建")
    return current


def discovery5(edits,key,reason,drop=False):
    result=probe5(edits,drop)
    other="B" if key=="A" else "A"
    require(result["find."+key].value==reason and result["group"].value==({other:(other,)},"不足两根",{}),
            "缺失误识别 "+str(edits))
    require(result["lineage"].value=="不足两根" and set(result["test"].value["witnesses"])=={other}
            and result["X22.d"].value[0][0]=="不足两根", "越权计票")
    require(all(result[k]==state5[k] for k in channels), "影响了独立研究投影")
    return result


for actor in "AB":
    label="pre."+actor
    for i,reason in enumerate(("目标待核","前缀待核","前提待核","前提待核","前提待核","前提待核","发生根待核")):
        row=list(base5[label])
        row[i]=None
        discovery5({label:tuple(row)},actor,reason)
    for malformed,drop in ((None,True),(None,False),(("换防",),False)):
        discovery5({label:malformed},actor,"发生根待核",drop)
for value,drop in ((None,True),(None,False),("W",False),("",False)):
    result=discovery5({"pov":value},"A","视角待核",drop)
    require({x[0] for x in result["find.A"].reads}=={"pov","pre.A"},"借用视角")
for value,drop in ((None,True),(None,False),(("A5",None),False),((None,[]),False)):
    result=discovery5({"cut":value},"A","收报未判",drop)
    require(result["scan0"].reads[0][2]=="missing","缺件混同查空")
discovery5({"B.receipt":None},"B","收报未判",True)
require(probe5({"pov":"V"})["group"].value==two,"有据独立绑定 V")
for i,x in ((2,105001),(3,3),(4,1),(5,False)):
    row=list(base5["pre.B"])
    row[i]=x
    discovery5({"pre.B":tuple(row)},"B","条件不符")
print("发现支路 34 组。缺前缀、身份、回执、整件与错形，未知视角和明确不符分开，恢复后两根同版。")


def map5(edits,expect_b,action,drop=False):
    result=probe5(edits,drop)
    b=[(8000,-2000),*expect_b]
    c=result["X21.c"].value
    require(result["X21.b"].value==b and c["action"]==action and c["boundary"]=="不扩域",
            "错误迁移 "+str(edits))
    require(all(result[ch].value==(b,c) for ch in channels),"投影不符")
    require(all(result[k]==state5[k] for k in ("version","X21.a","X22.d")),"丢独立结论")
    return result


from itertools import product
partial="局部不等价或待补"
matched=(1,"连通相同",0)
isolated_slope=(3,"可隔离")
for label in ("map1","map2"):
    for i in range(6):
        row=list(base5[label])
        row[i]=None
        frame_expected="锚点待核" if i<3 else (1,"连通相同","高程缺测") if i<5 else (1,"通行待核",0)
        map5({label:tuple(row)},[frame_expected,isolated_slope if i==5 else "高地等价未证"],partial)
    for malformed,drop in ((None,True),(None,False),((0,),False)):
        map5({label:malformed},["锚点待核","高地等价未证"],partial,drop)
for value,drop in ((None,True),(None,False),("其他",False),("",False)):
    result=map5({"mode":value},["模式待核"],partial,drop)
    require({x[0] for x in result["X21.b"].reads}=={"version","mode"},"未知模式扩大读取")
    map5({"control":value},[matched,"对照待核"],"对照混杂或待补",drop)
for x,y,z in product((None,False,True),(None,False,True),(None,"同坡","平地")):
    route="通行待核" if None in (x,y) else "通路改变" if x!=y else "连通相同" if x else "均不通"
    selected={None:"对照待核","同坡":isolated_slope,"平地":(5,"混有坡位")}[z]
    action=partial if not (x and y) else "时间重估" if z=="同坡" else "对照混杂或待补"
    map5({"map1":(*base5["map1"][:5],x),"map2":(*base5["map2"][:5],y),"control":z},
         [(1,route,0),selected],action)
print("空间支路 53 组。锚点、高程、通行、模式、对照及两图通行与对照交叉，核原域、四投影、索引与恢复。")

