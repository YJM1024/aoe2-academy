"""09F · 退修后对照。直接读原卡和 C5，不读句表来决定一个事实是否成立。"""
from pathlib import Path
import json
import re

HERE = Path(__file__).resolve().parent


def require(value, label):
    if not value:
        raise ValueError(label)


def stamps(text):
    return [(int(mm) * 60 + int(ss)) * 1000 for mm, ss in re.findall(r"(\d\d):(\d\d)", text)]


def original():
    """对冻结 FG-01 原始叙述取值，不用 E06/E08 的校验表倒填。"""
    text = (HERE.parents[2] / "docs/architecture/ai-review/evidence.md").read_text(encoding="utf-8")
    fields = re.split(r'<a id="e\d\d"></a>', text)
    cards = {i: section.splitlines() for i, section in enumerate(fields)}
    def row(card, prefix):
        line, = [x for x in cards[card] if x.startswith(prefix)]
        return line

    sa = stamps(row(3, "| 马厩 a3"))
    sb = stamps(row(3, "| 马厩 a4"))
    goal = row(5, "23:40 ")
    departure, route, ready, message = [row(6, "| " + k + " |") for k in "abcd"]
    goal_time, deadline = stamps(departure)
    route_time, = stamps(route)
    route_open = route_time if "外路可通" in route and "可直接启动" in route else None
    require(route_open is not None, "路线启程依据")
    outer, near = [1000 * int(n) for n in re.findall(r"(\d+) 秒", route)]
    saw, receipt = stamps(message)
    block_start, block_end, confirm = stamps(row(7, "全局过程轨"))
    move = row(8, "玩家一的行动记录")
    left, right, _, start, arrived = stamps(move)
    root = "按同一任务根查询四名骑兵的实际调动" in move
    continuous = "到 G 内侧，无中断。" in move
    require(root and continuous and "选择 S。" in move, "同根、启程选路、连续性分证")
    rule = row(12, "本例列出")
    require("只记一次" in rule and "若行动记录缺失" in rule and "未判" in rule, "练习计次与缺轨")
    press, stop, broken = stamps(row(9, "r3、r4").split("。")[0])
    require("允许等时" in departure and "无新支付或前置" in route and "允许调走" in ready, "原题前提")
    require("仍有效" in message and "完整覆盖" in move and "同序列下令、受理并启动" in move, "收报和反馈")
    require("未追出设防区" in goal and "摧毁记录" in goal and "摧毁后撤回" in goal, "首轮目标")
    require("局内结束与玩家二获胜" in row(11, "M7 "), "揭晓")
    require("命中 E06 一次" in row(12, "本例列出"), "机会搜索")
    return {
        "E03.a3": sa, "E03.a4": sb, "E03.pop": stamps(row(3, "玩家一满人口"))[:2],
        "E05.goal": "return", "E05.team": stamps(goal)[5], "E05.destroy": stamps(goal)[3:5],
        "E06.a": (goal_time, deadline), "E06.b": (route_time, outer, near, route_open, 0),
        "E06.c": stamps(ready)[1], "E06.seen": saw, "E06.d": receipt,
        "E07.receipt": confirm, "E07.block": (block_start, block_end),
        "E08.query": (left, right, root), "E08.journey": continuous, "E08.order": start, "E08.accept": start,
        "E08.start": start, "E08.sequence": True, "E08.arrive": arrived,
        "E08.scan": True, "E09.breach": broken, "E09.attack": (press, stop),
        "E11.last": stamps(row(11,"M7 "))[0], "E11.resign": "A", "E11.end": "B",
        "E11.sequence": True, "E12.search": 1, "E12.rule": "dedup", "E12.local": True, "E12.idle": True,
    }


def journey(data, route_evidence=None):
    """同一修订下逐层核对。额外的路线证只供对抗例，不从两个时刻生成。"""
    if not {"E08.start","E08.arrive"} <= data.keys():
        return None,None,None
    elapsed = data["E08.arrive"] - data["E08.start"]
    require(elapsed >= 0, "到场早于实启")
    query = data.get("E08.query")
    if not query or not query[2] or data.get("E08.journey") is not True:
        return elapsed,None,None
    # 只有区间首尾对齐、覆盖无缺口、同根同队的独立路径记录才能肯定整段路线。
    if not route_evidence:
        return elapsed,elapsed,None
    cursor = data["E08.start"]
    for lo,hi,path in route_evidence:
        if lo != cursor or hi<=lo or not path:
            return elapsed,elapsed,None
        cursor = hi
    if cursor != data["E08.arrive"]:
        return elapsed,elapsed,None
    return elapsed,elapsed,all(path=="S" for lo,hi,path in route_evidence)


def overlap(segment, window):
    return max(0, min(segment[1],window[1])-max(segment[0],window[0]))


def rebuild(data):
    """只重建本轮有独立判据的投影。撤掉原料时不取历史下游结论。"""
    out = {}
    def save(ids, value):
        for key in ids.split():
            out["F" + key] = value
    def read(*names):
        return all(key in data for key in names)

    for atom, ids in (("E11.last","103.1"),("E11.resign","103.2 313.2"),
                      ("E11.end","103.3 103.5 215.1 611.3"),
                      ("E08.order","409.2"),("E08.accept","409.3"),("E08.start","409.4"),
                      ("E08.arrive","411.1"),("E06.seen","402.1"),("E06.d","402.2")):
        if read(atom):
            save(ids,data[atom])
    if read("E11.last","E11.resign","E11.end","E11.sequence"):
        save("103.4", True)
    if read("E08.query"):
        save("409.1", data["E08.query"])
    if read("E08.order","E08.accept","E08.start","E08.sequence"):
        save("409.5", True)
    if read("E05.goal","E05.team","E05.destroy"):
        cleared = max(data["E05.destroy"]) <= data["E05.team"]
        clear_met = cleared and data["E05.goal"] in {"return","hold_outside"}
        save("311.1 508.1",clear_met)
        if read("E12.local"):
            save("315.1",clear_met and data["E05.goal"]=="return")
    for n, atom in enumerate(("E03.a3","E03.a4")):
        if read(atom):
            times = data[atom]
            save("503."+str(n+1),times[1]-times[0])
            save("503."+str(n+3),times[3]-times[2])
    if read("E03.pop"):
        cap = data["E03.pop"]
        save("504.1",cap[1]-cap[0])
        if read("E03.a3"):
            save("504.2",overlap(data["E03.a3"][4:6],cap))
    if read("E03.a3","E03.a4"):
        sa, sb = data["E03.a3"], data["E03.a4"]
        save("216.1",all(t[0] <= 840000 and t[1] >= 900000 for t in (sa,sb)))
        if read("E12.idle"):
            save("216.2 315.3", bool(sa[-1]-sa[-2]+sb[-1]-sb[-2]))
        idle = sum(t[-1]-t[-2] for t in (sa,sb))
        save("504.5",idle)
        if read("E03.pop"):
            busy_in = sum(overlap(t[2:4],cap) for t in (sa,sb))
            idle_in = sum(overlap(t[-2:],cap) for t in (sa,sb))
            covered = sum(overlap(t[:2],cap) for t in (sa,sb))
            require(busy_in+out["F504.2"]+idle_in==covered, "满人口内忙、阻、闲不闭合")
            save("504.3",busy_in)
            save("504.4",idle_in)
            save("504.6",idle-idle_in)
            save("504.7",idle_in==0)
        busy = out["F503.3"]+out["F503.4"]
        eligible = out["F503.1"]+out["F503.2"]
        save("503.5",busy)
        save("503.6",eligible)
        if eligible:
            save("503.7",100*busy/eligible)
    if read("E06.a","E06.b"):
        save("404.3",data["E06.a"][1]-data["E06.b"][1])
    if read("E06.b","E06.c","E06.d"):
        table, _, _, permitted, extra = data["E06.b"]
        # 前置是另核的出发前工序，不与已含启动的路线行程混算。
        earliest = max(data["E06.d"],data["E06.c"],table,permitted)+extra
        if read("E08.query","E08.start"):
            diff = data["E08.start"]-earliest
            save("416.1 602.1",diff)
            save("416.2",diff*4)
        if read("E06.a"):
            ready = max(data["E06.a"][0],data["E06.d"],data["E06.c"],table,permitted)+extra
            slack = out["F404.3"]-ready
            save("404.4",slack)
            if slack >= 0:
                if read("E12.search"):
                    save("516.1",data["E12.search"])
                if read("E08.start"):
                    outside = data["E08.start"] > out["F404.3"]
                    save("518.2",outside)
                    if read("E12.search"):
                        save("516.3",int(outside))
                if read("E08.query","E08.scan") and data["E08.scan"]:
                    save("518.1",True)
                    if read("E12.search"):
                        save("516.2 516.4",0)
    for first, last, keys in [
        ("E06.d","E08.start","410.1 509.1"),("E07.receipt","E08.start","410.2 509.2"),
        ("E09.breach","E08.arrive","412.2")]:
        if read(first,last):
            save(keys,data[last]-data[first])
    elapsed, march, _ = journey(data)
    if read("E08.journey"):
        save("411.2",data["E08.journey"])
    if elapsed is not None:
        save("414.1",elapsed)
        if read("E09.breach"):
            save("310.5",data["E08.arrive"]-data["E09.breach"])
        if read("E06.b"):
            save("414.4",elapsed==data["E06.b"][1])
    if march is not None:
        save("414.2 611.2",march)
        if read("E06.b"):
            save("414.3 510.1",march==data["E06.b"][1])
            save("310.6 513.2",march-data["E06.b"][2])
    if read("E08.start","E06.b"):
        projected = data["E08.start"]+data["E06.b"][2]
        save("310.3",projected)
        if read("E09.breach"):
            save("310.4",projected-data["E09.breach"])
    if read("E06.a","E06.b","E07.receipt"):
        save("510.2",data["E07.receipt"]+data["E06.b"][1]-data["E06.a"][1])
    if read("E06.a","E06.b","E06.c","E06.d","E08.query","E08.start","E08.arrive","E12.rule"):
        save("612.1",data["E12.rule"])
    if march is not None:
        save("612.2",march)
    if read("E06.a","E06.b","E06.c","E06.d","E08.query","E08.start"):
        save("612.3",data["E08.start"]-data["E06.d"])
    if read("E06.a","E08.arrive"):
        save("413.1",data["E08.arrive"]-data["E06.a"][1])
    if read("E07.block","E09.attack"):
        lo, hi = data["E07.block"]
        x, y = data["E09.attack"]
        save("616.3",x-lo)
        save("308.1 616.4",max(0,min(hi,y)-max(lo,x)))
    return out


def check_journey(raw):
    start,end = raw["E08.start"],raw["E08.arrive"]
    split = start+18000
    require(journey(raw)==(42000,42000,None),"无独立路径证")
    require(journey(raw,[(start,split,"S"),(split,end,"other")])==(42000,42000,False),
            "同根持续移动仍可能改道")
    require(journey(raw,[(start,split,"S"),(split,end,"S")])==(42000,42000,True),
            "仅外加完整同队路线证才可确认")
    require(journey(raw,[(start,split,"S"),(split+1,end,"S")])==(42000,42000,None),
            "路线证缺一毫秒")
    missing = {k:v for k,v in raw.items() if k!="E08.journey"}
    ref, without = rebuild(raw), rebuild(missing)
    removed = {"F310.6","F411.2","F414.2","F414.3","F510.1","F513.2","F611.2","F612.2"}
    require(set(ref)-set(without)==removed, "撤途中记录的原卡投影")
    require([without[k] for k in ("F414.1","F413.1","F412.2","F310.3","F310.4","F310.5","F510.2")] ==
            [42000,22000,12000,1558000,-12000,12000,18000], "撤途中误撤两端或估算")
    require(without["F414.4"] and all(k in without for k in ("F409.4","F411.1","F612.1","F612.3")),
            "限制与信号、实启独立")
    require(ref["F310.6"]==ref["F513.2"]==24000 and ref["F414.3"] and ref["F510.1"],
            "连续行军与教学估时")
    for changed in (missing,{**raw,"E08.journey":False},
                    {**raw,"E08.query":(*raw["E08.query"][:2],False)}):
        require(journey(changed)==(42000,None,None), "无从确认同一连续行军")
        out = rebuild(changed)
        require(not (removed-{"F411.2"}).intersection(out), "仍有行军推断")
    for key in ("E08.start","E08.arrive"):
        partial = {k:v for k,v in raw.items() if k!=key}
        require(journey(partial)==(None,None,None), "单独端点不能求用时")
        require("F411.2" in rebuild(partial), "单撤时间不改途中证词")
    # 同一任务下独立变更抵达时刻，检出拿表值倒填的算法。
    later = rebuild({**raw,"E08.arrive":end+1000})
    require(later["F414.1"]==later["F414.2"]==43000 and not later["F414.3"] and
            later["F310.6"]==later["F513.2"]==25000 and later["F310.3"]==1558000,
            "用时必须取原局端点，畅通近路时刻不变")
    print("撤途中、已中断、异根、单端、改道、轨迹缺段及变更抵达均已复核")


def check_population(raw):
    ref = rebuild(raw)
    require([ref["F504."+str(i)] for i in range(1,8)] ==
            [30000,10000,50000,0,50000,50000,True], "满人口与设施秒")
    # 只在反例中把原满人口窗改为晚十秒的同长窗口，原生产表保持不动。
    shifted = rebuild({**raw,"E03.pop":[t+10000 for t in raw["E03.pop"]]})
    require([shifted["F504."+str(i)] for i in range(1,8)] ==
            [30000,10000,32000,18000,50000,32000,False], "不能直接把所有空闲放到窗外")
    print("满人口窗内忙、阻、闲及窗外空闲复核通过")


def passage(control, crossing, verified):
    """通过区间为闭区间。控制段左闭右开。同刻无先序凭据不宣称抢先。"""
    if crossing is None:
        return "unknown"
    lo,hi = crossing
    start,end = control
    if hi < start or lo >= end:
        return "too_late_or_ended"
    if start < lo and hi < end:
        return "proved" if verified else "timing_only"
    return "unknown"


def check_scans(raw, packets):
    c = json.loads((HERE/"09C-vectors.json").read_text(encoding="utf-8"))
    order = {"C5.1":"SCAN_GAP","C5.2":"SCAN_UNSCANNED","C5.3":"SCAN_INTERRUPTED","C5.4":"SCAN_AMBIGUOUS"}
    ref = rebuild(raw)
    for item in [{"id":"C5","change":{}}]+c["search_changes"]:
        key = item["id"]
        if key not in order and key != "C5":
            continue
        q = {**c["search"],**item["change"]}
        low,high = q["closed_ms"]
        a,b = q["coverage_closed_ms"]
        require([low,high] == [raw["E06.d"],ref["F404.3"]], "非同窗")
        complete = (a<=low and high<=b and q["complete"] is True and q["unresolved"]==0
                    and set(q["shards"]) == set(q["scanned"]) and bool(q["shards"]))
        require(not any(low<=evt["ms"]<=high for evt in q["records"]), "题设含正证")
        changed = rebuild({**raw,"E08.scan":complete})
        affected = {k for k in ref if k not in changed}
        name = order.get(key,"BASE")
        result = packets[name]["response"]["data"]
        expected = ("yes","outside",[0,1]) if key=="C5" else ("yes","unknown",[0,0])
        require((result["opportunity"],result["response"],result["window_counts"]) == expected,name)
        require(affected == (set() if key=="C5" else {"F516.2","F516.4","F518.1"}),key)
        require(changed["F516.3"]==1 and changed["F516.1"]==1,key+" 误撤")
    def review(complete_negative, certified_positive):
        if complete_negative and certified_positive:
            return "unknown", [0,0], "recheck"
        if certified_positive:
            return "in_window", [1,1], "positive"
        if complete_negative:
            return "outside", [0,1], "later_only"
        return "unknown", [0,0], "missing"
    require(review(True,True)==("unknown",[0,0],"recheck"), "同窗矛盾不能以一方覆盖另一方")
    require(review(False,True)==("in_window",[1,1],"positive"), "单纯缺口不能否定已证实启")
    print("C5 基线、缺端点、未扫描、中断、归属歧义、同窗冲突与独立正证对照通过")


def validate(depends, packets):
    raw = original()
    baseline = rebuild(raw)
    require(set(baseline) <= set(depends), "基线缺句")
    # 每次删一个原始字段。全量资格来自上方取值与谓词，增量列表才使用报告的倒排索引。
    for atom in raw:
        reduced = {k:v for k,v in raw.items() if k!=atom}
        rerun = rebuild(reduced)
        dirty = {k for k in baseline if atom in depends[k]}
        expected = set(baseline)-set(rerun)
        require(dirty==expected, f"{atom} 全量和增量差 {dirty ^ expected}")
        require({k:v for k,v in baseline.items() if k not in dirty} == rerun, "旧值未清 "+atom)
    require([baseline[k] for k in ("F404.3","F404.4","F410.1","F410.2","F412.2","F413.1",
                                   "F416.2","F503.7","F602.1")] ==
            [1518000,6000,28000,4000,12000,22000,112000,80,28000], "原卡复算")
    print("独立重建",len(baseline),"个分句，逐一撤",len(raw),"项，比较",len(baseline)*len(raw),"对")
    delayed = rebuild({**raw,"E06.b":(*raw["E06.b"][:4],5000)})
    require([delayed[k] for k in ("F404.4","F416.1","F602.1","F416.2","F410.1","F509.1")] ==
            [1000,23000,23000,92000,28000,28000],"启动前置变参")
    opens_late = rebuild({**raw,"E06.b":(*raw["E06.b"][:3],1522000,0)})
    require(opens_late["F404.4"] == -4000 and opens_late["F410.1"] == 28000, "路线已知但尚不允许启程")
    guard = rebuild({**raw,"E05.goal":"hold_outside"})
    require(not guard["F315.1"] and guard["F508.1"] and guard["F311.1"], "只改撤回目标")
    no_goal = rebuild({k:v for k,v in raw.items() if k!="E05.goal"})
    require(not {"F315.1","F508.1","F311.1"}.intersection(no_goal), "全撤目标后仍认定达标")
    late = rebuild({**raw,"E06.a":(1522000,1560000)})
    require(late["F404.4"] == -4000 and "F516.1" not in late,"计划形成晚")
    control = raw["E07.block"]
    at = raw["E06.c"]+raw["E06.b"][2]
    require(at == 1530000 and baseline["F616.3"]==16000 and baseline["F616.4"]==20000,"抢先反例")
    require(passage(control,(raw["E06.c"],at),False)=="too_late_or_ended","已过桥")
    for span,verified,expected in [(None,False,"unknown"),((1534000,1534000),True,"unknown"),
            ((1533000,1535000),True,"unknown"),((1590000,1590000),True,"too_late_or_ended"),
            ((1589999,1590000),True,"unknown"),((1540000,1541000),False,"timing_only"),
            ((1540000,1541000),True,"proved")]:
        require(passage(control,span,verified)==expected, "时界 "+str(span))
    print("目标变更、另增5秒准备、通过时界 8 例通过")
    check_journey(raw)
    check_population(raw)
    check_scans(raw, packets)

