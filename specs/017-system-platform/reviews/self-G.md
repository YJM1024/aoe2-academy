# 20G 运维作者自查

017 r1 · T011、T013 · [操作顺序](../operations.md) · [恢复输入](../contracts/recovery.json) · [容量输入](../examples/loads.json)

在仓库根执行下列 Python 3 标准库代码。脚本只读本版合成输入，依靠独立预期集合和摘要核恢复副本，按 D 的半开许可窗计算可读项。每个故障从未改变的副本重新开始。脚本中的证明开关表示演练所给条件，真实服务必须取得对应凭据。

```python
from pathlib import Path
from hashlib import sha256
from datetime import datetime
from collections import Counter
from math import ceil
from fractions import Fraction as F
import json

p = Path("specs/017-system-platform")
def exact(pairs):
    assert len(pairs) == len(dict(pairs))
    return dict(pairs)
def load(name):
    return json.loads((p / "contracts" / (name+".json")).read_text(), object_pairs_hook=exact)
def digest(x):
    return sha256(x.encode()).hexdigest()
def utc(s):
    return datetime.strptime(s,"%Y-%m-%dT%H:%M:%S.%fZ")
a, core, x = load("access"), load("core")["fixture"], load("recovery")
b, obs, cold = x["base"], x["observed"], x["cold"]
af, ar = a["fixture"], a["recovery"]
assert all(b[k]==ar[k] for k in ("base","latest","log","required_blocks"))
assert af["resource"] == core["result_ref"] == b["resource"]
assert af["block"]["event_id"] == b["deny_set"][0] and b["deny_at"]==41
assert b["space_id"] == core["space_id"] == "s1"
assert af["block"]["target"] == af["grants"]["a"]["pin"]["grant_ref"]
assert af["block"]["generation"] == af["grants"]["a"]["pin"]["generation"]
assert b["deny_set"] == ["revoke-a"] and b["confirmed_loss_max"]==0
assert b["alarm_deadline_s"]==300
assert obs["log"]==b["log"] and set(b["proof_blocks"])==set(b["required_blocks"])

def inspect(run, change):
    w=x[run]
    o=obs.copy()
    latest=b["latest"]
    records=b["proof_records"].copy()
    grants={k:af["grants"][k] for k in ("a","b")}
    if run=="renew":
        latest=w["latest"]
        records[str(latest)]=w["added_sha256"]
        o.update(log=w["log"], records=obs["records"]+[w["added"]])
        grants["grant-cold"]=w["grant"]
    assert set(change) <= set(o)
    o.update(change)
    if not o["old_primary_fenced"] or o["old_io_accepted"] or o["old_send_accepted"]:
        return "fence"
    if not (o["latest_proof"] and o["deny_proof"]):
        return "authority"
    seq=list(range(b["base"]+1,latest+1))
    if (o["log"]!=seq or len(o["records"])!=len(seq) or
        {str(i):digest(v) for i,v in zip(seq,o["records"])}!=records):
        return "journal"
    if (Counter(o["present"])!=Counter(b["required_blocks"]) or
        len(o["bytes"])!=len(o["present"]) or
        {i:digest(v) for i,v in zip(o["present"],o["bytes"])}!=b["proof_blocks"]):
        return "inventory"
    if (o["applied_at"]!=b["deny_at"] or o["applied_set"]!=b["deny_set"]
        or o["pending_managed"] or not o["clock_ok"]):
        return "deny"
    if not (o["index_complete"] and o["cache_purged"]):
        return "rebuild"
    if not (o["archive_durable"] and o["sync_durable"] and o["audit_durable"]):
        return "durability"
    if o["diff_count"] or o["confirmed_loss"]>b["confirmed_loss_max"]:
        return "compare"
    if not o["inflight_accounted"] or o["replay_sends"]:
        return "inflight"
    if not o["final_cut_matches"]:
        return "recut"
    at=utc(w["check_at"])
    readable=[k for k,g in grants.items() if o["upstream_ok"] and o["new_session"] and
              o["new_view"] and utc(g["from_at"])<=at<utc(g["until_at"]) and
              g["pin"]!=af["grants"]["a"]["pin"]]
    if o["old_access_accepted"] or not o["legal_control_ok"] or not readable:
        return "probe"
    return readable

for r in ("hot","cold","renew"):
    w=x[r]
    result=inspect(r,{})
    assert isinstance(result,list) or result=="probe"
    t=int((utc(w["check_at"])-utc(b["fault_at"])).total_seconds())
    ready=isinstance(result,list)
    goal=1800 if r=="hot" else 604800
    assert (w if r=="hot" else cold)["target_s"]==goal
    assert w["expected"]==dict(data_ready=True, readable=result if ready else [],
                               open=ready, elapsed_s=t, met=ready and t<=goal)
    print(r,result,t)
assert utc(af["grants"]["d"]["until_at"])<utc(cold["check_at"])
assert x["renew"]["grant"]["pin"]["grant_ref"]["id"]=="gr-cold"
assert sum(x["hot"]["stage_s"].values())==1200
mutations=x["faults"]
assert [v["id"] for v in mutations]==["G%02d"%i for i in range(1,33)]
for v in mutations:
    assert inspect(v["run"],v["set"])==v["stop"], v["id"]
    assert isinstance(inspect(v["run"],{}),list)
for v in ar["checks"]:
    fields={k:val for k,val in v.items() if k!="ready"}
    if fields.pop("applied_block",True) is False:
        fields["applied_set"]=[]
    assert isinstance(inspect("hot",fields),list)==v["ready"]
print("faults",len(mutations),"D",len(ar["checks"]))

g=json.loads((p/"examples/loads.json").read_text())
profile=next(i for i in g["profiles"] if i["id"]=="10m")
storage=g["storage"]
kib=1024*sum(storage[k] for k in ("raw_mib","state_mib","projection_mib"))+storage["index_kib"]
assert kib==cold["kib_per_game"] and profile["games"]==cold["games"]
mib=F(kib*cold["games"],1024)
raw=mib/(1024*cold["effective_gib_s"])
extra=sum(cold["extra_s"].values())
assert ceil(raw)+extra==432000 and 2*ceil(raw)+extra==827661
assert mib/profile["disk_mib_s"]>604800
assert ceil(F("1711213667.125")/4096)==417777
print("cold",float(raw),extra,float(mib/1024/(604800-extra)))

cfg=x["config"]
case=load("api")["internal_cases"]["I3"]
assert case["commit"]["response"]==case["inspect"]["response"]
assert case["conflict"]["response"]["error"]=="conflict"
assert case["preview"]["response"]["current"]==cfg["restore_settings"]
assert case["commit"]["response"]["config_ref"]["revision"]==cfg["committed"]
assert cfg["node_loaded"]!=cfg["committed"] and cfg["expected"]=="isolate_node"
assert cfg["new_revision"]==cfg["revert_from"]+1==cfg["committed"]+1
for s in x["software"]:
    action=("reject_shadow" if not s["switched"] and s["diff"] else
            "fix_forward_closed" if s["diff"] or not s["lossless"] else
            "reverse_then_revalidate" if s["new_writes"] else "fence_and_revalidate")
    assert action==s["action"]

v,rc=x["release"],core["release_case"]
slots=[z["domain"]["channel"] for z in rc["slots"]]
assert v["prior"]==rc["heads_before"]==[2]*4 and v["teaching"]==rc["teaching_head"]==2
for missing in slots+[None]:
    ids=[i for i in slots if i!=missing]
    active=ids==slots
    heads=[4]*4 if active else v["prior"]
    deliveries={(c,i) for c in v["recipients"] for i in ids if active}
    assert heads==v["activated" if active else "failed"]
    assert len(deliveries)==(8 if active else 0)
assert set(v["retry"])==set(v["recipients"])-set(v["first_ack"])=={"B"}
assert v["readback"]==["A"] and not v["adopted"]
for t in v["rollback"]:
    assert (t["current"], t["target"])==(5,4)
    assert t["events_per_slot"]==int(t["eligible"])
    assert t["head"]==t["current"]+t["events_per_slot"]

m,j,f=x["money"],load("jobs")["M1"],load("models")["M1"]
assert m["send_key"]==j["send_key"]==f["key"]["send_key"]
assert m["run"]==j["work"]["run_ref"]["ref"]["id"]=="runM"
assert m["cap"]==j["cap"]==f["meter"]["cap"]==600
assert [m[k] for k in ("snapshot_s","takeover_s","late_s","select_s","bill_s")]==[10,30,35,36,40]
timeline={row[0]:row for row in f["timeline"]}
for e in j["events"]:
    row=timeline[e["at_ms"]//1000]
    assert row[2:6]==[e[k] for k in ("sends","held","spent","available")]
    assert row[-1]==e["selected"]
h,r,c,z=[m[k] for k in ("initial_upper","receipt","conflict","resolved")]
assert h==120*2+40+30*4 and r==100*2+20+20*4
amounts=[(h,0),(0,r),(0,r),(max(0,max(h,c)-r),r),(0,z)]
assert len(amounts)==len(m["expected"])
for t,(held,posted),w in zip((10,40,41,42,44),amounts,m["expected"]):
    state=[held,posted,m["cap"]-held-posted]
    assert state==timeline[t][3:6]==[w[k] for k in ("held","booked","remaining")]
    assert timeline[t][2]-timeline[10][2]==w["new_sends"]==0
assert [i[3] for i in f["branches"] if i[0]=="MARKED_NO_PROOF"]==[0]
print("PASS config, software, four slots, M1")
```

## 作者实跑记录

本轮在仓库根以 Python 3 直接执行上段，输出如下。两份文档的本地文件链接逐一检查可达。

```text
hot ['b'] 1200
cold probe 432000
renew ['grant-cold'] 432000
faults 32 D 10
cold 395660.400390625 36339 2.7840812325955517
PASS config, software, four slots, M1
```

- **失效与合法对照**　G01～G32 均命中预期首个停点，复原输入均可回到对应合法分支。D 的 10 例独立投到同一判定。43 与 41 分别为最新业务提交和最后一条禁止变更，禁止集合少一项或同计数换成他人均应拒绝。热例 b 可读。冷例到探针处止，432000 秒是检查时间。另授后才进入演练成功分支。
- **时间和保护**　按原值计算，单份基础量上取整至秒，另计 36339 秒，串行两次共 827661 秒。四档保护条件由容量作者另验。G1 扩展量在本自查只按容量文档给出的单份数折算，不复用容量代码。告警 300 秒是目标，送达待实测。
- **回退和未决**　核 I3 已提交结果、旧节点、回退新修订及 S1～S5。四槽逐一缺索引均为零投递，合法组每方四条。账务用 E 的毫秒序列逐点核 F 的秒级轨迹，再算 5 个关键余额。第 10 秒是实发已证但受理及费用未知，可能已发尚无 N25 是另一分支。
- **未验范围**　测试运行的是作者复算代码。未运行平台安装、网络分区、真实旧主拒写、时钟故障、同步持久化、清理、实物迁移、恢复、告警或生产授权、发单和账务。实际吞吐与最长故障窗口待工程验证。本记录不代独立复核。
