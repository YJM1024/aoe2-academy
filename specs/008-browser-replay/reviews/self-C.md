# 15C · 作者自查与专题内审

**008 r1 · T006、T008 · FR-002、004 · SC-002 · 2026-12-27**

专题内审结论为可送 T009 非作者独审与 15B 联审。以下为逻辑报文、数据复算和文档走查。未运行浏览器、真实引擎、实际权限服务、在赛发布、插件或离线导出。

|参与者|交付与复核|
|---|---|
|二级执行 replay_c/session|写 [session.json](../contracts/session.json) 三条顺序链、推送及反例，核查视图承接、可见范围、队列和回程。作者初验版摘要前缀 60b04881c38f|
|15C Leader replay_c|写 [engine.md](../engine.md) 及本文，核 [历史边界](../history.md)、[15A](../state.md)、[第十三阶段候选 M04](../../../outputs/design-pilot/kpx-01/13/0002/out/match.md#m04)。和 15B 对齐 [入口与回程](../product.md)、[交互](../interaction.md)。内审修订报文后从空白客户端重做整组检查|

## 发现与修复

1. 初稿中 2.1 秒受理组的精确前缀没有上游选择来源，且首次播放可选档、退订和暂停不充分。回补 s02 的合法轨点、档位、镜头槽和动作，独立包入口明确目的页。再核 s08 的目标可由 s02 获得，f05 的下令来自 f02.related，受理、实启依次来自前一响应的 next。
2. 首轮对页时 M03 所选席位和到场行容易混淆。按选 A、B 两席，点击 A 的到场行，核 f01.origin 与 f12.origin 逐项相同。只准 all 的入口与另获双视角的切换演算分开。SG-02 主镜跟随时，副镜只看工坊和另选工坊是不同操作，失视时只移除旧斥候。
3. 从 M05 回到 M04 时，不能靠原页缓存还原焦点的证据。补回获准指标、焦点项和依据。专题内审又补了关联锚、访问目标、镜头槽、能力限制。逐字段比对 f02、f11 时首次失败，事件的 group 只在 f11 选区内可见。补齐 f08、f11 的事件编队，f11 重取成员。首轮内审重跑三条链和七个反例通过。
4. 独审退回首轮版，原 b05、b06 与整域失权给了相同的不可用回执，客户端无法判断是否清场。按第 7 节修改，局部拒绝必须同时给经复核的当前域、快照和显式保留指示。新增 b07 复用 b05 的选择，在撤权通知未到的情况下整域拒绝。再验所有原路径和八个分支，处置结果如下。

## 同版逐项核验

|输入与预期|实得|
|---|---|
|初次只持入口给的键。协议、观察者、动作、视图和快照连续，换页递增代次|三链 12、4、13 对请求回执，另有 2 次推送。最后 epoch 分别为 4、1、1。每个开局均来自本链 offer，后续请求基准与前一提交一致。退出或定位后活动订阅数均为 0|
|FG-01 26:22 → 双镜 W、F → 任务 m1 → 同刻三步 → 26:22，核原计划与破口|按 cases.json 重取，25:40 第 1、2、3 组分别对应下令、受理、实启。实际行程 42000 毫秒，计划差 +22000，破口差 +12000。用 back4 取新视图恢复同版、同组、选区、镜头、证据页签与计划差，再用 back3 回 M03 原窗和原行|
|独立教学 u01–u04 在 25:40 截至第 2 组。另演算全图 25:34 切 U|猜第 3 组返回 outside，原快照未变。按 retry 重选第 2 组才显示受理，后锚为空。U 在 25:34 的历史集合只有 plan、receipt、ready、route，无 block。切视角仍在受理前缀时不得自动进入实启|
|SG-02 依 world.json 从合法前帧逐项应用变化，只读 U 的可见对象和敌方白名单|核 0、1000、1450、1500、2100 第 2 组、5000 六处投影与原件一致。跳入 1000 没有单次声。d5 → d6 只有工坊完工提示，d7 失视清斥候，末见仍为 1000 的 [5.5,3.5]，副镜未变。2100 三组和 2650 依次为 120、90、90、120 木，s10 等待队列与第 2 组相同。s11 命中缺窗，s12 仅可另选 7#2|
|逐项改一条件检查八个分支。比较域内局部拒绝和整域失权|错版 revisionMismatch。错版同时撤权只给 unavailable。格图操作用于关系图返回 unsupported。旧快照 stale。停订后重投旧通知不可接收。b05 申请旧代、b06 猜键，除请求号外回执相同，均为 unavailable 且带 `disposition:"keep"`、`viewKey:"vs"`、`snapshot:"d11"`，保留原清单和选区。b07 复用 b05 的选择，整域已失权，只回请求号、代次和 unavailable，不带任何保留字段，立即清场。另从 b05 分别删除三项保留字段，每次均不能保留原视图|
|在内存另造三份反例，检验检查是否真能失败|替换 f06 前置快照、把 f11 焦点值改成 12000、将新坐标的 7#1 放回 1500 现见对象，分别触发快照连续性、参照值、投影集合检查失败。未改源样例|
|从功能回查责任边界|世界、观察、展示、分析与模拟分开。时钟、场景、媒体、统计、图层和插件明示输入、失效和恢复。D–F 细化操作，G 细化六类扩展、站内分析与访问控制。设计走查未替代那些专题的验收|

## 可复制的核心检查

在仓库根目录把以下代码交给 Python 3 标准输入。它复算主链和关键断言。逐帧恢复另按 [15A 验算](../proof/state.md) 重做，独立反例按各自 after 复制现场，不串行污染其他分支。

```python
from pathlib import Path
import json
d = Path("specs/008-browser-replay/contracts")
s, f = (json.loads((d / n).read_text()) for n in ("session.json", "cases.json"))
r = {x["in"]["request"]: x for lane in ("fg","frozen","sg") for x in s[lane] if "in" in x}
assert len(r) == 29
for lane in ("fg","frozen","sg"):
    previous = {}
    for x in s[lane]:
        if "push" in x:
            p = x["push"]
            assert (p["viewKey"],p["base"]) == (previous["viewKey"],previous["snapshot"])
            previous = p
            continue
        i,o = x["in"],x["out"]
        assert (i["request"],i["epoch"]) == (o["request"],o["epoch"])
        if i["action"] == "open":
            assert i["observer"] in previous["observers"] and i["offer"] == previous["offer"]
        elif i["action"] != "discover":
            assert (i["viewKey"],i["snapshot"]) == (previous["viewKey"],previous["snapshot"])
        previous = o
e = {a["id"]:a for a in f["events"]}
t = e["arrive"]["at_ms"]
v = [t - a for a in (e["start"]["at_ms"], e["plan"]["due_ms"], e["breach"]["at_ms"])]
assert v == [m["value"] for m in r["f09"]["out"]["metrics"]]
ret = r["f11"]["out"]
assert ret["group"] == r["f02"]["out"]["group"] and ret["focusedMetric"]["value"] == v[1]
assert all(ret[k] == r["f08"]["out"][k] for k in ("event","at_ms","prefix","cameras","selection"))
assert r["f12"]["out"]["origin"] == r["f01"]["in"]["entry"]["origin"]
p = [x["push"] for x in s["sg"] if "push" in x]
assert [x["seq"] for x in p] == [1,2]
assert set(p[1]["scene"]["objects"]) == {"1#1","2#1"} and p[1]["selection"] == []
assert p[1]["scene"]["last_seen"]["7#1"]["at_ms"] == 1000
assert r["u03"]["out"]["status"] == "outside" and r["u04"]["out"]["next"] is None
assert r["s11"]["out"]["status"] == "gap" and "7#2" in r["s12"]["out"]["scene"]["objects"]
branches = {x["in"]["request"]:x for x in s["branches"] if "in" in x}
def strip_id(row):
    return {k:v for k,v in row.items() if k != "request"}
assert strip_id(branches["b05"]["in"]) == strip_id(branches["b07"]["in"])
assert strip_id(branches["b05"]["out"]) == strip_id(branches["b06"]["out"])
def keep(reply):
    return (reply.get("disposition"),reply.get("viewKey"),reply.get("snapshot")) == ("keep","vs","d11")
assert [keep(branches[k]["out"]) for k in ("b05","b06","b07")] == [True,True,False]
for name in ("disposition","viewKey","snapshot"):
    bad = dict(branches["b05"]["out"])
    del bad[name]
    assert not keep(bad)
assert set(branches["b07"]["out"]) == {"request","epoch","status"}
print(len(r), len(p), len(s["branches"]), v)
```

实得 `29 2 8 [42000, 22000, 12000]`。数量只用于分清请求、推送和分支，不能代替内容判断。

|本轮送审文件及直接数据依赖|SHA-256|
|---|---|
|engine.md|51924189907c72f1dc2c1c0b9f8753c021c1bad511446386e1deb23bdd051659|
|contracts/session.json|941ac43a79937719f34483254c356d72971f1c377f84dd87ff3fb5d8b57a576b|
|state.md|49a83d6d3d4a03770a5454af1d202e1501749f9d48c951a1db55449e910e283c|
|contracts/cases.json|3279b296f795ae95d0474d1df6e46a84892865f67ff6d5d97c0b72332e7a37bf|
|contracts/world.json|1f08f709460f97ea442f6b8ce0bf0d3a6ecf0d42e718405334c7c7a0b73162e1|

同批 B、C 冻结版另由主会话归档。正式接入仍需分别验证实际材料可用范围、鉴权与撤权、网络乱序、设备与性能、视听品质、实际交互和用户体验。
