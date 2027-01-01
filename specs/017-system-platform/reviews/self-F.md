# 20F 作者自查　模型通道与收费

017 r1 · T010、T013 · [正文](../models.md) · [输入](../contracts/models.json) · [共同任务](../contracts/jobs.json)

**核验范围。** 作者用合成值核对契约、算术及 SQL 约束。未接真实提供方或生产账，未测外部受理、隐私处理、并发持有与服务性能。本文不代独审。预检时曾以 classify 简写步骤，按 016 的完整五项编码修订 E、F。另补齐 Prepare 的预分配顺序，明确部分受理与完整终局为独立分支。

| 项目 | 预期与复核结果 |
|---|---|
| 发送与迟到 | 双摘要与 016 规范投影一致。E 与 F 的开始、工作、原发与核验键、共同七个时点的实发、选件、占用、实结和可用相同。+36 只选候选，+40 才首次结清。两种撤权和两个取消时点均为选件 0、净结 300 |
| 账务 | 12 时点按分录顺推和 16 个分支余额守恒。原占 400，首结 300，争议补占 100，裁定补 50，净 350、余 250。账前冲突不再补占，超额 650 后余 −50 并冻结。未定位回执须先隔离 |
| 近似反例 | 四项完整回复只收 i1。核费后才可续 i2～i4，部分受理无可重试项。7 个交叠用例前四项拦截、后三项才进后续判断。独立核 59 秒满窗，60 秒仍须有远端槽 |
| 跨域 | 根限额 600 先占 400，第二笔 400 不准。占 500 分 300、200 后再分 1 拒，首份结 210 余 190。多项收费两次核清余 280、340。跨两笔实结分冲 7 和 2 归零 |
| 换版 | 两层正例各一，基线、候选与廉价臂的 p95 为 30、37.5、20 ms。候选省 5，仅过本例。廉价臂第二层漏 D，拒绝。未清及污染另按正文挡下 |
| 判据核读 | 对照 §1～4 逐项走 routeChecks。E0 重验撤权和空查，E1、E2 只交能证部分，试评版禁日常，E4 不得用 E3 冒充，未决不得绕路。此项为设计核读，无运行网关 |

**数据库。** 在本功能目录执行 `python3 -B proof/storage.py`，复现 B 的 53 个预期拒绝、外键与完整性检查，含 B 结 7 指 A 拒绝、dc1 追加 2、dc2 跨笔冲零、拒绝重放裁定和重复明细。另建临时 `:memory:` 空库执行 [同一 DDL](../contracts/schema.sql)，按 M1.key 建最小 67、N24、意向与 400 份额。条件更新 ready→maybe_sent 成功一次，重复影响零行。此时 N25 零条、pending_item 一条、占 400。补原实发映射后，错误账户回执触发外键拒绝，替换原账单行号仍被收费事实唯一约束拒绝。按 M1.entries 顺序写 hM、uM、bM、hD、uD、bM2，末态 held=0、spent=350，外键与完整性正常。数据库验证使用隔离的最小关系投影，版本正文及凭据是占位材料。金额由测试端计算，不能据此推断 SQL 会自动判权、验票、检查累计额或阻止出站。

## 复算入口

在 `specs/017-system-platform` 目录用 Python 3 运行下段。脚本核对合成契约，不发请求、不建文件。双摘要仅针对本例无控制字符和集合字段的 JSON。最后应输出 `PASS`。

```python
from pathlib import Path
from decimal import Decimal
from hashlib import sha256
import json, re
def unique(pairs):
    obj = dict(pairs)
    assert len(obj) == len(pairs)
    return obj
def read(file):
    return json.loads(Path(file).read_text(), object_pairs_hook=unique)
d = read("contracts/models.json")
m, j = d["M1"], read("contracts/jobs.json")["M1"]
k, pack = m["key"], m["package"]
src = read(Path("contracts") / pack["file"])
for name in ("request", "response"):
    data = src["M1"][name]
    raw = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    assert pack[name+"Digest"] == "sha256:c1:" + sha256(raw).hexdigest()
assert m["start"] == j["base_utc"]
for f in "space_id branch admission_no item port request_token provider account_key billing_domain send_key remote_id".split():
    assert k[f] == j[f]
for f in ["task", "plan", "run"]:
    ref = j[f+"_ref"] if f != "run" else j["work"]["run_ref"]["ref"]
    assert k[f] == "{kind}/{id}@{revision}".format(**ref)
assert all(k[f] == j["work"][f] for f in ("shard","step"))
assert k["step"]==json.dumps(["M1","SM","classify",1,0],separators=(",",":"))
for f,a in zip(("producer","verifier"),j["attempts"]):
    assert k[f] == "N24/{id}@{revision}".format(**a)

z = m["meter"]
b,u,p = z["bounds"], z["observed"], z["price"]
hold = sum(p[i]*b[i] for i in p) + b["extra"]
v = [u["totalInput"]-u["cacheRead"]-u["cacheWrite"], u["cacheRead"], u["cacheWrite"],
     u["totalOutput"]-u["reasoningIncluded"], u["reasoningIncluded"]]
assert min(v)>=0 and v == z["w11"]
amount = p["I"]*v[0]+p["C"]*sum(v[1:3])+p["O"]*sum(v[3:])+u["extra"]
e = m["finalBill"]["evidence"]
assert (hold,amount) == (400,Decimal(e["amount"])) == (400,300)
assert m["fact"] == [k[f] for f in ("billing_domain","provider","account_key","remote_id")]+[e["charge_item"],e["period"]]
assert set(d["ports"]["models.Reconcile"]) == set(m["finalBill"])
bytime = {r[0]:r for r in m["timeline"]}
assert list(bytime)==[0,1,10,30,35,36,40,41,42,43,44,45]
for r in j["events"]:
    t,_,n,h,s,a,_,_,selected = bytime[r["at_ms"]/1000]
    assert [n,h,s,a,selected] == [r[f] for f in ("sends","held","spent","available","selected")]
held = posted = 0
seen = {}
for t,event,n,h,s,a,known,frozen,selected in m["timeline"]:
    for at,key,kind,x,link,corr in m["entries"]:
        if at != t: continue
        assert key not in seen and x>=0
        if kind=="reserve":
            assert (link is None and x==hold) or (link=="bM" and x==max(0,max(350,hold)-posted-held))
            held += x
        elif kind=="release":
            assert seen[link]==("reserve",x)
            held -= x
        else:
            assert kind=="settle" and seen[link][0]=="reserve"
            assert (not corr and x==amount) or (corr==["cM","delta"] and x==350-posted)
            posted += x
        seen[key] = (kind,x)
    assert [held,posted,z["cap"]-held-posted]==[h,s,a]
    assert [n,known,frozen,selected]==[int(t>=1),t in (40,41,44,45),t in (42,43),int(t>=36)]
assert len(seen)==len(m["entries"])==6
branches={r[0]:r for r in m["branches"]}
assert len(branches)==len(m["branches"])==16
for key,start,t,n,h,s,a,known,frozen,selected,action in branches.values():
    assert start in bytime and start<t and a==z["cap"]-h-s
    if not n and not known: assert h==hold and action=="lookup_only"
    if key.startswith(("CANCEL","REVOKE")): assert (n,s,selected)==(1,amount,0)
assert branches["CONFIRMED_OVERRUN_650"][6:9]==[-50,True,True]
print("M1",len(bytime),len(branches),len(seen),held,posted,z["cap"]-held-posted)

b = d["batch"]
ok = [x for x in b["items"] if [y for i,y in b["fragments"] if i==x]==["ok"]]
assert ok == b["terminal"]["selected"] == ["i1"]
assert not b["partial"]["retry"] and not b["terminal"]["retry"]
assert [x for x in b["items"] if x not in ok]==b["terminal"]["invalid"]==b["afterBill"]["retry"]
old = d["overlap"]["pending"]
for case,root,who,items,(lo,hi),expect in d["overlap"]["cases"]:
    intersect = max(lo,old["window"][0]) < min(hi,old["window"][1])
    overlap = root=="?" or (root==old["origin"] and who==old["subject"] and set(items)&set(old["members"]) and intersect)
    assert expect==("block" if overlap else "eligible")
r = d["registry"]["rateWindow"]
for t,expect in r["thirdRequest"]:
    req=[x for at,x in r["requests"] if t-r["seconds"]<at<=t]
    fits = len(req)+1<=r["requestCap"] and sum(req)+150<=r["tokenCap"]
    assert fits == (expect=="eligible_if_slot")
l = d["ledgerCases"]
root = l["root"]
eligible = root["cap"]
for x,y in zip(root["requested"],root["committed"]):
    assert y==(x if x<=eligible else 0)
    eligible -= y
assert eligible==root["available"]
split = l["split"]
assert sum(split["shares"])==split["hold"]<sum(split["shares"])+split["excess"]
assert split["available"]==split["cap"]-split["closeFirstAt"]-split["remainingHeld"]
multi = l["multi"]
h,s = multi["hold"],0
for (_,reserved,billed),label in zip(multi["parts"],("afterFirst","afterLast")):
    h-=reserved
    s+=billed
    assert [h,s,multi["cap"]-h-s]==multi[label]
rev = l["reverse"]
original = {rev["initial"][0]:rev["initial"][1], rev["increase"][1]:rev["increase"][2]}
assert len(rev["rows"])==len(original)
for key,x,(decision,linked) in rev["rows"]:
    assert decision==rev["ruling"][0] and 0<x<=original[linked]
    original[linked]-=x
assert sum(original.values())==rev["expectedNet"]==0
q = d["quality"]
truth = dict(zip(q["order"],q["reference"]))
for name in ("baseline","candidate","cheap"):
    row = q[name]
    ans = dict(zip(q["order"],row["labels"]))
    p95 = sum(x*w for x,w in zip(sorted(row["ms"])[-2:],(0.25,0.75)))
    tp = [sum(truth[x]==ans[x]==q["positive"] for x in g) for g in q["slices"]]
    assert (tp,p95)=={"baseline":([1,1],30),"candidate":([1,1],37.5),"cheap":([1,0],20)}[name]
    print(name,tp,p95,row["MU"])
for link in re.findall(r'\]\(([^)]+)\)',Path("models.md").read_text()):
    assert Path(link.split("#")[0]).is_file(),link
print("PASS")
```
