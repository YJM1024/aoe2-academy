"""T078 作者自查。只读本包，独立展开树与试点，演练删改。关联用例的业务判定仍须照表走查。"""
import csv
import re
from collections import Counter
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TREE = ROOT / "docs/capabilities"
PILOT = ROOT / "outputs/design-pilot/kpx-01"
O11, O12 = (PILOT / p / "0002/out" for p in ("11", "12"))
WIKI = HERE.parent / "12-wiki-data"
TASK = dict(A1=56, A2=58, B1=61, B2=63, C1=66, C2=68, C3=70, D1=73, D2=75)
ROLE = "11判断·12共同"


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as src:
        reader = csv.DictReader(src)
        header = reader.fieldnames
        assert header and len(header) == len(set(header)), path
        rows = list(reader)
        assert rows and all(None not in row and None not in row.values() for row in rows), path
        return rows


def keyed(rows, *fields):
    answer = {}
    for number, row in enumerate(rows, 2):
        key = tuple(row[f] for f in fields)
        key = key[0] if len(key) == 1 else key
        assert key not in answer, ("重复键", key)
        answer[key] = (str(number), row)
    return answer


def anchors(filename):
    result = {}
    for n, line in enumerate((TREE / filename).read_text(encoding="utf-8").splitlines(), 1):
        for aid in re.findall(r'<a id="([^"]+)">', line):
            assert aid not in result, aid
            result[aid] = (str(n), line)
    return result


def check_fields(row, wanted, key, prefix=""):
    for label, expected in wanted.items():
        assert row[prefix + label] == expected, (key, prefix + label, expected)


def read_sources():
    catalog = keyed(read(TREE / "entity-map.csv"), "点编号")
    original = keyed(read(O12 / "scope.csv"), "点编号")
    hand = keyed(read(O11 / "handoff.csv"), "点编号")
    wiki = keyed(read(WIKI / "trace.csv"), "点编号")
    paired = keyed(read(WIKI / "edges.csv"), "功能", "技术")
    assert original.keys() == wiki.keys() == {
        k for k, (_, v) in catalog.items() if v["首次需要或历史阶段"] == "P3"
    }
    shared = [{k for k, (_, v) in table.items() if v["责任"] == ROLE} for table in (original, wiki)]
    keys = set(hand)
    assert len(original) == 108 and shared[0] == shared[1] == keys
    assert Counter(catalog[k][1]["树"] for k in keys) == {"功能": 20, "技术": 14}
    assert len({catalog[k][1]["主对象ID"] for k in keys}) == 15
    # 从全表双向取所有与分工相交的边，包含外部点的入边。漏写一侧也不能消失。
    directions = {"功能": set(), "技术": set()}
    for k, (_, row) in catalog.items():
        for other in row["对端编号"].split():
            if k in keys or other in keys:
                side = row["树"]
                assert side != catalog[other][1]["树"]
                directions[side].add((k, other) if side == "功能" else (other, k))
    pairs = directions["功能"]
    assert pairs == directions["技术"] == {p for p in paired if set(p) & keys}
    assert len(pairs) == 47
    assert sum(f in keys for f, t in pairs) == 44 and sum(t in keys for f, t in pairs) == 29
    ends = {k for pair in pairs for k in pair}
    assert Counter(catalog[k][1]["树"] for k in ends - keys) == {"功能": 2, "技术": 13}
    assert len({catalog[k][1]["主对象ID"] for k in ends}) == 27
    mapping = anchors("mapping.md")
    trees = {s: anchors(file + "-tree.md") for s, file in [("功能", "product"), ("技术", "capability")]}
    old = {}
    for file in ("product", "capability"):
        old.update(keyed(read(TREE / (file + ".csv")), "id"))
    points = {}
    for k in ends:
        num, r = catalog[k]
        side = r["树"]
        aid = r["本端定位"].split("#")[1]
        assert aid == k.lower().replace(".", "-")
        mn, mtext = mapping[aid]
        tn, ttext = trees[side][aid]
        title = k + " " + r["末项"]
        assert title in mtext and title in ttext and r["本端定位"] in ttext, k
        links = re.findall(r"\[([A-Z]\d+\.\d+(?:\.[a-z])?) ([^\]]+)\]\(#([^)]+)\)", mtext)
        assert sorted(p for p, _, _ in links) == sorted(r["对端编号"].split()) and links, k
        assert len(set(links)) == len(links)
        for other, name, ref in links:
            assert catalog[other][1]["本端定位"] == "mapping.md#" + ref
            assert name == catalog[other][1]["末项"]
        label = ("product." if side == "功能" else "tech.") + k
        q = label
        while q not in old and q.count(".") > 1:
            q = q.rsplit(".", 1)[0]
        if q in old:
            pos, prior = old[q]
            tag = ("同号 " if label == q else "祖先 ") + q + "#" + pos
            accept, reject = prior["accept"], prior["reject"]
        else:
            assert re.fullmatch(r"(?:F85|K7)\.0[123]", k), k
            tag, accept, reject = "r5增补", "—", "—"
        data = dict(三树行=num, 映射行=mn, 原树正文行=tn,
                    原树逐项要求=ttext.split("　", 1)[1].split(" · ")[0],
                    旧清单定位=tag, 旧清单正验=accept, 旧清单拒收=reject)
        for col in ("主对象名称", "关联上下文ID", "直接层"):
            data[col] = r[col]
        points[k] = data
        if k in wiki:
            check_fields(wiki[k][1], {c: data[c] for c in ("三树行", "原树正文行", "原树逐项要求", "主对象名称")}, k)
    assert Counter(d["旧清单定位"].split()[0] for d in points.values()) == {"同号": 5, "祖先": 38, "r5增补": 6}
    return catalog, original, hand, wiki, paired, pairs, points


def definition(location, cat):
    name, n = location.split("#")
    assert re.fullmatch(r"0[1-9]-[a-z]+\.md", name) and int(n) > 0
    header = "## " + cat["主对象ID"] + "　" + cat["主对象名称"] + " · "
    for base in (ROOT, PILOT / "source"):
        lines = (base / "docs/architecture/entities" / name).read_text(encoding="utf-8").splitlines()
        assert lines[int(n)-1].startswith(header), header


# 与本版设计逐行对照，短语在各自文件中用于区分同一专题的不同分项。
EVIDENCE = {
    "F53.01": ("有效入口可以没有可用内容", "有效空位回空"),
    "F53.02": ("N17、32、33|W、第 3 代", "E06.c，C1.free", "返镜后生产恢复了吗", "K3.time", "K2 和 K3 的 27 项"),
    "F53.03": ("基线退化", "缺实际中断时刻"),
    "F54.01": ("选路与回看", "X17.a.5 → P06.0", "原题只将送达推至"),
    "F54.02": ("第二靶场需 80", "74 追加推演"),
    "F54.03": ("上行只把释放也推到拟启", "同窗可形成三个不同命题"),
    "F55.01": ("群体定义锁构建", "42 Case"),
    "F55.02": ("从诊断到选题", "有效空位回空"),
    "F56.01": ("|X16.b|任务依赖", "扣除未付预约后可支 50"),
    "F56.02": ("|X16.c|最早偏离", "另证 A 失能"),
    "F57.01": ("选路与回看", "F57.01、K3.04", "先修与计算分别验环"),
    "F57.02": ("选路与回看", "F57.02、K3.02", "限损改 9"),
    "F57.03": ("选路与回看", "F57.03、K3.05", "共同观察窗"),
    "F59.01": ("|X23.c|局势分支", "X23.a→c 第 3、4 路"),
    "F59.02": ("未获准让项，不能靠放弃 A 保 B", "单线 9/10 对双线 3/10"),
    "F60.01": ("对冻结的适用唯一题左联", "仅补 c2|abce"),
    "F60.02": ("继上版仅撤 a2", "三版海战均为 null"),
    "F85.01": ("返镜后生产恢复了吗", "稳早 2～13 秒"),
    "F85.02": ("对手驻留在设防还是经过", "6000 双中并列"),
    "F85.03": ("k7.free→preference", "|X23.c|局势分支"),
    "K5.02.b": ("按切片重算可证明的最高项", "23 代二撤 north"),
    "K3.01": ("先问反例能否分开", "|原四窗|支持"),
    "K3.02": ("先修与计算分别验环", "选路与回看", "F57.02、K3.02"),
    "K3.03": ("复合断言拆分", "两份同义主张合并"),
    "K3.04": ("选路与回看", "F57.01、K3.04", "先修与计算分别验环"),
    "K3.05": ("选路与回看", "F57.03、K3.05", "共同观察窗"),
    "K4.01": ("避免初建循环", "有效入口可以没有可用内容", "分题正文与正反复算", "同题判据"),
    "K4.02": ("单删 at07", "有效入口可以没有可用内容"),
    "K4.03": ("未立项、未分析、无机会", "只把 c2 换成已核同值"),
    "K4.04": ("分题正文与正反复算", "|X23.c|局势分支", "从源头回查"),
    "K4.05": ("|X03.d.3|X03.c", "只删结果格"),
    "K7.01": ("第二靶场需 80", "返镜后生产恢复了吗"),
    "K7.02": ("49.predictions", "确证 4000", "K4 二十三问、K5 十七问"),
    "K7.03": ("k7.free→preference", "S4 N37 要求第 2 代"),
}


def route(row):
    tasks = []
    refs = row["设计"].split()
    tags = EVIDENCE[row["点编号"]]
    assert len(refs) == len(tags) == len(set(refs)), row["点编号"]
    for ref, tag in zip(refs, tags, strict=True):
        filename, n = ref.split("#")
        assert re.fullmatch(r"11[A-D][123]?(-[A-Za-z0-9]+)?\.md", filename)
        lines = (HERE / filename).read_text(encoding="utf-8").splitlines()
        assert [i for i, line in enumerate(lines, 1) if tag in line] == [int(n)], (ref, tag)
        code = filename[2:4]
        if code in TASK and code not in tasks:
            tasks.append(code)
    assert tasks and row["11修订任务"].split() == ["T%03d" % TASK[c] for c in tasks]
    assert row["11自查任务"].split() == ["T%03d" % (TASK[c]+1) for c in tasks]
    programs = row["复算入口"].split()
    assert programs and all(any(p.startswith("11" + c) for p in programs) for c in tasks)
    for program in programs:
        assert re.fullmatch(r"11[A-D][123]?(-[A-Za-z0-9]+)?\.py", program)
        assert (HERE / program).is_file(), program
    assert row["处置"] == "保留并细化"


def verify(rows, edges, source):
    cat, orig, hand, wiki, paired, pairs, points = source
    traced = keyed(rows, "点编号")
    linked = keyed(edges, "功能", "技术")
    assert traced.keys() == hand.keys() and linked.keys() == pairs
    for key, (line, row) in traced.items():
        n, h = hand[key]
        o, old = orig[key]
        u, supply = wiki[key]
        check_fields(h, old, key)
        check_fields(supply, old, key)
        check_fields(row, h, key)
        check_fields(row, points[key], key)
        c = cat[key][1]
        check_fields(row, {f: c[f] for f in ("树", "末项", "主对象ID", "对端编号", "本端定位")}, key)
        assert (O11 / h["11交接"]).is_file() and (O12 / old["专题入口"]).is_file()
        check_fields(row, {"试点11行": n, "试点12行": o, "12追溯行": u,
                           "12设计": supply["设计"], "12验法": supply["补充理由与验法"]}, key)
        assert row["对端与对象"].split() == [y+"@"+cat[y][1]["主对象ID"] for y in c["对端编号"].split()]
        definition(row["定义行"], c)
        route(row)
    # 点按试点原行，边按双键排序。短语用于防止整列错位，不能代替语义审查。
    good = """R@1 6000 脱险 1518000 净木 七机会 甲席 恢复 到账 交长 辨识 改兵 供材 容差 切换
              c2 协同 162 6001 3/4 north 迟到 反驳 legacy 辨识 交长 83 转主 h8 X11.c 查费 预留 4000 S4""".split()
    bad = """未运行 最晚 镜头 1522000 维持 拟启 标签 旧页 越窗 投产 解锁 退路 错开 跨界 单线
             实局 海战 反馈 留出 自主 留出 未必 域外 d1 X04.a 单槽 别名 导航 68 保底 超期 60 7000 2/3""".split()
    for k, pos, neg in zip(hand, good, bad, strict=True):
        assert pos in traced[k][1]["正验"] and neg in traced[k][1]["反验与边界"], k
    tests = """词条 前提 空位 释放 中间 镜头 五口 收报 隐藏 追加 通路 原窗 裁决 两席 阶段 错题 短板
               分块 尺度 接岗 候选 递进 甲→乙 迁移 异序 退路 反向 重叠 排序 导航 承诺 跨段 别名
               a2 c1 操作 海战 首项 通知 构建 退出 续产 全称 原域 6000 时期 自述""".split()
    for pair, term in zip(sorted(pairs), tests, strict=True):
        assert term in linked[pair][1]["联验"], pair
    for label in ("理由与影响", "正验", "反验与边界"):
        assert len({r[label] for r in rows if len(r[label]) > 12}) == len(rows), label
    assert len({r["联验"] for r in edges if len(r["联验"]) > 12}) == len(edges)
    for pair, (_, edge) in linked.items():
        ln, prior = paired[pair]
        f, t = pair
        where = "外部功能" if f not in hand else "外部技术" if t not in hand else "双端"
        check_fields(edge, {"位置": where, "12关系行": ln, "12位置": prior["位置"]}, pair)
        for side, k in zip(("功能", "技术"), pair):
            num, c = cat[k]
            check_fields(edge, points[k], pair, side)
            check_fields(edge, {"名": c["末项"], "对象": c["主对象ID"], "定位": c["本端定位"],
                                "侧验法": prior[side+"侧验法"]}, pair, side)
            assert prior[side+"行"] == num and prior[side+"对象"] == c["主对象ID"]
            assert prior[side+"名"] == c["末项"] and prior[side+"侧验法"]
            definition(edge[side+"定义行"], c)
            if k in traced:
                n, row = traced[k]
                check_fields(edge, {"追溯行": n, "试点验法": row["验收动作及应答"],
                                    "定义行": row["定义行"], "侧验法": row["12验法"]}, pair, side)
            else:
                check_fields(edge, {"追溯行": "表外", "试点验法": "表外，仅验接口"}, pair, side)
    assert Counter(r["位置"] for r in edges) == {"双端": 26, "外部技术": 18, "外部功能": 3}


def audit_catalog():
    # 从最初目录出发，不以内置题数或本版输出作分母。
    atlas = keyed(read(PILOT / "work/atlas-inputs.csv"), "原地址")
    old = keyed(read(O11 / "questions.csv") + read(O11 / "professions.csv"), "原地址")
    assert atlas.keys() == old.keys()
    for k, (_, material) in atlas.items():
        check_fields(old[k][1], material, k)
    p = {k for k in atlas if k.startswith("P")}
    x = {k for k in atlas if k.startswith("X")}
    assert p | x == atlas.keys()
    assert [(len({k.split(".")[0] for k in a}), len(a)) for a in (p, x)] == [(19, 99), (24, 83)]
    actual_p = keyed([r for band in ("early", "middle", "later", "late")
                      for r in read(HERE / f"11B1-{band}.csv")], "原地址")
    assert actual_p.keys() == p
    assert all(r["业务判断"] and r["正验"] and r["反验与补证"] for _, r in actual_p.values())
    original = Counter((k, u) for k in x for u in atlas[k][1]["声明输入"].split())
    pilot = read(O11 / "dependencies.csv")
    assert original == Counter((r["消费节点"], r["输入"]) for r in pilot if r["来源"] == "原")
    assert sum(original.values()) == 230
    new = keyed([r for start in ("01", "07", "13", "19")
                 for r in read(HERE / f"11C3-X{start}.csv")], "端口")
    assert len(new) == len(pilot) == 252 and {k.rsplit(".", 1)[0] for k in new} == x
    for r in pilot:
        key = r["消费节点"] + "." + r["序"]
        assert new[key][1]["输入"] == r["输入"], key
    assert {v for k, v in original if k == "X06.b"} == {"P05.3", "P05.4", "P15.2"}
    assert [new[f"X06.b.{i}"][1]["输入"] for i in (4, 5)] == ["P06.1", "P06.5"]


def exercises():
    # 独立手算的直接判据。与关联脚本分开，不调用历史程序或本版程序。
    paths = {"P07.3": "R@1", "P03.2": "R@1", "空位": None}
    assert len(set(paths.values()) - {None}) == 1
    assert set(k for k, v in paths.items() if v == "R@1") == {"P07.3", "P03.2"}
    last = 1560000 - 84*1000//2
    assert last == 1518000
    margin = lambda x: None if x is None else last - max(1512000, x)
    assert [margin(x) for x in [1512000, 1518000, 1518001, 1522000, None]] == [6000, 0, -1, -4000, None]
    assert (155-152, 160-159, 160-162) == (3, 1, -2)
    assert [6-3-1-x for x in (1, 3)] == [1, -1]
    # 第七版训练题。镜头、送达、实效分别核。缺早期覆盖，149 仍在区但首次未定。
    first = lambda covered: 149-144 if covered else None
    assert [first(full) for full in (True, False)] == [5, None]
    assert [50-held >= 50 for held in (0, 1)] == [True, False]
    assert [(n-3)*10 for n in (9, 1)] == [60, -20]
    assert [(start < 160000, confirmed < 160000)
            for start, confirmed in [(159500, 162000), (159500, 159500)]] == [(True, False), (True, True)]
    # G3 重新分组，交叉比较精确分数，不从旧最弱组倒推。
    groups = ["abf", "cd", "eg", ""]
    need = {k: {k+"1", k+"2"} if k in "ac" else {k+"1"} for k in "abcdefg"}
    def tally(items):
        hits = {k for k in need if need[k] <= set(items)}
        rates = [Fraction(len(hits.intersection(g)), len(g)) if g else None for g in groups]
        weak = min(v for v in rates if v is not None)
        return "".join(sorted(hits)), [i for i, v in enumerate(rates) if v == weak], rates[-1]
    base = ["a1", "a2", "b1", "c1", "e1"]
    assert tally(base + ["a1"]) == ("abe", [1], None)
    assert tally(base + ["c2"]) == ("abce", [1, 2], None)
    assert tally([x for x in base if x != "a2"] + ["c2"]) == ("bce", [0], None)
    # E1 独立按整秒展开，E2 区分携带和已交，E3 按全部可行案算后悔再筛风险。
    a = set(range(20)) | set(range(15, 30)) | set(range(40, 50))
    b = set(range(20, 40)) | set(range(50, 55))
    assert (len(a), len(b), len(a & b), len(a.intersection(range(50, 60)))) == (40, 25, 10, 0)
    assert [80-20+x-80 for x in (30, 0)] == [10, -20]
    values = [(20, -20), (6, -10), (0, 0)]
    best = [max(column) for column in zip(*values)]
    regret = [max(b-v for b, v in zip(best, seq)) for seq in values]
    assert regret == [20, 14, 20]
    assert [min((regret[i], i) for i, v in enumerate(values) if min(v) >= -risk)[1]
            for risk in (12, 9)] == [1, 2]
    # G4 逐毫秒核误差界。倾向只纳入已证自主窗。
    for lo, hi in ((2000, 5000), (6000, 9000)):
        misses = [max(0, lo-t, t-hi) for t in range(4000, 7001)]
        assert (min(misses), max(misses)) == (0, 2000)
    assert [sum(lo <= t <= hi for lo, hi in [(0, 6000), (6000, 10000)])
            for t in (5999, 6000, 6001)] == [1, 2, 1]
    def rates(valid):
        chosen = valid.intersection("ABC")
        return len(chosen), len(valid.intersection("ABCD")), len(valid)
    assert rates(set("ABCDEA")) == (3, 4, 5) and rates(set("BCDE")) == (2, 3, 4)



def citation_tests(rows):
    tested = 0
    for row in rows:
        route(row)
        refs = row["设计"].split()
        for idx, ref in enumerate(refs):
            filename, n = ref.split("#")
            # 移到另一条非空行，排除仅凭存在和非空通过。
            lines = (HERE / filename).read_text(encoding="utf-8").splitlines()
            j = next(k for k in range(int(n)-1, 0, -1) if lines[k-1].strip())
            shifted = refs.copy()
            shifted[idx] = filename + "#" + str(j)
            try:
                route(dict(row, 设计=" ".join(shifted)))
            except AssertionError:
                tested += 1
            else:
                raise ValueError("未拦截错引 " + ref)
    assert tested == 82
    return tested


def mutation_checks(rows, edges, source):
    def swap(table, column):
        return [dict(table[0], **{column: table[-1][column]}), *table[1:-1],
                dict(table[-1], **{column: table[0][column]})]
    checks = [
        ("漏点", rows[:-1], edges),
        ("重号替换", rows[:-1]+rows[:1], edges),
        ("漏边", rows, edges[:-1]),
        ("重边替换", rows, edges[:-1]+edges[:1]),
    ]
    for col in ("主对象ID", "关联上下文ID", "定义行", "原树逐项要求", "旧清单拒收", "试点11行",
                "对端与对象", "验收动作及应答", "12验法", "设计", "复算入口", "正验", "反验与边界"):
        checks.append((col, swap(rows, col), edges))
    for col in ("功能侧验法", "技术试点验法", "功能三树行", "技术对象", "位置", "联验"):
        checks.append((col, rows, swap(edges, col)))
    for label, a, b in checks:
        try:
            verify(a, b, source)
        except AssertionError:
            continue
        raise ValueError("错接未拦截 " + label)
    return len(checks)


def main():
    rows = read(HERE / "trace.csv")
    edges = read(HERE / "edges.csv")
    source = read_sources()
    verify(rows, edges, source)
    print("34 项，20 功能、14 技术、15 主对象。双向 44 和 29，交 26、并 47。外部 13 技术、2 功能。")
    print("49 端点对照旧清单，同号 5、祖先 38、r5 增补 6。")
    print("逐条核对并拒绝偏至另一非空行的引文", citation_tests(rows), "条。")
    audit_catalog()
    print("原 P 19/99、X 24/83，原声明 230，试点及本版端口各 252。")
    exercises()
    print("独立算例核对入口、时间、双线、覆盖、投产、预测及自主分母。")
    print("检出删项及错接", mutation_checks(rows, edges, source), "组。逐条业务验法另见两表。")


if __name__ == "__main__":
    main()
