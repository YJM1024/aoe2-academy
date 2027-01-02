"""009 T078. Case 7. Bounded clocks, rule revisions and two reporting windows."""
from hashlib import sha256
from itertools import product
from pathlib import Path
import json
import runpy

EDITION = "009/11/T078/scan@3"
BASE = "f470970f72ff28327ff742e1a9293c539ba04eea03fef68d89f5ea6aad554f33"
HERE = Path(__file__).resolve()
ORIGIN = HERE.with_name("11D2-change.py")
if sha256(ORIGIN.read_bytes()).hexdigest() != BASE:
    raise ValueError("Wrong case 7 revision")
VERSION = (EDITION, BASE, sha256(HERE.read_bytes()).hexdigest())

# This is the pinned 009 classroom, never the historical pilot. Only functions
# in this fresh namespace see the amended rules, including nested full reruns.
_engine = runpy.run_path(str(ORIGIN))["build"].__globals__
_build = _engine["build"]
_recompute = _engine["recompute"]


def named(value):
    """Recognize an evidence identifier without editing or aliasing it."""
    return type(value) is str and value.strip().casefold() not in ("", "unknown", "未知")



def _issued(row):
    return (type(row) in (tuple, list) and len(row) == 2 and named(row[0])
            and type(row[1]) is list and all(clock(t) for t in row[1]))


def scan(g, k, lo):
    """The caller has already verified the study and its current permission."""
    if (k, lo) not in (("cut", 100000), ("next", 104000)):
        return None
    # Read the original source, never a cleaned/synthetic row. A missing
    # reference is not a certified empty search, even if the list is empty.
    row = g(k, f"U/risk/[{lo},{lo+4000})")
    if not _issued(row):
        return None
    return sorted(t for t in row[1] if lo <= t < lo+4000)


MAX_MS = 2**63 - 1
MIN_MS = -2**63


def clock(value):
    return type(value) is int and 0 <= value <= MAX_MS


def _input(value, minimum=0):
    if value is not None and (not clock(value) or value < minimum):
        raise ValueError("Invalid classroom clock or rule input")
    return value


def _signed(n):
    return n if MIN_MS <= n <= MAX_MS else None


def timing(length, speed):
    """One rule, positive distance and speed. Only the rounded result is bounded."""
    _input(length, 1)
    _input(speed, 1)
    if length is not None and speed is not None:
        answer = (length * 1000 + speed - 1) // speed
        if answer <= MAX_MS:
            return answer


def _route(pair):
    if pair is None:
        return None
    if type(pair) not in (tuple, list) or len(pair) != 2:
        raise ValueError("Invalid classroom map")
    return timing(*pair)


def _exception(row):
    if not (type(row) in (tuple, list) and len(row) == 2 and named(row[0])):
        return None, None
    hits = row[1]
    if hits is None:
        return None, None
    if type(hits) is not list:
        raise ValueError("Invalid preparation list")
    for value in hits:
        _input(value)
    if None in hits:
        return None, None
    amount = sum(hits)
    # A certified count distinguishes an unrepresentable sum from a missing rule.
    return len(hits), amount if amount <= MAX_MS else None


def qualify(g, i):
    if i == "f":
        grant = g("f.license")
        if not (type(grant) in (tuple, list) and len(grant) == 2 and nat(grant[0])
                and grant[0] in (1, 3) and grant[1] is True):
            return None
    heard, free, due, t, path, goal = columns(g("p" + i), 6)
    _input(heard)
    _input(free)
    _input(due, 1)
    _input(t, 1)
    ready = max(heard, free) if None not in (heard, free) else None
    lower = max(v for v in (0, heard, free) if v is not None)
    base = _input(g("g1.time"), 1)
    count, extra = g("exception") if i == "a" else (0, 0)
    _input(extra)
    broken_total = count is not None and extra is None
    if base is None:
        route = g("G1")
        # A missing route is not a proof that an independent local clock is wrong.
        broken_total |= route is not None and None not in route
    floor = (1 if t is None else t) + (0 if extra is None else extra)
    if floor > MAX_MS or broken_total:
        # Neither T0 nor the increment can disqualify this new cut on overflow.
        floor = 1
        broken_total = True
    total = None
    if not broken_total and base is not None and base == t and extra is not None:
        total = base + extra
    latest = due - total if due is not None and total is not None else None
    slack = _signed(latest - ready) if None not in (ready, latest) else None
    late = due is not None and lower > due - floor
    hard = path == "blocked" or goal == "N" or late
    ok = slack is not None and path == "open" and goal == "Y"
    return ("N" if hard else "Y" if ok else "U", ready, latest, slack, due, total, path, goal)


def version(g):
    target = g("g2.time")
    if target is None:
        return None
    _, ready, _, _, due, old, path, goal = g("G1.case")
    if None in (ready, due, old) or path != "open" or goal != "Y":
        return None
    # Neither of the two requested results requires the old signed margin.
    for x, minimum in ((target[0], 1), (due, 1), (old, 1), (ready, 0)):
        _input(x, minimum)
    return [target[0] - old, _signed(due - target[0] - ready)]


_align = _engine["align"]
_compare = _engine["compare"]


def align(g):
    v = g("version")
    return _align(g) if v and v[1] is not None else None


def compare(g):
    v = g("version")
    return _compare(g) if v and v[1] is not None else None


def _command(row):
    if type(row) in (tuple, list) and len(row) > 2 and not clock(row[2]):
        return put(row, 2, None)
    return row


_screen = _engine["screen"]
_examine = _engine["examine"]
_known_prefix = _engine["known_prefix"]


def screen(p, axis, observed):
    return _screen(_command(p), axis, observed)


def known_prefix(raw):
    return _known_prefix(_command(raw))


def examine(i, vote, order):
    if type(vote) in (tuple, list) and len(vote) > 1 and nat(vote[1]) and not clock(vote[1]):
        # Let the existing task and clock binding checks precede "invalid time".
        vote = put(vote, 1, -1)
    return _examine(i, vote, order)


_formula = _engine["formula"]
_find = _engine["find"]
_group = _engine["group"]


def _study(g):
    # Let g sign the untouched observation first. Only the consumer loses
    # the inadmissible clock, not the independent fields of that witness.
    def read(key, selector=""):
        raw = g(key, selector) if selector else g(key)
        if key.startswith("pre."):
            return _command(raw)
        if key.endswith(".receipt"):
            return raw if clock(raw) else None
        return raw

    read.proof = getattr(g, "proof", None)
    return read


def find(g, i):
    return _find(_study(g), i)


def group(g):
    return _group(_study(g))


def formula(k, g):
    if k == "exception":
        return _exception(g("patch", "G1/outer/a@1512000"))
    if k in ("g1.time", "near"):
        return _route(g("G1" if k == "g1.time" else "short"))

    def read(key, selector=""):
        raw = g(key, selector) if selector else g(key)
        if len(key) == 2 and key[1] in WINDOWS:
            if key[0] == "p":
                return columns(raw, 6)
            if key[0] == "s":
                order, coverage, route, at = columns(raw, 4)
                return order, coverage, route, _input(at)
            if key[0] == "e":
                return _input(raw)
        if key.startswith("task."):
            if not (type(raw) in (tuple, list) and len(raw) == 2 and clock(raw[0])
                    and (raw[1] is None or clock(raw[1]) and raw[1] > raw[0])):
                raise ValueError("Invalid classroom task limits")
        if key.startswith("result.") and type(raw) in (tuple, list) and len(raw) == 2:
            if not clock(raw[0]) or raw[1] is not None and not clock(raw[1]):
                return None
        return raw

    read.proof = getattr(g, "proof", None)
    return _formula(k, read)


class _Table(dict):
    """Keep the release outside the 51 keys and their original evidence."""
    version = VERSION


def build(x, base=None, dirty=None):
    if type(base) is not _Table:
        base, dirty = None, None
    return _Table(_build(x, base, dirty))


def recompute(x, y, table, omit=None, reset=False, trace=None):
    if type(table) is not _Table:
        # A prior release or a deserialized table has no current read index.
        if omit is not None:
            raise ValueError("Use a current table for a dependency fault test")
        if trace is not None:
            trace.update(accepted=False, reset=True, reason="uncertified table")
        return build(y), set(KEYS), set()
    return _recompute(x, y, table, omit, reset, trace)

_digest = _engine["digest"]
_changed = _engine["changed"]
ABSENT = object()


def digest(value):
    # No JSON row, including {"no_file": true}, can stand for an absent key.
    if value is ABSENT:
        return sha256(b"absent-key").hexdigest()
    return _digest(value)


def changed(x, y):
    # The serialized proof treats tuple/list alike. For the clocks the original
    # Python interface requires a list. Revalidate even on equal JSON bytes.
    def list_field(row):
        return type(row) in (tuple, list) and len(row) == 2 and type(row[1]) is list
    keys = _changed(x, y)
    return keys | {k for k in ("cut", "next", "patch") if list_field(x.get(k)) != list_field(y.get(k))}


_engine.update(formula=formula, scan=scan, named=named, digest=digest, ABSENT=ABSENT, changed=changed,
               build=build, recompute=recompute, qualify=qualify, version=version, timing=timing,
               screen=screen, known_prefix=known_prefix, examine=examine,
               find=find, group=group, align=align, compare=compare)
# Export the case 7 interface. Its run(), all subroutines and both build
# directions resolve these same private bindings.
for _key, _value in _engine.items():
    if not _key.startswith("_") and (callable(_value) or _key.isupper()):
        globals().setdefault(_key, _value)


def verify():
    """Exercise the changed contract independently of the original 57 steps."""
    counts, record = Counter(), []
    original = seed(source()[0])
    edits = sequence(original)
    base = original | edits["01"] | edits["02"]
    references = (None, "", "   ", "unknown", "未知")
    extras = ("\t\u3000", " 未知 ", " UnKnOwN ", True, 1, ["A3"], {"ref": "A3"})
    dual = (("cut", "scan0", 100000), ("next", "scan1", 104000))
    chain = {"scan0", "find.A", "group", "lineage", "test", "X22.c", "X22.d"}

    def vary(name, old, table, patch, *, drop=None):
        changed_input = old | patch
        if drop:
            del changed_input[drop]
        fresh, dirty, errors = recompute(old, changed_input, table)
        assert not errors and fresh == build(changed_input)
        assert recompute(changed_input, old, fresh)[0] == table
        assert all(table[k] == fresh[k] for k in ("X21.a", "X21.b", "X21.c", *CHANNEL))
        result = values(fresh)
        assert result["X22.d"][0] == result["X22.c"] == [
            result["group"], result["lineage"], result["test"]]
        counts[name] += 1
        record.append([name, patch, drop, sorted(dirty), digest(fresh)])
        return result, fresh, dirty

    def inspect(table, key, node, lo, raw):
        # A missing, malformed or empty record remains an actual read.
        result, reads, signature = table[node]
        assert reads[key] == (digest(raw), f"U/risk/[{lo},{lo+4000})")
        assert signature == digest([node, result, reads])

    def missing(v, table, merged):
        group = v["group"]
        assert v["scan0"] is None and v["find.A"] == "missing"
        assert "A" in group["pending"] and "A" not in group["disputed"] + group["excluded"]
        assert "receipt" in group["gaps"]["A"] and not group["hard"]["A"]
        assert not group["clusters"] and v["lineage"] == "insufficient"
        assert not {"end.A", "N27", "currentRuling"} & table["test"][1].keys()
        if merged:
            assert group["aliases"]["A"] == ["A", "B"]
            assert not v["test"] and "end.B" not in table["test"][1]
        else:
            assert set(v["test"]) == {"B"} and v["test"]["B"][1:] == ["refute", -1000]
            assert "end.B" in table["test"][1]

    for merged in (False, True):
        x = base | ({"pre.B": base["pre.A"]} if merged else {})
        parent = build(x)
        for key, node, lo in dual:
            for ref, ticks in product(references + extras, ([lo+2000], [])):
                row = (ref, ticks)
                name = node + ("_markers" if ref in references else "_other")
                v, t, dirty = vary(name, x, parent, {key: row})
                inspect(t, key, node, lo, row)
                assert v[node] is None

                if key == "cut":
                    assert dirty == chain
                    missing(v, t, merged)
                else:
                    assert dirty == {"scan1"}
                    assert all(parent[k] == t[k] for k in chain)
            for row in (None, (), [], 1, {}, "A3", ["A3"], ("A3", None),
                        ("A3", [lo], 1), ("A3", [lo, None]), ("A3", [True]),
                        ("A3", [lo, -1]), ("A3", [float(lo)]), ("A3", (lo+2000,))):
                v, t, _ = vary("bad_records", x, parent, {key: row})
                inspect(t, key, node, lo, row)
                assert v[node] is None
                if node == "scan0":
                    missing(v, t, merged)
            for times, want in (([], []), ([lo-1, lo+4000], []),
                                ([lo+3999, lo-1, lo+4000, lo], [lo, lo+3999]),
                                ([lo+2000], [lo+2000])):
                row = ("A7", times)
                v, t, dirty = vary("certified", x, parent, {key: row})
                inspect(t, key, node, lo, row)
                assert v[node] == want
                if node == "scan1":
                    assert dirty == {"scan1"}
                elif not want:
                    assert v["find.A"] == "empty"
                    assert "A" in v["group"]["disputed" if merged else "excluded"]
                    assert "end.A" not in t["test"][1]
                    assert ("end.B" in t["test"][1]) != merged

                elif merged:
                    if want[0] == 102000:
                        assert v["test"]["A"][1] == "dispute" and "N27" in t["test"][1]
                    else:
                        assert "A" in v["group"]["disputed"] and not v["test"]
                else:
                    assert (v["lineage"] == "variant") == (want[0] == 102000)
                    assert v["test"]["A"][1:] == ["support", 3000]
            v, t, _ = vary("absent", x, parent, {}, drop=key)
            inspect(t, key, node, lo, ABSENT)
            assert v[node] is None
            absent = {k: value for k, value in x.items() if k != key}
            _, other, dirty = vary("absent", absent, t, {key: {"no_file": True}})
            assert node in dirty and t[node] != other[node]

    # Known differences survive an unproved receipt. A gap alone is not a conflict.
    for merged in (False, True):
        x = base | ({"pre.B": base["pre.A"]} if merged else {})
        parent = build(x)
        for ref in references + (" 未知 ", " Unknown "):
            for key, value in [
                    ("revision.A", ref), ("pre.A", put(x["pre.A"], 1, ["turn", ref])),
                    ("axis.A", put(AXIS, 0, ref)), ("axis.A", put(AXIS, 1, ref)),
                    ("axis.A", put(AXIS, 2, ref))]:
                v, t, _ = vary("other_gaps", x, parent, {key: value})
                assert "A" in v["group"]["pending"]
                assert not {"end.A", "N27"} & t["test"][1].keys()
                assert ("end.B" in t["test"][1]) != merged
            v, _, _ = vary("other_gaps", x, parent, {"end.A": (ref, 147000)})
            assert v["test"]["A"][1] == "missing record"
        for key, value in [("pre.A", put(x["pre.A"], 2, 105001)),
                           ("axis.A", put(AXIS, 0, "G2"))]:
            v, t, _ = vary("hard", x, parent, {key: value, "cut": ("未知", [102000])})
            assert "A" in v["group"]["disputed" if merged else "excluded"]
            assert not {"end.A", "N27"} & t["test"][1].keys()
            assert ("end.B" in t["test"][1]) != merged

        for grant in (None, (False, "study", True), (2, "display", True),
                      (2, "study", False), (2, "study", 1)):
            v, t, _ = vary("denied", x, parent, {"discoveryRight": grant})
            assert v["group"]["closed"] == "no right"
            assert not v["test"] and v["scan0"] is v["scan1"] is None
            assert not any(k.startswith(("pre.", "axis.", "end.")) or
                           k in ("cut", "next", "N27", "research") for k, _ in edges(t))
        x.update({"pov": "V", "V.receipt": 102000})
        parent = build(x)
        v, t, dirty = vary("other_seat", x, parent, {"cut": ("未知", [102000])})
        assert dirty == {"scan0"} and v["scan0"] is None
        assert "scan0" not in t["find.A"][1] and "scan0" not in t["group"][1]
        assert t["test"] == parent["test"] and v["find.A"][2] == 102000

    # Same semantic answer but distinct provenance. Both directions must
    # propagate the raw receipt even if both rejection reasons are identical.
    x = base | {"cut": ("unknown", [102000])}
    parent = build(x)
    for ref in ("未知", "  ", None):
        v, t, dirty = vary("same_answer", x, parent, {"cut": (ref, [102000])})
        assert dirty == chain and v["scan0"] is None
        for node in chain:
            assert t[node][2] != parent[node][2]
        missing(v, t, False)


    x = original.copy()
    for label, edit in edits.items():
        x.update(edit)
        if label == "08b":
            break
    parent = build(x)
    assert parent["test"][0]["A"][0]["applied"] == "N27@1"
    for ref in ("A5", " A4 ", *references):
        v, t, _ = vary("ruling", x, parent, {"cut": (ref, [102000])})
        if ref in references:
            missing(v, t, True)
        else:
            assert v["test"]["A"][1] == "dispute" and "N27" in t["test"][1]
    # A current authorization cannot rescue a different proof or an old cache.
    y = x | {"cut": ("未知", [102000])}
    old_table = dict(parent)
    trace = {}
    t, dirty, errors = recompute(y, y, old_table, trace=trace)
    assert not errors and not trace["accepted"] and dirty == set(KEYS)
    assert t == build(y) == build(y, old_table, set())
    missing(values(t), t, True)
    counts["old_table"] += 1
    record.append(["old_table", trace, digest(t)])


    # Same evidence defect on the other side of the case: G1 exceptions.
    parent = build(base)
    def assess(name, patch):
        y = base | patch
        t, dirty, diff = recompute(base, y, parent)
        assert not diff and t == build(y) and recompute(y, base, t)[0] == parent
        assert all(t[k] == parent[k] for k in chain | {"scan1"})
        assert all(t[k][0] == t["X21.c"][0] for k in CHANNEL)
        counts[name] += 1
        record.append([name, patch, sorted(dirty), digest(t)])
        return values(t), t
    bad_patches = [(ref, hits) for ref in references + extras for hits in ([], [6001])]
    bad_patches.extend([None, [], 0, ("bookA@1",), ("bookA@1", [None]),
                        ("bookA@1", None), ("unknown", [-1]), ("未知", [False])])
    for row in bad_patches:
        v, t = assess("patch_gap", {"patch": row})
        assert t["exception"][1]["patch"] == (digest(row), "G1/outer/a@1512000")
        assert v["exception"] == (None, None)
        assert v["Qa"][:5] == ("U", 1512000, None, None, 1560000)
        assert v["rates"]["windows"] == "bcdef" and v["X21.a"]["rates"] == v["rates"]
        check(v, [[4, 5], [3, 4], [3, 5], "-1/3"])
        assert not v["X21.b"] and not v["X21.c"]
        assert t["g2.time"] == parent["g2.time"]

    for before in (put(base["pa"], 0, 1518001), put(base["pa"], 4, "blocked"),
                   put(base["pa"], 5, "N")):
        v, _ = assess("patch_hard", {"patch": ("unknown", []), "pa": before})
        assert v["Qa"][0] == "N" and v["Qa"][2:4] == (None, None)
    for amt in (0, 5999, 6000, 6001):
        v, _ = assess("patch_known", {"patch": ("bookD", [amt] if amt else [])})
        assert v["Qa"][2:4] == (1518000-amt, 6000-amt)
        assert v["version"] == [8000-amt, -2000]
    for ref in references + (" Unknown ",):
        v, t = assess("same_invalid", {"permit": (1, True, "north", ref),
                                       "north": (ref, 100, 2)})
        assert "north" not in t["g2.time"][1] and v["g2.time"] is None
        assert not v["X21.c"] and t["X21.a"] == parent["X21.a"]
        v, _ = assess("same_invalid", {"scan.a": ref})
        assert v["Ca"] == "U" and v["version"] == [8000, -2000]

    for ref in references + (" Unknown ",):
        v, t, _ = vary("identity", base, parent, {"pre.A": put(base["pre.A"], 6, ref)})
        assert "root" in v["group"]["gaps"]["A"]
        assert all("A" not in ids for ids in v["group"]["aliases"].values())
        assert "end.A" not in t["test"][1] and set(v["test"]) == {"B"}
        v, t, _ = vary("identity", base, parent, {"pov": "V", "V.receipt": ref})
        assert "scan0" not in t["find.A"][1] and "A" in v["group"]["pending"]
        assert "end.A" not in t["test"][1] and set(v["test"]) == {"B"}
        v, t, _ = vary("identity", base, parent, {"initial": ref})
        assert not v["test"] and not v["group"]["clusters"]
        assert "family" not in t["lineage"][1]
        v, t, _ = vary("identity", base, parent, {"pov": ref})
        assert "observer" in v["group"]["gaps"]["A"]
        assert set(v["test"]) == {"B"} and "scan0" not in t["find.A"][1]

    return dict(counts=dict(counts), signature=digest(record))


def verify_ranges():
    """Third review. Full table, incremental reads, independent expectations, restore."""
    u, lo = MAX_MS, MIN_MS
    x = seed(source()[0])
    p, s = x["pa"], x["sa"]
    base = build(x)
    counts, record = Counter(), []

    def trial(name, patch, *, research=False):
        y = x | patch
        t, dirty, diff = recompute(x, y, base)
        assert not diff and t == build(y)
        restored, _, diff = recompute(y, x, t)
        assert not diff and restored == base
        for k in (("X21.a", "X21.b", "X21.c", *CHANNEL) if research else ("X22.c", "X22.d")):
            assert t[k] == base[k]
        v = values(t)
        assert all(v[k] == v["X21.c"] for k in CHANNEL)
        counts[name] += 1
        record.append([name, patch, sorted(dirty), digest(t)])
        return v, t

    def reject(patch):
        y = x | patch
        for fn in (lambda: build(y), lambda: recompute(x, y, base)):
            try:
                fn()
            except ValueError:
                continue
            raise AssertionError(patch)
        counts["reject"] += 1
        record.append(["reject", patch])

    def closed(v):
        assert all(v[k] is None for k in ("X21.b", "X21.c", *CHANNEL))

    for amount in (u - 42001, u - 42000, u - 41999, u):
        for amounts in ([amount], [amount - 3, 3]):
            v, t = trial("sum", {"patch": ("P1", amounts)})
            assert v["exception"] == (len(amounts), amount)
            total = 42000 + amount
            if total <= u:
                assert v["Qa"][:6] == ("N", p[0], p[2]-total, 48000-total, p[2], total)
                assert v["version"] == [50000-total, -2000] and v["export"]
            else:
                assert v["Qa"][:6] == ("U", p[0], None, None, p[2], None)
                assert v["version"] is None and v["rates"]["labels"]["a"] == "?"
                closed(v)
            assert v["a"][2] == 22000 and v["g2.time"][0] == 50000
            assert t["exception"][1]["patch"][0] == digest(("P1", amounts))
            assert "scan.a" not in t["Ca"][1]
            check(v, [[4, 5], [3, 4], [3, 5], "-1/3"])
    for pay in ([u-41999], [u, 1]):
        for idx, field, q in ((0, 1518001, "U"), (0, 1559999, "U"), (0, 1560000, "N"),
                              (1, 1560001, "N"), (4, "blocked", "N"), (5, "N", "N")):
            v, _ = trial("independent", {"pa": put(p, idx, field), "patch": ("P", pay)})
            assert v["Qa"][0] == q and v["Qa"][2:4] == (None, None)
            assert v["exception"] == (len(pay), pay[0] if len(pay) == 1 else None)
            closed(v)
    for z in (None, (None, 2), (84, None)):
        for r, expected in ((1553999, "U"), (1554000, "N")):
            v, _ = trial("missing", {"G1": z, "pa": (r, None, p[2], None, "open", "Y"),
                                     "patch": ("P", [6000])})
            assert v["Qa"][:4] == (expected, None, None, None)
            assert v["g1.time"] is None and v["g2.time"][0] == 50000
            closed(v)
    v, _ = trial("missing", {"pa": put(p, 2, None)})
    assert v["Qa"][:6] == ("U", p[0], None, None, None, p[3])
    assert v["a"][2] is None
    closed(v)
    for due in (1511998, 1511999, 1512000):
        q = put(p, 2, due)
        v, _ = trial("margin", {"patch": ("max", [u-42000]), "pa": q})
        expected = None if due == 1511998 else lo + due - 1511999
        assert v["Qa"][:6] == ("N", p[0], due-u, expected, due, u)
        assert v["version"] == [50000-u, due-1562000] and v["export"]
        v, t = trial("margin", {"north": ("old@1", u, 1000), "pa": q, "mode": "slope"})
        assert v["g2.time"][0] == u and v["version"] == [u-42000, expected]
        if expected is None:
            closed(v)
            assert "map1" not in t["frame"][1] and "P13.4" not in t["X21.c"][1]
        else:
            assert v["export"]
    for key in ("G1", "short", "north", "south"):
        for raw, speed, expected in ((1, u, 1), (1, 3, 334), (u, 1000, u),
                                    (u//1000, 1, u//1000*1000), (u//1000 + 1, 1, None),
                                    (18446744073709552, 2, None), (u, 2, None)):
            if key in ("north", "south"):
                patch = {"permit": (4, True, key, "G2@4"), key: ("G2@4", raw, speed)}
                v, t = trial("maps", patch)
                assert v["g2.time"] == ((expected, "G2@4", 4) if expected else None)
                assert t["X21.a"] == base["X21.a"]
                if expected is None:
                    assert v["version"] is None
                    closed(v)
                else:
                    assert v["version"] == [expected-42000, 48000-expected]
            else:
                v, t = trial("maps", {key: (raw, speed)})
                assert v["g1.time" if key == "G1" else "near"] == expected
                if key == "short":
                    assert t["X21.c"] == base["X21.c"]
                if key == "G1" and expected is None:
                    assert v["rates"]["pending"] == "abcdefg"
                    assert v["rates"]["reason"] == "no_eligible_window"
                    assert v["rates"]["adopt"] == v["rates"]["presence"] == [0, 0]
                    assert v["a"][2] == 22000
                    closed(v)
    for bad in (True, -1, 42000.0, "42", u+1):
        for idx in range(4):
            reject({"pa": put(p, idx, bad)})
        for patch in ({"G1": (bad, 2)}, {"short": (36, bad)}, {"patch": ("P", [1, bad])},
                      {"north": ("old@1", bad, 1)}, {"north": ("old@1", 1, bad)},
                      {"sa": put(s, 3, bad)}, {"ea": bad}):
            reject(patch)
        v, t = trial("sealed", {"patch": ("未知", [bad]), "permit": (2, False, "north", "old@1"),
                               "north": ("old@1", bad, 2), "f.license": (2, False), "ef": bad})
        assert v["exception"] == (None, None) and v["Qa"][0] == "U"
        assert not {"north", "ef", "pf"} & {key for key, _ in edges(t)}
        closed(v)
    for bad in ({"pa": put(p, 3, 0)}, {"pa": put(p, 2, 0)}, {"G1": (0, 2)},
                {"short": (36, 0)}, {"north": ("old@1", 0, 1)}, {"north": ("old@1", 1, 0)},
                {"patch": ("bookA@1", ())}, {"patch": ("bookA@1", [False])}):
        reject(bad)

    good = {"cut": ("A3", [102000])}
    for bad in (-1, False, 102000.0, u+1):
        for merged in (False, True):
            seed_case = good | ({"pre.B": x["pre.A"]} if merged else {})
            for patch, who in (({"cut": ("A3", [102000, bad])}, "A"),
                               ({"pre.A": put(x["pre.A"], 2, bad)}, "A"),
                               ({"pov": "V", "V.receipt": bad}, "A"),
                               ({"B.receipt": bad}, "B")):
                v, t = trial("report", seed_case | patch, research=True)
                root = "A" if merged else who
                assert root in v["group"]["pending"] and root not in v["group"]["disputed"]
                assert "end." + who not in t["test"][1]
                if merged:
                    assert {"end.A", "end.B"}.isdisjoint(t["test"][1])
                if "cut" in patch:
                    assert v["scan0"] is None
                    assert t["scan0"][1]["cut"][0] == digest(patch["cut"])
            vote = ("B@1", bad)
            v, t = trial("vote", seed_case | {"end.B": vote}, research=True)
            proof, verdict, margin = v["test"]["A" if merged else "B"]
            assert proof["votes"]["B"] == vote and proof["audit"]["B"] == "invalid time"
            assert "N27" not in t["test"][1]
            assert (verdict, margin) == (("support", 3000) if merged else ("uncertain", None))
        v, _ = trial("report", {"next": ("N", [bad])}, research=True)
        assert v["scan1"] is None and v["test"]["B"][1] == "refute"
    v, _ = trial("report", {"next": ("N", [u]), "end.B": ("B@1", u)}, research=True)
    assert v["scan1"] == [] and v["test"]["B"][1:] == ["refute", 150000-u]
    assert base == build(x)
    return dict(counts=dict(counts), signature=digest(record))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run the classroom checks without optimization")
    full = run()
    review = verify()
    print(json.dumps(dict(version=VERSION, steps=len(full["steps"]), keys=len(KEYS),
                          main=full["totals"]["main"], cases=sum(full["totals"]["counts"].values()),
                          proof=digest(full), checks=sum(review["counts"].values()), review=review, ranges=verify_ranges()),
                     ensure_ascii=False, sort_keys=True))
