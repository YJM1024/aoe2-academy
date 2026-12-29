# 15G · 作者自查与专题内审

**008 r1 · T017–020 · FR-001、008–010 · SC-002、003 · 2026-12-27**

replay_g 编写[扩展](../extensions.md)、[样例](../contracts/extensions.json)，完成专题内审和本页核算。组内 analysis 编写并复核[统计与回程](../analysis.md)，access 编写并复核[访问](../access.md)。三人均属作者组。结论只适用于本版设计与离线演算，非作者独审与联审由主会话另记。

## 核对结果

|输入、问题和预期|实得与反例|
|---|---|
|T017 · 从新入口查两条路线，检验 6 类插件各自收到什么|下方脚本核 10 对宿主请求、6 个登记和 8 个投影。r04、r07 同为 26:22 第 1 组，A 西坡、B 渡口、m1 编队、计划迟到 22 秒。ta 和 tb 分属不同实例，外路 42 秒、近路 18 秒。tc 只得 25:36 收报。f09 的 delta 只收交接差，pick 和 step 连对象号与真实事件键也未收到|
|T017 · 冲突、换域和异常后基本操作仍可用|按 lifecycle 查冲突保留 i1、新项交付 0 次，撤 i1 后由 i2 重开，切 U 再开 i3。逐条走查 9 支。无共同版本、无条件表能力、u04 无后锚均不交付。超时停实例，过期 ta 不提交。把 tc 收报画成持续阻断应撤层，保留 a5 的合法基础关系。b05–07 如下|
|T018 · [FG-01](../contracts/cases.json) 与 [f01–12](../contracts/session.json) 按不同参照复算|U 25:12 同组余 6 秒，误差跨截止则余量未知。25:34 全图证实，U 25:36 才收报。实际行程 42 秒，晚 22、12 秒。去破口或撤对时只停后项及依赖。全图封路与压门交集 20 秒不证明因果。M05 仅定位，back4 回 vf2／r1，back3 再回 q3、curve8。读报告、跨局和分支逐次另验|
|T018 · V2、F31 · [SG-02](../contracts/world.json) 另授完整窗，独立核有效时长|第 2 组 90 木等待，第 3 组才在产。[2000,3000) 受理 1 次，60 次／游戏分钟，积分 103500 除 1000 得 103.5 木。换 [2000,6000) 取有效 3000 毫秒，得 114.5 木，整窗未知。只剩 [4000,5000) 分母为零。原 s10 只支持点查|
|T017–019 · F32、F33 · s03–12、b05–07 失视与拒绝|d6 一次完工声，d7 不含 7#1 现见项，末见仅 1000，停跟随，副镜不变。旧订阅不覆盖 d8，d10 缺窗，d11 不承接旧代。b05、06 仅请求号不同，保留 d11 原清单。逐一去掉保留回执字段均不符合本例。b07 不等待单独撤权即清域|
|T019 · 导入、F34、F36、E6|按条文分别走普通原件仅命令、同件改名、异版冲突和状态包首段缺基准。独立裁片按 U 及左界逐行筛得受理、实启、进度三条，受理在基准已含，未含片外下令、退款。实况各块下界 2100、4600、4100，连续后为 2100、4600、4600。只改第二块首次有效接收到 4800，后两块均延至 5800。受控失联立即清场|
|T019 · 按访问稿逐项走 F75、L2、F76、F77|断点 [2100,2] 回等待。甲的 Q1 只到 U 25:12 组 1，无 24:48 计划原行。第 7 代旧链撤回不能带走副本或误停独立第 8 代。独立无提示分支 qa1 重试只查原记录 0.7，改答冲突，qa2 复习单列 0.9。故意留受管索引即仍为部分失败，不能凭空列表报删除完成|

## 发现、修复与复验

1. 原 f01 只授 all，回执不足以支持切 U 和查通行条件。单开 fileRoute，补到场锚、发布者与声明、条件来源、r07 新投影和 r08 的 resume。核 r09 无 world、无 navigate，r10 仍只查交接差。缺通行证据时撤 notice，保留独立可读的条件。
2. 初稿窗参数与右端语义、库存主体、跨线归属和报告句键不够清楚。现以数组指定左闭右开窗，工坊查受理，另按 A 查库存。逐毫秒重算两窗通过。教学报告定位到第 03 章「路线影响」原文，未声称有发布句键。
3. 初稿 s12 容易读成只可选 7#2，裁片键、流接收人及示例首答分支交代不全。现按本域清单保留 1#1、2#1，7#2 另选。裁片只用片内键，明确可信接收方与首次有效收到，qa1 不借提示。重查原行、E6 和题次通过。
4. 未验证生产权限与隔离、真在赛流、实际引擎、冷开与双机、真实首答并发或删除、性能、真机和真人。原型另验。下方脚本是样例核对器，不模拟服务、调度或显示。表内未直接断言的行为按条文走查。

## 复算入口

从仓库根目录将本页唯一的 Python 代码块交给 Python 3 标准输入。只读核卷样例。保留条件按 b05–07 的精确回执比较。

```python
from pathlib import Path
from itertools import accumulate
import json
root = Path("specs/008-browser-replay")
f, w, s, x = [json.loads((root/"contracts"/(n+".json")).read_text()) for n in ["cases","world","session","extensions"]]
evt = {e["id"]:e for e in f["events"]}
point = lambda e: [e["at_ms"],e["prefix"]]
key = lambda e: (e["viewKey"],e["snapshot"])
all_rows = x["ar"] + s["fg"] + s["sg"] + s["frozen"] + s["branches"]
r = {t["in"]["request"]:t["out"] for t in all_rows if "in" in t}
a = {t["in"]["request"]:t["in"] for t in all_rows if "in" in t}
for i,t in enumerate(x["ar"]):
    q, v = t["in"],t["out"]
    assert q["request"] == v["request"] == f"r{i+1:02d}"
    assert q["epoch"] == v["epoch"] == [1,1,1,1,1,2,3,4,4,4][i] and v["status"] == "ok"
    op = q["action"]
    if op == "open":
        assert q["offer"] == prev["offer"] and q["observer"] in prev["observers"]
    elif op == "discover":
        assert q["entry"]["fileKey"] == "fileRoute" and v["version"] in q["versions"]
        if i: assert key(q["entry"]["resume"]) == key(prev)
    else:
        assert op in actions and key(q) == key(prev)
        if op == "stats":
            assert key(q) == key(v) and q["metrics"] == ["late_goal_ms"]
            assert v["metrics"] == [r["f09"]["metrics"][1]]
    if "actions" in v: actions = v["actions"]
    prev = v
assert r["r03"]["cameras"] == r["r07"]["cameras"] == r["f08"]["cameras"]
assert r["r04"]["selection"] == r["r07"]["selection"] == r["f08"]["selection"]
assert r["r06"]["returnKey"] == a["r07"]["returnKey"] and r["r06"]["anchor"] == r["f10"]["anchor"]
assert "navigate" not in r["r09"]["actions"] and "world" not in r["r09"]["tracks"]
cat = {m["id"]:m for m in x["catalog"]}
assert len(cat) == len(set(m["kind"] for m in cat.values())) == 6
by_ticket = {m["send"]["ticket"]:m for m in x["samples"]}
assert len(by_ticket) == len(x["samples"]) == 8 and {m["id"] for m in x["samples"]} == set(cat)
for token,m in by_ticket.items():
    c = cat[m["id"]]
    send, reply, grant = m["send"],m["reply"],set(m["grant"])
    assert set(c["required"]) <= grant <= set(c["required"] + c["optional"])
    assert set(send) == grant | {"ticket"} | (set() if c["kind"] in ["input","control"] else {"at"})
    assert reply["ticket"] == token and set(reply) == {"ticket",*c["emit"]}
    if "at" in send: assert send["at"] == point(r[m["after"]])
trip = evt["route"]
ms = lambda path: trip["prep_ms"] + trip[path+"_u"]*1000//trip["speed_u_s"]
assert set(x["catalogSource"]["names"]) == set(cat)
assert (ms("short"),ms("outer")) == (18000,42000)
assert evt["plan"]["due_ms"] - ms("outer") - evt["receipt"]["at_ms"] == 6000
for token,source,notice,style in [("ta","r02","block","blocked"),("tb","r07","block","blocked"),("tc","r09","confirm","report")]:
    v,m = r[source],by_ticket[token]
    n = v["routeEvidence"]["notice"]
    assert n["event"] == notice and point(n) == point(evt[notice]) and v["observer"] in evt[notice]["audience"]
    assert ("through" in n) == (notice == "block")
    send = m["send"]
    assert send["paths"] == list(v["scene"]["routes"]) == list(f["map"]["routes"])
    assert send["notice"] == {"kind":n["kind"],"zone":"F","at":point(n),"ref":"n"}
    assert send["terms"] == {**{k:trip[k] for k in ["short_u","outer_u","speed_u_s","prep_ms","short_requires_clear","outer_guaranteed_to_due"]},"due_ms":evt["plan"]["due_ms"],"ref":"c"}
    notes = m["reply"]["routeNotes"]
    assert notes == [{"path":p,"ms":ms(p),"condition":cond,"ref":"c"} for p,cond in [("short","clear"),("outer","toDue")]] + [{"zone":"F","style":style,"ref":"n"}]
    if token=="tc": assert "1534000" not in json.dumps([v,m])
assert by_ticket["td"]["send"]["selectedHP"]["value"] == r["s03"]["scene"]["objects"]["7#1"]["hp"]
assert by_ticket["te"]["send"]["phase"]["stage"] == r["f06"]["stage"]
assert by_ticket["tf"]["send"]["goalDelta"]["value"] == evt["arrive"]["at_ms"]-evt["plan"]["due_ms"] == 22000
assert by_ticket["tg"]["reply"]["selectOnce"] == "item" and a["s04"]["selection"] == [{"object":"7#1"}]
assert by_ticket["th"]["reply"]["seekOnce"] == "next" and r["f05"]["next"].items() <= a["f06"].items()
assert r["u04"]["next"] is None
active = {}
for op in x["lifecycle"]:
    if "drop" in op:
        del active[op["drop"]]
    elif op.get("status") == "conflict":
        assert active[op["keep"]] == op["slot"] and op["sends"]==0
    elif "instance" in op:
        assert not active and by_ticket[op["ticket"]]["after"] == op["after"]
        active[op["instance"]] = cat[op["id"]]["slot"]
assert not active
def keep(v, req):
    return v == dict(request=req,epoch=1,status="unavailable",disposition="keep",viewKey="vs",snapshot="d11")
assert [keep(r[k], k) for k in ("b05","b06","b07")] == [True,True,False]
for k in r["b05"]: assert not keep({j:v for j,v in r["b05"].items() if j!=k},"b05")
assert r["s11"]["status"] == "gap" and "7#1" not in r["s12"]["scene"]["objects"]
push = [t["push"] for t in s["sg"] if "push" in t]
assert not push[1]["selection"] and "7#1" not in push[1]["scene"]["objects"]
clip = [e["id"] for e in w["events"] if [2100,2] <= point(e) < [2650,0] and "U" in e["audience"]]
assert clip == ["queue-accept","queue-start","queue-progress"]
stock = {}
for start,stop in w["coverage"]["complete_half_open_ms"]:
    value = next(fr for fr in w["frames"] if fr["at_ms"]==start)["players"]["A"]["resources"]["wood"]
    for t in range(start,stop):
        for e in sorted((e for e in w["events"] if e["at_ms"]==t),key=point):
            value=e["set"].get("players.A.resources.wood",value)
        stock[t]=value
for end,n,mean in [(3000,1000,103.5),(6000,3000,114.5)]:
    values=[v for t,v in stock.items() if 2000<=t<end]
    assert len(values)==n and sum(values)/n==mean
for b,expected in [(3600,[2100,4600,4600]),(4800,[2100,5800,5800])]:
    assert list(accumulate([max(t,r)+1000 for t,r in zip([1000,2000,3000],[1100,b,3100])],max))==expected
print("OK", len(x["ar"]), len(cat), len(by_ticket), clip)
```

本次输出 `OK 10 6 8 ['queue-accept', 'queue-start', 'queue-progress']`。输入依赖沿用[第 3 批冻结稿](b3.md)。以下为本批四件 SHA-256。

```text
a0ec62a53b2c1409ff2d83e971f9a5b70328e76e956bc873591eebce8abef11c  analysis.md
51fcd72cfbdc6469efef23b349e9e6d72fe720c7e1f1366f4200492a14b745f1  access.md
6019155fc2e6bc3bb4d06a486d0f0ecd1a0b463afef42f6f961e54cca656c481  extensions.md
dc60f93afcae689a1ebaf66ae8efd208568753fd3925ff71f536f946580a1434  contracts/extensions.json
```
