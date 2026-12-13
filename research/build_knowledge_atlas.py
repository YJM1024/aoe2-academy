"""Build a deterministic offline handbook from the two v2.1 Markdown catalogues."""
import argparse
import json
import re
from collections import Counter
from graphlib import CycleError, TopologicalSorter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FILES = ("KNOWLEDGE-LAYERS.md", "KNOWLEDGE-COMBINATIONS.md")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def parse():
    towers, nodes = {}, {}
    for filename, kind in zip(FILES, "PX"):
        current = None
        for i, line in enumerate((ROOT / filename).read_text().splitlines(), 1):
            place = f"{filename}:{i}"
            if line.startswith("## "):
                current = None
                m = re.fullmatch(r"## ([PX]\d\d)　(.+)", line)
                if m:
                    current, title = m.groups()
                    require(current.startswith(kind) and current not in towers, place)
                    towers[current] = dict(title=title, nodes=[], document=filename)
            if not current:
                continue
            t = towers[current]
            if line.startswith("**"):
                match = re.fullmatch(r"\*\*(.+?)\*\* (.+)", line)
                require(match, place)
                t["question"], t["note"] = match.groups()
            if not re.match(r"^\| [PX]\d", line):
                continue
            cols = [x.strip() for x in line.strip("|").split("|")]
            require(all(cols) and len(cols) == (5 if kind == "P" else 6), place)
            key, name = cols[0].split(" ", 1)
            idx = len(t["nodes"])
            suffix = str(idx) if kind == "P" else chr(97 + idx)
            require(key == current + "." + suffix and key not in nodes, place)
            if kind == "P":
                product, dim, extra, gate = cols[1:]
                height, inputs = idx, []
            else:
                rawheight, rawinput, dim, product, gate = cols[1:]
                height, inputs, extra = int(rawheight), rawinput.split("、"), None
            dims = dim.split("、")
            require(len(set(dims)) == len(dims) and all(dims) and len(dims) >= 3, place)
            nodes[key] = dict(name=name, tower=current, height=height, output=product,
                              inputs=inputs, dimensions=dims, extra=extra, check=gate)
            t["nodes"].append(key)
    return towers, nodes


def validate(towers, nodes):
    require(list(towers) == [f"P{i:02}" for i in range(1, 20)] +
            [f"X{i:02}" for i in range(1, 25)], "unexpected catalogue")
    original = (ROOT / "KNOWLEDGE-V2.md").read_text().split("## 3　知识类型")[1].split("## 4　")[0]
    original_names = [line.split("|")[1].strip() for line in original.splitlines()
                      if line.startswith("| ")][1:]
    require(original_names == [t["title"] for k, t in towers.items() if k[0] == "P"],
            "type names differ from v2")
    require(Counter(k[0] for k in nodes) == {"P": 99, "X": 83}, "layer count")
    used_by = {k: [] for k in nodes}
    for k, n in nodes.items():
        require(n["output"] and n["check"] and n["name"], "missing field " + k)
        require((k[0] == "P" and n["extra"] and not n["inputs"]) or
                (k[0] == "X" and len(n["inputs"]) >= 2), "incomplete row " + k)
        require(len(set(n["inputs"])) == len(n["inputs"]), "duplicate reference " + k)
        for src in n["inputs"]:
            require(src in nodes, "unknown input " + src)
            used_by[src].append(k)
    order = list(TopologicalSorter({k: n["inputs"] for k, n in nodes.items()}).static_order())
    sources = {}
    for k in order:
        n = nodes[k]
        if k.startswith("P"):
            sources[k] = {n["tower"]}
        else:
            sources[k] = set().union(*(sources[s] for s in n["inputs"]))
            local = [nodes[s]["height"] for s in n["inputs"] if nodes[s]["tower"] == n["tower"]]
            require(1 + max(local, default=0) == n["height"], "wrong depth " + k)
    referenced = set()
    for key, t in towers.items():
        require(t.get("question") and t.get("note") and len(t["nodes"]) >= 2, key)
        if key[0] == "X":
            top = t["nodes"][-1]
            roots = [k for k in t["nodes"] if not any(p in t["nodes"] for p in used_by[k])]
            require(roots == [top] and len(sources[top]) > 1, "disconnected " + key)
            referenced.update(sources[top])
    require(len(referenced) == 19, "unreferenced knowledge type")
    return used_by


def test_bad_inputs(towers, nodes):
    sample = "X03.a"
    for update, expected in [
        ({"inputs": ["P99.0", "P03.2"]}, ValueError),
        ({"inputs": ["X03.d", "P03.2"]}, CycleError),
        ({"inputs": ["P03.2", "P03.2"]}, ValueError),
        ({"height": 20}, ValueError),
        ({"check": ""}, ValueError),
    ]:
        try:
            validate(towers, {**nodes, sample: {**nodes[sample], **update}})
        except expected:
            continue
        raise AssertionError(update)


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    towers, nodes = parse()
    used_by = validate(towers, nodes)
    test_bad_inputs(towers, nodes)
    obj = dict(version="2.1", towers=towers, nodes=nodes, used_by=used_by)
    template = (HERE / "knowledge_atlas.template").read_text()
    require(template.count("%%CATALOG%%") == 1, "template marker")
    compact = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    for suffix, data in [("json", json.dumps(obj, ensure_ascii=False, indent=2) + "\n"),
                         ("html", template.replace("%%CATALOG%%", compact))]:
        path = HERE / ("knowledge_atlas." + suffix)
        if args.write:
            path.write_text(data)
        else:
            require(path.read_text() == data, f"stale {path}")
    print("OK: 19 types, 99 layers, 24 composite towers, 83 nodes,",
          sum(len(v) for v in used_by.values()), "references, 5 negative tests")
    for prefix in "PX":
        print(prefix, sum(len(n["dimensions"]) for k, n in nodes.items()
                          if k.startswith(prefix)), "dimension placements")


if __name__ == "__main__":
    main()
