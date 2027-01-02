"""009 r1 T047～052 · EF 组内复核。只读本包合成题，不运行旧脚本、无生产投放。"""
import csv
import json
from collections import Counter, defaultdict
from copy import deepcopy
from fractions import Fraction
from hashlib import sha256
from math import ceil
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
W = HERE.parents[2] / "outputs/design-pilot/kpx-01/12/0002/out"
SOURCE = W.parents[2] / "source/docs/architecture/cross-match"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def same(got, want, where):
    # 排除 True == 1、整数与浮点误判，数组顺序有意义。
    if json.dumps(got, sort_keys=True, allow_nan=False) != json.dumps(want, sort_keys=True, allow_nan=False):
        raise AssertionError((where, got, want))


def route_values(raw):
    rules = raw["rules"]
    same([rules["endpoint"], rules["rounding"], rules["party"], rules["short_only_if_clear"]],
         ["inclusive", "ceil_ms", 4, True], "前提")
    distance = {build + "." + field[:-2]: n for build, pair in raw["layouts"].items()
                for field, n in pair.items()}
    travel = {k: ceil(Fraction(v * 1000, rules["speed_u_per_s"])) + rules["preparation_ms"]
              for k, v in distance.items()}
    same(travel, {"G1.outer": 42000, "G2.outer": 50000, "G1.short": 18000, "G2.short": 18000}, "四路通畅")
    return distance, travel


def corrections(e, raw):
    """从七次原机会重算资格、选择与按局出现。旧报告与更正预览独立。"""
    match = raw["match"]
    base = route_values(raw)[1]["G1.outer"]
    with (W / "opportunities.csv").open(encoding="utf-8", newline="") as f:
        src = {r["match"] + "/" + r["opportunity"]: r for r in csv.DictReader(f)}
    first = match["id"] + "/A"
    same(len(src), 7, "原机会")
    frozen = e["study"]()
    old = deepcopy(frozen)
    printed = []
    for book, add, at in (
        ("bookA", None, 1512000), ("zero", 0, 1512000), ("early", 5999, 1512000),
        ("bookB", 6000, 1512000), ("bookC", 6001, 1512000), ("late", 7001, 1512000),
        ("bookA", None, 1522000), ("bookA", None, None), ("bookA", None, 1512000)
    ):
        got = e["study"](add, book, old=old, ready_ms=at)
        same(got, e["study"](add, book, ready_ms=at), book + " 对全量")
        same(sorted(got["rows"]), sorted(src), book + " 成员")
        choices, chosen, counter, games = [], [], [], defaultdict(list)
        for k, row in sorted(src.items()):
            same(base, int(row["outer_s"]) * 1000, k + " 单位")
            latest = match["deadline_ms"] - base - (add or 0)
            slack = (None if at is None else latest - at) if k == first else -int(row["ready_rel_s"]) * 1000 - base
            eligible = None if slack is None else slack >= 0
            r = got["rows"][k]
            same([r["margin_ms"], r["eligible"], r["adopt"]], [slack, eligible, row["adopt"]], k)
            if k == first:
                name = "Recording/" + book + "@1" if book in ("bookA", "bookB", "bookC") else e["book_ref"](add, book)
                same([r["dep66"]["input"], r["dep66"]["hits"], r["travel_ms"]],
                     [name, int(add is not None), base + (add or 0)], book)
                printed.append((book, at, latest, slack))
            else:
                same(r, frozen["rows"][k], k + " 独立扫描")
            if eligible is True:
                games[row["match"]].append(row["adopt"])
                if row["adopt"] != "unknown":
                    choices.append(k)
                if row["adopt"] == "yes":
                    chosen.append(k)
                    if row["arrive_rel_s"] and int(row["arrive_rel_s"]) > 0:
                        counter.append(k)
        yes = sorted(g for g, values in games.items() if "yes" in values)
        known = sorted(g for g, values in games.items() if g in yes or all(x == "no" for x in values))
        same([got[s] for s in ("choices", "selected", "counter", "present", "known", "adopt", "occurrence")],
             [choices, chosen, counter, yes, known, [len(chosen), len(choices)], [len(yes), len(known)]], book)
        same(counter, ["FG-02/B"], "保留已知反例")
        old = got
    same(old, frozen, "重取原题")
    # 同扫一本和同受一条例外影响是两个问题。前者要重签七个读取，只有一项余量改变。
    shared = e["study"](6001, "bookC", old=frozen, shared=True)
    universal = e["study"](6001, "all6001", old=frozen, all_windows=True)
    for output, all_hit in ((shared, False), (universal, True)):
        for k, row in src.items():
            entry = output["rows"][k]
            needed = int(all_hit or k == first)
            slack = -int(row["ready_rel_s"]) * 1000 - base - needed * 6001
            same([entry["dep66"]["hits"], entry["margin_ms"], entry["eligible"],
                  entry["dep66"] != frozen["rows"][k]["dep66"]],
                 [needed, slack, slack >= 0, True], "共享目录 " + k)
    same([shared["adopt"], shared["occurrence"]], [[4, 5], [3, 4]], "扫七命一")
    same([universal["choices"], universal["adopt"], universal["occurrence"], universal["counter"]],
         [["FG-02/A", "FG-03/A", "FG-04/A", "FG-05/A"], [3, 4], [3, 4], []], "七窗皆命中")
    same([match["started_ms"], match["arrived_ms"], match["arrived_ms"] - match["deadline_ms"]],
         [1540000, 1582000, 22000], "原局独立")
    print("更正（目录，可动，最迟，余量）", printed)


def edition_check(e, raw):
    """直接按原七行计算。相同的 19 不得代表两份内容，空查也锁作用域。"""
    with (W / "opportunities.csv").open(encoding="utf-8", newline="") as source:
        rows = list(csv.DictReader(source))
    t = route_values(raw)[1]["G1.outer"]
    inputs, identity, old = {}, {}, None
    for alias, amounts in (("book7001", [7001, 7000, 0]), ("book0", [0, 6001, 7001]),
                           ("mine", [0, 4000, 4001, 6000, 6001, 12001, 18001])):
        for x in amounts:
            for scope in ("one", "shared", "all"):
                flags = {"shared": scope == "shared", "all_windows": scope == "all"}
                result = e["study"](x, alias, old=old, **flags)
                same(result, e["study"](x, alias, **flags), (alias, scope, "重现"))
                old = result
                record = result["rows"]["FG-01/A"]["dep66"]["input"]
                doc = e["book_document"](x, alias, **flags)
                fingerprint = sha256(json.dumps(doc, sort_keys=True, ensure_ascii=False,
                                                separators=(",", ":")).encode("utf-8")).hexdigest()
                same(record, f"Recording/{alias}-{fingerprint}@1", "字节身份")
                same(doc["members"], ["FG-01/A"] if scope == "one" else [
                    r["match"] + "/" + r["opportunity"] for r in rows], "原件成员")
                same(doc["entries"], [{"selector": ["G1", "standard", "outer",
                     "*" if scope == "all" else "FG-01/A"], "additional_ms": x}], "例外适用格")
                content = (alias, x, scope)
                if inputs.setdefault(record, content) != content:
                    raise AssertionError(("书号错指", record, content))
                identity[content] = record
                qualified = []
                for row in rows:
                    key = row["match"] + "/" + row["opportunity"]
                    fact = result["rows"][key]
                    hit = key == "FG-01/A" or scope == "all"
                    margin = -1000 * int(row["ready_rel_s"]) - t - hit * x
                    same([fact["dep66"]["hits"], fact["margin_ms"], fact["eligible"],
                          fact["dep66"]["input"] == record],
                         [int(hit), margin, margin >= 0, hit or scope == "shared"], key)
                    if hit or scope == "shared":
                        same(fact["dep66"]["source_digest"], fingerprint, key + " 66 扫描凭据")
                    if margin >= 0 and row["adopt"] != "unknown":
                        qualified.append((row["match"], row["adopt"]))
                positive = [g for g, mark in qualified if mark == "yes"]
                same([result["adopt"], result["occurrence"]],
                     [[len(positive), len(qualified)], [len(set(positive)), len({g for g, _ in qualified})]],
                     content)
    same(len(set(identity.values())), 39, "内容和范围变更")
    print("补丁 39 组，书号、成员、依赖、作用域和临界值")


def printed_book(e, raw):
    """逐列比较手册内六个旧条件，换首次可动到临界及相邻一毫秒。"""
    paper = (HERE / "12E.md").read_text(encoding="utf-8").splitlines()
    rows = [s.strip("|").split("|") for s in paper if s.startswith("|book")]
    same(len(rows), 6, "手册补丁总行数")
    base = route_values(raw)[1]["G1.outer"]
    deadline, ready = (raw["match"][k] for k in ("deadline_ms", "ready_ms"))
    old = None
    for fields, (name, extra) in zip(rows, (("bookA", None), ("book0", 0), ("book5999", 5999),
                                           ("bookB", 6000), ("bookC", 6001), ("book7001", 7001))):
        cost = base + (extra or 0)
        last = deadline - cost
        valid = ready <= last
        printed = [fields[0].split("，")[0]] + [int(v.replace("−", "-")) for v in fields[1:5]] + fields[5:]
        same(printed, [name, int(extra is not None), cost, last, last - ready,
                      "4/6" if valid else "4/5", "3/5" if valid else "3/4", "是" if valid else "否"], name)
        for t in (ready, last - 1, last, last + 1, 1510000):
            result = e["study"](extra, name, old=old, ready_ms=t)
            old = result
            v = result["rows"]["FG-01/A"]
            scan = v["dep66"]
            same([v["travel_ms"], v["latest_ms"], v["margin_ms"], v["eligible"], scan["hits"],
                  scan["input"], result["adopt"], result["occurrence"]],
                 [cost, last, last - t, t <= last, int(extra is not None), e["book_ref"](extra, name),
                  [4, 5 + int(t <= last)], [3, 4 + int(t <= last)]], (name, t))
    print("六条勘误表逐列反查，六种目录各五次可动边界演算")


def original_protocol(e):
    """用 V1 原定义和七个原窗独立重算。只准在原任务、同一动作的子窗内重新分类。"""
    definition = (SOURCE / "cases.md").read_text(encoding="utf-8").splitlines()
    if "采用指在安全时段内经外路启动" not in definition[6] or "允许等时" not in definition[6]:
        raise AssertionError("原时段定义不可证")
    if (SOURCE / "opportunities.csv").read_bytes() != (W / "opportunities.csv").read_bytes():
        raise AssertionError("原七窗版本不同")
    with (SOURCE / "opportunities.csv").open(encoding="utf-8", newline="") as src:
        raw = {r["match"] + "/" + r["opportunity"]: r for r in csv.DictReader(src)}
    same(len(raw), 7, "V1 机会")
    for k, data in raw.items():
        cells, = [line.strip("|").split("|") for line in definition if line.startswith("| " + k.replace("/", " / ") + " |")]
        cells = [x.strip().replace("−", "-") for x in cells]
        same([int(cells[1]), int(cells[2]), cells[4], None if cells[5] == "未观测" else int(cells[5])],
             [int(data["ready_rel_s"]), int(data["outer_s"]), {"yes":"是","no":"否","unknown":"未知"}[data["adopt"]],
              int(data["arrive_rel_s"]) if data["arrive_rel_s"] else None], k)
    focus = "FG-02/B"
    same([raw[focus][x] for x in ("ready_rel_s","outer_s","adopt","arrive_rel_s","reason")],
         ["-46", "42", "yes", "3", "interrupted"], "原表的时段与反例")
    for start, pause, valid in ((-43, 4, True), (-42, 3, True), (-41, 2, False)):
        same([start + pause + 42, -46 <= start <= -42], [3, valid], "同为晚到，V1 标签不同")

    def tally(expected, labels, game=False):
        yes = sorted(k for k,v in labels.items() if v == "yes")
        no = sorted(k for k,v in labels.items() if v == "no")
        unknown = sorted(k for k,v in labels.items() if v == "unknown")
        n = len(labels)
        names = (("present", "known", "unknown_games", "occurrence", "game_bounds") if game
                 else ("selected", "choices", "unknown", "adopt", "bounds"))
        bounds = [[len(yes), n], [n - len(no), n]] if n else None
        same([expected[k] for k in names],
             [yes, sorted(yes + no), unknown, [len(yes), n - len(unknown)], bounds], names)
        if not game:
            games = defaultdict(list)
            for key, label in labels.items():
                games[raw[key]["match"]].append(label)
            combined = {g: "yes" if "yes" in xs else ("no" if set(xs) == {"no"} else "unknown")
                        for g, xs in games.items()}
            tally(expected, combined, True)
            late = [k for k in yes if raw[k]["arrive_rel_s"] and int(raw[k]["arrive_rel_s"]) > 0]
            same(expected["counter"], late, "资格、分类和实到须分开")

    def try_case(ms, **kw):
        out = e["rejudge"](ms, **kw)
        frozen, revised = {}, {}
        for k, r in raw.items():
            v = out["rows"][k]
            delta = ms if kw.get("all_windows", True) or k == "FG-01/A" else 0
            l = int(r["ready_rel_s"]) * 1000
            old = -int(r["outer_s"]) * 1000
            right = old - delta
            eligible = l <= right
            backed = kw.get("protocol", True) and k not in kw.get("withdrawn", ())
            original = r["adopt"] if backed else "unknown"
            choice = original
            point = None if k in kw.get("revoked", ()) else kw.get("exact", {}).get(k)
            if original == "yes" and delta:
                choice = "unknown" if point is None else ("yes" if l <= point <= right else "no")
            if eligible:
                frozen[k] = original
                revised[k] = choice
            observed = int(r["arrive_rel_s"]) * 1000 if r["arrive_rel_s"] else None
            same([v["eligible"], v["original"], v["timely"], v["original_window"], v["window"],
                  v["margin_ms"], v["arrived_rel_ms"]],
                 [eligible, original, choice if eligible else None, [l, old], [l, right] if eligible else None,
                  right - l, observed], (k, ms, kw))
            reads = v["reads"]
            edge = reads["frozen"]
            same([edge["purpose"], edge["window"], bool(edge["protocol"]), edge["role"]],
                 ["frozen", [l, old + 1], backed, "原始" if backed else "权限"], "固定 V1 分类")
            same(reads["qualification"]["hits"], int(kw.get("all_windows", True) or k == "FG-01/A"),
                 "按作用域查规则")
            if eligible:
                fresh = reads["revised"]
                same([fresh["purpose"], fresh["window"], fresh["point_ms"], edge["fingerprint"] in fresh["selector"]],
                     ["revised", [l, right + 1], None, True], "缩窗引用原标记，不能把原时刻写成新窗内命中")
                if original == "yes":
                    extra = reads["supplement"]
                    same([extra["window"], extra["point_ms"], extra["fingerprint"] in fresh["selector"]],
                         [[l, old + 1], point, True], "精确补证仍查原始窗")
                    if k in kw.get("revoked", ()):
                        same(extra["role"], "权限", "撤去独立点")
                    else:
                        same(extra["hits"], int(point is not None), "空查和实证")
            else:
                same(reads["revised"], None, "无新机会不造启程查询")
        tally(out["frozen"], frozen)
        tally(out["revised"], revised)
        return out

    thresholds = sorted({0, 1, 5999} | {(-int(r["ready_rel_s"]) - int(r["outer_s"])) * 1000 + n
                                       for r in raw.values() for n in (-1, 0, 1)})
    for ms in thresholds:
        for whole, shared in ((False, False), (False, True), (True, False)):
            try_case(ms, all_windows=whole, shared=shared)
    for extra in (0, 1, 4000, 6001, 7001):
        try_case(extra, protocol=False)
        try_case(extra, withdrawn=[focus])
        try_case(extra, withdrawn=["FG-02/A"])
    seed = try_case(1)
    early = try_case(1, exact={focus:-43000})
    late = try_case(1, exact={focus:-42000})
    blocked = try_case(1, exact={focus:-43000}, revoked=[focus])
    for at in (-46000, -42002, -42001, -42000):
        checked = try_case(1, exact={focus:at, "FG-02/A":-42000})
        verdict = checked["revised"]
        same(["FG-02" in verdict["known"], "FG-02" in verdict["present"]], [True, at <= -42001],
             "同局两窗均有点证，含等判及时")
    for result, mark in ((early, "yes"), (late, "no"), (blocked, "unknown")):
        same(result["rows"][focus]["timely"], mark, "一毫秒翻转")
        same(result["frozen"], seed["frozen"], "原窗计数与原依据不变")
        diff = [k for k in raw if result["revised"]["dependencies"][k] != seed["revised"]["dependencies"][k]]
        same(diff, [focus], "补证只改相应新窗依赖")
    for step in (1, 6001):
        for bad in (dict(exact={focus:-46001}), dict(exact={focus:-41000}), dict(exact={focus:True}),
                    dict(exact={"FG-06/A":-43000}), dict(exact={"FG-01/A":-43000}),
                    dict(exact={"FG-99/A":-43000}), dict(exact={focus:-43000}, protocol=False),
                    dict(exact={focus:-43000}, withdrawn=[focus])):
            try:
                e["rejudge"](step, **bad)
            except ValueError:
                continue
            raise AssertionError(("冲突补证被误用", step, bad))
    lost = try_case(6001, exact={focus:-43000})["rows"][focus]
    same([lost["exact_ms"], lost["reads"]["revised"]], [None, None], "失格仍验原窗，禁止带入新窗")
    print("按 V1 独立重切和换窗", len(thresholds), "个增时值、三种作用范围，另验错窗、补点和撤销")


def graph_counter(e, f, main):
    req = main[3]["request"]
    out, ticket = f["invoke"](req)
    edge = f["read66"](req, out, receipt=ticket)["counter_scan"]
    same([edge["selector"], edge["source"], edge["protocol_line"], edge["case_line"], edge["locator"]],
         [["FG-02/B","same-outer-start"], "opportunities.csv#4", "cases.md#7", "cases.md#13",
          "case/FG-02/B"], "由 66 查原定义与原行")
    same(edge["outcome"], {"clock":"relative-D-ms", "point_ms":3000, "reason":"interrupted"}, "实到与受阻")
    same(edge["choice"], e["rejudge"]()["rows"]["FG-02/B"]["reads"]["frozen"], "图谱用原时段分类")
    same([edge["choice"]["protocol_locator"], edge["choice"]["locator"]],
         ["cases.md#7", "opportunities.csv#4:adopt"], "取定义和原分类的位置")
    same([edge["choice"]["point_ms"], edge["choice"]["window"]], [None, [-46000,-41999]],
         "禁止给反例补写未知实启")
    for cause in ("hidden", "no_protocol", "no_choice", "no_arrival", "no_task"):
        env = "counter_" + cause
        omitted, proof = f["invoke"](req, env)
        links(req, omitted)
        kept = {k: v for k,v in out["data"]["facts"].items() if k != "counter"}
        same(omitted["data"]["facts"], kept, "独立规则保留")
        record = f["read66"](req, omitted, env, receipt=proof)
        same(record["counter_scan"], None, "不引用失效反例")
        if any(p["locator"] == "case/FG-02/B" for p in record["proof"]):
            raise AssertionError(("残留反证", env))
    print("图谱原反例回读 V1，五种失效保留独立规则")


def resolve(root, pointer):
    if not pointer.startswith("/"):
        raise AssertionError(pointer)
    for name in pointer[1:].split("/"):
        key = name.replace("~1", "/").replace("~0", "~")
        if isinstance(root, list):
            if str(int(key)) != key or int(key) < 0:
                raise AssertionError(pointer)
            key = int(key)
        root = root[key]
    return root


def outputs(obj, path):
    if isinstance(obj, dict) and set(obj) not in ({"kind", "id", "revision"}, {"value", "unit", "step"}):
        for key, val in obj.items():
            yield from outputs(val, path + "/" + key)
    elif isinstance(obj, list) and not path.endswith("_ms"):
        for index, val in enumerate(obj):
            yield from outputs(val, path + "/" + str(index))
    else:
        yield path


def links(req, ans):
    """从每个应答字段回到 65 和参数。拒绝回复没有隐含数据。"""
    if ans["status"] in ("unavailable", "refresh_scope", "invalid_request"):
        same(ans, {"schema": 1, "request": req["request"], "status": ans["status"]}, "只回三键")
        return Counter(reject=1)
    # W/contracts §70。只把逐项检查结果与普通 gap 归入同一类。业务值一律回查 65。
    if "items" in ans["data"]:
        items=ans["data"]["items"]
        same(type(items) is list and bool(items),True,"非空检查明细")
        for issue in items:
            same(sorted(issue),["field","gaps","status"],"检查明细不得夹带业务值")
            same(issue["status"] in ("unverified","conflict"),True,"实读问题")
            same(isinstance(issue["field"],str) and bool(issue["field"]),True,"精确字段")
            gaps=issue["gaps"]
            same(isinstance(gaps,list) and bool(gaps) and
                 all(isinstance(g,str) and bool(g) for g in gaps),True,"非空原因")
    leaves = set(outputs({k: v for k, v in ans["data"].items()
                          if k not in ("limitations", "gap", "items")}, "/data"))
    seen = set()
    n = Counter(answer=1, evidence=len(ans["proof"]))
    for p in ans["proof"]:
        if not p["supports"] or p["ref"]["kind"] != "Evidence" or not 0 <= p["side"] < len(ans["scopes"]):
            raise AssertionError(p)
        for path in p["supports"]:
            resolve(ans, path)
            seen.add(path)
            n["supports"] += 1
    same(sorted(seen), sorted(leaves), req["request"] + " 字段和依据双向")
    for path, params in ans.get("parameters", {}).items():
        if path not in seen or not params:
            raise AssertionError(path)
        for param in params:
            resolve(req, param)
            n["parameters"] += 1
    return n


def research(f):
    trial = load(HERE / "resume.json")
    call = f["resume_reply"]
    original = trial["request"]
    same(call(deepcopy(original)), trial["expect"], "完整续排")
    count = 0
    for slots in (1, 2):
        for at in (0, 5000, 11999, 12000):
            for p in sorted({0, min(11999, at), min(1999, at), min(2000, at)}) + [None]:
                req = deepcopy(original)
                context = req["query"]["context"]
                s = context["state"]
                context["at_ms"] = s["running"]["checked_ms"] = at
                s["facilities"] = s["facilities"][:slots]
                s["running"]["progress_ms"] = p
                req["request"] = "plan-" + str(count)
                ans = call(req)
                work = range(min(at + 1, 12000)) if p is None else [p]
                ends = [at + (12000 - x) + (50000 if slots == 1 else 30000) for x in work]
                low, high = min(ends), max(ends)
                result = {"route": "B+C", "feasible": True if high <= 45000 else False if low > 45000 else None,
                          "remaining_ms": [low - at, high - at], "finish_ms": [low, high],
                          "margin_ms": [45000 - high, 45000 - low],
                          "due": {u: dict(value=v, step=1, unit=u) for u, v in (("food", 50), ("gold", 60))}}
                data = {"hypothesis": result}
                if p is None:
                    data["gap"] = "progress_ms"
                same([ans["status"], ans["data"]], ["unverified" if p is None else "ok", data], req["request"])
                links(req, ans)
                count += 1
    req = deepcopy(original)
    state = req["query"]["context"]["state"]
    state.update(food=49, gold=59)
    short = call(req)
    links(req, short)
    hyp = short["data"]["hypothesis"]
    same([sorted(hyp), hyp["feasible"], hyp["shortage"]],
         [["due", "feasible", "route", "shortage"], False,
          {u: dict(value=1, step=1, unit=u) for u in ("food", "gold")}], "不足不得推完工")
    for key, val in (("generation", True), ("checked_ms", 4999), ("progress_ms", 5001),
                     ("progress_ms", False), ("slot", 2), ("paid", {"food": 40, "gold": False})):
        bad = deepcopy(req)
        bad["query"]["context"]["state"]["running"][key] = val
        same(call(bad), dict(schema=1, request=req["request"], status="invalid_request"), key)
    print("续排", count, "组含边界和未知进度，另查缺两种资源及六处错填")


def messages(f):
    """服务只接收独立环境和请求，调用后才比对旧题全响应。"""
    main, ports = load(W / "requests.json"), load(W / "ports.json")
    expected_ops = ["wiki", "diff", "match", "graph", "review", "war"]
    same([x["request"]["op"] for x in main], expected_ops, "六端")
    same([x["request"]["request"] for x in ports],
         [letter + str(j) for letter, n in zip("htsdm", (6, 4, 2, 7, 9))
          for j in range(1, n + 1)] + ["w8", "w9"], "追加题全集")
    results = {}
    for source, rows, counts in (("requests", main, [18, 6, 56, 186, 53]),
                                 ("ports", ports, [28, 2, 77, 144, 31])):
        tally = Counter()
        for row in rows:
            base = row["request"]
            phases = ["success", "degrade", "deny", "recover"] if source == "requests" else ["port"]
            for phase in phases:
                case = row if phase in ("port", "success") else row[phase]
                req = case.get("request", base)
                given = case.get("given", "")
                key = base["request"] + "." + phase
                result, ticket = f["invoke"](deepcopy(req), given)
                same(f["reply"](deepcopy(req), given), result, key + " 公开消息")
                same(result, case["success"] if phase == "success" else case["expect"], key)
                if "data" in result:
                    rec = f["read66"](req, result, given, receipt=ticket)
                    same([rec["request"], rec["environment"], rec["proof"]],
                         [req, given, result["proof"]], "原调用保留 " + key)
                tally += links(req, result)
                results[key] = result
                # 换请求号，不能借上一份应答。题号与业务身份分离。
                again = dict(req, request="repeat-" + key)
                same(f["reply"](deepcopy(again), given), dict(result, request=again["request"]), key + " 换号")
        same([tally[x] for x in ("answer", "reject", "evidence", "supports", "parameters")], counts, source)
        print(source, dict(tally))
    return main, {p["request"]["request"]: p for p in ports}, results


def regression(f, main, ports):
    """0001 三处阻断重组输入，另查交互与批处理是否同证。"""
    call = f["reply"]
    h = deepcopy(ports["h1"]["request"])
    for kind, before, after in (("UnitType", 7, 10), ("BuildingType", 13, 16)):
        for time, n in ((4999, before), (5000, after)):
            h["query"]["context"].update(at_ms=time)
            h["query"]["context"]["target"]["kind"] = kind
            ans = call(h, "C4")
            same(ans["data"], {"hypothesis": {"damage": dict(value=n, unit="hp", step=1)}}, kind)
            same(sorted(p["ref"]["id"] for p in ans["proof"]),
                 sorted(["attack", "order", "armor" + kind[:-4], "tech"]), kind + " 换证")
    t = deepcopy(ports["t1"]["request"])
    t["query"]["context"]["actor"]["id"] = "b"
    same(call(t, "C1")["data"]["hypothesis"]["shortage"]["value"], 40, "换文明")
    t["query"]["context"]["state"]["gold"] = 100
    same(call(t, "C1")["data"]["hypothesis"]["finish"]["value"], 45000, "补金")
    choice = deepcopy(ports["d7"]["request"])
    for index, (name, relation) in enumerate((("d1", "added"), ("d2", "removed"), ("d5", "renamed"))):
        choice["query"]["focus"] = ports[name]["request"]["query"]["focus"]
        ans = call(choice, ports["d7"]["given"])
        changes = ans["data"]["facts"]["changes"]
        same([r["change"] for r in changes], [relation], name)
        if name in ("d1", "d2"):
            same(changes[0]["left" if name == "d1" else "right"], [], "缺席不造 Ref")
        same([p["ref"]["id"] for p in ans["proof"] if p["ref"]["id"].startswith("pair-")],
             [f"pair-d7-{index}"], "筛选不改变原证")
        links(choice, ans)
    m = deepcopy(ports["m2"]["request"])
    same(call(m, "facts_only")["data"], {"derived": {"M": {"duration": dict(value=42000, unit="ms", step=1)}}},
         "35 未生成")
    m["query"]["tactic"] = ports["m4"]["request"]["query"]["tactic"]
    same(call(m, "facts_only")["status"], "invalid_request", "禁循环")
    batch = deepcopy(ports["m4"]["request"])
    interactive = deepcopy(main[2]["request"])
    for env in ("same_facts", "missing_group_ready", "missing_formation"):
        a, b = call(batch, env), call(interactive, env)
        same({k: v for k, v in a.items() if k not in ("request", "return_key")},
             {k: v for k, v in b.items() if k not in ("request", "return_key")}, env)
        if env != "same_facts":
            same([a["status"], a["proof"], a["data"]], ["unverified", [], {"gap": "group_ready"}], env)
    for item in main:
        r = deepcopy(item["request"])
        r["scopes"][-1]["read_mode"] = "historical"
        r["epoch"] = 6
        same(call(r, "history_denied"), dict(schema=1, request=r["request"], status="unavailable"), "无权优先")
        r["purpose"] = "analysis"
        same(call(r), dict(schema=1, request=r["request"], status="unavailable"), "禁止借内部用途")
    print("旧三项重构、目录焦点回查、编队缺件、六端历史失权与用途")


def structure_cases(f, main, ports):
    """遍历原题全部整数位置，在旧会话或已撤权条件下，布尔不能充当任一整数。"""
    def variants(x, refs=False, path=""):
        if not refs and type(x) is int:
            yield path, True
        if refs and isinstance(x, dict) and set(x) == {"kind", "id", "revision"}:
            yield path, dict(x, id="absent")
        if isinstance(x, (dict, list)):
            for name, part in (x.items() if isinstance(x, dict) else enumerate(x)):
                for where, v in variants(part, refs, path + "/" + str(name)):
                    child = x.copy()
                    child[name] = v
                    yield where, child

    cases = []
    for item in main:
        cases.append((item["request"], ""))
        for mode in ("degrade", "deny", "recover"):
            changed = item[mode]
            cases.append((changed.get("request", item["request"]), changed["given"]))
    cases.extend((item["request"], item["given"]) for item in ports.values())
    cases.append((load(HERE / "resume.json")["request"], "C1-resume"))
    total = absent = 0
    changed_refs = Counter()
    for r, env in cases:
        omitted = deepcopy(r)
        for s in omitted["scopes"]:
            s.update(dict.fromkeys(["build", "ruleset", "data", "event", "config_sha256"]))
        for path, missing in variants(omitted, refs=True):
            for epoch in (7, 6):
                same(f["reply"](dict(missing, epoch=epoch), env),
                     dict(schema=1, request=r["request"], status="unavailable"),
                     ("未知构建仍核显式对象", r["request"], path, epoch))
                absent += 1
        for denied in ("expired_rights", "revoke_object_and_change_epoch"):
            same(f["reply"](dict(r, epoch=6), denied),
                 dict(schema=1, request=r["request"], status="unavailable"), "撤权先于代次")
        for path, bad in variants(dict(r, epoch=6)):
            same(f["reply"](bad, env), dict(schema=1, request=r["request"], status="invalid_request"),
                 (r["request"], env, path))
            total += 1
        for path, bad in variants(dict(r, epoch=6), refs=True):
            # 当前指针所带事件仅校验版次。显式历史事件和其他具名对象都须先证明可读。
            current = path.endswith("/event") and resolve(r, path[:-5] + "read_mode") == "current"
            reason = "refresh_scope" if current else "unavailable"
            if env in ("revoke_object_and_change_epoch", "denied_left_catalog", "explicit_tactic_denied"):
                reason = "unavailable"
            same(f["reply"](bad, env), dict(schema=1, request=r["request"], status=reason),
                 (r["request"], env, path))
            changed_refs[reason] += 1
            if current:
                locate = resolve(bad, path.rsplit("/", 1)[0])
                locate["read_mode"] = "historical"
                same(f["reply"](bad, env), dict(schema=1, request=r["request"], status="unavailable"),
                     (r["request"], env, path, "指定历史记录"))
    print("旧代次逐整数错填", total, "例，另查失权叠加", len(cases) * 2, "例")
    print("逐一替换显式引用", dict(changed_refs), "另核未知构建", absent)


def priority(f, main, ports):
    call = f["reply"]
    missing = ["build", "ruleset", "data", "event", "config_sha256"]
    for item in [ports["m1"], ports["m2"], ports["m3"], ports["m4"], main[2]]:
        req = item["request"]
        r = deepcopy(req)
        for key in missing:
            bad = deepcopy(req)
            bad["scopes"][0][key] = None
            same(call(dict(bad, epoch=6))["status"], "invalid_request", "残缺组合 " + key)
            r["scopes"][0][key] = None
        no_subject = "subject" not in r["scopes"][0]
        for body, state in ((req, "build_missing"), (r, ""), (r, "raw_code_missing")):
            o = call(body, state)
            same(o["status"], "build_required", (r["request"], state))
            same([o["scopes"][0][k] for k in missing], [None] * 5, "未知构建")
            if no_subject or state == "raw_code_missing":
                same([o["data"], o["proof"]], [{"gap": "build"}, []], "不补领队")
            else:
                same(o["data"], {"facts": {"raw": "lead"}}, "原码")
            links(body, o)
        same(call(r, "expired_rights"), dict(schema=1, request=r["request"], status="unavailable"), "撤权")
        same(call(req, item.get("given", ""))["status"], "ok", "重新取得构建")
    for code in ("d1", "d2", "d5"):
        req = deepcopy(ports[code]["request"])
        focus = req["query"]["focus"]
        focus["side"] = 1 - focus["side"]
        for epoch in (6, 7):
            same(call(dict(req, epoch=epoch), ports[code]["given"]),
                 dict(schema=1, request=code, status="unavailable"), "焦点不存在")
    for code in ("t1", "t2", "t3"):
        req = deepcopy(ports[code]["request"])
        state = req["query"]["context"]["state"]
        state["completed"] = [dict(kind="Technology", id="B", revision=1)]
        o = call(req, ports[code]["given"])
        same(o["status"], "conflict", "已知通用先修")
        if code == "t3":
            same(all(k in str(o["data"]) for k in ("actor", "completed")), True, "冲突及独立缺证")
            state["completed"].insert(0, dict(kind="Technology", id="A", revision=1))
            same(call(req, ports[code]["given"])["status"], "unverified", "补前置仍缺文明")
    print("无构建、无主体、五项残缺、显式焦点和缺文明叠加冲突")


def verify_item(item, c, root, raw):
    """由 F 实际消费件沿 66、65、19 反向找 C 原件的母项、许可边与成员。"""
    key = item["key"]
    edges = [c["links66"][x] for x in item["deps"]]
    same(sorted(x["input"] for x in edges if x["role"] == "raw"), sorted(item["e65"]), key + " 66→65")
    same(sorted({x["input"] for x in edges if x["role"] == "rights"}), item["rights"], key + " 许可")
    proof = [c["links65"][x] for x in item["e65"]]
    found = [(c["records19"][p["source"]]["origin"], p["locator"]) for p in proof]
    if key == "G1.U.duration":
        expect = [("alpha", "row/1/1"), ("alpha", "row/3/1"), ("beta", "row/4/1")]
    elif key == "G2.V.duration":
        expect = [("eps", "row/7/1")]
    else:
        build, road, *prop = key.split(".")
        expect = [(root + "." + build + "." + road, f"/layouts/{build}/{road}_u")]
        if not prop:
            expect += [(root + ".R", "/rules/" + x) for x in raw["rules"]]
        same({c["records19"][x["input"]]["origin"] for x in edges if x["role"] == "parent"} == {root},
             True, key + " 母项")
    same(sorted(found), sorted(expect), key + " 原件")
    receipt = item["receipt"]
    same([receipt["subject"], receipt["purpose"], receipt["author"] != receipt["reviewer"],
          bool(receipt["evaluation"] and receipt["manifest"])],
         [item["ref19"], c["purpose"], True, c["purpose"] == "analysis"], key + " 评审")


def turnover(c, d, e, f, raw):
    get, deny = f["published"], e["deny"]
    distance, time = route_values(raw)
    left, right, u, v = "G1.outer", "G2.outer", "G1.U.duration", "G2.V.duration"
    expected = time | {k + ".distance": n for k, n in distance.items()} | {u: 2000, v: 1000}
    missing, stale = {"status": "unavailable"}, {"status": "refresh_scope"}
    with (W / "intake.csv").open(encoding="utf-8", newline="") as source:
        entries = list(csv.DictReader(source))
    # 原始表有同根重传、转译、独立来源和单位错行。直接按仓内原行核实，不能拿导出值自证。
    same(c["sample"]()["intake"], entries, "八次采集输入")
    readings = []
    for row in entries:
        if row["schema"] != "v1" or row["copy_of"]:
            continue
        for part in row["payload"].split("|"):
            ident, field, value, unit = part.split(":")
            if field == "duration":
                ms = int(value) * {"s": 1000, "ms": 1}[unit]
                readings.append([row["build"], ident, row["root"], ms])
    same(readings, [["G1", "U", "alpha", 2000], ["G1", "U", "alpha", 2000],
                    ["G1", "U", "beta", 2000], ["G2", "V", "eps", 1000]], "原行取时长")
    both = {}
    for purpose in ("wiki", "analysis"):
        material = c["sample"]()
        material["purpose"] = purpose
        input_data = c["derive"](material)
        proposals = d["propose"](input_data, "M")
        locked = e["freeze"](input_data, proposals, purpose)
        ok68 = purpose == "analysis"
        decisions = {k: e["order"](body, 7, evaluated=ok68) for k, body in locked.items()}
        view = e["publish"](input_data, proposals, purpose=purpose, evaluated=ok68, decisions=decisions)
        same(sorted(view["items"]), sorted(expected), purpose + " 首批键")
        for key, value in expected.items():
            item = get(view, key, purpose=purpose)["item"]
            same([item["value"], item["unit"]], [value, raw["unit"] if key.endswith(".distance") else "ms"], key)
            verify_item(item, input_data, "M", raw)
            same(get(view, key, purpose="wiki" if ok68 else "analysis"), missing, key + " 跨用途")
        wrong = deepcopy(decisions)
        wrong[left]["epoch"] = 6
        wrong[right]["reviewer"] = "editor"
        del wrong[u]
        hold = e["publish"](input_data, proposals, purpose=purpose, evaluated=ok68, decisions=wrong)
        same(sorted(hold["items"]), sorted(set(expected) - {left, right, u}), "错代、自审、漏签")
        same(get(view, "G1.V.power", purpose=purpose), missing, "同域冲突不发")
        same(get(deny(view, ["actor"], 8), left, epoch=8, purpose=purpose), missing, "撤读者")
        both[purpose] = view
    same(e["snapshot"](purpose="analysis")["items"], {}, "缺 68")
    material = c["sample"]()
    material["purpose"] = "analysis"
    material["grants"]["M.R"]["purposes"] = ["wiki"]
    partial = c["derive"](material)
    restricted = e["publish"](partial, d["propose"](partial, "M"), purpose="analysis", evaluated=True)
    same(sorted(restricted["items"]), sorted(set(expected) - set(time)), "仅规则缺分析许可")
    same(e["project"](restricted)["contrast"], {"delta_u": 16}, "距离差不读规则")
    view = both["wiki"]
    same(e["project"](e["snapshot"]({"pair"}))["contrast"], {}, "撤配对")
    same(e["project"](deny(view, ["pair"], 8))["static"], time, "端点可留")
    cut = deny(view, ["M." + right], 8)
    same(get(cut, right, epoch=7), missing, "撤子件优先")
    same(get(cut, left, epoch=7), stale, "有权换代")
    same(get(cut, left, epoch=8)["item"], view["items"][left], "未撤件沿用")
    same(e["project"](cut)["static"], {k: n for k, n in time.items() if k != right}, "保留三路")
    same(e["project"](cut)["contrast"], {}, "停止差与换距")
    off = deny(cut, ["M"], 9)
    same(sorted(off["items"]), sorted([u, v]), "母件清退")
    same(get(off, left, epoch=9), missing, "母件撤后")
    same(e["observation"](), {k: raw["match"][k] for k in ("started_ms", "arrived_ms", "deadline_ms")},
         "保留合法观察")
    short = e["snapshot"](["M", "I.R"], root="I", epoch=10)
    same(get(short, left, epoch=10), missing, "缺 I 规则")
    same(get(short, left + ".distance", epoch=10)["item"]["value"], 84, "有独立长度证明")
    same(get(deny(view, ["alpha"], 8), u, epoch=8), missing, "先撤投影")
    for key, spent, origin, t in ((u, "alpha", "M", 9), (left, "M", "I", 11)):
        unsigned = e["snapshot"]([spent], root=origin, epoch=t, approved=False)
        same(get(unsigned, key, epoch=t), missing, "独立来源须新签")
        restored = e["snapshot"]([spent], root=origin, epoch=t)
        old, new = view["items"][key], get(restored, key, epoch=t)["item"]
        same([new["value"], new["roots"]], [old["value"], ["I" if key == left else "beta"]], "仅新依据")
        for changed in ("ref19", "event", "decision", "deps", "e65"):
            same(new[changed] != old[changed], True, "同值换件 " + changed)
        for pin in ("ref19", "event"):
            same(get(restored, key, epoch=t, **{pin: old[pin]}), missing, "已撤定位 " + pin)
        same(get(deny(restored, new["roots"], t + 1), key, epoch=t + 1), missing, "再撤")
    print("内部两用途各十项反查，缺件、错批、换件、再撤")
    return both


def times(c, d, e, f):
    """时点分开。测试员直接造许可后让真实上下游走完整教学流程。"""
    observed = Counter()
    for purpose in ("wiki", "analysis"):
        assessed = purpose == "analysis"
        # 即使值、代次与用途都相同，也不能复用另一份原件的配对。
        old = e["snapshot"](purpose=purpose, evaluated=assessed)
        stamp = c["sample"]()
        stamp["purpose"] = purpose
        stamp["stamps"]["M.G2.outer"] = dict(acquired=19, available=22)
        changed = c["derive"](stamp)
        new = e["publish"](changed, d["propose"](changed), purpose=purpose, evaluated=assessed)
        same(new["pair_ref"] != old["pair_ref"], True, "同值换右端")
        same(e["project"](new)["contrast"]["delta_u"], 16, "新批重新核对应")
        same(e["project"](dict(new, pair_ref=old["pair_ref"]))["contrast"], {}, "旧配对混批")
        for origin in ("M", "M.R", "M.G2.outer", "alpha"):
            for first, last, acquired, available, should_sign in (
                (18, 31, 18, 20, True), (19, 31, 18, 20, False),
                (30, 31, 18, 20, False), (10, 30, 18, 20, False),
                (19, 31, 19, 21, True), (30, 32, 30, 31, False)
            ):
                seed = c["sample"]()
                seed["purpose"] = purpose
                seed["grants"][origin]["valid"] = [first, last]
                seed["stamps"][origin] = dict(acquired=acquired, available=available)
                # 重取母件时子件也要在新授权下另取，否则不能推出有效。
                if origin == "M" and acquired != 18:
                    for name in seed["stamps"]:
                        if name.startswith("M."):
                            seed["stamps"][name] = dict(seed["stamps"][origin])
                src = c["derive"](seed)
                proposed = d["propose"](src)
                bodies = e["freeze"](src, proposed, purpose)
                orders = {k: e["order"](body, 7, assessed) for k, body in bodies.items()}
                view = e["publish"](src, proposed, purpose=purpose, evaluated=assessed, decisions=orders)
                read = lambda k, t: f["published"](view, k, use_at=t, purpose=purpose)
                label = (purpose, origin, first, last, acquired, available)
                same(read("G2.V.duration", 30)["status"], "ok", label)
                if origin == "alpha":
                    item = read("G1.U.duration", 30)["item"]
                    same(item["roots"], ["alpha", "beta"] if should_sign else ["beta"], label)
                    if should_sign:
                        same(read("G1.U.duration", last), {"status": "unavailable"}, "已签双根到期")
                else:
                    key = "G2.outer"
                    same(read(key, 30)["status"], "ok" if should_sign else "unavailable", label)
                    same(read(key, last), {"status": "unavailable"}, "右端授权开尾")
                    if should_sign:
                        item = read(key, 30)["item"]
                        anchors = [src["links65"][x] for x in item["e65"]]
                        for evidence in anchors:
                            original = src["records19"][evidence["source"]]
                            if original["origin"] == origin:
                                same([original["acquired"], original["available"], evidence["available_at"]],
                                     [acquired, available, available], label)
                    elif origin == "M.R":
                        same(e["project"](view)["contrast"], {"delta_u": 16}, "无规则只相减")
                observed[purpose] += 1
    print("时点、母子件与重取", dict(observed))


def consumers(e, f, views, main, outputs_by_case, raw):
    """另设合成内审题。固定这六组签出件与六个合法读口的交叉登记。

    工具内键与 W 的局部占位 Ref 不通用。下游出口独立核读者、用途、许可、局内及图谱证据。
    只验证同一基础规则值能否支持这组原题。没有将 W 旧凭据绑定到新签件。
    """
    left, right = "G1.outer", "G2.outer"
    dl, dr = left + ".distance", right + ".distance"
    # w3 含已核主张和反例，另核分析组合。基础距离不替代主张本身。
    needs = {"wiki": ("wiki", [left, dl]), "diff": ("wiki", [dl, dr]),
             "match": ("analysis", [left]), "graph": ("analysis", [dl]),
             "review": ("analysis", [left]), "war": ("analysis", [left, dr])}
    ready = raw["match"]["ready_ms"]
    deadline = raw["match"]["deadline_ms"]

    def check_one(view, req, *, exportable=True):
        op = req["op"]
        domain, fields = needs[op]
        if not exportable or op in ("diff", "war") and not e["has_pair"](view):
            return None
        # 使用独立核准的原定位。即使件值相同，不能从原件直接跳到另一来源的替代件。
        items = {}
        for key in fields:
            original = views[domain]["items"][key]
            result = f["published"](view, key, purpose=domain, epoch=view["epoch"],
                                    ref19=original["ref19"], event=original["event"])
            if result["status"] != "ok":
                return None
            items[key] = result["item"]
        out = f["reply"](deepcopy(req))
        if out["status"] != "ok":
            return None
        data = out["data"]
        if op == "wiki":
            same([data["facts"]["distance"]["value"], data["derived"]["duration"]["value"]],
                 [items[dl]["value"], items[left]["value"]], op)
        elif op == "diff":
            same(data["derived"]["delta"]["value"], items[dr]["value"] - items[dl]["value"], op)
        elif op == "graph":
            same(items[dl]["value"], raw["layouts"]["G1"]["outer_u"], "规则条目")
            same([data["facts"]["requires"][0]["id"], data["facts"]["counter"][0]["id"],
                  next(p["locator"] for p in out["proof"] if p["ref"]["id"] == "counter")],
                 ["outer1", "case2", "case/FG-02/B"], op)
        else:
            limit = deadline - items[left]["value"]
            same(data["facts"]["ready_ms"], ready, op)
            if op == "match":
                same(data["derived"]["L"]["first_slack"]["value"], limit - ready, op)
            elif op == "review":
                same([data["derived"]["latest_ms"], data["derived"]["margin"]["value"]],
                     [limit, limit - ready], op)
            else:
                # 只换右距，余项取左。不可把右侧整组误当换距。
                rules = items[left]["rules"]
                t = ceil(Fraction(1000 * items[dr]["value"], rules["speed_u_per_s"])) + rules["preparation_ms"]
                same([data["derived"]["base_slack"]["value"], data["hypothesis"]["margin"]["value"]],
                     [limit - ready, deadline - ready - t], op)
        return out

    for row in main:
        r = row["request"]
        op, key = r["op"], r["request"] + ".success"
        domain = needs[op][0]
        view = views[domain]
        baseline = outputs_by_case[key]
        same(check_one(view, r), baseline, op + " 已核两层")
        same(check_one(view, r, exportable=False), None, op + " 缺转授")
        same(check_one(view, dict(r, reader="no-grant")), None, op + " 缺读权")
        same(check_one(views["analysis" if domain == "wiki" else "wiki"], r), None, op + " 错内部域")
        for removed in ("M.G2.outer", "pair", "M"):
            affected = removed == "M" or op in ("diff", "war")
            same(check_one(e["deny"](view, [removed], 8), r),
                 None if affected else baseline, op + " 撤 " + removed)
        public = f["reply"](r, "revoke_right")
        same(public, dict(schema=1, request=r["request"], status="unavailable")
             if op in ("diff", "war") else baseline, op + " 右侧撤权")
    print("六端逐一核验内部获准件与独立读者授权，撤右端、撤配对及母件阻断原结论")


def paired_switch(e):
    for revoke in ("b", "h2"):
        txn = e["Switch"]()
        original = {"A": (None, "enable", "a", None), "H": (None, "enable", "h1", None)}
        pair = {"A": (1, "enable", "b", None), "H": (1, "enable", "h2", None)}
        before, after, off = dict(A="a", H="h1"), dict(A="b", H="h2"), dict(A=None, H=None)
        same(txn.apply("start", original, 7, 7), (True, before), "初版")
        same(txn.apply("broken", pair, 7, 7, ready=False), (False, before), "索引未齐")
        same(txn.apply("both", pair, 7, 7), (True, after), "双域就位")
        same(txn.current, dict(A=3, H=3), "跳过失败序号")
        same(txn.apply("broken", pair, 7, 7), (False, after), "迟到刷新")
        txn.epoch = txn.fence = 8
        txn.blocked.add(revoke)
        same(txn.apply("both", pair, 7, 7), (True, off), "旧成功不等于可取")
        same(txn.apply("one", {"H": (3, "rollback", "h1", 1)}, 8, 8)[0], False, "不得半退")
        txn.blocked.remove(revoke)
        same([txn.read(x) for x in ("A", "H")], [None, None], "解封尚未重签")
        new = {"A": (3, "rollback", "a", 1), "H": (3, "rollback", "h1", 1)}
        same(txn.apply("rollback", new, 8, 8), (True, before), "可回到独立双件")
        txn.blocked.add("a")
        same([txn.read(x) for x in ("A", "H")], [None, "h1"], "独立域不牵连")
        for msg in reversed(list(txn.outbox)):
            if msg[0] not in ("start", "both", "rollback"):
                raise AssertionError(("失败不推送", msg))
            same(txn.notify(msg), "ack" if msg[0] == "rollback" else "refresh", msg)
            same(txn.notify(msg), "duplicate", msg)
    print("双域半批、迟到和逆序通知、逐侧失权及重复读取")


def lesson(f, main, ports):
    group = {"host": {"q", "reveal"}, "p": {"q", "reveal"}}
    paper = dict(root="op-1", edition="v", active=True, fragments=["q"], **{"class": list(group)})
    def result(packet):
        return f["class_projection"](group, packet, {"host": set(), "p": set()}, {"x": "v"}, "x")
    same(result(paper), dict(visible=["q"], reveal=True, unseen=True), "许可交集")
    hidden = dict(visible=[], reveal=False, unseen=False)
    same(result(dict(paper, active=False)), hidden, "停用清空")
    group["p"].remove("q")
    same(result(paper), hidden, "一人缺题权")
    search = deepcopy(ports["s1"]["request"])
    for name in ("Evidence", "GameObject"):
        search["query"]["type"] = name
        same(f["reply"](search, "rename_G2")["data"]["facts"]["candidates"], [], "合法无词")
    # 独立的课堂列表：时钟只改变可见页，不可改变已锁定的盲答。
    req = dict(main[0]["request"], page_size=1)
    rows = [("a", 3, 4, 5, True), ("b", 1, 2, 3, False), ("c", 4, 5, 7, True), ("d", 3, 4, 6, True)]
    data, cursor = f["page"](rows, req, 3, cutoff=6)
    same(data, ["a"], "第一页")
    same(f["page"](rows, req, 3, cursor, cutoff=6), (["d"], None), "未送达不占位")
    same(f["page"](rows, req, 3, cursor, cutoff=7), "refresh_scope", "截止变化")
    binding = f["frozen"](req, "workspace", 3)
    same(f["reopen"](binding, req, "workspace", 3, "expired_rights"), {"status": "unavailable"}, "回跳重核")
    print("停用题、成员失权、合法空查、换截止续页与回跳")


def travel(f, ports, raw):
    """独立附题，不并入 24+30 的分母。"""
    def ref(kind, name):
        return {"kind": kind, "id": name, "revision": 1}

    for road in ("short", "outer"):
        for clear, status in ((None, "unverified"), (False, "inapplicable"), (True, "ok")):
            state = dict(route=road, terrain=ref("TerrainType", "road"), clear=clear, party=4, same_speed=True)
            context = dict(scenario_mode="hypothetical", actor=ref("UnitType", "courier"),
                           target=ref("Map", "drill"), at_ms=1512000, state=state)
            req = dict(ports["h1"]["request"], request="travel1", ref=ref("GameRule", road + "1"),
                       query=dict(mode="evaluate", field="route.travel_ms", context=context))
            answer = f["reply"](req)
            same(answer["status"], status, "路线附题")
            links(req, answer)
            if clear:
                path = "/data/hypothesis/duration"
                same(resolve(answer, path), dict(value=route_values(raw)[1]["G1." + road], unit="ms", step=1), road)
                same(sorted(p["locator"] for p in answer["proof"]),
                     ["/layouts/G1/" + road + "_u", "/rules", "/teaching/road"], "取路不串证")
                same(answer["parameters"][path], ["/ref", "/query/context"], "前提回查")
            else:
                same("hypothesis" in answer["data"], False, "禁止猜测通行")
    print("附题 travel1 外路与近路各三态")


def catalog_read(a, b, f, main, ports):
    """按术语、模式和规则原件独立设题，不从期望报文拷贝数值。"""
    call = f["reply"]
    for term in ("outer", " 外路 ", "外圈"):
        r = deepcopy(main[0]["request"])
        r["return_to"] = None
        r["query"]["term"] = term
        query = dict(mode="search", term=term, type="GameRule", examples=False)
        search = dict(r, query=query, ref=None)
        candidates = call(search)["data"]["facts"]["candidates"]
        same(candidates, [r["ref"]], term)
        r["ref"] = candidates[0]
        o = call(r)
        same(o["data"]["derived"]["duration"]["value"], 42000, term)
        links(r, o)
        if term == "外圈":
            same(call(r, "alias_revoked")["status"], "unavailable", "别名撤权拒读")
            same(call(search, "alias_revoked")["data"]["facts"]["candidates"], [], "别名撤权不命中")
            same(call(main[0]["request"], "alias_revoked")["status"], "ok", "规范词另查")
    compare = f["term_pair_request"]()
    roster = a["origin"]()["units"]
    roster["edges"].append(["old","new","all"])
    same(a["diff"](roster, None)[0], "conflict", "全册冲突")
    for side, who in enumerate(("u1", "u2")):
        focus = dict(side=side, member=dict(kind="UnitType", id=who, revision=1))
        same(a["diff"](roster, focus)[0], "ok", "独立双向更名仍有据")
    stable, branch = a["parallel_terms"](roster)
    same([stable, branch], ["ok", call(compare)["data"]], "独立点查完整保留原数值及对应")
    for env in ("", "mapping_missing", "revoke_right"):
        out = call(compare, env)
        links(compare, out)
        if env == "revoke_right":
            same(out["status"], "unavailable", "两端之一失权")
            continue
        facts = out["data"]["facts"]
        same([facts["names"], facts["left"]["value"], facts["right"]["value"]],
             [["斥候", "先遣"], 30, 35], "原端点")
        if not env:
            same(out["data"]["derived"], dict(mapping="renamed", delta=dict(value=5, unit="hp", step=1)),
                 "标题和数值分别核实")
        else:
            same([out["status"], out["data"].get("gap"), "derived" in out["data"]],
                 ["unverified", "mapping", False], "缺对应不报差值")
    for missing, remaining, value in (("left", "right", 35), ("right", "left", 30)):
        partial = call(compare, missing + "_missing")
        links(compare, partial)
        same([partial["status"], partial["data"]["gap"], "derived" in partial["data"]],
             ["unverified", "profile", False], "一侧合法缺值")
        same(partial["data"]["facts"], {"names": ["斥候", "先遣"],
             remaining: dict(value=value, unit="hp", step=1)}, "另一端可读，不用零替代")
        same(call(compare)["data"]["derived"]["delta"]["value"], 5, "补件重算")
    for member, mode, players, selected, status, choices in (
        ("coast1", "standard", 2, None, "choose_identity", [("small",80,80,100), ("wide",96,80,160)]),
        ("coast1", "standard", 2, "wide", "ok", [("wide",96,80,160)]),
        ("coast2", "standard", 2, None, "ok", [("small",88,88,120)]),
        ("coast1", "standard", 1, None, "inapplicable", []),
        ("coast1", "custom", 2, None, "ok", [("c1",72,72,0)])
    ):
        req = f["map_request"](member, mode, players, selected)
        out = call(req)
        same(out["status"], status, (member, mode, players, selected))
        same([(x["option"], x["width"], x["height"], x["food"]["value"])
              for x in out["data"]["facts"]["options"]], choices, "配置不串号")
        links(req, out)
        if mode == "custom":
            partial = call(req, "map_food_missing")
            same([partial["status"], partial["data"]["gap"],
                  "food" in partial["data"]["facts"]["options"][0]], ["unverified", "food", False], "不可补值")
            links(req, partial)
            same(call(req, "map_denied"), dict(schema=1, request=req["request"], status="unavailable"), "地图失权")
            same(call(req), out, "地图补件")
    req = b["comparison_request"]()
    for env in ("", "stats_no_hit", "stats_wrong_seat", "stats_missing_civ", "stats_missing_age"):
        out, ticket = f["invoke"](req, env)
        links(req, out)
        facts, hyp = out["data"]["facts"], out["data"]["hypothesis"]
        def vector(x):
            return [x[s][a]["value"] for s in ("unit", "building") for a in ("life", "attack", "armor")]
        same(vector(facts), [40,8,1,180,5,3], "原值")
        same(vector(hyp), [40,10,1,180,7,3], "升级")
        same(hyp["damage"]["value"], 16, "理论伤害")
        same([out["status"], "sample" in facts], ["unverified", False] if env else ["ok", True], env)
        scan = f["read66"](req, out, env, receipt=ticket)["sample_scan"]
        same([scan["hits"], scan["source"]], [0, None] if env else [1, "OBS1"], "获准读与无命中")
        if not env:
            sample = facts["sample"]
            same([sample[x] for x in ("match","seat","at_ms","known_ms","hit")], ["OBS1","P1",5000,5001,True],
                 "独立受控观测")
            same(sample["before"]["value"] - sample["after"]["value"], sample["damage"]["value"], "实收差")
    print("原码、规范词、别名、两端更名和数值，地图 5 种读取与攻防 5 种观测")


def held_answers(c, f):
    """实际人物按统一标识去重。开课资格、锁答、揭晓依次验证。"""
    base, project = f["activity"], f["shared"]
    original = base()
    same(project(original), dict(visible=["q"], unseen=True, reveal=True), "全班两房")
    for receipt in ("a1", "b1"):
        for part in ("evidence", "plan", "confidence"):
            x = base()
            del x["sealed"][receipt][part]
            same(project(x)["reveal"], False, "未锁齐依据、方案和信心")
    for space in ("other", ""):
        same(f["lock_again"](original, space, "b", "alias1", "paper1", "yes"),
             "unavailable", "团队不得相借")
    for room in ("a", "b"):
        for student in original["rooms"][room]:
            x = base()
            del x["locks"][room][student]
            for state in ("reconnected", "early_exit"):
                same(project(dict(x, state=state))["reveal"], False, "漏一人锁答")
    for who in ("host", "amy", "ben"):
        x = base()
        x["users"][who].discard("reveal")
        same(project(x)["reveal"], False, "失揭晓权")
    for account in ("alpha", "alias1"):
        lock = f["lock_again"]
        same(lock(original, "school", "b", account, "paper1", "yes"), "same", "原答不可变")
        same(lock(original, "school", "a", account, "paper1", "no"), "conflict", "跨房改答")
        same(lock(original, "school", "private", account, "paper1", "yes"), "unavailable", "私房抢先看")
    same(original == base(), True, "保留锁答")
    same(sorted(c["exposure"]("bankB/multi")),
         sorted(["bankB/multi", "bankA/q1", "FG-02/B", "FG-02", "series-2",
                 "FG-01/A", "FG-01", "series-1"]), "双根")
    hidden = dict(visible=[], reveal=False, unseen=False)
    for seen in ("FG-02", "FG-02/A", "FG-03/A", "clip-2", "bankB/q9", "bankB/multi", "unknown", None):
        x = base()
        if seen:
            x["seen"]["amy"] = {seen}
        else:
            del x["seen"]["amy"]
        same(project(x), hidden, "已见或不明不能发盲题")
        choice = f["pick"](["op-1", "op-2", "FG-04/A"], ["amy","ben"], x["seen"])
        same(choice, "FG-04/A" if seen not in ("unknown", None) else None, "全班换题")
    print("跨库根、系列、缺历史、两室锁答、同人重连与主持权限")


def receipt_checks(b, f, main, ports):
    """不能将同号同值的两次实际读取替换为其中任一次的给定条件。"""
    read, invoke = f["read66"], f["invoke"]

    def reject(request, out, env, ticket):
        try:
            read(request, out, env, receipt=ticket)
        except ValueError:
            return
        raise AssertionError(("未拦截不实调用", request, env))

    def pair(left, right, e1="", e2=""):
        saved = []
        for req, env in ((left, e1), (right, e2)):
            sent = deepcopy(req)
            answer, ticket = invoke(sent, env)
            same(answer, f["reply"](req, env), "公开消息不含内部证明")
            sent["request"] = "mutated"
            rec = read(req, answer, env, receipt=ticket)
            same([rec["request"], rec["selector"], rec["environment"]], [req, req["query"], env], "原调用")
            reject(req, answer, env, None)
            reject(req, dict(answer, request="mutated"), env, ticket)
            reject(dict(req, epoch=6), answer, env, ticket)
            retry, other = invoke(req, env)
            same(retry, answer, "同题合法重试")
            if other is ticket:
                raise AssertionError("重试复用了旧凭据")
            same(read(req, retry, env, receipt=other)["selector"], rec["selector"], "重试另有实际调用")
            rec["selector"].clear()
            same(read(req, answer, env, receipt=ticket)["selector"], req["query"], "回查副本不得改动原记录")
            saved.append((req, env, answer, ticket))
        same(saved[0][2], saved[1][2], "反例须先证实两份公开响应相同")
        for i in (0, 1):
            req, env, _, _ = saved[i]
            _, _, out, ticket = saved[1-i]
            reject(req, out, env, ticket)

    r1 = ports["h1"]["request"]
    a1, ticket = invoke(r1, "C4")
    reject(dict(ports["h2"]["request"], request=r1["request"]), a1, "C4", ticket)
    req = ports["h5"]["request"]
    other = deepcopy(req)
    other["query"]["context"]["target"] = ports["h2"]["request"]["query"]["context"]["target"]
    pair(req, other, "unknown_input", "unknown_input")
    t = ports["t1"]["request"]
    tighter = deepcopy(t)
    tighter["query"]["context"]["state"]["deadline_ms"] = 44000
    pair(t, tighter, "C1", "C1")
    for mode, x, y in (("standard", 1, 5), ("standard", 3, 4), ("custom", 1, 3)):
        pair(f["map_request"](mode=mode, players=x), f["map_request"](mode=mode, players=y))
    alias = deepcopy(main[0]["request"])
    alias["return_to"] = None
    alias["query"]["term"] = "外圈"
    code = deepcopy(alias)
    code["query"]["term"] = "outer"
    pair(alias, code, "", "alias_revoked")
    pair(code, code, "", "alias_revoked")
    alias_out, past = invoke(alias)
    denied, none = invoke(alias, "alias_revoked")
    same([denied, none], [dict(schema=1, request=alias["request"], status="unavailable"), None], "已撤别名")
    reject(alias, alias_out, "alias_revoked", past)
    reject(alias, denied, "alias_revoked", none)
    same(read(alias, alias_out, "", receipt=past)["hits"], 0, "原始空案例回查不等于现时访问")
    stat = b["comparison_request"]()
    stat["query"]["context"]["state"]["effective_ms"] = 4999
    later = deepcopy(stat)
    later["query"]["context"]["at_ms"] = 5001
    pair(stat, later)
    pair(stat, stat, "", "stats_wider")
    def done(tokens):
        query = deepcopy(ports["t3"]["request"])
        query["query"]["context"]["state"]["completed"] = [f["ref"]("Technology",x) for x in tokens]
        return query
    pair(done("B"), done("ABCD"))
    pair(done("B"), done("B"), "", "route_open")
    pair(done("AD"), done("ABC"))
    print("12 对同值异问或环境，双向拒绝错配，另测异值、无回执、输入变化和合法重试")


def observation_reads(b, f):
    """按课题登记先算受托可读窗，不能按输出命中倒推截止。"""
    count = 0
    for env, name, deadline in (("", "OBS1", 5001), ("stats_early", "OBS1-early", 5001),
                                ("stats_wider", "OBS1-late", 5003), ("stats_different_loss", "OBS1-loss", 5001)):
        for at in (4999, 5000, 5001):
            for effective in (4999, 5000):
                req = b["comparison_request"]()
                req["query"]["context"]["at_ms"] = at
                req["query"]["context"]["state"]["effective_ms"] = effective
                out, ticket = f["invoke"](req, env)
                links(req, out)
                record = f["read66"](req, out, env, receipt=ticket)
                scan = record["sample_scan"]
                hit = at == effective == 5000
                same([scan["window"], scan["point_ms"], scan["cutoff_ms"], scan["hits"], scan["source"],
                      scan["actual_source"], scan["conditions"], scan["cutoff_seq"]],
                     [[at, at + 1], at, deadline, int(hit), name if hit else None, name, env, 3],
                     (env, at, effective))
                same(["sample" in out["data"]["facts"], "sample" in record], [hit, hit], "空查不可伪造观测")
                if hit:
                    witness = record["sample"]
                    same([witness["purpose"], witness["match"], witness["seat"]], ["match", "OBS1", "P1"], "独立实验")
                    if not ((witness["at_ms"], witness["event_seq"]) <=
                            (witness["known_ms"], witness["known_seq"]) <=
                            (witness["cutoff_ms"], witness["cutoff_seq"])):
                        raise AssertionError(witness)
                count += 1
    base = b["comparison_request"]()
    none, ticket = f["invoke"](base, "stats_no_match_grant")
    rec = f["read66"](base, none, "stats_no_match_grant", receipt=ticket)
    same(["sample" in rec, rec["sample_scan"]], [False, None], "无权未扫描")
    for env in ("stats_revoked", "stats_hit_revoked"):
        denied, ticket = f["invoke"](base, env)
        same([denied, ticket], [dict(schema=1, request=base["request"], status="unavailable"), None], "直接撤权")
    print("独立样本", count, "组命中与空查，时段、截止、可知序、撤权")


def unavailable_first(f, main, ports):
    """未知构建不免除显式成员、原词和来处读权。含合法入口的正对照。"""
    tech = deepcopy(ports["s2"]["request"])
    tech["ref"], = f["reply"](tech)["data"]["facts"]["candidates"]
    tech["query"].update(mode="entry", field="definition")
    alias = deepcopy(main[0]["request"])
    alias["query"]["term"] = "外圈"
    alias["return_to"] = None
    back = deepcopy(main[0]["request"])
    back["return_to"]["query"] = "外圈"
    nulls = dict.fromkeys(["build", "ruleset", "data", "event", "config_sha256"])
    for full, env in ((tech, "hidden_tech"), (alias, "alias_revoked"), (back, "alias_revoked"),
                      (f["map_request"](), "map_denied"), (f["map_request"](mode="custom"), "map_denied")):
        for unset in (True, False):
            scoped = deepcopy(full)
            if unset:
                scoped["scopes"][0].update(nulls)
            for epoch in (6, 7):
                r = dict(scoped, epoch=epoch)
                denial = dict(schema=1, request=r["request"], status="unavailable")
                changed = deepcopy(r)
                changed["ref"]["revision"] = 999
                for req, when in ((changed, ""), (r, env), (r, "expired_rights")):
                    out, ticket = f["invoke"](req, when)
                    same([out, ticket], [denial, None], ("显式点查拒绝", r["request"], unset, epoch, when))
                if back == full:
                    unknown = deepcopy(r)
                    unknown["return_to"]["ref"]["id"] = "absent"
                    same(f["reply"](unknown), denial, "来处拒绝")
                ok = f["reply"](r)
                if epoch == 6:
                    same(ok, dict(denial, status="refresh_scope"), "合法入口过期")
                elif unset:
                    same([ok["status"], ok["data"], ok["proof"]], ["build_required", {"gap":"build"}, []],
                         "合法入口未知构建")
                elif ok["status"] not in ("ok", "choose_identity"):
                    raise AssertionError(("合法入口", r, ok))
    print("隐藏成员、地图修订、别名、回位及合法入口，交叉核构建与代次")


def roundtrip(f, raw):
    """独立查 65、66、原词和原位，复做同例的四种合法拼写。"""
    call = f["reply"]
    rule = dict(kind="GameRule", id="outer1", revision=1)
    example = dict(kind="Case", id="case1", revision=1)
    times = raw["match"]["ready_ms"]
    stamps = set()
    for word in ("outer", "外圈", "外路", " 外路 "):
        originals = []
        sample = f["case_messages"](word, receipts=originals)
        replies, receipts = [], {}
        same(len(sample), 11, "往返总步数")
        for i, row in enumerate(sample):
            req, env = row["request"], row["given"]
            expect = "unavailable" if i in (4, 5) else "refresh_scope" if i == 10 else "ok"
            out, ticket = f["invoke"](deepcopy(req), env)
            same(out["status"], expect, (word, i))
            links(req, out)
            same(out, row["expect"], "消息重取")
            replies.append(out)
            if expect == "ok":
                rec = f["read66"](req, out, env, receipt=ticket)
                original = f["read66"](req, row["expect"], env, receipt=originals[i])
                same([original["request"], original["environment"], original["proof"]],
                     [req, env, out["proof"]], "初次生成有独立读边")
                same([rec["request"], rec["selector"], rec["proof"]], [req, req["query"], out["proof"]], "66")
                receipts[i] = rec
            else:
                same([originals[i], ticket], [None, None], "拒绝或刷新无可转授依据")
            same(call(req, "expired_rights"), dict(schema=1, request=req["request"], status="unavailable"),
                 "任一步完全失权")
        if word == "外圈":
            same(sample, load(HERE / "12F-cases.json"), "对照件")
        for i, epoch in ((0, 7), (6, 9)):
            found, opened, viewed, back = replies[i:i+4]
            req = sample[i+1]["request"]
            token = opened["return_key"]
            same([found["data"]["facts"]["candidates"], opened["ref"], opened["data"]["cases"],
                  opened["epoch"], receipts[i+1]["hits"]], [[rule], rule, [example], epoch, 1], "有权非空")
            if not token or token in stamps:
                raise AssertionError(("词或批次混用", word, epoch))
            stamps.add(token)
            case = sample[i+2]["request"]
            same([case["ref"], case["query"]["origin"], case["scopes"][0]["match_id"],
                  viewed["return_key"], receipts[i+2]["original"], receipts[i+3]["original"]],
                 [example, token, raw["match"]["id"], token, req, req], "入口回查")
            same(viewed["data"]["facts"], dict(window="FG-01/A", rule=rule, generation=2,
                 subject=dict(kind="GameObject", id="lead", revision=1), at_ms=times, ready_ms=times,
                 map=dict(kind="MatchMap", id="map1", revision=1)), "仅取盲窗内事实")
            same([back["data"], back["proof"], back["scopes"], back["position"]],
                 [opened["data"], opened["proof"], opened["scopes"], dict(module="wiki", ref=rule, query=word,
                  filters=dict(type=None), sort="code,ref", last=None, field="duration", scroll=13)], "原词原位")
            env = sample[i+2]["given"]
            for field, val in (("association", "FG-02/B"), ("rule", dict(rule, id="outer2")),
                               ("origin", "opaque-0")):
                bad = deepcopy(case)
                bad["query"][field] = val
                same(call(bad, env), dict(schema=1, request=case["request"], status="unavailable"), "错关联")
            for j in (i+2, i+3):
                bad = deepcopy(sample[j]["request"])
                other = f["scope"](2, j == i+2)
                bad["scopes"][0].update({key: other[key] for key in
                                          ("build","ruleset","data","event","config_sha256")})
                same(call(bad, env)["status"], "refresh_scope", "同登记来源，仅换发布组合")
                bad["scopes"] = [other]
                want = "refresh_scope" if j == i+2 else "unavailable"
                same(f["invoke"](bad, env), (dict(schema=1, request=bad["request"],status=want), None),
                     "实例仍在 fg1，回位词条 outer1 未登记在 layout2")
            unique = dict(req, request=req["request"] + "-second")
            fresh = call(unique, env)["return_key"]
            if not fresh or fresh in stamps:
                raise AssertionError("同词异次打开的回位登记混用")
            stamps.add(fresh)
            for j, field in ((i+2,"origin"), (i+3,"key")):
                next_req = deepcopy(sample[j]["request"])
                next_req["query"][field] = fresh
                answer, cert = f["invoke"](next_req, env)
                links(next_req, answer)
                same(f["read66"](next_req, answer, env, receipt=cert)["original"], unique, "按实际登记回位")
    print("原词四式各 11 步，词条到盲窗再回原位及恢复，逐条查 65 和 66")


def side_matrix(b, f, main, ports):
    """只换发起侧的来源或配置。无登记先于刷新、补版和计算，检索不要求预知成员。"""
    books = [f["scope"](1), f["scope"](2), f["map_scope"](), f["scope"](1, True)]
    source = {s["source"]["id"]: s for s in books}
    same(sorted(source), ["fg1", "layout1", "layout2", "layoutC1"], "合成来源目录")
    nulls = dict.fromkeys(["build", "ruleset", "data", "event", "config_sha256"])
    travel = deepcopy(ports["h1"]["request"])
    travel.update(request="travel1", ref=f["ref"]("GameRule", "outer1"),
                  query=dict(mode="evaluate", field="route.travel_ms",
                    context=dict(scenario_mode="hypothetical", actor=f["ref"]("UnitType", "courier"),
                     target=f["ref"]("Map", "drill"), at_ms=1512000, state=dict(route="outer",
                     terrain=f["ref"]("TerrainType", "road"), clear=True, party=4, same_speed=True))))
    selected = deepcopy(ports["s2"]["request"])
    selected["ref"] = f["ref"]("Technology", "t1")
    selected["query"].update(mode="entry", field="definition")
    extra = [load(HERE/"resume.json")["request"], b["comparison_request"](), f["term_pair_request"](),
             travel, selected, f["map_request"](), f["map_request"](mode="custom")]
    cases = [(x["request"], "") for x in main] + [(r, "") for r in extra]
    cases += [(x["request"], x["given"]) for name, x in ports.items() if name not in ("s1", "s2", "m7", "d6")]
    cases += [(x["request"], x["given"]) for x in f["case_messages"]()[1:4]]
    counts = Counter()
    shifted = 0
    for body, env in cases:
        field = body["query"].get("field")
        before = f["reply"](body, env)
        if "data" not in before:
            raise AssertionError(("先确认原题有权可取", body["request"], before))
        for side, original in enumerate(body["scopes"]):
            registered = original["source"]["id"]
            remote = source["layout1" if registered == "layout2" else "layout2"]
            changed = deepcopy(body)
            changed["scopes"][side].update({field: remote[field] for field in nulls})
            refresh = dict(schema=1, request=body["request"], status="refresh_scope")
            same(f["invoke"](changed, env), (refresh,None), "已登记但发布组合错位")
            changed = deepcopy(body)
            changed["scopes"][side]["source_sha256"] = "e" * 64
            same(f["invoke"](changed, env), (refresh,None), "已登记但摘要不一致")
            changed["scopes"][side]["source"]["revision"] = 999
            refusal = dict(schema=1, request=body["request"], status="unavailable")
            same(f["invoke"](changed, env), (refusal,None), "原件修订不存在先拒绝")
            shifted += 3
            for alt in source:
                for present in (True, False):
                    for epoch in (body["epoch"], 6):
                        for has_locator in ((True, False) if body["return_to"] else (False,)):
                            x = deepcopy(body)
                            x["epoch"] = epoch
                            if not has_locator:
                                x["return_to"] = None
                            where = x["scopes"][side]
                            for key in ("source","source_sha256"):
                                where[key] = deepcopy(source[alt][key])
                            if not present:
                                where.update(nulls)
                            accessible = alt == registered
                            other_mode = field == "map.options" and alt in ("layoutC1", "layout1")
                            if not accessible and not other_mode:
                                status = "unavailable"
                            elif not accessible or epoch == 6:
                                status = "refresh_scope"
                            else:
                                status = before["status"] if present else "build_required"
                            result, ticket = f["invoke"](x, env)
                            path = (body["request"], side, alt, present, epoch, has_locator)
                            same(result["status"], status, path)
                            counts[status] += 1
                            if status in ("unavailable","refresh_scope"):
                                same([result,ticket], [dict(schema=1, request=x["request"],status=status),None], path)
                            else:
                                edge = f["read66"](x, result, env, receipt=ticket)
                                same([edge["request"],edge["inputs"]],[x,result["scopes"]], path)
                                if status == "build_required":
                                    same("route_scan" in edge and edge["route_scan"] is not None, False, path)
                                    same("hypothesis" in result["data"], False, path)
        denied = dict(schema=1, request=body["request"], status="unavailable")
        same(f["reply"](body, "expired_rights"), denied, "失权拒读")
        same(f["reply"](body, env), before, "原来源恢复")
    for name in ("layout1","layoutC1","layout2"):
        req = dict(ports["s2"]["request"], scopes=[deepcopy(source[name])])
        out, ticket = f["invoke"](req)
        evidence = f["read66"](req, out, receipt=ticket)
        same([out["status"], evidence["hits"], out["data"]["facts"]["candidates"]],
             ["ok", int(name=="layout2"), [selected["ref"]] if name=="layout2" else []], "先检索，不预设条目")
        req["scopes"][0].update(nulls)
        same(f["reply"](req)["status"], "build_required", "合法目录尚缺构建")
    print("逐侧查来源登记", len(cases), "题，另核诚实空查和重新取权", dict(counts))
    print("逐侧查配置、摘要和来源修订", shifted)


def route_oracle(actor, completed, at, limit, free, food, gold, covered):
    """不沿用 B 的排列求解。由最早可用槽推导 A 和余下两件的完工闭式。"""
    done = set(completed)
    missing_a = "A" not in done and bool(done & {"B","C"})
    candidates = {}
    for civ in ([actor] if actor else ["a","b"]):
        if missing_a or (civ == "a" and "D" in done) or (civ == "b" and {"B","C"} <= done):
            continue
        slots = sorted(max(t, at) for t in free)
        if civ == "b":
            need = (0, 0 if "D" in done else 100)
            end = at if "D" in done else slots[0] + 45000
        else:
            need = (40 * ("A" not in done) + 50 * ("B" not in done), 60 * ("C" not in done))
            if "A" not in done:
                slots[0] += 12000
                if len(slots) == 2:
                    slots[1] = max(slots)
            pending = sorted([cost for job, cost in (("B",20000), ("C",30000)) if job not in done])
            end = at if not pending else slots[0] + sum(pending)
            if len(slots) == len(pending) == 2:
                # 最长者先开始。第二槽太晚则沿同一槽顺排即可。
                end = min(end, max(slots[0] + pending[1], slots[1] + pending[0]))
        shortage = [dict(value=due-money, unit=unit, step=1) for due, money, unit in
                    zip(need, (food,gold), ("food","gold")) if due > money]
        candidates[civ] = (end, shortage, limit is not None and end > limit)

    if missing_a or (not candidates and (covered or actor)):
        data = dict(gap="completed")
        if actor is None:
            data["limitations"] = ["actor"]
        return "conflict", data, candidates
    if actor:
        end, shortage, late = candidates[actor]
        hyp = {"feasible": not shortage and not late}
        if shortage:
            hyp["shortage"] = shortage[0] if len(shortage)==1 else shortage
            if late:
                hyp["within_deadline"] = False
        else:
            hyp.update(route="B+C" if actor=="a" else "D", finish=dict(value=end-at, unit="ms", step=1))
        return "ok", dict(hypothesis=hyp), candidates
    data = dict(gap="actor")
    if covered and candidates and all(loss or late for _,loss,late in candidates.values()):
        hyp = {"feasible": False}
        if all(loss for _,loss,_ in candidates.values()):
            hyp["affordable"] = False
        if all(late for _,_,late in candidates.values()):
            hyp["within_deadline"] = False
        data["hypothesis"] = hyp
    return "unverified", data, candidates


def route_bindings(scan, key, candidates, reply, ctx, sources):
    actor, completed, at, limit, free, food, gold, env = key
    selected = [actor] if actor else ["a","b"]
    covered = env != "route_open"
    post = {"B":["A"], "C":["A"], "A":[], "D":[]}
    missing = {job:["A"] for job in completed if job in "BC" and "A" not in completed}
    same([scan["selector"], scan["conditions"], scan["age"], scan["completed"]], [ctx, env, "early", list(completed)], key)
    same([scan["catalog_complete"], scan["exhaustive"], scan["membership"]["selected"],
          scan["common_checked"], scan["common_missing"]],
         [covered, covered or actor is not None, selected, {n:post[n] for n in completed}, missing], key)
    paths = scan["candidates"]
    decision = scan["decision"]
    same(sorted(paths), selected, "被检验的文明")
    same([decision["compatible"], decision["excluded"]],
         [sorted(candidates), sorted(set(selected)-set(candidates))], "实际排除")
    base = {"tech-common", "route-catalog" if covered else "route-open"}
    for civ in selected:
        base.add("tech-" + civ)
        item = paths[civ]
        reasons = ["missing_prerequisite"] if missing else []
        if civ == "a" and "D" in completed:
            reasons.append("forbidden_D")
        if civ == "b" and set("BC") <= set(completed):
            reasons.append("exclusive_BC")
        same(sorted(item["reasons"]), sorted(reasons), key)
        if reasons:
            same(any(x in item for x in ("finish_ms", "due", "timeline","feasible")), False, "先修不成立不排程")
            continue
        base.update({"slots", "work-cost", "route-" + civ})
        end, shortage, late = candidates[civ]
        if civ == "a":
            due = dict(food=40*("A" not in completed)+50*("B" not in completed), gold=60*("C" not in completed))
        else:
            due = dict(food=0, gold=100*("D" not in completed))
        same([item["finish_ms"],item["within_deadline"],item["affordable"],item["feasible"],item["due"]],
             [end, None if limit is None else not late, not shortage, not shortage and not late, due], key)
        tasks = set("ABC" if civ=="a" else "D") - set(completed)
        same(sorted(item["missing"]), sorted(tasks), "闭包去重")
        same(sorted(job for job,*_ in item["timeline"]), sorted(tasks), "排程不缺任务")
        by_slot = dict(enumerate(free,1))
        at_a = at if "A" in completed else None
        for job, slot, start, stop in sorted(item["timeline"], key=lambda z:z[2]):
            if (start < max(at, by_slot[slot])
                    or (job in ("B", "C") and (at_a is None or start < at_a))):
                raise AssertionError(("占槽或先修错序", key, item))
            same(stop - start, {"A":12000,"B":20000,"C":30000,"D":45000}[job], "单倍时长")
            if job == "A":
                at_a = stop
            by_slot[slot] = stop
        same(max([at]+[v[3] for v in item["timeline"]]), end, "绝对完成点")
    same(sorted(scan["reads"]), sorted(base), "禁止漏记排除依据或伪造排程读取")
    for uid,part in scan["reads"].items():
        path = W / "vectors.json" if uid == "work-cost" else HERE / "12B-route.json"
        if not part["consumers"] or part["file"] != path.relative_to(HERE.parents[2]).as_posix():
            raise AssertionError(("读取定位或消费者", uid))
        doc = resolve(sources[path.name], part["locator"])
        if uid == "work-cost":
            doc = {k:doc[k] for k in ("work_s", "food", "gold", "D")}
        same(part["value"], doc, "逐件查 65 " + uid)
    by_ref = {p["ref"]["id"]:p for p in reply["proof"]}
    same(sorted(by_ref), sorted(scan["supports"]), "公开支持物只取实际可用的证明")
    for uid, fields in scan["supports"].items():
        same(by_ref[uid]["supports"], ["/data/"+field for field in fields], "公共字段")
        same(by_ref[uid]["locator"], scan["reads"][uid]["locator"], "实际读取")


def route_queries(b, f, ports):
    """独立预期只用课堂规则和调用前输入。原 t3 在第五个条件组中。"""
    checks = Counter()
    sources = {p.name:load(p) for p in (W/'vectors.json', HERE/'12B-route.json')}
    cases = ((3000,45000,[0,0],90,100), (3001,45000,[0,0],90,100),
             (0,41999,[0,0],90,100), (0,42000,[0,0],90,100),
             (0,45000,[0,0],90,60), (0,45000,[0],90,60),
             (0,45000,[0,25000],90,100), (0,45000,[0,25001],90,100),
             (0,None,[0,0],0,0), (0,41999,[0,0],0,0), (0,45000,[0,0],89,99),
             (3000,45000,[0,0],89,100))  # 未完成任何项时甲按时但缺食，乙足额但迟
    for mask in range(16):
        completed = [x for n,x in enumerate("ABCD") if mask & (1<<n)]
        for actor in ("a","b",None):
            for covered in (True, False):
                env = "" if covered else "route_open"
                for at,limit,free,food,gold in cases:
                    key = (actor, "".join(completed), at, limit, free, food, gold, env)
                    req = deepcopy(ports["t3"]["request"])
                    ctx = req["query"]["context"]
                    ctx.update(at_ms=at, actor=f["ref"]("Civilization", actor) if actor else None)
                    ctx["state"].update(food=food, gold=gold, deadline_ms=limit,
                          completed=[f["ref"]("Technology", x) for x in completed],
                          facilities=[dict(slot=n, type=f["ref"]("BuildingType","lab"), free_ms=t)
                                      for n,t in enumerate(free,1)])
                    status, data, candidates = route_oracle(actor, completed, at, limit, free, food, gold, covered)
                    reply, ticket = f["invoke"](req, env)
                    same([reply["status"], reply.get("data")], [status,data], key)
                    links(req, reply)
                    rec = f["read66"](req, reply, env, receipt=ticket)
                    same([rec["request"], rec["environment"], rec["proof"]], [req, env, reply["proof"]], key)
                    if "hypothesis" not in data:
                        same([reply["proof"], reply.get("parameters",{})], [[],{}], "冲突或缺文明不能虚构路线")
                    scan = rec["route_scan"]
                    if not scan:
                        raise AssertionError(("未保留实际排除依据", key))
                    route_bindings(scan, key, candidates, reply, ctx, sources)
                    checks[status] += 1
    print("排程费用、时限和完成项，独立验 16 种完成集、两个目录状态和三个文明条件", dict(checks))


def affected(f, ports):
    """以同一版费用、先修和文明目录为起点，从凭据逐项找回潜在受影响的旧问。"""
    grouped = {}
    for key in ("B","ABCD","AB","AD","ABC","B-open","ABCD-open","续排","欠款"):
        env = "route_open" if key.endswith("-open") else ""
        again = key in ("续排","欠款")
        if again:
            req = load(HERE/"resume.json")["request"]
            req["query"]["context"]["state"].update(food=50 if key=="续排" else 49,gold=60)
        else:
            req = deepcopy(ports["t3"]["request"])
            req["query"]["context"]["state"]["completed"] = [
                f["ref"]("Technology",x) for x in key.split("-")[0]]
        out, ticket = f["invoke"](req,env)
        row = f["read66"](req,out,env,receipt=ticket)
        if again:
            scan = row["resume_scan"]
            same([row["resume_funded"],"finish_ms" in out["data"]["hypothesis"]],
                 [key=="续排"] * 2, "欠款只取费用不推完工")
            same(scan["due"], dict(food=50,gold=60), "A 已付不复扣")
        else:
            scan = row["route_scan"]
        same([scan["selector"],scan["conditions"]], [req["query"]["context"],env], "一次实际读取")
        for uid, record in scan["reads"].items():
            signature = scan["book"]["recording"],scan["book"]["revision"],record["ref"]["id"]
            same([signature, bool(record["consumers"])], [("book1",1,uid),True], key)
            grouped.setdefault(signature,set()).add(key)
    all_cases = {"B","ABCD","AB","AD","ABC","B-open","ABCD-open","续排","欠款"}
    open_catalog = {"B-open","ABCD-open"}
    charged = {"AB","AD","ABC","续排","欠款"}
    expected = {"tech-common":all_cases,"tech-a":all_cases,"tech-b":all_cases-{"续排","欠款"},
                "route-open":open_catalog,"route-catalog":all_cases-open_catalog,
                "slots":charged,"work-cost":charged,"route-a":charged-{"AD"},"route-b":{"AB","AD"}}
    if grouped != {("book1",1,k):v for k,v in expected.items()}:
        raise AssertionError(("逐读边影响集合，不能按已展示字段倒推",grouped))
    print("两类冲突及相邻有效输入、开放目录和续排共九件，逐项查九种更正范围")


def history_probes(b, f, main, ports):
    """给定态是一次控制变更。未更换条件时先实取默认有权件，再逐侧核历史、现行、重授。"""
    cases = [r["request"] for r in main]
    cases += [ports[n]["request"] for n in ("s1","s2","d1","d2","d7","m1","m2","m3","m4","h1","t1","t2","t3","t4")]
    cases += [f["term_pair_request"](), f["map_request"](), f["map_request"](mode="custom"),
              b["comparison_request"](), load(HERE / "resume.json")["request"]]
    results = Counter()
    for original in cases:
        n = len(original["scopes"])
        for mask in range(1 << n):
            req = deepcopy(original)
            for i, part in enumerate(req["scopes"]):
                part["read_mode"] = "historical" if mask & (1 << i) else "current"
            control = f["reply"](req)
            same(control["historical"], mask != 0, "默认给定态须先有权")
            for env, denied, refresh in (
                    ("current_changed", False, mask != (1 << n) - 1),
                    ("right_changed", False, n == 2 and mask & 2 == 0),
                    ("history_denied", bool(mask), False), ("revoke_right", n == 2, False),
                    ("expired_rights", True, False)):
                out, ticket = f["invoke"](req,env)
                if denied or refresh:
                    code = "unavailable" if denied else "refresh_scope"
                    same([out,ticket], [dict(schema=1, request=req["request"], status=code), None],
                         (req["request"],mask,env))
                    results[code] += 1
                    continue
                same(out,control,(req["request"],mask,env))
                edge = f["read66"](req,out,env,receipt=ticket)
                same([edge["request"],edge["environment"]], [req,env], "控制信息不能丢")
                if "route_scan" in edge:
                    same(edge["route_scan"]["conditions"],env,"保留当次科技给定态")
                if edge.get("sample_scan"):
                    same(edge["sample_scan"]["conditions"],env,"保留当次观察给定态")
                if edge.get("resume_scan"):
                    same(edge["resume_scan"]["conditions"],env,"保留当次续排给定态")
                if req["query"].get("field") == "map.options":
                    same(edge["map_scenario"],"base","环境变化与观察场景分开记录")
                results["same"] += 1
        for epoch, reader, env in ((9,"session-B",f["RECOVER"]), (12,"session-C",f["RESTORE"])):
            for mode in ("current","historical"):
                restored = dict(deepcopy(original), reader=reader, epoch=epoch)
                for part in restored["scopes"]:
                    part["read_mode"] = mode
                reply, cert = f["invoke"](restored,env)
                if "data" not in reply:
                    raise AssertionError(("重新授权",original["request"],env,mode,reply))
                rec = f["read66"](restored,reply,env,receipt=cert)
                same([rec["epoch"],rec["environment"],rec["request"]], [epoch,env,restored], "新凭据")
                results["restored"] += 1
    print("现行和历史交叉给定态", len(cases), "题",dict(results))



def admission(c,d,e,f):
    """系统许可按受理或消费时刻核。游戏时间仅判断 O9 在本窗是否能被取到。"""
    changes = (("revoked_at",31),("valid",[10,31]),("retain_until",31))
    needed = ("match","bulletin","correction")
    checks = Counter()

    def attempt(action):
        try:
            return action()
        except (ValueError,PermissionError):
            return None

    def prepare(doc, expired, field, value, clock, purpose="wiki"):
        data = c["sample"]()
        data.update(clock=clock,purpose=purpose)
        if doc == "match":
            data["documents"][doc]["known_ms"] = 7101
        elif doc:
            data["documents"][doc]["text"] = ""
        data["grants"][expired][field] = deepcopy(value)
        batch = c["derive"](data,["alpha"])
        c["verify"](data,batch,["alpha"])
        return batch

    def renew(batch, at):
        return attempt(lambda: d["renew"](batch,use_at=at))

    for field,value in changes:
        for absent in (*needed,None):
            for expired in (absent or "beta","gamma","translation","actor"):
                old = prepare(absent,expired,field,value,30)
                first = renew(old,30)
                used = absent != "bulletin"
                same(["translation" in old["documents"],"translation" in first["grants"]],
                     [used,used],"缺公告没有可依的译文")
                same(d["correction"](old,first,"Lee",first["baseline"],use_at=30),
                     "pending" if absent else "clarify_only", "当时可受理")
                for at in (31,32):
                    new = attempt(lambda: prepare(absent,expired,field,value,at))
                    if expired == "actor":
                        same(new,None,"主体失权不能生成新批")
                    for chosen,reused in ((old,True),(new,False)):
                        if chosen is None:
                            continue
                        allowed = expired=="gamma" or (expired=="translation" and (not used or not reused))
                        request = renew(chosen,at)
                        key = (absent,expired,field,reused,at)
                        same(request is not None,allowed,key)
                        if allowed:
                            same("translation" in request["grants"],used and expired!="translation", key)
                            same(d["correction"](chosen,request,"Lee",request["baseline"],use_at=at),
                                 "pending" if absent else "clarify_only", key)
                        if not allowed or (expired=="translation" and used):
                            same(d["correction"](chosen,first,"Lee",first["baseline"],use_at=at),
                                 "unavailable",key)
                        sent = attempt(lambda:d["submission"](chosen,1,None,use_at=at))
                        same(sent is not None, allowed and not absent, key)
                        checks["可另受理" if allowed else "拒绝"] += 1
                checks["30秒可受理"] += 1
    print("查空或有正文，旧批再用与同刻重建",dict(checks))


def objection_to_reader(c,d,e,f):
    """必须附件过期时原单停，独立冲突仍须值守人登记 N26，不暗设自动同步。"""
    u, road, other = e["U"], e["A"], e["VD"]
    no = dict(status="unavailable")
    prior = d["drill"]()["editor"]
    results = Counter()
    for doc in ("match","bulletin","correction"):
        raw = c["sample"]()
        raw["grants"][doc]["valid"] = [10,31]
        if doc=="match":
            raw["documents"]["match"]["known_ms"] = 7101
            raw["documents"]["bulletin"]["text"] = "U duration is 3 s in standard only."
            why = ["unverified","conflict"]
        else:
            raw["documents"][doc]["text"] = ""
            raw["documents"]["match"]["started_ms"] = 4999
            why = ["conflict","unverified" if doc=="bulletin" else "consistent"]
        source = c["derive"](raw)
        opened = d["renew"](source,use_at=30)
        for at in (30,31):
            audit = d["inspect_case"](source,use_at=at)
            same([audit["state"],audit["statement"]],why,"独立反证")
            match_deps = [i for i in audit["deps"] if source["links66"][i]["consumer"]=="match"]
            same(bool(match_deps), doc!="match" or at==30, "先前合法空查不可复作现权")
            if doc=="match":
                same(audit["origin"],None,"未在原截止取到观测")
        for obj in (prior,opened):
            same(d["correction"](source,obj,"Lee",obj["baseline"],use_at=31),
                 "unavailable","原单和净单均失权")
        for purpose in ("wiki","analysis"):
            assessed = purpose=="analysis"
            def read(view,k,at,**kw):
                return f["published"](view,k,purpose=purpose,use_at=at,epoch=view["epoch"],**kw)
            def release(batch,epoch,use,auth=None):
                proposals = d["propose"](batch)
                if auth is None:
                    frozen = e["freeze"](batch,proposals,purpose)
                    auth = {k:e["order"](v,epoch,assessed) for k,v in frozen.items()}
                return e["publish"](batch,proposals,epoch,purpose,evaluated=assessed,
                                    decisions=auth,use_at=use)
            src = c["derive"](dict(raw,purpose=purpose))
            before = release(src,7,30)
            old = read(before,u,30)["item"]
            same([old["value"],old["roots"]],[2000,["alpha","beta"]],"原批准来自两个独立根")
            same(set(old["rights"]).isdisjoint(raw["documents"]),True,"异议资料不用于批准 U")
            # 第31秒在两用途的在用登记上分别停用，不能向 F 再交旧视图。
            held = c["derive"](dict(raw,purpose=purpose,clock=31,holds={u:"N26-review"}))
            try:
                e["freeze"](held,d["propose"](src),purpose)
            except ValueError:
                pass
            else:
                raise AssertionError("登记停用后接受原候选")
            blocked = release(held,8,31)
            same(read(blocked,u,31),no,"独立停用")
            same(f["published"](blocked,u,epoch=7,purpose=purpose,use_at=31),no,"旧代不续")
            same([read(blocked,k,31)["item"]["value"] for k in (road,other)],[42000,1000],"不相关项")
            results["停用"] += 1

            # 另取净稿，非复活。先试旧取得时刻，再换实际取件，重新核定。
            repaired = c["sample"]()
            repaired.update(purpose=purpose,clock=33)
            keys = ("alpha","beta","bulletin","translation","match","correction")
            for name in keys:
                repaired["grants"][name].update(generation=8,valid=[32,1000])
            stale = c["derive"](repaired)
            same(read(release(stale,9,35),u,35),no,"新权不能覆盖旧取得时刻")
            for name in keys:
                repaired["stamps"][name] = dict(acquired=32,available=33)
            new = c["derive"](repaired)
            if not assessed:
                same(d["correction"](new,opened,"Lee",opened["baseline"],use_at=34),
                     "unavailable","原单代次不迁移")
                fresh = d["renew"](new,use_at=34)
                same(d["correction"](new,fresh,"Lee",fresh["baseline"],use_at=34),
                     "clarify_only","另单已澄清，不自动恢复发布")
            reused = release(new,9,35,{u:old["receipt"]})
            same(read(reused,u,35),no,"旧批准不得套新依据")
            after = release(new,9,35)
            same(read(after,u,34),no,"未发布")
            same(read(after,u,35)["item"]["value"],2000,"另发后恢复相同的值")
            for key in ("ref19","event"):
                same(read(after,u,35,**{key:old[key]}),no,"旧件或旧事件不能变成新读权")
            results["重发"] += 1
    print("三种必要附件缺证且失权，另核独立冲突、值守登记和两用途恢复",dict(results))



def translation(c,d):
    """原单已用 T8，另单只对这批真正取过的附件负责。"""
    original = d["drill"]()["editor"]
    total=0
    for attr in ("text","where","original_digest","revoke"):
        for start in (4999,5000):
            raw=c["sample"]()
            raw["documents"]["match"]["started_ms"]=start
            if attr=="revoke":
                raw["grants"]["translation"]["revoked_at"]=31
            else:
                raw["documents"]["translation"][attr]=""
            src=c["derive"](raw)
            at31=d["correction"](src,original,"Lee","d0",use_at=31)
            state="restrict" if start==4999 else "pending"
            same(at31,"unavailable" if attr=="revoke" else state,"d0 已取 T8")
            if attr=="revoke":
                try:
                    d["renew"](src,use_at=31)
                except ValueError:
                    pass
                else:
                    raise AssertionError("不能临时舍弃已用的 T8")
                src=c["derive"](dict(raw,clock=31))
            fresh=d["renew"](src,use_at=31)
            same("translation" in fresh["grants"],False,"另单只取 B9")
            same(d["correction"](src,fresh,"Lee",fresh["baseline"],use_at=31),
                 "restrict" if start==4999 else "clarify_only","另开单仍须核独立冲突")
            total+=1
    print("原单译文后缺证或失权，另批不取译文",total)


def name_oracle(env):
    """以斥候→先遣的原件和变动事实手算。不调用目录、检索或对应算法。"""
    contrary = {"left","right","repeat","disagree","title","title_right","stat","stat_right","mixed"}
    open_issues = {"missing","mapping_denied","homonym","unscoped"}
    status = "conflict" if env in contrary else "unverified" if env in open_issues else "ok"
    change = ("continued" if env=="continued" else "renamed") if status=="ok" else "unpaired"
    # 已登记 new 为独立新增。原证明左端身份不清时，old 也在左端可能范围。
    groups = [("", "new", "added"),("old", "", "unpaired" if env=="unscoped" else "removed")]
    if env in {"mapping_denied","homonym","mixed"}:
        groups.extend([("u1","","unpaired"),("","u2","unpaired")])
    else:
        groups.append(("u1","u2",change))
    old_term = env in {"restored","continued","homonym","no_name","no_stat"}
    return status,groups,old_term


def names_table():
    return ("restored","left","right","repeat","disagree","missing","title","title_right",
            "stat","stat_right","mapping_denied","unscoped","mixed","no_stat","no_name",
            "continued","homonym","word","index","alias")


def grouped_names(rows,reverse=False):
    def member(items):
        for obj in items:
            same([obj["kind"],obj["revision"]],["UnitType",1],"成员版本")
        if len(items)>1:
            raise AssertionError(("多并一没有证明",items))
        return items[0]["id"] if items else ""
    result = []
    for r in rows:
        left,right = member(r["left"]),member(r["right"])
        change = r["change"]
        if reverse:
            left,right = right,left
            change = {"added":"removed","removed":"added"}.get(change,change)
        result.append((left,right,change))
    return sorted(result)


def directory_names(a):
    count = Counter()
    restored = a["name_fixture"]("name_restored")["units"]
    for label in names_table():
        env = "name_"+label
        facts = a["name_fixture"](env)["units"]
        status,groups,has_word = name_oracle(label)
        for reverse in (False,True):
            where = (label,reverse)
            got,res = a["diff"](facts,reverse=reverse)
            rows = res["facts"]["changes"]
            same([got,grouped_names(rows,reverse)], [status,sorted(groups)], where)
            for side,name in enumerate(("u1","u2","old","new")):
                focus = dict(side=side%2,member=dict(kind="UnitType",id=name,revision=1))
                chosen = [g for g in groups if name in g[:2]]
                need = status if chosen[0][2]=="unpaired" else "ok"
                code,body = a["diff"](facts,focus,reverse=reverse)
                same([code,grouped_names(body["facts"]["changes"],reverse)],[need,chosen],(where,name))
                count["焦点"]+=1
            for size in (1,2,4):
                parts = []
                cursor = None
                for _ in range(len(rows)+1):
                    code,page,cursor = a["lineage_page"](facts,reverse=reverse,size=size,cursor=cursor)
                    same(code,status,"页保留同册全查状态")
                    parts.extend(page["facts"]["changes"])
                    if cursor is None:
                        break
                    if label not in {"restored","alias","word","index"}:
                        invalid=a["lineage_page"](restored,reverse=reverse,size=size,cursor=cursor)
                        same(invalid,("refresh_scope",None,None),"换件不可接用旧页")
                    same(a["lineage_page"](facts,reverse=reverse,size=size,cursor=cursor,authorized=False),
                         ("unavailable",None,None),"失权拒绝续读")
                same(parts,rows,("有序无重无漏",where,size))
                count["拼页"]+=1
            count["整册"]+=1
    print("原名与配对正反向",dict(count))


def naming_reads(src,record,env):
    """逐个查本次受托活动的实际原行及取证范围，含查空。"""
    scan = record["name_scan"]
    same([record["environment"], scan["conditions"]],[env,env],"真实给定态")
    paths = set()
    events = scan["events"]
    if not events:
        raise AssertionError("有权取件无取证记录")
    pointer=0
    for use in scan["uses"]:
        same(use["start"],pointer,"分段按实取次序连续")
        pointer=use["end"]
        if not use["consumer"] or pointer<=use["start"]:
            raise AssertionError(("无实取的使用处",use))
    same(pointer,len(events),"每次取件都归入使用处")
    for event in events:
        if not event["op"] or not event["status"] or not isinstance(event["decision"],dict):
            raise AssertionError(event)
        skipped = event["skipped"]
        for path,info in event["reads"].items():
            if skipped.get(path)=="not_authorized":
                raise AssertionError(("无权却读",path))
            same([info["file"],info["locator"]],["12A-origin.json",path],"真实定位")
            paths.add(path)
            part = src
            found = True
            for step in path.lstrip("/").split("/"):
                if type(part) is list and step.isdigit() and int(step)<len(part):
                    part=part[int(step)]
                elif type(part) is dict and step in part:
                    part=part[step]
                else:
                    found,part=False,None
                    break
            if type(part) is dict and "fields" in info:
                part = {k:part[k] for k in info["fields"] if k in part}
            same([info["present"],info["value"]],[found,part],(env,event["op"],path))
        if event["op"]=="diff":
            if event["status"]=="unavailable":
                same([event["decision"],list(event["reads"])],[dict(reason="focus"),["/units/released"]],
                     "未登记即停，不补读原名")
            elif env=="name_mapping_denied":
                for k in ("/units/titleProof","/units/edges"):
                    same([k in event["reads"],skipped.get(k)],[False,"not_authorized"],"禁止冒充查空")
            else:
                same({"/units/edges","/units/titleProof"}.issubset(event["reads"]),True,"查配对和原名")
    return paths,events


def naming_calls(a,f,ports):
    pair = f["term_pair_request"]()
    single = deepcopy(ports["s1"]["request"])
    single["query"]["type"] = "UnitType"
    records = {}
    totals = Counter()
    unit,tech = f["ref"]("UnitType","u2"),f["ref"]("Technology","t1")
    def ask(req):
        out,proof = f["invoke"](req,env)
        links(req,out)
        row = f["read66"](req,out,env,receipt=proof)
        same([row["request"],row["proof"]],[req,out["proof"]],"原问题和原可见证明")
        records[(label,req["request"])]=(deepcopy(req),env,out,proof)
        totals[req["query"]["mode"]]+=1
        paths,events = naming_reads(src,row,env)
        return out,paths,events

    for label in names_table():
        env = "name_"+label
        src = a["name_fixture"](env)
        status,groups,lookup = name_oracle(label)
        for key in ("d5","d7","old","new","u2"):
            req=deepcopy(ports[key if key in ports else "d7"]["request"])
            if key in ("old","new","u2"):
                req["request"]=key
                req["query"]["focus"]=dict(side=int(key!="old"),member=f["ref"]("UnitType",key))
            focus = req["query"]["focus"]
            chosen = [g for g in groups if focus is None or focus["member"]["id"] in g[:2]]
            need = status if any(g[2]=="unpaired" for g in chosen) else "ok"
            out,paths,events=ask(req)
            rows=out["data"]["facts"]["changes"]
            same([out["status"],grouped_names(rows)],[need,sorted(chosen)],(label,key))
            same([events[0]["selector"]["focus"],events[0]["status"]],[focus,need],"原焦点")
            for i,row in enumerate(rows):
                # 只有已证的组才有配对 65。独立增退用本组凭据。
                linked=[p for p in out["proof"] if p["ref"]["id"].startswith("pair-") and
                        "/data/facts/changes/"+str(i)+"/change" in p["supports"]]
                same(len(linked),int(row["change"]!="unpaired"),(label,key,"未证不配对"))

        for q in (ports["s1"]["request"],ports["s2"]["request"],dict(single,request="unit-search")):
            out,paths,events=ask(q)
            kind=q["query"]["type"]
            expect=([tech] if kind!="UnitType" else [])+([unit] if lookup and kind!="Technology" else [])
            same(out["data"]["facts"]["candidates"],expect,(env,kind,"词与实体"))
            same(out["status"],"choose_identity" if len(expect)>1 else "ok",(env,kind))
            same(events[0]["decision"]["hits"],len(expect),"同次命中数")
            if kind=="Technology" or label in ("continued","homonym"):
                same("/units/titleProof" in paths,False,"直接本名不用旧称")
            elif label in ("restored","left","right","missing","mixed","repeat","disagree"):
                same("/units/titleProof" in paths,True,"旧称实际核原件")
            if kind=="UnitType" and lookup:
                same(events[0]["decision"]["tests"],
                     [["u2","current" if label in ("continued","homonym") else "alias"]],"本名或旧称")

        for measure in ("hp","ms"):
            request=deepcopy(pair)
            request["query"]["unit"]=measure
            if measure=="ms":request["request"]="bad-unit"
            out,paths,events=ask(request)
            missing=label in ("mixed","no_stat")
            computed=not missing and status=="ok" and measure=="hp"
            required="conflict" if status=="conflict" else ("ok" if computed else "unverified")
            data=out["data"]
            same(out["status"],required,(env,measure))
            names=label not in {"stat","stat_right","title","title_right","no_name","no_stat"}
            facts=dict(left=dict(value=30,step=1,unit="hp"))
            if not missing:
                facts["right"]=dict(value=35,step=1,unit="hp")
            if names:
                facts["names"]=["斥候","斥候" if label in ("continued","homonym") else "先遣"]
            same(data["facts"],facts,"合法端值及可见原名")
            gaps=(["mapping"] if status!="ok" else [])+(["profile"] if missing else [])+(["unit"] if measure!="hp" else [])
            if computed:
                change="continued" if label=="continued" else "renamed"
                same(data["derived"],dict(mapping=change,delta=dict(value=5,step=1,unit="hp")),"先证对应再求差")
            else:
                same(["derived" in data,data["gap"]],[False,gaps if len(gaps)>1 else gaps[0]],(env,measure))
            same(any(p["ref"]["id"]=="titleProof" for p in out["proof"]),computed,"不可外发未证配对")
            same([event["op"] for event in events],["parallel_terms","diff","diff"],"逐端核原件")
            same({"/units/stats/u1","/units/stats/u2"}.issubset(paths),True,"查本侧原值")
            if label=="mixed":
                same(events[0]["decision"]["missing"].get("right"),"hp_missing","独立缺值")
    print("原名经 F 实取及回读",dict(totals))
    return records


def name_pages_and_return(a,f,ports,records):
    """公开同答不能借用别次的读取。游标按真正消费的输入处理，非本题的变化不强行换页。"""
    count=Counter()
    for query in ("d5","d7","names","s1","unit-search"):
        pairs=[("left","right"),("repeat","disagree")]
        if query=="names":
            pairs.append(("missing","mapping_denied"))
        if query in ("s1","unit-search"):
            pairs.extend([("left","missing"),("continued","homonym"),("continued","restored")])
        for x,y in pairs:
            before,after=records[x,query],records[y,query]
            same(before[2],after[2],("先证整封相同",x,y,query))
            for base,other in ((before,after),(after,before)):
                req,env,out,ticket=base
                original=f["read66"](req,out,env,receipt=ticket)
                same(original["environment"],env,"恢复后仍能按受托原票回查")
                try:
                    f["read66"](req,out,env,receipt=other[3])
                except ValueError:
                    count["同答错票拒绝"]+=1
                else:
                    raise AssertionError(("串用旧票",x,y,query))
    entry=f["name_entry"]()
    bind=f["frozen"](entry,"class",7)
    for label in names_table():
        env="name_"+label
        src=a["name_fixture"](env)
        _,_,readable=name_oracle(label)
        reply,receipt=f["invoke"](entry,env)
        reopened=f["reopen"](bind,entry,"class",7,env)
        if readable:
            same(reopened,dict(status="ok",return_to=entry["return_to"]),"恢复原词、类型与位置")
            same(reply["data"]["facts"]["name"],"斥候" if label in ("continued","homonym") else "先遣",
                 "本代词条名")
            record=f["read66"](entry,reply,env,receipt=receipt)
            paths,events=naming_reads(src,record,env)
            same([x["consumer"] for x in record["name_scan"]["uses"]],
                 ["entry","return_to","definition"],"入口、回原位及定义各自查词")
            same("/words/G2/3" in paths, True, "词条原件")
            same(any(event["op"]=="definition" for event in events),True,"实取词条")
            same(f["reopen"](bind,entry,"class",8,env),dict(status="refresh_scope"),"换视图重验")
        else:
            same([reply,receipt,reopened],[dict(schema=1,request=entry["request"],status="unavailable"),
                  None,dict(status="unavailable")],"旧名不成立不能回位")
        count["有权回位" if readable else "停用回位"]+=1
        for name,kind in (("s1","candidates"),("d7","changes")):
            original=records[label,name][2]
            baseline=original["data"]["facts"][kind]
            req=dict(deepcopy(ports[name]["request"]),page_size=1)
            for i in range(len(baseline)):
                out,token=f["invoke"](req,env)
                links(req,out)
                current=f["read66"](req,out,env,receipt=token)
                page=current["name_scan"]["page"]
                same([page["start"],page["end"],page["total"],page["last"],page["more"]],
                     [i,i+1,len(baseline),baseline[i],i+1<len(baseline)],"实际读取页")
                same(out["data"]["facts"][kind], [baseline[i]],"全册与单页")
                if name=="d7":
                    row=baseline[i]
                    ids=[p["ref"]["id"] for p in out["proof"] if p["ref"]["id"].startswith("pair-")]
                    idx={"new":0,"old":1,"u1":2}.get((row["left"] or row["right"])[0]["id"])
                    same(ids,[] if row["change"]=="unpaired" else ["pair-d7-"+str(idx)],"页内保留原证")
                count["逐页"]+=1
                if out["next"] is None:
                    same(i+1,len(baseline),"读至末页")
                    break
                req["cursor"]=out["next"]
                for given,reason in (("expired_rights","unavailable"),
                                      ("name_left" if label not in ("left","right") else "name_restored","refresh_scope")):
                    same(f["invoke"](req,given),
                         (dict(schema=1,request=req["request"],status=reason),None),"失权或材料变化")
                    count[reason]+=1
    print("同值两次读取、按实际给定态回位与分页",dict(count))


def raw_names(f,ports):
    """整份换入与题名无关的原册，确认取证和定位不受可见序号影响。"""
    module=f["lesson"]("A")
    runtime=module["origin"].__globals__
    first,second=module["origin"],runtime["origin"]
    raw=load(HERE/"12A-origin.json")
    stats=Counter()
    try:
        for label in ("default","lost-old","lost-new","left","right","lost-proof","lost-key",
                      "stat-only","wrong-profile","left-unknown","lost-u1","lost-u2","restore"):
            src=deepcopy(raw)
            u=src["units"]
            proof=u["titleProof"]
            if label.startswith("lost-") and label[5:] in ("old","new","u1","u2"):
                u["released"][int(label in ("lost-new","lost-u2"))].remove(label[5:])
            if label=="left":
                proof[0][2]="旧卫"
            if label=="right":
                proof[0][3]="新卫"
            if label in ("lost-proof","stat-only"):
                proof.clear()
            if label=="lost-key":
                del u["titleProof"]
            if label=="stat-only":
                u["stats"]["u1"]["name"]="旧卫"
            if label=="wrong-profile":
                u["stats"]["u1"].update(mode="custom",name="旧卫")
            if label=="left-unknown":
                proof[0][0],proof[0][3]=None,"新卫"
            module["origin"]=runtime["origin"]=lambda:deepcopy(src)
            conflict=label in ("left","right","stat-only","left-unknown")
            revised=label in ("lost-proof","lost-key")
            no_member=label in ("lost-u1","lost-u2")
            for key in ("d5","d7","names","s1"):
                req,given=(ports[key]["request"],ports[key]["given"]) if key!="names" else (f["term_pair_request"](),"")
                out,receipt=f["invoke"](req,given)
                links(req,out)
                stats["原册变体"]+=1
                if (no_member and key=="names") or (key=="d5" and label=="lost-u1"):
                    same([out,receipt],[dict(schema=1,request=key,status="unavailable"),None],"显式成员无权")
                    continue
                log=f["read66"](req,out,given,receipt=receipt)
                naming_reads(src,log,given)
                if key=="s1":
                    entries=["t1"] if conflict or revised or no_member else ["t1","u2"]
                    same([m["id"] for m in out["data"]["facts"]["candidates"]],entries,"历史别名域")
                    continue
                if key=="names" and label=="wrong-profile":
                    same([out["status"],out["data"]["gap"],"left" in out["data"]["facts"]],
                         ["unverified","profile",False],"外域属性名不碰本域，不能取外域数值")
                    continue
                missing=revised or no_member or (key=="d7" and label in ("lost-old","lost-new"))
                same(out["status"],"conflict" if conflict else "unverified" if missing else "ok",(label,key))
                if key in ("d5","d7") and label in ("lost-old","lost-new"):
                    next_req=dict(req,page_size=1)
                    for page in range(2 if key=="d7" else 1):
                        part,t=f["invoke"](next_req,given)
                        links(next_req,part)
                        scan=f["read66"](next_req,part,given,receipt=t)["name_scan"]
                        same(scan["membership"]["sides"],u["released"],"同版真实登记")
                        groups=part["data"]["facts"]["changes"]
                        is_pair=groups[0]["change"]=="renamed"
                        same(is_pair,key=="d5" or page==1,"独立更名可读")
                        refs=[p["ref"]["id"] for p in part["proof"] if p["ref"]["id"].startswith("pair-")]
                        same(refs,[("pair-d5" if key=="d5" else "pair-d7-2")] if is_pair else [],
                             "缺先序成员不能移动原证明")
                        next_req["cursor"]=part["next"]
                        stats["缺先序成员逐页"]+=1
    finally:
        module["origin"],runtime["origin"]=first,second
    print("原入口更正、查空、跨域、缺侧、恢复",dict(stats))



def actual_position(f,ports):
    # 只采用当次在受托域中实取的视图。沿用相同材料仍须重新核访问权。
    entry,search,dd,pair=f["name_entry"](),ports["s1"]["request"],ports["d5"]["request"],f["term_pair_request"]()
    totals=Counter()
    for q,left,right,allowed in (
            (entry,"","name_restored",True),(entry,"","name_no_name",False),
            (entry,"","name_no_stat",False),(entry,"name_continued","name_homonym",True),
            (search,"name_continued","name_homonym",True),(search,"name_continued","name_restored",False),
            (search,"name_left","name_right",False),(pair,"name_missing","name_mapping_denied",False),
            (dd,"name_repeat","name_disagree",False),(dd,"name_restored","name_no_name",False)):
        answers,views=[],[]
        for env in (left,right):
            out,stamp=f["invoke"](q,env)
            answers.append(out)
            views.append(f["position66"](q,out,env,receipt=stamp))
        same(answers[0],answers[1],"先验公答相同")
        same(views[0]==views[1],allowed,(q["request"],left,right))
        for ix,env in enumerate((left,right)):
            frozen=f["frozen"](q,"class",views[1-ix])
            current=f["reopen"](frozen,q,"class",views[ix],env)
            same(current["status"],"ok" if allowed else "refresh_scope","实读视图决定能否原位返回")
            same(f["reopen"](frozen,q,"class",views[ix],"expired_rights"),dict(status="unavailable"),
                 "同值视图不代替当前读权")
            totals[current["status"]]+=1
    print("同答视图反向互换，另叠加全部失权",dict(totals))



def word_request(f,mode,term="海岸",lang="zh-CN",kind="Map",member="coast1",build=1):
    request=f["map_request"]("coast1",mode,2)
    if build==2:
        request["scopes"]=[f["scope"](2)]
    member=f["ref"](kind,member)
    origin=dict(f["comeback"]("wiki",member),query=term,filters={"type":kind},field="definition")
    return dict(request,request="read-word",ref=member,language=lang,return_to=origin,
                query=dict(mode="entry",term=term,type=kind,field="definition",examples=False))


def word_variants(original):
    """同一词号的模式、次序与相邻错件。预期为两模式各自实读的相对行号，空表示不可点读。"""
    standard=dict(deepcopy(original),modes=["standard"],meaning="标准课的海岸")
    custom=dict(deepcopy(original),modes=["custom"],meaning="自定义课的海岸")
    yield "共享",[original],(0,0)
    yield "分行",[standard,custom],(0,1)
    yield "倒序",[custom,standard],(1,0)
    yield "重排同义",[dict(original,modes=["custom","standard"])],(0,0)
    yield "两行同义",[dict(original,modes=[m]) for m in ("standard","custom")],(0,1)
    yield "仅标准",[standard],(0,None)
    yield "仅自定义",[custom],(None,0)
    yield "无登记",[],(None,None)
    yield "共享和标准",[standard,original],(None,1)
    yield "自定义重号",[standard,custom,custom],(0,None)
    yield "标准重号",[standard,standard,custom],(None,2)
    yield "缺义单行",[{k:v for k,v in standard.items() if k!="meaning"},custom],(None,1)
    yield "缺义重号",[standard,dict(standard,meaning=""),custom],(None,2)
    yield "错码重号",[standard,dict(standard,code="coast1"),custom],(None,2)
    yield "仅错码",[dict(standard,code="coast1"),custom],(None,1)
    yield "异类同号",[dict(original,kind="UnitType",meaning="其他类型"),original],(1,1)
    for i,revision in enumerate((True,1.0,2,"1",None)):
        yield "修订"+str(i),[dict(original,revision=revision,meaning="异版"),original],(1,1)
    for i,misfit in enumerate((None,True,[],"standard",["standard","unknown"],["custom","custom"],["unknown"])):
        yield "错模式"+str(i),[dict(original,modes=misfit,meaning="未登记模式"),custom,standard],(2,1)
    yield "异构建",[dict(original,build="G2",meaning="其他构建"),custom,standard],(2,1)
    yield "错误语言",[dict(standard,language="en-US"),custom],(None,1)
    yield "重复错语言",[standard,dict(standard,language="en-US"),custom],(None,2)
    yield "缺错字段",[None,{},{"id":"coast1"},original],(3,3)
    yield "恢复",[original],(0,0)


def word_trace(f,req,src,at,action,env=""):
    """用同一公开答复的受托凭据，区分选中行与曾排查的其他行。"""
    out,ticket=f["invoke"](req,env)
    links(req,out)
    row=f["read66"](req,out,env,receipt=ticket)
    scan=row["name_scan"]
    same([row["request"],row["proof"],row["environment"]],[req,out["proof"],env],"原调用")
    events=scan["events"]
    selectors=[x for x in events if x["op"]=="search"]
    if not selectors:
        raise AssertionError("缺检索实际读取")
    ref=req["ref"]
    if ref is None:
        ref=f["ref"]("Map","coast1")
    for x in selectors:
        chosen=[m for m in x["decision"]["selected"] if m["ref"]==ref]
        same([d["word"] for d in chosen],[] if at is None else [at],("检索选项",action))
        if at:
            code=chosen[0]["vocabulary"]
            same(x["reads"][code]["value"],resolve(src,code),"检索词码原件")
            same(x["reads"][at]["value"],resolve(src,at),"检索实际原行")
    if action in ("definition","map.options"):
        op="map_query" if action=="map.options" else "definition"
        e,=[x for x in events if x["op"]==op]
        same(e["decision"]["word"],at,"实取与选择同一定位")
        same(e["reads"][at]["value"],resolve(src,at),"点读原行")
        if op=="map_query":
            for prefix in ("maps","packs"):
                path="/"+prefix+"/"+ref["id"]
                same(e["reads"][path]["value"],resolve(src,path),"真实配置依据")
        evidence=at if action=="definition" else "/maps/"+ref["id"]
        same([p["locator"] for p in out["proof"]],[evidence],"点读公开 65 定位")
    return out,ticket,scan


def mode_recheck(a,f):
    """不借课堂给定态编码预期。内存替换完整来源，两处引用同时恢复。"""
    source=load(HERE/"12A-origin.json")
    raw=source["words"]["G1"]
    start,=[pos for pos,v in enumerate(raw) if (v["kind"],v["id"])==("Map","coast1")]
    same(start,5,"原海岸位置")
    # 端点身份从题面确定。角色权另核，严禁借同名 coast2 补选。
    member=f["ref"]("Map","coast1")
    alt=f["ref"]("Map","coast2")
    module=f["lesson"]("A")
    runtime=module["origin"].__globals__
    exported,internal=module["origin"],runtime["origin"]
    totals=Counter()
    original_view={}
    try:
        for label,bundle,expected in word_variants(raw[start]):
            src=deepcopy(source)
            src["words"]["G1"][start:start+1]=deepcopy(bundle)
            module["origin"]=runtime["origin"]=lambda:deepcopy(src)
            for mode,index in zip(("standard","custom"),expected):
                key=label,mode
                ptr=None if index is None else "/words/G1/"+str(start+index)
                req=word_request(f,mode)
                search=dict(req,request="search-word",ref=None,return_to=None,
                            query=dict(mode="search",type="Map",term="海岸",examples=False))
                options=f["map_request"]("coast1",mode,2)
                target=[alt] if index is None else [member,alt]
                same(a["search"]("G1","海岸","Map",mode=mode,raw=src),target,("直查",key))
                listed,_,scan=word_trace(f,search,src,ptr,"search")
                same(listed["data"]["facts"]["candidates"],target,("候选",key))
                same(listed["status"],"ok" if index is None else "choose_identity",key)
                direct=a["definition"]("G1","海岸",member,mode=mode,raw=src)
                if index is None:
                    same(direct,("unavailable",None),key)
                    for q in (req,options):
                        same(f["invoke"](q),(dict(schema=1,request=q["request"],status="unavailable"),None),
                             (key,"无合法词条不签回执"))
                    same(f["reopen"](original_view[mode],req,"class",7),dict(status="unavailable"),key)
                    totals["成员拒读"]+=1
                    continue
                facts={n:bundle[index][n] for n in ("code","name","modes","meaning")}
                same(direct,("ok",dict(facts=facts)),("直接定义",key))
                out,cert,trace=word_trace(f,req,src,ptr,"definition")
                same([out["status"],out["data"]],direct,("实读词条",key))
                same([x["consumer"] for x in trace["uses"]],["entry","return_to","definition"],"原位内读")
                current=f["position66"](req,out,receipt=cert)
                saved=f["frozen"](req,"class",current)
                same(f["reopen"](saved,req,"class",current),dict(status="ok",return_to=req["return_to"]),key)
                if label=="共享":
                    original_view[mode]=saved
                elif label in ("分行","倒序","恢复"):
                    expect="ok" if label=="恢复" else "refresh_scope"
                    same(f["reopen"](original_view[mode],req,"class",current)["status"],expect,key)
                page,_,scan=word_trace(f,options,src,ptr,"map.options")
                sizes=[("c1",72,72,0)] if mode=="custom" else [("small",80,80,100),("wide",96,80,160)]
                same(page["status"],"ok" if mode=="custom" else "choose_identity",key)
                same([(row["option"],row["width"],row["height"],row["food"]["value"])
                      for row in page["data"]["facts"]["options"]],sizes,("可选配置",key))
                for q in (req,options):
                    same(f["invoke"](q,"expired_rights"),
                         (dict(schema=1,request=q["request"],status="unavailable"),None),"失权不读")
                totals["逐件查证"]+=1
    finally:
        module["origin"],runtime["origin"]=exported,internal
    print("共享、分行、缺项、错型和次序，原件与完整请求逐模式",dict(totals))


def cross_words(a,f):
    """无新增接口。给每个原登记插入同号另一模式行，原义另加识别记号并重排。"""
    source=load(HERE/"12A-origin.json")
    module=f["lesson"]("A")
    runtime=module["origin"].__globals__
    exported,internal=module["origin"],runtime["origin"]
    counts=Counter()
    try:
        for build,kind,member,term in (
                (1,"GameRule","outer1","外圈"),(1,"GameRule","outer1","外路"),
                (1,"Technology","goal","转运"),(1,"UnitType","goal","转运"),
                (2,"Technology","t1","斥候"),(2,"UnitType","u2","斥候"),
                (2,"UnitType","u2","先遣"),(2,"GameRule","outer2","outer")):
            scope="G"+str(build)
            req=word_request(f,"standard",term,"zh-CN",kind,member,build)
            src=deepcopy(source)
            entries=src["words"][scope]
            at,=[pos for pos,x in enumerate(entries) if (x["id"],x["kind"])==(member,kind)]
            original=entries[at]
            for swapped in (False,True):
                first=dict(original,modes=["custom"],meaning="不属于本模式")
                second=dict(original,meaning=original["meaning"]+"，"+scope+" 标准")
                entries[at:at+(2 if swapped else 1)]=[second,first] if swapped else [first,second]
                module["origin"]=runtime["origin"]=lambda:deepcopy(src)
                ptr=f"/words/{scope}/"+str(at if swapped else at+1)
                answer,token,scan=word_trace(f,req,src,ptr,"definition")
                same([answer["status"],answer["data"]["facts"]["meaning"]],["ok",second["meaning"]],term)
                same([x["consumer"] for x in scan["uses"]],["entry","return_to","definition"],term)
                v=f["position66"](req,answer,receipt=token)
                if not swapped:
                    bookmark=f["frozen"](req,"class",v)
                    old=answer["data"]
                else:
                    same(answer["data"],old,"等义换行")
                    same(f["reopen"](bookmark,req,"class",v),dict(status="refresh_scope"),"重排须重新核定位")
                counts["实读"]+=1
            # 入口仍用本名，来处改用该词合法别名。只撤别名不能再恢复这个位置。
            if term=="外圈":
                current=deepcopy(req)
                current["query"]["term"]="外路"
                same(f["reply"](current)["status"],"ok","互认原始词")
                same(f["reply"](current,"alias_revoked")["status"],"unavailable","来处单独撤权")
                same(f["reply"](dict(current,return_to=None),"alias_revoked")["status"],"ok","本名仍有权")
            if term=="斥候" and kind=="UnitType":
                # 旧称来自 G1，另一模式登记不能给 G2 标准旧称补证。
                src["words"]["G1"][2]["modes"]=["custom"]
                same(f["reply"](req)["status"],"unavailable","历史依据跨构建不跨模式")
                current=word_request(f,"standard","先遣","zh-CN",kind,member,build)
                same(f["reply"](current)["status"],"ok","本名独立")
        module["origin"]=runtime["origin"]=lambda:deepcopy(source)
        for mode in ("custom","standard"):
            q=word_request(f,mode,"coast","en-US")
            expected=dict(facts=dict(code="coast",modes=["standard","custom"]),gap="language")
            same(a["definition"]("G1","coast",q["ref"],raw=source,mode=mode,language="en-US"),
                 ("unverified",expected),"内层无译名，只给码与适用模式")
            for term,status in (("coast","refresh_scope"),("海岸","unavailable")):
                q=word_request(f,mode,term,"en-US")
                same(f["invoke"](q),(dict(schema=1,request=q["request"],status=status),None),"外层语言登记")
            for epoch,reader,env in ((9,"session-B",f["RECOVER"]),(12,"session-C",f["RESTORE"])):
                q=word_request(f,mode,"coast")
                q.update(epoch=epoch,reader=reader)
                out,token,_=word_trace(f,q,source,"/words/G1/5","definition",env)
                same(out["epoch"],epoch,"重授仅限当前读者")
                counts["重授"]+=1
    finally:
        module["origin"],runtime["origin"]=exported,internal
    print("跨构建、同号异类、别名与来处、语言",dict(counts))


def map_pages(f):
    """只改原登记、原行和原配置，课程的公开请求仍走既有 map.options。"""
    source=load(HERE/"12A-origin.json")
    module=f["lesson"]("A")
    runtime=module["origin"].__globals__
    exported,internal=module["origin"],runtime["origin"]
    src=deepcopy(source)
    # 词号、别名域不变，词录和词条同时换码，词录行次改变。配置必须依确切身份取。
    words=src["words"]["G1"]
    words[5]["code"]="coast-a"
    voc,=[r for r in src["vocabulary"] if r[:3]==["G1","Map","coast1"]]
    voc[3]="coast-a"
    src["vocabulary"].reverse()
    src["maps"]["coast1"]["foodTotal"].update(w=161,c=37)
    counter=[]
    def original():
        # 若入口、定义、配置重新取一次，后来的件有不同值，应被检查发现。
        counter.append(1)
        raw=deepcopy(src)
        raw["maps"]["coast1"]["foodTotal"].update(w=160+len(counter),c=36+len(counter))
        return raw
    try:
        module["origin"]=runtime["origin"]=original
        for mode in ("standard","custom"):
            counter.clear()
            q=word_request(f,mode,"coast-a")
            word,_,_=word_trace(f,q,src,"/words/G1/5","definition")
            same([word["data"]["facts"]["code"],len(counter)],["coast-a",1],"整件一次，原码可换")
            base=f["map_request"]("coast1",mode,2)
            base.update(page_size=1,return_to=deepcopy(q["return_to"]))
            base["return_to"]["field"]="map.options"
            all_rows=[("small",100),("wide",161)] if mode=="standard" else [("c1",37)]
            for i,(label,value) in enumerate(all_rows):
                counter.clear()
                out,_,scan=word_trace(f,base,src,"/words/G1/5","map.options")
                one,=out["data"]["facts"]["options"]
                count=len(all_rows)
                same([one["option"],one["food"]["value"],len(counter)],[label,value,1],"同件取数")
                same([scan["page"][k] for k in ("start","end","total","last")],[i,i+1,count,one],"实际页")
                ids=[0,1] if mode=="standard" else [2]
                selected,=[x for x in scan["events"] if x["op"]=="map_query"]
                same(selected["decision"]["profiles"],["/maps/coast1/profiles/"+str(j) for j in ids],
                     "配置核过的原行")
                same(bool(out["next"]),i+1<count,"不设无效续页")
                if out["next"]:
                    second=dict(deepcopy(base),cursor=out["next"])
                    base=deepcopy(second)
            if mode=="standard":
                module["origin"]=runtime["origin"]=lambda:deepcopy(src)
                for change,reason in (("expired_rights","unavailable"),("current_changed","refresh_scope")):
                    same(f["invoke"](second,change),(dict(schema=1,request=second["request"],status=reason),None),
                         "失权优先于刷新")
                for which in ("换序","换值","重号"):
                    changed=deepcopy(src)
                    grid=changed["maps"]["coast1"]
                    if which=="换序":
                        grid["profiles"].reverse()
                    elif which=="换值":
                        grid["foodTotal"]["w"]=162
                    else:
                        changed["words"]["G1"].append(deepcopy(words[5]))
                    module["origin"]=runtime["origin"]=lambda:deepcopy(changed)
                    reason="unavailable" if which=="重号" else "refresh_scope"
                    same(f["invoke"](second),(dict(schema=1,request=second["request"],status=reason),None),
                         "材料变化先核词再核页")
                module["origin"]=runtime["origin"]=original
    finally:
        module["origin"],runtime["origin"]=exported,internal
    print("词码和可见配置同换，标准两页、自定义一页，另核权利和原料变化")


def independent_maps(f):
    """原名和别名材料的变化，不替代本地图登记和用途。已知控制与未登记给定态分别核。"""
    totals=Counter()
    for mode in ("standard","custom"):
        request=f["map_request"]("coast1",mode,2)
        base=f["reply"](request)
        for env in ["name_"+x for x in names_table()]+["alias_revoked","hidden_tech","rename_G2"]:
            out,ticket=f["invoke"](request,env)
            same(out,base,("无关原词不得影响地图",mode,env))
            record=f["read66"](request,out,env,receipt=ticket)
            same([record["environment"],record["name_scan"]["conditions"],record["map_scenario"]],
                 [env,env,"base"],"真实环境和调用情境")
            old=dict(request,epoch=6)
            same(f["invoke"](old,env),(dict(schema=1,request=old["request"],status="refresh_scope"),None),
                 "仍有权，旧代刷新")
            totals["无关变化保留"]+=1
        for denied in ("map_denied","expired_rights","name_typo","map_typo","other"):
            for epoch in (6,7):
                same(f["invoke"](dict(request,epoch=epoch),denied),
                     (dict(schema=1,request=request["request"],status="unavailable"),None),
                     ("本项拒绝",mode,denied,epoch))
                totals["拒绝"]+=1
        same(f["invoke"](dict(request,epoch=6),"map_food_missing"),
             (dict(schema=1,request=request["request"],status="refresh_scope"),None),"有权局部缺值旧代先刷新")
        partial,t=f["invoke"](request,"map_food_missing")
        expected=deepcopy(base["data"])
        for option in expected["facts"]["options"]:
            del option["food"]
        expected["gap"]="food"
        verdict="choose_identity" if mode=="standard" else "unverified"
        same([partial["status"],partial["data"]],[verdict,expected],"缺食不推零，尺寸仍可见")
        record=f["read66"](request,partial,"map_food_missing",receipt=t)
        same(record["map_scenario"],"map_food_missing","缺食有据")
        same(f["reply"](request),base,"补齐恢复")
        totals["局部缺食"]+=1
    print("两模式配置，另逐项核旧授权代次",dict(totals))



def outer_source(src,side,change):
    """只改词录，不更动独立布局、原轨或两侧对应。"""
    raw=deepcopy(src)
    build,member="G"+str(side),"outer"+str(side)
    vocabulary=raw["vocabulary"]
    words=raw["words"][build]
    name,=[v for v in vocabulary if v[:3]==[build,"GameRule",member]]
    word,=[v for v in words if (v["kind"],v["id"])==("GameRule",member)]
    if change=="重词":
        vocabulary.append(name.copy())
    elif change=="缺词":
        words.remove(word)
    elif change=="缺词录":
        vocabulary.remove(name)
    elif change=="重复词条":
        words.append(deepcopy(word))
    elif change=="非法修订":
        word["revision"]=True
    elif change=="错语言":
        name[4]="en-US"
    elif change=="错码":
        name[3]="outer-new"
    elif change=="换码":
        name[3]=word["code"]="outer-new"
    elif change=="替换身份":
        name[2]=word["id"]="otherroute"
    elif change=="同码异项":
        vocabulary.append([build,"GameRule","otherroute","outer","zh-CN","无关项"])
        words.append(dict(word,id="otherroute",name="无关项",aliases=[]))
    elif change=="异类同号":
        vocabulary.append([build,"UnitType",member,"outer","zh-CN","无关项"])
        words.append(dict(word,kind="UnitType",name="无关项",aliases=[]))
    elif change=="其他模式":
        words.append(dict(word,modes=["custom"],meaning="另一模式"))
    elif change!="恢复":
        raise AssertionError(change)
    return raw


def checked_read(f,req,env=""):
    out,ticket=f["invoke"](req,env)
    links(req,out)
    if "data" not in out:
        same([sorted(out),ticket],[["request","schema","status"],None],"拒绝不签读边")
        return out,None
    edge=f["read66"](req,out,env,receipt=ticket)
    same([edge["request"],edge["proof"],edge["environment"]],[req,out["proof"],env],"同一原始问答")
    return out,edge


def route_roles(f,main,ports):
    """以实读原问为控制，分别固定布局和变动词录。公开回答要与实际授权域逐字段一致。"""
    base=load(HERE/"12A-origin.json")
    cases=[(p["request"],"") for p in main]+[(ports["m"+str(i)]["request"],ports["m"+str(i)]["given"])
                                            for i in range(1,10)]
    # 去掉回位才能独立观察布局和词录的作用。保留 w0 里明示的词。
    cases.extend((dict(p["request"],request="plain"+str(i),return_to=None),"")
                 for i,p in enumerate(main[:4]) if i!=2)
    before=[checked_read(f,q,env)[0] for q,env in cases]
    ex=f["case_messages"]("outer")
    module=f["lesson"]("A")
    runtime=module["origin"].__globals__
    exported,internal=module["origin"],runtime["origin"]
    totals=Counter()
    try:
        for side in (1,2):
            for label in ("重词","缺词","缺词录","重复词条","非法修订","错语言","错码","替换身份",
                          "换码","同码异项","异类同号","其他模式","恢复"):
                material=outer_source(base,side,label)
                module["origin"]=runtime["origin"]=lambda:deepcopy(material)
                lost=side==1 and label not in ("换码","同码异项","异类同号","其他模式","恢复")
                for (q,env),original in zip(cases,before):
                    name=q["request"]
                    answer,edge=checked_read(f,q,env)
                    blocked=lost and name in ("w0","w1","w3","plain0")
                    expected=dict(schema=1,request=name,status="unavailable") if blocked else original
                    same(answer,expected,(side,label,name))
                    if edge:
                        if name[0]=="m" or name in ("w2","w4","w5","plain1","plain3"):
                            same("name_scan" in edge,False,"不依赖中文词录")
                        if name not in ("m8",):
                            check_layout_trace(edge,material,q)
                    totals["受影响拒绝" if blocked else "保留原答"]+=1
                for x in ex[1:4]:
                    q,env=x["request"],x["given"]
                    answer,edge=checked_read(f,q,env)
                    if lost or side==1 and label=="换码":
                        same(answer["status"],"unavailable","原码词已撤或换码")
                    else:
                        same(answer["status"],"ok","原词未变")
                    totals["实例与原位"]+=1
    finally:
        module["origin"],runtime["origin"]=exported,internal
    print("双侧词录分别变更，含回位、无来处、比赛九态与原码实例",dict(totals))

def check_layout_trace(edge,material,q):
    """答复对应同次选用的原登记、实数、规则和配对。"""
    name=q["request"]
    trace=edge["layout_scan"]
    events=trace["events"]
    fixture=load(W/"fixture.json")
    expected={"member","layout"}
    if name in ("w1","plain1","w5"):
        expected.add("pair")
    if name not in ("w1","plain1","w3","plain3","m1"):
        expected.add("route")
    same(sorted(set(e["op"] for e in events)),sorted(expected),name+" 实读类型")
    same([j for use in trace["uses"] for j in range(use["start"],use["end"])],
         list(range(len(events))),name+" 连续定位")
    sides=set()
    for event in events:
        op=event["op"]
        same(event["status"],"ok",name+" 已核来源")
        if op=="pair":
            same(event["decision"],{"delta":16,"issues":[]},"配对方向")
        else:
            side=event["selector"]["build"]
            sides.add(side)
            same(event["decision"]["ref"],{"id":"outer"+side[-1],"revision":1,"kind":"GameRule"},"原登记")
        for path,row in event["reads"].items():
            if op in ("member","pair"):
                file="12A-origin.json"
                source=material
                same(path.split("/")[1],"routeMembers" if op=="member" else "routePairs","登记与配对相互独立")
            else:
                file="fixture.json"
                source=fixture
            for node in path.split("/")[1:]:
                source=source[int(node)] if isinstance(source,list) else source[node]
            expected_row=dict(file=file,locator=path,present=True,value=source)
            if path=="/rules":
                fields=sorted(("preparation_ms","motion","party","endpoint","speed_u_per_s","rounding"))
                expected_row.update(value={k:source[k] for k in fields},fields=fields)
                same(event["skipped"],{"/rules/short_only_if_clear":"other_road"},"外路不借近路条件")
            same(row,expected_row,name+" "+path)
    same(sorted(sides),["G1","G2"] if "pair" in expected else ["G1"],name+" 实际两侧")


def registration_matrix(f,main,ports):
    """在内存替换整份目录或固定原件，原题、无来处、单独反例与整套替换都走实际入口。"""
    module=f["lesson"]("A")
    runtime=module["origin"].__globals__
    source=load(HERE/"12A-origin.json")
    fixture=load(W/"fixture.json")
    original=module["origin"],runtime["origin"],runtime["read"]
    cases=[(row["request"],row.get("given","")) for row in main+[ports["m"+str(i)] for i in range(1,10)]]
    whole=deepcopy(main[5]["request"])
    whole["request"]="bundle"
    whole["query"].update(mode="ruleset",replace=[{"field":"bundle","from":f["ref"]("Recording","book1"),
                                                  "to":f["ref"]("Recording","book2")}])
    counter=deepcopy(main[3]["request"])
    counter.update(request="counter",return_to=None)
    counter["query"]["relations"]=["counter"]
    cases.extend([(whole,""),(counter,""),(main[3]["request"],"contradictory_conditions")])
    control=[checked_read(f,*row)[0] for row in cases]
    total=Counter()

    def verify(scope,missing,which,cause=None):
        invalid="unverified" if missing else "conflict"
        for (q,env),standard in zip(cases,control):
            name=q["request"]
            test=(scope,which,name,env)
            out,edge=checked_read(f,q,env)
            total[scope]+=1
            if name=="counter" or env=="contradictory_conditions" or name=="m8":
                same("layout_scan" in edge,False,test)
            pair=name in ("w1","w5","bundle")
            change=None
            if name not in ("counter","m7","m8") and env!="contradictory_conditions":
                if scope in ("登记","端值") and (which=="left" or pair):
                    if scope=="登记" and name in ("w0","w1","w5"):
                        same([out["status"],edge],["unavailable",None],test)
                        continue
                    if which=="right" or name=="w1":
                        change=which+("_missing" if missing else "_conflict")
                    else:
                        change="requires" if name=="w3" else "layout"
                if scope=="配对" and pair:
                    change=("mapping" if name=="w1" else "mapping_missing") if missing else "mapping_conflict"
                if scope=="规则" and name not in ("w1","w3","m1"):
                    change="speed" if missing and which=="speed_u_per_s" else "rules"
            if not change:
                same(out,standard,test)
                continue
            data=out["data"]
            if name in ("m5","m6"):
                change=[change,"tactic_missing" if name=="m5" else "tactic_incompatible"]
            same([out["status"],data["gap"]],[invalid,change],test)
            events=edge["layout_scan"]["events"]
            build="G2" if which=="right" else "G1"
            if scope=="登记":
                key={"删除":"registration","重登":"registration","错号":"ref","布尔修订":"ref",
                     "错位置":"locator","错模式":"mode","错单位":"unit","错角色":"role"}[cause]
                ptr="/routeMembers" if key=="registration" else "/routeMembers/"+str(int(which=="right"))+"/"+key
                field="member."+key
            elif scope=="配对":
                build="G1+G2"
                key=["left","right","unit","program","role"][which] if type(which) is int else "mapping"
                ptr="/routePairs" if key=="mapping" else "/routePairs/0/"+str(which)
                field="pair."+key
            elif scope=="端值":
                field,ptr="layout.distance","/layouts/"+build+"/outer_u"
            elif scope=="规则":
                field,ptr="rules."+which,"/rules/"+which
            else:
                raise AssertionError(test)
            expected=[dict(build=build,road="outer",field=field,source=ptr,status=invalid)]
            issue_projection(data,events,expected,test)
            same(edge["layout_scan"]["issues"],expected,test)
            data={k:v for k,v in data.items() if k!="items"}
            if scope=="配对":
                trace,=[ev for ev in events if ev["op"]=="pair"]
                same(trace["status"],invalid,test)
            if name=="w1":
                facts=deepcopy(standard["data"]["facts"])
                if scope!="配对":
                    facts.pop(which)
                same(data,dict(gap=change,facts=facts),test)
            elif name in ("bundle","w5") and (scope=="配对" or which=="right"):
                expected=deepcopy(standard["data"])
                expected.pop("hypothesis")
                same(data,dict(expected,gap=change),test)
            elif name=="w3":
                facts=deepcopy(standard["data"]["facts"])
                facts.pop("requires")
                same(data["facts"],facts,test)
            elif name=="w0" and scope=="规则":
                same(data,dict(gap=change,facts={"distance":standard["data"]["facts"]["distance"]}),test)
            else:
                same(sorted(set(data)&{"derived","hypothesis"}),[],test)

    try:
        module["origin"]=runtime["origin"]=lambda:deepcopy(raw)
        runtime["read"]=lambda p:deepcopy(mock) if p.name=="fixture.json" else original[2](p)
        mock=deepcopy(fixture)
        for i in range(4):
            for cause in ("删除","重登","布尔修订","错位置","错模式","错单位","错角色","错号"):
                raw=deepcopy(source)
                table=raw["routeMembers"]
                row=table[i]
                if cause=="删除":
                    table.remove(row)
                elif cause=="重登":
                    table.append(deepcopy(row))
                elif cause=="布尔修订":
                    row["ref"]["revision"]=True
                elif cause=="错号":
                    row["ref"]["id"]="otherroute"
                else:
                    row[{"错位置":"locator","错模式":"mode","错单位":"unit","错角色":"role"}[cause]]="unknown"
                verify("登记" if i<2 else "近路登记",cause=="删除",("left","right")[i%2],cause)
        for i in range(2):
            for change in ("删除","重复",0,1,2,3,4):
                raw=deepcopy(source)
                table=raw["routePairs"]
                if change=="删除":
                    table.pop(i)
                elif change=="重复":
                    table.append(deepcopy(table[i]))
                else:
                    table[i][change]="unknown"
                verify("配对" if i==0 else "近路配对",change=="删除",change)
        raw=deepcopy(source)
        raw["routeMembers"].reverse()
        raw["routePairs"].reverse()
        verify("逆序",False,"reverse")
        for path in (("layouts","G1","outer_u"),("layouts","G2","outer_u"),
                     ("rules","speed_u_per_s"),("rules","party"),("rules","short_only_if_clear")):
            for missing in (False,True):
                mock=deepcopy(fixture)
                row=mock
                for node in path[:-1]:
                    row=row[node]
                if missing:
                    row.pop(path[-1])
                else:
                    row[path[-1]]=False
                if path[0]=="layouts":
                    verify("端值",missing,"left" if path[1]=="G1" else "right")
                else:
                    verify("近路条件" if path[1]=="short_only_if_clear" else "规则",missing,path[1])
        for left in (None,False):
            for right in (None,False):
                mock=deepcopy(fixture)
                mock["layouts"]["G1"]["outer_u"]=left
                mock["layouts"]["G2"]["outer_u"]=right
                answer,edge=checked_read(f,*cases[1])
                status="unverified" if left is right is None else "conflict"
                gaps=[k+("_missing" if v is None else "_conflict") for k,v in (("left",left),("right",right))]
                expected=[dict(build=b,road="outer",field="layout.distance",source="/layouts/"+b+"/outer_u",
                               status="unverified" if v is None else "conflict") for b,v in (("G1",left),("G2",right))]
                issue_projection(answer["data"],edge["layout_scan"]["events"],expected,"双缺与冲突")
                same(edge["layout_scan"]["issues"],expected,"同次两侧")
                data={k:v for k,v in answer["data"].items() if k!="items"}
                same([answer["status"],data],[status,dict(facts={},gap=gaps)],"双缺与冲突")
                total["双侧并发"]+=1
    finally:
        module["origin"],runtime["origin"],runtime["read"]=original
    print("显式登记、图谱、反例、替换与双侧取证",dict(total))

def route_reopen(f,main,ports):
    """以原位置 66 重走此刻授权。相同显示内容不足以恢复换过取件的旧位置。"""
    module=f["lesson"]("A")
    runtime=module["origin"].__globals__
    source=load(HERE/"12A-origin.json")
    saved=module["origin"],runtime["origin"]
    tally=Counter()
    try:
        module["origin"]=runtime["origin"]=lambda:deepcopy(raw)
        for index in (0,1,3):
            raw=deepcopy(source)
            q=main[index]["request"]
            out,t=f["invoke"](q)
            view=f["position66"](q,out,receipt=t)
            bind=f["frozen"](q,"lesson",view)
            for case in ("缺原词","撤登记","登记换位","配对换位","配对冲突","近路缺证","恢复"):
                raw=deepcopy(source)
                expected="ok"
                if case=="缺原词":
                    raw=outer_source(source,1,"缺词")
                    expected="unavailable"
                elif case=="撤登记":
                    raw["routeMembers"].pop(0)
                    expected="refresh_scope" if index==3 else "unavailable"
                elif case=="登记换位":
                    raw["routeMembers"].reverse()
                    expected="refresh_scope"
                elif case in ("配对换位","配对冲突"):
                    if case=="配对换位":
                        raw["routePairs"].reverse()
                    else:
                        raw["routePairs"]*=2
                    if index==1:
                        expected="refresh_scope"
                elif case=="近路缺证":
                    raw["routeMembers"].pop(2)
                now,stamp=f["invoke"](q)
                current=f["position66"](q,now,receipt=stamp) if stamp else None
                if expected=="unavailable":
                    same([now["status"],stamp],["unavailable",None],case)
                if case in ("登记换位","配对换位") or expected=="ok":
                    same(now,out,case+" 字面回答相同")
                result=f["reopen"](bind,q,"lesson",current)
                want=dict(status=expected)
                if expected=="ok":
                    want.update(return_to=q["return_to"])
                same(result,want,(case,index))
                tally[expected]+=1
        for road in ("short","outer"):
            for clear in (False,True,None):
                for missing in ("outer1","short1","outer2","short2",None):
                    raw=deepcopy(source)
                    raw["routeMembers"]=[r for r in raw["routeMembers"] if r["ref"]["id"]!=missing]
                    ref=f["ref"]
                    state=dict(route=road,terrain=ref("TerrainType","road"),clear=clear,party=4,same_speed=True)
                    ctx=dict(scenario_mode="hypothetical",actor=ref("UnitType","courier"),
                             target=ref("Map","drill"),at_ms=1512000,state=state)
                    q=dict(ports["h1"]["request"],request="travel1",ref=ref("GameRule",road+"1"),
                           query=dict(mode="evaluate",field="route.travel_ms",context=ctx))
                    out,edge=checked_read(f,q)
                    status="ok" if clear else ("unverified" if clear is None else "inapplicable")
                    if missing==road+"1":
                        status="unavailable"
                    same(out["status"],status,("行程",road,clear,missing))
                    if edge:
                        types=[e["op"] for e in edge["layout_scan"]["events"]]
                        same(types,["member"]+(["route","layout","member"] if clear else []),"未通行不取数")
                    tally["附题行程"]+=1
    finally:
        module["origin"],runtime["origin"]=saved
    print("旧位置与道路附题",dict(tally))



def position_scope(f,main,ports):
    """实答、实际反例和所取布局均须一致。无此种视图的题不能回用空凭据。"""
    cases=[]
    for item in main:
        for row in (item,item["degrade"],item["deny"],item["recover"]):
            cases.append((row.get("request",item["request"]),row.get("given","")))
    cases.extend((r["request"],r["given"]) for r in ports.values())
    tally=Counter()
    for q,given in cases:
        answer,receipt=f["invoke"](q,given)
        if receipt is None:
            tally["拒绝无凭据"]+=1
            continue
        view=f["position66"](q,answer,given,receipt=receipt)
        allowed=q["op"] in ("diff","graph") or (q["op"]=="wiki" and q["query"]["mode"] in ("search","entry"))
        saved=f["frozen"](q,"course",view)
        if allowed:
            same(view["answer"],{k:v for k,v in answer.items() if k!="request"},"请求号外实答逐字段")
            tally["课堂名称"]+=1
        else:
            same(view,None,"非课堂范围不提供名称回位")
            tally["无名称视图"]+=1
        want="ok" if allowed else "build_required" if given=="build_missing" else "refresh_scope"
        same(f["reopen"](saved,q,"course",view,given)["status"],want,q["request"])
        for old,new in ((view,None),(None,view)):
            expect="build_required" if given=="build_missing" else "refresh_scope"
            binding=f["frozen"](q,"course",old)
            same(f["reopen"](binding,q,"course",new,given)["status"],expect,q["request"])
            same(f["reopen"](binding,q,"course",new,"expired_rights"),dict(status="unavailable"),q["request"])
    same(tally,{"拒绝无凭据":8,"课堂名称":17,"无名称视图":29},"54 题的视图区分")

    def state(q,given=""):
        ans,cert=f["invoke"](q,given)
        v=f["position66"](q,ans,given,receipt=cert)
        return ans,v

    for index,env in ((0,"speed_missing"),(1,"right_missing"),(1,"mapping_missing"),
                      (3,"counter_hidden"),(3,"counter_no_protocol"),(3,"counter_no_choice"),
                      (3,"counter_no_arrival"),(3,"counter_no_task"),(3,"contradictory_conditions")):
        q=main[index]["request"]
        first,original=state(q)
        changed,now=state(q,env)
        same(first==changed,False,env)
        frozen=f["frozen"](q,"course",original)
        same(f["reopen"](frozen,q,"course",now,env),dict(status="refresh_scope"),env)
        same(f["reopen"](frozen,q,"course",state(q)[1])["status"],"ok",env)
        tally["变化与复原"]+=1

    # 只换原件行次或实到秒，图谱仍然显示同一项“反例”。旧 66 已不能证明本次取件。
    q=main[3]["request"]
    ans,v=state(q)
    frozen=f["frozen"](q,"course",v)
    runtime=f["counter_scan"].__globals__
    original=runtime["csv"]
    try:
        for cause in ("换位","晚一秒"):
            class TrialRows:
                @staticmethod
                def DictReader(stream):
                    rows=list(original.DictReader(stream))
                    same([rows[2]["match"],rows[2]["opportunity"]],["FG-02","B"],"反例原行")
                    if cause=="换位":
                        rows[2],rows[3]=rows[3],rows[2]
                    else:
                        rows[2]["arrive_rel_s"]="4"
                    return rows
            runtime["csv"]=TrialRows
            current,now=state(q)
            same(current,ans,"反例显示相同")
            same(now["counter"]==v["counter"],False,"实际原件变化")
            same(f["reopen"](frozen,q,"course",now),dict(status="refresh_scope"),cause)
            tally["同答异证"]+=1
    finally:
        runtime["csv"]=original
    print("课堂回位适用范围、实际反例、失权与恢复",dict(tally))



def travel_query(f,ports,road,clear=True):
    ref=f["ref"]
    state=dict(route=road,terrain=ref("TerrainType","road"),clear=clear,party=4,same_speed=True)
    context=dict(scenario_mode="hypothetical",actor=ref("UnitType","courier"),
                 target=ref("Map","drill"),at_ms=1512000,state=state)
    return dict(ports["h1"]["request"],request="travel-"+road,ref=ref("GameRule",road+"1"),
                query=dict(mode="evaluate",field="route.travel_ms",context=context))


def bundle_query(f,main):
    whole=deepcopy(main[5]["request"])
    whole["request"]="bundle"
    whole["query"].update(mode="ruleset",replace=[{"field":"bundle","from":f["ref"]("Recording","book1"),
                                                  "to":f["ref"]("Recording","book2")}])
    return whole


def rule_defects(road,invalid,missing,build="G1"):
    """先据题面列缺、错，再查本次调用的 66 和客户看到的每条处置依据。"""
    rows=[]
    for field,verdict in [(key,"conflict") for key in invalid]+[(key,"unverified") for key in missing]:
        if field=="short_only_if_clear" and road=="outer":
            continue
        rows.append(dict(build=build,road=road,status=verdict,field="rules."+field,source="/rules/"+field))
    return sorted(rows,key=lambda x:x["field"])


def issue_projection(data,events,expected,tag):
    seen={}
    for event in events:
        for issue in event["decision"].get("issues",[]):
            key=issue["build"]+"."+issue["road"]+"."+issue["field"]
            same(seen.setdefault(key,issue),issue,(tag,key,"同次重复检查一致"))
    same([seen[k] for k in sorted(seen)],expected,(tag,"原记录"))
    visible=[dict(field=x["build"]+"."+x["road"]+"."+x["field"],status=x["status"],
                  gaps=[x["source"]]) for x in expected]
    same(data.get("items",[]),visible,(tag,"逐项检查结果"))


def mixed_rules(f,main,ports):
    from itertools import permutations
    course=load(W/"fixture.json")
    runtime=f["lesson"]("A")["origin"].__globals__
    read=runtime["read"]
    invalid=dict(rounding="floor_ms",party=3,endpoint="exclusive",motion="fast",
                 speed_u_per_s=0,preparation_ms=True)
    questions=[r["request"] for r in main]+[ports["m"+str(j)]["request"] for j in (1,2,3,4)]
    extra=[bundle_query(f,main)]+[travel_query(f,ports,road) for road in ("outer","short")]
    standard={q["request"]:checked_read(f,q)[0] for q in questions+extra}
    count=Counter()

    def test(q,wrong,missing,label):
        name=q["request"]
        road="short" if name=="travel-short" else "outer"
        selected=[] if name in ("w1","w3","m1") else rule_defects(road,wrong,missing)
        answer,edge=checked_read(f,q)
        tag=(name,label,list(wrong),missing)
        data=answer["data"]
        events=edge["layout_scan"]["events"]
        rule_uses=[ev for ev in events if ev["op"]=="route"]
        if name in ("w1","w3","m1"):
            same(rule_uses,[],(tag,"不借规则"))
        issue_projection(data,events,selected,tag)
        same(edge["layout_scan"].get("issues",[]),selected,(tag,"同次汇总"))
        for event in rule_uses:
            fields=sorted(set(invalid)|({"short_only_if_clear"} if road=="short" else set()))
            evidence=event["reads"]["/rules"]
            same(evidence["fields"],fields,tag)
            same(evidence["value"],{k:current["rules"][k] for k in fields if k in current["rules"]},tag)
        if not selected:
            same(answer,standard[name],(tag,"独立原答"))
            count[label+"保留"]+=1
            return
        verdict="conflict" if any(v["status"]=="conflict" for v in selected) else "unverified"
        same(answer["status"],verdict,tag)
        event,=rule_uses
        same(event["status"],verdict,tag)
        same(event["selector"],dict(build="G1",road=road),tag)
        same(sorted({x["selector"].get("build") for x in events if x["op"] in ("layout","route")}),
             ["G1"],(tag,"基线未证，不读替换数值"))
        only_speed=len(selected)==1 and selected[0]["field"]=="rules.speed_u_per_s"
        gap=("speed" if only_speed and verdict=="unverified" else "rules") if len(selected)==1 else [
             item["field"] for item in selected]
        same(data["gap"],gap,tag)
        actual={k:v for k,v in data.items() if k not in ("gap","items")}
        if name=="w0":
            expect=dict(facts={"distance":standard[name]["data"]["facts"]["distance"]})
        elif name in ("w2","w4","w5","bundle","m4"):
            expect=dict(facts=dict(ready_ms=1512000))
        else:
            expect={}
        same(actual,expect,(tag,"不丢独立事实，不给无据结果"))
        count[label+verdict]+=1

    try:
        current=deepcopy(course)
        runtime["read"]=lambda p:deepcopy(current) if p.name=="fixture.json" else read(p)
        for bad,absent in permutations(invalid,2):
            current=deepcopy(course)
            wrong={bad:invalid[bad]}
            current["rules"].update(wrong)
            current["rules"].pop(absent)
            for query in questions:
                test(query,wrong,[absent],"原300")
            for query in extra:
                test(query,wrong,[absent],"附加组合")
        same([count["原300conflict"],count["原300保留"]],[210,90],"原退件")
        inputs=[]
        for key,value in dict(invalid,short_only_if_clear=False).items():
            inputs.extend([({key:value},[]),({},[key]),({key:[]},[])])
        inputs.extend([
            (dict(rounding="floor_ms",party=True),["speed_u_per_s","motion"]),
            (dict(preparation_ms=1,speed_u_per_s=False,endpoint=0),["rounding","party","motion"]),
            (dict(speed_u_per_s=-1,short_only_if_clear=1),["party","motion"]),
            (dict(short_only_if_clear=1),["endpoint"]),
            (dict(party=4.0,rounding=True),["preparation_ms","speed_u_per_s"]),
            (dict(invalid,short_only_if_clear=False),[]),
            ({},list(invalid)+["short_only_if_clear"]),
            ({},[])])
        for wrong,missing in inputs:
            current=deepcopy(course)
            current["rules"].update(wrong)
            for field in missing:
                del current["rules"][field]
            for query in questions+extra:
                test(query,wrong,missing,"独立")
        # 已知前提不成立、不明或失权时不以排查问题为由读其他规则。
        current=deepcopy(course)
        current["rules"]["party"]=3
        current["rules"].pop("speed_u_per_s")
        for road in ("short","outer"):
            for clear in (False,None):
                answer,edge=checked_read(f,travel_query(f,ports,road,clear))
                same(answer["status"],"inapplicable" if clear is False else "unverified",road)
                same([ev["op"] for ev in edge["layout_scan"]["events"]],["member"],"未证通行")
                count["不越过先决条件"]+=1
        for q in questions+extra:
            same(checked_read(f,q,"expired_rights"),(dict(schema=1,request=q["request"],status="unavailable"),None),
                 "无权不投影问题")
            count["无权"]+=1
        for i in (2,4,5):
            qa=main[i]["request"]
            answer,edge=checked_read(f,qa,"missing_formation")
            same(answer["status"],"unverified","编队未证")
            same([e["op"] for e in edge.get("layout_scan",{}).get("events",[]) if e["op"]=="route"],[],
                 "未证编队不取行军规则")
            count["编队未证"]+=1
        q=main[0]["request"]
        answer,edge=checked_read(f,q,"speed_missing")
        same(answer["status"],"unverified","原速度证明整件未取")
        same("items" in answer["data"],False,"不推测未读原件")
        same([e["op"] for e in edge["layout_scan"]["events"] if e["op"]=="route"],[],"未读原件")
        current=deepcopy(course)
        for q in questions+extra:
            same(checked_read(f,q)[0],standard[q["request"]],"恢复后重读")
            count["恢复"]+=1
    finally:
        runtime["read"]=read
    print("按实取规则逐项判定，单缺、相斥、并存、未取与恢复",dict(count))



def travel_values(f,main,ports):
    """在同份课程上独立上取整，覆盖零余量及两侧不同速度，不得重读旧默认。"""
    original=load(W/"fixture.json")
    runtime=f["lesson"]("A")["origin"].__globals__
    saved=runtime["read"]
    counts=Counter()
    base=[row["request"] for row in main]+[ports["m"+str(i)]["request"] for i in range(1,5)]
    extra=[(travel_query(f,ports,x),"") for x in ("outer","short")]
    whole=bundle_query(f,main)
    cases=[(q,"") for q in base]+extra+[(whole,""),(whole,"double_right_speed"),
                                       (main[5]["request"],"double_right_speed")]
    try:
        runtime["read"]=lambda p:deepcopy(mock) if p.name=="fixture.json" else saved(p)
        for left,right,short in ((95,79,47),(84,100,36),(96,96,1),(97,95,91),(144,180,20)):
            for speed in (1,2,3,7):
                mock=deepcopy(original)
                mock["layouts"]["G1"].update(outer_u=left,short_u=short)
                mock["layouts"]["G2"]["outer_u"]=right
                mock["rules"]["speed_u_per_s"]=speed
                duration=ceil(Fraction(left*1000,speed))
                margin=48000-duration
                for q,env in cases:
                    name=q["request"]
                    answer,edge=checked_read(f,q,env)
                    tag=(name,left,right,speed,env)
                    same(answer["status"],"ok",tag)
                    data=answer["data"]
                    values=data.get("derived",{})
                    if name=="w0":
                        same([values["duration"]["value"],data["facts"]["speed"]["value"]],[duration,speed],tag)
                    elif name=="w1":
                        same(values["delta"]["value"],right-left,tag)
                    elif name=="w3":
                        same(sorted(data["facts"]),["counter","current","requires"],tag)
                    elif name=="w4":
                        same([values["latest_ms"],values["margin"]["value"]],[1560000-duration,margin],tag)
                    elif name=="m1":
                        same(data["facts"]["outer"]["value"],left,tag)
                    elif name.startswith("travel-"):
                        value=ceil(Fraction((short if name.endswith("short") else left)*1000,speed))
                        same(data["hypothesis"]["duration"]["value"],value,tag)
                    elif name in ("w2","m2","m3","m4"):
                        same(values["M"]["duration"]["value"],duration,tag)
                        if name=="m3":
                            same(values["input"]["first_slack"]["value"],margin,tag)
                        elif name!="m2":
                            same([values["L"]["first_slack"]["value"],values["L"]["possible"]],
                                 [margin,margin>=0],tag)
                    else:
                        replacement=edge["layout_scan"]["replacement"]
                        ruleset=name=="bundle"
                        target_speed=2*speed if ruleset and env=="double_right_speed" else speed
                        alt=ceil(Fraction(right*1000,target_speed))
                        branch=data["hypothesis"]
                        same([values["base_slack"]["value"],branch["outer"]["value"],branch["duration"]["value"],
                              branch["margin"]["value"],branch["feasible"]],
                             [margin,right,alt,48000-alt,alt<=48000],tag)
                        course=replacement["course"]
                        same([replacement["mode"],course["distance"],course["ref"]["id"],course["rules"]["speed_u_per_s"]],
                             [q["query"]["mode"],right,"outer2" if ruleset else "outer1",target_speed],tag)
                        same([ev["selector"]["build"] for ev in edge["layout_scan"]["events"] if ev["op"]=="route"],
                             ["G1","G2"] if ruleset else ["G1"],tag)
                    counts[name]+=1
    finally:
        runtime["read"]=saved
    print("正向复算两端、两路、比赛、复盘与两种替换",sum(counts.values()),dict(counts))

def small_graph(f,main):
    """从同一条目的实际来处读先修和原反例。候选与本页证据分别核。"""
    q=dict(main[3]["request"],page_size=1)
    both=["requires","counter"]
    proof={"requires":"layout1","counter":"counter"}
    refs={"requires":f["ref"]("GameRule","outer1"),"counter":f["ref"]("Case","case2")}
    tally=Counter()

    def snapshot(query,keys,at=0,env=""):
        out,edge=checked_read(f,query,env)
        visible=keys[at:at+1]
        last=[visible[0],refs[visible[0]],proof[visible[0]]] if visible else None
        facts=dict(current=q["ref"])
        for k in visible:
            facts[k]=[refs[k]]
        same(out["status"],"ok","图谱读页")
        same(out["data"]["facts"],facts,"只给本页边")
        wants=["clause"]+[proof[k] for k in visible]
        same([item["ref"]["id"] for item in out["proof"]],wants,"仅本页 65")
        end=at+len(visible)
        page=dict(start=at,end=end,total=len(keys),last=last,more=end<len(keys))
        same(bool(out.get("next")),page["more"],"是否仍有页")
        same(edge["hits"],len(visible),"本页有效边数")
        same(edge["graph_scan"],dict(selector=query["query"],conditions=env,candidates=keys,
                                     visible=visible,page=page),"先核有权候选后核页")
        same(bool(edge.get("counter_scan")),"counter" in keys,"候选中实际读取反例")
        same(bool(edge.get("layout_scan")),"requires" in keys,"候选中实际读取前提")
        if "counter" in keys:
            same(edge["counter_scan"]["locator"],"case/FG-02/B","反例原件")
        tally["读页" if visible else "空页"]+=1
        return out

    def stop(query,env="",code="refresh_scope"):
        same(checked_read(f,query,env),(dict(schema=1,request=query["request"],status=code),None),
             (env,"续读不泄露旧页"))
        tally[code]+=1

    one=snapshot(q,both)
    more=dict(q,cursor=one["next"],request="second")
    two=snapshot(more,both,1)
    same(snapshot(q,both),one,"重读首页")
    same(snapshot(more,both,1),two,"重读末页")
    for key,env in (("requires","requires_hidden"),("counter","counter_hidden"),
                    ("counter","counter_no_protocol"),("counter","counter_no_arrival"),
                    ("counter","counter_no_task"),("counter","counter_no_choice")):
        stop(more,env)
        snapshot(q,[k for k in both if k!=key],env=env)
        single=dict(q,query=dict(q["query"],relations=[key]))
        snapshot(single,[],env=env)
    snapshot(dict(q,query=dict(q["query"],direction="in")),[])
    for changes in (dict(page_size=2),dict(epoch=6),dict(return_to=None),
                    dict(return_to=dict(q["return_to"],scroll=14)),dict(query=dict(q["query"],direction="in"))):
        stop(dict(more,**changes))
    for env in ("contradictory_conditions","current_changed"):
        stop(more,env)
    stop(more,"expired_rights","unavailable")
    stop(dict(more,reader="missing"),code="unavailable")
    # 不相关的词面给定态不影响原查询与原排序。
    same(snapshot(more,both,1,"name_left"),two,"未借用无关给定态")
    origin=f["lesson"]("A")
    runtime=origin["origin"].__globals__
    saved=origin["origin"],runtime["origin"]
    source=load(HERE/"12A-origin.json")
    try:
        origin["origin"]=runtime["origin"]=lambda:deepcopy(raw)
        raw=outer_source(source,1,"缺词")
        stop(more,code="unavailable")
        independent=dict(q,return_to=None)
        start=snapshot(independent,both)
        snapshot(dict(independent,cursor=start["next"]),both,1)
        raw=deepcopy(source)
        raw["routeMembers"].reverse()
        stop(more)
        moved=snapshot(q,both)
        same(moved["data"],one["data"],"同答换位仍须刷新")
        snapshot(dict(q,cursor=moved["next"]),both,1)
    finally:
        origin["origin"],runtime["origin"]=saved
    restored=main[3]["recover"]
    qa=dict(restored["request"],page_size=1)
    env=restored["given"]
    stop(dict(qa,cursor=one["next"]),env)
    start=snapshot(qa,both,env=env)
    snapshot(dict(qa,cursor=start["next"]),both,1,env)
    print("图谱小页、来处、可见集、旧句柄和新授权",dict(tally))



def clock_eligibility(f,main,ports):
    """按本局原轨重验时钟、已知前缀及编队依据。不能由缺证提示推断稍后是否会出现材料。"""
    game=f["invoke"].__globals__
    course=f["lesson"]("A")["route"].__globals__
    read,load0=course["read"],game["load"]
    source=load(W/"fixture.json")
    queries=[main[i]["request"] for i in (2,4,5)]+[ports["m"+str(i)]["request"] for i in range(2,7)]
    tally=Counter()
    try:
        game["load"]=lambda p:deepcopy(record) if p.name=="fixture.json" else load0(p)
        course["read"]=lambda p:deepcopy(raw) if p.name=="fixture.json" else read(p)
        raw=deepcopy(source)
        record=deepcopy(source)
        for at in (1511999,1512000):
            record["match"]["ready_ms"]=at
            for q in queries:
                ans,edge=checked_read(f,q)
                state=edge["readiness"]
                same([state["at_ms"],state["known_ms"],state["cutoff_ms"]],[at,at,1512000],"原局时钟")
                evidence={p["ref"]["id"]:p for p in ans["proof"]}
                for k in ("ready","formation"):
                    same([evidence[k]["at_ms"],evidence[k]["known_ms"]],[at,at],"本次 65 与 66")
                if "choice35" in evidence:
                    same(evidence["choice35"]["at_ms"],1512000,"既有选择独立时刻")
                if q["op"]=="review":
                    same(ans["data"]["derived"]["margin"]["value"],1560000-at-42000,"早 1 毫秒")
                tally["获权实读"]+=1
        for condition in ("完整","距离缺失","距离相斥"):
            raw=deepcopy(source)
            raw["rules"]["party"]=3
            del raw["rules"]["speed_u_per_s"]
            if condition!="完整":
                raw["layouts"]["G1"]["outer_u"]=None if condition=="距离缺失" else 0
            for q in queries:
                baseline=None
                for tag,at,env in (("无记录",None,""),("无字段",None,""),("截止后",1512001,""),
                                   ("早有晚知",1511999,"known_after_cut"),("未得",1512000,"missing_group_ready"),
                                   ("非法",False,""),("负数",-1,""),("错型","1512000","")):
                    record=deepcopy(source)
                    record["match"]["ready_ms"]=at
                    if tag=="无字段":
                        record["match"].pop("ready_ms")
                    ans,edge=checked_read(f,q,env)
                    code=q["request"]
                    review=q["op"]=="review"
                    invalid=tag in ("非法","负数","错型")
                    state="conflict" if invalid else "unverified"
                    overall="conflict" if review and condition=="距离相斥" else state
                    same(ans["status"],overall,(condition,tag,code))
                    same(edge["readiness"]["status"],state,(condition,tag,code))
                    same(any(k in edge["readiness"] for k in ("at_ms","known_ms")),False,"不披露迟到时点")
                    same(any(e["op"]=="route" or "/rules" in e["reads"]
                             for e in edge.get("layout_scan",{}).get("events",[])),False,"未证编队不读规则")
                    if not invalid:
                        if baseline is None:
                            baseline=ans
                        same(ans,baseline,(condition,tag,code,"无证与晚知不可区分"))
                        tally["未证或晚知"]+=1
                    else:
                        tally["时钟相斥"]+=1
                    if review and condition!="完整":
                        items=ans["data"]["items"]
                        same(items,[dict(field="FG-01.match.ready_ms",status=state,gaps=["/match/ready_ms"]),
                                    dict(field="G1.outer.layout.distance",
                                         status="unverified" if condition=="距离缺失" else "conflict",
                                         gaps=["/layouts/G1/outer_u"])],(condition,tag,code))
                        tally["其中复盘混合"]+=1
                    if review and condition=="完整":
                        same(ans["data"]["facts"],dict(rule=f["ref"]("GameRule","outer1")),"只余可见原规则")
        for identity in ("id","build"):
            for wrong in (None,"other"):
                record=deepcopy(source)
                record["match"][identity]=wrong
                out,edge=checked_read(f,main[4]["request"])
                status="unverified" if wrong is None else "conflict"
                field="FG-01.match."+identity
                path="/match/"+identity
                same(out["data"]["items"],[dict(field=field,gaps=[path],status=status),
                       dict(field="G1.outer.layout.distance",gaps=["/layouts/G1/outer_u"],status="conflict")],
                     "原局身份错误不能指成时刻不明")
                same(edge["readiness"]["issues"],[dict(field=field,source=path,status=status)],
                     "按原登记复核")
                tally["身份并布局"]+=1
        for q in queries:
            ans,edge=checked_read(f,q,"expired_rights")
            same([ans["status"],edge],["unavailable",None],"先拒绝")
            tally["无权"]+=1
    finally:
        game["load"],course["read"]=load0,read
    print("复盘与原局，按可知前缀核公开答复和时钟",dict(tally))

def adjacent_routes(f,main,ports):
    """同一字段可能有多个可见原件，分别校验相斥、缺证和未取用的边界。"""
    course=load(W/"fixture.json")
    source=load(HERE/"12A-origin.json")
    module=f["lesson"]("A")
    runtime=module["origin"].__globals__
    saved=module["origin"],runtime["origin"],runtime["read"]
    cases=[item["request"] for item in main]
    whole=bundle_query(f,main)
    tally=Counter()
    try:
        module["origin"]=runtime["origin"]=lambda:deepcopy(raw)
        runtime["read"]=lambda p:deepcopy(mock) if p.name=="fixture.json" else saved[2](p)
        mock=deepcopy(course)
        raw=deepcopy(source)
        for obj in (None,False):
            if obj is None:
                mock.pop("rules")
            else:
                mock["rules"]=obj
            status="unverified" if obj is None else "conflict"
            for q in cases+[whole,travel_query(f,ports,"outer"),travel_query(f,ports,"short")]:
                key=q["request"]
                out,edge=checked_read(f,q)
                if key in ("w1","w3"):
                    same([out["status"],"items" in out["data"]],["ok",False],"不依赖整件规则")
                else:
                    prefix="G1.short" if key=="travel-short" else "G1.outer"
                    same([out["status"],out["data"]["items"]],[status,[dict(field=prefix+".rules",
                         status=status,gaps=["/rules"])]],"整件状态")
                tally["规则整件"]+=1
        mock=deepcopy(course)
        del mock["rules"]["speed_u_per_s"]
        mock["rules"]["party"]=3
        for q,env,tag in [(cases[5],x,"fork_blocked" if x=="assume_blocked" else x)
                           for x in ("mapping_missing","right_missing","assume_blocked","coupled")]+[
                              (ports["m5"]["request"],ports["m5"]["given"],"tactic_missing"),
                              (ports["m6"]["request"],ports["m6"]["given"],"tactic_incompatible")]:
            out,edge=checked_read(f,q,env)
            same([out["status"],out["data"]["gap"]],["conflict",["rules.party","rules.speed_u_per_s",tag]],tag)
            issue_projection(out["data"],edge["layout_scan"]["events"],rule_defects("outer",["party"],["speed_u_per_s"]),tag)
            tally["并列战术或分支"]+=1
        mock=deepcopy(course)
        for key in ("member","pair"):
            raw=deepcopy(source)
            if key=="member":
                table=raw["routeMembers"]
                base=table[0]
                base["unit"]=None
                table.append(dict(base,unit="ms"))
                prefix="G1.outer.member."
                rows=[("registration","conflict",["/routeMembers"]),
                      ("unit","conflict",["/routeMembers/4/unit"]),
                      ("unit","unverified",["/routeMembers/0/unit"])]
                queries=[cases[i] for i in (2,3,4)]+[whole]
            else:
                table=raw["routePairs"]
                original=table[0]
                original[2]=None
                original[4]="other"
                table.append(deepcopy(original))
                table[2][2]="ms"
                prefix="G1+G2.outer.pair."
                rows=[("mapping","conflict",["/routePairs"]),
                      ("role","conflict",["/routePairs/0/4","/routePairs/2/4"]),
                      ("unit","conflict",["/routePairs/2/2"]),("unit","unverified",["/routePairs/0/2"])]
                queries=[cases[1],cases[5],whole]
            for q in queries:
                ans,edge=checked_read(f,q)
                want=[dict(field=prefix+field,status=status,gaps=ptrs) for field,status,ptrs in rows]
                same([ans["status"],ans["data"]["items"]],["conflict",want],key)
                expected=sorted((prefix+k,s,p) for k,s,ps in rows for p in ps)
                actual=sorted((x["build"]+"."+x["road"]+"."+x["field"],x["status"],x["source"])
                              for x in edge["layout_scan"]["issues"])
                same(actual,expected,"按侧、字段与处置分组，逐条核实原位置")
                if key=="pair" and q["op"]=="war":
                    same(ans["data"]["derived"]["base_slack"]["value"],6000,"有证基线")
                    same("hypothesis" in ans["data"],False,"无配对不假设")
                tally[key+"同字段异处置"]+=1
            if key=="member":
                for i in (0,1,5):
                    same(checked_read(f,cases[i]),(dict(schema=1,request="w"+str(i),status="unavailable"),None),
                         "显式身份无法证明，不泄露冲突")
                    tally["拒显式点查"]+=1
        raw=deepcopy(source)
        mock=deepcopy(course)
        mock.pop("program")
        mock["unit"]="ms"
        mock["layouts"]["G1"]["outer_u"]=None
        for q in cases+[whole]:
            ans,edge=checked_read(f,q)
            affected=["G1","G2"] if q["op"]=="diff" else ["G1"]
            fields=[dict(build="G1",road="outer",status="unverified",source="/layouts/G1/outer_u",
                         field="layout.distance")]
            for build in affected:
                fields+=[dict(build=build,road="outer",status=status,source="/"+key,field="layout."+key)
                         for key,status in [("program","unverified"),("unit","conflict")]]
            event=edge["layout_scan"]["events"]
            same(ans["status"],"conflict","演习缺失、单位相斥和距离缺失")
            issue_projection(ans["data"],event,fields,"双侧独立可读")
            same(any("/rules" in e["reads"] or e["op"]=="pair" for e in event),False,
                 "布局未过不取依赖项")
            tally["布局复合"]+=1
    finally:
        module["origin"],runtime["origin"],runtime["read"]=saved
    print("相邻缺件与冲突",dict(tally))



def release_after_mixed(c,d,e,f):
    """编辑可见整件理由，普通读取只沿已核分支。以同一份初始材料比较修复前后。"""
    tally=Counter()
    for purpose in ("wiki","analysis"):
        for root in ("M","I"):
            source=c["sample"]()
            source["purpose"]=purpose
            for state in ("复合问题","只补速度","全部纠正"):
                raw=deepcopy(source)
                if state!="全部纠正":
                    raw[root]["rules"]["party"]=3
                    raw[root]["rules"]["short_only_if_clear"]=False
                if state=="复合问题":
                    del raw[root]["rules"]["speed_u_per_s"]
                material=c["derive"](raw)
                proposals=d["propose"](material,root)
                reason=d["route_issue"](material,root,"G1.outer")
                view=e["publish"](material,proposals,purpose=purpose,evaluated=purpose=="analysis")
                read=f["published"]
                item=read(view,"G1.outer.distance",purpose=purpose)["item"]
                same([item["value"],read(view,"G1.U.duration",purpose=purpose)["item"]["value"],
                      view["pair"]],[84,2000,root=="M"],"独立长度、资料及配对")
                if state=="复合问题":
                    original=item
                else:
                    same(item,original,"长度不借失效的行程证据")
                duration=read(view,"G1.outer",purpose=purpose)
                if state=="全部纠正":
                    same([reason,duration["item"]["value"]],[None,42000],"重审后恢复")
                else:
                    same(duration,dict(status="unavailable"),"整件不合格，消费端无旧值")
                    same(reason["conflicts"],{"party":"wrong_value","short_only_if_clear":"wrong_value"},
                         "整件同时核近路")
                    same(reason["missing"],{"speed_u_per_s":"absent"} if state=="复合问题" else {},
                         "单补速度不能清除矛盾")
                    same(reason["actions"],["N26","supplement"] if state=="复合问题" else ["N26"],
                         "编辑处置分别可见")
                tally[state]+=1
    print("两根、两用途，整件审批与普通读取",dict(tally))



def release_ranges(e):
    """分别检查已批准条件、只换距离和整队投影，耗时是依赖链中必需的结果。"""
    top=2**63-1
    low=-(2**63)
    snapshot=e["snapshot"]()
    left,right="G1.outer","G2.outer"
    original=deepcopy(snapshot)
    totals=Counter()
    for extra in (0,top-50001,top-50000,top-49999,top-42001,top-42000,top-41999,top):
        cost=42000+extra
        for ready,start in ((1512000,None),(0,0),(1560001,1560001),(1560002,1560002),
                            (1512000,top),(top,top)):
            out=e["project"](snapshot,ready_ms=ready,start_ms=start,extra_ms=extra)
            where=(extra,ready,start)
            same(out["contrast"]["delta_u"],16,"独立距离")
            errors={}
            expected={right:50000,"G1.short":18000,"G2.short":18000}
            contrast={"delta_u":16}
            if cost<=top:
                expected[left]=cost
                contrast["delta_ms"]=50000-cost
                if 50000+extra<=top:
                    contrast["swapped_ms"]=50000+extra
                else:
                    errors["contrast.swapped_ms"]="duration_out_of_range"
            else:
                errors["static.G1.outer"]="duration_out_of_range"
            same([out["static"],out["contrast"]],[expected,contrast],where)
            same(sorted(out["uses"]),sorted(contrast),"无越界值的支持")
            same(sorted(out["team"]),sorted(expected),where)
            for key,elapsed in expected.items():
                latest=1560000-elapsed
                def bounded(field,value,cause):
                    if low<=value<=top:
                        return value
                    errors["team."+key+"."+field]=cause+"_out_of_range"
                    return None
                body=dict(duration_ms=elapsed,latest_ms=latest,eligible=ready<=latest,
                          margin_ms=bounded("margin_ms",latest-ready,"margin"))
                if start is not None:
                    body.update(projected_ms=bounded("projected_ms",start+elapsed,"arrival"),
                                selected_margin_ms=bounded("selected_margin_ms",latest-start,"margin"))
                same(out["team"][key],body,(where,key))
            same(out.get("range_error",{}),errors,where)
            totals["静态与整队"]+=1
    same(snapshot,original,"范围问题不改签发记录")
    print("已核路线的交付边界",dict(totals))


def exercise_divisor(e):
    """范围以交付时长为准。没有可交付时长的新窗不能按普通否定标记进统计。"""
    top=2**63-1
    with (W/"opportunities.csv").open(encoding="utf-8",newline="") as stream:
        rows={r["match"]+"/"+r["opportunity"]:r for r in csv.DictReader(stream)}
    tally=Counter()
    for adjust in (-1,0,1,42000):
        extra=top-42000+adjust
        for whole,shared in ((False,False),(False,True),(True,False)):
            kwargs=dict(all_windows=whole,shared=shared)
            study=e["study"](extra,"boundary",**kwargs)
            result=e["rejudge"](extra,**kwargs)
            affected=list(rows) if whole else ["FG-01/A"]
            unknown=affected if adjust>0 else []
            for report in (study,result):
                same(report.get("unknown_eligibility",[]),unknown,"待核清单")
            for key in affected:
                fact=result["rows"][key]
                original=rows[key]
                same([fact["original"],fact["arrived_rel_ms"]],[original["adopt"],1000*int(original["arrive_rel_s"]) if original["arrive_rel_s"] else None],
                     "旧标记和独立实到")
                if adjust>0:
                    same([fact["eligible"],fact["margin_ms"],fact.get("gap")],[None,None,"duration_out_of_range"],key)
                    same([bool(fact["reads"][p]) for p in ("frozen","revised")],[True,False],"保留原标记取件")
                    tally["待核窗"]+=1
                else:
                    exact=-1000*int(original["ready_rel_s"])-(top+adjust)
                    same([fact["eligible"],fact["margin_ms"],fact.get("gap")],[False,exact,None],key)
                    tally["可计算但不合格"]+=1
                same([fact["window"],fact["timely"]],[None,None],"没有新安全窗")
            for summary in (study,result["frozen"],result["revised"]):
                same([summary["adopt"],summary["occurrence"]],[[0,0],[0,0]] if whole else [[4,5],[3,4]],
                     "按窗和按局分母")
    print("耗时边界对资格和旧观察的影响",dict(tally))


def endpoint_ranges(f,main,ports):
    """从同一原件验有效整数、末位上取整、原值超限、求值超限和独立结果。"""
    top=2**63-1
    runtime=f["lesson"]("A")["origin"].__globals__
    saved=runtime["read"]
    original=load(W/"fixture.json")
    primary=[row["request"] for row in main]
    games=[ports["m"+str(i)]["request"] for i in range(1,7)]
    cases=primary+games+[bundle_query(f,main),travel_query(f,ports,"outer")]
    tally=Counter()
    def inspect_trace(trace,key,distance,speed,elapsed,where):
        calls=trace.get("calculations",[])
        req=["duration_ms"]
        if key=="w4":
            req.append("latest_ms")
        if key in ("w2","w4","w5","bundle","m3","m4"):
            req.append("margin_ms")
        call=calls[0]
        same([call["course"]["distance"],call["course"]["rules"]["speed_u_per_s"],call["required"]],
             [distance,speed,req],where)
        results=dict(duration_ms=elapsed if elapsed<=top else None)
        if "latest_ms" in req:
            results["latest_ms"]=1560000-elapsed if elapsed<=top else None
        if "margin_ms" in req:
            results["margin_ms"]=48000-elapsed if elapsed<=top else None
        same([call["results"],call["issues"],call["blocked"]],[results,
             ["duration_out_of_range"] if elapsed>top else [],req[1:] if elapsed>top else []],where)
        if elapsed>top:
            same([len(calls),any(event["op"]=="pair" for event in trace["events"])],[1,False],
                 "时长越界停止依赖计算")
    try:
        runtime["read"]=lambda p:deepcopy(mock) if p.name=="fixture.json" else saved(p)
        for distance,speed in ((1,top),(0,2),(top+1,top),(top,top+1),(top,top),(top,999),
                              (top,1000),(top,1001),(top//1000,1),(top//1000+1,1),(84,2)):
            mock=deepcopy(original)
            mock["layouts"]["G1"]["outer_u"]=distance
            mock["rules"]["speed_u_per_s"]=speed
            elapsed=ceil(Fraction(distance*1000,speed))
            for q in cases:
                key=q["request"]
                where=(key,distance,speed)
                ans,edge=checked_read(f,q)
                trace=edge["layout_scan"]
                data=ans["data"]
                if not 1<=distance<=top:
                    same(ans["status"],"conflict",where)
                    same(any("/rules" in e["reads"] for e in trace["events"]),False,"距离不合法，不取规则")
                    same("calculations" in trace,False,where)
                    same(data["items"],[dict(field="G1.outer.layout.distance",status="conflict",
                                             gaps=["/layouts/G1/outer_u"])],where)
                    if key=="w1":
                        same(data["facts"]["right"]["value"],100,"单侧保留")
                    if key=="w3":
                        same(sorted(data["facts"]),["counter","current"],"未取到前提")
                    tally["原距冲突"]+=1
                elif key in ("w1","m1","w3"):
                    same(ans["status"],"ok",where)
                    same("calculations" in trace,False,where)
                    if key=="w1":
                        same(data["derived"]["delta"]["value"],100-distance,"距离差独立")
                    if key=="m1":
                        same(data["facts"]["outer"]["value"],distance,"单侧距离")
                    tally["仅布局"]+=1
                elif speed>top:
                    same([ans["status"],"calculations" in trace],["conflict",False],where)
                    same(data["items"][0]["field"],"G1.outer.rules.speed_u_per_s",where)
                    tally["原速冲突"]+=1
                else:
                    inspect_trace(trace,key,distance,speed,elapsed,where)
                    if elapsed>top:
                        same(ans["status"],"unverified",where)
                        same("items" in data,False,"计算超限不是条件矛盾")
                        same(sorted(set(data)&{"derived","hypothesis"}),[],where)
                        tag={"m5":"tactic_missing","m6":"tactic_incompatible"}.get(key)
                        same(data["gap"],["duration_out_of_range",tag] if tag else "duration_out_of_range",where)
                        if key=="w0":
                            same([data["facts"][x]["value"] for x in ("distance","speed")],[distance,speed],where)
                        if key in ("w2","w4","w5","m4","m5","m6","bundle"):
                            same(data["facts"],{"ready_ms":1512000},where)
                        tally["耗时越界"]+=1
                    else:
                        same(ans["status"],"unverified" if key in ("m5","m6") else "ok",where)
                        if key=="w0":
                            same(data["derived"]["duration"]["value"],elapsed,where)
                        elif key=="travel-outer":
                            same(data["hypothesis"]["duration"]["value"],elapsed,where)
                        elif key=="w4":
                            same([data["derived"]["latest_ms"],data["derived"]["margin"]["value"]],
                                 [1560000-elapsed,48000-elapsed],where)
                        elif key in ("w5","bundle"):
                            same(data["derived"]["base_slack"]["value"],48000-elapsed,where)
                        else:
                            same(data["derived"]["M"]["duration"]["value"],elapsed,where)
                        tally["耗时可交付"]+=1

        # 以整毫秒 M 和 M+1 为界。M 时 ready 元素仍合法；负余量最小可取 -2^63。
        mock=deepcopy(original)
        mock["layouts"]["G1"]["outer_u"]=top
        mock["rules"]["speed_u_per_s"]=1000
        for deadline in (1512000,1511999,1511998,0,top,top+1):
            for sample in (primary[4],primary[5],games[2]):
                q=dict(sample,query=dict(sample["query"],deadline_ms=deadline))
                out,edge=checked_read(f,q)
                if deadline>top:
                    same([out["status"],edge],["invalid_request",None],"请求的截止超界")
                    tally["请求超界"]+=1
                    continue
                trace=edge["layout_scan"]["calculations"][0]
                delta=deadline-1512000-top
                bad=delta<-(2**63)
                same([out["status"],trace["results"]["duration_ms"],trace["results"]["margin_ms"]],
                     ["unverified" if bad else "ok",top,None if bad else delta],"逐字段最终值")
                same(trace["issues"],["margin_out_of_range"] if bad else [],"余量上界")
                if q["op"]=="review":
                    same(out["data"]["derived"]["latest_ms"],deadline-top,"独立最迟点")
                if q["op"]=="match":
                    same(out["data"]["derived"]["M"]["duration"]["value"],top,"时长合法")
                if bad:
                    same(out["data"]["gap"],"margin_out_of_range","超范围只停相依项")
                    same("hypothesis" in out["data"],False,"无基线不作替换")
                tally["余量独立判定"]+=1

        # 右速翻倍仅在整套替换时应用。只换距离不得把右速或未问的到达时钟带入。
        for distance,speed,deadline in ((top,2,1560000),(top,500,1560000),(top,1000,0),
                                        (top,top//2,1560000),(top,top//2+1,1560000),(84,top,1560000)):
            mock=deepcopy(original)
            mock["layouts"]["G2"]["outer_u"]=distance
            mock["rules"]["speed_u_per_s"]=speed
            for whole in (False,True):
                for env in ("","double_right_speed"):
                    q=bundle_query(f,main) if whole else deepcopy(primary[5])
                    q["query"]["deadline_ms"]=deadline
                    out,edge=checked_read(f,q,env)
                    trace=edge["layout_scan"]
                    data=out["data"]
                    replacement=trace["calculations"][1]
                    tag=(distance,speed,deadline,whole,env)
                    rate=speed*(2 if whole and env else 1)
                    cost=ceil(Fraction(distance*1000,rate))
                    room=deadline-1512000-cost
                    error=("speed" if rate>top else "duration" if cost>top else
                           "margin" if room<-(2**63) else None)
                    same([out["status"],data.get("gap")],["unverified",error+"_out_of_range"] if error else
                         ["ok",None],tag)
                    same(data["derived"]["base_slack"]["value"],deadline-1512000-ceil(Fraction(84000,speed)),tag)
                    same(data["hypothesis"]["outer"]["value"],distance,tag)
                    same(replacement["consumer"],"replacement",tag)
                    same([ev["selector"]["build"] for ev in trace["events"] if ev["op"]=="route"],
                         ["G1","G2"] if whole else ["G1"],tag)
                    if error:
                        same(replacement["issues"],[error+"_out_of_range"],tag)
                        keep=["duration","outer"] if error=="margin" else ["outer"]
                        same(sorted(data["hypothesis"]),keep,tag)
                        if error=="speed":
                            same([replacement["results"],replacement["inputs"]["factor"]],[{},2],tag)
                    else:
                        same([data["hypothesis"]["duration"]["value"],data["hypothesis"]["margin"]["value"],
                              data["hypothesis"]["feasible"]],[cost,room,room>=0],tag)
                    tally["替换"+(error or "成立")]+=1
    finally:
        runtime["read"]=saved
    print("固定演习，前台各层数域",dict(tally))


def bound_cases(f):
    """原案例须另有材料授权。即使同名、耗时相同，也要用当前登记重新验证原关联。"""
    module=f["lesson"]("A")
    runtime=module["origin"].__globals__
    saved=module["origin"],runtime["origin"],runtime["read"]
    raw=load(HERE/"12A-origin.json")
    origin=load(W/"fixture.json")
    current=deepcopy(raw)
    mock=deepcopy(origin)
    top=2**63-1
    totals=Counter()
    try:
        module["origin"]=runtime["origin"]=lambda:deepcopy(current)
        runtime["read"]=lambda p:deepcopy(mock) if p.name=="fixture.json" else saved[2](p)
        for term in ("外路"," 外路 ","外圈","outer"):
            examples=f["case_messages"](term)
            first,jump,back=examples[1:4]
            q=first["request"]
            env=first["given"]
            old,t=f["invoke"](q,env)
            baseline=f["position66"](q,old,env,receipt=t)
            saved_position=f["frozen"](q,"class",baseline)
            same([len(old["data"]["cases"]),old["data"]["derived"]["duration"]["value"]],[1,42000],term)
            for cause in ("同耗时","改距离","改速度","换登记行","未核速度","距离错型","计算越界","无关侧","恢复"):
                mock=deepcopy(origin)
                current=deepcopy(raw)
                if cause=="同耗时":
                    mock["layouts"]["G1"]["outer_u"]=126
                    mock["rules"]["speed_u_per_s"]=3
                elif cause=="改距离":
                    mock["layouts"]["G1"]["outer_u"]=85
                elif cause=="改速度":
                    mock["rules"]["speed_u_per_s"]=3
                elif cause=="换登记行":
                    current["routeMembers"].reverse()
                elif cause=="未核速度":
                    mock["rules"].pop("speed_u_per_s")
                elif cause=="距离错型":
                    mock["layouts"]["G1"]["outer_u"]=False
                elif cause=="计算越界":
                    mock["layouts"]["G1"]["outer_u"]=top
                elif cause=="无关侧":
                    mock["layouts"]["G2"]["outer_u"]=0
                    mock["rules"]["short_only_if_clear"]=False
                valid=cause in ("无关侧","恢复")
                answer,ticket=f["invoke"](q,env)
                links(q,answer)
                edge=f["read66"](q,answer,env,receipt=ticket)
                view=f["position66"](q,answer,env,receipt=ticket)
                expected="ok" if valid else "refresh_scope"
                same(f["reopen"](saved_position,q,"class",view,env)["status"],expected,(term,cause))
                if valid:
                    same(answer,old,"未换原案例依据")
                else:
                    same(answer["data"].get("cases",[]),[],(term,cause,"不引未授权案例"))
                if cause in ("同耗时","改距离","改速度","换登记行"):
                    elapsed=ceil(Fraction(mock["layouts"]["G1"]["outer_u"]*1000,mock["rules"]["speed_u_per_s"]))
                    same([answer["data"]["derived"]["duration"]["value"],edge["case_material"]["matched"]],
                         [elapsed,False],"独立规则仍可取")
                for row in (jump,back):
                    output,again=checked_read(f,row["request"],env)
                    same(output["status"],expected,(term,cause,"跳转与返回均重核"))
                    if not valid:
                        same(again,None,"旧凭据失配不给取件")
                    denied,_=checked_read(f,row["request"],"example_revoked")
                    same(denied["status"],"unavailable","拒读先于条件判断")
                totals["仍准" if valid else "需刷新"]+=1
    finally:
        module["origin"],runtime["origin"],runtime["read"]=saved
    print("同码、同耗时与案例回位，四种实际入口",dict(totals))


def distance_custody(c,d,e,f):
    """先核受托编辑能否取到合法支路，再看提议、冻结和独立对照。"""
    top=2**63-1
    key="G1.outer"
    detail=key+".distance"
    totals=Counter()
    for family in ("M","I"):
        for purpose in ("wiki","analysis"):
            other="wiki" if purpose=="analysis" else "analysis"
            name=family+"."+key
            target="/layouts/G1/outer_u"
            withdrawn=[family+"."+road for road in c["BRANCHES"][family] if road!=key]
            defects=[]
            for distance,speed,case in ((0,2,"零距离"),("1",2,"错型"),(None,2,"空值"),(84,2,"缺键"),
                                        (top+1,top,"超界原距"),(1,2,"独立提议"),(top,1000,"最大耗时"),
                                        (top,999,"耗时超限"),(84,top+1,"超界原速"),(84,2,"原题")):
                raw=c["sample"]()
                raw["purpose"]=purpose
                layout=raw[family]["layouts"]["G1"]
                if case=="缺键":
                    layout.pop("outer_u")
                else:
                    layout["outer_u"]=distance
                rules=raw[family]["rules"]
                rules["speed_u_per_s"]=speed
                if case=="零距离":
                    rules.update(party=3)
                    del rules["speed_u_per_s"]
                batch=c["derive"](raw,withdrawn=withdrawn)
                c["verify"](raw,batch,withdrawn=withdrawn)
                proposed=d["propose"](batch,family)
                frozen=e["freeze"](batch,proposed,purpose)
                action=d["route_issue"](batch,family,key)
                view=e["publish"](batch,proposed,purpose=purpose,evaluated=purpose=="analysis")
                where=family,purpose,case
                has_rule=any(row["origin"]==family+".R" for row in batch["records19"].values())
                bad=case in ("零距离","错型","空值","缺键","超界原距")
                same(has_rule,not bad,(where,"原件实取"))
                if action:
                    same(d["issue_current"](action,batch,family,key),True,where)
                    defects.append(action)
                if bad:
                    reason={"空值":"null","缺键":"absent","错型":"wrong_type"}.get(case,"wrong_value")
                    missing=reason in ("null","absent")
                    same([action["stage"],action["locator"],action["target"],action["status"],action["reason"],
                          action["actions"]],["distance",target,target,"unverified" if missing else "conflict",
                                              reason,["supplement" if missing else "N26"]],where)
                    same([bool(action["e65"]),bool(action["deps"])],[case!="缺键",True],(where,"空查与正证"))
                    same([key in proposed,key in frozen,detail in frozen],[False]*3,(where,"无候选无冻结"))
                else:
                    same(frozen[detail]["value"],distance,(where,"原长度独立"))
                    if case=="耗时超限":
                        same([action["stage"],action["actions"],proposed[key]["value"],key in frozen],
                             ["duration",["range_review"],None,False],where)
                    elif case=="超界原速":
                        same([action["stage"],action["actions"],key in frozen],["rules",["N26"],False],where)
                    else:
                        same([action,frozen[key]["value"]],[None,ceil(Fraction(1000*distance,speed))],where)
                same(key in view["items"],case=="原题",(where,"独立对照仍必需"))
                same(detail in view["items"],case in ("原题","超界原速"),(where,"有权独立距离"))
                same(f["published"](view,detail,purpose=other),dict(status="unavailable"),"不跨用")
                same(f["published"](view,"G1.U.duration",purpose=purpose)["item"]["value"],2000,"独立资料")
                totals[case]+=1
            for old in defects:
                same(d["issue_current"](old,batch,family,key),False,"已补正的旧待办")
            same(f["published"](view,key,purpose=purpose)["item"]["value"],42000,"再次取件")
            revoked=c["derive"](raw,withdrawn=withdrawn+[name])
            same(d["route_issue"](revoked,family,key),None,"失权无编辑待办")
            fresh=e["publish"](revoked,d["propose"](revoked,family),purpose=purpose,
                              evaluated=purpose=="analysis")
            for item in (key,detail):
                same(f["published"](fresh,item,purpose=purpose),dict(status="unavailable"),"撤支路")
    print("单独路线，编辑处置、冻结、独立对照与重新取件",dict(totals))



def layer_boundaries(c,d,e,f,main):
    """编辑与读者处理同一棵获准布局，缺上层时不声称已检查下层。"""
    runtime=f["lesson"]("A")["origin"].__globals__
    saved=runtime["read"]
    fixture=load(W/"fixture.json")
    tally=Counter()
    paths=["/layouts","/layouts/G1","/layouts/G1/outer_u"]
    try:
        runtime["read"]=lambda p:deepcopy(mock) if p.name=="fixture.json" else saved(p)
        for n,pointer in enumerate(paths):
            for value in ("absent",None,False,[],"bad",{},0):
                mock=deepcopy(fixture)
                parent=mock
                for node in pointer.split("/")[1:-1]:
                    parent=parent[node]
                key=pointer.rsplit("/",1)[1]
                if value=="absent":
                    del parent[key]
                else:
                    parent[key]=value
                # 空字典可进入下一层，实际缺项是紧接的键。叶值为空字典则是类型错。
                pos=n+1 if n<2 and value=={} else n
                missing=value=="absent" or pos!=n
                kind="absent" if missing else "null" if value is None else (
                     "wrong_value" if n==2 and type(value)is int else "wrong_type")
                status="unverified" if kind in ("absent","null") else "conflict"
                location=paths[pos]
                where=pointer,value
                raw=c["sample"]()
                raw["M"]=deepcopy({k:v for k,v in mock.items() if k in ("layouts","rules")})
                batch=c["derive"](raw)
                proposals=d["propose"](batch,"M")
                issue=d["route_issue"](batch,"M","G1.outer")
                same([issue["stage"],issue["status"],issue["locator"],issue["reason"],bool(issue["e65"])],
                     ["distance",status,location,kind,not missing],where)
                same("G1.outer" in proposals,False,"未取得合法距离")
                same("G2.outer" in proposals,n>0,"右侧按实际根保留")
                same("G1.short" in proposals,n==2,"同构建独立支")
                same("G1.outer" in d["propose"](batch,"I"),True,"另一族独立")
                view=e["publish"](batch,proposals)
                same([key in view["items"] for key in ("G1.outer","G1.outer.distance","G2.outer","G1.short")],
                     [False,False,n>0,n==2],where)
                for idx in (0,1,3,4):
                    q=main[idx]["request"]
                    ans,edge=checked_read(f,q)
                    items=ans["data"]["items"]
                    expected_field="layout.distance" if pos==2 else "layout.structure"
                    sides=["G1","G2"] if idx==1 and n==0 else ["G1"]
                    expected=[dict(field=b+".outer."+expected_field,status=status,
                                   gaps=[location.replace("G1",b)]) for b in sides]
                    same([ans["status"],items],[status,expected],(where,idx))
                    events=edge["layout_scan"]["events"]
                    left,=[ev for ev in events if ev["op"]=="layout" and ev["selector"]["build"]=="G1"]
                    details=left["reads"][location]
                    same(details["present"],not missing,where)
                    same(any("/rules" in ev["reads"] for ev in events),False,where)
                    for child in paths[pos+1:]:
                        same([child in left["reads"],left["skipped"].get(child)],
                             [False,"parent_unavailable"],(where,child))
                    if idx==1:
                        same("right" in ans["data"]["facts"],n>0,"能否单独证实右侧")
                    tally[status]+=1
    finally:
        runtime["read"]=saved
    print("布局层损坏，编辑和消费实际停止位置",dict(tally))


def main():
    a, b, c, d, e, f = [run_path(str(HERE / ("12" + code + ".py"))) for code in "ABCDEF"]
    raw = load(W / "fixture.json")
    corrections(e, raw)
    edition_check(e, raw)
    printed_book(e, raw)
    original_protocol(e)
    research(f)
    requests, ports, results = messages(f)
    graph_counter(e, f, requests)
    regression(f, requests, ports)
    structure_cases(f, requests, ports)
    priority(f, requests, ports)
    views = turnover(c, d, e, f, raw)
    consumers(e, f, views, requests, results, raw)
    times(c, d, e, f)
    paired_switch(e)
    lesson(f, requests, ports)
    travel(f, ports, raw)
    catalog_read(a, b, f, requests, ports)
    held_answers(c, f)
    receipt_checks(b, f, requests, ports)
    roundtrip(f, raw)
    observation_reads(b, f)
    unavailable_first(f, requests, ports)
    side_matrix(b, f, requests, ports)
    route_queries(b, f, ports)
    affected(f, ports)
    history_probes(b, f, requests, ports)
    layer_boundaries(c,d,e,f,requests)
    release_ranges(e)
    exercise_divisor(e)
    endpoint_ranges(f, requests, ports)
    bound_cases(f)
    distance_custody(c,d,e,f)
    release_after_mixed(c,d,e,f)
    clock_eligibility(f, requests, ports)
    adjacent_routes(f, requests, ports)
    travel_values(f, requests, ports)
    small_graph(f, requests)
    mixed_rules(f, requests, ports)
    position_scope(f, requests, ports)
    route_roles(f, requests, ports)
    registration_matrix(f, requests, ports)
    route_reopen(f, requests, ports)
    mode_recheck(a,f)
    cross_words(a,f)
    map_pages(f)
    independent_maps(f)
    actual_position(f,ports)
    translation(c,d)
    directory_names(a)
    name_records=naming_calls(a,f,ports)
    name_pages_and_return(a,f,ports,name_records)
    raw_names(f,ports)
    admission(c,d,e,f)
    objection_to_reader(c,d,e,f)


if __name__ == "__main__":
    main()
