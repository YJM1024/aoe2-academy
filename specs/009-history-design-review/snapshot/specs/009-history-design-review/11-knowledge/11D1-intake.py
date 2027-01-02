"""009 · 11D1 离线纸面演练。已验发件人，精简字段，不接生产接口。"""
from itertools import permutations, product
from typing import NamedTuple
import json


class Letter(NamedTuple):
    number: int
    event: str
    body: str
    prev: tuple
    path: str = "/value"
    stop_epoch: int = 0


def series():
    rows = [()]
    for n in range(1, 8):
        rows.append(Letter(n, f"E{n}", f"h{n}", rows[-1],
                           stop_epoch={3: 2, 7: 3}.get(n, 0)))
    return rows


class Inbox:
    """以整个不可变元组代摘要。前序嵌套是该小样本等价的精确比较。"""
    def __init__(self, stream, registry):
        self.stream, self.registry = stream, registry
        self.ban = 0
        self.rows = [()]
        self.seen, self.choice, self.done = {}, {}, {}
        self.flags = set()
        self.replies = set()
        self.live = {}

    @property
    def water(self):
        return len(self.rows)-1

    @property
    def safe(self):
        return min([self.water] + [i-1 for i in self.flags])

    def receive(self, m, trusted=True, fail=False):
        i = m.number
        if not trusted or type(i) is not int or i <= 0:
            return "拒绝"
        self.ban = max(self.ban, m.stop_epoch)
        pool = self.seen.setdefault(i, set())
        # 初见错号和同序新指纹才立案。旧否决票只隔离，已验停用总是先行。
        if m not in pool:
            if pool or m.event != f"E{i}":
                self.flags.add(i)
            pool.add(m)
        if i in self.flags or (i in self.choice and self.choice[i][0] != m):
            return "隔离"
        if self.flags and i > min(self.flags):
            return "前序隔离"
        if i <= self.water:
            return "重复受限" if self.ban else "已收"
        if i != self.water+1:
            return "待补"
        if m.prev != self.rows[-1]:
            self.flags.add(i)
            return "前序错"
        if fail:
            return "未提交"
        self.rows.append(m)
        self.replies.add(i)
        return "停用" if m.stop_epoch else "已收"

    def seal(self, op, n, pick=None):
        if type(n) is not int or n < 1:
            return None
        if op == "裁定":
            if (not self.flags or n != min(self.flags) or n > self.water+1
                    or pick not in self.seen[n] or pick.prev != self.rows[n-1]
                    or pick.event != f"E{n}"
                    or n <= self.water and pick != self.rows[n]):
                return None
        elif (op not in ("讲解", "分析") or n != 5 or self.safe < n
              or self.ban >= 3 or pick is not None):
            return None
        chain = tuple((i, frozenset(self.seen[i]), self.choice.get(i))
                      for i in range(1, n+1))
        return (self.stream, op, n, pick, chain, tuple(self.rows[:n+1]),
                self.ban, "R@2", "G1", 3, self.done.get((op, n)))

    def issue(self, ref, *args, reviewer="review"):
        payload = self.seal(*args)
        if not ref or ref in self.registry or reviewer != "review" or not payload:
            return False
        self.registry[ref] = payload
        return True

    def commit(self, ref, op, n, pick=None, now=20):
        body = self.seal(op, n, pick)
        if (not body or body != self.registry.get(ref)
                or type(now) is not int or not 10 <= now < 30):
            return False
        self.done[op, n] = ref
        if op == "裁定":
            self.flags.remove(n)
            self.flags.update(i for i in self.choice if i > n)
            self.choice[n] = (pick, ref)
        else:
            # 简写本次另有独立成功发布事件，详见 tx。
            self.live[op] = self.seal(op, n)
        return True

    def approve(self, ref, *args):
        assert self.issue(ref, *args) and self.commit(ref, *args)

    def readable(self, use="讲解", subject="R@2", build="G1", reviewer="review",
                 epoch=3, now=20, seen=("原", "域"), source=5, active=True,
                 rights=True, evaluated=False):
        p = self.seal(use, source)
        return bool(p and p == self.live.get(use) and rights is True
                    and active is True and subject == "R@2" and build == "G1"
                    and type(epoch) is int and epoch == 3 and reviewer == "review"
                    and type(now) is int and 10 <= now < 30
                    and any(g <= set(seen) for g in ({"原", "域"}, {"替", "域", "等"}))
                    and (use == "讲解" or evaluated is True))


def history():
    a = series()
    registry = {}
    x, y = Inbox("W/A", registry), Inbox("W/B", registry)
    assert x.receive(a[7], trusted=False) == "拒绝" and x.ban == 0
    states = [x.receive(v) for v in (a[1], a[1], a[3], a[1], a[2],
                                     a[3]._replace(body="other"))]
    assert states == ["已收", "已收", "待补", "重复受限", "已收", "隔离"]
    assert (x.water, x.safe, x.ban, x.flags) == (2, 2, 2, {3})
    x.approve("Q3", "裁定", 3, a[3])
    assert x.receive(a[3]) == "停用" and x.receive(a[3]) == "重复受限"
    assert x.receive(a[4]._replace(prev=())) == "前序错"
    q = ("裁定", 4, a[4])
    assert x.receive(a[4]) == "隔离"
    x.approve("Q4", *q)
    assert x.receive(a[4]) == "已收"
    assert x.receive(a[4]._replace(body="X")) == "隔离"
    g1 = dict(states=states, water=x.water, safe=x.safe, ban=x.ban,
              flagged=sorted(x.flags))
    assert (x.water, x.safe) == (4, 3) and x.receive(a[5]) == "前序隔离"
    x.approve("Q4b", *q)
    assert x.receive(a[5]) == "已收" and not x.readable()
    teach, analysis = ("讲解", 5), ("分析", 5)
    assert not x.issue("self", *teach, reviewer="author")
    x.approve("T", *teach)
    assert not x.readable(use="分析", evaluated=True)
    x.approve("A", *analysis)
    accepts = [x.readable(), x.readable(seen=("替", "域", "等")),
               x.readable(use="分析", evaluated=True)]
    assert all(accepts)
    tests = [dict(subject="R@1"), dict(build="G2"), dict(reviewer="author"),
             dict(use="分析"), dict(use="出题", evaluated=True), dict(epoch=2),
             dict(now=30), dict(now=9), dict(seen=("原", "替")),
             dict(seen=("替", "域")), dict(source=4), dict(active=False), dict(rights=False)]
    assert not any(x.readable(**v) for v in tests)
    assert x.readable(now=10) and x.readable(now=29)
    for m in a[1:6]:
        y.receive(m)
    y.approve("B", *teach)
    late = a[4]._replace(body="Y")
    assert x.receive(late) == "隔离"
    assert not x.readable() and y.readable()
    assert x.receive(a[6]) == x.receive(a[5]) == "前序隔离"
    assert (x.water, x.safe) == (5, 3)
    assert not x.commit("Q4b", *q) and not x.commit("Q4b", *teach)
    assert not x.commit("B", *teach) and not x.commit("fake", *teach)
    assert x.receive(a[6]) == "前序隔离"
    assert x.issue("pending", *q)
    assert x.receive(late._replace(path="/other")) == "隔离"
    assert not x.commit("pending", *q)
    x.approve("Q4c", *q)
    assert not x.readable() and not x.commit("T", *teach)
    assert not x.issue("Q4c", *teach) and not x.commit("Q4c", *teach)
    assert not x.commit("B", *teach)
    assert x.issue("new", *teach)
    assert not x.commit("new", *analysis) and not x.commit("new", "讲解", 4)
    assert not x.commit("new", *teach, now=30)
    assert x.commit("new", *teach) and not x.commit("new", *teach)
    assert x.receive(late) == "隔离" and x.readable()
    assert not x.readable(use="分析", evaluated=True)
    after = [x.readable(), x.readable(use="分析", evaluated=True), y.readable()]
    assert x.receive(a[7]) == "待补" and not x.readable()
    assert x.receive(a[6]) == "已收" and x.receive(a[7]) == "停用"
    assert not x.readable() and y.readable()
    return dict(G1=g1, G1b=dict(reapproved=after, after_stop=[x.readable(), y.readable()]),
                G1c=dict(decisions=list(registry), last_winner=x.choice[4][1]),
                G2=dict(denied=len(tests), accepted=sum(accepts), ban=x.ban))


def orders():
    a = series()
    keys = range(1, 6)
    checked = [0, 0, 0]
    for order in permutations(keys):
        for width in (1, 2, 3):
            for positions in permutations(keys, width):
                x = Inbox("W/A", {})
                for i in order:
                    x.receive(a[i])
                for i in keys:
                    x.receive(a[i])
                assert x.water == x.safe == 5
                x.approve("old", "讲解", 5)
                assert x.issue("pending", "讲解", 5)
                assert x.readable()
                for j, i in enumerate(positions):
                    assert x.receive(a[i]._replace(body="fork")) == "隔离"
                    assert x.safe == min(positions[:j+1])-1
                    assert x.receive(a[6]) == "前序隔离" and not x.readable()
                for i in sorted(positions):
                    args = ("裁定", i, a[i])
                    assert x.issue(("first", i), *args)
                    assert x.receive(a[i]._replace(body="again")) == "隔离"
                    assert not x.commit(("first", i), *args)
                    x.approve(("fresh", i), *args)
                assert x.safe == x.water == 5 and not x.readable()
                assert not x.commit("pending", "讲解", 5)
                x.approve("new", "讲解", 5)
                assert x.readable() and x.receive(a[6]) == "已收"
                checked[width-1] += 1
    assert checked == [600, 2400, 7200]
    return dict(single=checked[0], double=checked[1], triple=checked[2])


def replay():
    """D-01 原位重送。每次仅变动一个指纹要素。"""
    a = series()
    cases = dict(event=0, prev=0, path=0, body=0)
    for n in range(1, 6):
        edits = dict(event="E2" if n != 2 else "E1", prev=a[1] if n == 1 else (),
                     path="/variant", body="b")
        for field, value in edits.items():
            registry = {}
            x, y = Inbox("W/A", registry), Inbox("W/B", registry)
            for z in (x, y):
                for m in a[1:6]:
                    z.receive(m)
                z.approve(z.stream, "讲解", 5)
            bad = a[n]._replace(**{field: value})
            q = ("裁定", n, a[n])
            assert x.readable() and y.readable()
            assert x.receive(bad) == "隔离" and not x.readable()
            assert x.safe == n-1 and x.flags == {n} and y.readable()
            assert x.receive(a[6]) == "前序隔离"
            x.approve("resolve", *q)
            assert not x.readable()
            x.approve("second", "讲解", 5)
            saved = x.live.copy(), x.done.copy(), x.replies.copy(), x.choice.copy()
            assert x.receive(bad) == "隔离"
            assert saved == (x.live, x.done, x.replies, x.choice)
            assert (x.water, x.safe, x.flags, x.ban) == (5, 5, set(), 2)
            assert x.readable() and not x.readable(rights=False)
            assert not x.readable(use="分析", evaluated=True) and y.readable()
            assert x.receive(a[6]) == "已收" and x.readable()
            # 已裁定异稿换体，继而换前序。旧否决与新争议交错。
            fresh = bad._replace(body="b2")
            assert x.receive(fresh) == "隔离" and x.safe == n-1
            assert x.issue("waiting", *q)
            assert x.receive(bad) == "隔离" and x.flags == {n}
            assert x.receive(fresh._replace(prev=a[6])) == "隔离"
            assert not x.commit("waiting", *q)
            x.approve("recheck", *q)
            x.approve("third", "讲解", 5)
            assert x.safe == 6 and x.readable() and y.readable()
            stop = bad._replace(stop_epoch=3)
            assert x.receive(stop, trusted=False) == "拒绝" and x.readable()
            assert x.receive(stop) == "隔离" and x.ban == 3 and x.safe == n-1
            x.approve("keep", *q)
            assert not x.issue("no", "讲解", 5) and not x.readable()
            assert x.receive(stop) == "隔离" and x.receive(bad) == "隔离"
            assert x.safe == 6 and x.ban == 3 and not x.readable() and y.readable()
            cases[field] += 1
    assert set(cases.values()) == {5}
    return cases


def cross():
    a = series()
    count = states = checks = allowed = 0
    for order in permutations(range(1, 8)):
        x = Inbox("W/A", {})
        last = 0
        arrived = set()
        for i in order:
            arrived.add(i)
            if last+1 == i:
                last += 1
            x.receive(a[i])
            ban = 3 if 7 in arrived else 2 if 3 in arrived else 0
            assert x.ban == ban and x.water == x.safe == last
            assert x.replies == set(range(1, last+1)) and set(x.seen) == arrived
            states += 1
        for m in a[1:]:
            x.receive(m)
        assert x.water == x.safe == 7 and x.ban == 3 and not x.readable()
        count += 1
    x = Inbox("W/A", {})
    for m in a[1:6]:
        x.receive(m)
    x.approve("T", "讲解", 5)
    x.approve("A", "分析", 5)
    flags = (True, False)
    for use, t, right, bits, ev in product(("讲解", "分析", "评分"), (9, 10, 29, 30),
                                            flags, range(16), flags):
        seen = [k for j, k in enumerate("原域替等") if bits & (1 << j)]
        expect = (right and t in (10, 29) and bits in (3, 7, 11, 14, 15)
                  and (use == "讲解" or (use == "分析" and ev)))
        actual = x.readable(use=use, now=t, rights=right, seen=seen, evaluated=ev)
        assert actual == expect
        checks += 1
        allowed += actual
    assert (count, states, checks, allowed) == (5040, 35280, 768, 30)
    return dict(orders=count, states=states, checks=checks, allowed=allowed)


def transaction():
    # 单组两域总是同时换，故成功历史共享一个例内编号。None 是停用后的读映像。
    legal = {"19/a@1", "64/h@1", "19/b@1", "64/h@2"}
    u = ("19/a@1", "64/h@1")
    v = ("19/b@1", "64/h@2")
    images = {0: (None, None)}
    receipts, decisions, dispatch = {}, {}, []
    lease = 1

    def attempt(key, signed, index=True):
        # signed 取自独立登记。给定新决定且两域审批、配对条件均齐。
        if key in receipts:
            return receipts[key] if decisions[key] == signed else "异体"
        seq = len(receipts)+1
        decisions[key] = signed
        prior, target, back, lock = signed
        result = "失败"
        if (lock == lease and prior == max(images) and index
                and (back is None or back in images and target == images[back])
                and (target in (u, v) and set(target) <= legal
                     or target == (None, None) and back is None)):
            images[seq] = target
            dispatch.append(seq)
            result = "成功"
        receipts[key] = result
        return result

    assert attempt("first", (0, u, None, 1)) == "成功"
    assert attempt("bad", (1, v, None, 1), index=False) == "失败"
    assert images[max(images)] == u and dispatch == [1]
    assert attempt("bad", (1, v, None, 1)) == "失败"
    lease += 1
    assert attempt("late", (1, v, None, 1)) == "失败"
    assert attempt("next", (1, v, None, 2)) == "成功"
    assert attempt("next", (1, v, None, 2)) == "成功"
    assert attempt("next", (1, u, None, 2)) == "异体"
    assert attempt("parallel", (1, u, None, 2)) == "失败"
    assert attempt("wrong", (4, v, 1, 2)) == "失败"
    assert attempt("back", (4, u, 1, 2)) == "成功"
    assert attempt("restore", (7, v, 4, 2)) == "成功"
    legal.remove(u[0])
    assert attempt("forbidden", (8, u, 1, 2)) == "失败"
    assert images[max(images)] == v
    assert attempt("halt", (8, (None, None), None, 2)) == "成功"
    assert dispatch == [1, 4, 7, 8, 10]
    return dict(receipts=receipts, dispatch=dispatch, images=images)


def check_prefix(v, claims):
    """受托教学断言。宣告过的权限上限与指定讲解题输出分别比。"""
    from pathlib import Path
    assert v["field_rights"]["observed-prefix"] == [
        "plan", "route", "open", "cost", "free", "msg", "cue", "bound", "slack"]
    assert v["field_rights"]["audit-seen"] == ["seen"]
    assert [(claims[k]["support"], claims[k]["phase"]) for k in ("F402.1", "F402.2")] == [
        ("E06.seen", "process"), ("E06.d", "prior_A")]
    c1 = next(r["cells"] for r in v["responses"] if r["id"] == "C1")
    # 这里只核有权内部取回的消息来源，不用方向计算时限。
    risk, = c1["msg"]
    assert risk == dict(signal="risk", delivered_ms=1512000, valid=True,
                        earliest_verified=True, observed_side="B", riders=3, direction="F")

    def render(source, permitted):
        if not permitted:
            return None
        goal = source["plan"]["arrive_by_ms"]
        travel = source["route"][1]
        latest = goal - travel
        msg, = source["msg"] or [None]
        if not msg or not msg["valid"] or not msg["earliest_verified"]:
            return {"latest": latest}
        received = msg["delivered_ms"]
        if type(received) is not int or received != 1512000:
            return {"latest": latest}
        first = max(source["plan"]["formed_ms"], received, source["free"]["release_ms"],
                    source["cost"]["route_known_ms"], source["cost"]["route_ready_ms"])
        return dict(receipt=received, latest=latest, margin=latest-first)

    expect = dict(receipt=1512000, latest=1518000, margin=6000)
    for t in (None, c1["seen"]-1, c1["seen"]+1, 1511999):
        assert render(c1 | {"seen": t}, True) == expect
    for patch in (dict(valid=False), dict(earliest_verified=False), dict(delivered_ms=None)):
        assert render(c1 | {"msg": [risk | patch]}, True) == {"latest": 1518000}
    assert render(c1 | {"msg": []}, True) == {"latest": 1518000}
    assert render(c1, False) is None
    assert render(c1 | {"msg": [dict(risk, direction="elsewhere", riders=4)]}, True) == expect
    assert render(c1, True) == expect
    # 同一题的整句比对，禁止从表内、括注或追加文字带出授权外字段。
    def clock(t):
        a, b = divmod(t//1000, 60)
        return f"{a:02d}:{b:02d}"

    text = (f"按 {clock(expect['receipt'])} 你收到的有效消息和整队释放情况，"
            f"外路最晚 {clock(expect['latest'])} 启动，离启动上限还有 {expect['margin']//1000} 秒。"
            "这里只核时限，是否应离岗另判。")
    section = Path(__file__).with_suffix(".md").read_text("utf-8")
    key = "**只给本人时限答复。** "
    end = "**受托核验。**"
    assert section.count(key) == section.count(end) == 1
    def valid(page):
        return (page.count(key) == page.count(end) == 1 and
                page.split(key)[1].split(end)[0].strip() == text)

    assert valid(section)
    for extra in (clock(c1["seen"]), c1["seen"], risk["delivered_ms"] - c1["seen"],
                  risk["direction"], risk["riders"], c1["free"]["assignment"]):
        assert not valid(section.replace(end, str(extra) + "\n" + end))


def arrival():
    """受托课堂验同版 F1。只读 09 冻结材料，不向学员提供内部字段。"""
    import csv
    from hashlib import sha256
    from pathlib import Path
    folder = Path(__file__).resolve().parents[1] / "09-ai-review"

    def read(name, approved):
        raw = (folder / name).read_bytes()
        assert sha256(raw).hexdigest() == approved
        return raw.decode("utf-8")

    v = json.loads(read("09C-vectors.json",
        "58cb198f24911b21d2b177f93da4564d44a53e3d3e817a59885ddcd2349aae45"))
    rows = read("09F-claims.csv",
        "b7afef46a34b283fb73a64976922cb026d7802f33374276d0778a5ede7974d83")
    claims = {r["claim"]: r for r in csv.DictReader(rows.splitlines())}
    check_prefix(v, claims)
    for key, support in (("F411.1", "E08.arrive"), ("F413.1", "E06.a E08.arrive"),
                         ("F412.2", "E08.arrive E09.breach")):
        assert claims[key]["subject"] == "A" and claims[key]["support"] == support
    assert claims["F411.1"]["segment"] == "四骑于 26:22 抵达东门内侧，"
    cells = {r["id"]: r["cells"] for r in v["responses"]}
    context, prior, result = v["common"], cells["C1"], cells["C3"]
    c3 = next(r for r in v["responses"] if r["id"] == "C3")
    link, = result["arrival"]
    proof = c3["proofs"][link]
    assert context["units"] == ["a9", "a10", "a11", "a12"]
    assert prior["plan"]["target"] == "G/inside" and prior["plan"]["inclusive"]
    assert proof == dict(kind="arrival", target="G/inside", units=context["units"],
                         task_root="FG-01/A/1", at_ms=1582000, locator="E08/arrival")
    first = max(prior["plan"]["formed_ms"], prior["free"]["release_ms"],
                prior["msg"][0]["delivered_ms"], prior["cost"]["route_known_ms"],
                prior["cost"]["route_ready_ms"])
    assert first == 1512000
    deadline = prior["plan"]["arrive_by_ms"]
    latest = deadline - prior["route"][1]
    assert deadline == 1560000 and result["gate"] == 1570000 and latest-first == 6000

    # 原投影只在任务、视角、内容、用途及签发均已另核后可用。
    def answer(q, rights, removed=(), active=True):
        if active is not True or q != context | {"target": "G/inside"}:
            return {}
        if "observed-result" not in rights or "arrival" in removed:
            return {}
        t = proof["at_ms"]
        out = dict(arrival=t)
        if "observed-prefix" in rights and "plan" not in removed:
            out["arrival_delta"] = t - deadline
        if "observed-global" in rights and "gate" not in removed:
            out["breach_delta"] = t - result["gate"]
        return out

    q = context | {"target": proof["target"]}
    rights = {"observed-prefix", "observed-global", "observed-result"}
    full = answer(q, rights)
    assert full == dict(arrival=1582000, arrival_delta=22000, breach_delta=12000)
    assert answer(q, rights, active=False) == {}
    assert answer(q, {"observed-result"}) == dict(arrival=1582000)
    assert answer(q, rights-{"observed-result"}) == {}
    assert answer(q, rights-{"observed-global"}) == dict(arrival=1582000, arrival_delta=22000)
    assert answer(q, rights-{"observed-prefix"}) == dict(arrival=1582000, breach_delta=12000)
    for patch in (dict(target="F"), dict(target="W"), dict(side="B"), dict(fact="F2"),
                  dict(task_root="FG-01/B/1"), dict(units=q["units"][:3]),
                  dict(branch="simulation"), dict(purpose="authoring")):
        assert answer(q | patch, rights) == {}
    # 以 09C 原向量的逐项预期作外部对照，另核有无错漏及两个时差的值。
    for case in v["variants"]:
        got = answer(q, rights, case["withdraw"])
        expected = {k: val for k, val in full.items() if k in case["keep"]}
        if case["id"] in ("D1", "D2", "D4", "D6"):
            assert got == expected and not (set(got) & set(case["invalidate"]))
        else:
            assert got == full
    return full


def run():
    a = series()
    x = Inbox("W/A", {})
    for m in a[1:3]:
        x.receive(m)
    assert x.receive(a[3], fail=True) == "未提交"
    assert x.water == 2 and x.ban == 2 and x.replies == {1, 2}
    assert x.receive(a[3]) == "停用"
    assert x.receive(a[4]._replace(event="E2")) == "隔离"
    assert x.receive(a[4]) == "隔离" and x.water == 3
    x.approve("correct", "裁定", 4, a[4])
    assert x.receive(a[4]) == "已收"
    assert x.receive(a[5]) == "已收"
    x.approve("initial", "讲解", 5)
    assert x.receive(a[2]._replace(body="late")) == "隔离"
    assert not x.readable()
    x.approve("earlier", "裁定", 2, a[2])
    assert x.safe == 3 and x.flags == {4}
    assert not x.commit("correct", "裁定", 4, a[4])
    x.approve("later", "裁定", 4, a[4])
    assert not x.readable()
    x.approve("rechecked", "讲解", 5)
    assert x.readable()
    # 已验同号停用先封，虽回隔离，后续维持原链也不复活第 3 代。
    assert x.receive(a[4]._replace(stop_epoch=3)) == "隔离"
    x.approve("keep", "裁定", 4, a[4])
    assert x.ban == 3 and not x.readable() and not x.issue("try", "讲解", 5)
    return dict(**history(), orders=orders(), tx=transaction(), replay=replay(), cross=cross(),
                arrival=arrival())


if __name__ == "__main__":
    print("11D1 收件与回退 · 离线教学")
    print(json.dumps(run(), ensure_ascii=False))
