"""009 r1 · T039～042、051。独立取课堂原值，以成员、槽和账轨为单位核 A → B。

只读正式包。本脚本中的枚举、撤件和重发均是有限题，不能用作服务读口。
"""
import csv
import json
import re
from copy import deepcopy
from fractions import Fraction
from itertools import product
from pathlib import Path
from runpy import run_path


K = Path(__file__).resolve().parent
ROOT = K.parents[2]
W = ROOT / "outputs/design-pilot/kpx-01/12/0002/out"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def equal(actual, expected, case):
    # 这里比较 JSON 业务值。不能放过 true 被 1 冒用、整数改成浮点等错误。
    def exact(x):
        return json.dumps(x, sort_keys=True, allow_nan=False)
    assert exact(actual) == exact(expected), (case, actual, expected)


def fields():
    original = []
    for line in (ROOT / "docs/architecture/entities/02-game.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            code, kind = line.split()[1], line.split()[-1]
        if line.startswith("| `"):
            name, role, number, back, meaning = map(str.strip, line.strip("|").split("|"))
            if role.startswith("→"):
                role = "Ref(" + re.search(r"\[([A-Z0-9]+) ", role)[1] + ")"
            original.append([code, kind, name.strip("`"), role, number, back, meaning])
    assert len({(x[1], x[2]) for x in original}) == len(original) == 66
    assert len({x[1] for x in original}) == 10
    for path in [W / "fields.csv", K / "12A-fields.csv"]:
        with path.open(encoding="utf-8", newline="") as stream:
            head, *rows = csv.reader(stream)
        assert head[:7] == ["类型号", "kind", "字段", "逻辑类型", "数量", "反向", "校验及语义"]
        assert all(len(row) == len(head) and all(s.strip() for s in row) for row in rows)
        equal(sorted(x[:7] for x in rows), sorted(original), path.name)
    print("实体卡 → 两份清单，10 类型 66 字段逐行 7 列一致")


def scope():
    """先核 F47～51、K1，再核含共同供给的分工。与其他组重叠，不能相加成阶段分母。"""
    def rows(path):
        with path.open(encoding="utf-8", newline="") as stream:
            return {r["点编号"]: r for r in csv.DictReader(stream)}
    tree = rows(ROOT / "docs/capabilities/entity-map.csv")
    old = rows(W / "scope.csv")
    own = {k for k in tree if k.startswith(("F47.", "F48.", "F49.", "F50.", "F51.", "K1."))}
    for key in own:
        assert tree[key]["首次需要或历史阶段"] == "P3" and old[key]["责任"] == "12主责"
        for col in ("树", "点编号", "末项", "主对象ID", "对端编号", "本端定位"):
            assert tree[key][col] == old[key][col], (key, col)
    readout = {(f,t) for f in own if f.startswith("F") for t in tree[f]["对端编号"].split()}
    inbound = {(f,t) for t in own if t.startswith("K") for f in tree[t]["对端编号"].split()}
    for f,t in readout | inbound:
        assert t in tree[f]["对端编号"].split() and f in tree[t]["对端编号"].split(), (f,t)
    assert len(own) == 17 and len({tree[k]["主对象ID"] for k in own}) == 10
    assert (len(readout), len(inbound), len(readout & inbound), len(readout | inbound)) == (23,20,17,26)
    print("F47～51、K1 合计 17 项，双向 23、20，交 17、并 26")
    assigned = {
        "A": """F47.01 F48.02 F49.01 F50.01 F50.02 F51.01 F51.02 F55.01 F56.01 F57.01
                F58.01 F58.04 F63.02 F64.03 I2.01 K1.01 K1.03 K1.04 K1.05 K1.06 K3.04 L3.03""",
        "B": """F47.02 F48.01 F48.02 F49.01 F49.02 F49.03 F50.02 F54.01 F54.02 F54.03
                F56.01 F56.02 F57.02 F57.03 F58.02 F58.03 F59.01 F59.02 F85.01 F62.01
                F64.01 F65.02 K1.02 K1.05 K1.06 K3.04 K3.05 L1.02 L3.02 K7.01 K7.02"""
    }
    trace = rows(K / "trace.csv")
    trees = {name: (ROOT / "docs/capabilities" / file).read_text(encoding="utf-8").splitlines()
             for name, file in (("功能", "product-tree.md"), ("技术", "capability-tree.md"))}
    group = set()
    for letter, design, review in [("A","T039","T040"), ("B","T041","T042")]:
        keys = set(assigned[letter].split())
        assert keys == {k for k,r in trace.items() if f"12{letter}.md" in r["设计"].split()}
        for k in keys:
            row = trace[k]
            assert design in row["修订任务"].split() and review in row["自查任务"].split()
            assert f"12{letter}.py" in row["复算入口"].split()
            assert all(row[name] == value for name,value in old[k].items())
            assert all(row[name] == tree[k][name] for name in ("树","末项","主对象ID","对端编号","本端定位"))
        group.update(keys)
    assert len(group) == 46 and len({tree[k]["主对象ID"] for k in group}) == 24 and own <= group
    # 原表的验收检查往往只写了半句。如 F50.01，凭同名消歧尚不能确定尺寸和资源。
    for k in group | {"F52.01", "F52.02"}:
        r = trace[k]
        original = trees[r["树"]][int(r["原树正文行"]) - 1]
        assert k in original and r["末项"] in original and r["补充理由与验法"].strip()
        equal(original.split("　", 1)[1].split(" · ", 1)[0], r["原树逐项要求"], k)
    fs = {(f,t) for f in group if tree[f]["树"] == "功能" for t in tree[f]["对端编号"].split()}
    ts = {(f,t) for t in group if tree[t]["树"] == "技术" for f in tree[t]["对端编号"].split()}
    assert (len(fs),len(ts),len(fs & ts),len(fs | ts)) == (66,32,26,72)
    with (K / "edges.csv").open(encoding="utf-8", newline="") as stream:
        edges = [r for r in csv.DictReader(stream) if group & {r["功能"], r["技术"]}]
    assert len(edges) == len(fs | ts) and {(r["功能"],r["技术"]) for r in edges} == fs | ts
    for row in edges:
        for side, other in [("功能", "技术"), ("技术", "功能")]:
            item = tree[row[side]]
            assert row[side+"对象"] == item["主对象ID"] and row[side+"名"] == item["末项"]
            assert row[other] in item["对端编号"].split() and row[side+"侧验法"].strip()
            if row[side] in group:
                equal(row[side+"侧验法"], trace[row[side]]["补充理由与验法"], row[side])
    print("含共同供给 A 22、B 31、重叠 7，合 46 项，24 个主对象，72 对双向反查")


def ref(kind, key):
    return {"kind": kind, "id": key, "revision": 1}


def refused(fn, *args, **kwargs):
    try:
        fn(*args, **kwargs)
    except ValueError:
        return
    raise AssertionError(("误收", fn.__name__))


def assembly(a, b):
    """只在 synthetic/assembly 下读登记的单项科技，不借用转运题的前置身份。"""
    cards = read(K / "12A-cards.json")
    contract = a["dictionary"]()
    first = a["assemble"](cards, contract)
    event = a["assemble"](cards, contract, mode="event")
    second = a["assemble"](cards, contract, parent=first)
    assert first["refs"]["N04"] == event["refs"]["N04"]
    assert second["refs"]["N04"]["revision"] == 2
    expected_changes = {"N04", "N05", "12", "10", "08"}
    assert {n for n, r in first["refs"].items() if second["refs"][n] != r} == expected_changes
    assert event["stamp"] == a["assemble"](cards, contract, mode="event")["stamp"]
    for current in (first, event, second):
        refs, records = current["refs"], current["definitions"]
        step = records["N04"]["effect"]
        equal(a["effect_key"](step), ("mark","personal","mark"), "装包")
        equal(b["unlock_key"](step), ("mark","personal","mark"), "求值")
        assert records["10"]["technologies"] == records["12"]["researches"] == [refs["N05"]]
        assert records["08"]["rules"] == records["N05"]["effects"] == [refs["N04"]]
        assert [refs["N04"], "/applies/2", refs["N05"]] in current["bindings"]
        tech = records["N05"]
        assert tech["unlock"] == ["eq", "actor.age", "early"] and tech["requires"] == []
        # 独立题设：已核 early，槽已受理，40 食在开工时实扣，进度来自本例。
        cost, = tech["cost"]
        assert cost == dict(code="food", amount=40, unit="food", at="start", refund=False)
        assert current["sources"]["N05", "duration"] == ["/local/N05/duration"]
        assert tech["duration"] == cards["local"]["N05"]["duration"] == 12000
        assert b["completion"](tech["duration"], 4000, 7000, [(500, 0), (5000, 2)]) == 11500
        assert b["completion"](tech["duration"], 4000, 7000, [(500, None), (5000, 2)]) is None
    for path, replacement in [(("material", "map"), "changed"), (("namespace",), "other"),
                              (("material", "archive"), "changed"), (("cfg", "wood"), 0)]:
        changed = deepcopy(cards)
        target = changed
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = replacement
        allocated = a["assemble"](changed, contract)
        delta = {n for n,r in allocated["refs"].items() if r != first["refs"][n]}
        assert delta == {"map":{"09"},"wood":{"08"}}.get(path[-1], set(first["refs"])), path
        try:
            a["assemble"](changed, contract, parent=first)
        except ValueError:
            continue
        raise AssertionError(("identity drift", path))
    explicit = deepcopy(cards)
    explicit["cfg"]["wood"] = 100
    equal(a["assemble"](explicit, contract)["refs"], first["refs"], "明填同默认量")
    for mode in ("standard", "event"):
        team = a["assemble"](a["team_cards"](), contract, mode=mode)
        assert team["refs"]["N04"] != first["refs"]["N04"]
        step = team["definitions"]["N04"]["effect"]
        assert a["effect_key"](step) == b["unlock_key"](step) == ("mark","team","mark")
    step = cards["local"]["N04"]["effect"]
    tests = [{k:v for k,v in step.items() if k != drop} for drop in step]
    tests += [dict(step,channel=v) for v in ("",None,"unknown",False)]
    tests += [dict(step,arg=1), dict(step,order=[]), dict(step,trigger="start")]
    for changed in tests:
        refused(a["effect_key"], changed)
        refused(b["unlock_key"], changed)
        sample = deepcopy(cards)
        sample["local"]["N04"]["effect"] = changed
        for mode in ("standard","event"):
            refused(a["assemble"], sample, contract, mode=mode)
        refused(a["assemble"], sample, contract, parent=first)
    print(f"跨版装包，两种通道按组分开，{len(tests)} 组坏效果逐一拒收，4 组错域首建换身份且拒续修")


def quantity(value, unit):
    return {"value": value, "unit": unit, "step": 1}


def dictionary(a, ports):
    find = a["search"]
    old, new, tech = ref("UnitType", "u1"), ref("UnitType", "u2"), ref("Technology", "t1")
    equal(find("G1", "斥候"), [old], "原名")
    equal(find("G2", "斥候", historical=False), [tech], "不用旧称")
    equal(find("G2", "先遣"), [new], "新称")
    equal(find("G2", "斥候", revoked=[("UnitType", "u2", 1)]), [tech], "隐藏一义")
    equal(find("G2", "斥候"), [tech, new], "独立新授权读取")
    for key, result in (("s1", [tech, new]), ("s2", [tech])):
        q = ports[key]["request"]
        build = q["scopes"][0]["build"]["id"]
        equal(find(build, q["query"]["term"], q["query"]["type"]), result, key)
    # 独立给左右列。空侧无 Ref。无配对、覆盖不足分别保留。
    add = ([], [ref("UnitType", "new")], "added")
    drop = ([ref("UnitType", "old")], [], "removed")
    rename = ([old], [new], "renamed")
    groups = [[add], [drop], [(drop[0], [], "coverage_unknown")],
              [([], add[1], "unpaired")], [rename], [], [add, drop, rename]]
    for number, group in enumerate(groups, 1):
        item = ports[f"d{number}"]
        focus = item["request"]["query"]["focus"]
        status = {3: "unverified", 4: "unverified", 6: "unavailable"}.get(number, "ok")
        for reverse in (False, True):
            got, data = a["catalog"](item["given"], deepcopy(focus), reverse=reverse)
            assert got == status
            if status == "unavailable":
                assert data is None
                continue
            if status == "unverified":
                assert data["gap"]
            expected = []
            for left, right, label in group:
                if reverse:
                    left, right = right, left
                    label = {"added": "removed", "removed": "added"}.get(label, label)
                expected.append({"left": left, "right": right, "change": label})
            equal(sorted(data["facts"]["changes"], key=lambda x: x["change"]),
                  sorted(expected, key=lambda x: x["change"]), (number, reverse))
    print("查同名 7 次，双向目录 14 次，按实际成员核增删、更名、缺口和拒读")


def transfers(a):
    """补一条无关更名作对照。页面只切已经完整归类的组，不能在页内重新推断。"""
    table = read(K / "12A-origin.json")
    original = table["units"]
    pair = a["parallel_terms"]
    ok = ("ok", {"facts":{"left":quantity(30,"hp"),"right":quantity(35,"hp"),"names":["斥候","先遣"]},
                 "derived":{"mapping":"renamed","delta":quantity(5,"hp")},
                 "limitations":["no_intermediate_attribution"]})
    equal(pair(), ok, "改名加五")
    for k in ("titleProof", "domains", "edges"):
        sample = deepcopy(original)
        sample[k].clear()
        status, result = pair(sample)
        assert status == "unverified" and result["gap"] == "mapping" and "derived" not in result
    for k in ("u1","u2"):
        for field in ("build","age","hp","mode","upgrade"):
            sample = deepcopy(original)
            del sample["stats"][k][field]
            status, result = pair(sample)
            assert status == "unverified" and result["gap"] == "profile" and "derived" not in result
    # 变更原始证明后重新生成检索结果，确认检索和目录没有采用两套更名条件。
    store = a["search"].__globals__
    factory = store["origin"]
    try:
        for issue in ("edges","titleProof","domains","duplicate","conflicting","missing"):
            broken = deepcopy(table)
            u = broken["units"]
            if issue == "duplicate":
                u["edges"] *= 2
            elif issue == "conflicting":
                u["titleProof"].append(["u1","u2","斥候","另一个名字"])
            elif issue == "missing":
                u["released"][1].remove("u2")
            else:
                u[issue].clear()
            store["origin"] = lambda: deepcopy(broken)
            assert a["diff"](u)[0] in ("unverified","conflict")
            equal(a["search"]("G2","斥候"),[ref("Technology","t1")],issue)
    finally:
        store["origin"] = factory
    diff = a["diff"]
    n = 0
    for subject, changes, deltas in (("split", ["split","merged"], [2,0]), ("merge", ["merged","split"], [1,2])):
        src = deepcopy(table[subject])
        focus = [{"side":i, "member":ref("UnitType",key)} for i in (0,1) for key in src["released"][i]]
        watched = {r["member"]["id"] for r in focus}
        edges = deepcopy(src["edges"])
        for i in (0,1):
            for prop in ("released","expected"):
                src[prop][i].append(f"u{i+1}")
        for key in ("domains","titles"):
            src[key].update(original[key])
        src["edges"] += original["edges"]
        src["titleProof"] = original["titleProof"]
        for kept in product((True,False), repeat=2):
            trial = deepcopy(src)
            trial["edges"] = [edge for edge, keep in zip(edges,kept) if keep] + original["edges"]
            for i, edge in enumerate(edges):
                equal(a["local_delta"](trial,*edge), deltas[i] if kept[i] else None, (subject, kept, i))
            for reverse in (False,True):
                wanted = "ok" if all(kept) else "unverified"
                expected = changes[int(reverse)] if all(kept) else "unpaired"
                for target in [None, *focus]:
                    status, data = diff(deepcopy(trial), target, reverse=reverse)
                    equal(status, wanted, (subject, kept, reverse, target))
                    pages = data["facts"]["changes"]
                    assert len(pages) == (1 if target else 4 - sum(kept))
                    seen = []
                    for row in pages:
                        keys = {r["id"] for r in row["left"] + row["right"]}
                        if keys & watched:
                            equal(row["change"], expected, (subject,kept,reverse,target))
                            if all(kept):
                                assert keys == watched
                            seen.extend(keys)
                        else:
                            assert target is None and keys == {"u1","u2"} and row["change"] == "renamed"
                    if target is None:
                        equal(sorted(seen), sorted(watched), "每一成员恰好出现一次")
                    else:
                        assert target["member"]["id"] in seen
                    n += 1
                cursor = None
                complete = diff(trial,reverse=reverse)[1]["facts"]["changes"]
                for page,expected_row in enumerate(complete):
                    status,body,cursor = a["lineage_page"](trial,reverse=reverse,size=1,cursor=cursor)
                    assert status == wanted and bool(cursor) == (page+1 < len(complete))
                    equal(body["facts"]["changes"],[expected_row],(subject,kept,reverse,page))
                    if cursor and not all(kept):
                        assert a["lineage_page"](src,reverse=reverse,size=1,cursor=cursor)[0] == "refresh_scope"
                status, data = diff(deepcopy(trial), {"side":1,"member":ref("UnitType","u2")}, reverse=reverse)
                assert status == "ok" and data["facts"]["changes"][0]["change"] == "renamed"
        for member in sorted(watched):
            trial = deepcopy(src)
            del trial["domains"][member]
            for target, reverse in product(focus, (False,True)):
                status, data = diff(deepcopy(trial), target, reverse=reverse)
                assert status == "unverified" and data["facts"]["changes"][0]["change"] == "unpaired"
                n += 1
        equal(diff(deepcopy(src), focus[0])[0], "ok", "恢复原组")
    equal(pair(), ok, "反例未改动原始端点")
    print(f"拆分与合并的缺边、缺用途、全查和焦点 {n} 次，按组分页，另核未受影响的改名与两端差值")


def branches(a):
    """先给每个成员单独列结论，再用同一份修改后的原件反查全册。"""
    original = read(K / "12A-origin.json")
    diff, pair, pages = a["diff"],a["parallel_terms"],a["lineage_page"]
    conflicts = ["conflict","conflict"]
    unknown = ["unverified","unverified"]
    ok = ["ok","ok"]
    expected = pair()
    rows = [
        ("edges",["old","new","all"],conflicts + ok),
        ("titleProof",["old","new","原","今"],conflicts + ok),
        ("titleProof",["u1","u2","斥候","先遣"],ok + conflicts),
        ("edges",["u1","u2","all"],ok + conflicts),
        ("edges",["old","u2","all"],["conflict","ok"] + conflicts),
        ("edges",["u1","new","all"],["ok","conflict"] + conflicts),
        ("edges",[None,"new","all"],unknown + unknown),
        ("edges",["old",None,"all"],unknown + unknown),
        ("edges",["absent","new","all"],["ok","unverified"] + ok),
        ("edges",["old","new"],unknown + ok)
    ]
    n = 0
    for field,edge,statuses in rows:
        table = deepcopy(original)
        current = table["units"]
        current[field].append(edge)
        for reverse in (False,True):
            overall,data = diff(current,reverse=reverse)
            assert overall == ("conflict" if "conflict" in statuses else "unverified")
            groups = data["facts"]["changes"]
            codes = [r["id"] for row in groups for r in row["left"]+row["right"]]
            equal(sorted(codes),["new","old","u1","u2"],"全册无漏项")
            cursor = None
            for page,row in enumerate(groups):
                status,body,cursor = pages(current,reverse=reverse,cursor=cursor)
                assert status==overall and bool(cursor)==(page+1<len(groups))
                equal(body["facts"]["changes"],[row],"只翻原组")
                if cursor:
                    assert pages(current,reverse=reverse,cursor=cursor,authorized=False)==("unavailable",None,None)
                    assert pages(original["units"],reverse=reverse,cursor=cursor)[0]=="refresh_scope"
            ids = ("old","new","u1","u2")
            for idx,member in enumerate(ids):
                focus = {"side":idx%2,"member":ref("UnitType",member)}
                status,leaf = diff(current,focus,reverse=reverse)
                equal(status,statuses[idx],(field,edge,reverse,member))
                row, = [r for r in groups if member in {e["id"] for e in r["left"]+r["right"]}]
                equal(leaf["facts"]["changes"],[row],"焦点与全册同一条")
                if status=="ok":
                    label = (("removed","added")[idx ^ int(reverse)] if idx<2 else "renamed")
                    equal(row["change"],label,"无关支路")
                else:
                    assert row["change"]=="unpaired"
                assert diff(current,focus,reverse=reverse,authorized=False)==("unavailable",None)
                n += 1
        assert pair(current,authorized=False)==("unavailable",None)
        status,data = pair(current)
        equal(status,statuses[2],"数差与焦点")
        if status=="ok":
            equal((status,data),expected,"原差 +5")
        else:
            assert "derived" not in data
        store = a["search"].__globals__
        read_raw = store["origin"]
        try:
            store["origin"] = lambda:deepcopy(table)
            choices = [ref("Technology","t1")] + ([ref("UnitType","u2")] if status=="ok" else [])
            equal(a["search"]("G2","斥候"),choices,"获证旧称")
            equal(a["search"]("G2","先遣"),[ref("UnitType","u2")],"独立本名")
        finally:
            store["origin"] = read_raw
    combined = deepcopy(original["units"])
    combined["edges"] = [["old","new","all"]]
    assert diff(combined)[0]=="conflict"
    assert pair(combined)[0]=="unverified"
    equal(pair(),expected,"补齐两组原件")
    for case,values in (("split",[2,0]),("merge",[1,2])):
        sample = original[case]
        for index,edge in enumerate(sample["edges"]):
            assert a["local_delta"](sample,*edge,authorized=False) is None
            changed = deepcopy(sample)
            changed["edges"].append([None,None,edge[2]])
            assert a["local_delta"](changed,*edge) is None
            equal(a["local_delta"](changed,*sample["edges"][1-index]),values[1-index],"另一用途")
            changed["edges"][-1][2]=None
            assert all(a["local_delta"](changed,*e) is None for e in sample["edges"])
    print(f"交叉冲突、已知与未知影响范围，点查 {n} 次，逐一对比全册、分页、检索、失权及恢复")


def name_matrix(a):
    """故意让三份名称各自为甲、乙或未取得。取并集验相斥，另判能否给差值。"""
    table = read(K/"12A-origin.json")["units"]
    baseline = ["斥候","先遣"]
    ids = ("u1","u2")
    counts = {"ok":0,"unverified":0,"conflict":0}
    for side,title,doc,attr,link,hp in product((0,1),(0,1,None),(0,1,None),
                                               (0,1,None,"late"),("all","no_domain","no_edge"),(True,False)):
        key = (side,title,doc,attr,link,hp)
        sample = deepcopy(table)
        uid = ids[side]
        names = [baseline[side],("左改","右改")[side]]
        if title is None:
            del sample["titles"][uid]
        else:
            sample["titles"][uid] = names[title]
        if doc is None:
            sample["titleProof"].clear()
        else:
            sample["titleProof"][0][2+side] = names[doc]
        record = sample["stats"][uid]
        if attr is None:
            del record["name"]
        elif attr=="late":
            record.update(age="late",name="异代不合并")
        else:
            record["name"] = names[attr]
        if not hp:
            del record["hp"]
        if link=="no_domain":
            del sample["domains"][uid]
        elif link=="no_edge":
            sample["edges"].clear()
        # 名称证据和目录关系分开判。有冲突，即使另一处有缺项也不能只提示补件。
        actual_names = {v for v in (title,doc,attr) if v in (0,1)}
        verified = title is not None and doc is not None and link=="all"
        overall = "conflict" if len(actual_names)>1 else "ok" if verified else "unverified"
        for reverse in (False,True):
            status,body = a["diff"](deepcopy(sample),reverse=reverse)
            equal(status,overall,(key,reverse))
            entries = body["facts"]["changes"]
            for member in ("old","new",uid):
                source = ("old","new").index(member) if member in ("old","new") else side
                focus = {"side":source,"member":ref("UnitType",member)}
                state,out = a["diff"](deepcopy(sample),focus,reverse=reverse)
                expected = overall if member==uid else "ok"
                equal(state,expected,(key,member,reverse))
                row, = [x for x in entries if member in {v["id"] for v in x["left"]+x["right"]}]
                equal(out["facts"]["changes"],[row],key)
                change = (("removed","added")[source ^ int(reverse)] if member!=uid
                          else "renamed" if overall=="ok" else "unpaired")
                equal(row["change"],change,key)
        state,data = a["parallel_terms"](deepcopy(sample))
        profile = hp and attr!="late"
        expected = overall if overall!="ok" or profile else "unverified"
        equal(state,expected,("属性",key))
        counts[state] += 1
        for n,name in enumerate(("left","right")):
            value = quantity((30,35)[n],"hp") if n!=side or profile else None
            equal(data["facts"].get(name),value,(key,name))
        result = {"mapping":"renamed","delta":quantity(5,"hp")} if expected=="ok" else None
        equal(data.get("derived"),result,key)
    print("名称三种证据两侧交叉，另变用途、对应边、属性适用期和生命，核全查、两向焦点与端值",counts)


def name_cases(a,f,ports):
    """以首版原值、已批准适用口径和每次单独给定的改变构造预期。"""
    full,empty,conflict = "ok","unverified","conflict"
    # 整册、对应与生命差、G2 查“斥候”是否应命中 u2。
    tests = [
        ("",full,full,True),("name_restored",full,full,True),
        ("name_left",conflict,conflict,False),("name_right",conflict,conflict,False),
        ("name_repeat",conflict,conflict,False),("name_disagree",conflict,conflict,False),
        ("name_title",conflict,conflict,False),("name_title_right",conflict,conflict,False),
        ("name_stat",conflict,conflict,False),("name_stat_right",conflict,conflict,False),
        ("name_missing",empty,empty,False),("name_unscoped",empty,empty,False),
        ("name_mixed",conflict,conflict,False),("name_no_stat",full,empty,True),
        ("name_continued",full,full,True),("name_homonym",empty,empty,True),
        ("name_word",full,full,False),("name_index",full,full,False),("name_alias",full,full,False),
        ("name_mapping_denied",empty,empty,False),("name_no_name",full,full,True)]
    unit = ref("UnitType","u2")
    tech = ref("Technology","t1")
    subjects = (("old",0),("new",1),("u1",0),("u2",1))
    def focus(uid,side):
        return dict(member=ref("UnitType",uid),side=side)
    def query(key):
        return deepcopy(ports[key]["request"])
    def audit_request(q,g):
        out,ticket = f["invoke"](q,g)
        if "data" not in out:
            assert set(out)=={"request","schema","status"} and ticket is None
            return out,None
        log = f["read66"](q,out,g,receipt=ticket)
        equal((log["request"],log["environment"],log["proof"]),(q,g,out["proof"]),g)
        assert log["name_scan"]["events"],(q,g)
        return out,log["name_scan"]
    pages = targets = continued = 0
    for env,book_status,delta_status,hit in tests:
        raw = a["name_fixture"](env)
        u = raw["units"]
        changed = "continued" if env=="name_continued" else "renamed"
        for reverse in (False,True):
            state,data = a["diff"](u,reverse=reverse)
            equal(state,book_status,(env,"全查"))
            rows = data["facts"]["changes"]
            for uid,side in subjects:
                # 未定位的左 ID 也可能是 old，不允许把它当作与 old 无关。
                local = book_status if uid.startswith("u") or uid=="old" and env=="name_unscoped" else full
                q = query("d7")
                q["query"]["focus"] = focus(uid,side)
                status,body = a["diff"](u,q["query"]["focus"],reverse=reverse)
                equal(status,local,(env,uid,reverse))
                row, = [item for item in rows if uid in {r["id"] for r in item["left"]+item["right"]}]
                expected = "unpaired" if local!=full else (changed if uid.startswith("u")
                          else ("removed","added")[side ^ int(reverse)])
                equal(row["change"],expected,(env,uid))
                equal(body["facts"]["changes"],[row],(env,uid))
                if not reverse:
                    out,log = audit_request(q,env)
                    equal((out["status"],out["data"]),(status,body),(env,uid))
                    if local!=full:
                        assert not any(p["ref"]["id"].startswith("pair-") for p in out["proof"])
                targets += 1
            for size in (1,2,3):
                cursor = None
                found = []
                while True:
                    code,result,cursor = a["lineage_page"](u,size=size,cursor=cursor,reverse=reverse)
                    equal(code,state,(env,size))
                    found += result["facts"]["changes"]
                    pages += 1
                    if cursor is None:
                        break
                    assert a["lineage_page"](u,reverse=reverse,size=size,cursor=cursor,authorized=False)==(
                        "unavailable",None,None)
                    assert a["lineage_page"](u,reverse=not reverse,size=size,cursor=cursor)[0]=="refresh_scope"
                equal(found,rows,(env,size))
                if not reverse:
                    q = dict(query("d7"),page_size=size)
                    out,log = audit_request(q,env)
                    equal((out["status"],out["data"]["facts"]["changes"]),(state,rows[:size]),(env,size))
                    assert bool(out["next"])==(len(rows)>size)
        for label in ("d5","d7"):
            q = query(label)
            out,log = audit_request(q,env)
            equal((out["status"],out["data"]),a["diff"](u,q["query"]["focus"]),(env,label))
        q = f["term_pair_request"]()
        out,log = audit_request(q,env)
        values = out["data"]["facts"]
        equal(out["status"],delta_status,(env,"生命"))
        for k,n,uid in (("left",30,"unit1"),("right",35,"unit2")):
            measured = not (k=="right" and env in ("name_no_stat","name_mixed"))
            equal(values.get(k),quantity(n,"hp") if measured else None,(env,k))
            support = [item for item in out["proof"] if "/data/facts/"+k in item["supports"]]
            equal([r["ref"]["id"] for r in support],[uid] if measured else [],(env,k))
        delta = {"mapping":changed,"delta":quantity(5,"hp")} if delta_status==full else None
        equal(out["data"].get("derived"),delta,env)
        if env=="name_mixed":
            equal(sorted(out["data"]["gap"]),["mapping","profile"],"两个阻断并存")
        if not delta:
            assert not any(x["ref"]["id"]=="titleProof" for x in out["proof"])
        else:
            assert out["data"]["limitations"]==["no_intermediate_attribution"]
        for kind in (None,"UnitType","Technology"):
            q = query("s1" if kind!="Technology" else "s2")
            q["query"]["type"] = kind
            out,log = audit_request(q,env)
            choices = ([] if kind=="UnitType" else [tech]) + ([unit] if kind!="Technology" and hit else [])
            equal(out["data"]["facts"]["candidates"],choices,(env,kind))
            assert out["status"]==("choose_identity" if len(choices)>1 else "ok")
            if not choices:
                assert not out["proof"]
        q = dict(query("s1"),ref=unit,query=dict(mode="entry",term="斥候",type="UnitType",
                                                 field="definition",examples=False))
        out,log = audit_request(q,env)
        equal(out["status"],"ok" if hit else "unavailable",env)
        if hit:
            official = "斥候" if env in ("name_homonym","name_continued") else "先遣"
            equal(out["data"]["facts"]["name"],official,env)
        for term,back in product(("斥候","先遣"), repeat=2):
            q = f["name_entry"](term)
            q["return_to"]["query"] = back
            out,log = audit_request(q,env)
            # 词条和返回位置各自必须仍能以该词找到本侧成员。
            available = {"斥候":hit,"先遣":env not in ("name_homonym","name_continued","name_word","name_index")}
            if not (available[term] and available[back]):
                assert out["status"]=="unavailable" and log is None
            else:
                assert out["status"]=="ok" and out["return_key"]
                equal([item["consumer"] for item in log["uses"]],["entry","return_to","definition"],q)
                assert all(x["start"]<x["end"] for x in log["uses"])
                assert log["uses"][0]["start"]==0 and log["uses"][-1]["end"]==len(log["events"])
                assert all(x["end"]==y["start"] for x,y in zip(log["uses"],log["uses"][1:]))
        for key,field in (("d7","changes"),("s1","candidates")):
            q = dict(query(key),page_size=1)
            all_rows = (a["diff"](u)[1]["facts"]["changes"] if key=="d7"
                        else [tech]+([unit] if hit else []))
            for i,row in enumerate(all_rows):
                out,log = audit_request(q,env)
                more = i+1<len(all_rows)
                equal(out["data"]["facts"][field],[row],(key,i))
                equal(log["page"],dict(start=i,end=i+1,total=len(all_rows),more=more,last=row),(env,i))
                assert bool(out["next"])==more
                continued += 1
                q = dict(q,cursor=out["next"])
                if more and not env:
                    for changed_env in ("name_left","name_unscoped","name_continued"):
                        received(f,q,changed_env,("refresh_scope",None))
                    received(f,q,f["REVOKE"],("unavailable",None))
    for q in (query("s1"),query("d7"),f["name_entry"](),f["term_pair_request"]()):
        received(f,q,"name_misspelled",("unavailable",None))
    print(f"F 词条与返回词分开取 {len(tests)*4} 次，检索与目录续读共 {continued} 页，换据刷新、失权停读")
    print(f"完整与缺证、相斥、延续及恢复共 {len(tests)} 份，正反焦点 {targets} 次，"
          f"逐页 {pages} 次，经 F 核目录、端值、检索、点读与依据")


def retained_names(a,f,ports):
    """同一公答可能是不同的一条矛盾或不同空查。每份回执须回到当时的材料。"""
    qpair = f["term_pair_request"]()
    qfocus = ports["d5"]["request"]
    search = deepcopy(ports["s1"]["request"])
    search["query"]["type"] = "UnitType"
    variants = [(qpair,"name_left","name_right"),(qpair,"name_repeat","name_disagree"),
                (qfocus,"name_left","name_right"),(search,"name_missing","name_repeat"),
                (search,"name_left","name_right"),(search,"name_missing","name_unscoped")]
    saved = []
    for q,g,h in variants:
        x,ticket = f["invoke"](q,g)
        y,other = f["invoke"](q,h)
        equal(x,y,(q["request"],g,h))
        assert ticket is not None and other is not None and ticket is not other
        m = f["read66"](q,x,g,receipt=ticket)["name_scan"]
        n = f["read66"](q,y,h,receipt=other)["name_scan"]
        assert m["events"]!=n["events"] and all(e["reads"] for e in m["events"]+n["events"])
        assert "name_scan" not in x
        for env,t,wrong,record in ((g,ticket,other,m),(h,other,ticket,n)):
            refused(f["read66"],q,x,env,receipt=wrong)
            saved.append((q,x,env,t,deepcopy(record)))
            record["events"].clear()
        received(f,q,f["REVOKE"],("unavailable",None))
        restored,token = f["invoke"](q,"name_restored")
        assert restored["status"]=="ok" and token is not None
        refused(f["read66"],q,x,g,receipt=token)
    # 关掉计算和取件。回执只用于内部审计，不能重放为另一份查询。
    module = f["invoke"].__globals__
    answer = module["_answer"]
    def disabled(*args,**kwargs):
        raise AssertionError("复查不得重做名称求值")
    try:
        module["_answer"] = disabled
        for q,x,g,t,record in reversed(saved):
            equal(f["read66"](q,x,g,receipt=t)["name_scan"],record,(q["request"],g))
    finally:
        module["_answer"] = answer
    # 已批准更正、仍待核、再停用三者只取当前依据。撤去旧称许可不抹独立正式词。
    raw = a["name_fixture"]("name_continued")
    hit = [ref("UnitType","u2")]
    for option in (False,True):
        equal(a["search"]("G2","斥候","UnitType",raw=raw,historical=option,
                          revoked=[("Relation","rename",1)]),hit,"直接命中同名词")
    for q in (qpair,qfocus,search):
        o,t = f["invoke"](q)
        assert o["status"]=="ok"
        if q["ref"]:
            received(f,dict(q,ref=dict(q["ref"],revision=2)),"",("unavailable",None))
        received(f,q,f["RESTORE"],("refresh_scope",None))
        fresh = dict(q,reader="session-C",epoch=12)
        restored = received(f,fresh,f["RESTORE"],("ok",o["data"]))
        assert restored["name_scan"]["events"]
        refused(f["read66"],fresh,o,f["RESTORE"],receipt=t)
    print(f"名称同答异因 {len(variants)} 对，交叉错配、停用和重授，关掉再制答后仍保留原记录")


def name_evidence(a,f,ports):
    """按本次给定的原件回放每条读取。空表、缺行、未获准与内容相斥不能共用一张证。"""
    def original(table,pointer):
        current = table
        for v in pointer.split("/")[1:]:
            if isinstance(current,list):
                current = current[int(v)]
            elif isinstance(current,dict) and v in current:
                current = current[v]
            else:
                return False,None
        return True,current
    evidence = set()
    for env in ("name_left","name_right","name_disagree","name_repeat","name_missing","name_mixed",
                "name_mapping_denied","name_unscoped","name_restored","name_no_stat","name_no_name",
                "name_stat","name_title","name_continued","name_homonym","name_alias","name_word","name_index"):
        raw = a["name_fixture"](env)
        for q in [f["term_pair_request"](),*[ports[k]["request"] for k in ("d5","d7","s1","s2")]]:
            out,token = f["invoke"](q,env)
            log = f["read66"](q,out,env,receipt=token)
            events = log["name_scan"]["events"]
            assert events and all({"op","selector","reads","skipped","status","decision"}<=e.keys()
                                  for e in events)
            paths = set()
            for event in events:
                for path,entry in event["reads"].items():
                    paths.add(path)
                    equal((entry["file"],entry["locator"]),("12A-origin.json",path),env)
                    present,value = original(raw,path)
                    if "fields" in entry and type(value) is dict:
                        value = {k:value[k] for k in entry["fields"] if k in value}
                    equal((entry["present"],entry["value"]),(present,value),(env,q["request"],path))
            key = q["request"]
            if key=="s2" or env in ("name_mapping_denied","name_continued","name_homonym",
                                     "name_alias","name_word","name_index") and key=="s1":
                # 科技过滤与直接名称不能借用旧名证明。
                assert "/units/titleProof" not in paths,(key,env,paths)
            elif env!="name_mapping_denied":
                assert "/units/titleProof" in paths and "/units/edges" in paths,(key,env,paths)
            if env=="name_mapping_denied":
                assert not paths & {"/units/titleProof","/units/edges"}
            if key=="names":
                assert {"/units/stats/u1","/units/stats/u2"}<=paths
            if key in ("d5","d7"):
                inspected = [e for e in events if e["op"]=="diff" and
                             e["selector"]["focus"]==q["query"]["focus"]]
                assert inspected and inspected[0]["status"]==out["status"]
                for event in inspected:
                    assert not any("hp" in (row["value"] or {}) for path,row in event["reads"].items()
                                   if path.startswith("/units/stats/"))
            evidence.add((key,env))
    print(f"{len(evidence)} 组名称取用回到原表，区分有权查空、撤权未查、直接命中和相反原文")


def name_swaps(a,f,ports):
    """同题改原件，区分撤掉一条相反凭据、只余相反凭据、重新获证及名称未变。"""
    base = read(K/"12A-origin.json")
    original = base["units"]["titleProof"][0]
    sample = f["lesson"]("A")
    raw = sample["name_fixture"]
    table = deepcopy(base)
    calls = []
    def fixture(given=""):
        calls.append(given)
        return deepcopy(table)
    pair = f["term_pair_request"]()
    saved = []
    count = 0
    try:
        sample["name_fixture"] = fixture
        for side in (0,1):
            other = deepcopy(original)
            other[side+2] = ("旧卫","新卫")[side]
            for rows,status in (([original,other],"conflict"),([other,original],"conflict"),
                                ([other],"conflict"),([],"unverified"),(None,"unverified"),([original],"ok")):
                table = deepcopy(base)
                facts = table["units"]
                if rows is None:
                    del facts["titleProof"]
                else:
                    facts["titleProof"] = deepcopy(rows)
                inverse = deepcopy(facts)
                for k in ("released","expected","auditedNoPeer"):
                    inverse[k].reverse()
                inverse["edges"] = [["u2","u1","all"]]
                if rows is not None:
                    inverse["titleProof"] = [[y,x,b,a_] for x,y,a_,b in rows]
                equal(a["diff"](facts,reverse=True),a["diff"](inverse),(side,rows))
                for i,target in enumerate(("u1","u2")):
                    query = {"side":i,"member":ref("UnitType",target)}
                    flipped = dict(query,side=1-i)
                    first = a["diff"](facts,query,reverse=True)
                    equal(first,a["diff"](inverse,flipped),(side,i))
                    assert first[0]==status and a["diff"](inverse,query)==("unavailable",None)
                calls.clear()
                out,ticket = f["invoke"](pair)
                equal(out["status"],status,(side,rows))
                equal(out["data"].get("derived",{}).get("delta"),quantity(5,"hp") if status=="ok" else None,side)
                log = f["read66"](pair,out,receipt=ticket)["name_scan"]
                saved.append((out,ticket,deepcopy(log)))
                equal(calls,[""],"两侧取证使用同一原件")
                for event in log["events"]:
                    if event["op"]=="diff":
                        entry = event["reads"]["/units/titleProof"]
                        equal((entry["present"],entry["value"]),(rows is not None,rows),side)
                cursor = a["lineage_page"](facts)[2]
                if status!="ok":
                    assert a["lineage_page"](base["units"],cursor=cursor)[0]=="refresh_scope"
                count += 1
        # 目录成员撤销与仅撤关系许可是两种不同输入。
        for side in (0,1):
            table = deepcopy(base)
            table["units"]["released"][side].remove(("u1","u2")[side])
            for epoch in (6,7):
                received(f,dict(pair,epoch=epoch),"",("unavailable",None))
        calls.clear()
        for out,ticket,log in saved:
            equal(f["read66"](pair,out,receipt=ticket)["name_scan"],log,"实读资料没有被覆盖")
        assert not calls
    finally:
        sample["name_fixture"] = raw
    q = deepcopy(pair)
    q["query"]["unit"] = "food"
    out,ticket = f["invoke"](q,"name_mixed")
    equal((out["status"],sorted(out["data"]["gap"])),("conflict",["mapping","profile","unit"]),"三项失败")
    assert out["data"]["facts"]["left"]==quantity(30,"hp") and "derived" not in out["data"]
    assert f["read66"](q,out,"name_mixed",receipt=ticket)["name_scan"]["unit_mismatch"] is True
    print(f"互换原册、撤一条及补证 {count} 组，逐一核同次取件与旧证，另核撤成员和三种原因并存")


def evaluate(a, b, ports, raw):
    # 同一攻击主体，对同码异类目标分别取适用通道，按本题顺序在乘法后舍入。
    combat = raw["combat"]
    for number in range(1, 7):
        q = ports[f"h{number}"]["request"]["query"]
        ctx = q["context"]
        state, target = ctx["state"], ctx["target"]
        if target is None or state["effective_ms"] is None:
            expected = ("unverified", {"gap": "target" if target is None else "effective_ms"})
        else:
            damage = 0
            for i in range(2 if target["kind"] == "BuildingType" else 1):
                effect = combat["upgrade"][1] if i == 0 and ctx["at_ms"] >= state["effective_ms"] else 0
                damage += max(0, combat["attack"][i] + effect - combat["armor"][i])
            expected = ("ok", {"hypothesis": {"damage": quantity(max(1, 3 * damage // 2), "hp")}})
        equal(b["evaluate"](q["field"], deepcopy(ctx)), expected, number)
    # 只取申请者明确指定的科技。候选若只剩同码单位也不能送至科技求值。
    choices = a["search"]("G1", "转运")
    goal = ref("Technology", "goal")
    unit = ref("UnitType", "goal")
    equal(choices, [goal, unit], "转运")
    equal(a["search"]("G1", "转运", revoked=[("Technology", "goal", 1)]), [unit], "撤去科技")
    selected, = a["search"]("G1", "转运", "Technology")
    equal(selected, goal, "新权明确选科技")
    for number in range(1, 5):
        req = ports[f"t{number}"]["request"]
        equal(req["ref"], selected, number)
        c = req["query"]["context"]
        if not c["actor"]:
            expected = ("unverified", {"gap": "actor"})
        elif c["actor"]["id"] == "a":
            work = raw["tech"]["work_s"]
            total = 1000 * (work[0] + max(work[1:]))
            expected = ("ok", {"hypothesis": {"feasible": True, "route": "B+C",
                                               "finish": quantity(total, "ms")}})
        else:
            time_s, food, gold = raw["tech"]["D"]
            assert food == 0
            short = gold - c["state"]["gold"]
            out = ({"feasible": False, "shortage": quantity(short, "gold")} if short > 0
                   else {"feasible": True, "route": "D", "finish": quantity(time_s * 1000, "ms")})
            expected = ("ok", {"hypothesis": out})
        equal(b["evaluate"](req["query"]["field"], deepcopy(c)), expected, number)
    print("同名显式选中及撤回，h1～6、t1～4 的状态、缺口、路线与带单位的结果一致")
    return selected


def technology(b, f, ports):
    """在整张完成清单上判断矛盾，单独计算可行文明。文明未知不予反推。"""
    # 从零开始写出本题各文明所有可能的已完成集，不由求值器生成。
    valid = {"a": {"", "A", "AB", "AC", "ABC"},
             "b": {"", "A", "AB", "AC", "D", "AD", "ABD", "ACD"}}
    n = bad = 0
    for case, civ in (("t1","a"), ("t2","b"), ("t3",None)):
        for mask in product((False, True), repeat=4):
            code = "".join(k for k,v in zip("ABCD", mask) if v)
            worlds = [k for k in valid if civ in (None, k) and code in valid[k]]
            request = deepcopy(ports[case]["request"])
            context = request["query"]["context"]
            context["state"]["completed"] = [ref("Technology", k) for k in reversed(code)]
            key = (case, code)
            if not worlds:
                expected = ("conflict", {"gap":"completed"})
                if civ is None:
                    expected[1]["limitations"] = ["actor"]
                bad += 1
            elif civ is None:
                expected = ("unverified", {"gap":"actor"})
            elif civ == "b" and "D" not in code:
                expected = ("ok", {"hypothesis":{"feasible":False, "shortage":quantity(40, "gold")}})
            else:
                ms = 0 if civ == "b" else {"":42000, "A":30000, "AB":30000, "AC":20000, "ABC":0}[code]
                result = {"feasible":True, "route":"D" if civ == "b" else "B+C", "finish":quantity(ms,"ms")}
                expected = ("ok", {"hypothesis":result})
            actual = b["evaluate"]("research.route", deepcopy(context))
            equal(actual, expected, key)
            outcome = f["reply"](deepcopy(request), ports[case]["given"])
            equal((outcome["status"], outcome.get("data")), expected, key)
            for age in (None, "before", "early"):
                status, result = b["research_path"](deepcopy(context), age)
                if not worlds or (code and age == "before"):
                    assert status == "conflict" and result["gap"] == "completed", (key, age)
                else:
                    if age == "before":
                        assert status == "inapplicable" and result["blocked"] == "age"
                    elif civ is None or age is None:
                        assert status == "unverified"
                        conditional = ({"feasible":False,"affordable":False}
                                       if civ=="b" and "D" not in code else None)
                        equal(result.get("hypothesis"),conditional,(key,age))
                    else:
                        equal(result["hypothesis"], expected[1]["hypothesis"], key)
                        assert status == "ok"
                    equal(sorted(r["actor"] for r in result["paths"]), worlds, key)
                    for row in result["paths"]:
                        first = row["actor"] == "a"
                        prereq = {"A":[], "B":["A"], "C":["A"]} if first else {"D":[]}
                        equal(row["prerequisites"], prereq, key)
                        equal(sorted(row["missing"]), sorted(set(prereq) - set(code)), key)
                        assert row["required_age"] == "early"
                        assert row["excluded"] == ("D" if first else "B+C")
                n += 1
            denied = f["reply"](request, f["REVOKE"])
            assert denied["status"] == "unavailable" and not ({"data","proof"} & denied.keys()), denied
    print(f"两文明与未证文明，各 16 种完成集经 B、F 核对，{bad} 组冲突，时代回溯 {n} 次，逐一撤权")


def scheduled(raw, c):
    # 独立以槽为单位枚举 B/C 的每种安放，取最快，保留两端可能进度。
    # 此题剩余工时随已证进度单调不增。无需把每个时刻展开成轨迹。
    s = c["state"]
    at = c["at_ms"]
    wa, wb, wc = [v * 1000 for v in raw["tech"]["work_s"]]
    p = s["running"]["progress_ms"]
    limits = (0, min(at, wa - 1)) if p is None else (p, p)
    slots = range(len(s["facilities"]))
    finish = []
    for done in limits:
        endings = []
        for left, right in product(slots, repeat=2):
            free = [at + wa - done for _ in slots]
            free[left] += wb
            free[right] += wc
            endings.append(max(free))
        finish.append(min(endings))
    finish.sort()
    margins = sorted(s["deadline_ms"] - point for point in finish)
    return {"route": "B+C", "remaining_ms": [t - at for t in finish], "finish_ms": finish,
            "margin_ms": margins, "feasible": True if min(margins) >= 0 else False if max(margins) < 0 else None,
            "due": {r: quantity(sum(raw["tech"][r][1:]), r) for r in ("food", "gold")}}


def resume(b, raw, selected):
    entry = read(K / "resume.json")
    req = entry["request"]
    equal(req["ref"], selected, "续排入口")
    example = req["query"]["context"]
    equal(scheduled(raw, example), entry["expect"]["data"]["hypothesis"], "续排首题")
    cases = 0
    for slots, at in product((1, 2), (0, 1, 5000, 11999, 12000, 18763)):
        maximum = min(at, 11999)
        for p in dict.fromkeys([0, maximum, maximum // 2, min(1999, maximum), min(2000, maximum), None]):
            c = deepcopy(example)
            s = c["state"]
            s["facilities"] = s["facilities"][:slots]
            c["at_ms"] = s["running"]["checked_ms"] = at
            s["running"]["progress_ms"] = p
            lo, hi = scheduled(raw, c)["finish_ms"]
            for limit in sorted({45000, lo-1, lo, hi-1, hi, hi+1}):
                s["deadline_ms"] = limit
                expected = scheduled(raw, c)
                trial = deepcopy(c)
                equal(b["resume"](trial), expected, (slots, at, p, limit))
                equal(trial, c, "不得修改题面")
                cases += 1
    print(f"在研与已付的独立排程 {cases} 组，含绝对时点、0 与未知、上界和截止前后 1 毫秒")


def reject(b):
    # 用不足额同时触发结构错，防止先答钱不够而默许坏载荷。
    example = read(K / "resume.json")["request"]["query"]["context"]
    invalid = [
        (("actor", "revision"), True), (("at_ms",), 5000.0),
        (("state", "running", "checked_ms"), 4999),
        (("state", "running", "progress_ms"), 5001),
        (("state", "running", "progress_ms"), False),
        (("state", "running", "progress_ms"), -1),
        (("state", "running", "technology", "kind"), "UnitType"),
        (("state", "running", "generation"), True),
        (("state", "running", "paid", "food"), 0),
        (("state", "facilities", 0, "free_ms"), 0),
        (("state", "facilities", 1, "slot"), 1),
        (("state", "completed"), [ref("Technology", "A")]),
        (("state", "running", "duration"), 9),
        (("state", "deadline_ms"), None)
    ]
    for path, value in invalid:
        trial = deepcopy(example)
        trial["state"]["food"] -= 1
        target = trial
        for field in path[:-1]:
            target = target[field]
        target[path[-1]] = value
        equal(b["evaluate"]("research.resume", trial), ("invalid_request", None), path)
    for field in ("research.route", "hit.hp"):
        equal(b["evaluate"](field, example), ("invalid_request", None), field)
    print(f"余额不足叠加结构错误 {len(invalid)} 次，另核 2 个旧端口拒绝在研字段")


def slots(b, ports):
    # 无在研时，正好两项后继的最早完成可独立分成两种。
    # 早槽先做长工，短工放晚槽，或者早槽串行。两者取小。
    n = 0
    for at, paid, late in product((0, 13001), (False, True), (0, 30000, 50000, 90000)):
        c = deepcopy(ports["t1"]["request"]["query"]["context"])
        c["at_ms"] = at
        s = c["state"]
        s["facilities"][1]["free_ms"] = late
        if paid:
            s["food"] -= 40
            s["completed"] = [ref("Technology", "A")]
        begin = at if paid else at + 12000
        finish = min(begin+50000, max(begin+30000, max(late, begin)+20000))
        for deadline in (finish - 1, finish, None):
            s["deadline_ms"] = deadline
            expected = {"route": "B+C", "finish": quantity(finish-at, "ms"),
                        "feasible": deadline is None or finish <= deadline}
            for _ in range(2):
                s["facilities"].reverse()
                equal(b["evaluate"]("research.route", deepcopy(c)),
                      ("ok", {"hypothesis": expected}), (at, paid, late, deadline))
                n += 1
    print(f"无在研的绝对截止、已生效与延迟开放两槽互换 {n} 次")


def ec(b):
    book = read(K.parent / "09-ai-review/economy.json")
    assert (book["build"], book["fact"], book["rules"]) == ("EC1", "EF1", "ER1")
    plan = book["plan"]
    # 仅取决策时点的槽、已入账事实和同刻序，不送实启、完工、交付及比较账。
    for step, expected in [(30000, [True, False, False, None, True, True]), (36000, [False] * 6)]:
        seq = []
        p = deepcopy(plan)
        p["research_ms"][1] = step
        for row in book["rows"]:
            seq.append(b["ec"](p, row["deposit_ms"], row["slots"])["eligible"])
        equal(seq, expected, step)
    n = 0
    # 决策点可入账的证据状态。时点缺证与同刻缺序保留两种可能。
    at = plan["decision"]
    receipts = [(at-1, None, (30,)), (at, True, (30,)), (at, False, (0,)),
                (at, None, (0, 30)), (at+1, None, (0,)), (None, None, (0, 30))]
    for (when, prior, amounts), slots, price, work in product(
            receipts, (1, 2), (60, 61, 80, 90, 91), (14999, 15000, 15001, 30000, 35000, 35001, 36000)):
        p = deepcopy(plan)
        p.update(price=price, research_ms=[20000, work])
        cash = [p["wood"] + amount - p["held"] for amount in amounts]
        second = at if slots == 2 else at + 20000
        end = max(at + 25000, at + 20000, second + work) + 10000
        feasible = {end <= 145000 and price <= q for q in cash}
        equal(b["ec"](p, when, slots, prior),
              {"available": [min(cash), max(cash)], "finish_ms": end,
               "eligible": next(iter(feasible)) if len(feasible) == 1 else None, "latest_start": 110000},
              (when, prior, slots, price, work))
        n += 1
    print(f"EC1 六局，ER1 与 ER2 独立重算；到账、先序、槽、价格及工期 {n} 次交叉")


def route_words(a,f):
    """改变检索登记，固定布局、路线和程序。原来处有词的读者与局中原始读取分开。"""
    book = f["lesson"]("A")
    source = read(K/"12A-origin.json")
    old = book["origin"]
    context = old.__globals__
    cases = list(f["cases"]())
    n = stopped = 0
    for build,index,pos in (("G1",3,3),("G2",9,0)):
        for fault in ("duplicate","id","word_missing","language","wrong_code","other_id",
                      "recode","other_mode","bad_revision","reorder"):
            raw = deepcopy(source)
            roster = raw["vocabulary"]
            row = roster[index]
            words = raw["words"][build]
            word = words[pos]
            assert row[:4]==[build,"GameRule","outer"+build[-1],"outer"] and word["id"]==row[2]
            if fault=="duplicate":
                roster.append(deepcopy(row))
            elif fault=="id":
                row[2] = word["id"] = "otherroute"
            elif fault=="word_missing":
                del words[pos]
            elif fault=="language":
                row[4] = "xx"
            elif fault=="wrong_code":
                row[3] = "inconsistent"
            elif fault=="other_id":
                roster.append(row[:2]+["otherroute"]+row[3:])
                words.insert(pos,dict(word,id="otherroute",meaning="同名不同项",aliases=[]))
            elif fault=="recode":
                row[3] = word["code"] = "outer-new"
            elif fault=="other_mode":
                words.insert(pos,dict(word,modes=["custom"],meaning="只在另一模式"))
            elif fault=="bad_revision":
                words.insert(pos,dict(word,revision=True,meaning="修订是布尔"))
            else:
                roster.reverse()
                words.reverse()
            good = fault not in ("duplicate","id","word_missing","language","wrong_code")
            target = ref("GameRule","outer"+build[-1])
            choices = a["search"](build,"外路","GameRule",raw=raw)
            assert (target in choices)==good
            if fault=="other_id":
                assert choices==[ref("GameRule","otherroute"),target]
            left,right = [a["layout"](k,raw=raw) for k in ("G1","G2")]
            equal((left["ref"],right["ref"],a["pair"](left,right,raw=raw)),
                  (ref("GameRule","outer1"),ref("GameRule","outer2"),16),fault)
            try:
                book["origin"] = context["origin"] = lambda:deepcopy(raw)
                for kind,g,q,expected in cases:
                    o,t = f["invoke"](q,g)
                    denied = (build=="G1" and not good and (q.get("return_to") or {}).get("query")=="外路")
                    if denied and expected["status"]!="unavailable":
                        equal(o,dict(schema=1,request=q["request"],status="unavailable"),(build,fault,kind))
                        assert t is None
                        stopped += 1
                    else:
                        equal(o,expected,(build,fault,kind,q["request"]))
                    if t is not None:
                        deps = f["read66"](q,o,g,receipt=t)
                        equal(deps["proof"],o["proof"],q["request"])
                    n += 1
            finally:
                book["origin"] = context["origin"] = old
    assert (n,stopped)==(1080,45)
    print(f"外路词录两册各十变，逐题重取 {n} 次，涉及 G1 旧词的 {stopped} 次停用，其余原答不变")


def route_members(a):
    """两侧、两条路线分别撤身份、换域和恢复。仅有相同的显示名不能承接旧布局。"""
    source = read(K/"12A-origin.json")
    fixture = read(W/"fixture.json")
    table = source["routeMembers"]
    assert len(table)==4
    targets = {}
    for build,role in product(("G1","G2"),("outer","short")):
        row = dict(build=build,role=role,program="fixed_route_drill",mode="standard",
                   locator="/layouts/"+build+"/"+role+"_u",unit="illustrative_distance",
                   ref=ref("GameRule",role+build[-1]))
        index, = [i for i,r in enumerate(table) if r==row]
        targets[build,role] = index
        call = a["layout"](build,role,raw=source)
        equal(call,dict(ref=row["ref"],distance=fixture["layouts"][build][role+"_u"],unit=row["unit"]),role)
    count = 0
    for target,index in targets.items():
        build,role = target
        row = table[index]
        left,right = (a["layout"](k,role) for k in ("G1","G2"))
        other = "short" if role=="outer" else "outer"
        opposite = "G2" if build=="G1" else "G1"
        for fault in ("drop","duplicate","bad_unit","bool","float","wrong_class","wrong_mode",
                      "wrong_locator","role_missing","program"):
            raw = deepcopy(source)
            members = raw["routeMembers"]
            x = members[index]
            if fault=="drop":
                members.pop(index)
            elif fault=="duplicate":
                members.append(deepcopy(row))
            elif fault=="bad_unit":
                x["unit"]="ms"
            elif fault in ("bool","float"):
                x["ref"]["revision"]=True if fault=="bool" else 1.0
            elif fault=="wrong_class":
                x["ref"]["kind"]="UnitType"
            elif fault=="wrong_mode":
                x["mode"]="custom"
            elif fault=="wrong_locator":
                x["locator"]=x["locator"].replace(build,opposite)
            elif fault=="role_missing":
                del x["role"]
            else:
                x["program"]="other"
            assert a["member"](build,role,raw=raw) is None,(target,fault)
            for operation in ("layout","route"):
                refused(a[operation],build,role,raw=raw)
            for u,v in ((left,right),(right,left)):
                assert a["pair"](u,v,raw=raw) is None,(target,fault)
            equal(a["layout"](opposite,role,raw=raw),a["layout"](opposite,role),(target,fault))
            adjacent = [a["layout"](k,other,raw=raw) for k in ("G1","G2")]
            equal(a["pair"](*adjacent,raw=raw),0 if other=="short" else 16,(target,fault))
            count += 1
    n = 0
    for role,other in [("outer","short"),("short","outer")]:
        pair = next(x for x in source["routePairs"] if x[4]==role)
        for column in (2,3,4):
            for before in (False,True):
                raw = deepcopy(source)
                rival = deepcopy(pair)
                rival[column] = "unsupported"
                raw["routePairs"].insert(0 if before else len(raw["routePairs"]),rival)
                here = [a["layout"](k,role,raw=raw) for k in ("G1","G2")]
                nearby = [a["layout"](k,other,raw=raw) for k in ("G1","G2")]
                for order in (here,here[::-1]):
                    assert a["pair"](*order,raw=raw) is None
                equal(a["pair"](*nearby,raw=raw),0 if other=="short" else 16,role)
                n += 1
    print(f"四条固定路线失去有效登记 {count} 组，另叠 {n} 组两端关联矛盾，独立一端和旁路仍能核对")


def needed_rules(road):
    required = {"speed_u_per_s","preparation_ms","endpoint","rounding","party","motion"}
    return sorted(required | ({"short_only_if_clear"} if road=="short" else set()))


def course_read(hit, source, road):
    """按题意列出能读取的字段，再查同次记录。缺件不可补，未取项不可充作依据。"""
    fields = needed_rules(road)
    equal((hit["file"],hit["locator"],hit["fields"],hit["present"]),
          ("fixture.json","/rules",fields,"rules" in source),road)
    rows = source.get("rules")
    expected = {k:rows[k] for k in fields if k in rows} if type(rows) is dict else rows
    equal(hit["value"],expected,(road,"规则实取"))


def finding(field, path, status, build="G1", road="outer"):
    return dict(field=field,source=path,status=status,build=build,road=road)


def diagnostics(*issues):
    return sorted([dict(field=".".join((x["build"],x["road"],x["field"])),
                        status=x["status"],gaps=[x["source"]]) for x in issues],
                  key=lambda x:x["field"])


def route_consumers(a,f,ports):
    """两侧查询分别核身份与配对，在研、海岸等其它分支不复用路线依据。"""
    book = f["lesson"]("A")
    old = book["origin"]
    context = old.__globals__
    source = read(K/"12A-origin.json")
    fixture = read(W/"fixture.json")
    w = {x["request"]["request"]:x["request"] for x in read(W/"requests.json")}
    w1,w5 = (w[k] for k in ("w1","w5"))
    war = deepcopy(w5)
    war["query"].update(mode="ruleset",replace=[{"field":"bundle","from":ref("Recording","book1"),
                                              "to":ref("Recording","book2")}])
    both = dict(left=quantity(84,"illustrative_distance"),right=quantity(100,"illustrative_distance"))
    facts = dict(facts=dict(ready_ms=1512000),derived=dict(base_slack=quantity(6000,"ms")))
    try:
        raw = deepcopy(source)
        book["origin"] = context["origin"] = lambda:deepcopy(raw)
        for k in ("w1","w3"):
            q = dict(w[k],return_to=None)
            clean = f["reply"](q)
            raw["vocabulary"].append(deepcopy(raw["vocabulary"][3]))
            received(f,w[k],"",("unavailable",None))
            separate = received(f,q,"",(clean["status"],clean["data"]))
            assert "name_scan" not in separate
            raw = deepcopy(source)
        raw["routePairs"] = [r for r in raw["routePairs"] if r[4]!="outer"]
        missing = diagnostics(finding("pair.mapping","/routePairs","unverified","G1+G2"))
        partial = received(f,w1,"",("unverified",dict(facts=both,gap="mapping",items=missing)))
        rejected, = [e for e in partial["layout_scan"]["events"] if e["op"]=="pair"]
        assert rejected["skipped"]["/routePairs"]=="no_matching_row"
        for q in (w5,war):
            received(f,q,"",("unverified",dict(facts,gap="mapping_missing",items=missing)))
        raw = deepcopy(source)
        raw["routePairs"].append(deepcopy(raw["routePairs"][0]))
        repeated = diagnostics(finding("pair.mapping","/routePairs","conflict","G1+G2"))
        received(f,w1,"",("conflict",dict(facts=both,gap="mapping_conflict",items=repeated)))
        for q in (w5,war):
            received(f,q,"",("conflict",dict(facts,gap="mapping_conflict",items=repeated)))
        raw = deepcopy(source)
        raw["routeMembers"] = [r for r in raw["routeMembers"] if r["ref"]!=ref("GameRule","outer1")]
        for q in (w["w0"],w1,w5):
            received(f,q,"",("unavailable",None))
        lost = diagnostics(finding("member.registration","/routeMembers","unverified"))
        received(f,w["w2"],"",("unverified",dict(gap="layout",facts={"ready_ms":1512000},items=lost)))
        received(f,ports["m1"]["request"],ports["m1"]["given"],("unverified",dict(gap="layout",items=lost)))
        graph = f["reply"](w["w3"])
        assert graph["status"]=="unverified" and graph["data"]["gap"]=="requires"
        assert "requires" not in graph["data"]["facts"] and graph["data"]["facts"]["counter"]==[ref("Case","case2")]
        raw = deepcopy(source)
        raw["routeMembers"] = [r for r in raw["routeMembers"] if r["ref"]!=ref("GameRule","outer2")]
        for q in (w1,w5):
            for epoch in (6,7):
                received(f,dict(q,epoch=epoch),"",("unavailable",None))
        right = diagnostics(finding("member.registration","/routeMembers","unverified","G2"))
        received(f,war,"",("unverified",dict(facts,gap="right_missing",items=right)))
        received(f,ports["m1"]["request"],ports["m1"]["given"],("ok",ports["m1"]["expect"]["data"]))
        raw = deepcopy(source)
        raw["routeMembers"].reverse()
        raw["routePairs"].reverse()
        for q in (w1,w5,war):
            out,t = f["invoke"](q)
            assert out["status"]=="ok"
            event = f["read66"](q,out,receipt=t)["layout_scan"]["events"]
            assert event
            for e in event:
                for path,hit in e["reads"].items():
                    root = {"12A-origin.json":raw,"fixture.json":fixture}[hit["file"]]
                    if path=="/rules":
                        course_read(hit,root,"outer")
                    else:
                        equal(hit["value"],f["deref"](root,path),(q["request"],path))
    finally:
        book["origin"] = context["origin"] = old
    print("独立去来处、撤配对、缺右登记和双表重排后的实证位置经 F 反查")


def route_evidence(f):
    """原 54 答的成员、数值、配对、未读取字段。先列调用所需的最小集合。"""
    files = {"12A-origin.json":read(K/"12A-origin.json"),"fixture.json":read(W/"fixture.json")}
    distance = {"/routeMembers/0","/layouts/G1/outer_u","/unit","/program"}
    travel = distance | {"/rules"}
    right = {"/routeMembers/1","/layouts/G2/outer_u"}
    pair = right | {"/routePairs/0"}
    usual = {"w0":travel,"w1":distance|pair,"w2":travel,"w3":distance,"w4":travel,
             "w5":travel|pair,"w9":travel,"m1":distance,"m2":travel,"m3":travel,
             "m4":travel,"m5":travel,"m6":travel,"m9":travel}
    alternate = {"w0":distance,"w1":distance|right,"w4":distance,
                 "w5":travel|{"/routeMembers/1"}}
    scans = 0
    for kind,g,q,_ in f["cases"]():
        label = q["request"].replace("again","w")
        want = (set() if kind=="deny" else (alternate if kind=="degrade" else usual).get(label,set()))
        o,t = f["invoke"](q,g)
        log = f["read66"](q,o,g,receipt=t) if t else {}
        if not want:
            assert "layout_scan" not in log,(label,g)
            continue
        scans += 1
        material = log["layout_scan"]
        events = material["events"]
        assert material["conditions"]==g and material["uses"][0]["start"]==0
        assert material["uses"][-1]["end"]==len(events)
        assert all(x["end"]==y["start"] for x,y in zip(material["uses"],material["uses"][1:]))
        paths = set()
        for event in events:
            for path,item in event["reads"].items():
                assert item["present"] is True and path==item["locator"]
                if path=="/rules":
                    course_read(item,files["fixture.json"],"outer")
                else:
                    equal(item["value"],f["deref"](files[item["file"]],path),(q["request"],g,path))
                paths.add(path)
        equal(sorted(paths),sorted(want),(q["request"],g))
    print(f"原 54 题中有 {scans} 份取固定布局或身份，逐份核同次实读与未读的字段")


def mixed_rules(f, ports):
    """按原消息改实际授予的材料。先写独立判据，再核诊断、实取与恢复。"""
    entries = read(W/"requests.json")
    asks = {row["request"]["request"]:row["request"] for row in entries}
    normal = {row["request"]["request"]:row["success"] for row in entries}
    for k in ("m1","m2","m3","m4"):
        asks[k],normal[k] = ports[k]["request"],ports[k]["expect"]
    outer = list(asks)
    war = deepcopy(asks["w5"])
    war["query"].update(mode="ruleset",replace=[{"field":"bundle","from":ref("Recording","book1"),
                                               "to":ref("Recording","book2")}])
    asks["bundle"] = war
    for road in ("outer","short"):
        state = dict(terrain=ref("TerrainType","road"),party=4,same_speed=True,route=road,clear=True)
        ctx = dict(scenario_mode="hypothetical",actor=ref("UnitType","courier"),
                   target=ref("Map","drill"),at_ms=1512000,state=state)
        asks[road] = dict(ports["h1"]["request"],ref=ref("GameRule",road+"1"),return_to=None,
                          request="travel1",query=dict(mode="evaluate",field="route.travel_ms",context=ctx))

    source = read(W/"fixture.json")
    current = deepcopy(source)
    a = f["lesson"]("A")["route"].__globals__
    b = f["lesson"]("B")["course_fg"].__globals__
    get_a,get_b = a["read"],b["read"]

    def only_approved(path):
        assert path.name!="fixture.json","求值不能从另一本默认规则重读"
        return get_b(path)

    def call(key, given="", q=None):
        request = asks[key] if q is None else q
        out, ticket = f["invoke"](request,given)
        f["audit"](request,out)
        if ticket is None:
            assert "data" not in out
            return out,[],None
        log = f["read66"](request,out,given,receipt=ticket)
        equal((log["environment"],log["request"],log["proof"]),(given,request,out["proof"]),key)
        scan = log.get("layout_scan",{})
        events = scan.get("events",[])
        if "items" in out["data"]:
            equal(out["data"]["items"],diagnostics(*scan["issues"]),key)
        return out,events,ticket

    def check_bad(key, wrong, missing):
        road = "short" if key=="short" else "outer"
        issues = [finding("rules."+k,"/rules/"+k,"conflict" if k in wrong else "unverified",road=road)
                  for k in sorted(set(wrong)|set(missing))]
        status = "conflict" if wrong else "unverified"
        names = [i["field"] for i in issues]
        gap = names if len(names)>1 else "speed" if missing==["speed_u_per_s"] else "rules"
        data = dict(items=diagnostics(*issues),gap=gap)
        if key=="w0":
            data["facts"] = dict(distance=quantity(84,"illustrative_distance"))
        if key in ("w2","m4","w4","w5","bundle"):
            data["facts"] = dict(ready_ms=1512000)
        out,events,_ = call(key)
        equal((out["status"],out["data"]),(status,data),key)
        event, = [e for e in events if e["op"]=="route"]
        equal((event["status"],event["decision"]["issues"]),(status,issues),key)
        course_read(event["reads"]["/rules"],current,road)
        assert not any(e["op"]=="pair" or e["selector"].get("build")=="G2" and e["op"]!="member"
                       for e in events)

    try:
        a["read"] = lambda path:deepcopy(current) if path.name=="fixture.json" else get_a(path)
        b["read"] = only_approved
        bad = dict(party=3,rounding="floor_ms",endpoint="exclusive",preparation_ms=True,
                   speed_u_per_s=0,motion="fast")
        changed = outside = 0
        for wrong,missing in product(bad,bad):
            if wrong==missing:
                continue
            current = deepcopy(source)
            current["rules"][wrong] = bad[wrong]
            del current["rules"][missing]
            for k in outer:
                if k in ("w1","w3","m1"):
                    out,events,_ = call(k)
                    equal(out,normal[k],(wrong,missing,k))
                    assert not any("/rules" in e["reads"] for e in events)
                    outside += 1
                else:
                    check_bad(k,[wrong],[missing])
                    changed += 1
        equal((changed,outside),(210,90),"六项中一项冲突另一项缺失")
        print(f"实际资料 30 种相斥与缺项并存。{changed} 次逐条返回两因，{outside} 次与规则无关")

        n = 0
        variants = [({k:v},[]) for k,v in bad.items()]+[({},[k]) for k in bad]
        variants += [({"party":4.0,"endpoint":"exclusive","motion":False},["speed_u_per_s"]),
                     ({"preparation_ms":False,"speed_u_per_s":True},["motion","rounding","party"]),
                     ({"preparation_ms":1,"rounding":None},["endpoint"]),
                     ({"party":True,"motion":[]},["preparation_ms","speed_u_per_s"]),
                     ({},list(bad))]
        for changed,missing in variants:
            current = deepcopy(source)
            current["rules"].update(changed)
            for k in missing:
                del current["rules"][k]
            wrong = [k for k,v in changed.items() if v is not None]
            absent = missing+[k for k,v in changed.items() if v is None]
            for key in ("w0","w2","m2","m3","m4","w4","w5","bundle","outer","short"):
                check_bad(key,wrong,absent)
                n += 1
        print(f"单项、三项及以上错缺、缺终点且准备错误等 {n} 次，保留独立原距或可动点")

        for removed,shape in ((True,None),(False,None),(False,False),(False,[])):
            current = deepcopy(source)
            if removed:
                del current["rules"]
            else:
                current["rules"] = shape
            state = "unverified" if shape is None else "conflict"
            for k in ("w0","w2","short"):
                out,events,_ = call(k)
                road = "short" if k=="short" else "outer"
                concern = finding("rules","/rules",state,road=road)
                equal((out["status"],out["data"]["items"]),(state,diagnostics(concern)),k)
                route, = [e for e in events if e["op"]=="route"]
                course_read(route["reads"]["/rules"],current,road)
                if k=="w0":
                    equal(out["data"]["facts"],dict(distance=quantity(84,"illustrative_distance")),k)
                if k=="w2":
                    equal(out["data"]["facts"],dict(ready_ms=1512000),k)

        current = deepcopy(source)
        current["rules"].update(rounding="floor_ms",party=False,endpoint=None)
        del current["rules"]["speed_u_per_s"]
        for k in asks:
            for denied in ("expired_rights","revoke_left"):
                out,_,ticket = call(k,denied)
                assert ticket is None and out["status"]=="unavailable"
        for road in ("short","outer"):
            for key,value,status in (("clear",False,"inapplicable"),("party",3,"inapplicable"),
                                     ("same_speed",False,"inapplicable"),("clear",None,"unverified")):
                q = deepcopy(asks[road])
                q["query"]["context"]["state"][key] = value
                answer,events,_ = call(road,q=q)
                equal((answer["status"],[e["op"] for e in events]),(status,["member"]),key)
                assert "items" not in answer["data"]
        for k in ("w2","w4","w5","bundle","m2","m3","m4"):
            for state in ("missing_formation","missing_group_ready","known_after_cut"):
                out,events,_ = call(k,state)
                assert out["status"]=="unverified" and not any("/rules" in e["reads"] for e in events)
                assert out["data"]["gap"]==("ready" if k=="w4" else "group_ready")
        for k in ("w8","m8","m7"):
            r = ports[k]
            equal(call(k,r["given"],r["request"])[0],r["expect"],k)
        print("缺整份规则、明确封路、人数不足、队形或可动依据缺失、权利拒绝分别重验")


        # 左右独立读的 w1 不短路第二端，w5 必须在基线成立后才能试另一侧。
        for left,right in product(("ok","absent","wrong"),repeat=2):
            current = deepcopy(source)
            failed, gaps, available = [], [], {}
            for build,label,condition in (("G1","left",left),("G2","right",right)):
                side = current["layouts"][build]
                if condition=="ok":
                    available[label] = quantity(side["outer_u"],"illustrative_distance")
                    continue
                if condition=="absent":
                    del side["outer_u"]
                else:
                    side["outer_u"] = float(side["outer_u"])
                gaps.append(label+("_missing" if condition=="absent" else "_conflict"))
                failed.append(finding("layout.distance","/layouts/"+build+"/outer_u",
                                      "unverified" if condition=="absent" else "conflict",build))
            out,events,_ = call("w1")
            assert not any("/rules" in e["reads"] for e in events)
            if failed:
                state = "conflict" if "wrong" in (left,right) else "unverified"
                result = dict(facts=available,gap=gaps if len(gaps)==2 else gaps[0],items=diagnostics(*failed))
                equal((out["status"],out["data"]),(state,result),(left,right))
                assert not any(e["op"]=="pair" for e in events)
            for k in ("w5","bundle"):
                out,events,_ = call(k)
                if left!="ok":
                    assert "derived" not in out["data"]
                    assert not any("/rules" in e["reads"] or "/layouts/G2/outer_u" in e["reads"] for e in events)
                else:
                    equal(out["data"]["derived"]["base_slack"],quantity(6000,"ms"),k)
                if failed:
                    assert "hypothesis" not in out["data"]
                    equal(out["data"]["items"],diagnostics(failed[0]),k)
                    equal(out["status"],failed[0]["status"],k)
                else:
                    equal(out["data"]["hypothesis"]["margin"],quantity(-2000,"ms"),k)
                equal(sum("/rules" in e["reads"] for e in events),
                      int(left=="ok")+int(not failed and k=="bundle"),(left,right,k))

        # 只有父级可取时才查下一层，不为证明空值向未达到的原格签读。
        n = 0
        for root,(removed,shape) in product((True,False),((True,None),(False,None),(False,[]),(False,True))):
            current = deepcopy(source)
            parent,key,ptr = ((current,"layouts","/layouts") if root
                              else (current["layouts"],"G1","/layouts/G1"))
            if removed:
                del parent[key]
            else:
                parent[key] = shape
            current["rules"]["party"] = 3
            state = "unverified" if shape is None else "conflict"
            for k in asks:
                out,events,_ = call(k)
                assert out["status"]==state and not any("/rules" in e["reads"] for e in events)
                road = "short" if k=="short" else "outer"
                needed = ["G1","G2"] if root and k=="w1" else ["G1"]
                expected = [finding("layout.structure",ptr,state,g,road) for g in needed]
                equal(out["data"]["items"],diagnostics(*expected),k)
                observed = [e for e in events if e["op"]=="layout" and e["status"]!="ok"]
                equal([e["selector"]["build"] for e in observed],needed,k)
                for e in observed:
                    build = e["selector"]["build"]
                    prefix = "/layouts/"+build
                    wanted = {prefix+"/"+road+"_u":"parent_unavailable"}
                    if root:
                        wanted[prefix] = "parent_unavailable"
                    equal(e["skipped"],wanted,k)
                    assert set(e["reads"])=={ptr,"/unit","/program"}
                    found = {"raw_type":"array"} if type(shape) is list else {"value":shape}
                    equal(e["reads"][ptr],dict(present=not removed,locator=ptr,
                                              file="fixture.json",**found),k)
                if k=="w3":
                    assert out["data"]["facts"]["counter"]==[ref("Case","case2")]
                if k=="w1" and not root:
                    equal(out["data"]["facts"],dict(right=quantity(100,"illustrative_distance")),k)
                n += 1
        print(f"两端九种组合分别查差、换距和整包。另查 {n} 次上层失效，未读子项、独立反例和右值逐项核")

        # 查条件变化和恢复。取两个公开结果相同的冲突证据，逐题回查变化的原件。
        for historical in (False,True):
            q = deepcopy(asks["w0"])
            if historical:
                q["scopes"][0]["read_mode"]="historical"
                assert call("w0","history_denied",q)[0]["status"]=="unavailable"
            env = "current_changed" if historical else ""
            old = []
            for party in (3,2):
                current = deepcopy(source)
                current["rules"]["party"] = party
                del current["rules"]["speed_u_per_s"]
                out,events,key = call("w0",env,q)
                assert out["historical"] is historical and out["status"]=="conflict"
                view = f["position66"](q,out,env,receipt=key)
                course_read(events[1]["reads"]["/rules"],current,"outer")
                old.append((out,key,view))
            x,y = old
            equal(x[0],y[0],"同类冲突")
            saved = f["frozen"](q,"class",x[2])
            assert f["reopen"](saved,q,"class",y[2],env)["status"]=="refresh_scope"
            current["rules"]["speed_u_per_s"]=2
            assert call("w0",env,q)[0]["status"]=="conflict"
            current["rules"]["party"]=4
            out,_,key = call("w0",env,q)
            assert out["status"]==("historical" if historical else "ok")
            assert out["data"]==normal["w0"]["data"]
            original = f["read66"](q,x[0],env,receipt=x[1])
            assert original["layout_scan"]["events"][1]["reads"]["/rules"]["value"]["party"]==3
        print("现行及获准旧版的同答换证须刷新，先补速度仍冲突，再修人数后可重算")

        current = deepcopy(source)
        for dist,right,speed in ((84,100,2),(95,117,3),(126,150,3),(73,71,11)):
            current["layouts"]["G1"]["outer_u"] = dist
            current["layouts"]["G2"]["outer_u"] = right
            current["rules"]["speed_u_per_s"] = speed
            current["rules"]["short_only_if_clear"] = 1
            check_bad("short",["short_only_if_clear"],[])
            ticks = (dist*1000+speed-1)//speed
            for k in ("w0","m2","m3","w2","m4","outer","w4","w5","bundle"):
                env = "double_right_speed" if k=="bundle" else ""
                out,events,_ = call(k,env)
                data = out["data"]
                assert out["status"]=="ok"
                for e in events:
                    if "/rules" in e["reads"]:
                        course_read(e["reads"]["/rules"],current,"outer")
                if k in ("w5","bundle"):
                    v = speed*(2 if k=="bundle" else 1)
                    alt = (right*1000+v-1)//v
                    equal(data["derived"]["base_slack"],quantity(48000-ticks,"ms"),k)
                    equal(data["hypothesis"]["duration"],quantity(alt,"ms"),k)
                    equal(data["hypothesis"]["margin"],quantity(48000-alt,"ms"),k)
                elif k=="w4":
                    equal(data["derived"]["latest_ms"],1560000-ticks,k)
                else:
                    val = data["hypothesis"] if k=="outer" else data["derived"]
                    equal(val.get("M",val)["duration"],quantity(ticks,"ms"),k)
        current = deepcopy(source)
        for k in outer:
            equal(call(k)[0],normal[k],k)
        print("原距、改距、同耗时异依据及右侧更短四题各九入口，不得另取默认件")
    finally:
        a["read"],b["read"] = get_a,get_b


def elapsed(distance,speed):
    """找第一个足够整毫秒。只问固定路线，不能代替其他题的数量校验。"""
    low,high = 0,1000*distance
    while low+1<high:
        mid = (low+high)//2
        if mid*speed >= 1000*distance:
            high = mid
        else:
            low = mid
    return high


def duration_limits(a,b):
    """数值预期取自整数不等式和独立时间界，入口读 A.route 的实际四条课件。"""
    upper = 9223372036854775807
    course = b["course_fg"]
    keys = ("distance_u","duration_ms","latest_ms","margin_ms","arrival_ms")
    checks = [keys]+[(k,) for k in keys]+[("margin_ms","arrival_ms")]
    inputs = [(1,upper,0),(upper,upper,0),(upper,1000,0),(upper,1000,1),
              (upper-1,1000,1),(upper-1,1000,2),(84,2,upper-42000),
              (84,2,upper-41999),(1,1,upper),(upper,1,0)]
    for speed in (1,3,999):
        stop = (upper*speed)//1000
        inputs.extend([(stop,speed,0),(stop+1,speed,0)])
    clock = [(0,0),(1,0),(2,0),(upper,upper),(upper,0),(1512000,1560000)]
    n = 0
    for build,road in product(("G1","G2"),("outer","short")):
        original = a["route"](build,road)
        for dist,speed,extra in inputs:
            data = dict(original,distance=dist,rules=dict(original["rules"],speed_u_per_s=speed))
            t = elapsed(dist,speed)+extra
            for ready,due in clock:
                wanted = dict.fromkeys(keys)
                wanted["distance_u"] = dist
                if t<=upper:
                    wanted["duration_ms"] = t
                    wanted["latest_ms"] = due-t
                    if ready<=upper-t:
                        wanted["arrival_ms"] = ready+t
                    if due+upper+1>=ready+t:
                        wanted["margin_ms"] = due-t-ready
                case = (build,road,dist,speed,extra,ready,due)
                times = dict(ready_ms=ready,deadline_ms=due,extra_ms=extra)
                equal(b["fg"](build,road,distance=dist,speed=speed,**times),wanted,case)
                for selected in checks:
                    equal(course(data,required=selected,**times),{k:wanted[k] for k in selected},case)
                n += 1
        for v in (-1,0,False,1.0,"1",upper+1,None):
            refused(course,dict(original,distance=v))
            refused(course,dict(original,rules=dict(original["rules"],speed_u_per_s=v)))
            if type(v) is not int or v<0 or v>upper:
                for field in ("ready_ms","deadline_ms","extra_ms"):
                    refused(course,original,**{field:v})
        for fields in ((),("duration_ms","duration_ms"),("arrival",),["margin_ms"]):
            refused(course,original,required=fields)
        equal(a["route"](build,road),original,(build,road,"推演后另开"))
    print(f"两册四路 {n} 组时界与算术，每组独核全量及六种部分结果，输入超界另拒")


def frontend_limits(f,ports):
    upper = 9223372036854775807
    raw = read(W/"fixture.json")
    q = {v["request"]["request"]:v["request"] for v in read(W/"requests.json")}
    q.update({k:ports[k]["request"] for k in ("m1","m2","m3","m4","m5","m6")})
    q["full"] = deepcopy(q["w5"])
    q["full"]["query"].update(mode="ruleset",replace=[{"field":"bundle","from":ref("Recording","book1"),
                                                         "to":ref("Recording","book2")}])
    for road in ("outer","short"):
        state = dict(route=road,terrain=ref("TerrainType","road"),same_speed=True,clear=True,party=4)
        context = dict(scenario_mode="hypothetical",actor=ref("UnitType","courier"),
                       target=ref("Map","drill"),at_ms=upper,state=state)
        q[road] = dict(ports["h1"]["request"],request="travel1",ref=ref("GameRule",road+"1"),
                       query=dict(mode="evaluate",field="route.travel_ms",context=context))
    owner = f["lesson"]("A")["route"].__globals__
    original = owner["read"]

    def ask(k,given="",request=None):
        r = q[k] if request is None else request
        out,key = f["invoke"](r,given)
        f["audit"](r,out)
        trace = f["read66"](r,out,given,receipt=key) if key else {}
        assert bool(key)==("data" in out) and trace.get("proof")==out.get("proof")
        return out["status"],out.get("data"),trace.get("layout_scan",{})

    def verify_call(record,consumer,fields,dist,speed,deadline,ready):
        # 以抵达前一毫秒和抵达时的距离分别核界，禁止用内部给出的派生量反推输入。
        equal((record["consumer"],record["required"]),(consumer,fields),consumer)
        assert "arrival_ms" not in fields
        course = record["course"]
        equal(course["distance"],dist,"实际路线")
        if speed>upper:
            assert 2*course["rules"]["speed_u_per_s"]==speed and record["inputs"]["factor"]==2
            expected,issues,blocked = {},["speed_out_of_range"],fields
        else:
            equal(course["rules"]["speed_u_per_s"],speed,"实际速度")
            duration = elapsed(dist,speed)
            due = deadline-duration
            slack = due-ready
            expected = dict.fromkeys(fields)
            if duration>upper:
                issues,blocked = ["duration_out_of_range"],fields[1:]
            else:
                expected["duration_ms"] = duration
                issues,blocked = [],[]
                if "latest_ms" in fields:
                    expected["latest_ms"] = due
                if "margin_ms" in fields:
                    if slack>=-upper-1:
                        expected["margin_ms"] = slack
                    else:
                        issues.append("margin_out_of_range")
        equal((record["results"],record["issues"],record["blocked"]),(expected,issues,blocked),consumer)
        return issues

    # 两种截止交叉九组原距和速度。另验倍速本身越界。
    variations = [(84,100,2),(upper,1,2),(upper,1,1000),(1,upper,1000),
                  (1,upper,2),(upper,upper,upper),(1,upper,upper//2),
                  (1,upper,upper//2+1),(upper//1000+1,100,1)]
    n = 0
    try:
        owner["read"] = lambda path:deepcopy(current) if path.name=="fixture.json" else original(path)
        current = deepcopy(raw)
        for (left,right,speed),limit in product(variations,(0,1560000)):
            current["layouts"]["G1"].update(outer_u=left,short_u=left)
            current["layouts"]["G2"]["outer_u"] = right
            current["rules"]["speed_u_per_s"] = speed
            for name,question in q.items():
                r = deepcopy(question)
                if name in ("w4","w5","full","m3"):
                    r["query"]["deadline_ms"] = limit
                deadline = r["query"].get("deadline_ms",0)
                status,data,scan = ask(name,"double_right_speed" if name=="full" else "",r)
                calls = scan.get("calculations",[])
                n += 1
                if name in ("w1","w3","m1"):
                    assert status=="ok" and not calls
                    assert not any("/rules" in e["reads"] for e in scan["events"])
                    if name=="w1":
                        equal(data["derived"]["delta"],quantity(right-left,raw["unit"]),name)
                    if name=="m1":
                        equal(data["facts"]["outer"],quantity(left,raw["unit"]),name)
                    continue
                fields = ["duration_ms"]
                if name=="w4":
                    fields.append("latest_ms")
                if name in ("w2","w4","w5","full","m3","m4"):
                    fields.append("margin_ms")
                consumer = {"w0":"entry","w4":"review","w5":"baseline","full":"baseline",
                            "outer":"travel","short":"travel"}.get(name,"match")
                gaps = verify_call(calls[0],consumer,fields,left,speed,deadline,1512000)
                derived = data.get("derived",{})
                base = elapsed(left,speed)
                if name=="w0":
                    facts = data["facts"]
                    assert (facts["distance"]["value"],facts["speed"]["value"])==(left,speed)
                    assert ("duration" in derived)==(base<=upper)
                if name in ("w5","full") and not gaps:
                    equal(derived["base_slack"],quantity(deadline-1512000-base,"ms"),name)
                    v = speed*2 if name=="full" else speed
                    gaps = verify_call(calls[1],"replacement",fields,right,v,deadline,1512000)
                    hypothesis = data["hypothesis"]
                    equal(hypothesis["outer"],quantity(right,raw["unit"]),name)
                    assert ("feasible" in hypothesis)==("margin" in hypothesis)==(not gaps)
                    if not gaps or gaps==["margin_out_of_range"]:
                        equal(hypothesis["duration"],quantity(elapsed(right,v),"ms"),name)
                    else:
                        assert "duration" not in hypothesis
                    assert len(calls)==2
                else:
                    assert len(calls)==1
                    if name in ("w5","full"):
                        assert not derived and "hypothesis" not in data
                        assert not any("/layouts/G2/outer_u" in e["reads"] for e in scan["events"])
                    if name=="w4":
                        expected = {} if base>upper else {"latest_ms":deadline-base}
                        if not gaps:
                            expected["margin"] = quantity(deadline-base-1512000,"ms")
                        equal(derived,expected,name)
                    if name in ("m2","m3","m4","m5","m6","w2"):
                        if base>upper:
                            assert not derived
                        else:
                            equal(derived["M"]["duration"],quantity(base,"ms"),name)
                        if gaps:
                            assert "input" not in derived and "L" not in derived
                    if name in ("outer","short"):
                        assert ("hypothesis" in data)==(not gaps)
                if name in ("m5","m6"):
                    gaps = gaps+["tactic_missing" if name=="m5" else "tactic_incompatible"]
                equal(status,"unverified" if gaps else "ok",name)
                equal(data.get("gap"),gaps[0] if len(gaps)==1 else gaps or None,name)

        # 原件冲突、合法原值导致的越界和未获准各自分判。
        for bad in (0,False,-1,upper+1,"1",0.5):
            current = deepcopy(raw)
            current["layouts"]["G1"]["outer_u"] = bad
            current["rules"].update(party=3,speed_u_per_s=bad)
            for k in ("w0","w2","w4","w5","m2","outer"):
                status,data,scan = ask(k)
                assert status=="conflict" and not scan.get("calculations")
                assert not any("/rules" in e["reads"] for e in scan["events"])
                equal(data["items"],diagnostics(finding("layout.distance","/layouts/G1/outer_u","conflict")),k)
            current["layouts"]["G1"]["outer_u"] = upper
            status,data,scan = ask("w0")
            assert status=="conflict" and not scan.get("calculations")
            assert data["facts"]["distance"]["value"]==upper
            equal(data["gap"],["rules.party","rules.speed_u_per_s"],"两项同域错值")
            equal(ask("w0","revoke_left"),("unavailable",None,{}),"撤权")
        for k in ("m3","w4","w5","full","outer","short"):
            r = deepcopy(q[k])
            if k in ("outer","short"):
                r["query"]["context"]["at_ms"] = upper+1
            else:
                r["query"]["deadline_ms"] = upper+1
            equal(ask(k,request=r),("invalid_request",None,{}),k)
        current = deepcopy(raw)
        equal(ask("w0")[1]["derived"]["duration"],quantity(42000,"ms"),"恢复")
    finally:
        owner["read"] = original
    print(f"前台极值 {n} 次，核读到的原值、实际求算、基线及替换的部分结果，非法原值与恢复另验")


def bounded_windows(b):
    """V1 旧点保留。先按用途决定所问范围，再分失格与资格待核。"""
    upper = 9223372036854775807
    d,e,down = (run_path(str(K/filename)) for filename in ("12D.py","12E.py","downstream.py"))
    with (W/"opportunities.csv").open(encoding="utf-8-sig",newline="") as stream:
        records = list(csv.DictReader(stream))
    labels = {r["match"]+"/"+r["opportunity"]:r["adopt"] for r in records}
    assert len(labels)==7 and all(int(r["outer_s"])==42 for r in records)
    point = {"FG-02/B":-43000}
    for full,extra in product((False,True),(upper-42001,upper-42000,upper-41999,upper)):
        targets = list(labels) if full else ["FG-01/A"]
        exceed = 42000+extra>upper
        pending = targets if exceed else []
        active = {k:v for k,v in labels.items() if k not in targets}
        x = b["ferry"](extra,targets,exact=point)
        y = e["rejudge"](extra,all_windows=full,exact=point)
        z = d["ferry"](extra,targets,exact=point)
        audience = down["reslice"](records,extra,targets,exact=point)
        for row in (x,y,z,audience):
            equal(row.get("unknown_eligibility",[]),pending,(full,extra))
        for key,label in labels.items():
            bx,ey,dz = x["windows"][key],y["rows"][key],z["rows"][key]
            flag = True if key in active else None if key in pending else False
            for row in (bx,ey,dz):
                assert row["eligible"] is flag
                assert row["timely"]==active.get(key)
                assert (row.get("gap")=="duration_out_of_range")==(key in pending)
            assert bx["label"]==ey["original"]==label and bx["exact_ms"]==point.get(key)
            assert bx["old_latest_ms"]==-42000
            if flag is not True:
                assert ey["window"] is None and dz["interval_ms"] is None
                assert bx["frozen"] is None and dz["frozen"] is None
                assert ey["reads"]["revised"] is None
                expected = None if exceed else -42000-extra
                assert bx["latest_ms"]==dz["latest_ms"]==expected
            if flag is None:
                assert dz["original"]==label and ey["margin_ms"] is dz["margin_ms"] is None
        equal(audience["choice"],active,"下游已核资格内的逐窗采用")
        known = [0,0,0,0] if full else [4,5,3,4]
        expected = dict(known_counts=known,unknown_eligibility=pending,
                        gap="duration_out_of_range") if exceed else known
        equal(b["opportunities"](extra,full),expected,"原标签和待核分母分别出账")
        for a,c in (("frozen","frozen"),("timely","revised")):
            for bucket,name,ratio in (("windows","adopt",known[:2]),("games","occurrence",known[2:])):
                stats = x[a][bucket]
                assert [len(stats["yes"]),stats["known"]]==z[a][bucket]["ratio"]==y[c][name]==ratio
    for action in (b["ferry"],d["ferry"],e["rejudge"]):
        refused(action,upper+1)
        refused(action,upper,exact={"FG-02/B":-41999})
    assert b["opportunities"](0)==[4,6,3,5]
    print("R-FERRY 单窗及全域各四档，验原标签、精确点、临界失格、越界待核与恢复")


def routes(a, b):
    f = read(W / "fixture.json")
    trial = f["match"]
    assert trial["id"] == "FG-01" and trial["build"] == "G1"
    ready, due = trial["ready_ms"], trial["deadline_ms"]
    doc = {}
    for build, road in product(("G1", "G2"), ("outer", "short")):
        row = doc[build, road] = a["route"](build, road)
        equal(row["ref"], ref("GameRule", road + build[-1]), (build, road))
        equal(row["rules"], {key:f["rules"][key] for key in needed_rules(road)}, (build,road))
        assert row["unit"] == "illustrative_distance" and row["distance"] == f["layouts"][build][road + "_u"]
        assert row["rules"]["party"] == 4
        assert row["rules"].get("short_only_if_clear") is (True if road=="short" else None)
    # 单独证明距离差。仅改变另一端准备、去掉规则或反向读取，数值仍可核。
    pair = a["pair"]
    for road, delta in (("outer", 16), ("short", 0)):
        left, right = (doc[build, road] for build in ("G1", "G2"))
        equal(pair(left, right), delta, road)
        equal(pair(right, left), -delta, road)
        assert pair(left, right, proven=False) is None
        revised = deepcopy(right)
        revised["rules"]["preparation_ms"] += 1
        equal(pair(left, revised), delta, "仅改准备")
        revised.pop("rules")
        equal(pair(left, revised), delta, "缺规则仍可算距离差")
        for key, value in (("unit", "ms"), ("distance", float(right["distance"])),
                           ("distance", 99), ("ref", dict(right["ref"], revision=2))):
            assert pair(left, dict(revised, **{key: value})) is None, key
    assert pair(doc["G1", "outer"], doc["G2", "short"]) is None

    # 只在内存监视重取的原始成员。只获准两条近路，不能先全读四路再过滤。
    store = pair.__globals__
    original = store["layout"]
    trace = []

    def only_short(build, road="outer", **sources):
        trace.append((build, road))
        assert road == "short", trace
        return original(build, road, **sources)
    try:
        store["layout"] = only_short
        equal(pair(doc["G1", "short"], doc["G2", "short"]), 0, "独立近路")
        assert set(trace) == {("G1", "short"), ("G2", "short")}
    finally:
        store["layout"] = original

    # 四路均假定同速畅通，检验同组声明下的求值。反事实不改原资料。
    def project(build, road, start, extra=0, *, right_distance=False, alternate_speed=None):
        row = doc[build, road]
        dist = row["distance"]
        if right_distance:
            other = doc["G2", road]
            assert build == "G1" and pair(row, other) is not None
            dist = other["distance"]
        speed = row["rules"]["speed_u_per_s"] if alternate_speed is None else alternate_speed
        actual = b["fg"](build, road, start, due, extra, speed=speed, distance=dist)
        course = dict(row,distance=dist,rules=dict(row["rules"],speed_u_per_s=speed))
        equal(b["course_fg"](course,ready_ms=start,deadline_ms=due,extra_ms=extra),actual,(build,road))
        # 用整数不等式核最短整毫秒，别以截尾误判。
        ticks = actual["duration_ms"] - extra - row["rules"]["preparation_ms"]
        assert (ticks - 1) * speed < 1000 * dist <= ticks * speed
        end = start + ticks + extra + row["rules"]["preparation_ms"]
        equal(actual, {"distance_u": dist, "duration_ms": end-start, "latest_ms": start+due-end,
                       "margin_ms": due-end, "arrival_ms": end}, (build, road, start, extra))
        return actual
    for key, time in zip(doc, (42000, 18000, 50000, 18000), strict=True):
        for start in (ready, due-time-1, due-time, due-time+1, 1522000):
            assert project(*key, start)["duration_ms"] == time
            project(*key, start, alternate_speed=11)
    for extra in (0, 5999, 6000, 6001, 7001):
        result = project("G1", "outer", ready, extra)
        assert result["margin_ms"] == 6000-extra and result["latest_ms"] == 1518000-extra
    assert project("G1", "outer", ready, right_distance=True)["margin_ms"] == -2000
    assert project("G2", "outer", ready, alternate_speed=4)["margin_ms"] == 23000
    assert trial["started_ms"] == 1540000 and trial["arrived_ms"] - due == 22000
    equal(doc["G1", "outer"], a["route"]("G1"), "原条件不受推演影响")
    print("双构建四路，47 次条件试算；距离差独立于准备和他路，换距与右侧改速分列")

    # 单条已核路线的显式条件。不允许缺要件时取最快路线填空。
    n = 0
    for road, passable, speed, party, terrain in product(
            ("outer", "short"), (False, True, None), (False, True, None), (3, 4, None),
            (ref("TerrainType", "road"), None)):
        state = dict(route=road, terrain=terrain, clear=passable, party=party, same_speed=speed)
        context = dict(scenario_mode="hypothetical", actor=ref("UnitType", "courier"),
                       target=ref("Map", "drill"), at_ms=1512000, state=state)
        status, data = b["evaluate"]("route.travel_ms", context)
        if passable is False or speed is False or party == 3:
            assert status == "inapplicable" and "hypothesis" not in data
        elif None in state.values():
            assert status == "unverified" and state[data["gap"]] is None and "hypothesis" not in data
        else:
            assert status == "ok"
            t = doc["G1", road]["distance"] * 500
            equal(data, {"hypothesis": {"duration": quantity(t, "ms")}}, state)
        n += 1
    print(f"两路通行、同速、整队和地形状态 {n} 次，明确否决与缺证分列")


def windows(b):
    """只重切资格，保留 V1 标签。换窗重判是否及时另验。"""
    with (W / "opportunities.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == len({(r["match"], r["opportunity"]) for r in rows}) == 7
    for all_windows in (False, True):
        margins, answers, by_match = {}, [], {}
        for row in rows:
            key = row["match"] + "/" + row["opportunity"]
            seconds = -int(row["ready_rel_s"]) - int(row["outer_s"])
            margins[key] = seconds * 1000 - (6001 if all_windows or key == "FG-01/A" else 0)
            if margins[key] >= 0:
                answers.append(row["adopt"])
                by_match.setdefault(row["match"], set()).add(row["adopt"])
        observed = [a for a in answers if a != "unknown"]
        games = [v for v in by_match.values() if "yes" in v or "unknown" not in v]
        counts = [observed.count("yes"), len(observed), sum("yes" in v for v in games), len(games)]
        if all_windows:
            assert margins["FG-05/A"] == 999
            assert {k for k,v in margins.items() if v >= 0} == {"FG-02/A","FG-03/A","FG-04/A","FG-05/A"}
            assert b["opportunities"](6001, all_windows=True) == counts == [3,4,3,4]
        else:
            assert margins["FG-05/A"] == 7000
            assert b["opportunities"](6001) == counts == [4,5,3,4]
    print("原标签按资格重切，单窗 4/5、3/4，全域另题 FG-05/A 余 999 毫秒，两项 3/4")


def ferry(b):
    """以原协议和原逐行资料作判断。用每个原是标记的两种极端启动复核新界。"""
    origin = (ROOT / "outputs/design-pilot/kpx-01/source/docs/architecture/cross-match/cases.md")
    agreement = origin.read_text(encoding="utf-8").splitlines()
    assert "采用指在安全时段内经外路启动" in agreement[6] and "允许等时" in agreement[6]
    assert "FG-02/B 反驳“按时出发一定按时到达”" in agreement[29]
    assert "25:12 可动，26:00 交接，42 秒行程，最晚 25:18" in agreement[31]
    with (W / "opportunities.csv").open(encoding="utf-8-sig",newline="") as stream:
        raw = {r["match"]+"/"+r["opportunity"]:r for r in csv.DictReader(stream)}
    rows = {}
    for line in agreement:
        if line.startswith("| FG-"):
            k,begin,duration,margin,adopt,arrival,reason = [v.strip() for v in line.strip("|").split("|")]
            k = k.replace(" ","")
            left = int(begin.replace("−","-")) * 1000
            right = -int(duration) * 1000
            old = {"是":"yes","否":"no","未知":"unknown"}[adopt]
            assert k not in rows and right-left==int(margin)*1000
            rows[k] = (left,right,old)
            r = raw[k]
            equal((r["study"],r["build"],int(r["ready_rel_s"])*1000,-int(r["outer_s"])*1000,r["adopt"]),
                  ("R-FERRY","G1",left,right,old),k)
            assert r["arrive_rel_s"] == ("" if arrival=="未观测" else str(int(arrival.replace("−","-"))))
    assert len(raw)==len(rows)==7
    key = "FG-02/B"
    assert rows[key]==(-46000,-42000,"yes") and raw[key]["reason"]=="interrupted"
    # 这里只试可能解释，不把得到的点或停顿写作观测。无时段协议时三个解均可能。
    for when,pause,valid in ((-43000,4000,True),(-42000,3000,True),(-41000,2000,False)):
        assert when+42000+pause==int(raw[key]["arrive_rel_s"])*1000==3000
        assert (-46000<=when<=-42000)==valid
    call = b["ferry"]
    def check_result(extra=0,targets=None,evidence=True,exact=None):
        result = call(extra,targets,evidence=evidence,exact=exact)
        assert set(result["windows"])==set(rows)
        retained = {"frozen":{},"timely":{}}
        for k,(left,right,old) in rows.items():
            latest = right - (extra if targets is None or k in targets else 0)
            permitted = evidence if type(evidence) is bool else evidence.get(k,True)
            category = old if permitted else "unknown"
            ok = left<=latest
            current = result["windows"][k]
            equal([current[x] for x in ("ready_ms","latest_ms","eligible")],[left,latest,ok],(k,extra))
            equal([current[x] for x in ("label","exact_ms","old_latest_ms")],
                  [category,(exact or {}).get(k),right],("原口径",k,extra))
            # 原未知没有完整动作轨。原否对更小的区间仍否。原是需要另证启动点。
            if category=="yes":
                starts = [exact[k]] if exact and k in exact else [left,right]
                timings = {s<=latest for s in starts}
                timely = {frozenset([True]):"yes",frozenset([False]):"no"}.get(frozenset(timings),"unknown")
            else:
                timely = category
            for name,value in (("frozen",category),("timely",timely)):
                equal(current[name],value if ok else None,(name,k,extra))
                if ok:
                    retained[name][k] = value
        for name,windows in retained.items():
            games = {}
            for k in windows:
                match = k.split("/")[0]
                choices = {v for uid,v in windows.items() if uid.split("/")[0]==match}
                games[match] = "yes" if "yes" in choices else "no" if choices=={"no"} else "unknown"
            for scope,values in (("windows",windows),("games",games)):
                given = result[name][scope]
                for category in ("yes","no","unknown"):
                    equal(sorted(given[category]),sorted(k for k,v in values.items() if v==category),(name,scope,category))
                yes = sum(v=="yes" for v in values.values())
                no = sum(v=="no" for v in values.values())
                equal(given["known"],yes+no,(name,scope,extra))
                equal(given["bounds"],[yes,len(values)-no,len(values)] if values else None,(name,scope,extra))
        return result
    points = {0,1}
    for start,end,_ in rows.values():
        points.update((end-start-1,end-start,end-start+1))
    n = 0
    for extra,flags in product(sorted(points),product((False,True),repeat=len(rows))):
        selected = {k for k,hit in zip(rows,flags) if hit}
        check_result(extra,selected)
        n += 1
    for extra in (0,1,4000,4001,6001,7000,7001,18000,18001):
        check_result(extra)
        check_result(extra,evidence=False)
        for k in rows:
            check_result(extra,evidence={k:False})
    for start,outcome in ((-43000,"yes"),(-42000,"no")):
        answered = check_result(1,{key},exact={key:start})
        assert answered["windows"][key]["timely"]==outcome
    for impossible in (-41000,-46001,False,-43000.0):
        refused(call,1,{key},exact={key:impossible})
    # 即便新窗失格也验原时点。核准点只用于同任务的相对毫秒坐标。
    historical = check_result(4001,{key},exact={key:-46000})["windows"][key]
    assert historical["label"]=="yes" and historical["timely"] is historical["frozen"] is None
    for name,t in ((key,-41000),("FG-01/A",-46000),("FG-06/A",-46000),("FG-01/B",-46000)):
        refused(call,18001,exact={name:t})
    for evidence in (False,{key:False}):
        refused(call,18001,evidence=evidence,exact={key:-43000})
    for invalid in ([key,key],[key,1],"FG-02/B",["FG-01/B"]):
        refused(call,1,invalid)
    print(f"R-FERRY 按 V1 逐窗与逐局独算，{n} 组适用范围和缩窗端点，另验 81 组证据可用性及 13 组实启")


def qualification(b):
    """核对 E 的教学目录。先核 G1 外路公式和绝对时刻，再看原分类与换窗重判。"""
    e = run_path(str(K / "12E.py"))
    table = [r.strip("|").split("|") for r in (K/"12E.md").read_text(encoding="utf-8").splitlines()
             if r.startswith("|book")]
    assert len(table)==6
    for row,delay in zip(table,(None,0,5999,6000,6001,7001),strict=True):
        name = row[0].split("，")[0]
        x = e["study"](delay,name)
        record = x["rows"]["FG-01/A"]
        travel = 42000+(delay or 0)
        latest = 1560000-travel
        eligible = latest>=1512000
        equal([int(v.replace("−","-")) for v in row[1:5]],
              [int(delay is not None),travel,latest,latest-1512000],name)
        assert row[5:]==(["4/6","3/5","是"] if eligible else ["4/5","3/4","否"])
        assert record["dep66"]["hits"]==int(delay is not None) and record["eligible"] is eligible
        projected = b["fg"](extra_ms=delay or 0)
        for key in ("latest_ms","margin_ms"):
            equal(record[key],projected[key],name)
        assert projected["duration_ms"]==record["travel_ms"]==travel and record["latest_ms"]==latest
        equal([x["adopt"],x["occurrence"]],[[4,6],[3,5]] if eligible else [[4,5],[3,4]],name)
    for ready,remaining in ((1510000,999),(1510999,0),(1511000,-1)):
        result = e["study"](7001,"book7001",ready_ms=ready)
        assert result["rows"]["FG-01/A"]["margin_ms"]==remaining
        equal(result["adopt"],[4,6 if remaining>=0 else 5],ready)
    points = (0,1,3999,4000,4001,5000,5001,5999,6000,6001,7000,7001,8000,8001,13000,13001,18000,18001)
    n = 0
    for full,extra,start in product((True,False),points,(None,-43000,-42000,"缺协议")):
        exact = {"FG-02/B":start} if type(start) is int else {}
        allowed = start!="缺协议"
        left = b["ferry"](extra,None if full else {"FG-01/A"},evidence=allowed,exact=exact)
        right = e["rejudge"](extra,all_windows=full,protocol=allowed,exact=exact)
        for k,x in left["windows"].items():
            y = right["rows"][k]
            equal([x["eligible"],x["timely"],x["label"]],[y["eligible"],y["timely"],y["original"]],k)
            if x["eligible"]:
                assert y["window"] == [x["ready_ms"],x["latest_ms"]]
                for tag,bound in (("frozen","old_latest_ms"),("revised","latest_ms")):
                    equal(y["reads"][tag]["window"],[x["ready_ms"],x[bound]+1],(k,tag))
        for method,branch in (("frozen","frozen"),("timely","revised")):
            for scope,ratio in (("windows","adopt"),("games","occurrence")):
                stats = left[method][scope]
                equal([len(stats["yes"]),stats["known"]],right[branch][ratio],(method,scope,extra))
        n += 1
    print(f"B、E 两套资格及分类复核 {n} 组，另逐列核六行绝对时刻和 book7001 三个启动界")


def coverage(b, raw):
    # 根已由本课独立抽样记录给定。按两张原始完整图和一张缺席图枚举席位证据撤回。
    m = raw["map"]
    roots = {"s1": 1, "s2": 2, "s3": 3, "s4": 1}
    n = 0
    for mask in product((False, True), repeat=5):
        data = deepcopy(m["distances"])
        for erase, (name, i) in zip(mask, (("s1",0), ("s1",1), ("s2",0), ("s2",1), ("s3",0))):
            if erase:
                data[name][i] = None
        complete = [weights for i, weights in ((0, 2), (2, 1)) if not any(mask[i:i+2])]
        seen = mask.count(False)
        blocked = int(not mask[3])
        expected = [3, 6, seen, len(complete),
                    str(Fraction(sum(complete), 2*len(complete))) if complete else None,
                    str(Fraction(seen-blocked, seen)) if seen else None,
                    36.0, [], 3]
        for order in (m["sources"], ["s4", *m["sources"]], [*reversed(m["sources"]), "s4"]):
            equal(b["map_stats"](deepcopy(data), order, m["seeds"], m["fingerprints"], roots,
                                 m["spawn_gap"]), expected, (mask, order))
            n += 1
    print(f"两席独立布局，撤证组合和确定复现乱序 {n} 次，空分母未给比率")


def received(f, request, given, expected):
    """验证 F 同题回执及可追依赖，负查也要登记条件。"""
    out, receipt = f["invoke"](deepcopy(request), given)
    key = (request["request"], request["query"], given)
    equal((out["status"],out.get("data")), expected, key)
    if expected[1] is None:
        assert not ({"data","proof","parameters"} & out.keys())
        assert receipt is None
        return None
    deps = f["read66"](request, out, given,receipt=receipt)
    equal((deps["request"],deps["environment"]),(request,given),key)
    for k, expected_item in (("inputs",request["scopes"]), ("selector",request["query"]),
                             ("proof",out["proof"]), ("anchor",request["ref"]),
                             ("parameters",out.get("parameters",{})), ("epoch",request["epoch"])):
        equal(deps[k],expected_item,(k,key))
    return deps


def entries(a,f):
    w = read(W / "requests.json")[0]["request"]
    outside = ref("GameRule","outer1")
    group = {"转运":[ref("Technology","goal"),ref("UnitType","goal")],
             "海岸":[ref("Map","coast1"),ref("Map","coast2")],
             "弓手":[ref("UnitType","archer")], "箭楼":[ref("BuildingType","target")]}
    for t in ("外路","outer","外路 ","外圈"):
        group[t] = [outside]
        entry = dict(w,return_to=None,query=dict(w["query"],term=t))
        for g in ("","alias_revoked"):
            o = f["reply"](entry,g)
            if g and t=="外圈":
                assert o["status"]=="unavailable" and "data" not in o
                continue
            assert o["status"]=="ok" and o["data"]["facts"]["rule"] == outside
            equal(o["data"]["derived"]["duration"],quantity(42000,"ms"),(t,g))
    for term,rs in group.items():
        q = dict(mode="search",term=term,type=None,examples=False)
        search = dict(w,return_to=None,ref=None,query=q)
        equal(a["search"]("G1",term),rs,term)
        answer = "choose_identity" if len(rs)>1 else "ok"
        received(f,search,"",(answer,{"facts":{"candidates":rs}}))
        for member in rs:
            q = dict(mode="entry",term=term,type=member["kind"],field="definition",examples=False)
            entry = dict(w,return_to=None,ref=member,query=q)
            expected = a["definition"]("G1",term,member)
            facts = expected[1]["facts"]
            assert facts["name"] and facts["meaning"] and facts["code"]
            modes = ["standard","custom"] if term=="海岸" else ["standard"]
            equal(facts["modes"],modes,(term,member))
            deps = received(f,entry,"",expected)
            assert any(path.startswith("/data/facts/modes") for p in deps["proof"] for path in p["supports"])
    pair = f["term_pair_request"]()
    received(f,pair,"",a["parallel_terms"]())
    kinds = set(a["registry"]().values())
    assert len(kinds)==110
    for kind in sorted(kinds):
        q = dict(mode="search",term="斥候",type=kind,examples=False)
        r = dict(w,return_to=None,ref=None,scopes=pair["scopes"][1:],query=q)
        approved = {"Technology":[ref("Technology","t1")],"UnitType":[ref("UnitType","u2")]}.get(kind,[])
        equal(a["search"]("G2","斥候",kind),approved,kind)
        scan = received(f,r,"",("ok",{"facts":{"candidates":approved}}))
        assert scan["hits"] == len(approved)
    r = f["map_request"](mode="custom")
    for kind in (None,"Map","GameRule"):
        lookup = dict(r,ref=None,query=dict(mode="search",term="外圈",type=kind,examples=False))
        equal(a["search"]("G1","外圈",kind,mode="custom"),[],"模式")
        scan = received(f,lookup,"",("ok",{"facts":{"candidates":[]}}))
        assert scan["hits"] == 0
    for term,given in (("斥候",""),("斥候","alias_revoked"),("先遣","alias_revoked")):
        new = ref("UnitType","u2")
        q = dict(mode="entry",term=term,type="UnitType",field="definition",examples=False)
        request = dict(w,return_to=None,scopes=pair["scopes"][1:],ref=new,query=q)
        target = ("unavailable",None) if given and term=="斥候" else a["definition"]("G2",term,new)
        received(f,request,given,target)
    both = a["origin"]()["units"]
    both["edges"].clear()
    received(f,pair,"mapping_missing",a["parallel_terms"](both))
    distance = read(W / "requests.json")[1]["request"]
    for lost, keep, delta, current in (("left","right",35,100),("right","left",30,84)):
        for request in (pair,distance):
            received(f,request,"revoke_"+lost,("unavailable",None))
        gap = lost+"_missing"
        received(f,pair,gap,("unverified",{"facts":{"names":["斥候","先遣"],keep:quantity(delta,"hp")},
                                           "gap":"profile"}))
        received(f,distance,gap,("unverified",{"facts":{keep:quantity(current,"illustrative_distance")},
                                               "gap":gap}))
    # 邻接 F52 的规则供给，按返回键检验原词、原选项和旧返回键失效。完整导航由 EF 检查。
    sample = list(f["case_messages"]("外圈"))
    replies = [f["reply"](i["request"],i["given"]) for i in sample]
    ok = ["ok"]*4
    equal([r["status"] for r in replies],ok+["unavailable"]*2+ok+["refresh_scope"],"案例取用")
    for i in (0,6):
        found, opened, play, back = replies[i:i+4]
        assert found["data"]["facts"]["candidates"] == [outside]
        anchor = sample[i+1]["request"]["return_to"]
        assert anchor["query"]=="外圈" and anchor["filters"]=={"type":None} and anchor["ref"]==outside
        assert opened["data"]["cases"] == [play["ref"]]
        assert play["data"]["facts"]["rule"] == outside
        assert play["data"]["facts"]["window"]=="FG-01/A" and play["data"]["facts"]["at_ms"]==1512000
        assert opened["return_key"] and opened["return_key"]==play["return_key"]==back["return_key"]
        equal((back["scopes"],back["data"]),(opened["scopes"],opened["data"]),"原位")
    assert replies[1]["return_key"] != replies[7]["return_key"]
    print("别名与原码、110 类限词、两类同名词的查选和模式、跨版两端、非空案例与原位失效经 F 复核")


def mode_requests(f, member, mode, term="海岸", back="coast"):
    r = f["map_request"](member["id"],mode)
    entry = dict(mode="entry",field="definition",examples=False,type="Map",term=term)
    query = dict(mode="search",examples=False,type="Map",term=term)
    where = dict(f["comeback"]("wiki",member),query=back,filters={"type":"Map"},field="definition")
    return (dict(r,query=query,ref=None),dict(r,query=entry,return_to=where),
            dict(r,return_to=dict(where,field="map.options")))


def mode_reads(scan,member,word,raw,mode):
    """沿调用实际选用的词录、词条和返回条件反向核对，不从公开文字认定是哪一行。"""
    index, = [i for i,row in enumerate(raw["vocabulary"])
              if row[:3]==["G1",member["kind"],member["id"]]]
    vocab = "/vocabulary/"+str(index)
    locator = "/words/G1/"+str(word)
    for use in scan["uses"]:
        events = scan["events"][use["start"]:use["end"]]
        found = False
        for e in events:
            if e["op"]=="search":
                hit, = [item for item in e["decision"]["selected"] if item["ref"]==member]
                equal((hit["word"],hit["vocabulary"]),(locator,vocab),(mode,member))
                assert hit["match"]=={"coast":"code","海岸":"current",None:"registration"}[e["selector"]["term"]]
                equal(e["reads"][vocab]["value"],raw["vocabulary"][index],vocab)
            elif e["op"] in ("definition","map_query"):
                equal(e["decision"]["word"],locator,(mode,member))
            else:
                continue
            found = True
            if e["op"]=="map_query":
                maps = "/maps/"+member["id"]
                assert e["selector"]["setting"]["mode"]==mode
                record = raw["maps"][member["id"]]
                equal(e["reads"][maps]["value"],record,maps)
                expected = [maps+"/profiles/"+str(i) for i,row in enumerate(record["profiles"])
                            if row[1]==mode and row[2]<=2<=row[3]]
                equal(e["decision"]["profiles"],expected,maps)
            else:
                assert e["selector"]["mode"]==mode
            equal(e["reads"][locator]["value"],raw["words"]["G1"][word],locator)
        assert found,use


def mode_cases(a,f):
    """两个模板分别改变词条登记，保持另一模板及两个模式的选项不变。"""
    source = read(K/"12A-origin.json")
    pack = f["lesson"]("A")
    original = pack["name_fixture"]
    queried = calls = valid = 0
    key = ("code","name","meaning","modes")
    def fixture(given=""):
        return deepcopy(raw)
    def variant(row):
        standard = dict(row,modes=["standard"],meaning="标准场")
        custom = dict(row,modes=["custom"],meaning="自定义场")
        s,t = standard,custom
        # 预列本侧在替换区中的相对位置，None 表示没有可签行。
        yield [row],(0,0)
        yield [dict(row,modes=["custom","standard"])],(0,0)
        yield [s,t],(0,1)
        yield [t,s],(1,0)
        yield [s],(0,None)
        yield [t],(None,0)
        yield [s,s,t],(None,2)
        yield [s,t,t],(0,None)
        yield [s,row],(None,1)
        yield [row,t],(0,None)
        yield [],(None,None)
        for rev in (True,1.0,"1",None,0,2):
            yield [dict(row,revision=rev,meaning="异版"),s,t],(1,2)
        for modes in ("standard",None,[],["custom","custom"],["standard","event"],
                      {"standard":True},[True],["standard",{}]):
            yield [dict(row,modes=modes,meaning="模式不合"),s,t],(1,2)
        for wrong in (dict(s,code="coastX"),dict(s,name="错名"),dict(s,meaning=None),
                      dict(s,meaning=" "),{k:v for k,v in s.items() if k!="meaning"}):
            yield [wrong,t],(None,1)
            yield [wrong,s,t],(None,2)
        yield [dict(row,kind="UnitType",meaning="同号错类"),s,t],(1,2)
        yield [dict(row,id="coast9",meaning="同名异号"),t,s],(2,1)

    try:
        pack["name_fixture"] = fixture
        for code,first in (("coast1",5),("coast2",6)):
            target = ref("Map",code)
            untouched = ref("Map","coast1" if code=="coast2" else "coast2")
            item = source["words"]["G1"][first]
            assert item["id"]==code
            for lines,expected in variant(item):
                raw = deepcopy(source)
                raw["words"]["G1"][first:first+1] = deepcopy(lines)
                # 名册和词条排序独立，不能把词条下标复用为登记下标。
                raw["vocabulary"].reverse()
                for offset,mode in zip(expected,("standard","custom")):
                    questions = mode_requests(f,target,mode)
                    candidates = [untouched] if offset is None else [ref("Map","coast1"),ref("Map","coast2")]
                    equal(a["search"]("G1","海岸","Map",raw=raw,mode=mode),candidates,(code,mode,lines))
                    entry = ("unavailable",None)
                    if offset is not None:
                        facts = {k:lines[offset][k] for k in key}
                        entry = ("ok",{"facts":facts})
                    equal(a["definition"]("G1","coast",target,mode=mode,raw=raw),entry,(code,mode,lines))
                    setting = questions[2]["query"]["setting"]
                    options = a["map_query"](target,setting,raw=raw)
                    if offset is None:
                        equal(options,entry,(code,mode,"未登记不读配置"))
                    else:
                        names = {("coast1","standard"):["small","wide"],("coast1","custom"):["c1"],
                                 ("coast2","standard"):["small"],("coast2","custom"):["c2"]}[code,mode]
                        equal([z["option"] for z in options[1]["facts"]["options"]],names,(code,mode))
                        valid += 1
                    search = ("choose_identity" if len(candidates)>1 else "ok",{"facts":{"candidates":candidates}})
                    for q,want in zip(questions,(search,entry,options)):
                        log = received(f,q,"",want)
                        calls += 1
                        if offset is None:
                            assert bool(log)==(q==questions[0])
                            continue
                        word = first+offset
                        scan = log["name_scan"]
                        mode_reads(scan,target,word,raw,mode)
                        method = q["query"].get("field")
                        if method:
                            equal([x["consumer"] for x in scan["uses"]],["entry","return_to",method],mode)
                            proof, = log["proof"]
                            loc = "/maps/"+code if method=="map.options" else "/words/G1/"+str(word)
                            equal(proof["locator"],loc,(code,mode))
                    queried += 1
    finally:
        pack["name_fixture"] = original
    print(f"双模板分模式逐行复核 {queried} 组，可信 {valid} 组，连同原位经 F 读三口 {calls} 次")


def word_reissue(a,f):
    """逐个按当次位置取 9+4 个词条。换序、新增错误修订和撤下真行时，不许指向别的词义。"""
    original = read(K/"12A-origin.json")
    pack = f["lesson"]("A")
    saved = pack["name_fixture"]
    count = 0
    def fixture(given=""):
        return deepcopy(raw)
    try:
        pack["name_fixture"] = fixture
        for build,rows in original["words"].items():
            for index,row in enumerate(rows):
                term,kind,uid,code = (row[k] for k in ("name","kind","id","code"))
                anchor = ref(kind,uid)
                q = f["name_entry"](term)
                q.update(scopes=[f["scope"](int(build[-1]))],ref=anchor)
                q["query"]["type"] = kind
                q["return_to"].update(ref=anchor,query=code,filters={"type":kind})
                raw = deepcopy(original)
                expect = {"facts":{k:row[k] for k in ("name","code","meaning","modes")}}
                x,t = f["invoke"](q)
                equal((x["status"],x["data"]),("ok",expect),q)
                view = f["position66"](q,x,receipt=t)
                mark = f["frozen"](q,"class",view)
                ptr = "/words/"+build+"/"+str(index)
                equal(x["proof"][0]["locator"],ptr,q)
                # 取到相同实义但来源行已移动。旧答的来源位置不能跟着新名册移动。
                bad = dict(row,revision=True,meaning="错修订")
                raw["words"][build].insert(index,bad)
                y,t2 = f["invoke"](q)
                equal(y["data"],expect,q)
                fresh = f["position66"](q,y,receipt=t2)
                assert fresh!=view
                equal(y["proof"][0]["locator"],"/words/"+build+"/"+str(index+1),q)
                equal(f["reopen"](mark,q,"class",fresh)["status"],"refresh_scope",q)
                assert f["position66"](q,x,receipt=t)==view
                refused(f["read66"],q,y,receipt=t)
                for rev in (True,1.0,"1"):
                    received(f,dict(q,ref=dict(anchor,revision=rev)),"",("invalid_request",None))
                received(f,dict(q,ref=dict(anchor,revision=2)),"",("unavailable",None))
                raw["words"][build].pop(index+1)
                other = "G2" if build=="G1" else "G1"
                raw["words"][other].append(deepcopy(row))
                received(f,q,"",("unavailable",None))
                equal(f["reopen"](mark,q,"class",view)["status"],"unavailable",q)
                raw = deepcopy(original)
                restored = received(f,q,"",("ok",expect))
                equal({k:v for k,v in restored["name_scan"].items() if k!="conditions"},view["material"],q)
                assert f["reopen"](mark,q,"class",view)==dict(status="ok",return_to=q["return_to"])
                received(f,q,f["REVOKE"],("unavailable",None))
                equal(f["reopen"](mark,q,"class",view,f["REVOKE"])["status"],"unavailable",q)
                # 原码有证但未获该语言的正式译词。不能沿用中文释义。
                direct = a["definition"](build,code,anchor,language="en",raw=raw)
                partial = dict(facts=dict(code=code,modes=row["modes"]),gap="language")
                equal(direct,("unverified",partial),q)
                for reason in ("missing","duplicate","language"):
                    test = deepcopy(raw)
                    roster = test["vocabulary"]
                    chosen, = [r for r in roster if r[:3]==[build,kind,uid]]
                    if reason=="missing":
                        roster.remove(chosen)
                    elif reason=="duplicate":
                        roster.append(deepcopy(chosen))
                    else:
                        chosen[4] = "xx"
                    equal(a["definition"](build,code,anchor,raw=test),("unavailable",None),(q,reason))
                count += 1
    finally:
        pack["name_fixture"] = saved
    print(f"两构建逐项点读 {count} 个词条，重排行号与回位、名册、错版、错侧、权限和语言缺口")


def alias_modes(a,f):
    """现名、原码和获准别名分别落在词条入口或来处。另一模式的凭据不能借给当前行。"""
    original = read(K/"12A-origin.json")
    pack = f["lesson"]("A")
    saved = pack["name_fixture"]
    n = ok = 0
    try:
        pack["name_fixture"] = lambda given="":deepcopy(raw)
        for build,alias,index in (("G1","外圈",3),("G2","斥候",3)):
            row = original["words"][build][index]
            term,code,kind = (row[k] for k in ("name","code","kind"))
            member = ref(kind,row["id"])
            expected = {"facts":{k:row[k] for k in ("name","code","meaning","modes")}}
            for first,links in product((0,1),(row["aliases"],[],row["aliases"][0],["/aliases/99"])):
                raw = deepcopy(original)
                other = dict(row,meaning="另一模式",modes=["custom"])
                replacement = [other]
                replacement.insert(first,dict(row,aliases=links))
                raw["words"][build][index:index+1] = replacement
                # 即使旧侧也在两个模式有同名词，G2 追读的前件须来自标准。
                if build=="G2":
                    earlier = raw["words"]["G1"][2]
                    raw["words"]["G1"].insert(2,dict(earlier,modes=["custom"],meaning="另一模式"))
                for typed,back,state in product((term,code,alias),(term,code,alias),("","alias_revoked")):
                    allowed = not state and links==row["aliases"]
                    q = f["name_entry"](typed)
                    q.update(ref=member,scopes=[f["scope"](int(build[-1]))])
                    q["query"]["type"] = kind
                    q["return_to"].update(ref=member,query=back,filters={"type":kind})
                    target = ("ok",expected) if alias not in (typed,back) or allowed else ("unavailable",None)
                    log = received(f,q,state,target)
                    n += 1
                    if not log:
                        continue
                    ok += 1
                    ptr = "/words/"+build+"/"+str(index+first)
                    assert log["proof"][0]["locator"]==ptr
                    scan = log["name_scan"]
                    for use in scan["uses"]:
                        text = back if use["consumer"]=="return_to" else typed
                        events = scan["events"][use["start"]:use["end"]]
                        found, = [e for e in events if e["op"]=="search"]
                        chosen, = [e for e in found["decision"]["selected"] if e["ref"]==member]
                        equal((chosen["word"],chosen["match"]),(ptr,{term:"current",code:"code",alias:"alias"}[text]),state)
                        if build=="G2":
                            traced = any("/units/titleProof" in e["reads"] for e in events)
                            assert traced==(text==alias)
                            if traced:
                                assert "/words/G1/3" in found["reads"] and "/words/G1/2" not in found["reads"]
    finally:
        pack["name_fixture"] = saved
    print(f"别名和原位两侧各选原码、本名或别名，交叉模式、凭据及撤回 {n} 次，实读 {ok} 次")


def map_reuse(a,f):
    """词条和配置都要依赖当前的合法登记，既不能改读默认表，也不能从同名对象借值。"""
    target = ref("Map","coast1")
    full = f["map_request"]()
    standard = dict(facts=dict(options=[
        dict(option="small",width=80,height=80,food=quantity(100,"food")),
        dict(option="wide",width=96,height=80,food=quantity(160,"food"))]))
    custom = f["map_request"](mode="custom")
    option = dict(option="c1",width=72,height=72,food=quantity(0,"food"))
    narrow = dict(facts=dict(options=[option]))
    for control in sorted(a["NAME_CASES"])+["alias_revoked","hidden_tech","rename_G2"]:
        for q,want in ((full,("choose_identity",standard)),(custom,("ok",narrow))):
            r = received(f,q,control,want)
            assert r["map_scenario"]=="base" and r["name_scan"]["conditions"]==control
    for denied in ("name_typo","map_typo","map_denied"):
        received(f,full,denied,("unavailable",None))
    pack = f["lesson"]("A")
    saved = pack["name_fixture"]
    original = read(K/"12A-origin.json")
    try:
        raw = deepcopy(original)
        pack["name_fixture"] = lambda given="":deepcopy(raw)
        page = dict(full,page_size=1)
        start,t = f["invoke"](page)
        assert start["status"]=="choose_identity" and start["next"]
        old = f["position66"](page,start,receipt=t)
        mark = f["frozen"](page,"class",old)
        more = dict(page,cursor=start["next"])
        second,t2 = f["invoke"](more)
        assert second["status"]=="choose_identity" and second["next"] is None
        options = start["data"]["facts"]["options"]+second["data"]["facts"]["options"]
        equal(options,standard["facts"]["options"],"两页拼回")
        assert f["read66"](more,second,receipt=t2)["name_scan"]["page"]["start"]==1
        received(f,more,"map_denied",("unavailable",None))
        received(f,more,"map_food_missing",("refresh_scope",None))
        # 原词义不变，位置和依据换行，同样需要重取。只有本次修改的食物值才能被展示。
        raw["words"]["G1"].reverse()
        received(f,more,"",("refresh_scope",None))
        changed,k = f["invoke"](page)
        equal(changed["data"],start["data"],"换件同值")
        assert f["reopen"](mark,page,"class",f["position66"](page,changed,receipt=k))["status"]=="refresh_scope"
        raw["maps"]["coast1"]["foodTotal"]["s"] = 101
        received(f,dict(page,cursor=changed["next"]),"",("refresh_scope",None))
        modified = deepcopy(standard)
        modified["facts"]["options"][0]["food"] = quantity(101,"food")
        rec = received(f,full,"",("choose_identity",modified))
        mode_reads(rec["name_scan"],target,3,raw,"standard")
        # 增加另一个模式的同号词义不会成为标准模式的替代品。
        raw["words"]["G1"][3]["modes"] = ["custom"]
        received(f,full,"",("unavailable",None))
        equal(a["map_query"](target,full["query"]["setting"],raw=raw),("unavailable",None),"只登记自定义")
        received(f,custom,"",("ok",narrow))
        raw = deepcopy(original)
        equal(f["position66"](page,start,receipt=t),old,"核原件保存的读证")
        assert f["reopen"](mark,page,"class",old)["status"]=="ok"
    finally:
        pack["name_fixture"] = saved
    print("地图配置两页，换词行、改食物、失去标准登记与恢复，23 种无关词条状态与双模式共 46 次")


def maps(a, f):
    # 将人数区间独立展开成逐项正表，表外人数不许借用邻近人数或另一包默认。
    small = ("small",80,80,100)
    wide = ("wide",96,80,160)
    approved = {
        ("coast1","standard",2):[small,wide], ("coast1","standard",3):[wide],
        ("coast1","standard",4):[wide], ("coast1","custom",2):[("c1",72,72,0)],
        ("coast1","custom",4):[("c4",120,96,240)],
        ("coast2","standard",2):[("small",88,88,120)], ("coast2","custom",2):[("c2",80,72,140)]
    }
    n = 0
    for code,mode,count in product(("coast1","coast2"),("standard","custom"),range(1,6)):
        member = ref("Map",code)
        rows = approved.get((code,mode,count), [])
        for opt in (None,"small","wide","c1","c2","c4"):
            r = f["map_request"](code,mode,count,opt)
            assert r["ref"] == member and r["scopes"][0]["ruleset"] == ref("Ruleset",mode+"1")
            for loss in (False,True):
                given = "map_food_missing" if loss else ""
                options = []
                for label,w,h,amount in rows:
                    if opt not in (None,label):
                        continue
                    item = dict(option=label,width=w,height=h)
                    if not loss:
                        item["food"] = quantity(amount,"food")
                    options.append(item)
                data = {"facts":{"options":options}}
                if loss and options:
                    data["gap"] = "food"
                status = ("inapplicable" if not options else "choose_identity" if len(options) > 1
                          else "unverified" if loss else "ok")
                setting = dict(mode=mode,players=count,option=opt)
                expected = status,data
                equal(a["map_query"](member,setting,given=given or "base"),expected,(code,setting,loss))
                deps = received(f,r,given,expected)
                equal(deps["hits"],len(options),setting)
                if options:
                    entry, = [p for p in deps["proof"] if p["ref"] == ref("Evidence","map-"+code)]
                    assert entry["locator"] == "/maps/"+code
                    equal(sorted(entry["supports"]), sorted(
                          f"/data/facts/options/{i}/{x}" for i,row in enumerate(options) for x in row),setting)
                n += 1
    for mode in ("standard","custom"):
        r = f["map_request"]("coast1",mode,2)
        swapped = deepcopy(r)
        swapped["query"]["setting"]["mode"] = "standard" if mode=="custom" else "custom"
        received(f,swapped,"",("refresh_scope",None))
        received(f,r,"map_denied",("unavailable",None))
        received(f,r,f["RESTORE"],("refresh_scope",None))
        r.update(reader="session-C",epoch=12)
        expected = a["map_query"](r["ref"],r["query"]["setting"])
        received(f,r,f["RESTORE"],expected)
    print(f"海岸两包、两模式、1～5 人、指定及未选尺寸、食物数值与缺证经 A→F 复核 {n} 次，含空查与零值")


def attacks(a,b,f):
    """从原始生命变化与独立的两条伤害通道分别求值。"""
    def column(life,attack,armor):
        return {k:quantity(v,"hp") for k,v in zip(("life","attack","armor"),(life,attack,armor))}
    r = b["comparison_request"]()
    # 此来源没有弓手的登记。即使构建已知，重取授权代次也不能使其成立。
    received(f,dict(r,scopes=f["map_request"](mode="custom")["scopes"]),"",("unavailable",None))
    register = read(K / "12B-stats.json")
    query = r["query"]
    c = query["context"]
    equal(a["search"]("G1","弓手"),[r["ref"]],"攻击者")
    equal(a["search"]("G1","箭楼"),[c["target"]],"目标")
    assert r["ref"] == c["actor"] and c["state"]["age"] == "early"
    assert c["state"]["civilization"] == ref("Civilization","a")
    base = {"unit":column(40,8,1), "building":column(180,5,3)}
    changed = {"unit":column(40,10,1), "building":column(180,7,3)}
    # 先检验同一数据的生效临界。只有原观测时点和生效时点同时吻合才读到这一击。
    for when,effect in product((4999,5000,5001),(4999,5000,5001,None)):
        test = deepcopy(r)
        ctx = test["query"]["context"]
        ctx["at_ms"] = when
        ctx["state"]["effective_ms"] = effect
        status,data = b["compare"](ctx)
        sample = when == effect == 5000
        equal(status,"ok" if sample else "unverified",(when,effect))
        equal({k:data["facts"][k] for k in base},base,"基础属性")
        assert ("sample" in data["facts"]) == sample
        if effect is None:
            assert "hypothesis" not in data and data["gap"]=="effective_ms"
        else:
            upgraded = effect <= when
            normal = 8 + (2 if upgraded else 0) - 3
            damage = (normal + 6-2) * 3 // 2
            equal(data["hypothesis"],dict(changed if upgraded else base,damage=quantity(damage,"hp")),(when,effect))
        received(f,test,"",(status,data))
    for key, value, expected in [("age",None,"unverified"),("age","before","inapplicable"),
                                 ("civilization",None,"unverified"),("civilization",ref("Civilization","b"),"inapplicable")]:
        test = deepcopy(r)
        ctx = test["query"]["context"]
        ctx["state"][key] = value
        status,data = b["compare"](ctx)
        assert status == expected and not ({"facts","hypothesis"} & data.keys())
        received(f,test,"",(status,data))
    observed = {"":("OBS1",5001,5001,104), "stats_early":("OBS1-early",5000,5001,104),
                "stats_wider":("OBS1-late",5002,5003,104), "stats_different_loss":("OBS1-loss",5001,5001,105),
                "stats_missing_bonus":("OBS1",5001,5001,104)}
    absent = ["stats_"+key for key in ("precedes","late","order_missing","cutoff_order_missing","missing_age",
              "missing_civ","no_hit","wrong_seat","wrong_generation","missing_projectile","missing_settlement",
              "other_build","confounded","no_match_grant")]
    for given in [*observed,*absent]:
        status,data = b["compare"](c,given)
        incomplete = given == "stats_missing_bonus"
        expected = "unverified" if incomplete or given in absent else "conflict" if given=="stats_different_loss" else "ok"
        equal(status,expected,given)
        equal({k:data["facts"][k] for k in base},base,given)
        equal(data["hypothesis"],changed if incomplete else dict(changed,damage=quantity(16,"hp")),given)
        if incomplete:
            assert "qualitative_building_bonus" in data["limitations"]
        deps = received(f,r,given,(status,data))
        for item in deps["proof"]:
            record = register
            for part in item["locator"].strip("/").split("/"):
                record = record[part]
            assert record
        if incomplete:
            assert any(i["locator"]=="/teaching/stats-qualitative" for i in deps["proof"])
        hits = [item for item in deps["proof"] if item["track"] == "observed"]
        scan = deps["sample_scan"]
        if given in absent:
            assert "sample" not in data["facts"] and "sample" not in deps and not hits
            if given == "stats_no_match_grant":
                assert scan is None
            else:
                assert scan["hits"] == 0 and scan["source"] is None
        else:
            source,known,until,after = observed[given]
            row = data["facts"]["sample"]
            for field,value in dict(source=source,match="OBS1",seat="P1",at_ms=5000,known_ms=known,
                                    cutoff_ms=until,actor_instance="a17",target_instance="b28",
                                    actor_generation=1,target_generation=2,hit=True,projectile="p4",
                                    settlement="event9",before=quantity(120,"hp"),after=quantity(after,"hp"),
                                    damage=quantity(120-after,"hp")).items():
                equal(row[field],value,(given,field))
            assert b["valid_sample"](row) and not b["valid_sample"](dict(row,after=quantity(103,"hp")))
            assert scan["hits"]==1 and scan["source"]==source and scan["cutoff_ms"]==until
            equal(deps["sample"]["source"],ref("Recording",source),given)
            for k in ("event_seq","known_seq","cutoff_seq","known_ms","cutoff_ms","at_ms"):
                equal(deps["sample"][k],row[k],k)
            assert len(hits)==1 and "/data/facts/sample/damage" in hits[0]["supports"]
            assert "/data/hypothesis/damage" not in hits[0]["supports"]
            root,key = hits[0]["locator"].strip("/").split("/")
            original = register[root][key]
            equal(original["before"]-original["after"],120-after,given)
            for k,v in original.items():
                equal(row[k],quantity(v,"hp") if k in ("before","after") else v,(given,k))
    for given in ("stats_revoked","stats_hit_revoked"):
        received(f,r,given,("unavailable",None))
    received(f,r,f["RESTORE"],("refresh_scope",None))
    received(f,dict(r,reader="session-C",epoch=12),f["RESTORE"],b["compare"](c))
    n = 0
    for known,limit,seq in product(range(4999,5003),range(4999,5003),(0,1,2,3,4,None,True)):
        row = dict(at_ms=5000,known_ms=known,cutoff_ms=limit,event_seq=1,known_seq=seq,cutoff_seq=3)
        valid = type(seq) is int and 0 <= seq
        begin = known > 5000 or (known == 5000 and valid and seq > 1)
        end = known < limit or (known == limit and valid and seq < 3)
        equal(b["visible_sample"](row),begin and end,row)
        n += 1
    print(f"两类对象同域并列，12 组生效时点、4 组时代文明、19 组实伤和缺证，另核 {n} 组发生至读取顺序")


def seats(b):
    sample = read(K / "12B-spawn.json")
    report = b["spawn_report"]
    baseline = report(deepcopy(sample))
    equal(baseline["counts"],[4,1,1],"出生范围")
    equal(baseline["excluded"],["m4"],"错尺寸")
    equal(sorted(row["seed"] for row in baseline["details"].values()),[51,52,53],"抽取的初始根")
    # 第三局保留第一席，独立枚举第二席，第二席在右下角宽高各十格。
    n = 0
    for x,y in product((0,9,10,69,70,79),repeat=2):
        trial = deepcopy(sample)
        m3, = [r for r in trial["observations"] if r["match"]=="m3"]
        m3["seats"]["2"]=[x,y]
        result = report(trial)
        inside = 70<=x<80 and 70<=y<80
        equal(result["counts"],[4+int(inside),1+int(not inside),0],(x,y))
        equal(result["details"]["r3"]["result"]["2"],"inside" if inside else "outside",(x,y))
        n += 1
    for update in (dict(at_ms=False),dict(match="m1"),dict(seats={"1":[0,9],"2":[0,9]}),
                   dict(seed=51),dict(seats={"1":[0,9],"2":[80,79]}),dict(root="r1")):
        trial = deepcopy(sample)
        trial["observations"][2].update(update)
        refused(report,trial)
    trial = deepcopy(sample)
    trial["observations"][2]["at_ms"] = 1
    equal(report(trial)["counts"],[3,0,1],"初始状态以外单列")
    equal(report(sample),baseline,"修复后只认原局")
    print(f"独立坐标题，{n} 组范围端点，异尺寸与非初始时点单列，另拒绝六组同根、坐标及种子错误")


def hand_route(c, open_catalog):
    """用本题双槽的闭式算式断言，避免调用 B 的排列、闭包或算费。"""
    state,now = c["state"],c["at_ms"]
    done = {k["id"] for k in state["completed"]}
    actor = c["actor"] and c["actor"]["id"]
    missing = {k:["A"] for k in "BC" if k in done and "A" not in done}
    deadline = state["deadline_ms"]
    seats = sorted(max(now,x["free_ms"]) for x in state["facilities"])
    choices = {}
    for side in ("ab" if actor is None else actor):
        reasons = ["missing_prerequisite"] if missing else []
        if side=="a" and "D" in done:
            reasons.append("forbidden_D")
        if side=="b" and {"B","C"}<=done:
            reasons.append("exclusive_BC")
        r = choices[side] = {"reasons":reasons}
        if reasons:
            continue
        if side=="b":
            finish = now if "D" in done else seats[0]+45000
            due = {"food":0,"gold":0 if "D" in done else 100}
        else:
            due = {"food":40*("A" not in done)+50*("B" not in done),"gold":60*("C" not in done)}
            # A 占先空的槽。A 若已生效，两个释放点原样保留。
            first = seats[0] + (12000 if "A" not in done else 0)
            tail = [v for k,v in (("C",30000),("B",20000)) if k not in done]
            # 两项都未做时，长项先走。第二槽空得太晚时，同槽串行更早。
            finish = now if not tail else first+sum(tail)
            if len(tail)==len(seats)==2:
                finish = min(finish,max(first+30000,max(first,seats[1])+20000))
        short = {k:max(v-state[k],0) for k,v in due.items()}
        ok = not any(short.values())
        fits = None if deadline is None else finish<=deadline
        r.update(finish_ms=finish, due=due, shortage=short,
                 affordable=ok, within_deadline=fits, feasible=ok and fits is not False)
    viable = [r for r in choices.values() if not r["reasons"]]
    if missing or not viable and (actor or not open_catalog):
        data = {"gap":"completed"}
        if actor is None:
            data["limitations"] = ["actor"]
        public = ("conflict",data)
    elif actor is None:
        data = {"gap":"actor"}
        if not open_catalog and viable and not any(r["feasible"] for r in viable):
            h = data["hypothesis"] = {"feasible":False}
            for k in ("within_deadline","affordable"):
                if all(r[k] is False for r in viable):
                    h[k] = False
        public = ("unverified",data)
    else:
        r, = viable
        h = dict(feasible=r["feasible"])
        if r["affordable"]:
            h.update(route="B+C" if actor=="a" else "D",finish=quantity(r["finish_ms"]-now,"ms"))
        else:
            short = [quantity(r["shortage"][k],k) for k in ("food","gold") if r["shortage"][k]]
            h["shortage"] = short[0] if len(short)==1 else short
            if r["within_deadline"] is False:
                h["within_deadline"] = False
        public = ("ok",{"hypothesis":h})
    return public,missing,choices


def route_challenges(ports):
    # 各种完成集，另查完成、钱、绝对时点、第二槽与截止的联合变化。
    probes = [("".join(k for k,v in zip("ABCD",mask) if v),0,45000,90,60,0)
              for mask in product((False,True),repeat=4)]
    probes += [("",t,d,90,100,0) for t,d in
               ((3000,45000),(3001,45000),(0,41999),(0,42000),(0,45000),(1,45000),(3001,None))]
    probes += [("",3001,limit,food,gold,0) for limit in (45000,48001,None)
               for food,gold in ((89,59),(89,100),(90,60),(0,0))]
    # 保留独立否定或只能否定综合可行性的交叉情形，另验已生效 A 解除共同超时。
    probes += [("",3000,45000,89,100,0),("",3000,45000,89,99,0),("",3001,45000,89,99,0),
               ("",3001,None,89,99,0),("A",3001,45000,50,60,0),("",3000,44999,90,100,0)]
    probes += [("A",5000,34999,49,60,0),("AB",5000,35000,0,60,0),("AC",5000,24999,50,0,0),
               ("ABC",5000,5000,0,0,0),("ABC",5000,4999,0,0,0),("D",5000,4999,0,0,0),
               ("AB",3000,32999,0,99,0),("AC",3000,23000,49,100,0),("ABD",5000,5000,0,0,0)]
    probes += [("",0,45000,90,100,free) for free in (25000,25001,90000,None)]
    for values,(case,actor),g in product(probes,(("t1","a"),("t2","b"),("t3",None)),("","route_open")):
        done,now,due,food,gold,free = values
        req = deepcopy(ports[case]["request"])
        c = req["query"]["context"]
        c["at_ms"] = now
        s = c["state"]
        s.update(completed=[ref("Technology",k) for k in reversed(done)],deadline_ms=due,food=food,gold=gold)
        if free is None:
            s["facilities"].pop()
        else:
            s["facilities"][-1]["free_ms"]=free
        yield (case,g,values),req,g


def route_details(b,f,ports):
    """把排除、共同先修、每条余缺和实际消费者分别核至原件。"""
    book = read(K/"12B-route.json")["teaching"]
    raw = read(W/"vectors.json")["tech"]
    costs = {k:raw[k] for k in ("D","food","gold","work_s")}
    totals = {"ok":0,"conflict":0,"unverified":0}
    excluded = planned = veto = 0
    for key,q,g in route_challenges(ports):
        c = q["query"]["context"]
        public,missing,choices = hand_route(c,bool(g))
        status,data,scan = b["route_with_scan"](deepcopy(c),g)
        equal((status,data),public,key)
        if not g:
            equal(b["evaluate"]("research.route",deepcopy(c)),public,key)
        row = received(f,q,g,public)
        equal(row["route_scan"],scan,key)
        done = [x["id"] for x in c["state"]["completed"]]
        checked = {k:(["A"] if k in "BC" else []) for k in done}
        exhaustive = c["actor"] is not None or not g
        for k,v in {"selector":c,"conditions":g,"completed":done,"common_missing":missing,
                    "common_checked":checked,"exhaustive":exhaustive,"catalog_complete":not g,
                    "membership":{"selected":list(choices),"available":["a","b"]}}.items():
            equal(scan[k],v,(key,k))
        assert set(scan["candidates"])==set(choices)
        wanted = {"route-open" if g else "route-catalog":["membership"],"tech-common":["completed"]}
        winners = []
        for side,truth in choices.items():
            r = scan["candidates"][side]
            for k,v in truth.items():
                equal(r[k],v,(key,side,k))
            prefix = "candidates/"+side+"/"
            wanted["tech-"+side] = [prefix+"restrictions"]
            wanted["tech-common"].append(prefix+"effective")
            if truth["reasons"]:
                assert not {"timeline","finish_ms","due","feasible","goal"} & r.keys()
                excluded += 1
                continue
            planned += 1
            winners.append(side)
            wanted["tech-common"].append(prefix+"closure")
            wanted["route-"+side] = [prefix+"goal"]
            wanted.setdefault("slots",[]).extend([prefix+"timing",prefix+"payment"])
            wanted.setdefault("work-cost",[]).append(prefix+"timing_and_due")
            now = c["at_ms"]
            clocks = {seat["slot"]:max(now,seat["free_ms"]) for seat in c["state"]["facilities"]}
            done_at = dict.fromkeys(done,now)
            todo = set("ABC" if side=="a" else "D") - set(done)
            equal(sorted(r["missing"]),sorted(todo),key)
            jobs = {"A":[12000,40,0],"B":[20000,50,0],"C":[30000,0,60],"D":[45000,0,100]}
            equal(r["jobs"],{k:jobs[k] for k in todo},key)
            for task,slot,start,end in r["timeline"]:
                assert task in todo and start>=clocks[slot]
                if task in "BC":
                    assert start>=done_at["A"]
                assert end-start=={"A":12000,"B":20000,"C":30000,"D":45000}[task]
                todo.remove(task)
                done_at[task] = clocks[slot] = end
            assert not todo and max(done_at.values(),default=now)==truth["finish_ms"]
        decision = scan["decision"]
        equal(decision["compatible"],winners,key)
        equal(decision["excluded"],sorted(set(choices)-set(winners)),key)
        if status!="conflict":
            for k in ("affordable","feasible","within_deadline"):
                votes = {choices[v][k] for v in winners}
                equal(decision[k],votes.pop() if exhaustive and len(votes)==1 else None,(key,k))
        totals[status] += 1
        veto += status=="unverified" and "hypothesis" in data
        assert set(scan["reads"])==set(wanted),(key,scan["reads"].keys(),wanted)
        for uid,consumers in wanted.items():
            record = scan["reads"][uid]
            equal(sorted(record["fields"]),sorted(record["value"]),key)
            equal(sorted(b["route_dependents"](scan,uid,record["fields"])),sorted(consumers),key)
            equal(b["route_dependents"](scan,uid,["expected"]),[],key)
            vector = uid=="work-cost"
            path = W/"vectors.json" if vector else K/"12B-route.json"
            locator = "/tech" if vector else "/teaching/"+uid
            equal((record["ref"],record["locator"],record["file"],record["value"],sorted(record["consumers"])),
                  (ref("Evidence",uid),locator,str(path.relative_to(ROOT)),costs if vector else book[uid],
                   sorted(consumers)),(key,uid))
        # 无可公开的结果时只保留内部查验。公开的依据须能回到本次读取。
        supports = scan["supports"]
        if "hypothesis" not in data:
            equal((supports,row["proof"],row["parameters"]),({},[],{}),key)
        else:
            assert set(supports)<=set(wanted)
            exp = (set(wanted)-{"work-cost"} if not c["actor"]
                   else {"tech-"+winners[0],"route-"+winners[0],"slots"})
            assert set(supports)==exp and len(row["proof"])==len(exp)
            paths = []
            for k,v in data["hypothesis"].items():
                base = "/data/hypothesis/"+k
                paths.extend([base+"/"+str(i) for i in range(len(v))] if isinstance(v,list) else [base])
            equal(row["parameters"],{p:["/query/context","/ref"] for p in paths},key)
            for proof in row["proof"]:
                uid = proof["ref"]["id"]
                assert proof["locator"]==scan["reads"][uid]["locator"]
                equal(proof["supports"],["/data/"+p for p in supports[uid]],key)
                assert set(proof["supports"])<=set(paths)
    print(f"原题变参 {sum(totals.values())} 组 {totals}，其中 {veto} 组缺文明但能否定，"
          f"核实排除 {excluded} 支、相容排程 {planned} 支、原值和各次实际读边")


def sides(f,b,ports):
    """从原请求先核五个求值领域的本侧身份，再核多侧调换与整批原答。"""
    origin = read(K / "12A-origin.json")["words"]
    cases = [deepcopy(ports[k]["request"]) for k in ("t1","h1")]
    cases += [read(K / "resume.json")["request"], b["comparison_request"]()]
    for route in ("outer","short"):
        query = dict(mode="evaluate",field="route.travel_ms",
                     context=dict(scenario_mode="hypothetical",actor=ref("UnitType","courier"),
                                  target=ref("Map","drill"),at_ms=1512000,
                                  state=dict(route=route,terrain=ref("TerrainType","road"),
                                             clear=True,party=4,same_speed=True)))
        cases.append(dict(cases[1],request="travel1",ref=ref("GameRule",route+"1"),query=query))
    approved = [(v["kind"],v["id"],v["revision"],side,mode)
                for side,rows in origin.items() for v in rows for mode in v["modes"]]
    blank = dict.fromkeys(("build","ruleset","data","event","config_sha256"))
    sources = (cases[0]["scopes"][0],ports["s2"]["request"]["scopes"][0],f["map_scope"]())
    equal([s["source"]["id"] for s in sources],["layout1","layout2","layoutC1"],"登记簿")
    n = 0
    for r in cases:
        target = r["ref"]
        equal([(s,m) for k,i,v,s,m in approved if
               (k,i,v)==(target["kind"],target["id"],target["revision"])],
              [("G1","standard")],target)
        first,original = f["invoke"](r)
        assert first["status"]=="ok" and original is not None
        for source,unknown,epoch in product(sources,(False,True),(6,7)):
            left = deepcopy(source)
            if unknown:
                left.update(blank)
            q = dict(deepcopy(r),epoch=epoch,scopes=[left])
            given = (source==sources[0])
            restored = dict(q,epoch=9,reader="session-B")
            for env in ("expired_rights",f["REVOKE"],"revoke_left"):
                received(f,q,env,("unavailable",None))
            received(f,dict(q,ref=dict(target,revision=2)),"",("unavailable",None))
            inner = deepcopy(q)
            inner["query"]["context"]["actor"]["revision"]=2
            received(f,inner,"",("unavailable",None))
            for request,env in ((q,""),(q,f["RECOVER"]),(restored,f["RECOVER"])):
                if not given:
                    received(f,request,env,("unavailable",None))
                elif request is q and (epoch==6 or env):
                    received(f,request,env,("refresh_scope",None))
                elif unknown:
                    d = received(f,request,env,("build_required",{"gap":"build"}))
                    assert not d.get("route_scan") and not d.get("sample_scan") and not d["proof"]
                else:
                    received(f,request,env,("ok",first["data"]))
            n += 1
    # 两侧只要一侧的来源证不再覆盖指定成员，就不能靠缺版或过期回显原题。
    count = 0
    for r in (ports["d1"]["request"],f["term_pair_request"](),read(W/"requests.json")[1]["request"]):
        for side,other,unknown,epoch in product((0,1),(False,True),(False,True),(6,7)):
            q = deepcopy(r)
            q["epoch"] = epoch
            q["scopes"][side] = deepcopy(sources[2 if other else 1-side])
            if unknown:
                q["scopes"][side].update(blank)
            received(f,q,"",("unavailable",None))
            count += 1
    print(f"按 A 原登记核五类六题的域、版、修订、撤回和重授 {n} 组，双侧互换或改为自定义 {count} 组")


def originals(f):
    checks = []
    for entry in read(W / "requests.json"):
        checks.append((entry["request"],"",entry["success"]))
        for name in ("degrade","deny","recover"):
            variant = entry[name]
            checks.append((variant.get("request",entry["request"]),variant["given"],variant["expect"]))
    for entry in read(W / "ports.json"):
        checks.append((entry["request"],entry["given"],entry["expect"]))
    data = proofs = 0
    for r,g,out in checks:
        actual,ticket = f["invoke"](deepcopy(r),g)
        equal(actual,out,(r["request"],g))
        if "data" in out:
            row = f["read66"](r,actual,g,receipt=ticket)
            equal((row["request"],row["proof"],row["inputs"]),(r,out["proof"],out["scopes"]),g)
            data += 1
            proofs += len(row["proof"])
        else:
            assert ticket is None
    equal([len(checks),data,proofs],[54,46,133],"原件题、可读记录和依据数")
    print("W 的 24＋30 个响应与原件逐字段相符，46 份有数据并可取回 133 条可见依据，无数据不发凭据")


def historical(f,b,ports):
    """换当前组合不连带取消历史组合。两侧分别保留指针与显式范围。"""
    single = [ports[k]["request"] for k in ("t1","t3","h1")]
    single.extend([b["comparison_request"](),read(K/"resume.json")["request"],f["map_request"]()])
    dual = [ports["d1"]["request"],f["term_pair_request"](),read(W/"requests.json")[1]["request"]]
    count = 0
    for r in single + dual:
        base = f["reply"](r)
        assert base["status"] in ("ok","unverified","choose_identity")
        for mask in product((False,True),repeat=len(r["scopes"])):
            for epoch,g in product((6,7),("","current_changed","right_changed","history_denied",
                                            "revoke_right","revoke_left","expired_rights")):
                q = dict(deepcopy(r),epoch=epoch)
                for scope,history in zip(q["scopes"],mask,strict=True):
                    scope["read_mode"] = "historical" if history else "current"
                if (g in ("revoke_left","expired_rights") or g=="revoke_right" and len(mask)==2
                        or g=="history_denied" and any(mask)):
                    received(f,q,g,("unavailable",None))
                elif (epoch==6 or g=="current_changed" and not all(mask)
                      or g=="right_changed" and len(mask)==2 and not mask[1]):
                    received(f,q,g,("refresh_scope",None))
                else:
                    expected = "historical" if any(mask) and base["status"]=="ok" else base["status"]
                    record = received(f,q,g,(expected,base["data"]))
                    field = q["query"].get("field")
                    if field=="map.options":
                        equal(record["map_scenario"],"base",g)
                    path = {"research.route":"route_scan","stats.compare":"sample_scan",
                            "research.resume":"resume_scan"}.get(field)
                    if path:
                        equal(record[path]["conditions"],g,(field,mask,g))
                count += 1
    print(f"当前、历史和双侧混合共 {count} 组，逐侧判刷新、撤历史、无关右侧和原条件留存")


def age_paths(b,ports):
    """未核时代仅取最早界，不以猜测的时代和文明填路线。"""
    n = 0
    for key,q,g in route_challenges(ports):
        c = q["query"]["context"]
        public,missing,choices = hand_route(c,bool(g))
        compatible = {k:v for k,v in choices.items() if not v["reasons"]}
        for age in (None,"before","early"):
            n += 1
            status,result = b["research_path"](c,age,g)
            if public[0]=="conflict" or age=="before" and c["state"]["completed"]:
                assert status=="conflict" and result["gap"]=="completed"
                continue
            equal([v["actor"] for v in result["paths"]],list(compatible),key)
            if age=="before":
                assert status=="inapplicable" and result["blocked"]=="age"
                assert all("timeline" not in p for p in result["paths"])
                continue
            for row in result["paths"]:
                equal(row["conditional_age"],age is None,key)
                equal(row["finish_ms"],compatible[row["actor"]]["finish_ms"],key)
            if age=="early":
                equal((status,result.get("hypothesis")),(public[0],public[1].get("hypothesis")),key)
            else:
                assert status=="unverified" and "age" in result["gaps"]
                assert ("catalog" in result["gaps"])==(bool(g) and c["actor"] is None)
                possible = list(compatible.values())
                if possible and (not g or c["actor"]) and all(not row["feasible"] for row in possible):
                    veto = {k:False for k in ("affordable","feasible","within_deadline")
                            if all(row[k] is False for row in possible)}
                else:
                    veto = None
                equal(result.get("hypothesis"),veto,key)
    print(f"科技扩展 {n} 次复核时代与目录，核明、未核和禁用分别判断")


def recorded_technology(f,b,ports):
    """在内存中侦听实际取件，再逐次替换先修、禁用和工时。旧 66 不许随新原件漂移。"""
    lesson = f["lesson"]("B")
    env = lesson["route_with_scan"].__globals__
    source = env["read"]
    touched = []
    class Trace(dict):
        def __getitem__(self,key):
            touched.append(key)
            return super().__getitem__(key)
    def intercept(path):
        book = source(path)
        if path.name=="12B-route.json":
            rules = book["teaching"]
            if edit=="prereq":
                rules["tech-common"]["prerequisites"]["B"] = []
            if edit=="forbidden":
                rules["tech-a"]["forbidden"] = []
            if edit=="exclusive":
                rules["tech-b"]["exclusive"] = []
            book["teaching"] = Trace(rules)
        if path.name=="vectors.json":
            touched.append("work-cost")
            if edit=="clock":
                book["tech"]["work_s"][2] -= 1
        return book
    previous = []
    cases = [
        ("B","prereq",["a","b"]),("ABCD","forbidden",["a"]),("ABCD","exclusive",["b"]),
        ("","clock",["a","b"])]
    try:
        env["read"] = intercept
        for code,change,retained in cases:
            q = deepcopy(ports["t3"]["request"])
            c = q["query"]["context"]
            c["at_ms"] = 3001 if not code else 0
            c["state"].update(completed=[ref("Technology",t) for t in code],gold=100)
            before = hand_route(c,False)[0]
            for edit in (None,change):
                touched.clear()
                out,ticket = f["invoke"](q)
                seen = touched.copy()
                log = f["read66"](q,out,receipt=ticket)["route_scan"]
                equal(touched,seen,"回查原件不得重做求值")
                equal(sorted(seen),sorted(log["reads"]),(code,edit))
                targets = [] if code and not edit else retained
                equal(log["decision"]["compatible"],targets,(code,edit))
                expected = ("unverified",{"gap":"actor"}) if edit else before
                equal((out["status"],out["data"]),expected,(code,edit))
                previous.append((q,out,ticket,log))
                if change=="clock":
                    equal(log["candidates"]["a"]["finish_ms"],44001 if edit else 45001,edit)
                if not edit and code:
                    assert not b["route_dependents"](log,"slots")
                    assert not b["route_dependents"](log,"work-cost")
                    assert b["route_dependents"](log,"tech-common",["prerequisites"])
            touched.clear()
            received(f,q,f["REVOKE"],("unavailable",None))
            assert not touched
    finally:
        env["read"] = source
    for q,out,ticket,log in previous:
        equal(f["read66"](q,out,receipt=ticket)["route_scan"],log,q["request"])
    for q,out,ticket,log in previous[::2][:3]:
        for alt,other,wrong,rev in previous[::2][:3]:
            if q!=alt:
                assert out==other and log!=rev
                refused(f["read66"],q,out,receipt=wrong)
    print("四次独立试改先修、禁用、互斥、工时，实读键和 66 一致，旧据可追，错配和撤权被拒")


def resumed_reads(f,b):
    """从有据前置读取到付款后排程，足额与不足均只使用同一份登记和工时原料。"""
    base = read(K/"resume.json")["request"]
    source = read(W/"vectors.json")
    env = f["lesson"]("B")["resume_precheck"].__globals__
    original,run = env["read"],env["_resume_result"]
    seen = []
    def watched(path):
        if path.name in ("12B-route.json","vectors.json"):
            seen.append(path.name)
        return original(path)
    def funded(snapshot):
        seen.append("排程")
        return run(snapshot)
    try:
        env["read"],env["_resume_result"] = watched,funded
        count = 0
        for slots,progress,food,gold,past in product((1,2),(None,1999,2000),(49,50),(59,60),(False,True)):
            q = deepcopy(base)
            given = "current_changed" if past else "C1-resume"
            if past:
                q["scopes"][0]["read_mode"] = "historical"
            c = q["query"]["context"]
            state = c["state"]
            state.update(food=food,gold=gold,facilities=state["facilities"][:slots])
            state["running"]["progress_ms"] = progress
            expected = scheduled(source,c)
            can = food==50 and gold==60
            status = "historical" if past else "ok"
            if can:
                data = {"hypothesis":expected}
                if progress is None:
                    status,data["gap"] = "unverified","progress_ms"
            else:
                missing = {"food":quantity(50-food,"food"),"gold":quantity(60-gold,"gold")}
                data = {"hypothesis":dict(feasible=False,route="B+C",due=expected["due"],shortage=missing)}
            seen.clear()
            record = received(f,q,given,(status,data))
            equal(seen,["12B-route.json","vectors.json"]+(["排程"] if can else []),given)
            scan = record["resume_scan"]
            equal((scan["selector"],scan["conditions"],record["resume_funded"]),(c,given,can),given)
            equal((scan["due"],scan["work"],scan["tail_ms"]),
                  ({"food":50,"gold":60},{"A":12000,"B":20000,"C":30000},30000 if slots==2 else 50000),given)
            rows = scan["reads"]
            assert set(rows)=={"route-catalog","tech-a","route-a","tech-common","slots","work-cost"}
            assert {p["ref"]["id"] for p in record["proof"]}=={"tech-a","route-a","slots"}
            equal((rows["tech-a"]["value"]["requires"],rows["route-a"]["value"]["work"]),
                  ("tech-common","work-cost"),given)
            assert rows["tech-common"]["value"]["prerequisites"]["B"]==["A"]
            equal(rows["work-cost"]["value"],{k:v for k,v in source["tech"].items() if k!="expected"},given)
            seen.clear()
            received(f,q,f["REVOKE"],("unavailable",None))
            assert not seen
            count += 1
    finally:
        env["read"],env["_resume_result"] = original,run
    c=base["query"]["context"]
    for change in ("edit","wrong_state","wrong_context","used"):
        scan,key = b["resume_precheck"](c,"C1-resume")
        if change=="edit":
            scan["due"]["food"]=0
        if change=="used":
            equal(b["resume"](c,checked=key,given="C1-resume"),scheduled(source,c),change)
        r = dict(c,at_ms=0) if change=="wrong_context" else c
        refused(b["resume"],r,checked=key,given="" if change=="wrong_state" else "C1-resume")
    print(f"在研同次核验 {count} 组，未足额未排程、撤权未读，改件、换环境、换输入及重用均拒")


def stale(b,f,ports):
    for key in ("h1","t1","d1","m1","map","stats"):
        if key == "map":
            request = f["map_request"]()
            request["query"]["setting"]["players"] = True
        elif key == "stats":
            request = b["comparison_request"]()
            request["query"]["context"]["state"]["tech"]["revision"] = True
        else:
            request = deepcopy(ports[key]["request"])
            if key == "h1":
                request["query"]["context"]["state"]["tech"]["revision"] = True
            elif key == "t1":
                request["query"]["context"]["state"]["deadline_ms"] = True
            elif key == "d1":
                request["query"]["focus"]["side"] = 0
            else:
                del request["scopes"][0]["build"]
        request["epoch"] = 6
        received(f,request,"",("unavailable" if key=="d1" else "invalid_request",None))
    # 已见成员及原位在缺发布组合时也要先查现权。仅缺构建不表示可回显已撤成员。
    tech = deepcopy(ports["s2"]["request"])
    tech["ref"]=ref("Technology","t1")
    tech["query"].update(mode="entry",field="definition")
    word = read(W / "requests.json")[0]["request"]
    word["return_to"]["query"]="外圈"
    n = 0
    for r,given in ((tech,"hidden_tech"),(word,"alias_revoked"),(f["map_request"](),"map_denied"),
                    (b["comparison_request"](),"stats_revoked")):
        for epoch,unknown in product((6,7),(True,False)):
            case = dict(deepcopy(r),epoch=epoch)
            if unknown:
                for k in ("build","ruleset","data","event","config_sha256"):
                    case["scopes"][0][k]=None
            received(f,case,given,("unavailable",None))
            if unknown:
                received(f,case,"",("refresh_scope",None) if epoch==6 else ("build_required",{"gap":"build"}))
            wrong = dict(case,ref=dict(case["ref"],revision=2))
            received(f,wrong,"",("unavailable",None))
            n += 1
    print(f"旧代次叠加六种错误，另核 {n} 组隐藏成员与来处的失权优先，缺构建且可读时只留缺口")


def receipts(b,f,ports):
    """相同输出不蕴含相同调用。重查必须能分开空集、读取选择器和给定环境。"""
    pairs = []
    def ask(left,right,prior="",later=""):
        pairs.append(((left,prior),(right,later)))
    for mode,x,y in (("standard",1,5),("standard",3,4),("custom",1,3)):
        ask(f["map_request"](mode=mode,players=x),f["map_request"](mode=mode,players=y))
    hit = deepcopy(ports["h5"]["request"])
    unit = deepcopy(hit)
    unit["query"]["context"]["target"] = ref("UnitType","target")
    ask(hit,unit,"unknown_input","unknown_input")
    route = ports["t1"]["request"]
    changed = deepcopy(route)
    changed["query"]["context"]["state"]["deadline_ms"] = 44000
    ask(route,changed)
    comparison = b["comparison_request"]()
    comparison["query"]["context"]["state"]["effective_ms"] = 4999
    later = deepcopy(comparison)
    later["query"]["context"]["at_ms"] = 5001
    ask(comparison,later)
    ask(comparison,comparison,"","stats_wider")
    word = read(W / "requests.json")[0]["request"]
    word["return_to"] = None
    word["query"]["term"] = "外圈"
    new = deepcopy(word)
    new["query"]["term"] = "outer"
    ask(word,new,"","alias_revoked")
    ask(new,new,"","alias_revoked")
    old = []
    for left,right in pairs:
        (r,g),(s,h) = left,right
        assert r["request"]==s["request"] and (r!=s or g!=h)
        a,first = f["invoke"](deepcopy(r),g)
        c,second = f["invoke"](deepcopy(s),h)
        equal(a,c,(r["request"],g,h))
        assert first is not None and second is not None and first is not second
        assert "receipt" not in a
        for original,out,given,token,wrong in ((r,a,g,first,second),(s,c,h,second,first)):
            deps = f["read66"](original,out,given,receipt=token)
            equal((deps["request"],deps["environment"]),(original,given),"答复所属调用")
            refused(f["read66"],original,out,given,receipt=wrong)
            refused(f["read66"],original,out,given)
            refused(f["read66"],original,out,given,receipt=object())
            field = deepcopy(out)
            field["data"]["changed"] = True
            refused(f["read66"],original,field,given,receipt=token)
            # 读出的副本可被改动，不能影响冻结的边。
            deps["selector"].clear()
            old.append((original,out,given,token))
    denied,no_ticket = f["invoke"](word,"alias_revoked")
    assert no_ticket is None and set(denied)=={"schema","request","status"} and denied["status"]=="unavailable"
    refused(f["read66"],word,denied,"alias_revoked",receipt=no_ticket)
    # 关闭再制答途径。取原凭据时只允许查询既有记录，不得以同值重放占用原单。
    store = f["invoke"].__globals__
    answer = store["_answer"]
    def unexpected(*args,**kwargs):
        raise AssertionError("不应重新运行")
    try:
        store["_answer"] = unexpected
        for r,o,g,ticket in reversed(old):
            frozen = f["read66"](r,o,g,receipt=ticket)
            equal(frozen["selector"],r["query"],"重新读取原记录")
    finally:
        store["_answer"] = answer
    print(f"同号同值的 {len(pairs)} 对异问，双向换据、无据、伪据、变答均拒，关掉再制答后原记录仍可核")


def scan_times(b,f):
    count = 0
    # 原始给定范围和允许的实测记录。未命中也不能回退到别的截止。
    drills = [
        ("","OBS1",5001,5000),("stats_early","OBS1-early",5001,5000),
        ("stats_wider","OBS1-late",5003,5000),("stats_wider_fixed","OBS1-late-fix",5003,4999),
        ("stats_different_loss","OBS1-loss",5001,5000)
    ]
    for (given,source,limit,start),at,effect in product(drills,(4999,5000,5001),(4999,5000,5001)):
        q = b["comparison_request"]()
        context = q["query"]["context"]
        context["state"]["effective_ms"] = effect
        context["at_ms"] = at
        hits = int(at==5000 and effect==start)
        status,data,scan = b["compare_with_scan"](context,given)
        assert status == ("unverified" if not hits else "conflict" if source=="OBS1-loss" else "ok")
        assert data["hypothesis"]["damage"] == quantity(16 if at>=effect else 13,"hp")
        assert ("sample" in data["facts"])==bool(hits)
        expected = dict(selector=context,point_ms=at,window=[at,at+1],cutoff_ms=limit,cutoff_seq=3,
                        conditions=given,actual_source=source,hits=hits,source=source if hits else None,
                        purpose="match",port="stats-hit",observer="P1",directory=ref("Recording","controlled-catalog"))
        for k,value in expected.items():
            equal(scan[k],value,(given,at,effect,k))
        out = received(f,q,given,(status,data))
        equal(out["sample_scan"],scan,(given,at,effect))
        assert ("sample" in out)==bool(hits)
        # 一条在 5002 新知的补证，且升级时刻为 4999。资格与最终命中要分别判断。
        l,r = scan["window"]
        fits = l<=5000<r and 5002<=scan["cutoff_ms"] and scan["selector"]["state"]["effective_ms"]==4999
        assert fits==(given in ("stats_wider","stats_wider_fixed") and at==5000 and effect==4999)
        count += 1
    for g in ("stats_hit_revoked","stats_revoked","stats_no_match_grant"):
        q = b["comparison_request"]()
        status,data,s = b["compare_with_scan"](q["query"]["context"],g)
        assert s is None
        out = received(f,q,g,(status,data))
        assert out is None or out["sample_scan"] is None
    print(f"B→F 的观测取用 {count} 组，点与半开检索窗各自登记，空扫和命中同界，三种无权均未扫")


def observed_reads(b,f):
    """只记录样本分支在课堂模拟表中实际取过的键。获权规则和受控观测分开核。"""
    q = b["comparison_request"]()
    q["query"]["context"]["state"]["effective_ms"] = 4999
    env = f["lesson"]("B")["compare_with_scan"].__globals__
    original = env["read"]
    trace = []
    class Traced(dict):
        def __getitem__(self,key):
            if key=="stats-hit" or key.startswith("OBS1"):
                trace.append(key)
            return super().__getitem__(key)
    def record(path):
        raw = original(path)
        if path.name=="12B-stats.json":
            for key in ("teaching","variants"):
                raw[key] = Traced(raw[key])
        return raw
    try:
        env["read"] = record
        for g,keys,overlay in [
            ("stats_wider",["OBS1-late"],{}),("stats_wider_fixed",["OBS1-late-fix"],{}),
            ("stats_late",["stats-hit"],{"known_ms":5002}),
            ("stats_cutoff_order_missing",["stats-hit"],{"cutoff_seq":None}),
            ("stats_no_match_grant",[],None),("stats_revoked",[],None),("stats_hit_revoked",[],None)]:
            trace.clear()
            out,ticket = f["invoke"](q,g)
            first = list(trace)
            equal(sorted(set(first)),keys,g)
            if ticket:
                scan = f["read66"](q,out,g,receipt=ticket)["sample_scan"]
                equal(scan and scan["simulation"],overlay,g)
                equal(trace,first,"读凭据不重取原件")
            else:
                assert out["status"]=="unavailable" and not keys
    finally:
        env["read"] = original
    print("记录 F 实际取用的 B 样本键，核 7 组原样本、另证、模拟差分、无权与撤回")


def faults(a, b, f, ports, raw, selected):
    """只改内存中的函数返回，验证会拦住看似合理的错误。先通过未改结果，再重跑同一判据。"""
    def first(*args, **kwargs):
        return a["search"](*args, **kwargs)[:1]

    def guessed(ctx):
        version = deepcopy(ctx)
        r = version["state"]["running"]
        if r["progress_ms"] is None:
            r["progress_ms"] = 0
        return b["resume"](version)

    def credit(p, at, slots, prior=None):
        return b["ec"](p, at, slots, True if prior is None else prior)

    def replay(*args):
        row = b["map_stats"](*args)
        if "s4" in args[1]:
            row[0] += 1
        return row

    def ignore_prerequisites(field,ctx):
        if ctx["actor"] is None:
            return "unverified",{"gap":"actor"}
        return b["evaluate"](field,ctx)

    def replace_zero(member,setting,*,given):
        status,data = a["map_query"](member,setting,given=given)
        for row in data["facts"]["options"]:
            if row.get("food",{}).get("value")==0:
                row["food"] = quantity(100,"food")
        return status,data

    for issue, test, target in [
        ("替玩家选首项", lambda: dictionary(dict(a, search=first), ports), "独立新授权读取"),
        ("未知进度填零", lambda: resume(dict(b, resume=guessed), raw, selected), (1, 1, None, 45000)),
        ("无序交存提前计", lambda: ec(dict(b, ec=credit)), 30000),
        ("复现当新布局", lambda: coverage(dict(b, map_stats=replay), raw), ((False,)*5, ["s4", *raw["map"]["sources"]])),
        ("缺文明遮盖前置冲突", lambda: technology(dict(b,evaluate=ignore_prerequisites),f,ports), ("t3","C")),
        ("自定义局套入默认量", lambda: maps(dict(a,map_query=replace_zero),f),
         ("coast1",dict(mode="custom",players=2,option=None),False))
    ]:
        try:
            test()
        except AssertionError as e:
            assert e.args[0][0] == target, e
        else:
            raise AssertionError(("未识破", issue))
    print("已检出 6 个注入的错报，涵盖选首项、进度填零、同刻冒认入账、重复布局、先修冲突和默认量")


def main():
    scope()
    fields()
    a, b, f = (run_path(str(K / f"12{x}.py")) for x in "ABF")
    raw = read(W / "vectors.json")
    ports = {item["request"]["request"]: item for item in read(W / "ports.json")}
    dictionary(a, ports)
    transfers(a)
    branches(a)
    name_matrix(a)
    name_cases(a,f,ports)
    retained_names(a,f,ports)
    name_evidence(a,f,ports)
    name_swaps(a,f,ports)
    assembly(a, b)
    selected = evaluate(a, b, ports, raw)
    technology(b, f, ports)
    resume(b, raw, selected)
    reject(b)
    slots(b, ports)
    ec(b)
    routes(a, b)
    route_words(a,f)
    route_members(a)
    route_consumers(a,f,ports)
    route_evidence(f)
    mixed_rules(f,ports)
    duration_limits(a,b)
    frontend_limits(f,ports)
    bounded_windows(b)
    windows(b)
    ferry(b)
    qualification(b)
    coverage(b, raw)
    seats(b)
    entries(a,f)
    mode_cases(a,f)
    word_reissue(a,f)
    alias_modes(a,f)
    map_reuse(a,f)
    maps(a,f)
    attacks(a,b,f)
    scan_times(b,f)
    observed_reads(b,f)
    receipts(b,f,ports)
    stale(b,f,ports)
    originals(f)
    sides(f,b,ports)
    route_details(b,f,ports)
    historical(f,b,ports)
    age_paths(b,ports)
    recorded_technology(f,b,ports)
    resumed_reads(f,b)
    faults(a, b, f, ports, raw, selected)


if __name__ == "__main__":
    main()
