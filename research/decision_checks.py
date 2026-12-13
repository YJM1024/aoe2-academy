"""Reproduce the fictional score and shared-ledger examples in DECISION-LAB.md."""
from itertools import product
from pathlib import Path


def table_scores():
    rows = {}
    for row in (Path(__file__).resolve().parent.parent / "DECISION-LAB.md").read_text().splitlines():
        if not row.startswith(("| A 原局近侧 ", "| B 路口 ", "| C 两区交界 ", "| D 回撤侧 ")):
            continue
        parts = [p.strip().strip("*") for p in row.strip("|").split("|")]
        if len(parts) != 9:
            continue
        key = parts[0][0]
        assert key not in rows
        numbers = list(map(int, parts[1:6]))
        assert all(0 <= x <= 100 for x in numbers)
        scores = []
        for weights in ([20] * 5, [5, 5, 15, 60, 15]):
            assert sum(weights) == 100
            value = sum(x * w for x, w in zip(numbers, weights))
            scores.append(value)
            assert (value + 50) // 100 == int(parts[5 + len(scores)]), key
        rows[key] = (*scores, "低中高".index(parts[8]))
    assert set(rows) == set("ABCD")
    winners = [[max((k for k in rows if rows[k][2] <= limit),
                    key=lambda k: rows[k][goal]) for limit in range(3)]
               for goal in range(2)]
    assert winners == [["D", "B", "C"], ["D", "D", "D"]]
    return winners


def ledger():
    costs = [((60, 3, 1), (10, 0, 1)), ((50, 2, 0), (30, 1, 0)),
             ((40, 2, 1), (0, 0, 0))]
    plans = {}
    for plan in product((0, 1), repeat=3):
        totals = tuple(map(sum, zip(*(line[option] for line, option in zip(costs, plan)))))
        plans[plan] = totals, all(t <= cap for t, cap in zip(totals, (120, 6, 1)))
    assert plans[0, 0, 0] == ((150, 7, 2), False)
    assert plans[0, 1, 0] == ((130, 6, 2), False)
    assert plans[0, 0, 1] == ((110, 5, 1), True)
    assert plans[1, 0, 0] == ((100, 4, 2), False)
    assert sum(p[1] for p in plans.values()) == 4
    return len(plans)


if __name__ == "__main__":
    print("OK: winners by load", table_scores(), "plans checked", ledger())
