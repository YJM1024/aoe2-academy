"""第十一阶段需求回查，Python 3.12 -IBS，无参数。只读文本，旧程序仅核字节摘要。"""
import csv
import json
import re
from collections import Counter
from hashlib import sha256
from pathlib import Path

K = Path(__file__).resolve().parent
ROOT = K.parents[2]
P = ROOT / "outputs/design-pilot/kpx-01"
O = P / "11/0002/out"
W = P / "work"
S = P / "source"
N = Path("docs/architecture/knowledge-analysis")


def read(path):
    return path.read_text(encoding="utf-8-sig")


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def keyed(items, key):
    data = {}
    for row in items:
        assert row[key] and row[key] not in data, (key, row[key])
        data[row[key]] = row
    return data


def parts(glob, key):
    return keyed([r for f in sorted(K.glob(glob)) for r in rows(f)], key)


def preserve(original, current, key):
    a, b = keyed(original, key), keyed(current, key)
    assert a.keys() == b.keys(), a.keys() ^ b.keys()
    for name in a:
        assert a[name].items() <= b[name].items(), name


def sources():
    for name in "README atlas local combinations cases domain-model domain-examples".split():
        path = N / (name + ".md")
        assert (ROOT / path).read_bytes() == (S / path).read_bytes(), path
    old = json.loads(read(K.parent / "history/sources.json"))["11"]["sources"]
    assert len(old) == 38
    for path, digest in old.items():
        assert sha256((ROOT / path).read_bytes()).hexdigest() == digest, path
    print("主线与隔离原稿 7，0002 原件 38")
    ledger = keyed(rows(K / "obligations.csv"), "索引")
    ids = {f"{a}{b:02d}" for a, n in zip("RSPHEN", (11, 9, 11, 15, 6, 5))
           for b in range(1, n + 1)} | {f"K{i}" for i in range(8)} | {f"G{i}" for i in range(1, 8)}
    assert ledger.keys() == ids
    # 旧行号即使仍是标题，也可能已指向另一题。共享篇按题和顺序核对标题。
    cited = []
    evidence = {
        ("K1", "11D2-training.md"): ("159.5 秒已收到同根确认", "确认仍未达标"),
        ("E05", "11D2.md"): ("19 条教学种子不纳入实物覆盖率", "不以专业类别代替"),
    }
    shared = {
        "G1": ["从交件追到原题"],
        "G5": ["何时要封住接力承诺"],
        "H07": ["从交件追到原题"],
        "H08": ["从交件追到原题"],
        "H12": ["同一个人交了两次，为什么有时仍需换题"],
        "N04": ["缺一笔回款，还能否承诺接力", "何时要封住接力承诺"],
    }
    for i, row in ledger.items():
        assert len(row) == 9 and all(v.strip() for v in row.values()), i
        for target in row["本版定位"].split():
            filename, line = target.split("@")
            assert Path(filename).name == filename
            content = read(K / filename).splitlines()
            assert 0 < int(line) <= len(content), (i, target)
            fragment = content[int(line)-1].strip()
            assert fragment, (i, target)
            cited.append(target)
            if filename.startswith("11D"):
                phrases = evidence.pop((i, filename), None)
                if phrases:
                    assert all(s in fragment for s in phrases), (i, target)
                elif filename == "11D-shared.md":
                    assert i in shared and shared[i], (i, target)
                    assert fragment == "## " + shared[i].pop(0), (i, target)
                else:
                    assert fragment.startswith("## "), (i, target)
    assert not evidence and not any(shared.values())
    assert len(cited) == 146 and sum(t.startswith("11D") for t in cited) == 62
    print("追溯条目", len(ids), dict(Counter(r["取舍"] for r in ledger.values())))


def atlas():
    a = json.loads(read(S / "docs/domain/knowledge_atlas.json"))
    nodes = a["nodes"]
    assert len(a["towers"]) == 43
    assert a["version"] == "2.1"
    assert Counter(p for t in a["towers"].values() for p in t["nodes"]) == Counter(nodes.keys())
    u = rows(W / "atlas-inputs.csv")
    preserve(u, rows(O / "professions.csv") + rows(O / "questions.csv"), "原地址")
    addresses = keyed(u, "原地址")
    assert addresses.keys() == nodes.keys()
    p = {k for k in nodes if k.startswith("P")}
    x = nodes.keys() - p
    assert len(p) == 99 and len(x) == 83
    assert set(parts("11B1-*.csv", "原地址")) == p
    texts = "\n".join(read(f) for f in sorted(K.glob("11B2-X*.md")))
    b = re.findall(r"^\|(X\d\d\.[a-z])\|", texts, re.M)
    assert Counter(b) == Counter(x)
    source = Counter((k, str(i), term) for k, n in nodes.items()
                     for i, term in enumerate(n["dimensions"], 1))
    assert sum(n for (k, _, _), n in source.items() if k in p) == 624
    assert sum(n for (k, _, _), n in source.items() if k in x) == 314
    assert source == Counter((r["原地址"], r["序"], r["原词"]) for r in rows(O / "terms.csv"))
    for kind, addresses_set in (("P", p), ("X", x)):
        groups = dict(sorted(Counter(k[:3] for k in addresses_set).items()))
        print(kind, len(groups), sum(groups.values()), sum(len(nodes[k]["dimensions"]) for k in addresses_set), groups)
    raw = {(k + "." + str(i)): y for k in x for i, y in enumerate(nodes[k]["inputs"], 1)}
    assert len(raw) == 230
    for k in nodes:
        assert addresses[k]["声明输入"].split() == (nodes[k]["inputs"] or [])
        assert Counter(a["used_by"].get(k, [])) == Counter(t for t in x if k in nodes[t]["inputs"])
    old = rows(O / "dependencies.csv")
    ports = {d["消费节点"]+"."+d["序"]: d["输入"] for d in old}
    assert len(ports) == len(old) == 252
    assert raw == {d["消费节点"]+"."+d["序"]: d["输入"] for d in old if d["来源"] == "原"}
    mapped = parts("11C3-X*.csv", "端口")
    assert ports == {k: r["输入"] for k, r in mapped.items()}
    assert Counter(ports.items()) == Counter(re.findall(r"^\|(X\d\d\.[a-z]\.\d+)\|([PX]\d\d\.[a-z0-9])\b", texts, re.M))
    print("声明、试点、当前", len(raw), len(ports), len(mapped), "原无直接消费", sorted(p - set(raw.values())))
    assert len(p - set(raw.values())) == 12
    assert p - set(ports.values()) == {"P08.0"}
    orphan = {k: v for k, v in ports.items() if v in p - set(raw.values())}
    print("旧无直接消费中已增", len(set(orphan.values())), len(orphan), orphan)
    return nodes


def analysis(nodes):
    dims = keyed(rows(O / "dimensions.csv"), "维度")
    hist = rows(O / "history.csv")
    preserve(rows(W / "historical-dimensions.csv"), hist, "复核序号")
    trace = keyed(rows(K / "11C1-trace.csv"), "原位")
    src = read(S / N / "README.md").splitlines()
    before = {}
    for i, line in enumerate(src, 1):
        if re.search(r"\x60k[0-7]\.\w+\x60", line) and line.startswith("|"):
            name = line.split("|")[1].strip()
            before[str(i)] = name
    assert len(before) == 32, before
    assert trace.keys() == before.keys() | {r["复核序号"] for r in hist}
    for pos, name in before.items():
        assert trace[pos]["原问题"] == name and dims[trace[pos]["维度"]]["原行"] == pos
    for r in hist:
        t = trace[r["复核序号"]]
        assert r["候选项原文"] == t["原问题"] and dims[t["维度"]]["主产物"] == r["主产物"]
    f = keyed(rows(O / "features.csv"), "键")
    assert parts("11C1-K*.csv", "维度").keys() == dims.keys()
    assert parts("11C2-K*.csv", "键").keys() == f.keys()
    assert len(f) == len(dims) == 137
    for i, d in dims.items():
        assert f[d["主产物"]]["生产维度"] == i
    act = keyed(rows(K / "11C1-activation.csv"), "地址")
    assert act.keys() == nodes.keys()
    old = keyed(rows(O / "activation.csv"), "地址")
    assert old.keys() == act.keys()
    for i, a in act.items():
        assert Counter(a["全部候选"].split()) == Counter(old[i]["可选供给"].split())
        assert dims[a["判例维度"]]["主产物"] in a["全部候选"].split()
    assert len(trace) == 146 and len({r["维度"] for r in trace.values()}) == 93
    assert sum(len(a["全部候选"].split()) for a in act.values()) == 720
    print("32与114落问", len({r["维度"] for r in trace.values()}), "共", len(f), "地址候选", sum(len(a["全部候选"].split()) for a in act.values()))
    for old_name, new_name, count in [("graph", "edges", 308), ("sources", "inputs", 430)]:
        originals = rows(O / (old_name + ".csv"))
        fields = originals[0].keys()

        def fingerprint(records):
            return Counter(tuple(r[c] for c in fields) for r in records)

        assert len(originals) == count
        assert fingerprint(originals) == fingerprint(rows(K / ("11C2-" + new_name + ".csv")))
    assert {r["消费特征"] for r in originals} <= f.keys()
    print("特征依赖", dict(Counter(r["关系"] for r in rows(O / "graph.csv"))),
          "外部输入430，来源键", len({r["外部键"] for r in originals}))


def drills(nodes):
    old = re.findall(r"^\| ([PCRE]0[1-4]) \|", read(O.parent / "independent-needs.md"), re.M)
    new = re.findall(r"^\*\*((?:PLY|COA|STU|EDT)[1-5])", read(K / "11B-needs.md"), re.M)
    checks = {"old" + k for k in old} | set(new)
    assert len(old) == 16 and len(new) == 20
    assert len(checks) == 36
    for fn in ["11B-trial.md", "11D2.md"]:
        entries = re.findall(r"^\|(old[PCRE]0[1-4]|(?:PLY|COA|STU|EDT)[1-5])\|([^|]+)\|", read(K / fn), re.M)
        assert Counter(i for i, _ in entries) == Counter(sorted(checks))
        if fn == "11B-trial.md":
            addr = [x for _, items in entries for x in items.split()]
            assert set(addr) <= nodes.keys()
            assert Counter(s[0] for s in addr) == {"P":115, "X":85}
            print("旧题与新增", len(old), len(new), "入口", dict(Counter(s[0] for s in addr)))


if __name__ == "__main__":
    sources()
    book = atlas()
    analysis(book)
    drills(book)
