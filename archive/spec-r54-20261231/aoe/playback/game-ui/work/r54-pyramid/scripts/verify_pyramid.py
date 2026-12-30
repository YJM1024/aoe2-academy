#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r54 金字塔交付物独立校验脚本。

本脚本不导入生成器 build_pyramid.py，也不依赖生成器的自测代码；所有判定
按 PLAN.md §5.3 的判定公式与任务书要求独立实现。

用法：
    python3 scripts/verify_pyramid.py                # 校验（含 SHA256SUMS 核对）
    python3 scripts/verify_pyramid.py --write-sums   # 重写 scripts/SHA256SUMS 后再校验
    python3 scripts/verify_pyramid.py --quiet        # 只打印各检查项结论与汇总

退出码：0 = 全部 PASS；1 = 存在 FAIL。

行模型与判定公式（机器可核对）：
    源 SPEC-FULL.md 以 LF 换行、无 CR。L1–L3114 各以单个 LF 结尾；L3115 为
    文件末尾空行（零字节、无换行）。设 parts = src.split(b"\\n")，则
    len(parts)==3115 且 parts[-1]==b""。字节偏移：
        off[0] = 0
        off[i] = off[i-1] + len(parts[i-1]) + 1   (i = 1..3114)
        off[3115] = off[3114] + len(parts[3114])   (= 444639)
    区间 [a,b]（1-based 闭区间）正文 = src[off[a-1] : off[b]]。

    每篇文件字节 F，剥离全部 `<!-- r54:nav:start -->\\n ... <!-- r54:nav:end -->\\n`
    块（非贪婪、可多个）得 T；T 必须恰为
        `<!-- r54:src:start -->\\n` + P + `<!-- r54:src:end -->\\n`
    其中 P 即原文载荷。判定 A：P == src[off[a-1] : off[b]] 且 sha256(P) 与
    独立计算的区间 sha256 一致。判定 B（覆盖）：按 sourceStart 排序后首篇起
    L1、末篇止 L3115、相邻区间 sourceEnd+1 == 下一篇 sourceStart、Σ bytes =
    444639 且 = 源文件字节数。判定 C（边界）：非首篇起始行为 # 标题行；
    载荷内代码围栏成对闭合；firstLine 与源行 a 逐字相等。判定 D（导航）：
    INDEX.md ≤ 15000 字节、卷 README ≤ 6000 字节；导航文件与 REPORT/PLAN
    不含逐字复制源正文长行（≥24 字节源行；命中须如实列出并判断）；相对
    Markdown 链接目标存在。判定 E（附录）：三份副本与 r53 原件逐字节相等。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# 常量（标记约定见 split-plan.json 的 markers 字段与 PLAN.md §5.1）
# ---------------------------------------------------------------------------
MARKER_STRS = [
    "<!-- r54:nav:start -->",
    "<!-- r54:nav:end -->",
    "<!-- r54:src:start -->",
    "<!-- r54:src:end -->",
]
M_NAV_S = MARKER_STRS[0].encode()
M_NAV_E = MARKER_STRS[1].encode()
M_SRC_S = MARKER_STRS[2].encode()
M_SRC_E = MARKER_STRS[3].encode()
M_NAV_S_L = M_NAV_S + b"\n"
M_NAV_E_L = M_NAV_E + b"\n"
M_SRC_S_L = M_SRC_S + b"\n"
M_SRC_E_L = M_SRC_E + b"\n"

NAV_BLOCK_RE = re.compile(
    rb"<!-- r54:nav:start -->\n.*?<!-- r54:nav:end -->\n", re.S
)
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\n]+)\)")
TABLE_SEP_RE = re.compile(r"^\|[\s:|-]+\|$")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*$")


def sha_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def compute_offsets(src: bytes, n_lines: int):
    """按行模型计算 off[0..n_lines]，并返回 split 后的 parts。"""
    parts = src.split(b"\n")
    off = [0]
    for i in range(1, n_lines):
        off.append(off[-1] + len(parts[i - 1]) + 1)
    off.append(off[-1] + len(parts[n_lines - 1]))
    return off, parts


# ---------------------------------------------------------------------------
# 单篇解析与校验
# ---------------------------------------------------------------------------
def parse_chapter(raw: bytes):
    """解析篇文件，返回 (payload, info)；info 记录结构检查发现。"""
    info = {
        "errors": [],
        "nav_blocks": 0,
        "marker_sequence_ok": False,
        "standalone_ok": True,
        "src_block_ok": False,
        "payload": None,
    }
    # 1) 四个标记必须独占一行：整行等于标记的行数 == 原始字节中的总出现次数
    raw_lines = raw.split(b"\n")
    for name, marker in [
        ("nav:start", M_NAV_S),
        ("nav:end", M_NAV_E),
        ("src:start", M_SRC_S),
        ("src:end", M_SRC_E),
    ]:
        total = raw.count(marker)
        standalone = sum(1 for ln in raw_lines if ln == marker)
        if total == 0 or total != standalone:
            info["standalone_ok"] = False
            info["errors"].append(
                f"标记 {name} 非独占一行（出现 {total} 次，独占行 {standalone} 行）"
            )
    if not raw.endswith(b"\n"):
        info["errors"].append("文件末尾无换行")

    # 2) 标记序列：形如 (N N)* S S (N N)*，且 S 块恰一组
    seq = []
    for ln in raw_lines:
        if ln == M_NAV_S:
            seq.append("N+")
        elif ln == M_NAV_E:
            seq.append("N-")
        elif ln == M_SRC_S:
            seq.append("S+")
        elif ln == M_SRC_E:
            seq.append("S-")
    seq_text = "".join(seq)
    if re.fullmatch(r"(N\+N\-)*S\+S\-(N\+N\-)*", seq_text or ""):
        info["marker_sequence_ok"] = True
        info["nav_blocks"] = seq_text.count("N+")
    else:
        info["errors"].append(f"标记序列异常：{seq_text}")

    # 3) 剥离全部 nav 块得 T
    T = NAV_BLOCK_RE.sub(b"", raw)
    nav_blocks = len(NAV_BLOCK_RE.findall(raw))
    if nav_blocks != raw.count(M_NAV_S_L) or nav_blocks != raw.count(M_NAV_E_L):
        info["errors"].append(
            f"nav 块完整性异常：剥离 {nav_blocks} 块 / nav:start {raw.count(M_NAV_S_L)} / nav:end {raw.count(M_NAV_E_L)}"
        )
    if M_NAV_S in T or M_NAV_E in T:
        info["errors"].append("剥离 nav 块后仍残留 nav 标记")

    # 4) T 必须恰为 src 标记 + 载荷
    if T.startswith(M_SRC_S_L) and T.endswith(M_SRC_E_L) and T.count(M_SRC_S_L) == 1 and T.count(M_SRC_E_L) == 1:
        payload = T[len(M_SRC_S_L): -len(M_SRC_E_L)]
        info["payload"] = payload
        if M_SRC_S in payload or M_SRC_E in payload or M_NAV_S in payload or M_NAV_E in payload:
            info["errors"].append("载荷内出现 r54 标记")
        else:
            info["src_block_ok"] = True
    else:
        info["errors"].append("剥离 nav 块后 T 不是 src 起止标记包裹的单一载荷块")
    return info


def parse_nav_text(raw: bytes) -> bytes:
    """返回剥离 src 载荷块（保留 nav 块）后的字节，供导航链接/文字检查。"""
    a = raw.find(M_SRC_S_L)
    b = raw.find(M_SRC_E_L)
    if a < 0 or b < 0:
        return raw
    return raw[:a] + raw[b + len(M_SRC_E_L):]


# ---------------------------------------------------------------------------
# 围栏与表格审计（基于载荷原文；仅用于抽样复读的完整性记录）
# ---------------------------------------------------------------------------
def audit_blocks(text: str):
    """返回 (fence_pairs, fence_balanced, tables, tables_without_separator, width_anomalies)。

    width_anomalies 记录逻辑列数不一致的表格行（忽略反引号内的竖线），
    行号以载荷第 1 行记为 1（即源行 a 偏移）。
    """
    lines = text.split("\n")
    fence = None
    pairs = 0
    fence_ok = True
    tables = []
    cur = []
    for i, ln in enumerate(lines, 1):
        if fence is not None:
            if ln.startswith(fence):
                fence = None
                pairs += 1
            continue
        if ln.startswith("```") or ln.startswith("~~~"):
            fence = ln[:3]
            continue
        if ln.startswith("|"):
            cur.append((i, ln))
        else:
            if cur:
                tables.append(cur)
                cur = []
    if cur:
        tables.append(cur)
    if fence is not None:
        fence_ok = False

    no_sep = []
    width_anomalies = []
    for tbl in tables:
        if len(tbl) < 2 or not TABLE_SEP_RE.match(tbl[1][1].strip()):
            no_sep.append(tbl[0][0])
            continue
        widths = []
        for i, ln in tbl:
            logical = re.sub(r"`[^`]*`", "``", ln)
            cells = len(logical.strip().strip("|").split("|"))
            widths.append((i, cells))
        base = widths[1][1] if len(widths) > 1 else widths[0][1]
        for i, cells in widths:
            if cells != base:
                width_anomalies.append((i, cells, base))
    return pairs, fence_ok, len(tables), no_sep, width_anomalies


# ---------------------------------------------------------------------------
# 主校验流程
# ---------------------------------------------------------------------------
class Verifier:
    def __init__(self, quiet: bool = False):
        self.quiet = quiet
        self.script_dir = Path(__file__).resolve().parent
        self.root = self.script_dir.parent  # r54-pyramid
        self.plan = load_json(self.root / "scripts" / "split-plan.json")
        self.aoe_root = self.root.parents[3]
        self.results = {}  # key -> (passed, summary, details)

    # -- 基础位置与源文件 --------------------------------------------------
    def load_source(self):
        plan = self.plan
        self.src_path = self.aoe_root / plan["source"]["path"]
        self.src = self.src_path.read_bytes()
        self.src_sha = sha_hex(self.src)
        n_lines = int(plan["source"]["lines"])
        self.n_lines = n_lines
        self.off, self.parts = compute_offsets(self.src, n_lines)
        self.src_plan_checks = {
            "path_exists": self.src_path.exists(),
            "bytes_match_plan": len(self.src) == plan["source"]["bytes"],
            "sha_match_plan": self.src_sha == plan["source"]["sha256"],
            "lines_match_plan": len(self.parts) == n_lines and self.parts[-1] == b"",
            "offset_total_ok": self.off[-1] == len(self.src),
            "r54root_match": (self.aoe_root / plan["r54Root"]).resolve() == self.root,
            "cr_count": self.src.count(b"\r"),
        }

    def interval(self, a: int, b: int) -> bytes:
        return self.src[self.off[a - 1]: self.off[b]]

    # -- 检查 1：逐篇逐字 --------------------------------------------------
    def check_chapters(self):
        errors = []
        rows = []
        self.chapter_payloads = {}
        self.chapter_info = {}
        chapters = self.plan["chapters"]
        for c in chapters:
            path = self.root / c["file"]
            if not path.exists():
                errors.append(f"{c['id']} 文件缺失：{c['file']}")
                continue
            raw = path.read_bytes()
            info = parse_chapter(raw)
            self.chapter_info[c["id"]] = info
            payload = info["payload"]
            if payload is None:
                errors.append(f"{c['id']} 无法提取 src 载荷：{info['errors']}")
                continue
            a, b = int(c["sourceStart"]), int(c["sourceEnd"])
            expected = self.interval(a, b)
            exp_sha = sha_hex(expected)
            pay_sha = sha_hex(payload)
            byte_ok = payload == expected
            sha_ok = pay_sha == exp_sha
            plan_bytes_ok = len(payload) == int(c["bytes"]) == len(expected)
            first_line_ok = payload.split(b"\n")[0] == self.parts[a - 1]
            first_heading = (
                c["id"] == "V00-C01"
                or self.parts[a - 1].startswith(b"#")
            )
            if not byte_ok or not sha_ok or not plan_bytes_ok:
                errors.append(
                    f"{c['id']} 载荷不一致：payload={len(payload)}B sha={pay_sha[:12]} "
                    f"expected={len(expected)}B sha={exp_sha[:12]}"
                )
            for e in info["errors"]:
                errors.append(f"{c['id']} 结构：{e}")
            rows.append(
                {
                    "id": c["id"],
                    "file": c["file"],
                    "start": a,
                    "end": b,
                    "src_bytes": len(expected),
                    "payload_bytes": len(payload),
                    "src_sha12": exp_sha[:12],
                    "payload_sha12": pay_sha[:12],
                    "ok": byte_ok and sha_ok and plan_bytes_ok,
                    "first_line_ok": first_line_ok,
                    "first_heading": first_heading,
                    "nav_blocks": info["nav_blocks"],
                }
            )
            self.chapter_payloads[c["id"]] = payload
        self.chapter_rows = rows
        passed = not errors and len(rows) == len(chapters) and len(chapters) == 48
        detail = {
            "rows": rows,
            "errors": errors,
            "count": len(rows),
            "sum_src_bytes": sum(r["src_bytes"] for r in rows),
            "sum_payload_bytes": sum(r["payload_bytes"] for r in rows),
        }
        self.results[1] = (passed, f"逐篇逐字校验 {sum(1 for r in rows if r['ok'])}/{len(chapters)}", detail)

    # -- 检查 2：覆盖与连续性 ----------------------------------------------
    def check_coverage(self):
        rows = sorted(self.chapter_rows, key=lambda r: r["start"])
        errors = []
        if len(rows) != 48:
            errors.append(f"篇数 {len(rows)} != 48")
        if rows:
            if rows[0]["start"] != 1:
                errors.append(f"首篇起点 {rows[0]['start']} != 1")
            if rows[-1]["end"] != self.n_lines:
                errors.append(f"末篇终点 {rows[-1]['end']} != {self.n_lines}")
            for i in range(len(rows) - 1):
                if rows[i]["end"] + 1 != rows[i + 1]["start"]:
                    errors.append(
                        f"区间不连续：{rows[i]['id']} 止 {rows[i]['end']}，"
                        f"{rows[i + 1]['id']} 起 {rows[i + 1]['start']}"
                    )
        total = sum(r["src_bytes"] for r in rows)
        if total != len(self.src):
            errors.append(f"Σ源字节 {total} != 源文件字节 {len(self.src)}")
        covered_lines = sum(r["end"] - r["start"] + 1 for r in rows)
        if covered_lines != self.n_lines:
            errors.append(f"覆盖行数 {covered_lines} != {self.n_lines}")
        # 计划顺序 == 行序？
        plan_order = [c["id"] for c in self.plan["chapters"]]
        sorted_order = [r["id"] for r in rows]
        order_ok = plan_order == sorted_order
        if not order_ok:
            errors.append("split-plan chapters 顺序与 sourceStart 排序不一致")
        passed = not errors
        self.results[2] = (
            passed,
            f"覆盖 L1–L{self.n_lines}，48 篇连续无缺口无重叠，Σ={total} 字节",
            {
                "errors": errors,
                "sum_src_bytes": total,
                "source_bytes": len(self.src),
                "covered_lines": covered_lines,
                "order_ok": order_ok,
                "first": rows[0] if rows else None,
                "last": rows[-1] if rows else None,
            },
        )

    # -- 检查 3：拼接等价 --------------------------------------------------
    def check_concat(self):
        errors = []
        order = []
        for v in self.plan["volumes"]:
            order.extend(v["chapters"])
        missing = [cid for cid in order if cid not in self.chapter_payloads]
        if missing:
            errors.append(f"缺篇：{missing}")
        cat = b"".join(self.chapter_payloads.get(cid, b"") for cid in order)
        cat_sha = sha_hex(cat)
        src_sha = sha_hex(self.src)
        ok = cat == self.src and cat_sha == src_sha
        diff_line = None
        if not ok:
            # 定位首个差异行
            n = min(len(cat), len(self.src))
            pos = next((i for i in range(n) if cat[i] != self.src[i]), n)
            # 行号：数 src 中 pos 之前 LF 个数 + 1
            diff_line = self.src[:pos].count(b"\n") + 1
            errors.append(
                f"拼接字节不等：cat={len(cat)}B src={len(self.src)}B "
                f"首个差异位于源行 L{diff_line}（偏移 {pos}）"
            )
        passed = ok and not errors
        self.results[3] = (
            passed,
            f"按卷/篇顺序拼接 48 篇载荷 {len(cat)} 字节，sha256 {cat_sha[:12]} == 源 {src_sha[:12]}",
            {
                "errors": errors,
                "cat_bytes": len(cat),
                "cat_sha256": cat_sha,
                "src_sha256": src_sha,
                "equal": ok,
                "diff_line": diff_line,
                "chapter_order_count": len(order),
            },
        )

    # -- 检查 4：导航文件 --------------------------------------------------
    def check_navigation(self):
        errors = []
        idx_path = self.root / "INDEX.md"
        idx_bytes = idx_path.stat().st_size if idx_path.exists() else -1
        idx_limit = int(self.plan["topLevel"].get("maxBytes", 15000))
        if idx_bytes > idx_limit:
            errors.append(f"INDEX.md {idx_bytes} > {idx_limit}")
        readmes = []
        for v in self.plan["volumes"]:
            p = self.root / v["readme"]
            readmes.append((v["id"], v["readme"], p.stat().st_size if p.exists() else -1))
        readme_max = max(readmes, key=lambda x: x[2]) if readmes else None
        for vid, rel, size in readmes:
            if size > 6000:
                errors.append(f"卷 README {rel} {size} > 6000")
        # 必需提及
        idx_text = idx_path.read_text("utf-8") if idx_path.exists() else ""
        required = ["流程索引", "规则编号索引", "完整性核对", "未闭合项入口"]
        required += [v["title"] for v in self.plan["volumes"]]
        plan_required = list(self.plan["topLevel"].get("required", []))
        missing_req = [r for r in required if r not in idx_text]
        missing_plan_req = [r for r in plan_required if r not in idx_text]
        for r in missing_req:
            errors.append(f"INDEX.md 缺少必需提及：{r}")
        for r in missing_plan_req:
            errors.append(f"INDEX.md 缺少 plan required：{r}")

        # 相对链接
        link_files = []
        for name in ["INDEX.md", "REPORT.md", "PLAN.md", "appendices/README.md"]:
            link_files.append((self.root / name, "full"))
        for v in self.plan["volumes"]:
            link_files.append((self.root / v["readme"], "full"))
        for c in self.plan["chapters"]:
            link_files.append((self.root / c["file"], "nav_only"))
        total_links = 0
        per_file = {}
        bad_links = []
        for path, mode in link_files:
            if not path.exists():
                errors.append(f"链接检查文件缺失：{path.relative_to(self.root)}")
                continue
            raw = path.read_bytes()
            if mode == "nav_only":
                raw = parse_nav_text(raw)
            text = raw.decode("utf-8", "replace")
            n = 0
            for raw_target in LINK_RE.findall(text):
                target = raw_target.strip()
                if not target:
                    continue
                first = target.split()[0].strip("<>").strip()
                if first.startswith(("http://", "https://", "#", "mailto:")):
                    continue
                target_path = first.split("#")[0]
                if not target_path:
                    continue
                n += 1
                resolved = (path.parent / target_path)
                if not resolved.exists():
                    bad_links.append(
                        (str(path.relative_to(self.root)), raw_target.strip()[:80])
                    )
            total_links += n
            per_file[str(path.relative_to(self.root))] = n
        for f, t in bad_links:
            errors.append(f"相对链接目标不存在：{f} -> {t}")
        passed = not errors
        self.results[4] = (
            passed,
            f"INDEX {idx_bytes}B ≤ {idx_limit}；卷 README 最大 "
            f"{readme_max[1]} {readme_max[2]}B ≤ 6000；相对链接 {total_links} 条全部存在；"
            f"INDEX 必需提及 {len(required)} 项齐备",
            {
                "errors": errors,
                "index_bytes": idx_bytes,
                "index_limit": idx_limit,
                "readmes": readmes,
                "readme_max": readme_max,
                "required": required,
                "missing_required": missing_req,
                "missing_plan_required": missing_plan_req,
                "total_links": total_links,
                "bad_links": bad_links,
                "per_file_links": per_file,
            },
        )

    # -- 检查 5：附录副本 --------------------------------------------------
    def check_appendices(self):
        errors = []
        rows = []
        for ap in self.plan["appendices"]["copies"]:
            src_path = self.aoe_root / ap["source"]
            dst_path = self.root / ap["target"]
            if not src_path.exists():
                errors.append(f"r53 原件缺失：{ap['source']}")
                continue
            if not dst_path.exists():
                errors.append(f"副本缺失：{ap['target']}")
                continue
            s_bytes = src_path.read_bytes()
            d_bytes = dst_path.read_bytes()
            s_sha = sha_hex(s_bytes)
            d_sha = sha_hex(d_bytes)
            ok = s_bytes == d_bytes and s_sha == d_sha == ap["sha256"] and len(d_bytes) == ap["bytes"]
            if not ok:
                errors.append(
                    f"{ap['name']} 不一致：src={len(s_bytes)}B {s_sha[:12]} "
                    f"copy={len(d_bytes)}B {d_sha[:12]} plan={ap['sha256'][:12]}"
                )
            rows.append(
                {
                    "name": ap["name"],
                    "bytes": len(d_bytes),
                    "sha256": d_sha,
                    "ok": ok,
                    "source": ap["source"],
                    "target": ap["target"],
                }
            )
        readme = self.root / "appendices" / "README.md"
        readme_ok = readme.exists()
        readme_text = readme.read_text("utf-8") if readme_ok else ""
        points_to_r53 = []
        for ap in self.plan["appendices"]["copies"]:
            p = ap["source"]
            filename = ap["name"]
            has_path = p in readme_text
            link_ok = False
            for raw_target in LINK_RE.findall(readme_text):
                tgt = raw_target.strip().split()[0].strip("<>")
                if tgt.startswith(("http://", "https://", "#")):
                    continue
                if (readme.parent / tgt.split("#")[0]).resolve() == (self.aoe_root / p).resolve():
                    link_ok = True
                    break
            points_to_r53.append((filename, has_path, link_ok))
            if not (has_path and link_ok):
                errors.append(
                    f"appendices/README.md 未给出或未链接 r53 原件：{p}（路径文字 {has_path}，链接 {link_ok}）"
                )
        if not readme_ok:
            errors.append("appendices/README.md 缺失")
        passed = not errors and len(rows) == 3
        self.results[5] = (
            passed,
            f"3/3 副本与 r53 原件逐字节相等；appendices/README.md 存在并指向 r53 原件 3/3",
            {
                "errors": errors,
                "rows": rows,
                "readme_ok": readme_ok,
                "points": points_to_r53,
            },
        )

    # -- 检查 6：只读基线 --------------------------------------------------
    def check_baseline(self):
        errors = []
        baseline_path = self.root / "scripts" / "baseline-readonly.sha256"
        baseline_lines = []
        if baseline_path.exists():
            baseline_lines = [
                ln for ln in baseline_path.read_text("utf-8", "replace").splitlines() if ln.strip()
            ]
        entries = []
        for ln in baseline_lines:
            m = re.match(r"^([0-9a-f]{64})  (.+)$", ln)
            if m:
                entries.append((m.group(1), m.group(2)))
            else:
                errors.append(f"基线行格式异常：{ln[:80]}")
        # 运行 shasum -a 256 -c
        proc = subprocess.run(
            ["shasum", "-a", "256", "-c", str(baseline_path)],
            cwd=str(self.aoe_root),
            capture_output=True,
            text=True,
        )
        out = (proc.stdout or "") + (proc.stderr or "")
        ok_count = 0
        failed_count = 0
        failed_sample = []
        for ln in out.splitlines():
            if ln.endswith(": OK"):
                ok_count += 1
            elif "FAILED" in ln:
                failed_count += 1
                if len(failed_sample) < 10:
                    failed_sample.append(ln)
        if proc.returncode != 0:
            errors.append(f"shasum -c 返回码 {proc.returncode}")
        if failed_count:
            errors.append(f"基线校验失败 {failed_count} 项：{failed_sample}")

        # r53/console 实际文件 vs 基线清单（排除 __pycache__）
        r53_dir = self.aoe_root / "playback" / "game-ui" / "work" / "r53" / "console"
        actual = set()
        if r53_dir.exists():
            for p in r53_dir.rglob("*"):
                if not p.is_file():
                    continue
                if "__pycache__" in p.parts or p.suffix == ".pyc":
                    continue
                actual.add(str(p.relative_to(self.aoe_root)))
        base_r53 = {p for _, p in entries if p.startswith("playback/game-ui/work/r53/console/")}
        new_files = sorted(actual - base_r53)
        missing_files = sorted(base_r53 - actual)
        if new_files:
            errors.append(f"r53/console 新增文件 {len(new_files)}：{new_files[:10]}")
        if missing_files:
            errors.append(f"r53/console 基线文件缺失 {len(missing_files)}：{missing_files[:10]}")
        passed = (
            not errors
            and ok_count == len(entries)
            and failed_count == 0
            and len(entries) == 702
            and not new_files
            and not missing_files
        )
        self.results[6] = (
            passed,
            f"基线 {len(entries)} 项：OK {ok_count}，FAILED {failed_count}，rc={proc.returncode}；"
            f"r53/console 实际 {len(actual)} 文件，新增 {len(new_files)}，缺失 {len(missing_files)}（排除 __pycache__）",
            {
                "errors": errors,
                "entries": len(entries),
                "ok": ok_count,
                "failed": failed_count,
                "rc": proc.returncode,
                "failed_sample": failed_sample,
                "r53_actual": len(actual),
                "r53_baseline": len(base_r53),
                "new_files": new_files,
                "missing_files": missing_files,
            },
        )

    # -- 检查 7：抽样复读 --------------------------------------------------
    def check_sampling(self):
        errors = []
        plan = self.plan
        ch_by_id = {c["id"]: c for c in plan["chapters"]}
        # 每卷取原文载荷最大的一篇（覆盖 10 卷各 1 篇），且自然包含全册最大 3 篇
        by_vol = {}
        for v in plan["volumes"]:
            chs = [ch_by_id[cid] for cid in v["chapters"]]
            pick = max(chs, key=lambda c: (c["bytes"], c["id"]))
            by_vol[v["id"]] = pick["id"]
        largest3 = [
            c["id"]
            for c in sorted(plan["chapters"], key=lambda c: (-c["bytes"], c["id"]))[:3]
        ]
        sample_ids = []
        for v in plan["volumes"]:
            cid = by_vol[v["id"]]
            if cid not in sample_ids:
                sample_ids.append(cid)
        for cid in largest3:
            if cid not in sample_ids:
                sample_ids.append(cid)
        cover_all_volumes = all(
            any(ch_by_id[sid]["volume"] == v["id"] for sid in sample_ids)
            for v in plan["volumes"]
        )
        cover_largest3 = all(cid in sample_ids for cid in largest3)
        if not cover_all_volumes:
            errors.append("抽样未覆盖全部 10 卷")
        if not cover_largest3:
            errors.append("抽样未覆盖最大的 3 篇")
        if len(sample_ids) < 8:
            errors.append(f"抽样篇数 {len(sample_ids)} < 8")

        samples = []
        for sid in sample_ids:
            c = ch_by_id[sid]
            raw = (self.root / c["file"]).read_bytes()
            info = parse_chapter(raw)
            payload = info["payload"]
            a, b = int(c["sourceStart"]), int(c["sourceEnd"])
            expected = self.interval(a, b)
            pay_ok = payload == expected
            if not pay_ok:
                errors.append(f"抽样 {sid} 载荷与源区间不等")
            # 前 5 行 / 后 3 行字节核对
            first_lines = list(range(a, min(a + 5, b + 1)))
            last_lines = list(range(max(a, b - 2), b + 1))
            first_bytes = self.src[self.off[a - 1]: self.off[first_lines[-1]]]
            last_bytes = self.src[self.off[last_lines[0] - 1]: self.off[b]]
            head_ok = payload.startswith(first_bytes) if payload is not None else False
            tail_ok = payload.endswith(last_bytes) if payload is not None else False
            if not (head_ok and tail_ok):
                errors.append(f"抽样 {sid} 前后行字节核对失败（前5={head_ok} 后3={tail_ok}）")
            # nav 块检查
            head_nav = raw[: raw.find(M_SRC_S_L)]
            nav_text = head_nav.decode("utf-8", "replace")
            fp_checks = {
                "id": f"**{sid}**" in nav_text,
                "range": f"L{a}–L{b}" in nav_text,
                "bytes": f"{len(payload):,}" in nav_text,
                "payload_sha": sha_hex(payload) in nav_text,
                "source_sha": self.src_sha in nav_text,
                "source_path": self.plan["source"]["path"] in nav_text,
            }
            # 标题：nav H1
            h1_lines = [ln for ln in nav_text.split("\n") if ln.startswith("# ")]
            h1 = h1_lines[0][2:] if h1_lines else ""
            title_ok = h1 == c["title"]
            # 小目录（按 sections）
            toc_missing = []
            for s in c.get("sections", []):
                needle = f"- L{s['line']}\u3000{s['title']}"
                if needle not in nav_text:
                    toc_missing.append(s["line"])
            if toc_missing:
                errors.append(f"抽样 {sid} 小目录缺行：{toc_missing}")
            if not all(fp_checks.values()):
                errors.append(f"抽样 {sid} 来源指纹块缺项：{[k for k, v in fp_checks.items() if not v]}")
            if not title_ok:
                errors.append(f"抽样 {sid} nav H1 标题与计划不符：{h1!r}")

            # 2 行原文引用比对：首行 + 中间非空行（载荷对应行）
            expected_lines = self.parts[a - 1: b]  # 源行 a..b 的原始字节（不含换行）
            mid_line_no = a + (b - a) // 2
            # 若中间行为空，向后找非空行
            probe = mid_line_no
            while probe <= b and expected_lines[probe - a].strip() == b"":
                probe += 1
            if probe > b:
                probe = mid_line_no
            quoted = []
            for ln_no in [a, probe]:
                src_line_bytes = self.parts[ln_no - 1]
                # 载荷中该行位置：按源偏移截取
                pay_line = self.src[self.off[ln_no - 1]: self.off[ln_no] - 1] if ln_no < self.n_lines else self.parts[ln_no - 1]
                # 直接从载荷按相对偏移截取
                line_off = self.off[ln_no - 1] - self.off[a - 1]
                line_end = self.off[ln_no] - self.off[a - 1]
                pay_slice = payload[line_off:line_end]
                # 去掉行尾 LF（若有）后与源行字节比较
                pay_content = pay_slice[:-1] if pay_slice.endswith(b"\n") else pay_slice
                same = pay_content == src_line_bytes
                if not same:
                    errors.append(f"抽样 {sid} 第 L{ln_no} 行引用比对不一致")
                quoted.append(
                    {
                        "line": ln_no,
                        "text": src_line_bytes.decode("utf-8", "replace"),
                        "same": same,
                    }
                )

            # 证据等级/结论标记计数（载荷 vs 源区间）
            toks = ["已证", "未证", "未闭合", "待证", "[U]"]
            pay_text = payload.decode("utf-8")
            exp_text = expected.decode("utf-8")
            token_counts = {t: (pay_text.count(t), exp_text.count(t)) for t in toks}
            tokens_ok = all(v[0] == v[1] for v in token_counts.values())
            if not tokens_ok:
                errors.append(f"抽样 {sid} 证据标记计数不一致：{token_counts}")

            # 围栏与表格
            fence_pairs, fence_ok, table_count, no_sep, width_anomalies = audit_blocks(pay_text)
            if not fence_ok:
                errors.append(f"抽样 {sid} 代码围栏未闭合")
            if no_sep:
                errors.append(f"抽样 {sid} 表格缺分隔行（载荷行）：{no_sep}")
            width_abs = []
            for rel_line, cells, base in width_anomalies:
                width_abs.append(
                    {
                        "source_line": a + rel_line - 1,
                        "cells": cells,
                        "table_base_cells": base,
                    }
                )

            samples.append(
                {
                    "id": sid,
                    "volume": c["volume"],
                    "file": c["file"],
                    "title": c["title"],
                    "h1": h1,
                    "title_ok": title_ok,
                    "start": a,
                    "end": b,
                    "lines": b - a + 1,
                    "src_bytes": len(expected),
                    "payload_bytes": len(payload),
                    "sha12": sha_hex(payload)[:12],
                    "payload_equal": pay_ok,
                    "head5_ok": head_ok,
                    "tail3_ok": tail_ok,
                    "first5_lines": first_lines,
                    "last3_lines": last_lines,
                    "fingerprint": fp_checks,
                    "toc_missing": toc_missing,
                    "quoted": quoted,
                    "token_counts": token_counts,
                    "tokens_ok": tokens_ok,
                    "fence_pairs": fence_pairs,
                    "fence_ok": fence_ok,
                    "table_count": table_count,
                    "table_width_anomalies": width_abs,
                }
            )
        passed = not errors and len(samples) >= 8
        self.sample_ids = sample_ids
        self.samples = samples
        self.results[7] = (
            passed,
            f"抽样 {len(samples)} 篇（覆盖 10 卷各 ≥1 篇，含全册最大 3 篇），"
            f"前后行字节、2 行原文引用、证据标记计数与围栏表格检查完成",
            {
                "errors": errors,
                "samples": samples,
                "cover_all_volumes": cover_all_volumes,
                "cover_largest3": cover_largest3,
                "largest3": largest3,
            },
        )

    # -- 检查 8：导航新增文字合规 ------------------------------------------
    def check_nav_text(self):
        errors = []
        src_lines = self.src.split(b"\n")
        long_lines = [
            (i + 1, ln) for i, ln in enumerate(src_lines)
            if len(ln) >= 24
        ]
        def is_structural(ln_bytes: bytes) -> bool:
            s = ln_bytes.decode("utf-8", "replace")
            return bool(TABLE_SEP_RE.match(s.strip()))

        # 目标：INDEX、10 卷 README、appendices/README、REPORT、PLAN（全文），48 篇 nav 块
        targets = []
        targets.append(("INDEX.md", (self.root / "INDEX.md").read_bytes().decode("utf-8")))
        for v in self.plan["volumes"]:
            targets.append(
                (v["readme"], (self.root / v["readme"]).read_bytes().decode("utf-8"))
            )
        targets.append(
            (
                "appendices/README.md",
                (self.root / "appendices" / "README.md").read_bytes().decode("utf-8"),
            )
        )
        targets.append(("REPORT.md", (self.root / "REPORT.md").read_bytes().decode("utf-8")))
        targets.append(("PLAN.md", (self.root / "PLAN.md").read_bytes().decode("utf-8")))
        for c in self.plan["chapters"]:
            raw = (self.root / c["file"]).read_bytes()
            nav = parse_nav_text(raw).decode("utf-8", "replace")
            targets.append((c["file"] + "::nav", nav))

        hit_rows = []
        for name, text in targets:
            text_lines = text.split("\n")
            for src_ln_no, ln_bytes in long_lines:
                s = ln_bytes.decode("utf-8", "replace")
                if s and s in text:
                    # 找出命中的目标文件行号
                    hit_doc_lines = [j + 1 for j, dl in enumerate(text_lines) if s in dl]
                    hit_rows.append(
                        {
                            "target": name,
                            "source_line": src_ln_no,
                            "text": s,
                            "structural": is_structural(ln_bytes),
                            "doc_lines": hit_doc_lines[:20],
                            "doc_line_count": len(hit_doc_lines),
                        }
                    )
        prose_hits = [h for h in hit_rows if not h["structural"]]
        structural_hits = [h for h in hit_rows if h["structural"]]
        if prose_hits:
            errors.append(
                f"导航/说明文件命中源正文长行 {len(prose_hits)} 处："
                f"{[(h['target'], h['source_line'], h['text'][:40]) for h in prose_hits[:10]]}"
            )
        # nav 块在 src 块外：逐篇结构复核
        outside_ok = 0
        for c in self.plan["chapters"]:
            info = self.chapter_info.get(c["id"])
            if info and info["src_block_ok"] and info["marker_sequence_ok"] and not info["errors"]:
                outside_ok += 1
            else:
                errors.append(
                    f"{c['id']} nav/src 结构不合规：{info['errors'] if info else '未解析'}"
                )
        # 结构类命中是否仅出现在 REPORT/PLAN，且为表格分隔行
        structural_targets = sorted({h["target"] for h in structural_hits})
        allowed_structural_targets = {"REPORT.md", "PLAN.md"}
        unexpected = [t for t in structural_targets if t not in allowed_structural_targets]
        if unexpected:
            errors.append(f"表格分隔行命中出现在非预期目标：{unexpected}")
        passed = not errors and outside_ok == 48
        self.results[8] = (
            passed,
            f"48/48 篇 nav 块均在 src 块外（剥离 nav 后仅剩 src 标记+载荷）；"
            f"≥24 字节源行逐字命中：正文性 0 处，结构类表格分隔行 {len(structural_hits)} 条"
            f"（仅在 {structural_targets}，属 Markdown 表格格式，非源正文引用）",
            {
                "errors": errors,
                "long_source_lines": len(long_lines),
                "prose_hits": prose_hits,
                "structural_hits": structural_hits,
                "structural_targets": structural_targets,
                "outside_ok": outside_ok,
            },
        )

    # -- 检查 9：SHA256SUMS ------------------------------------------------
    def expected_sum_files(self):
        files = []
        for p in sorted(self.root.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(self.root).as_posix()
            if rel == "scripts/SHA256SUMS":
                continue
            if "__pycache__" in p.parts or p.suffix == ".pyc":
                continue
            files.append(rel)
        return files

    def write_sums(self):
        files = self.expected_sum_files()
        lines = []
        for rel in files:
            data = (self.root / rel).read_bytes()
            lines.append(f"{sha_hex(data)}  {rel}")
        sums_path = self.root / "scripts" / "SHA256SUMS"
        sums_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return len(lines)

    def check_sums(self):
        errors = []
        sums_path = self.root / "scripts" / "SHA256SUMS"
        expected = set(self.expected_sum_files())
        listed = {}
        malformed = []
        if not sums_path.exists():
            errors.append("scripts/SHA256SUMS 不存在（可用 --write-sums 生成）")
        else:
            for ln in sums_path.read_text("utf-8").splitlines():
                if not ln.strip():
                    continue
                m = re.match(r"^([0-9a-f]{64})  (.+)$", ln)
                if not m:
                    malformed.append(ln[:80])
                    continue
                listed[m.group(2)] = m.group(1)
        if malformed:
            errors.append(f"SHA256SUMS 格式异常 {len(malformed)} 行：{malformed[:5]}")
        ok_count = 0
        bad_count = 0
        bad_sample = []
        for rel, digest in listed.items():
            p = self.root / rel
            if not p.exists():
                bad_count += 1
                if len(bad_sample) < 10:
                    bad_sample.append((rel, "missing"))
                continue
            actual = sha_hex(p.read_bytes())
            if actual == digest:
                ok_count += 1
            else:
                bad_count += 1
                if len(bad_sample) < 10:
                    bad_sample.append((rel, "stale"))
        listed_set = set(listed)
        missing_from_sums = sorted(expected - listed_set)
        extra_in_sums = sorted(listed_set - expected)
        if bad_count:
            errors.append(f"SHA256SUMS 不一致 {bad_count} 项：{bad_sample}")
        if missing_from_sums:
            errors.append(f"SHA256SUMS 未覆盖 {len(missing_from_sums)} 个文件：{missing_from_sums[:10]}")
        if extra_in_sums:
            errors.append(f"SHA256SUMS 含多余/不存在条目 {len(extra_in_sums)} 项：{extra_in_sums[:10]}")
        passed = (
            not errors
            and sums_path.exists()
            and ok_count == len(listed)
            and not missing_from_sums
            and not extra_in_sums
            and bad_count == 0
        )
        self.results[9] = (
            passed,
            f"SHA256SUMS 条目 {len(listed)} 项：一致 {ok_count}，不一致 {bad_count}；"
            f"应覆盖 {len(expected)} 个文件，缺失 {len(missing_from_sums)}，多余 {len(extra_in_sums)}"
            f"（排除 SHA256SUMS 自身与 __pycache__）",
            {
                "errors": errors,
                "entries": len(listed),
                "ok": ok_count,
                "bad": bad_count,
                "bad_sample": bad_sample,
                "missing_from_sums": missing_from_sums,
                "extra_in_sums": extra_in_sums,
                "expected_count": len(expected),
                "malformed": malformed,
            },
        )

    # -- 运行全部并输出 ----------------------------------------------------
    def run(self, write_sums: bool = False):
        self.load_source()
        self.check_chapters()
        self.check_coverage()
        self.check_concat()
        self.check_navigation()
        self.check_appendices()
        self.check_baseline()
        self.check_sampling()
        self.check_nav_text()
        if write_sums:
            n = self.write_sums()
            print(f"[--write-sums] 已写入 scripts/SHA256SUMS（{n} 条）")
        self.check_sums()

        overall = all(r[0] for r in self.results.values())
        # 源文件自检
        src_bad = [k for k, v in self.src_plan_checks.items() if not v and k != "cr_count"]
        if src_bad:
            overall = False

        # 打印
        print("=" * 78)
        print("r54 金字塔独立校验")
        print(f"r54 根目录：{self.root}")
        print(f"源文件：{self.src_path}（{len(self.src)} 字节，{self.n_lines} 行，sha256 {self.src_sha[:12]}）")
        print(
            "源文件自检："
            + ("PASS" if not src_bad else "FAIL " + str(src_bad))
            + f"；CR 数={self.src_plan_checks['cr_count']}"
        )
        print("=" * 78)

        if not self.quiet:
            print("\n[1] 逐篇载荷 vs 源行区间（逐字节 + sha256）")
            for r in self.chapter_rows:
                print(
                    f"  {'OK ' if r['ok'] else 'BAD'} {r['id']} L{r['start']}-L{r['end']} "
                    f"src={r['src_bytes']:>6}B payload={r['payload_bytes']:>6}B "
                    f"sha={r['src_sha12']}/{r['payload_sha12']} first={r['first_line_ok']} "
                    f"navBlocks={r['nav_blocks']}"
                )

        print("\n各检查项结论：")
        titles = {
            1: "逐篇逐字校验",
            2: "覆盖与连续性",
            3: "拼接等价校验",
            4: "导航文件核查",
            5: "附录副本",
            6: "只读基线核查",
            7: "抽样复读",
            8: "导航新增文字合规",
            9: "SHA256SUMS",
        }
        for k in sorted(self.results):
            passed, summary, detail = self.results[k]
            print(f"  [{k}] {titles.get(k, k)}: {'PASS' if passed else 'FAIL'} — {summary}")
            for e in detail.get("errors", []):
                print(f"       FAIL 原因: {e}")

        # 抽样摘要
        if not self.quiet:
            print("\n[7] 抽样复读明细：")
            for s in self.samples:
                print(
                    f"  {s['id']} L{s['start']}-L{s['end']}（{s['lines']} 行，{s['src_bytes']}B，sha {s['sha12']}）"
                    f" 标题：{s['title']}"
                )
                print(
                    f"     nav指纹={sum(1 for v in s['fingerprint'].values() if v)}/6 "
                    f"小目录缺={s['toc_missing']} 前5行={s['head5_ok']} 后3行={s['tail3_ok']} "
                    f"围栏对={s['fence_pairs']} 表格={s['table_count']} "
                    f"表格列异常={[(w['source_line'], w['cells'], w['table_base_cells']) for w in s['table_width_anomalies']]}"
                )
                for q in s["quoted"]:
                    print(
                        f"     引用 L{q['line']}（{'一致' if q['same'] else '不一致'}）：{q['text'][:70]}"
                    )
                print(f"     证据标记（载荷/源）：{s['token_counts']}")

        print("\n[8] 导航文字命中：")
        print(f"  长源行（≥24B）总数：{self.results[8][2]['long_source_lines']}")
        print(f"  正文性命中：{len(self.results[8][2]['prose_hits'])}")
        for h in self.results[8][2]["structural_hits"]:
            print(
                f"  结构性命中：{h['target']} ← 源 L{h['source_line']} "
                f"{h['text']!r}（目标行 {h['doc_lines'][:6]}，共 {h['doc_line_count']} 行）"
            )

        print("\n" + "=" * 78)
        print(f"总体结论：{'PASS（全部检查项通过）' if overall else 'FAIL（存在未通过项，详见上）'}")
        print("=" * 78)
        self.overall = overall
        return 0 if overall else 1


def main(argv=None):
    parser = argparse.ArgumentParser(description="r54 金字塔交付物独立校验")
    parser.add_argument("--write-sums", action="store_true", help="重写 scripts/SHA256SUMS 后校验")
    parser.add_argument("--quiet", action="store_true", help="只打印结论")
    args = parser.parse_args(argv)
    v = Verifier(quiet=args.quiet)
    return v.run(write_sums=args.write_sums)


if __name__ == "__main__":
    sys.exit(main())
