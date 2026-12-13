"""Offline contract example for KNOWLEDGE-V2.md. Fictional cases only."""
from graphlib import CycleError, TopologicalSorter
from itertools import product

# One canonical claim, possibly many placements. Labels stand in for revision IDs.
NODES = {
    "route": ("空间", "核查路线可达"),
    "time": ("机制", "核查与下令的时间上界不超过余量"),
    "check": ("信息", "时空条件允许在截止前核查"),
    "change": ("判断", "信号可能改变下一步选择"),
    "worth": ("判断", "先查通过了时空与决策价值的初筛"),
    "switch": ("基本功", "干扰后能返回原任务"),
    "queue": ("基本功", "在规定负荷下能维持生产"),
    "back": ("多线", "后方循环可维持"),
    "benefit": ("经济", "继续施压有明确的增量收益"),
    "window": ("机制", "继续施压的时间窗仍成立"),
    "reason": ("取舍", "至少有一个理由保留前线投入选项"),
    "keep": ("战略", "保留前线投入选项进入候选集"),
    "reserve": ("经济", "没有挤占下一阶段必要投入"),
    "global": ("战略", "保留选项符合本阶段发展底线"),
    "tempo": ("偏好", "本人重视主动发起问题"),
    "spare": ("任务", "另一条线也有可以独立使用的观察单位"),
    "parallel": ("协同", "核查时机和并行观察条件均满足"),
    "both": ("综合", "发展底线与并行观察两组条件均满足"),
}
# A rule is (operator, inputs). Only these edges contribute to this projection.
RULES = {
    "check": ("all", ("route", "time")),
    "worth": ("all", ("check", "change")),
    "back": ("all", ("switch", "queue")),
    "reason": ("any", ("benefit", "worth")),
    "keep": ("all", ("window", "back", "reason")),
    "global": ("all", ("keep", "reserve")),
    "parallel": ("all", ("check", "spare")),
    "both": ("all", ("global", "parallel")),
}
# A later observation can start another check. These are NOT upward dependencies.
CONTEXT = [("check", "使之可更新", "change"), ("change", "触发再查", "check"),
           ("tempo", "择优偏好", "keep"), ("check", "争用注意", "back")]


def projection(goal, rules=RULES):
    """Expand only structural edges, including references to other local towers."""
    todo, graph = [goal], {}
    while todo:
        node = todo.pop()
        if node in graph:
            continue
        if node not in NODES:
            raise KeyError(node)
        op, args = rules.get(node, ("atom", ()))
        if node in rules and (op not in ("all", "any") or not args):
            raise ValueError(node)
        graph[node] = args
        todo.extend(args)
    heights = {}
    for node in TopologicalSorter(graph).static_order():
        heights[node] = 1 + max((heights[c] for c in graph[node]), default=-1)
    return heights


def combine(op, values):
    if op not in ("all", "any") or not values:
        raise ValueError(op)
    decisive = op == "any"
    if decisive in values:
        return decisive
    return None if None in values else not decisive


def evaluate(goal, leaves):
    results = {}
    for node in projection(goal):
        if node not in RULES:
            results[node] = leaves.get(node)
        else:
            op, args = RULES[node]
            results[node] = combine(op, [results[c] for c in args])
    return results[goal]


def affected(changed):
    return {goal for goal in RULES if changed in projection(goal)}


def check():
    for src, _, dst in CONTEXT:
        assert src in NODES and dst in NODES
    for goal in NODES:
        projection(goal)
    # The same check appears at different distances from each local goal.
    distances = [projection(g)[g] - projection(g)["check"]
                 for g in ("check", "worth", "keep", "global")]
    assert distances == [0, 1, 3, 4]
    assert affected("time") == {"check", "worth", "reason", "keep", "global",
                                "parallel", "both"}
    # A diamond: one shared claim, two branches of unequal depth.
    joined = projection("both")
    parents = [k for k in joined if "check" in RULES.get(k, ("", ()))[1]]
    assert set(parents) == {"worth", "parallel"}
    assert len(joined) < len(projection("global")) + len(projection("parallel"))
    assert affected("spare") == {"parallel", "both"}
    assert affected("tempo") == set()
    assert evaluate("back", {"switch": True, "queue": True}) is True
    assert evaluate("check", {"route": True}) is None
    assert evaluate("check", {"route": False}) is False
    assert evaluate("keep", {"benefit": True, "window": True,
                             "switch": True, "queue": True}) is True
    for op, a, b in product(("all", "any"), *[(True, False, None)] * 2):
        # Compare three-valued logic with all completions of missing observations.
        fill = lambda x: (True, False) if x is None else (x,)
        outputs = {(all if op == "all" else any)(pair)
                   for pair in product(fill(a), fill(b))}
        assert combine(op, (a, b)) is (outputs.pop() if len(outputs) == 1 else None)
    try:
        projection("global", dict(RULES, route=("all", ("keep",))))
    except CycleError as error:
        assert "route" in error.args[1]
    else:
        raise AssertionError("recursive tower was published")
    print("OK", len(NODES), "nodes,", len(RULES), "rules, 18 truth-table cases,",
          "shared placements, affected upstream rules, cycle rejected")


if __name__ == "__main__":
    check()
