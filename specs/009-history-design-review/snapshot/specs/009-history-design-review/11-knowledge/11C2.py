"""T068～069 第三版离线复算。只读取设计包，交叉调用 11C1、11C3 和 11C-trial 的本题方法。"""
from collections import Counter, defaultdict
from csv import DictReader
from fractions import Fraction as Q
from graphlib import TopologicalSorter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
import runpy
import sys

K = Path(__file__).resolve().parent
D, ROOT = K.parent, K.parents[2]
P = ROOT / "outputs/design-pilot/kpx-01"
R, W = P / "source/docs/architecture", P / "11/0002/out"
PARTS = ("01", "23", "45", "67")
U = (1 << 63) - 1


def rows(file):
    with file.open(encoding="utf-8-sig", newline="") as f:
        return list(DictReader(f))


def keyed(table, key):
    by = {r[key]: r for r in table}
    assert len(table) == len(by) and all(by)
    return by


def dag():
    features = keyed(rows(W / "features.csv"), "键")
    dims = keyed(rows(W / "dimensions.csv"), "主产物")
    assert features.keys() == dims.keys() and len(dims) == 137
    assert sorted(int(f["拓扑序"]) for f in features.values()) == list(range(1, 138))
    anchors = keyed(rows(W / "activation.csv"), "地址")
    assert len(anchors) == 182
    required, reverse = set(), set()
    pairs = ("生产维度:维度 含义:判题 适用:触发及禁止 原始依据:原始输入 直接特征:知识入参 方法:方法 "
             "计算:计算与证据 执行器:执行器 无效及缺失:判断及缺证 正向量:正向 反向量:反向 专业入口:专业入口")
    for k, f in features.items():
        assert all(f.values()) and f["正向量"] != f["反向量"]
        assert [dims[k][s] for s in ("维度", "策略", "方法")] == [p + k for p in ("q.", "s.", "m.")]
        for pair in pairs.split():
            a, b = pair.split(":")
            assert f[a] == dims[k][b], (k, a)
        required.update((x, k) for x in f["直接特征"].split() if x != "-")
        reverse.update((k, x) for x in f["下游特征"].split() if x != "仅维度直接消费")
        assert set(f["专业入口"].split()) == {p for p, r in anchors.items() if k in r["可选供给"].split()}
    raw, edges = rows(W / "graph.csv"), rows(K / "11C2-edges.csv")
    assert len(raw) == len(edges) == len(required) == len(reverse) == 308
    preds, succ = defaultdict(set), defaultdict(set)
    for orig, edge in zip(raw, edges, strict=True):
        assert orig.items() <= edge.items() and edge["读取分量与触发"].strip()
        i, o = edge["输入"], edge["输出"]
        assert (i, o) in required and (i, o) in reverse
        assert (i[:2] == o[:2]) == (edge["关系"] == "同层")
        assert edge["输入序"] == features[i]["拓扑序"] and edge["输出序"] == features[o]["拓扑序"]
        assert int(edge["输入序"]) < int(edge["输出序"])
        preds[o].add(i)
        succ[i].add(o)
    assert sum(map(len, preds.values())) == len(raw)
    assert Counter(r["关系"] for r in raw) == {"同层": 256, "跨层": 52}
    order = tuple(TopologicalSorter({k: preds[k] for k in features}).static_order())
    # 正向传播所有潜在祖先，另从每个根逆查所有可能受方，逐对比对。
    roots = {}
    for k in order:
        roots[k] = {k}.union(*(roots[p] for p in preds[k]))
    for source in features:
        seen, todo = set(), [source]
        while todo:
            here = todo.pop()
            seen.add(here)
            todo.extend(succ[here] - seen)
        assert seen == {k for k in roots if source in roots[k]}
    print("定义与维度", len(features), "同层及跨层 256+52，含自身可达对", sum(map(len, roots.values())))
    return features, preds


def producers(features):
    src = rows(W / "sources.csv")
    bind = rows(K / "11C2-inputs.csv")
    refs, pages, names = set(), {}, {}
    actual = set()
    assert len(src) == len(bind) == 430
    for old, new in zip(src, bind, strict=True):
        assert old.items() <= new.items() and new["取用与拒绝"].strip()
        name, dest, module, meaning, locator = old.values()
        path, anchor = locator.split("#")
        for file in (path, "features.md"):
            p = R / module / file
            if p not in pages:
                pages[p] = p.read_text(encoding="utf-8").splitlines()
        n = int(new["原件行"])
        lines = pages[R / module / path]
        assert [i for i, x in enumerate(lines, 1) if f'id="{anchor}"' in x] == [n]
        assert f"`{name}` {meaning}" in lines[n-1].split("|")[-2].strip().split("<br>")
        index = pages[R / module / "features.md"][int(new["索引行"])-1].split("|")
        assert [s.strip() for s in index[1:3]] == [f"`{name}`", meaning]
        assert index[3].strip().endswith(f"({locator})")
        assert names.setdefault(name, (module, meaning, locator)) == (module, meaning, locator)
        refs.add(locator)
        actual.add((name, dest))
    # 从原始依据独立分词，map.x 为原格字段，不得登记成 M0 输出。
    found = {(port, k) for k, f in features.items()
             for port in re.findall(r"(?<![.a-z0-9])([a-z][a-z0-9_]*\.[a-z][a-z0-9_]*)", f["原始依据"])}
    assert found == actual | {("map.x", "k0.mapframe")} and "map.x" not in names
    assert (len(actual), len(names), len(refs), len(pages)) == (430, 166, 87, 17)
    assert len({k for _, k in actual}) == 104
    assert Counter(r["模块"] for r in src) == {"match-analysis": 280, "tactical-analysis": 150}
    print("M/L 280+150，166 原键，87 生产位置，15 正文与 2 索引。直接消费 104，另有 33 组")


def matched_sources():
    # 只读教学包，按定稿输入锁内容。不从今日目录改写 V1，也不代表获准接生产服务。
    expected = {10: "5adc2a4e51fc88519386c396964d905f4b5f0874bdfec4b15b0c1c2de899fc95",
                12: "224ca77a6f3a899fdd2d37c171d3ef31caed2bac876c12b301777a5a7d25272d"}
    facts = D / "09-ai-review/bridge.json"
    study = D / "10-cross-match"
    labels = P / "12/0002/out/opportunities.csv"
    for stage, paths in ((10, [facts, *(study / ("10A-" + p) for p in
                                      ("data.json", "prefix.csv", "action.csv", "result.csv"))]),
                         (12, [labels])):
        proof = json.loads((D / "proof" / f"{stage}.json").read_text())
        assert proof["digest"] == expected[stage]
        encoded = "".join(f"{h}  {file}\n" for file, h in sorted(proof["files"].items()))
        assert sha256(encoded.encode()).hexdigest() == expected[stage]
        for p in paths:
            assert sha256(p.read_bytes()).hexdigest() == proof["files"][str(p.relative_to(ROOT))]
    b, a = (json.loads(f.read_text()) for f in (facts, study / "10A-data.json"))
    assert a["scope"] == b["scope"] == "synthetic-only"
    assert b["branch"] == "observed" and b["clock"] == a["protocol"]["clock"] == "game-ms"
    assert a["protocol"]["id"] == "N19/R-FERRY/V1"
    assert a["prior_binding"]["question"] == b["question"] and a["prior_binding"]["side"] == b["actor"]
    assert a["route_binding"]["task_root"] == b["task_root"] and a["route_binding"]["members"] == b["members"]
    assert a["protocol"]["inclusive"] is b["prior"]["inclusive"] is True
    assert a["protocol"]["error_ms"] == 0
    before, after = b["prior"], b["after"]
    first = max(before["release_ms"], before["delivered_ms"])
    limit = before["deadline_ms"] - before["travel_ms"]
    assert (first, limit, limit-first, limit-b["scenario"]["diff"]["proposed_ms"],
            limit-after["started_ms"], before["deadline_ms"]-after["arrived_ms"]) == (
            1512000, 1518000, 6000, -4000, -22000, -22000)
    # 先冻结本人前缀资格，再加载实启与后效。题内原点明示对照，旧标签留作另一张表。
    data = {}
    src = b["research_alias"]
    assert a["decisions"][0] == [b["match"], *(src[x] for x in ("actor", "slot", "source", "window"))]
    data[src["source"]] = (b["match"], first, before["deadline_ms"], before["travel_ms"])
    def origin(r):
        identity = [r["match"], r["actor"], int(r["slot"]), r["source"], int(r["window"])]
        assert identity in a["decisions"] and identity == a["task_windows"][r["source"]]["key"]
        return r["source"]
    for r in rows(study / "10A-prefix.csv"):
        s = origin(r)
        assert s not in data and r["path"] == "open"
        data[s] = (r["match"], max(int(r["receipt"]), int(r["free"])) * 1000,
                   int(r["deadline"])*1000, int(r["travel"])*1000)
    assert len(data) == len(a["decisions"]) == 7
    assert all(first <= end-dur for _, first, end, dur in data.values())
    starts = {src["source"]: (src["route"], after["started_ms"])}
    for r in rows(study / "10A-action.csv"):
        s = origin(r)
        assert s not in starts
        roots = {a["order_parent"].get(x, x) for x in r["orders"].split("+") if x}
        assert len(roots) == (1 if r["order_covered"] == "full" else 0)
        starts[s] = (r["route"], int(r["start"])*1000 if r["start"] else None)
    arrivals = {src["source"]: after["arrived_ms"]}
    for r in rows(study / "10A-result.csv"):
        s = origin(r)
        assert s not in arrivals
        arrivals[s] = int(r["arrival"])*1000 if r["arrival"] else None
    assert data.keys() == starts.keys() == arrivals.keys()
    # 固定原次实启的合成对应。不授权由相似窗名自动联库。
    address = {k: (m, "B" if k == "c" else "A") for k, (m, *_) in data.items()}
    old = {(r["match"], r["opportunity"]): r for r in rows(labels)}
    assert set(old) == set(address.values()) and len(old) == 7
    out = {}
    for key, (match, ready, end, dur) in data.items():
        r = old[address[key]]
        route, started = starts[key]
        obs = arrivals[key]
        assert r["study"] == "R-FERRY" and r["build"] == "G1"
        assert (int(r["ready_rel_s"])*1000, int(r["outer_s"])*1000) == (ready-end, dur)
        adopted = None if started is None else route == "outer" and ready <= started <= end-dur
        arrived = None if obs is None else obs <= end
        assert (None if not r["arrive_rel_s"] else int(r["arrive_rel_s"])*1000) == (
            None if obs is None else obs-end)
        assert adopted is {"yes": True, "no": False, "unknown": None}[r["adopt"]]
        out[key] = match, ready-end, dur, (started-end if adopted else None), adopted, arrived
    return out


def known(xs):
    xs = list(xs)
    assert all(x is None or type(x) is bool for x in xs)
    return xs.count(True), len(xs) - xs.count(None)


def detour(data, edits, precise, whole=False, closed=frozenset()):
    """只改实启至到达的准备耗时。点问原次，整窗问另需穷尽条件。"""
    if not set(edits) <= set(data) or any(type(x) is not int or not 0 <= x <= U for x in edits.values()):
        raise ValueError("准备毫秒")
    groups, verdicts, status = defaultdict(list), {}, {}
    for k, (game, ready, dur, start, adopt, _) in data.items():
        delta = edits.get(k, 0)
        if dur+delta > U:
            status[k] = "越界待核"
            groups[game].append(None)
            continue
        if ready > -dur-delta:
            status[k] = "不合格"
            continue
        status[k] = "有资格"
        if not delta or adopt is not True:
            v = adopt
        elif k not in precise:
            v = None
        elif start <= -dur-delta:
            v = True
        else:
            v = False if not whole or k in closed else None
        verdicts[k] = v
        groups[game].append(v)
    def presence(v):
        return True if True in v else None if None in v else False
    return known(verdicts.values()), known(map(presence, groups.values())), status, verdicts


def ferry():
    data = matched_sources()
    all_keys = set(data)
    all1 = dict.fromkeys(data, 1)
    tests = [
        ({}, (), ((4, 6), (3, 5))),
        ({"c": 1}, (), ((3, 5), (3, 5))),
        ({"c": 1}, "c", ((3, 6), (3, 5))),
        (all1, (), ((0, 2), (0, 2))),
        (all1, "c", ((0, 3), (0, 2))),
        (all1, all_keys, ((2, 6), (2, 5))),
        (dict.fromkeys(data, 6001), (), ((0, 1), (0, 1))),
        (dict.fromkeys(data, 7001), (), ((0, 0), (0, 0))),
    ]
    for edits, precise, expected in tests:
        assert detour(data, edits, precise)[:2] == expected
        assert detour(data, edits, precise, True, set(precise))[:2] == expected
    assert detour(data, {"c": 1}, "c", True)[3]["c"] is None
    assert detour(data, {"c": 1}, "c")[3]["c"] is False
    assert detour(data, {"c": U-42000}, ())[2]["c"] == "不合格"
    assert detour(data, {"c": U-41999}, ())[2]["c"] == "越界待核"
    def difference(x):
        arms = [[result for *_, chosen, result in x.values() if chosen is side and result is not None]
                for side in (True, False)]
        return Q(sum(arms[0]), len(arms[0])) - Q(sum(arms[1]), len(arms[1]))
    assert difference(data) == Q(1, 6)
    assert known(r[-1] for r in data.values()) == (3, 6)
    bounds = {}
    for e_result, g_adopt in product((True, False), repeat=2):
        completed = dict(data, e=(*data["e"][:-1], e_result), g=(*data["g"][:-2], g_adopt, data["g"][-1]))
        bounds[e_result, g_adopt] = difference(completed)
    assert (min(bounds.values()), max(bounds.values())) == (Q(-1,10), Q(5,12))
    # 含旧窗分段洞、闭点和相邻区间。与逐毫秒真值枚举对照。
    def classify(spans, lo, hi):
        merged = []
        for x, y in sorted(spans):
            if merged and x <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], y)
            else:
                merged.append([x, y])
        if any(x <= lo and hi < y for x, y in merged):
            return True
        if all(hi < x or lo >= y for x, y in merged):
            return False
        return None
    comparisons = 0
    for spans in [[(0,4000), (8000,10000)], [(0,4000), (4000,8000), (6000,10000)]]:
        for lo in (0,3000,3999,4000,6000,8000,9999,10000):
            for hi in (lo, lo+1, lo+1000, lo+1999, lo+6000):
                truth = {any(x <= t < y for x,y in spans) for t in range(lo, hi+1)}
                assert classify(spans, lo, hi) is (truth.pop() if len(truth) == 1 else None)
                comparisons += 1
    print("七窗按期差 1/6，联合补全", *map(str, sorted(bounds.values())),
          "固定实启与整窗", len(tests), "组，分段界", comparisons)


def x03(plans):
    """分片作者的直接函数，与本题独立逐支期望交叉复算。"""
    action = plans["23"]
    team = plans["67"]
    pairs = [("外", "外"), ("外", "短"), ("外", None), (None, None)]
    total = Counter()
    for pair, time, balance, fallback in product(pairs, (4000, 6000, 6001, -1, True, 1., None),
                                                  (-1, 0, 1, False, 0., None), (True, False, None, 1)):
        got = action["branch"]("甲乙", {s:{a} for s, a in zip("甲乙", pair) if a},
                               time=time, balance=balance, fallback=fallback)
        hard = (time == 6001) or (type(balance) is int and balance < 0) or fallback is False
        bad = (type(time) is not int or time < 0 or type(balance) is not int
               or type(fallback) is not bool or None in pair)
        state = "排除" if hard else "不查" if pair == pairs[0] else "待核" if bad else "候选"
        expected = None if None in pair else pair[0] != pair[1]
        assert got["switch"] is expected
        assert got["decision"] == state, (pair, time, balance, fallback, state, got)
        assert got["slack"] == (6000-time if type(time) is int and time >= 0 else None)
        total[state] += 1
    overlap = action["branch"]("甲乙", {"甲":{"外", "短"}, "乙":{"短", "守"}})
    assert overlap["common"] == {"短"} and overlap["switch"] is not True
    assert overlap["needs_policy_change"] is False
    triangle = {"甲":set("AB"), "乙":set("BC"), "丙":set("AC")}
    t = action["branch"]("甲乙丙", triangle)
    assert not t["common"] and t["needs_policy_change"] is True
    assert not t["witnesses"] and t["switch"] is None and t["decision"] == "待核"
    for mask in ({"甲":set("AB"), "乙":{"A"}, "丙":{"A"}}, dict.fromkeys("甲乙丙", set("AB"))):
        tie = action["branch"]("甲乙丙", mask)
        assert tie["needs_policy_change"] is False and tie["switch"] is None
    for invalid in ({}, {"甲":{"A"}}, {"甲":{"A"}, "乙":set()}):
        x = action["branch"]("甲乙", invalid, balance=-1, fallback=None)
        assert x["switch"] is x["needs_policy_change"] is None and x["decision"] == "排除"
        assert x["veto"] == {"预算"} and {"映射", "退路"} <= x["missing"]
    for lost in (True, False):
        x = action["probe"](no_report=lost, unavailable={("复", "追击"), ("停", "发展")})
        assert x["decision"] == "排除" and x["veto"] == {"退路"} and x["select"] is None
        assert not x["direct"]
        no_exit = action["probe"](no_report=lost, fallback=None)
        assert no_exit["decision"] == "待核" and no_exit["select"] is None
    # 3 报各取非空首选集，穷举动作表。独立验证两个量词，不以集合交算法自证。
    sets = [{c for n,c in enumerate("ABC") if (1 << n) & mask} for mask in range(1,8)]
    for choices in product(sets, repeat=3):
        t = action["branch"]("甲乙丙", dict(zip("甲乙丙", choices)))
        values = list(product(*choices))
        assert t["needs_policy_change"] is all(len(set(x))>1 for x in values)
        witness = any(all(a[i] != a[j] for a in values) for i,j in [(0,1),(1,2),(0,2)])
        assert t["switch"] is (True if witness else False if all(len(set(x))==1 for x in values) else None)
    for evidence in (None, [(None, None, None)], {}, {"skill": "追停"}):
        assert action["lesson"](evidence, []) == "补诊"
        assert action["lesson"](evidence, [], authorized=1) == "不可用"
    # 两个多返回值函数额外换界，防止一组参数恰好覆盖正负。
    assert team["recover"](3, {"足额": 3, "缺一": 2}, 0) == {"足额": 0, "缺一": 1}
    assert plans["45"]["sensitivity"](Q(1,5),Q(1,5),[Q(1,4)]) == (None, [Q(1,5)])
    assert plans["45"]["time_sensitivity"]([7999,8000], 2000, 10000)[0] == {7999: True, 8000: True}
    # 逐信号可兼容真态、可行首选集、查费和直读两个版本。答案相同仍需识别读了哪个版本。
    for wrong, lost in product((None, "停", "复", "双"), (False, True)):
        x = action["probe"](wrong, lost)
        alternatives = {"复":{"发展"}, "停":{"发展"} if wrong in ("双","停") else {"追击"}}
        if lost:
            alternatives["无"] = {"发展"}
        assert x["choices"] == alternatives
        assert x["switch"] == (alternatives["复"] != alternatives["停"])
        assert x["floor"] == (1 if wrong or lost else 3)
        assert x["select"] == ("发展" if wrong or lost else "查")
    for clock, waiting, due in [(7000, 2, None), (7001, 1, 7000)]:
        x = action["parallel_line"](clock)
        assert x["batches"] == waiting and x["stop"] == due and len(x["old"]) == 3
        gap, free, total_lines, slots = team["production"](clock)
        assert (gap, free, total_lines) == (20, 10, waiting+2)
        assert [(a,b) for line,a,b in slots if line == 1] == x["new"]
        assert x["ledger"][-1][-1] == (15 if due else 0)
    assert action["parallel_line"](None)["possible"] == {1, 2}

    def project(signal, rev, via, allowed=True, include=True, epoch=1, local=True, key="查"):
        x = action["probe"](no_report=signal)
        scope = ("X03", "红", "教学", 760000, 776000, "木", "本人", "成本根", epoch, signal)
        values = {"发展": (x["immediate"],), "查": (x["floor"],), "追击": (0,)}
        if key == "维持":
            values[key] = values["查"]
        s = team["receipt"]("k3.selection", scope, "s"+rev, values, via=via)
        b = team["receipt"]("k3.branch", scope, rev, {key:values["查"]}, authorized=allowed)
        return team["rank"](values, binding=scope, local=local, selection=s, scout=True, scout_plans={"查"},
                            branch=b if include else None)
    first = project(False, "a", "a")
    assert first["unique"] == "查"
    assert project(True, "b", "b")["unique"] == "发展"
    assert project(True, "b", "a")["unique"] is None
    assert project(False, "a", "a", include=False)["unique"] is None
    assert project(False, "a", "a", allowed=False) == {"status":"不可用"}
    assert project(False, "a", "a", local=False)["unique"] is None
    assert "k3.branch" in project(False, "a", "a", key="维持")["gaps"]
    restored = project(False, "c", "c", epoch=3)
    assert restored["unique"] == first["unique"] and restored["versions"] != first["versions"]
    print("X03 独立条件交叉", sum(total.values()), dict(total), "并列 343 组，误报与无报 8 案，双读 / 撤权 / 恢复，@line-1 三案")



def domain_checks(plans):
    train, study = plans["01"], plans["45"]
    tri = (False, True, None)
    for done, restored in product(tri, repeat=2):
        # 双项有任一失败就能确定总体未达。历史须另取判分，齐三项才交合判。
        val = (0 if False in (done, restored) else None if None in (done, restored) else 1)
        assert train["transfer"]([("重","未见",done,restored)]) == (1,int(val is not None),val,None)
        for correct in tri:
            x = (correct,done,restored)
            out = train["historical_mark"](*x)
            assert out["status"] == ("U" if None in x else "S" if all(x) else "F")
            assert len(out["missing"]) == x.count(None) and len(out["failed"]) == x.count(False)
    assert train["trigger"](8000,5000,None,True,8000) is False
    assert train["opportunities"]([(None,[],True)]) == (0,1,0)
    assert train["opportunities"]([(None,[],True,False)]) == (0,0,1)

    # 未知时点填最早界只作反证。
    values = (None,0,1518000,1518001,1560000)
    for s,r,d,t in product(values,values,(None,1560000),(None,42000,1560001)):
        impossible = d is not None and max(s or 0,r or 0)+(t or 1)>d
        expected = False if impossible else None if None in (s,r,d,t) else True
        actual = study["population_detail"](s,r,d,t)
        assert study["population"](s,r,d,t) is expected
        assert actual["slack"] == (None if None in (s,r,d,t) else d-max(s,r)-t)
        assert len(actual["gaps"]) == (s,r,d,t).count(None)
    # 仅变 c。行动层实启归属、及时采用和独立到达三次裁决。撤结果许可不改行动。
    for t,phase in [(1748999,"OUTSIDE_TASK"),(1749000,"早启"),(1753000,"早启"),
                    (1753999,"早启"),(1754000,"及时"),(1758000,"及时"),(1758001,"迟发")]:
        for full in (True,False):
            f = study["ferry_replay"](t,c_full=full)
            assert study["ferry_replay"](t,c_full=full,result_enabled=False).items() <= f.items()
            assert f["execution"]["started"] == ((4,4) if t<1749000 else (5,5))
            assert f["execution"]["phases"] == ("迟发","及时",phase,"及时","及时")
            assert f["adoption"] == ((4,6) if phase=="及时" else (3,6) if full else (3,5))
            assert f["presence"] == (3,5)
            if t<1754000:
                assert f["conflict"] == {"c":"START_OUTSIDE"} and f["bounds"] is None
                assert f["outcome"] == (3,5) and f["delta"] == Q(1,2)
    print("迁移 9+27 格，10A 资格 150 格，10D 任务、采用和结果 14 组")



def signal_boundary(plans):
    action = plans["23"]
    trial = runpy.run_path(str(K / "11C-trial.py"))
    for t, first in product((772000, 774000, 774001), (True, False, None)):
        state = action["visible"](t, t, t, 776000, ordered=first)[0]
        p = action["revise"](t, first=first)
        r = trial["revisit"](t, first=first)
        assert state == {True:"有效", False:"未入", None:"待核"}[first]
        assert p["current"][2] is r["timely"] is (first if t <= 774000 else False)
        assert p["direct"][1] == (r["order_slack"],)*2
        assert p["again"][1] == (r["fresh_query_slack"],)*2
    for t, seen, blocked, first in product((7999,8000,8001), (7999,8000,8001,None),
                                            (True,False,None), (True,False,None)):
        # 本小题逐毫秒复查。7999 以后已无改道再退的充足时间。
        move = "等待"
        for point in range(7999,t+1):
            known = seen is not None and (seen<point or (seen==point and first is True))
            if known and blocked is not None:
                move = "撤离" if blocked else "前进"
                break
            if point >= 8000:
                move = "撤离"
                break
            move = "待报" if known else "等待"
        assert action["replies"](5000,t,learned=seen,blocked=blocked,first=first)[2] == move
    probe = action["probe"]
    for score in (3,5):
        gain = {"复":{"追击":score,"发展":4},"停":{"追击":6,"发展":2}}
        p = probe(no_report=True,payoffs=gain)
        assert p["choices"]["无"] == p["actions"]["无"] == {"发展"}
        assert p["floor"] == 1 and p["values"]["无"] == 2
        # 同样两个真态，有报与无报的允许动作不同。
        p = probe("双",True,payoffs=gain)
        assert p["choices"] == {"复":{"追击"},"停":{"追击"},"无":{"发展"}} and p["floor"] == 1
    tie = probe(payoffs={"复":{"追击":4,"发展":4},"停":{"追击":6,"发展":2}})
    assert tie["switch"] is None and tie["floor"] == 3 and tie["select"] is None
    assert probe(duration=U-2000)["veto"] == {"时限"}
    for h in (False, True):
        p = probe(duration=U-1999,budget=0 if h else 1,fallback=not h)
        assert p["slack"] is p["latest_start"] is None and p["missing"] == {"时限"}
        assert p["floor"] is None and p["conditional_floor"] == 3
        assert p["veto"] == ({"预算","退路"} if h else set())
    for t, late in ((762000,0),(762001,1),(763000,1000),(763001,1001)):
        margin = [776000 - t - walk - 3000 - 1000 - 2000 for walk in range(7000,8001)]
        assert sum(m<0 for m in margin)==late
        p = probe(start=t,duration=(11000,12000))
        assert p["slack_bounds"] == (min(margin),max(margin)) and p["latest_bounds"] == (762000,763000)
        assert p["timing"] == ("保证" if not late else "必迟" if late==1001 else "失保")
        if 0<late<1001:
            assert not p["veto"] and "保证策略" in probe(start=t,duration=(11000,12000),require_guarantee=True)["veto"]
    # 对照流水与实账逐资源计量。正问和反问互逆，零对照也要保留币种。
    def book(gold, wood):
        return [("金根",9000,"金",gold),("木根",9000,"木",wood)]
    for x,y,wanted in [(book(6,4),book(20,0),(-14,4)),(book(6,4),book(6,0),(0,4)),
                       (book(0,-2),book(0,3),(0,-5)),(book(20,0),book(20,0),(0,0))]:
        for reverse in (True,False):
            net = action["netflow"](x,y,10000,reverse=reverse,inclusive=False)
            assert net == {key:(-m if reverse else m) for key,m in zip(("金","木"),wanted)}
    print("同刻回执 9 组，退出 108 组，两种收益与无报，合计越界，4004 个时长，双边净差 8 组")



def continuation(plans):
    """按闭式门槛先算允许的批次，再逐笔核对三路账。"""
    q = runpy.run_path(str(K / "11C1.py"))
    team = plans["67"]
    counts = Counter()
    for received, held, solo in product((7000, 7001), range(81), (True, False)):
        built = held <= 30
        first = solo and held <= 20
        second = first and held <= (20 if received == 7000 else 5)
        n = int(first) + int(second)
        stop = None if second else 7000 if first else 4000 if built else 1000
        reason = (None if second else ("建造缺木", held-30) if not built else
                  ("共槽", 0) if not solo else ("批次缺木", held-(5 if first else 20)))
        counts[stop] += 1
        old = [(1000, 4000), (4000, 7000), (7000, 10000)]
        new = old[1:1+n]
        slots = sorted([(0, a, b) for a,b in old[1:]] + [(1, a, b) for a,b in new],
                       key=lambda v:(v[1],v[0]))
        spend = ([(1000, "建造", 80)] if built else []) + [
            (a, "新线" if i else "原线", 15) for i, a, _ in slots]
        deposits = [(1000,30), (4000,20), (7000,15), (received,15)]
        ledger, receipts = [], []
        for tick in sorted({at for at,_ in deposits}):
            cash = (80-held + sum(m for at,m in deposits if at <= tick)
                    - sum(m for at,_,m in spend if at < tick))
            paid = 0
            for at, purpose, amount in spend:
                if at == tick:
                    paid += amount
                    assert cash >= paid
                    receipts.append((tick, purpose, amount, cash-paid))
            ledger.append((tick, cash, paid, cash-paid))
        a = q["line_detail"](received, held, solo)
        b = plans["23"]["parallel_line"](received, held, solo)
        c = team["production"](received, hold=held, shared=not solo, detail=True)
        assert a["gap"] == b["initial_gap"] == c["initial_gap"] == held
        assert a["stop"] == b["stop"] == c["stop"] == stop
        assert b["reason"] == c["reason"] == reason
        assert a["ledger"] == b["ledger"] == c["ledger"] == ledger
        assert a["closing"] == c["closing"] == ledger[-1][-1] == 160-held-80*built-15*(2+n)
        assert [(t,"新线" if p=="新增" else p,m) for t,p,m in a["payments"]] == spend
        assert b["payments"] == receipts and [(t,p,m) for p,t,m in c["payments"]] == spend
        assert b["old"] == c["old"] == old and b["new"] == c["new"] == new
        assert [(s,e) for s,e,num,_ in a["batches"] if num] == new
        assert b["batches"] == c["batches"] == n and c["total"] == 2+n and c["schedule"] == slots
        # 部署原地即生效、无补救损耗。每批占其本槽，先交接再续转。
        assert team["deployment"]([("兵",e,e,0,0) for _,_,e in slots],10000)["兵"] == (2+n,2+n)
        for t, available, _, _ in ledger:
            if t == 4000 and built or t == 7000 and first:
                _, to_one = team["constraint"](available-15,int(solo),1,{},unit=15)
                assert bool(to_one) is (first if t==4000 else second)
        jobs = [((i,s),s,e,{i}) for i,s,e in slots]
        assert team["joint"](jobs,1+int(solo)) is None
        assert team["recover"](2,{"新增":n},0) == {"新增":2-n}
    assert counts == {1000:200,4000:82,7000:15,None:27}
    print("@line-1 三路 324 组，逐笔、余额、停因、排程与部署",dict(counts))



def autonomy(plans):
    t = plans["67"]
    gate, = [r["取用与拒绝"] for r in rows(K / "11C2-inputs.csv")
             if (r["外部键"],r["消费特征"]) == ("lead.limits","k7.free")]
    assert "两项独立可行已证即自主" in gate and "缺完整集不判被迫、唯一" in gate
    for a,b,c,closed in product((True,False,None),(True,False,None),(True,False,None),(True,False)):
        result = t["free"]({"攻":a,"守":b,"伏":c},exhaustive=closed,detail=True)
        n = (a,b,c).count(True)
        full = closed and None not in (a,b,c)
        assert result["complete"] is full
        assert (result["full_stratum"] is None) is (not full)
        assert result["verdict"] == ("自主" if n>=2 else "待核" if not full else "被迫" if n else "不可行")
    assert t["free"]({"攻":True,"快攻":True},False,effects={"快攻":"攻"})[0]=="待核"
    assert t["free"](None,authorized=1)=={"status":"不可用"}
    complete = {"攻":True, "守":True}
    for d,expected in [(complete,True),({"攻":True,"守":None},False),(complete,True)]:
        x = t["free"](d,exhaustive=False)
        records = [("甲",x,{"攻"}),("乙",t["free"](complete),{"守"})]
        stages = {i:(options[0],next(iter(choice)),1000) for i,options,choice in records}
        count, rate, *_ = t["preference"](records,"攻")
        proportion, unknown, _, coverage = t["k7_sequence"](stages)
        match, contra = t["concordance"]({"守"},{i:x[:2] for i,x in stages.items()})
        assert count == (int(expected),1,0) and rate == proportion == 1-match == Q(int(expected),1+int(expected))
        assert coverage == (1+expected,)*2 and contra == ({"甲"} if expected else set())
        assert unknown == ({} if expected else {"待核":1})
    print("自主与完整集 54 组，偏好、转向、言行三路撤证和恢复")



def cross_signals(plans):
    trial = runpy.run_path(str(K / "11C-trial.py"))
    action, study = plans["23"], plans["45"]
    q = runpy.run_path(str(K / "11C1.py"))
    x = runpy.run_path(str(K / "11C3.py"))
    choices = (("外","短"),("外","外"),("外",None))
    count = Counter()
    for pair, d, b, safe in product(choices,(4000,6000,6001,U,U+1,True,None),
                                    (-U-2,-U-1,-1,0,U,U+1,True,None),(True,False,None)):
        old = trial["old"](list(pair),duration=d,reserve=b,exit_ok=safe)
        got = action["branch"]([0,1],{i:{a} for i,a in enumerate(pair) if a},
                               remaining=6000,time=d,balance=b,fallback=safe)
        money = type(b) is int and -U-1<=b<=U
        clock = type(d) is int and 0<=d<=U
        hard = safe is False or (money and b<0) or (clock and d>6000)
        gap = safe is None or not money or not clock or None in pair
        answer = ("排除" if hard else "不查" if pair[0]==pair[1] else "待核" if gap else "候选")
        assert old["answer"] == got["decision"] == answer
        assert ("reserve" in old["gaps"]) == ("预算" in got["missing"]) == (not money)
        assert old["slack_ms"] == got["slack"] == (6000-d if clock else None)
        c3 = x["scout"](dict(branches=list(pair),duration=d,reserve=b,fallback=safe),
                        lambda _,args,f:f(*args),clock=(6000,0))
        assert c3[0][1] == answer and ("成本" in c3[3]) == (not money)
        count[answer] += 1
    assert sum(count.values()) == 504
    # 仅接收本题已授权、同版、同任务且已按时序确认的课堂投影。
    trans = {"报复工":"复","报停工":"停","未获有效报告":"无"}
    for fs, ft, gain in product((True,False),(True,False),range(7)):
        raw = trial["red"](fs,ft,True)["branches"]
        assert raw.keys()==trans.keys()
        assert all(type(i) is int and i in (0,1) for r in raw.values() for i in r["possible"])
        canon = {trans[k]:set(r["possible"]) for k,r in raw.items()}
        got = action["probe"]({(True,True):"双",(True,False):"复",(False,True):"停",
                               (False,False):None}[fs,ft],True,
                              payoffs={"复":{"追击":gain,"发展":4},"停":{"追击":6,"发展":2}})
        assert got["compatible"] == {k:{"复停"[i] for i in poss} for k,poss in canon.items()}
        assert got["actions"]["无"] == got["choices"]["无"] == {"发展"} and got["floor"] == 1
        wins = {k:{a[0] for a in acts} for k,acts in got["choices"].items()}
        assert study["scout"](canon,True,(gain,6)) == (wins,1)
        offered = {k:v["possible"] for k,v in raw.items()}
        pay = {"追":(gain,6),"发":(4,2)}
        request = q["scout"](offered,set(trans),gain=pay)
        consumer = x["reports"](offered,set(trans),gain=pay)
        assert request[0] == consumer["choices"] == {k:wins[v] for k,v in trans.items()}
        assert request[1] is consumer["switch"] is got["switch"]
        assert request[2] == consumer["floor"] == got["floor"] == 1
        assert study["scout"]({k:set(v["possible"]) for k,v in raw.items()},True,(gain,6)) is None
        assert study["scout"]({"复":canon["复"],"停":canon["停"]},True,(gain,6)) is None
        missing = action["probe"](no_report=True,excluded={"无"})
        assert missing["floor"] is None and missing["select"] is None
    # 每个动作的原收益可表示，单扣费用仍须再验净额。
    for z in (-U-1,-U,-1,0,U):
        gain = {"追":(z,6),"发":(z,2)}
        signals = {"报复工":{0},"报停工":{1}}
        criterion = q["scout"](signals,set(signals),gain=gain)
        projection = x["reports"](signals,set(signals),gain=gain)
        p = action["probe"](payoffs={"复":{"追击":z,"发展":z},"停":{"追击":6,"发展":2}})
        expected = None if z==-U-1 else min(z,6)-1
        assert p["conditional_floor"] == p["floor"] == criterion[2] == projection["floor"] == expected
    # X04.d.3 复用 X03.d 的判据，重取本题时窗、费用和退路。
    supplied = keyed(rows(K / "11C3-X01.csv"),"端口")
    assert supplied["X04.d.3"]["输入"] == "X03.d"
    assert [supplied["X03.d."+i]["输入"] for i in "123"] == ["X03.a","X03.b","X03.c"]
    winners = {"空":{"建丁"},"阻":{"维持"},"未获有效报告":{"维持"}}
    due = 10000-8000-1000
    alternatives = {"维持":(0,),"建甲":(5-6,),"建丙":(0-6,)}
    for d,expected in [(1000,"候选"),(1001,"排除"),(None,"待核")]:
        plan = action["branch"](winners,winners,remaining=due,time=d,balance=0,fallback=True)
        assert plan["decision"] == expected
        if d==1000:
            after = {s:(10-6 if "建丁" in choices else 0)-1 for s,choices in winners.items()}
            assert after == {"空":3,"阻":-1,"未获有效报告":-1}
            assert action["selection"](dict(alternatives,查丁=(min(after.values()),))) == ({"维持"},False)
        elif d is None:
            assert action["selection"](alternatives,pending={"查丁"}) == ({"维持"},True)
    assert action["selection"](dict(alternatives,建丁=(10-6,))) == ({"建丁"},False)
    print("六秒题余额 504 组",dict(count),"课堂原键到 K23、K45 28 组，未转译及漏支停用")



def audit_projection(study):
    """只核 Audit-1 的原概率入口和随后已核投影。独立名册、路径和盲标仍由 10C 验。"""
    source = D / "10-cross-match/10C.json"
    proof = json.loads((D / "proof/10.json").read_text())
    assert proof["files"][str(source.relative_to(ROOT))] == sha256(source.read_bytes()).hexdigest()
    frozen = json.loads(source.read_text())["audit"]
    plan = keyed(frozen, "id")
    def receive(records):
        expected = {"W1":Q(1,2), "W2":Q(1,4), "W3":Q(1,2), "W4":Q(1), "W5":Q(1,4)}
        for r in records:
            literal = r["pi"]
            if type(literal) is not str or not re.fullmatch(r"[1-9][0-9]*(/[1-9][0-9]*)?", literal):
                raise ValueError("原概率格式")
            if Q(literal) != expected.get(r["id"]):
                raise ValueError("不合 Audit-1 登记")
        return study["audit"](records,plan)
    out = (4,8,4,Q(2,3),["W4"])
    assert receive(frozen) == out
    for s in ("2/4","1/2","0.5","1/2 ","01/2","0","1/0","5/8","2",.5,True,None):
        try:
            actual = receive([dict(r,pi=s) if r["id"]=="W1" else r for r in frozen])
        except ValueError:
            assert s not in ("2/4","1/2")
        else:
            assert s in ("2/4","1/2") and actual == out
    print("Audit-1 原概率域 12 例，登记不变，合格两例均漏 2/3")



def scout_clock(plans):
    """拟启只针对补侦。即时方案仍从 760000 可动。"""
    probe = plans["23"]["probe"]
    t = plans["67"]
    timing = runpy.run_path(str(K / "11C1.py"))["timing"]
    serial = runpy.run_path(str(K / "11C3.py"))["serial_detail"]
    def compare(at,bounds,p):
        a = timing(bounds,at)
        c = serial(at,*bounds)
        assert not a["rejected"] and not c["rejected"]
        assert a["raw"] == c["raw"] == p["duration"] == bounds
        assert a["slack"] == c["slack"] == p["slack_bounds"]
        assert a["source_slack"] == c["source_slack"]
        assert a["latest"] == c["latest"] == p["latest_bounds"][0]
        assert c["state"] == p["timing"]
        assert a["state"] == {"必迟":"必晚","待核":"时长待核","保证":"有保证","失保":"失保证"}[p["timing"]]
    # 令时也只知上界时，没有固定的 2000 毫秒下限。
    variable = timing((None,12000),774001,order=(None,2000))
    assert variable["slack"] == (-12001,1999) and variable["state"] == "失保证"
    assert serial(774001,None,12000,command=(None,2000))["slack"] == variable["slack"]
    for bounds,order in (((1,None),(0,U)),((None,U),(1,None))):
        assert timing(bounds,774001,order=order)["rejected"]
        assert serial(774001,*bounds,command=order)["rejected"]
    observed = Counter()
    for at in range(760000,776001):
        # 最晚可用报告 774000，非负查时。只给上界时仍可凭这两个独立条件判迟。
        expected = "保证" if at<=762000 else "失保" if at<=774000 else "必迟"
        p = probe(start=at,duration=(None,12000))
        assert p["duration"] == (None,12000) and p["duration_gaps"] == {"查证下界"}
        assert p["latest_bounds"] == (762000,774000) and p["slack_bounds"] == (762000-at,774000-at)
        assert p["timing"] == expected and p["select"] == {"保证":"查","失保":None,"必迟":"发展"}[expected]
        assert ("时限" in p["veto"]) == (at>774000)
        compare(at,(None,12000),p)
        observed[expected] += 1
    assert observed == {"保证":2001,"失保":12000,"必迟":2000}

    # 问题、物理可行性、保证要求各自取值。只把条件净额用于带有否决和待核掩码的排序。
    def project(at, delay, p):
        scope = ("X03","己","红方",760000,at,delay,"木","费用1",776000,1)
        values = {"查":(p["conditional_floor"],),"发展":(p["immediate"],),"追击":(0,)}
        b = t["receipt"]("k3.branch",scope,"b",{"查":values["查"]})
        s = t["receipt"]("k3.selection",scope,"s",values,via="b")
        rank = t["rank"](values, binding=scope, local=True, selection=s, scout=True, branch=b,
                         scout_plans={"查"}, denied={"查"} if p["veto"] else set(),
                         pending={"查"} if p["missing"] else set())
        assert rank["unique"] == p["select"]
    count = 0
    valid = (None,(None,None),(None,0),(None,1),(None,12000),(0,None),(1,None),(12000,None),
             (U-2000,None),(None,U-2000),(0,12000),(11000,12000),(12000,12000))
    for at,d,require in product((760000,762000,762001,763000,763001,773999,774000,774001,775999,776000),
                                valid,(True,False)):
        lo,hi = d if d is not None else (None,None)
        left = 774000-at
        p = probe(start=at,duration=d,require_guarantee=require)
        earliest = left-(0 if lo is None else lo)
        latest = None if hi is None else left-hi
        expect = ("必迟" if earliest<0 else "待核" if hi is None else "保证" if latest>=0 else "失保")
        assert p["duration"] == (lo,hi) and p["timing"] == expect
        assert p["slack_bounds"] == (latest,earliest)
        assert ("时限" in p["veto"]) == (expect=="必迟")
        assert ("保证策略" in p["veto"]) == (require and expect=="失保")
        compare(at,(lo,hi),p)
        project(at,d,p)
        count += 1
    for d in (True,(False,12000),(-1,None),(1,0),(None,1.0),(0,U-1999),U-1999):
        for blocked in (True,False):
            p = probe(start=774001,duration=d,budget=int(not blocked),fallback=not blocked)
            assert p["duration_error"] and p["total"] is None
            assert p["slack_bounds"] == p["latest_bounds"] == (None,None)
            assert p["veto"] == ({"预算","退路"} if blocked else set())
            assert p["select"] == ("发展" if blocked else None)
            raw = d if type(d) is tuple else (d,d)
            assert timing(d,774001)["rejected"] and serial(774001,*raw)["rejected"]
            project(774001,d,p)
    print("三路单边界查证 16001 点",dict(observed),"有效域与排序",count,"非法与越界 14 组")


def use_scope():
    # 一次已授权的教学读取，受方逐项同版对照，模拟域内返回与拒绝。不能处理外部票据。
    b = json.loads((D / "09-ai-review/bridge.json").read_text())
    pri = b["prior"]
    scope = dict(workspace="W", actor=b["actor"], game=b["match"], group=b["task_root"],
                 target=b["question"], subject="四骑@1", observation="本人", purpose="讲解",
                 grant=3, permission="本题时限", stage="事前", source="E06@1", build=b["build"],
                 protocol="initial", branch="observed", origin="game-ms", unit="ms", precision=1,
                 denominator=None, feature="decision.slack_ms", definition="T1.06@教学1",
                 method="T1.06", coverage="前缀", constraints="含等", version=tuple(b["revisions"]),
                 evaluating=1512000, cutoff=1512000, evaluated="首可动", option="外路", state="有证")
    def token(x):
        # 固定字段类型，无浮点、无隐式布尔强转。此处只比较同一进程的教学投影。
        return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    def bind(permit, epoch, offered, value):
        if permit is not True:
            return "不可用"
        want = dict(scope, grant=epoch)
        if (type(epoch) is not int or type(offered) is not dict or offered.keys() != want.keys()
                or any(type(want[k]) is not type(offered[k]) for k in want) or token(want) != token(offered)):
            return "重取"
        if (type(value) is not tuple or len(value) != 2 or
                not all(type(x) is int and -U-1 <= x <= U for x in value) or value[0] > value[1]):
            return "重取"
        # 用同域独立已核的 05/06 输入复核可见候选。点题只允许零误差同值。
        check = pri["deadline_ms"]-max(pri["delivered_ms"], pri["release_ms"])-pri["travel_ms"]
        if value != (check, check):
            return "冲突"
        return "时间合格" if value[0] >= 0 else "时间不合"
    ok = (6000, 6000)
    assert bind(True, 3, scope, ok) == "时间合格"
    for key in scope:
        other = dict(scope)
        other[key] = ("异域" if key != "precision" else True)
        assert bind(True, 3, other, ok) == "重取", key
        assert bind(False, 3, other, None) == "不可用"
    assert bind(True, 3, dict(scope, version=list(scope["version"])), ok) == "重取"
    for bad in ((6000., 6000.), (True, 6000), 6000, (), (1, 0), (-U-2, 0)):
        assert bind(True, 3, scope, bad) == "重取"
    assert bind(True, 3, scope, (-22000, -22000)) == "冲突"
    assert bind(True, 5, scope, ok) == "重取"
    assert bind(True, 5, dict(scope, grant=5), ok) == "时间合格"
    print("F1 实读", len(scope), "项逐一错配拒复用，六种值型或范围错误，冲突、撤权与换代")


def changed_query(preds):
    # 固定范围仅问采用、按局出现和按期到达。三种请求只读已冻结资格。
    # 采用轨里未命中的 g 也保留 66。模拟局部补报和撤证，并与重新遍历同一个源比。
    data = matched_sources()
    entries = {k: f"k4.adoption/{k}" for k in data}
    used = {(f"action.start_ms/{k}", entries[k], "原始" if a is True else
             "负查询" if a is None else "过程") for k, (*_, a, _) in data.items()}
    # 只显式展开试变的 g 查询。其他五局重建资格、完整性与采用的责任见 matched_sources。
    used |= {(entries[k], "k4.presence/"+row[0], "过程") for k, row in data.items()}
    assert "k4.adoption" in preds["k4.presence"] and "k4.adoption" not in preds["k4.outcome"]
    assert ("action.start_ms/g", entries["g"], "负查询") in used
    m = data["g"]
    by_game = defaultdict(list)
    for k, r in data.items():
        by_game[r[0]].append(k)
    def observe(at):
        return True if at is not None and m[1] <= at <= -m[2] else None
    def full(at):
        v = {k: (observe(at) if k == "g" else r[-2]) for k, r in data.items()}
        out = {entries[k]: a for k, a in v.items()}
        for game, ks in by_game.items():
            seen = {v[k] for k in ks}
            out["k4.presence/"+game] = True if True in seen else None if None in seen else False
        out.update({"k4.outcome/"+k:r[-1] for k, r in data.items()})
        return out
    old = full(None)
    reads = set()
    frontier = {"action.start_ms/g"}
    while frontier:
        frontier = {c for i, c, _ in used if i in frontier} - reads
        reads.update(frontier)
    assert reads == {"k4.adoption/g", "k4.presence/FG-06"}
    result = old.copy()
    for point in (-45000, -42000, -41999, None, -45000):
        # 该窗唯一；迟于截止的单点不足以证伪整窗。
        result["k4.adoption/g"] = observe(point)
        result["k4.presence/FG-06"] = result["k4.adoption/g"]
        assert result == full(point)
        test = known(result[entries[k]] for k in data)
        assert test == ((5, 7) if point in (-45000, -42000) else (4, 6))
        games = known(result["k4.presence/"+g] for g in by_game)
        assert games == ((4, 6) if point in (-45000, -42000) else (3, 5))
    assert old["k4.adoption/g"] is None and old["k4.outcome/g"] is False
    print("FG-06 补点、闭界、过界、撤证、恢复，重查 2 处分量，另 18 处不动；五次均与整表相符")


def shards(features):
    plans = {}
    for part in PARTS:
        path = K / f"11C2-K{part}.csv"
        table = keyed(rows(path), "键")
        assert table.keys() == {k for k in features if k[1] in part}
        for row in table.values():
            assert list(row) == "键 供给与边界 取证与实读 分量与量纲 推演与仲裁 缺口与失效 正例 反例".split()
            assert all(v.strip() for v in row.values()) and row["正例"] != row["反例"]
        script = str(path.with_suffix(".py"))
        names = {"k6.sequence": "k6_sequence", "k7.sequence": "k7_sequence",
                 "k5.sensitivity": "time_sensitivity"}
        required = {names.get(key, key.split(".")[1]): key for key in table}
        assert len(required) == len(table)
        calls = Counter()
        def observe(frame, event, arg):
            if event == "call" and frame.f_code.co_filename == script:
                calls[frame.f_code.co_name] += 1
        saved = sys.getprofile()
        try:
            sys.setprofile(observe)
            plans[part] = runpy.run_path(script, run_name="__main__")
        finally:
            sys.setprofile(saved)
        missing = [required[n] for n in required if not calls[n]]
        assert not missing, ("讲义未调用", missing)
        print("K"+part, len(required), "键均执行；单函数调用最少", min(calls[n] for n in required))
    return plans


if __name__ == "__main__":
    features, preds = dag()
    producers(features)
    ferry()
    use_scope()
    changed_query(preds)
    plans = shards(features)
    x03(plans)
    domain_checks(plans)
    signal_boundary(plans)
    continuation(plans)
    autonomy(plans)
    audit_projection(plans["45"])
    cross_signals(plans)
    scout_clock(plans)
