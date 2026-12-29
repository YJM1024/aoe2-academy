# 15A · 从空白读到指定时刻

**T003 · SC-002**　取 [cases.json](../contracts/cases.json) 与 [world.json](../contracts/world.json)，按[状态约定](../state.md)操作。两份是核卷输入。本页可给开发和测试人员复算，受限观看端只应收到自己的结果。

## 1　从入口走一遍

从比赛中心挑获准的 FG-01，读清单 F1、G1、ferry、路线关系图和 U 的合法轨。选择 U 的「收到消息」，回执给出 1512000 毫秒第 1 组。先冻结此组，查条件与推导。另开获准的赛后视角，才可看随后发生的事。返回原题重取原前缀，不能沿用赛后缓存。

`checks` 缺 match 时取 FG-01。at 是 [游戏毫秒, 含入前缀]，at_ms 单值取该域该毫秒末个合法前缀。无额外截止则由本次落点限定可读历史。每条试验独立从原件另取一份。remove 删指定证据及其依赖，arrival_order 只改变投递顺序，conflict 在同键另投异文，error_override 给实际可能时刻的闭区间，clock_unaligned 移除跨轨对齐依据，return_with 模拟返回发现修订改变。expect 供最终比较，不作为输入。

|编号|从原记录推到能显示的内容|拒绝或恢复|
|---|---|---|
|F01、F15|25:10 侦察，25:12 送达，消息年龄 2 秒。receipt、ready、route 同组，只读前或后。外路 84÷2＝42 秒，准备 0。交接 1560−42＝1518 秒，最早 max(1512,1512)＝1512，余 6 秒，等时允许|25:18 是可算的边界，不产生观测锚。擅自给三条排因果、打开未来录像或把近路持续可通当事实均失败|
|F02–04、F08|25:34 all 可核阻断。U 仍只有 24 秒前侦察的动向消息，无法证明此刻畅通或封路。25:36 U 才收到确认，已过最晚出发 18 秒。跨域获准复核可算 2 秒差。24:56 V 只见本摘录中的分兵|用 U 的入口索取全局起点或从 V 查 A 的交接期限，均不给。按各自截止重建合法消息|
|F05、F09|25:40 同一任务根 m1 的 0→1→2→3→2→1→0 分别对应未下令、下令、受理、实启、受理、下令、未下令。无更早下令取自穷尽窗，非从空表推断|若只许到第 2 组，定位第 3 组遭拒。重选第 2 组才显示受理。无路线坐标或实测速度轨|
|F06–07、F13、F17|all 在到场点可算 1582−1540＝42 秒，1582−1560＝+22 秒，1582−1570＝+12 秒。第二项参照计划，第三项参照破口。U 缺破口证据，只给 +22 秒|撤去破口后压门终点及 +12 秒都撤回。全局轨未对齐时仍可单看该轨，不能跨轨相减。以同版有效证据恢复|
|F10–11、F16|顺序投递实启、下令、受理、下令重传，连续可读前缀依次 0、1、3、3。第一条若改路线后再以同键重发，冻结受影响根，从 0 重核|单删受理只能恢复到 1，实启原行可独立留作孤立证据，不能推补完整状态。补齐同版序列才续读|
|F12、F14|收报误差 [1511900,1512100] 跨过冻结点，题目不能给出余量。F1 返回遇 F2 不得沿用旧锚和选区|补校时或明确获准更晚截止。变版时重选新锚重新核算，或取仍获准的历史版|
|F18–19|28:00 第 1 组可核 A 认输，独立结算第 2 组才可给 B 胜及 1680 秒|未取到末组不得由认输推胜方。结束瞬时点不多计一秒|

## 2　逐步重建 SG-02

另选局 SG-02 的 S1、D1、demo-1、studio 和 marsh。0 毫秒从局内首帧开始，主镜选斥候、副镜选工坊。空白视角先核 U，后另取 V。以来源顺序读取，不把隐藏事件的键或组数透给观察者。

|时刻与视角|核查点|
|---|---|
|0 至 1000 毫秒 · U · S01|斥候 7#1 由 [4.5,3.5] 经 [5,3.5] 到 [5.5,3.5]，地格从 (4,3) 到 (5,3)。1000 的前缀 0 仍在 [5,3.5]，须从 0 帧重放。前缀 1 才能直接读 1000 帧及踏水提示|
|1450 至 1500 · U · S02|工坊 2#1 完工，工人 1#1 停工。斥候离开现见，失视信号同时移除实时命中、选择和跟随。末见点取 1000 毫秒，信息年龄 500 毫秒。不能给 U 新坐标或后续转向提示|
|1750 · V|下令、受理时仍向东，实启才向北。前三个动作朝向分别 90°、90°、0°。新命令已受理不等于旧动作已停止。2500 停在 [6,2.5]。U 只能查到旧的末见|
|2100 至 2650 · U|工坊从下令、受理到实启，木 120→90→90，队列为空、等待、在产。2400 进度 50%，2650 取消清空并返至 120。两个整秒端点 2000、3000 都为木 120 且空队列，仅看端点会漏掉整次生产|
|3999、4000、4999 · S03|全图在 3999 仍有旧代，U 的末见时标仍为 1000。4000 和 4999 不提供当前状态，不能在两个端点间连线、估计死亡或补播音效|
|5000、6000 · U · S04–05|从 5000 独立帧恢复。新代 7#2 在 [4.5,3.5]，坐标重合不恢复选择或跟随。旧代终止原因、准确时刻和新代出生时刻都未知。6000 为单独末点，再前进无下一点|

**覆盖与字段反例**　U 可见 6×8＝48 格，探索过 7×8＝56 格，全图 96 格。V 可见 64 格，探索过 72 格。U 在 (2,1) 查 30 束芦苇，V 在 (8,4) 查 0 束。U 不能把后一读数当成自己的观测。U 获准的媒体仅 m-step、m-built，V 为 m-step、m-turn、m-stop。切换主体后用新投影重新取数。取走中段变化证据后，即使相邻整秒帧相同，也只能报告两个采样点。

## 3　可复制的算术与帧一致性检查

在仓库根目录将以下代码交给 Python 3 标准输入执行。只读两份样例，检查数据、前缀和投影依据。授权、拒绝提示、浏览器行为和跨版本清场仍按上两表独立验收。

```python
import json
from pathlib import Path
from copy import deepcopy

base = Path("specs/008-browser-replay/contracts")
f, w = [json.loads((base/name).read_text()) for name in ("cases.json","world.json")]
def cursor(row):
    return row["at_ms"], row["prefix"]
def index(rows):
    found = {e["id"]: e for e in rows}
    assert len(found) == len(rows)
    return found

e, tests = index(f["events"]), index(f["checks"])
t = {k: v["at_ms"] for k,v in e.items()}
assert len(tests) == 24
assert all(v["track"] in f["tracks"] for v in e.values())
def visible(person, point):
    return {k for k,v in e.items() if person in v["audience"] and cursor(v) <= point}
u = visible("U", (1512000,1))
assert u == {"plan","receipt","ready","route"}
assert u == visible("U",(1534000,0)) and not u.intersection(tests["F01"]["expect"]["hidden"])
assert visible("V",(1496000,1)) == {"split"}
assert visible("U",(1536000,1)) - u == {"confirm"}
assert "block" in visible("all",(1534000,1))
r = e["route"]
travel = r["outer_u"]*1000 // r["speed_u_s"] + r["prep_ms"]
due = e["plan"]["due_ms"]
latest = due - travel
assert (travel,latest,latest-max(t["receipt"],t["ready"])) == (42000,1518000,6000)
assert t["receipt"] - e["receipt"]["observed_ms"] == 2000
assert (t["confirm"]-t["block"],t["confirm"]-latest) == (2000,18000)
assert {cursor(e[k]) for k in ("receipt","ready","route")} == {(1512000,1)}
seq = ["order","accept","start"]
assert [cursor(e[k]) for k in seq] == [(1540000,i) for i in (1,2,3)]
assert {e[k]["root"] for k in seq + ["arrive"]} == {"m1"}
assert [len(visible("U",(1540000,i)).intersection(seq)) for i in tests["F05"]["walk"]] == [0,1,2,3,2,1,0]
assert (t["arrive"]-t["start"],t["arrive"]-due,t["arrive"]-t["breach"]) == (42000,22000,12000)
assert "breach" not in visible("U",(t["arrive"],1))
assert "end" not in visible("all",(1680000,1)) and "end" in visible("all",(1680000,2))
seen, progress = set(), []
for k in tests["F10"]["arrival_order"]:
    seen.add(k)
    progress.append(next((i for i,x in enumerate(seq) if x not in seen),len(seq)))
assert progress == tests["F10"]["expect"]["consecutive_prefixes"]
assert tuple(tests["F09"]["at"]) > tuple(tests["F09"]["cutoff"])
assert e["order"]["route"] != tests["F11"]["conflict"]["route"]
lo,hi = tests["F12"]["error_override"]["receipt"]
assert lo <= tests["F12"]["cutoff"][0] < hi
assert f["facts"] != tests["F14"]["return_with"]["facts"]

ev = index(w["events"])
frames = w["frames"]
assert [a["at_ms"] for a in frames] == [0,1000,2000,3000,5000,6000]
assert w["coverage"]["gap_half_open_ms"] == [[4000,5000]]
assert w["coverage"]["independent_bases_ms"] == [0,5000]
assert all(len(g)==8 and all(len(row)==12 for row in g)
           for g in (w["map"]["rows"],w["map"]["height_tiles"]))
assert all(w["map"]["rows"][n["cell"][1]][n["cell"][0]]=="r" for n in w["map"]["nodes"])
def dynamic(frame):
    return deepcopy({k:frame[k] for k in ("objects","players","views")})
def verify_sight(s):
    for person,v in s["views"].items():
        lo,hi = w["map"]["sight"][v["sight"]]["visible_x"]
        assert set(v["visible"]) == {i for i,o in s["objects"].items() if lo<=o["xy"][0]<hi}
        assert not set(v["visible"]).intersection(v["last_seen"])
states, segments = {}, []
for a,b in zip(frames,frames[1:]):
    verify_sight(a)
    if b["at_ms"] in w["coverage"]["independent_bases_ms"]:
        continue
    s = dynamic(a)
    for d in sorted(ev.values(),key=cursor):
        if not cursor(a)<cursor(d)<=cursor(b):
            continue
        for path,val in d["set"].items():
            out = s
            *keys,last = path.split(".")
            for key in keys:
                out = out[key]
            assert last in out
            out[last] = deepcopy(val)
        verify_sight(s)
        states[d["id"]] = deepcopy(s)
    assert s == dynamic(b)
    segments.append((a["at_ms"],b["at_ms"]))
verify_sight(frames[-1])
assert len(segments)==4 and set(states)==set(ev) and len(ev)==16
assert [states[k]["objects"]["7#1"]["heading_deg"] for k in ("turn-issue","turn-accept","turn-start")] == [90,90,0]
assert [states[k]["players"]["A"]["resources"]["wood"] for k in
        ("queue-issue","queue-accept","queue-start","queue-cancel")] == [120,90,90,120]
assert states["queue-progress"]["objects"]["2#1"]["queue"][0]["progress_pct"]==50
assert all(a["objects"]["2#1"]["queue"]==[] for a in frames[2:4])
assert states["step-3"]["views"]["U"]["last_seen"]["7#1"]["at_ms"] == 1000
assert "7#2" in frames[4]["views"]["U"]["visible"] and "7#1" not in frames[4]["objects"]
for cue in w["media"]:
    assert set(cue["audience"]) <= set(ev[cue["event"]]["audience"])
assert {m["id"] for m in w["media"] if "U" in m["audience"]} == {"m-step","m-built"}
assert {m["id"] for m in w["media"] if "V" in m["audience"]} == {"m-step","m-turn","m-stop"}
print("FG-01",len(e),"SG-02",len(states),"continuous",segments,"delivery",progress)
```
