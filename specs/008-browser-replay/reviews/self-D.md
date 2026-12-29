# 15D · 作者自查与专题内审

**008 r1 · T010、T013 · FR-005 · SC-002、003 · 2026-12-27**

作者与专题负责人 replay_d。clock_trace 在作者组内独立读原行、推演并检查初稿。以下是[播放设计](../playback.md)与样例的核验，不替代 T016 的非作者独审、联合核验或浏览器实测。

## 对照与实得

|输入和预期|实际核算或逐行走查|
|---|---|
|[FG-01](../contracts/cases.json) F01–19，按本域而非全局时序核截止和回程|25:12 并列三条，余 6 秒。U 不得提前看到 25:34 封锁。25:40 下令的上一事件为 25:36，首组前另查 0。下令、受理、实启及逆序一一对应。u03 越界，u04 才到受理且无后锚。f08 恢复双镜与选区，f11 重新签发。行程 42 秒，两个差值 +22、+12 秒。撤破口只撤后一项及依赖解释。认输不提前给结算|
|[SG-02](../contracts/world.json) S01–05，先按原行复算，再比 [s03–12](../contracts/session.json)|1000 第 0、1 组的 x 分别为 5、5.5。s03 跳入无声。d5 → d6 → d7 只有一次 hammer。U 在 1500 只收失视，末见 1000，清选与跟随，副镜不动。2000 的 U 采样锚为第 0 组。s08 停 subU，s11 到 4000 清当前，s12 明选 5000，新代未选。主动缺窗、顺播放到 3999、恢复后到 6000 分开判|
|F27 · 另授 all，2000 处切块，首尾和每组逐行比。F29 · 逆移、重入与分档|两圈均为 4–15 行，首组恢复一次、正向 11 次，提示各为 m-built、m-turn、m-stop。改端点得 8–12 行，止于等待。1750 逆查为北、东、东。2100 逆查为在产、等待、空。2400 正向与重建同为在产 50%，已过 300 毫秒，不据此推步态。60 秒理想局变速后有效观看 50 秒，暂停另 3 秒|
|F31–33 · 回执、两镜、曲线预览和清场，另授预览后交换返回顺序|s02 无实时预览或循环，只有两个预置锚。另授时，起点 1000，候选 1450 再 2100/2，后者先回只看后者，取消回原点。应用只提交一次，失败原点暂停。旧 subU 不改 d8。b05、b06 满足保留条件，b07 无条件立即清场。域切换先清候选和旧图。仅按条文走查，未模拟网页网络竞态|
|F36、E6、F75 · 延迟、停表、重连与恢复|三块单独到期为 2100、4600、4100，连续可开为 2100、4600、4600。2 倍追看在 5100 到 2000，5600 到 3000。暂停分支停 1000。受控失联先清场，重验原锚。只有断点不能恢复选区。未接真实在赛供方或账号系统|

## 失败、修复与复验

- 初稿缺扩展例的订阅过程与循环止锚。第 1 节补新入口授予、取帧和事件锚、先订阅再播放、定位后重订。对照 s06–08 可区分通知序号与游戏组。
- 初稿把实时对象的连续可见条件泛化到了所有选择。第 3 节按对象与证据分别处理。复核 f04、f05、f08、f11，编队按同一 m1 证据保留。s05 只跟随 7#1 的一支在 d7 清空，另选工坊一支保留工坊。
- 初稿只有相位恢复原则，边界仅称末组，断点恢复混入镜头。第 2、3、6 节补三种重入路径、同毫秒开放、无事件尾段和回程凭据。复查 [2100,2] 到 [2100,3] 可直接继续，5000 至 6000 无事件也可读到末点。按 [15F](../media.md) 已证实走 1.25 格、步幅 1 格时示意相位 0.25，缺证改定格。
- 以下核算另在内存逐次改一条判据。漏 L、含 R、L 补声、U 照搬全局帧前缀、只按毫秒选基准，五次均触发对应断言。还原后重跑通过。未改写受验样例。

clock_trace 对下列摘要的播放稿复查上述五处设计缺口及 F27、F29，未见遗留阻断。作者另重跑 [15A](../proof/state.md) 和 [15C](self-C.md) 核算。两局原事件分别 17、16 条，连续前缀 0、1、3、3。三链合计 29 次请求、2 条推送、8 个独立分支，时间差值为 42000、22000、12000 毫秒。

## 复算入口

在仓库根目录将代码交给 Python 3 标准输入。只读合成材料，按逻辑块分两路取事件。每到一组，把连续消费结果与最近合法帧恢复结果比对。这里直接读取供方样例仅供核卷。覆盖和缺项另按 [15A 复算](../proof/state.md) 验证。

```python
from copy import deepcopy
from pathlib import Path
import json
d = Path("specs/008-browser-replay/contracts")
w, f, s = [json.loads((d / n).read_text()) for n in ("world.json", "cases.json", "session.json")]
def point(x):
    return x["at_ms"], x["prefix"]
events = sorted(w["events"], key=point)
def restore(q):
    start = max(t for t in w["coverage"]["independent_bases_ms"] if t <= q[0])
    assert not any(a <= q[0] < b for a,b in w["coverage"]["gap_half_open_ms"])
    base = max((b for b in w["frames"] if start <= point(b)[0] and point(b) <= q), key=point)
    state = deepcopy(base)
    for e in events:
        if point(base) < point(e) <= q:
            apply(state, e)
    return state
def apply(x, e):
    for path, v in e["set"].items():
        branch = x
        *parts, field = path.split(".")
        for k in parts:
            branch = branch[k]
        branch[field] = deepcopy(v)
def read(x):
    q = x["objects"]["2#1"]["queue"]
    return (x["players"]["A"]["resources"]["wood"], q[0]["state"] if q else "-", q[0]["progress_pct"] if q else None)
def same(x,y):
    return all(x[k] == y[k] for k in ("objects","views","players"))
def loop(l,r):
    anchors, sounds = [], []
    state = restore(l)
    for block in (0,1):
        for i,e in enumerate(events,1):
            p = point(e)
            if l <= p < r and (p[0] >= 2000) == block:
                anchors.append(i)
                if l < p:
                    apply(state,e)
                    sounds.extend(m["id"] for m in w["media"] if m["event"] == e["id"] and "all" in m["audience"])
                assert same(state, restore(p))
    return anchors,sounds,read(state)
for lap in (1,2):
    rows,cues,last = loop((1000,1),(2650,1))
    assert rows == list(range(4,16))
    assert cues == ["m-built","m-turn","m-stop"] and last == (90,"active",50)
    print(lap, rows, cues, last)
assert loop((1750,2),(2100,3)) == (list(range(8,13)),["m-turn"],(90,"waiting",0))
assert read(restore((2650,0))) == last and read(restore((2650,1))) == (120,"-",None)
assert [restore((1750,i))["objects"]["7#1"]["heading_deg"] for i in [3,2,1]] == [0,90,90]
assert [read(restore((2100,i))) for i in [3,2,1]] == [(90,"active",0),(90,"waiting",0),(120,"-",None)]
visible = {point(e) for e in events if "U" in e["audience"]} | {point(t) for t in w["signals"] if t["observer"] == "U"}
frames = [(t,sum(t == a and i <= p for a,i in visible)) for t,p in map(point,w["frames"])]
assert frames == [(0,0),(1000,1),(2000,0),(3000,0),(5000,0),(6000,0)]
push = [x["push"] for x in s["sg"] if "push" in x]
assert [(a["base"],a["snapshot"],point(a)) for a in push] == [("d5","d6",(1450,1)),("d6","d7",(1500,1))]
assert [m["cue"] for p in push for m in p["media"]] == ["hammer"]
for p in push:
    view = restore(point(p))["views"]["U"]
    assert set(p["scene"]["objects"]) == set(view["visible"])
assert push[1]["scene"]["last_seen"] == view["last_seen"] and not push[1]["selection"]
assert "7#1" not in restore((5000,0))["objects"]
assert all(restore((t,p))["objects"]["7#1"]["xy"] == xy for t,p,xy in ((1000,0,[5,3.5]), (1000,1,[5.5,3.5]), (2000,0,[6,3.5]), (2000,1,[6,3])))
forward = restore((2100,3))
apply(forward,next(e for e in events if point(e)==(2400,1)))
assert same(forward,restore((2400,1))) and read(forward) == (90,"active",50)
fg = {e["id"]:e for e in f["events"]}
assert [point(fg[k]) for k in ("order","accept","start")] == [(1540000,i) for i in [1,2,3]]
assert {point(fg[k]) for k in ("receipt","ready","route")} == {(1512000,1)}
assert [fg["arrive"]["at_ms"] - x for x in [fg["start"]["at_ms"],fg["plan"]["due_ms"],fg["breach"]["at_ms"]]] == [42000,22000,12000]
due = [max(i,j)+1000 for i,j in zip((1000,2000,3000),(1100,3600,3100))]
assert [max(due[:n]) for n in (1,2,3)] == [2100,4600,4600]
assert divmod(1700*2,1650) == (2,100)
print("U",frames,"due",due)
```

核版取 SHA-256。播放设计为 `e44faa52f7da4b629b378f276880147ac183e4c91b987aecb5dcdf98c913c2dc`。state.md、engine.md 和三份源样例与 [15C 冻结表](self-C.md) 同版。验收范围仍欠真实整局、增量、设备与后台恢复、音画输出、鉴权限界和生产性能实测。
