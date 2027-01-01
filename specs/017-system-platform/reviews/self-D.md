# 20D 作者自查

017 r1 · T008 · [访问判据](../access.md) · [判例](../contracts/access.json) · [公共样例](../contracts/core.json) · [接口](../contracts/api.json)

## 复算方法

在仓库根用 Python 3 标准库运行以下代码。只读设计文件，不调用服务。各反例从同一合法基线重置，按原许可、变动项和时间求可读集合，再对照期望。验例中的字母指完整许可的短索引。时间均为相同格式的 UTC 毫秒，可直接比较。

```python
from pathlib import Path
from copy import deepcopy
import json
root = Path("specs/017-system-platform/contracts")
def unique(pairs):
    assert len(dict(pairs)) == len(pairs)
    return dict(pairs)
def read(name):
    return json.loads((root / name).read_text(), object_pairs_hook=unique)
j = read("access.json")
f, c = j["fixture"], read("core.json")["fixture"]
contract = read("api.json")
api = {x["id"]: x for x in contract["cases"]}
control = contract["control"]
assert control["schema"] == "Control/v1"
check, = control["example"]["client"]
clear, deny = control["example"]["server"]
assert (check["type"],clear["type"],deny["type"]) == ("Check","Clear","Checked")
assert (check["seq"],clear["seq"],deny["seq"]) == (1,1,2)
assert clear["body"]["scope_generation"] == check["body"]["view"]["scope_generation"]
assert deny["body"] == {"check_id":check["body"]["check_id"],"status":"deny"}
v1 = read("../../007-professional-workbench/contracts/api.json")
for t in ("W11Constraint","W11Subset","W11DispositionState"):
    assert t in v1["types"]
assert "N22" not in j["rules"]["link_kinds"] and "71" in j["rules"]["link_kinds"]
assert f["resource"] == c["result_ref"] and f["source"] == c["scope"]["source_ref"]
assert f["observer"] == c["scope"]["observer_ref"]
assert f["cutoff"] == [c["scope"]["cutoff_ms"], c["scope"]["cutoff_order"]]
for key, reader in zip("ab", c["readers"]):
    g = f["grants"][key]
    assert (g["account"], g["person"], [g["pin"]], g["until_at"]) == (
        reader["account_id"], reader["person_id"], reader["chain"], reader["expires_at"])
    assert reader["space_id"] == f["space_id"] and reader["purpose"] == f["purpose"]
block = f["block"]
assert {"grant_ref":block["target"],"generation":block["generation"]} == c["revoke"]["pin"]
assert block["blocked_at"] == c["revoke"]["at"] == f["times"]["revoke"]
assert api["C1"]["request"] == c["pre_revoke_claim"]["request"]
assert api["C2"]["response"]["data"]["receipt_only"] is True
assert api["C3"]["response"]["data"] == c["pre_revoke_claim"]["receipt"]
assert api["C4"]["http"] == 404 and "data" not in api["C4"]["response"]
assert api["C5"]["response"]["data"]["ref"] == block["disposition_ref"]
def readable(row, key):
    g = f["grants"][key]
    now = f["times"][row["at"]]
    if not g["from_at"] <= now < g["until_at"]:
        return False
    if row.get("block_a") and now >= block["blocked_at"] and g["pin"] == c["revoke"]["pin"]:
        return False
    if row.get("block_source") or row.get("left") == g["member"]:
        return False
    return (all(row.get(k, f[k]) == f[k] for k in ("space_id","resource","action","purpose","observer"))
        and all(row.get(k, g[k]) == g[k] for k in ("account","person"))
        and set(row.get("fields", f["fields"])) <= set(f["fields"]))
sets = []
for row in j["read_cases"]:
    actual = [k for k in row["try"] if readable(row, k)]
    assert actual == row["allow"], row["id"]
    sets.append("".join(actual) or "-")
print("read", *sets)
l = j["controlled_link"]
def linked(x):
    return (l["from_at"] <= x["at"] < l["until_at"] and not x.get("link_revoked")
        and x.get("current_generation",7) == l["grant"]["generation"]
        and all(x.get(k,l[k]) == l[k] for k in ("account","point","space_id","purpose","target")))
links = [linked(x) for x in l["checks"]]
assert links == [x["allowed"] for x in l["checks"]]
co = j["correction"]
def replay(x):
    i = co["intent"]
    if x["operation_key"] != i["operation_key"]:
        return "new"
    return i["receipt"] if all(i[k] == x[k] for k in ("person","identity_generation")) else "unavailable"
results = [replay(x) for x in co["checks"]]
assert results == [x["result"] for x in co["checks"]]
tr = j["controlled_transfer"]
assert tr["source"]["space_id"] != tr["target"]["space_id"]
required = set(tr["required"])
checks = [required <= required.difference(x["missing"]) for x in tr["checks"]]
assert checks == [x["can_read"] for x in tr["checks"]]
print("link", *map(int,links), "identity", *results, "transfer", *map(int,checks))
ln = j["lineage"]
edges = ln["needs"]
assert all(set(deps) <= set(edges) for deps in edges.values())
sizes = []
for row in ln["checks"]:
    invalid = set(row["blocked"])
    while True:
        more = {item for item, deps in edges.items() if invalid.intersection(deps)} - invalid
        if not more:
            break
        invalid.update(more)
    assert invalid == set(row["affected"]) and not invalid.intersection({"paid", "other"})
    sizes.append(len(invalid))
print("blocked", *sizes)
ex = j["personal_export"]
a = ex["actual"]
out = [a,a[:-1],a+a[:1],deepcopy(a),deepcopy(a)]
out[3][0]["body"]["attachments"][0]["other_person"] = "hidden"
out[4][0]["body"]["attempt"] = 2
def norm(rows):
    assert len(set(x["item"] for x in ex["expected"])) == len(ex["expected"])
    return sorted(rows,key=lambda x:x["item"])
export = [norm(rows) == norm(ex["expected"]) for rows in out]
assert export == ex["allowed"]
r = j["recovery"]
def ready(x):
    return (x.get("log",r["log"]) == list(range(r["base"]+1,r["latest"]+1))
        and sorted(x.get("present",r["required_blocks"])) == sorted(r["required_blocks"])
        and x.get("pending_managed",0) == 0
        and all(x.get(k,True) for k in ("latest_proof","applied_block","old_primary_fenced",
                                      "index_complete","legal_control_ok")))
restore = [ready(x) for x in r["checks"]]
assert restore == [x["ready"] for x in r["checks"]]
print("export", *map(int,export), "restore", *map(int,restore))
```

## 运行实得

本次在同一目录读取 access、core、api 与 007 类型，断言全部满足。输出如下。1 表示该动作获准，0 表示拒绝。read 中 a、b 对应原 gr1、gr2，c、d 分别是重签后的新代，横线表示本次尝试均拒绝。

```text
read ab b - bc - b - - - - b - b d - - -
link 1 0 0 0 0 0 identity rc1 unavailable unavailable new transfer 1 0 0 0
blocked 5 2 4 3 17
export 1 0 0 0 0 restore 1 0 0 0 0 0 0 0 0 0
```

| 预期 | 复算结果 |
|---|---|
| 同一投影 D01～D17，撤单代、撤共同来源、换空间及目的、换人、换字段或修订各自可区分 | 00:01 撤 a，只余 b。另撤共同来源两路均拒。00:03 已另签 c 时旧代 a 仍拒。01:00 恢复只有 b。次日原代过期，只给已另签的 d。申请另一观察者或 res1@2 均拒 |
| 具名 N38 不可扩窗或转发，换绑后原意图不继承，跨空间缺一端不开放 | 六次单题入口只有首例允许。先后更正 p01 → p03 → p01，旧回执只在初始身份可取，新人对另一事项可用新键。受控转交三种缺证均拒 |
| 逐边传播撤回并保留独立权 | 五次分别封 5、2、4、3、17 个节点，逐个比集合。撤 n38 不封 direct，撤 exportGrant 封 x1 和 s2read，撤 source 连同 s2read 一并封，paid 与 other 均不受这五次撤回影响 |
| 个人包按独立清单验内容，恢复日志必须连续且禁止实际生效 | 同内容调序获准。漏项、重复、嵌套第三方标识、改首答次数全拒。日志齐全且全部恢复条件满足才可开流。含末号却缺 42、缺最新证明、缺禁止落地或缺块等九种条件均拒 |

## 纸面反查与限制

- API C1～C5 对照原单，认领后 wi1@4，不因重放生第 5 版。单查 rc1 不带 receipt_only。撤 gr1 后本人查旧单得 404。另有安全回执权的 uA 首投触发切代，只收 rcA 和 ER07/e1@1，不得沿用旧视图。N22 不在 N38 目标白名单，链接例改用另授的 71。
- 对照 [服务 §4](../services.md) 与[前端时序](../frontend.md)。设片 1 已交发送边界，片 2 仍在队列，片 3 尚未生成。其间撤权提交，片 2、3 不再放行。片 1 若撤后才到，隔离后复核必拒。脚本核过 Control/v1 给出的分支，Clear 指向该帧原代，随后同检查号的 Checked 为 deny，禁止安装。另推撤前已发 allow，撤后先于 Clear 到达且本地仍有效，设备可能短暂显示，单列在途。已收 Clear 再执行旧回调，或控制连接存疑，则清场并拒绝复显。前一窗口不计作服务撤后新放行。已合法取得的独立件记录通知及确认或未知。若要强制即时撤回，发布前即拒独立复制。依赖在线校时的限期包断网也拒开。
- ER07 处理十处受管位置，八处移除、一处有依据隔离、一处备份清退失败。先保持部分失败，只重试该备份，核原位置回执及反查禁读后才可完成。若隔离依据缺失则至少还有一处未清。账务服务可凭独立授权核最少收费事实，无法借其取原题。
- 同名两队，甲授教案编辑，乙仅授访客摘录。切乙后点名甲稿、查甲计数、从通知恢复私评都不放行。甲降权后，即使用原账号重放先前编辑键也不能再写。作者另号申请终审同件，按同一实际人拒绝。
- 脚本只复算合成许可、依赖集合、约束门槛及报文关系。多节点互斥、授权服务、持久审计、实际清理、离线时钟、断网双真机、实物摘要校验和灾备切换仍需工程验证。未代签专题和全局评审。
