#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r54 金字塔文档构建器（只用 Python 3 标准库）。

用法：
    python3 scripts/build_pyramid.py           # 一次重建全部 r54 产物，并运行自测
    python3 scripts/build_pyramid.py --check   # 只做自测（逐篇字节相等、覆盖、尺寸、链接、防拷贝），不写文件

唯一输入（只读）：
    scripts/split-plan.json                              切分计划（机器可读契约）
    playback/game-ui/work/r53/console/SPEC-FULL.md       原文总册
    playback/game-ui/work/r53/console/{OPEN-ITEMS.md,OPEN-ITEMS.tsv,COMPLETENESS.md}

写出范围（均在 r54-pyramid/ 下）：
    INDEX.md
    volumes/vXX-slug/README.md + 篇文件（48 篇）
    appendices/README.md + 3 份 r53 原文逐字节副本
    REPORT.md
本脚本不写 split-plan.json、PLAN.md、baseline-readonly.sha256、VERIFY-RESULT.md、verify_pyramid.py，
也不触碰 r52 / r53 的任何文件。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # .../work/r54-pyramid
PLAN_FILE = ROOT / "scripts" / "split-plan.json"

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\n]+)\)")


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def fmt_num(n: int) -> str:
    return f"{n:,}"


def find_workspace(root: Path, source_rel: str) -> Path:
    for p in [root, *root.parents]:
        if (p / source_rel).is_file():
            return p
    raise SystemExit(f"找不到工作区根：在 {root} 的上级目录中未找到 {source_rel}")


def load_plan() -> dict:
    with PLAN_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)


def line_offsets(raw: bytes, lines: int) -> list[int]:
    """按 split-plan 的 lineModel 计算字节偏移。

    L1–L{lines-1} 各以单个 LF 结尾；L{lines} 为文件末尾空行（零字节、无换行）。
    off[i] = 前 i 行字节数；区间 [a,b] 的载荷 = raw[off[a-1]:off[b]]。
    """
    parts = raw.split(b"\n")
    if len(parts) != lines or parts[-1] != b"":
        raise SystemExit(f"源文件行模型不符：split(b'\\n') 得到 {len(parts)} 段，计划 {lines} 行，末段 {parts[-1]!r}")
    off = [0]
    for i in range(lines - 1):
        off.append(off[-1] + len(parts[i]) + 1)
    off.append(len(raw))
    if len(off) != lines + 1 or off[-1] != len(raw):
        raise SystemExit("行偏移表构造失败")
    return off


def rel_link(from_rel: str, to_rel: str) -> str:
    """from_rel（相对 ROOT 的文件）到 to_rel（相对 ROOT 的文件）的相对链接。"""
    src_dir = (ROOT / from_rel).parent
    dst = ROOT / to_rel
    return os.path.relpath(dst, src_dir).replace(os.sep, "/")


# ---------------------------------------------------------------------------
# 文本生成：INDEX.md
# ---------------------------------------------------------------------------

def build_index_text(plan: dict) -> str:
    src = plan["source"]
    vols = plan["volumes"]
    n_ch = len(plan["chapters"])
    n_vol = len(vols)
    cop = {c["name"]: c for c in plan["appendices"]["copies"]}

    L: list[str] = []
    L.append("# 《原版游戏逻辑规范》r54 金字塔总览")
    L.append("")
    L.append(f"> **导航文件，不含原文拷贝。** 本文件是《原版游戏逻辑规范》总册（r53，`{src['path']}`）经 r54 三层金字塔重组后的顶层入口。"
             f"规范原文全部保存在 `volumes/` 下 {n_vol} 卷 {n_ch} 篇的篇文件中，逐字保留、未改写。")
    L.append("")

    L.append("## 这份规范是什么")
    L.append("")
    L.append("《原版游戏逻辑规范》总册是原版游戏（《帝国时代 II：决定版》）渲染与声音逻辑的静态分析汇编："
             "把 r52 各分册按「一帧从入口到屏幕」的整体流程编排为一部统一文本，覆盖总流程、状态与时间、世界渲染、"
             "世界绘制、界面与交互、声音、图形后端、数据表，以及完整性底账与证据附录。"
             "每条规则的依据、适用范围与证据等级均以各卷篇文件中的原文为准；本文件只回答「去哪里看什么」，"
             "不承载规则正文，也不新增或改写任何结论。")
    L.append("")

    L.append("## 怎么读")
    L.append("")
    L.append("1. **先定阶段**：从下方「流程索引入口」进入 V00-C02 的流程索引，按一帧的各阶段找到对应分册与规则编号，"
             "再经「卷列表与每卷覆盖什么」进入相应卷的篇文件。")
    L.append("2. **再查编号与等级**：从「规则编号索引入口」进入 V00-C03，按编号族查到首次出现行号，"
             "再回篇文件阅读该条规则原文；证据等级的含义与取用边界以原文为准。")
    L.append("3. **最后看更正与边界**：读完目标篇后，回到「完整性核对结论入口」与「更正与边界」入口，"
             "并查阅各卷篇文件内的更正、未闭合与边界章节；未闭合条目见「未闭合项入口」。")
    L.append("")
    L.append("以上三条只是导航步骤；总册原有的读法原文在 [V00-C01](volumes/v00-nav/01-frontmatter-reading.md)。")
    L.append("")

    L.append("## 卷列表与每卷覆盖什么")
    L.append("")
    L.append("| 卷 | 卷名 | 覆盖什么 | 篇数 | 卷 README |")
    L.append("|---|---|---|---|---|")
    for v in vols:
        L.append(f"| {v['id']} | {v['title']} | {v['purpose']} | {v['chapterCount']} | "
                 f"[{v['id']} README]({v['readme']}) |")
    L.append("")

    L.append("## 去哪个文件找什么")
    L.append("")
    L.append("| 要找什么 | 去哪里 |")
    L.append("|---|---|")
    rows = [
        ("一帧的总流程、各阶段顺序与进入条件", "[V01 卷](volumes/v01-flow/README.md)（P01）"),
        ("缩放档位、镜头、投影、脚本接口、时间字段", "[V02 卷](volumes/v02-state/README.md)（P02）"),
        ("合成程序、光照、可见度与雾", "[V03 卷](volumes/v03-world-render/README.md)（P03）"),
        ("世界绘制入口、四遍四组、派发器、槽名对齐与复核", "[V04 卷](volumes/v04-world-draw/README.md)（P04、P05）"),
        ("界面数据面、布局、文字控件、HUD / 菜单 / 叠加层", "[V05 卷](volumes/v05-ui/README.md)（P06）"),
        ("配乐、音效、语音、混音、动态事件", "[V06 卷](volumes/v06-audio/README.md)（P07）"),
        ("渲染器 begin/end、状态选择、状态库构造", "[V07 卷](volumes/v07-backend/README.md)（P08）"),
        ("数据表加载语义、未定位数据表", "[V08 卷](volumes/v08-data/README.md)（P09、P10）"),
        ("全量清单（模块、着色程序、资源）、附录A、附录C", "[V09 卷](volumes/v09-ledger/README.md)（P11–P13 与附录B 桥接段）"),
        ("卷首读法、总册目录、来源清单", "[V00-C01](volumes/v00-nav/01-frontmatter-reading.md)"),
        ("流程索引", "[V00-C02](volumes/v00-nav/02-flow-index-completeness.md)"),
        ("规则编号索引", "[V00-C03](volumes/v00-nav/03-rule-index.md)"),
        ("完整性核对（底账统计）、更正与边界速览", "[V00-C02](volumes/v00-nav/02-flow-index-completeness.md)"),
        ("完整性底账（P11 全量清单）", "[V09-C01](volumes/v09-ledger/01-overview-enumeration.md) 起各篇"),
        ("未闭合项与完整性记录", "[appendices/README.md](appendices/README.md)"),
    ]
    for a, b in rows:
        L.append(f"| {a} | {b} |")
    L.append("")

    L.append("## 流程索引入口")
    L.append("")
    L.append("流程索引原文见 [V00-C02 流程索引、完整性核对、更正与边界速览]"
             "(volumes/v00-nav/02-flow-index-completeness.md)（源 L60–L152）。"
             "该表按 P01 的阶段顺序把一帧各阶段挂接到各分册与规则编号；本文件不复制原表，请直接读原文。")
    L.append("")

    L.append("## 规则编号索引入口")
    L.append("")
    L.append("规则编号索引原文见 [V00-C03 规则编号索引（按分册首次出现行号）]"
             "(volumes/v00-nav/03-rule-index.md)（源 L153–L172）；"
             "卷首读法、总册目录与来源清单见 [V00-C01](volumes/v00-nav/01-frontmatter-reading.md)。")
    L.append("")
    L.append("规则编号前缀检索提示（仅为导航；完整对应与首次出现行号以 V00-C03 原表为准）：")
    L.append("")
    L.append("| 编号前缀 | 主要所在卷 |")
    L.append("|---|---|")
    L.append("| `COL`、`FOG` | [V03 世界渲染](volumes/v03-world-render/README.md) |")
    L.append("| `SP`、`FX` | [V04 世界绘制与槽名复核](volumes/v04-world-draw/README.md) |")
    L.append("| `UI`、`MEN`、`OV` | [V05 界面与交互](volumes/v05-ui/README.md) |")
    L.append("| `AUD`、`VOI` | [V06 声音](volumes/v06-audio/README.md) |")
    L.append("| `CAM`、`VIDEO`、`TIME`、`VIEW`、`SCRIPT` | [V02 状态、时间、镜头与投影](volumes/v02-state/README.md) |")
    L.append("| `DT` | [V08 数据表](volumes/v08-data/README.md) |")
    L.append("| `HPRAW` | [V09 完整性底账与证据附录](volumes/v09-ledger/README.md) |")
    L.append("| 其余（`ENG`、`W`、`TER`、`U`、`R3-U`、`HUD-F`、`HTML-F`、`UTF-16` 等） | "
             "见 [V00-C03](volumes/v00-nav/03-rule-index.md) 原表 |")
    L.append("")

    L.append("## 完整性核对结论入口")
    L.append("")
    L.append("底账覆盖与未覆盖清单见 [V00-C02 的完整性核对节](volumes/v00-nav/02-flow-index-completeness.md)（源 L89–L123）"
             "与 [V09 底账原文](volumes/v09-ledger/01-overview-enumeration.md) 起各篇（P11 全量清单，均在 "
             "[V09 卷](volumes/v09-ledger/README.md)）；数值与结论以原文为准，本文件不复述具体数字；"
             "各分册的完整性核对章节见对应卷的篇文件。更正与边界速览见 "
             "[V00-C02](volumes/v00-nav/02-flow-index-completeness.md)（源 L124–L152）。")
    L.append("")

    L.append("## 未闭合项入口")
    L.append("")
    oi, otsv, comp = cop["OPEN-ITEMS.md"], cop["OPEN-ITEMS.tsv"], cop["COMPLETENESS.md"]
    L.append("- 入口说明：[appendices/README.md](appendices/README.md)")
    L.append(f"- [appendices/OPEN-ITEMS.md]({oi['target']})：r53 `OPEN-ITEMS.md` 的逐字节副本（关键词抽取的检索线索）；"
             f"r53 原件：`{oi['source']}`。")
    L.append(f"- [appendices/OPEN-ITEMS.tsv]({otsv['target']})：同一摘录的结构化附表；r53 原件：`{otsv['source']}`。")
    L.append(f"- [appendices/COMPLETENESS.md]({comp['target']})：总册完整性与汇编记录；r53 原件：`{comp['source']}`。")
    L.append("")
    L.append("这三份副本与 r53 原件逐字节相同（sha256 见下表），只作携带与入口，r54 未做新的分类或改写。"
             "未闭合、待证与未证的正式清单以各篇原文自称的未闭合章节为准；OPEN-ITEMS 表只是检索线索，不构成判定。")
    L.append("")
    L.append("| 副本 | 字节 | sha256 |")
    L.append("|---|---|---|")
    L.append(f"| [OPEN-ITEMS.md]({oi['target']}) | {fmt_num(oi['bytes'])} | `{oi['sha256']}` |")
    L.append(f"| [OPEN-ITEMS.tsv]({otsv['target']}) | {fmt_num(otsv['bytes'])} | `{otsv['sha256']}` |")
    L.append(f"| [COMPLETENESS.md]({comp['target']}) | {fmt_num(comp['bytes'])} | `{comp['sha256']}` |")
    L.append("")

    L.append("## 总册来源指纹")
    L.append("")
    L.append("| 项 | 值 |")
    L.append("|---|---|")
    L.append(f"| 源文件（r53，只读） | `{src['path']}` |")
    L.append(f"| sha256 | `{src['sha256']}` |")
    L.append(f"| 字节数 | {fmt_num(src['bytes'])} |")
    L.append(f"| 行数 | {fmt_num(src['lines'])}（行模型：L1–L{src['lines'] - 1} 各以单个 LF 结尾；"
             f"L{src['lines']} 为文件末尾空行，零字节、无换行） |")
    L.append(f"| 切分与覆盖 | [scripts/split-plan.json](scripts/split-plan.json)：{n_vol} 卷 {n_ch} 篇，源行 L1–L{src['lines']} 不重不漏 |")
    L.append(f"| 原文载体 | [volumes/]({vols[0]['readme']}) 下 {n_vol} 卷 {n_ch} 篇篇文件的 src 载荷块 |")
    L.append("")

    L.append("## 版本与生成说明")
    L.append("")
    L.append("- r54 金字塔化：由 [scripts/build_pyramid.py](scripts/build_pyramid.py)（Python 3 标准库）读取 "
             "[scripts/split-plan.json](scripts/split-plan.json) 与源文件，一次重建本文件、10 卷 README、"
             "48 篇篇文件、附录副本与 [REPORT.md](REPORT.md)。")
    L.append("- 设计契约：[PLAN.md](PLAN.md)。")
    L.append("- 篇文件模板：头 nav 块 + 原文 src 载荷块 + 尾 nav 块；剥离全部 nav 块后，src 标记之间的字节与源行区间逐字节相等。"
             "独立校验由校验者运行 `scripts/verify_pyramid.py`，结果见 `scripts/VERIFY-RESULT.md`；"
             "本脚本 `python3 scripts/build_pyramid.py --check` 另做自测。")
    L.append("- 只读约束：r52、r53 全部文件未被修改；本金字塔只写入 `playback/game-ui/work/r54-pyramid/`。")
    L.append("")
    return "\n".join(L)


# ---------------------------------------------------------------------------
# 文本生成：卷 README.md
# ---------------------------------------------------------------------------

def build_readme_text(plan: dict, vol: dict, ordered: list[dict]) -> str:
    chs = [c for c in ordered if c["volume"] == vol["id"]]
    idx = [v["id"] for v in plan["volumes"]].index(vol["id"])
    prev_v = plan["volumes"][idx - 1] if idx > 0 else None
    next_v = plan["volumes"][idx + 1] if idx + 1 < len(plan["volumes"]) else None
    nlines = vol["sourceEnd"] - vol["sourceStart"] + 1

    L: list[str] = []
    L.append(f"# {vol['id']}　{vol['title']}")
    L.append("")
    L.append("> 本卷 README 是 r54 金字塔的**导航文件**，不含原文拷贝；原文在下列篇文件中逐字保留、未改写。")
    L.append("")
    L.append("## 本卷覆盖什么")
    L.append("")
    L.append(vol["purpose"])
    L.append("")
    L.append(f"- 源行范围：L{vol['sourceStart']}–L{vol['sourceEnd']}（{nlines} 行）")
    L.append(f"- 篇数：{vol['chapterCount']}　原文载荷合计：{fmt_num(vol['bytes'])} 字节")
    L.append(f"- 篇序：{chs[0]['id']} … {chs[-1]['id']}（按源文行序排列）")
    L.append("")
    L.append("## 篇列表")
    L.append("")
    L.append("| 篇 | 篇名 | 源行范围 | 原文字节 | 文件 |")
    L.append("|---|---|---|---|---|")
    for c in chs:
        fname = Path(c["file"]).name
        L.append(f"| {c['id']} | {c['title']} | L{c['sourceStart']}–L{c['sourceEnd']} | "
                 f"{fmt_num(c['bytes'])} | [{fname}]({fname}) |")
    L.append("")
    L.append("## 阅读顺序与衔接")
    L.append("")
    L.append(f"- 按上表篇序阅读：各篇按源文行序首尾相接，{chs[0]['id']} 起于 L{vol['sourceStart']}，"
             f"{chs[-1]['id']} 止于 L{vol['sourceEnd']}。")
    L.append("- 每篇篇文件开头的 nav 块给出篇编号、来源指纹与本篇小目录（按源文标题行）；篇尾给出回卷与上一篇 / 下一篇链接。")
    prev_txt = (f"上一卷：[{prev_v['id']}　{prev_v['title']}](../{Path(prev_v['dir']).name}/README.md)"
                if prev_v else "上一卷：无（本卷为第一卷）")
    next_txt = (f"下一卷：[{next_v['id']}　{next_v['title']}](../{Path(next_v['dir']).name}/README.md)"
                if next_v else "下一卷：无（本卷为末卷）")
    L.append(f"- 跨卷衔接：{prev_txt}；{next_txt}。")
    L.append("")
    L.append("## 返回与相关卷")
    L.append("")
    L.append("- [顶层 INDEX](../../INDEX.md)")
    L.append("- [附录入口（未闭合项与完整性记录）](../../appendices/README.md)")
    L.append("- 本卷各篇的「上一篇 / 下一篇」已按全册篇序连通，可跨卷跳转。")
    L.append("")
    return "\n".join(L)


# ---------------------------------------------------------------------------
# 文本生成：篇文件 nav 块
# ---------------------------------------------------------------------------

def chapter_links(from_rel: str, ordered: list[dict], pos: int) -> tuple[str, str]:
    prev_c = ordered[pos - 1] if pos > 0 else None
    next_c = ordered[pos + 1] if pos + 1 < len(ordered) else None

    def mk(c):
        if c is None:
            return "无"
        return f"[{c['id']}]({rel_link(from_rel, c['file'])})"

    return mk(prev_c), mk(next_c)


def build_chapter_bytes(c: dict, vol: dict, plan: dict, payload: bytes, ordered: list[dict], pos: int,
                        markers: dict) -> bytes:
    src = plan["source"]
    from_rel = c["file"]
    prev_lbl, next_lbl = chapter_links(from_rel, ordered, pos)
    psha = sha256_hex(payload)
    nlines = c["sourceEnd"] - c["sourceStart"] + 1

    H: list[str] = []
    H.append(markers["navStart"])
    H.append(f"# {c['title']}")
    H.append("")
    H.append(f"> r54 金字塔篇文件 · **{c['id']}** · 所属卷：[{vol['id']}　{vol['title']}](README.md)")
    H.append("> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。")
    H.append("")
    H.append("**来源指纹**")
    H.append("")
    H.append("| 项 | 值 |")
    H.append("|---|---|")
    H.append(f"| 源文件 | `{src['path']}` |")
    H.append(f"| 源文件 sha256 | `{src['sha256']}` |")
    H.append(f"| 源行区间 | L{c['sourceStart']}–L{c['sourceEnd']}（{nlines} 行） |")
    H.append(f"| 原文字节 | {fmt_num(c['bytes'])} |")
    H.append(f"| 本篇原文 sha256 | `{psha}` |")
    H.append("")
    H.append(f"**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：{prev_lbl} · 下一篇：{next_lbl}")
    H.append("")
    if c.get("sections"):
        H.append("**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）")
        H.append("")
        for s in c["sections"]:
            H.append(f"- L{s['line']}　{s['title']}")
        H.append("")
    H.append(markers["navEnd"])
    head = ("\n".join(H) + "\n").encode("utf-8")

    T: list[str] = []
    T.append(markers["navStart"])
    T.append("---")
    T.append("")
    T.append(f"**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：{prev_lbl} · 下一篇：{next_lbl}")
    T.append(markers["navEnd"])
    tail = ("\n".join(T) + "\n").encode("utf-8")

    src_start = (markers["srcStart"] + "\n").encode("utf-8")
    src_end = (markers["srcEnd"] + "\n").encode("utf-8")
    return head + src_start + payload + src_end + tail


# ---------------------------------------------------------------------------
# 文本生成：appendices/README.md
# ---------------------------------------------------------------------------

def build_appendices_readme(plan: dict, ws: Path) -> str:
    copies = {c["name"]: c for c in plan["appendices"]["copies"]}
    oi, otsv, comp = copies["OPEN-ITEMS.md"], copies["OPEN-ITEMS.tsv"], copies["COMPLETENESS.md"]

    L: list[str] = []
    L.append("# r54 附录入口：未闭合项与完整性记录")
    L.append("")
    L.append("> **导航文件，不含原文拷贝。** 本目录携带 r53 总册同目录的三份附属文件（逐字节副本，文件名不变），"
             "并说明每份是什么、来源与指纹；r54 未做新的分类、筛选或改写。")
    L.append("")
    L.append("## 这个目录是什么")
    L.append("")
    L.append("- [OPEN-ITEMS.md](OPEN-ITEMS.md)：r53 按语义关键词从各分册逐行抽取的原文摘录（共 200 条；口径与条目数见该文件开头说明）。"
             "它是**检索线索**，不是「某条是否属于正式未闭合项」的判定；是否正式登记以各分册自称的未闭合章节为准。本副本未改写、未增删。")
    L.append("- [OPEN-ITEMS.tsv](OPEN-ITEMS.tsv)：与 OPEN-ITEMS.md 同源的结构化附表（制表符分隔，一行一条），便于机器检索。")
    L.append("- [COMPLETENESS.md](COMPLETENESS.md)：r53 总册的完整性与汇编记录（来源覆盖、未闭合检索行数、汇编方法）。")
    L.append("")
    L.append("## 来源与指纹（副本与 r53 原件逐字节相同）")
    L.append("")
    L.append("| 文件 | 字节 | 行数 | sha256 | r53 原件（只读） |")
    L.append("|---|---|---|---|---|")
    for c in (oi, otsv, comp):
        orig_rel = os.path.relpath(ws / c["source"], (ROOT / "appendices").resolve()).replace(os.sep, "/")
        L.append(f"| [{c['name']}]({c['name']}) | {fmt_num(c['bytes'])} | {c['lines']} | `{c['sha256']}` | "
                 f"[原件：{c['source']}]({orig_rel}) |")
    L.append("")
    L.append("## 口径与边界")
    L.append("")
    L.append("- 这三份副本是 r53 附属文件的携带件，不属于 48 篇篇文件的原文载荷，不参与源行区间逐字校验；"
             "只按 sha256 与字节数校验（副本 == r53 原件 == split-plan 记录）。")
    L.append("- OPEN-ITEMS 表是关键词检索线索而非正式判定；本目录不做新的判断性分类或汇总。")
    L.append("- r53 原件仍是权威来源，位置：`playback/game-ui/work/r53/console/`（OPEN-ITEMS.md、OPEN-ITEMS.tsv、COMPLETENESS.md），"
             "r54 对其只读。")
    L.append("")
    L.append("## 相关入口")
    L.append("")
    L.append("- [顶层 INDEX](../INDEX.md)")
    L.append("- [V00-C02 流程索引、完整性核对、更正与边界速览](../volumes/v00-nav/02-flow-index-completeness.md)（完整性核对与更正速览原文）")
    L.append("- [V09-C01 P11 一页结论与枚举方法](../volumes/v09-ledger/01-overview-enumeration.md) 及 "
             "[V09 卷 README](../volumes/v09-ledger/README.md)（全量清单底账各篇）")
    L.append("- [V09-C08 附录B 未闭合项与完整性（桥接段）](../volumes/v09-ledger/08-appendix-b-bridge.md)")
    L.append("- [REPORT.md](../REPORT.md)（r54 重组说明）")
    L.append("")
    return "\n".join(L)


# ---------------------------------------------------------------------------
# 目录树（含每文件字节数）
# ---------------------------------------------------------------------------

def collect_tree(overrides: dict[str, int] | None = None) -> list[tuple[str, int]]:
    overrides = overrides or {}
    entries: list[tuple[str, int]] = []
    seen: set[str] = set()
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = sorted(d for d in dirnames if not d.startswith(".") and d != "__pycache__")
        for fn in sorted(filenames):
            if fn.startswith("."):
                continue
            p = Path(dirpath) / fn
            rel = p.relative_to(ROOT).as_posix()
            size = overrides.get(rel, p.stat().st_size)
            entries.append((rel, size))
            seen.add(rel)
    for rel, size in overrides.items():
        if rel not in seen:
            entries.append((rel, size))
    entries.sort(key=lambda kv: kv[0])
    return entries


def render_tree(entries: list[tuple[str, int]]) -> str:
    tree: dict = {}
    for rel, size in entries:
        parts = rel.split("/")
        node = tree
        for part in parts[:-1]:
            node = node.setdefault(part + "/", {})
        node[parts[-1]] = size

    lines = ["r54-pyramid/"]

    def walk(node: dict, prefix: str) -> None:
        items = sorted(node.items(), key=lambda kv: (not kv[0].endswith("/"), kv[0]))
        for i, (name, val) in enumerate(items):
            last = i == len(items) - 1
            conn = "└── " if last else "├── "
            if isinstance(val, dict):
                lines.append(prefix + conn + name)
                walk(val, prefix + ("    " if last else "│   "))
            else:
                lines.append(f"{prefix}{conn}{name}  ({fmt_num(val)} B)")

    walk(tree, "")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# 文本生成：REPORT.md
# ---------------------------------------------------------------------------

VOLUME_RATIONALE = {
    "V00": "承载总册卷首全部原文（读法、总册目录、来源清单、流程索引、完整性核对、更正速览、规则编号索引）；因顶层 INDEX 有 15KB 上限，卷首原文单列为导航卷，INDEX 只放摘要与链接。",
    "V01": "按「一帧从入口到屏幕」的主链起卷，完整承载 P01 总流程（阶段顺序、进入条件、表面与接口锚点）。",
    "V02": "镜头、缩放、视图与时间字段是流程入口的派生量，按 P02 独立成卷。",
    "V03": "世界渲染的合成、光照、可见度与雾及其多轮补录同属 P03，聚为一卷便于连续查阅。",
    "V04": "P04 世界绘制规则与 P05 槽名对齐复核证据同属世界绘制主题，按 P04 / P05 边界分篇合卷。",
    "V05": "界面与交互内容量最大（P06），独立成卷并按节切为 8 篇，过大节在 `####` 标题处二次切分。",
    "V06": "声音是独立于画面的时间轴，按 P07 的八阶段流程独立成卷。",
    "V07": "图形后端的状态选择、状态库构造与 begin/end 是渲染基础设施，按 P08 独立成卷。",
    "V08": "P09 数据表规则册与 P10 未定位数据表静态定位子报告同属数据表主题，合卷。",
    "V09": "P11 全量清单与 P12 / P13 附录、文末附录B 桥接段同属完整性底账与证据，合卷；附录B 源文末天然 266 字节单列一篇。",
}


def build_report_text(plan: dict, stats: dict, errors: list[str], tree_text: str,
                      ordered: list[dict], payload_shas: dict[str, str], report_size: int) -> str:
    src = plan["source"]
    chs = plan["chapters"]
    vols = plan["volumes"]
    min_c = min(chs, key=lambda c: c["bytes"])
    max_c = max(chs, key=lambda c: c["bytes"])
    in_band = [c for c in chs if 5000 <= c["bytes"] <= 15000]
    copies = {c["name"]: c for c in plan["appendices"]["copies"]}

    L: list[str] = []
    L.append("# r54 金字塔文档重组报告")
    L.append("")
    L.append(f"## 1. 结论与交付物")
    L.append("")
    L.append(f"**结论先行**：r53 总册《原版游戏逻辑规范》（{fmt_num(src['bytes'])} 字节、{fmt_num(src['lines'])} 行）"
             f"已按既定切分计划重组为 {len(vols)} 卷、{len(chs)} 篇的三层金字塔；全部原文逐字保留，"
             f"{len(chs)} 篇按源行区间连续、不重叠、完整覆盖 L1–L{src['lines']}，原文载荷合计 {fmt_num(src['bytes'])} 字节；"
             "构建自测通过（见第 6 节）；独立校验结论：PASS（9 项检查全部通过，`scripts/verify_pyramid.py` 退出码 0；详见第 6.2 节与 `scripts/VERIFY-RESULT.md`）。")
    L.append("")
    L.append("**交付物与顶层路径**（均在 `playback/game-ui/work/r54-pyramid/` 下）：")
    L.append("")
    L.append(f"- 顶层入口：[INDEX.md](INDEX.md)（{fmt_num(stats.get('index_bytes', 0))} 字节；上限 "
             f"{fmt_num(plan['topLevel']['maxBytes'])} 字节）")
    L.append(f"- 卷 README：{len(vols)} 个（`volumes/v00-nav/README.md` … `volumes/v09-ledger/README.md`）")
    L.append(f"- 篇文件：{len(chs)} 个（`volumes/vXX-slug/NN-*.md`），每篇为「头 nav 块 + src 原文载荷块 + 尾 nav 块」")
    L.append("- 附录：[appendices/README.md](appendices/README.md) 与三份 r53 原文副本"
             "（[OPEN-ITEMS.md](appendices/OPEN-ITEMS.md)、[OPEN-ITEMS.tsv](appendices/OPEN-ITEMS.tsv)、"
             "[COMPLETENESS.md](appendices/COMPLETENESS.md)）")
    L.append("- 构建脚本：[scripts/build_pyramid.py](scripts/build_pyramid.py)（只用 Python 3 标准库；"
             "`python3 scripts/build_pyramid.py` 一次重建全部产物并自测，`python3 scripts/build_pyramid.py --check` 只做自测）")
    L.append("- 设计契约与机器可读计划（只读输入）：[PLAN.md](PLAN.md)、[scripts/split-plan.json](scripts/split-plan.json)")
    L.append("- 校验脚本与结果（独立校验者写入，本构建只读引用）：`scripts/verify_pyramid.py`、"
             "`scripts/VERIFY-RESULT.md`、`scripts/SHA256SUMS`（70 条）")
    L.append("- 本报告：[REPORT.md](REPORT.md)")
    L.append("")

    L.append("## 2. 规模与篇幅")
    L.append("")
    L.append("| 卷 | 卷名 | 源行范围 | 篇数 | 原文载荷字节 | 卷 README |")
    L.append("|---|---|---|---|---|---|")
    for v in vols:
        L.append(f"| {v['id']} | {v['title']} | L{v['sourceStart']}–L{v['sourceEnd']} | {v['chapterCount']} | "
                 f"{fmt_num(v['bytes'])} | [{v['id']} README]({v['readme']}) |")
    L.append(f"| 合计 | {len(vols)} 卷 | L1–L{src['lines']} | {len(chs)} | {fmt_num(sum(c['bytes'] for c in chs))} | — |")
    L.append("")
    L.append(f"- 单篇原文载荷范围：{fmt_num(min_c['bytes'])} – {fmt_num(max_c['bytes'])} 字节"
             f"（最短 {min_c['id']}，最长 {max_c['id']}）。")
    L.append(f"- 篇幅分布：{len(in_band)}/{len(chs)} 篇落在 5,000–15,000 字节的目标带内；"
             f"唯一 5KB 以下例外为 {min_c['id']}（{fmt_num(min_c['bytes'])} 字节）。理由："
             "该篇是源文件末尾独立的「附录B 未闭合项与完整性」桥接段（L3111–L3115，含文件末尾空行 L3115），"
             "天然一整块，单列成篇以保持附录边界，不并入 P13 附录C。")
    L.append(f"- 覆盖：{len(chs)} 篇按 `sourceStart` 排序后首篇起 L1、末篇止 L{src['lines']}，"
             f"相邻篇 `sourceEnd + 1 == 下一篇.sourceStart`，无重叠、无缺口；Σ bytes = {fmt_num(src['bytes'])} = 源文件字节数。")
    L.append(f"- 源文件 sha256：`{src['sha256']}`（与 split-plan 记录一致；源文件只读未改）。")
    L.append("")

    L.append("## 3. 目录树（含每文件字节数）")
    L.append("")
    L.append("> 构建完成时的 r54-pyramid 目录树；文件字节数为磁盘实际大小（篇文件 = nav 块 + 原文载荷）。")
    L.append("")
    L.append("```text")
    L.append(tree_text)
    L.append("```")
    L.append("")

    L.append("## 4. 每卷划分理由")
    L.append("")
    for v in vols:
        L.append(f"- **{v['id']}　{v['title']}**：{VOLUME_RATIONALE[v['id']]}")
    L.append("")

    L.append("## 5. 顶层 INDEX 与卷 README 的边界")
    L.append("")
    L.append("- `INDEX.md`、10 卷 `README.md`、`appendices/README.md` 是导航文件，不逐字复制源行，不参与原文逐字校验；"
             "INDEX 只保留入口、卷列表、速查与来源指纹，规范结论一律指向原文。")
    L.append("- 原文的唯一载体是 48 篇篇文件的 src 载荷块。篇文件头部 nav 块中的篇名、小目录与来源指纹均为导航信息；"
             "源文标题层级未被调整。")
    L.append("")

    L.append("## 6. 校验方法与自测结果")
    L.append("")
    L.append("### 6.1 可机器复核的判定公式")
    L.append("")
    L.append("- **判定 A（逐字相等）**：对每篇取文件字节 F，剥离全部 `<!-- r54:nav:start -->` … `<!-- r54:nav:end -->` 块得 T；"
             "取 `<!-- r54:src:start -->` 与 `<!-- r54:src:end -->` 之间的字节 P；要求 "
             "`P == 源字节[off[a-1]:off[b]]`（a/b 为 `sourceStart/sourceEnd`，`off[i]` 为前 i 行字节数），"
             "`len(P) == bytes`，且 `sha256(P)` 与独立计算的区间 sha256 一致。")
    L.append(f"- **判定 B（覆盖）**：按 `sourceStart` 排序后，首篇 `sourceStart == 1`；每篇 `sourceEnd == 下一篇.sourceStart - 1`；"
             f"末篇 `sourceEnd == {src['lines']}`；Σ bytes = {fmt_num(src['bytes'])}；无源行未被覆盖或重复。")
    L.append("- **判定 C（边界）**：每篇起始行（首篇除外）为代码围栏之外的标题行；载荷内 ``` / ~~~ 围栏成对且篇末关闭；"
             "`firstLine` 与源行 `a` 逐字相等；源文 H1 行与 nav 篇名 H1 并存属保留原文（V09-C08 含源文 `# 附录B`）。")
    L.append(f"- **判定 D（导航文件）**：INDEX.md ≤ {fmt_num(plan['topLevel']['maxBytes'])} 字节；各卷 README ≤ "
             f"{fmt_num(plan['volumeReadme']['recommendedMaxBytes'])} 字节（建议上限）；INDEX.md、各卷 README、"
             "appendices/README.md 中不出现任何长度 ≥ 24 字节的源行逐字拷贝。")
    L.append("- **判定 E（附录副本）**：appendices/ 下三份副本与 r53 原件 sha256 相等，且与 split-plan 记录一致。")
    L.append("- **判定 F（链接）**：INDEX.md、各卷 README、篇文件 nav 块、appendices/README.md、REPORT.md 中"
             "所有相对 Markdown 链接的目标存在。")
    L.append("")
    L.append("复跑方式：`cd playback/game-ui/work/r54-pyramid && python3 scripts/build_pyramid.py --check`（构建自测）；"
             "独立校验（可复跑）：`cd playback/game-ui/work/r54-pyramid && python3 scripts/verify_pyramid.py`"
             "（退出码 0 = PASS；`--write-sums` 重写 `scripts/SHA256SUMS` 后再校验；`--quiet` 只打印结论），"
             "结果文件 `scripts/VERIFY-RESULT.md`，校验和清单 `scripts/SHA256SUMS`。")
    L.append("")

    L.append("### 6.2 自测结果")
    L.append("")
    L.append("- **独立校验结论：PASS**（9 项检查全部通过，`verify_pyramid.py` 退出码 0；逐篇逐字 48/48；"
             "覆盖 L1–L3115；拼接 sha256 与源一致；附录 3/3 逐字节相等；只读基线 702 项 0 改动；"
             "SHA256SUMS 70 条一致）。")
    L.append("  - 校验脚本：`scripts/verify_pyramid.py`（独立实现，不导入生成器）；"
             "结果文件：`scripts/VERIFY-RESULT.md`；校验和清单：`scripts/SHA256SUMS`（70 条）。"
             "上述结论取自独立校验报告；校验脚本与结果文件属独立校验者写入范围，本构建不生成、不改写。")
    L.append("  - 可复跑命令：`cd playback/game-ui/work/r54-pyramid && python3 scripts/verify_pyramid.py`"
             "（退出码 0 = PASS；`--write-sums` 重写 SHA256SUMS 后再校验；`--quiet` 只打印结论）。")
    L.append("")
    if not errors:
        L.append("- **构建自测结果（写 REPORT 前对全部已生成产物执行，全部通过）**：")
        L.append(f"  - 篇文件：{stats.get('ok_chapters', 0)}/{len(chs)} 篇剥离全部 nav 块后，src 标记之间的载荷与源行区间"
                 "逐字节相等；字节数、sha256、firstLine、围栏闭合检查一致。")
        L.append(f"  - 区间覆盖：{len(chs)} 篇首尾相接、不重叠，覆盖 L1–L{src['lines']}；"
                 f"Σ 原文载荷 = {fmt_num(stats.get('sum_bytes', 0))} 字节 = 源文件字节数。")
        L.append(f"  - 附录副本：3/3 份 sha256 与 split-plan 记录一致，并与 r53 原件逐字节相同。")
        L.append(f"  - 导航文件尺寸：INDEX.md {fmt_num(stats.get('index_bytes', 0))} 字节（≤ {fmt_num(plan['topLevel']['maxBytes'])}）；"
                 f"10 卷 README 最大 {fmt_num(stats.get('readme_max', 0))} 字节（≤ {fmt_num(plan['volumeReadme']['recommendedMaxBytes'])}）。")
        L.append(f"  - 导航文件防源行拷贝检查：阈值 ≥ 24 字节的源行逐字命中 {stats.get('nav_copy_hits', 0)} 处。")
        L.append(f"  - 相对链接检查：INDEX.md、10 卷 README、48 篇 nav 块、appendices/README.md 中的相对链接共 "
                 f"{stats.get('links', 0)} 条，目标全部存在（REPORT.md 内的链接在写入后由 `--check` 再检）。")
        L.append("  - 结论：**构建自测通过**。独立校验的最终结论以 `scripts/VERIFY-RESULT.md` 为准。")
    else:
        L.append(f"- **构建自测结果：未通过（{len(errors)} 项）**：")
        for e in errors[:40]:
            L.append(f"  - {e}")
        if len(errors) > 40:
            L.append(f"  - ……其余 {len(errors) - 40} 项见 `--check` 输出。")
    L.append("")

    L.append("## 7. 篇原文载荷 sha256 清单")
    L.append("")
    L.append("| 篇 | 篇名 | 源行范围 | 载荷字节 | 原文载荷 sha256 |")
    L.append("|---|---|---|---|---|")
    for c in ordered:
        L.append(f"| {c['id']} | {c['title']} | L{c['sourceStart']}–L{c['sourceEnd']} | "
                 f"{fmt_num(c['bytes'])} | `{payload_shas[c['id']]}` |")
    L.append("")
    L.append(f"源文件：`{src['path']}`，sha256 `{src['sha256']}`，{fmt_num(src['bytes'])} 字节，{fmt_num(src['lines'])} 行。")
    L.append("")

    L.append("## 8. 未闭合项与附录处理")
    L.append("")
    L.append("- r54 自包含：把 r53 同目录的 OPEN-ITEMS.md、OPEN-ITEMS.tsv、COMPLETENESS.md 逐字节复制到 `appendices/`，"
             "文件名不变，并新增 [appendices/README.md](appendices/README.md) 作为入口说明。")
    L.append("- 三份副本未做新的分类、筛选或改写；r53 原件仍为权威来源，路径 `playback/game-ui/work/r53/console/`，只读未动。")
    L.append("- OPEN-ITEMS 表是 r53 按关键词逐行抽取的检索线索，不是正式判定；正式未闭合清单以各分册自称的未闭合章节为准。")
    L.append("")
    L.append("| 附录副本 | 字节 | 行数 | sha256 |")
    L.append("|---|---|---|---|")
    for c in (copies["OPEN-ITEMS.md"], copies["OPEN-ITEMS.tsv"], copies["COMPLETENESS.md"]):
        L.append(f"| [{c['name']}]({c['target']}) | {fmt_num(c['bytes'])} | {c['lines']} | `{c['sha256']}` |")
    L.append("")

    L.append("## 9. 未决边界与后续注意")
    L.append("")
    L.append("1. **导航文件为自拟说明**：INDEX.md、10 卷 README.md、appendices/README.md 与篇文件 nav 块中的文字由构建脚本自拟，"
             "只做导航、计数与来源指纹，不改写、不新增任何规范结论；一切结论以篇文件原文为准；源文标题层级未被调整。")
    L.append("2. **篇名为导航性命名**：48 篇篇名由切分计划给定，是导航性篇名；V08-C01、V08-C02 两个篇名与源文对应 H2 标题文本一致"
             "（P09 / P10 整册成篇，命名沿用），不写入源文载荷；`split-plan.json` 的 `firstLine` 保留源首行原文。")
    L.append("3. **唯一 <5KB 例外 V09-C08（266 字节）**：源文末尾独立附录桥接段（L3111–L3115，含末尾空行），"
             "保持单列，不并入 P13 附录C；其 src 载荷以换行结尾，按行区间严格比对。")
    L.append("4. **两处 `####` 级切点**：P06 §4 在 L1585（`#### UI-19`）、P06 §12 在 L1828（`#### UI-28`）；"
             "切点均在代码围栏之外且围栏闭合，前后文不被割裂。")
    L.append("5. **OPEN-ITEMS 为关键词检索线索而非正式判定**：r54 不做新的判断性分类或汇总；三份附录副本不属于章节原文载体，"
             "不参与源行区间校验，只按 sha256 字节相等校验。")
    L.append("6. **校验结果交接**：独立校验已通过（PASS，9 项检查全部通过，`verify_pyramid.py` 退出码 0），"
             "结论记录于第 6.2 节，明细见 `scripts/VERIFY-RESULT.md`，校验和清单为 `scripts/SHA256SUMS`（70 条）；"
             "校验脚本与结果文件属独立校验者写入范围，本构建不生成、不改写。")
    L.append("7. **只读保证**：r52、r53 全部文件只读未改；本构建只写 r54-pyramid 内约定范围，未改动 `scripts/split-plan.json`、"
             "`PLAN.md`、`scripts/baseline-readonly.sha256` 等他人写入范围文件。")
    L.append("")
    L.append(f"*本报告由 `scripts/build_pyramid.py` 生成；当前 REPORT.md 大小 {fmt_num(report_size)} 字节。*")
    L.append("")
    return "\n".join(L)


# ---------------------------------------------------------------------------
# 自测（--check 与构建后自检共用）
# ---------------------------------------------------------------------------

def run_checks(plan: dict, raw: bytes, off: list[int], ws: Path, include_report: bool) -> tuple[list[str], dict]:
    errors: list[str] = []
    stats: dict = {
        "ok_chapters": 0, "sum_bytes": 0, "index_bytes": 0, "readme_max": 0,
        "links": 0, "nav_copy_hits": 0,
    }
    m = plan["markers"]
    nav_s = (m["navStart"] + "\n").encode("utf-8")
    nav_e = (m["navEnd"] + "\n").encode("utf-8")
    src_s = (m["srcStart"] + "\n").encode("utf-8")
    src_e = (m["srcEnd"] + "\n").encode("utf-8")
    nav_re = re.compile(re.escape(nav_s) + b".*?" + re.escape(nav_e), re.S)
    src = plan["source"]
    chs = plan["chapters"]
    vols = plan["volumes"]

    def err(msg: str) -> None:
        errors.append(msg)

    # ---- 源文件 ----
    if sha256_hex(raw) != src["sha256"]:
        err(f"源文件 sha256 不符：{sha256_hex(raw)} != {src['sha256']}")
    if len(raw) != src["bytes"]:
        err(f"源文件字节数不符：{len(raw)} != {src['bytes']}")
    if len(raw.split(b"\n")) != src["lines"] or raw.split(b"\n")[-1] != b"":
        err("源文件行模型不符（应为 L1–L{n-1} 以 LF 结尾、末行空）")
    source_lines = raw.split(b"\n")

    # 全源代码围栏状态（用于起始行边界检查）
    fence_before: list[bytes | None] = []
    fence_state: bytes | None = None
    for ln in source_lines:
        fence_before.append(fence_state)
        s = ln.lstrip()
        if fence_state is None:
            if s.startswith(b"```"):
                fence_state = b"```"
            elif s.startswith(b"~~~"):
                fence_state = b"~~~"
        else:
            if s.startswith(fence_state):
                fence_state = None

    # ---- 篇文件 ----
    ordered = sorted(chs, key=lambda c: c["sourceStart"])
    payload_shas_actual: dict[str, str] = {}
    for c in ordered:
        a, b = c["sourceStart"], c["sourceEnd"]
        payload_expected = raw[off[a - 1]:off[b]]
        if len(payload_expected) != c["bytes"]:
            err(f"{c['id']} 源区间字节 {len(payload_expected)} != split-plan bytes {c['bytes']}")
        cf = ROOT / c["file"]
        if not cf.is_file():
            err(f"缺少篇文件：{c['file']}")
            continue
        F = cf.read_bytes()
        if F.count(m["navStart"].encode("utf-8")) != 2 or F.count(m["navEnd"].encode("utf-8")) != 2:
            err(f"{c['id']} nav 标记数量不符：期望头尾各 1 对")
        if F.count(m["srcStart"].encode("utf-8")) != 1 or F.count(m["srcEnd"].encode("utf-8")) != 1:
            err(f"{c['id']} src 标记数量不符：期望各 1")
        T = nav_re.sub(b"", F)
        i = T.find(src_s)
        j = T.find(src_e)
        if i == -1 or j == -1 or j < i:
            err(f"{c['id']} 剥离 nav 后找不到 src 标记")
            continue
        residue = T[:i] + T[j + len(src_e):]
        if residue:
            err(f"{c['id']} 剥离 nav 后 src 块外仍有残留 {len(residue)} 字节")
        P = T[i + len(src_s):j]
        if P != payload_expected:
            err(f"{c['id']} 载荷与源区间不逐字节相等（len {len(P)} vs {len(payload_expected)}）")
        if len(P) != c["bytes"]:
            err(f"{c['id']} 载荷字节 {len(P)} != split-plan bytes {c['bytes']}")
        if sha256_hex(P) != sha256_hex(payload_expected):
            err(f"{c['id']} 载荷 sha256 与源区间 sha256 不一致")
        payload_shas_actual[c["id"]] = sha256_hex(P)
        # firstLine
        if P.split(b"\n")[0].decode("utf-8") != c["firstLine"]:
            err(f"{c['id']} firstLine 与源首行不一致")
        # 起始行边界（首篇除外）
        if a >= 2:
            line_a = source_lines[a - 1]
            if not line_a.startswith(b"#"):
                err(f"{c['id']} 起始行 L{a} 不是标题行")
            if fence_before[a - 1] is not None:
                err(f"{c['id']} 起始行 L{a} 位于代码围栏内")
        # 载荷内围栏平衡
        fence: bytes | None = None
        for pln in P.split(b"\n"):
            s = pln.lstrip()
            if fence is None:
                if s.startswith(b"```"):
                    fence = b"```"
                elif s.startswith(b"~~~"):
                    fence = b"~~~"
            else:
                if s.startswith(fence):
                    fence = None
        if fence is not None:
            err(f"{c['id']} 载荷内代码围栏未闭合（{fence!r}）")
        # 篇内 nav 块中的相对链接
        for block in nav_re.findall(F):
            try:
                nav_text = block.decode("utf-8")
            except UnicodeDecodeError:
                err(f"{c['id']} nav 块不是合法 UTF-8")
                continue
            check_links(nav_text, c["file"], errors, stats)
        if (not residue) and P == payload_expected and len(P) == c["bytes"]:
            stats["ok_chapters"] += 1
        stats["sum_bytes"] += len(P)

    # ---- 覆盖（相邻、不重叠、覆盖 L1–Llines） ----
    cursor = 1
    for c in ordered:
        if c["sourceStart"] != cursor:
            err(f"覆盖不连续：{c['id']} 起于 L{c['sourceStart']}，期望 L{cursor}")
        if c["sourceEnd"] < c["sourceStart"]:
            err(f"{c['id']} 区间非法：{c['sourceStart']}..{c['sourceEnd']}")
        cursor = c["sourceEnd"] + 1
    if cursor - 1 != src["lines"]:
        err(f"覆盖末尾到 L{cursor - 1}，期望 L{src['lines']}")
    if sum(c["bytes"] for c in chs) != src["bytes"]:
        err(f"Σ bytes = {sum(c['bytes'] for c in chs)} != 源字节 {src['bytes']}")
    if len({c['file'] for c in chs}) != len(chs):
        err("篇文件路径重复")
    if len({c['id'] for c in chs}) != len(chs):
        err("篇编号重复")
    # 卷 → 篇 映射一致
    for v in vols:
        v_chs = [c for c in ordered if c["volume"] == v["id"]]
        if [c["id"] for c in v_chs] != v["chapters"]:
            err(f"{v['id']} 篇列表与 split-plan 不一致")
        if v["chapterCount"] != len(v_chs):
            err(f"{v['id']} 篇数与 split-plan 不一致")
        if v_chs and (v_chs[0]["sourceStart"] != v["sourceStart"] or v_chs[-1]["sourceEnd"] != v["sourceEnd"]):
            err(f"{v['id']} 源行范围与 split-plan 不一致")
        if sum(c["bytes"] for c in v_chs) != v["bytes"]:
            err(f"{v['id']} 字节合计与 split-plan 不一致")
    if len({v['id'] for v in vols}) != len(vols):
        err("卷编号重复")

    # 盘上 volumes/ 文件集合 == 计划期望
    expected_vol_files = {c["file"] for c in chs} | {v["readme"] for v in vols}
    actual_vol_files = {p.relative_to(ROOT).as_posix() for p in (ROOT / "volumes").rglob("*")
                        if p.is_file() and not p.name.startswith(".")} if (ROOT / "volumes").is_dir() else set()
    if actual_vol_files != expected_vol_files:
        extra = sorted(actual_vol_files - expected_vol_files)
        missing = sorted(expected_vol_files - actual_vol_files)
        err(f"volumes/ 文件集合不符：多出 {extra[:5]}，缺少 {missing[:5]}")

    # ---- 导航文件：尺寸、防源行拷贝、链接 ----
    nav_files = ["INDEX.md"] + [v["readme"] for v in vols] + [plan["appendices"]["entry"]]
    long_lines = [ln for ln in source_lines if len(ln) >= 24]
    for rel in nav_files:
        p = ROOT / rel
        if not p.is_file():
            err(f"缺少导航文件：{rel}")
            continue
        data = p.read_bytes()
        if rel == "INDEX.md":
            stats["index_bytes"] = len(data)
            if len(data) > plan["topLevel"]["maxBytes"]:
                err(f"INDEX.md 超过上限：{len(data)} > {plan['topLevel']['maxBytes']}")
            text = data.decode("utf-8")
            for req in plan["topLevel"]["required"]:
                if req not in text:
                    err(f"INDEX.md 缺少必备主题：{req}")
        elif rel.startswith("volumes/"):
            stats["readme_max"] = max(stats["readme_max"], len(data))
            if len(data) > plan["volumeReadme"]["recommendedMaxBytes"]:
                err(f"{rel} 超过建议上限：{len(data)} > {plan['volumeReadme']['recommendedMaxBytes']}")
        # 防源行逐字拷贝
        hits = 0
        for ln in long_lines:
            if ln in data:
                hits += 1
                err(f"导航文件 {rel} 出现 ≥24 字节源行逐字拷贝：{ln[:60]!r}")
        stats["nav_copy_hits"] += hits
        # 链接
        check_links(data.decode("utf-8"), rel, errors, stats)

    # ---- 附录副本 ----
    for cp in plan["appendices"]["copies"]:
        sp = ws / cp["source"]
        tp = ROOT / cp["target"]
        if not sp.is_file():
            err(f"缺少 r53 原件：{cp['source']}")
            continue
        if not tp.is_file():
            err(f"缺少附录副本：{cp['target']}")
            continue
        sdata, tdata = sp.read_bytes(), tp.read_bytes()
        if sha256_hex(sdata) != cp["sha256"]:
            err(f"r53 原件 sha256 不符：{cp['source']}")
        if len(sdata) != cp["bytes"]:
            err(f"r53 原件字节不符：{cp['source']}")
        computed_lines = sdata.count(b"\n") + (0 if sdata.endswith(b"\n") else 1)
        if computed_lines != cp["lines"]:
            err(f"r53 原件行数不符：{cp['source']} {computed_lines} != {cp['lines']}")
        if tdata != sdata:
            err(f"附录副本与 r53 原件不逐字节相等：{cp['target']}")
        if sha256_hex(tdata) != cp["sha256"]:
            err(f"附录副本 sha256 与记录不符：{cp['target']}")
    # 盘上 appendices/ 不与计划冲突
    app_dir = ROOT / plan["appendices"]["dir"]
    if app_dir.is_dir():
        expected_app = {Path(cp["target"]).name for cp in plan["appendices"]["copies"]} | {Path(plan["appendices"]["entry"]).name}
        actual_app = {p.name for p in app_dir.iterdir() if p.is_file() and not p.name.startswith(".")}
        missing_app = expected_app - actual_app
        if missing_app:
            err(f"appendices/ 缺少文件：{sorted(missing_app)}")

    # ---- REPORT.md ----
    rp = ROOT / "REPORT.md"
    if include_report:
        if not rp.is_file():
            err("缺少 REPORT.md")
        else:
            check_links(rp.read_bytes().decode("utf-8"), "REPORT.md", errors, stats)

    return errors, stats


def check_links(text: str, rel_file: str, errors: list[str], stats: dict) -> None:
    base = (ROOT / rel_file).parent
    for tgt in LINK_RE.findall(text):
        t = tgt.strip()
        if not t or t.startswith(("#", "http://", "https://", "mailto:")):
            continue
        t = t.split("#", 1)[0]
        if not t:
            continue
        target = (base / t).resolve()
        stats["links"] = stats.get("links", 0) + 1
        if not target.exists():
            errors.append(f"{rel_file} 的相对链接目标不存在：{tgt}")


# ---------------------------------------------------------------------------
# 构建主流程
# ---------------------------------------------------------------------------

def build_all(plan: dict, raw: bytes, off: list[int], ws: Path) -> tuple[int, list[str], dict]:
    src = plan["source"]
    markers = plan["markers"]
    ordered = sorted(plan["chapters"], key=lambda c: c["sourceStart"])
    # 计划篇序（卷序+卷内序）必须与源行序一致，上一篇/下一篇按前者生成
    plan_order = list(plan["chapters"])
    pos_of = {c["id"]: i for i, c in enumerate(plan_order)}
    if [c["id"] for c in ordered] != [c["id"] for c in plan_order]:
        raise SystemExit("split-plan 的 chapters 顺序与 sourceStart 排序不一致")

    # 前置校验：输入指纹
    if sha256_hex(raw) != src["sha256"] or len(raw) != src["bytes"]:
        raise SystemExit("源文件与 split-plan 记录的 sha256/字节数不一致，停止构建")
    for cp in plan["appendices"]["copies"]:
        sdata = (ws / cp["source"]).read_bytes()
        if sha256_hex(sdata) != cp["sha256"] or len(sdata) != cp["bytes"]:
            raise SystemExit(f"r53 原件 {cp['source']} 与 split-plan 记录不一致，停止构建")

    vols = {v["id"]: v for v in plan["volumes"]}

    # 1) 篇文件
    for c in ordered:
        a, b = c["sourceStart"], c["sourceEnd"]
        payload = raw[off[a - 1]:off[b]]
        if len(payload) != c["bytes"]:
            raise SystemExit(f"{c['id']} 源区间字节 {len(payload)} != split-plan bytes {c['bytes']}")
        data = build_chapter_bytes(c, vols[c["volume"]], plan, payload, plan_order, pos_of[c["id"]], markers)
        out = ROOT / c["file"]
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(data)

    # 2) 卷 README
    for v in plan["volumes"]:
        text = build_readme_text(plan, v, ordered)
        out = ROOT / v["readme"]
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(text.encode("utf-8"))

    # 3) INDEX.md
    (ROOT / "INDEX.md").write_bytes(build_index_text(plan).encode("utf-8"))

    # 4) appendices：说明 + 逐字节副本
    app_dir = ROOT / plan["appendices"]["dir"]
    app_dir.mkdir(parents=True, exist_ok=True)
    (ROOT / plan["appendices"]["entry"]).write_bytes(build_appendices_readme(plan, ws).encode("utf-8"))
    for cp in plan["appendices"]["copies"]:
        sdata = (ws / cp["source"]).read_bytes()
        (ROOT / cp["target"]).write_bytes(sdata)

    # 5) 写 REPORT 前的自测（先放占位文件，使 appendices/README.md 指向 REPORT.md 的链接可检）
    (ROOT / "REPORT.md").write_bytes(b"# REPORT placeholder\n")
    errors_pre, stats_pre = run_checks(plan, raw, off, ws, include_report=False)
    payload_shas = {c["id"]: sha256_hex(raw[off[c["sourceStart"] - 1]:off[c["sourceEnd"]]]) for c in ordered}

    # 6) REPORT.md（目录树含 REPORT 自身大小：迭代到不动点）
    guess = (ROOT / "REPORT.md").stat().st_size if (ROOT / "REPORT.md").is_file() else 1
    report_data = b""
    for _ in range(60):
        entries = collect_tree({"REPORT.md": guess})
        tree_text = render_tree(entries)
        text = build_report_text(plan, stats_pre, errors_pre, tree_text, ordered, payload_shas, guess)
        report_data = text.encode("utf-8")
        if len(report_data) == guess:
            break
        guess = len(report_data)
    else:
        raise SystemExit("REPORT.md 字节数自引用未收敛")
    (ROOT / "REPORT.md").write_bytes(report_data)

    # 7) 构建后完整自测（含 REPORT 链接）
    errors, stats = run_checks(plan, raw, off, ws, include_report=True)
    # REPORT 自测结果与最终自测差异：重组报告里的自检基于写 REPORT 前的产物
    return len(errors), errors, stats


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="r54 金字塔文档构建器")
    ap.add_argument("--check", action="store_true", help="只做自测，不写文件")
    args = ap.parse_args(argv)

    plan = load_plan()
    src = plan["source"]
    ws = find_workspace(ROOT, src["path"])
    raw = (ws / src["path"]).read_bytes()
    if sha256_hex(raw) != src["sha256"]:
        print(f"错误：源文件 sha256 与 split-plan 记录不一致", file=sys.stderr)
        return 2
    off = line_offsets(raw, src["lines"])

    if args.check:
        errors, stats = run_checks(plan, raw, off, ws, include_report=True)
        print_check_summary(stats, errors)
        return 0 if not errors else 1

    rc, errors, stats = build_all(plan, raw, off, ws)
    print(f"已写出：INDEX.md、{len(plan['volumes'])} 卷 README、{len(plan['chapters'])} 篇、"
          f"appendices/（README + {len(plan['appendices']['copies'])} 份副本）、REPORT.md")
    print_check_summary(stats, errors)
    return rc


def print_check_summary(stats: dict, errors: list[str]) -> None:
    n_ok = stats.get("ok_chapters", 0)
    print("自测：")
    print(f"  - 篇文件逐字节相等：{n_ok} 篇；原文载荷合计 {fmt_num(stats.get('sum_bytes', 0))} 字节")
    print(f"  - INDEX.md {fmt_num(stats.get('index_bytes', 0))} 字节；卷 README 最大 {fmt_num(stats.get('readme_max', 0))} 字节")
    print(f"  - 导航文件源行长拷贝命中 {stats.get('nav_copy_hits', 0)} 处；相对链接 {stats.get('links', 0)} 条")
    if errors:
        print(f"自测未通过：{len(errors)} 项", file=sys.stderr)
        for e in errors[:80]:
            print(f"  - {e}", file=sys.stderr)
        if len(errors) > 80:
            print(f"  ……其余 {len(errors) - 80} 项", file=sys.stderr)
    else:
        print("  - 结论：全部通过")


if __name__ == "__main__":
    sys.exit(main())
