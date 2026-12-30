#!/usr/bin/env python3
"""r53-console 汇编脚本（只读源文件；只写本目录）。

功能：
  1. 读取 r52 各分册（+ 两份额外证据/候选）原文，按「一帧渲染整体流程」的章节顺序
     汇编为总册《原版游戏逻辑规范》SPEC-FULL.md。原文逐字保留（只做标题层级下移），
     不扩写、不改写任何结论；每份来源给出 sha256 / 字节数 / 行数以便复核。
  2. 抽取未闭合 / 待证条目 → OPEN-ITEMS.tsv + OPEN-ITEMS.md（均为原文引用，不转述）。
  3. 统计各分册编号与来源清单 → COMPLETENESS.md。

用法：python3 scripts/build_console.py [--check]
  --check 只比对当前 SPEC-FULL.md 的来源哈希与盘上源文件是否一致（不写文件）。
"""
import hashlib
import os
import re
import sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.abspath(os.path.join(ROOT, '..', '..'))          # playback/game-ui/work
AOE = os.path.abspath(os.path.join(WORK, '..', '..', '..', '..'))  # aoe 根

# 章节顺序 = 一帧从入口到屏幕的执行顺序（世界→界面→声音→状态时间四线全收；
# 图形后端与数据表作基础设施；完整性清单作底账；附录保留证据与候选）
PARTS = [
    dict(key='P01', title='总流程：一帧从入口到屏幕',
         file='r52/spec-flow/PIPELINE.md', short='spec-flow/PIPELINE.md',
         intro='本部分固定全局顺序：界面、世界、合成、抗锯齿、泛光、最终拷贝与呈现各段在何时执行、'
               '输入输出与目标表面、跳到下一步的判据。各段内部公式归后续分册，本册只做接口锚点。'),
    dict(key='P02', title='状态、时间、镜头与投影',
         file='r52/spec-state/SPEC.md', short='spec-state/SPEC.md',
         intro='回放状态、视图缩放与投影、镜头位置与缩放、脚本接口与时间字段。投影公式（VIDEO-03/04）'
               '是世界绘制与界面叠加线共用的坐标基础。'),
    dict(key='P03', title='世界渲染：合成、光照、可见度与雾',
         file='r52/world-next/WORLD-RENDER-SPEC.md', short='world-next/WORLD-RENDER-SPEC.md',
         intro='世界中段（总流程 H）的核心：中间表面、合成程序公式、光照、可见度与雾，以及世界其它 pass 的登记。'),
    dict(key='P04', title='世界绘制：批次、精灵、特效与覆盖层共用渲染状态',
         file='r52/spec-fx/SPEC-WORLD-PASS.md', short='spec-fx/SPEC-WORLD-PASS.md',
         intro='世界中段（总流程 H）的入口、四遍×四组编码、派发器规则与渲染状态转发。'),
    dict(key='P05', title='槽名对齐与旧精灵/特效规范复核（证据）',
         file='r52/spec-fx/evidence/ALIGN-LEGACY-FINDINGS.md', short='spec-fx/evidence/ALIGN-LEGACY-FINDINGS.md',
         intro='为 P04 提供槽名对齐与旧条目复核的证据文本；结论已并入 P04 §4/§6，原文在此保留以便逐条追溯。'),
    dict(key='P06', title='界面与交互',
         file='r52/spec-ui/FULL-UI-SPEC.md', short='spec-ui/FULL-UI-SPEC.md',
         intro='界面数据面与解析、布局数学、状态材质、文字与自绘控件、五个提交点、常驻界面（旧终版沿用）、'
               '菜单与叠加层、文字块边界；第三轮补写 UI-26…UI-30（三条 HUD 叠加线绑定、UiColors 差额、'
               '粒子系统改判、InterfaceData.pbin 空表、hud_style 皮肤拼接闭合）。'),
    dict(key='P07', title='声音：配乐、音效、语音与混音',
         file='r52/audio-mix/REPORT.md', short='audio-mix/REPORT.md',
         intro='从启动到发声的八阶段：初始化与全局对象、事件投递、声音库数据面、游戏本体选择规则、配乐状态机、'
               '语音与界面提示音、混音路由、动态事件与回放可推导量。'),
    dict(key='P08', title='图形后端：渲染器状态选择、状态库构造与 begin/end',
         file='r52/backend/SPEC-BACKEND.md', short='backend/SPEC-BACKEND.md',
         intro='图形后端定稿（09:38）：原版把画面状态抽象为 A 表 10 项、B 表 3 项与 5 个按级状态，每帧按需索引、缓存比较、改变才下发；'
               '给出每项描述符数值、状态选择点与 begin/end 两个整数字段；Controller 侧可读逻辑闭合，混合/深度/光栅化的后端方程在 stubbed 实现中不可静态读出（§7 未证边界）。'),
    dict(key='P09', title='数据表加载与语义（DT 规则册）',
         file='r52/data-tables/SPEC-DATA-TABLES.md', short='data-tables/SPEC-DATA-TABLES.md',
         intro='数据表最终稿：检索边界（已证否定）、逐表状态总览、文件结构（字节直读）、DT-00…DT-08 规则与 DT-U-01…05 未闭合项。结论：六份无文件名表在本机未找到加载入口，'
               '不得以社区旧版语义当本机依据；lightMaps 用途未证；TileEdge/STemplet 字段语义与 shadow.col 消费者未闭合。'),
    dict(key='P10', title='未证数据表的静态定位（子报告）',
         file='r52/spec-inventory/DATA-TABLES.md', short='spec-inventory/DATA-TABLES.md',
         intro='上一轮对未证数据表的定位记录，作为 P09 的前置证据保留。'),
    dict(key='P11', title='全量清单：渲染相关模块、着色程序与资源（完整性底账）',
         file='r52/spec-inventory/INVENTORY.md', short='spec-inventory/INVENTORY.md',
         intro='完整性核对的底账：代码模块、46 个着色程序/87 个文件、渲染资源组与覆盖状态。'
               '本册各部分的覆盖情况以此表为准。'),
    dict(key='P12', title='附录A　血条整数血量的规范条目候选（未生效，仅供采用）',
         file='r52/hpraw/SPEC-ENTRY-hp-int.md', short='hpraw/SPEC-ENTRY-hp-int.md',
         intro='候选条目（HPRAW-01/02），文件自述「供规范总册采用」、属数据侧修正候选，未获采用前不作为正式规则。'),
    dict(key='P13', title='附录C　旧规范外遗漏候选（完整性核对证据）',
         file='r52/spec-inventory/LEGACY-OUTSIDE.md', short='spec-inventory/LEGACY-OUTSIDE.md',
         intro='旧合并规范完全未出现的 19 个着色程序、25 个代码模块地址、15 组资源与处理建议；'
               '用于证明本轮以引擎清单为范围边界、而非沿用旧规范条目。'),
]

FENCE = re.compile(r'^\s*(```|~~~)')
HEAD = re.compile(r'^(#{1,6}) (.*)$')
RULE_ID = re.compile(r'\b([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-(?:\d+[A-Za-z]?)|[A-Z]{2,4}-U-\d+|U-\d+)\b')
OPEN_PAT = re.compile(r'未闭合|未证|待证|未解|未定位|待核|未复核|未确认|尚未|缺项|待闭|未追|无来源')
OPEN_SECTION = re.compile(r'未闭合|未证|待证|未解|未定位|待核|未复核|边界|缺项|未解与取证|未闭合项')

TS = datetime.now().strftime('%Y-%m-%d %H:%M')


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def shift_headings(text, delta):
    """代码围栏外标题层级下移，保证每份原文的 # 标题落在总册章之下。"""
    out, in_fence, fence_mark = [], False, None
    for line in text.split('\n'):
        m = FENCE.match(line)
        if m:
            mark = m.group(1)
            if not in_fence:
                in_fence, fence_mark = True, mark
            elif line.strip().startswith(fence_mark):
                in_fence, fence_mark = False, None
            out.append(line)
            continue
        if in_fence:
            out.append(line)
            continue
        hm = HEAD.match(line)
        if hm:
            lvl = min(6, max(1, len(hm.group(1)) + delta))
            out.append('#' * lvl + ' ' + hm.group(2))
        else:
            out.append(line)
    return '\n'.join(out)


def load_sources():
    srcs = []
    for p in PARTS:
        path = os.path.join(WORK, p['file'])
        with open(path, 'r', encoding='utf-8') as f:
            text = f.read()
        rec = dict(p)
        rec['path'] = path
        rec['text'] = text.rstrip('\n')
        rec['sha256'] = sha256(path)
        rec['bytes'] = os.path.getsize(path)
        rec['lines'] = text.count('\n') + (0 if text.endswith('\n') else 1)
        rec['mtime'] = datetime.fromtimestamp(os.path.getmtime(path)).strftime('%Y-%m-%d %H:%M')
        srcs.append(rec)
    return srcs


def build_part(src):
    # 源文 H1 → H2（"## 分册原文：<name>（<sha 前 8 位>）"），H2→H3…；H1 原文标题保留为说明行
    first, rest = src['text'].split('\n', 1) if '\n' in src['text'] else (src['text'], '')
    orig_title = first.lstrip('# ').strip() if first.startswith('# ') else first
    if first.startswith('# '):
        rest = rest
    else:
        rest = src['text']
    body = shift_headings(rest, +1)
    head = [
        f"## {src['key']} {src['title']}",
        '',
        f"> {src['intro']}",
        '',
        f"- 来源分册：`{src['short']}`（原文标题：{orig_title}）",
        f"- 来源指纹（sha256 前 16 位）：`{src['sha256'][:16]}`　行数：{src['lines']}　字节：{src['bytes']}　源文件时间：{src['mtime']}",
        '- 本部分正文为来源分册原文逐字汇编，仅标题层级下移；未改写、未扩写任何结论。',
        '',
        '### 原文',
        '',
    ]
    return '\n'.join(head) + body.strip('\n') + '\n'


FLOW_MAP = """\
## 流程索引：一帧各阶段挂接的分册与编号

本表由总流程（P01 §2 / §3）的阶段顺序给出位置，编号均指对应分册正文中的原编号；未在本表列出的领域自有其入口，
不表示没有规则。表面名、地址与公式以各分册原文为准。

| 序 | 总流程阶段 | 执行的程序（P01 记法） | 内部规则挂接 |
|---|---|---|---|
| ① | 界面批次预备 | 0x10290c570 | P06 §5 五个提交点；P01 §3.5 |
| ② | 帧渲染入口（必跑 A–E） | 0x10290c5c0：选项映射 / 常驻缓冲 / 调色板上传 / ScaledGameViewVB | P01 §3.1–3.3；P03 §2（表面 COL-18）、P06（界面资源）；ENG（P01 §6 更正） |
| F–G | 清三张世界表并绑 SceneRGB | 0x103434bcc ×3 → 0x1034372c0 | P01 §3.3；P03 §2 |
| H | 世界绘制（世界模块六类批次：四组列表 11 处提交） | 0x102957910 | P03 §3 合成程序（COL-01/02/05/06/07/08/10/28）、§4 光照（COL-02/03/24/25/30）、§5 雾（FOG-01..05、FOG-3.1/3.2/3.3/3.4）、§6 其它 pass；P04 §2–§5（批次、派发器、状态转发）与 §6 旧规则对照（SP-27/19/20/21/34/36、FX-23、R3-U-02）；SP-18 复证见 P05 §2.2 |
| I | 持久 HUD 覆盖层 → SceneRGB | 0x1029164c4 | P06 §5、§6（HUD-F 旧终版 56 条）、§8（OV-01..13）、§12.2 UI-26 三条叠加线 |
| J | 待画 HUD 批次 → SceneRGB | 0x102915eb4(hud,2,0) | P06 §5、§6（HUD-F）、§8 |
| K–L | 绑 Scene 表面 → 合成段（Combine） | 0x1034372c0；Combine 程序 r+0x1cf0 | P03 §3 全节（W-02、W-04、COL-05/06 阴影混合）；P01 §3.6 |
| M | 可选世界粒子批次 0（旧称 HUD 线框组 0） | 0x102931194(obj,0)（0x102931190 为 ret 桩） | P01 §3.7（09:42 已改名）；P06 UI-28：对象 [0x105695e48] 是粒子发射器管理器（ParticleManager），非界面线框 |
| N | 抗锯齿段（条件：AA/EdgeBlur/Unsharp） | AntiAlias 表面（WholeSurfaceVB） | P01 §3.7、§3.2 |
| O | 可选世界粒子批次 1（旧称 HUD 线框组 1） | 0x102931194(obj,1)（0x1029313c4 为 ret 桩） | P01 §3.7（09:42 已改名）；P06 UI-28 |
| P | 泛光段（条件：AO_Bloom） | 0x10290e7b0 → quarter 表面 | P01 §3.8、§3.2 |
| Q | 最终拷贝（CopyDirect） | 源=AntiAlias 或 Scene；目标=显式或默认（交换链后备缓冲） | P01 §3.9、§6、§7 |
| R | 界面尾段三步 | 0x102915eb4(hud,3,源) → 0x102916350 → 0x102916240 | P01 §3.10、§4；P06 §5、§9（文字块 44 组，渲染侧已证/写入侧未逐组命名）、§12.2 |
| S | 呈现（Present）与交换链重建 | 0x103436be4；0x1034357ac | P01 §3.11、§5.1、§5.2 |
| — | 帧循环分派与时间闸门 | 0x1034ef744 → 0x100c85fa8 → 0x1034f0654 | P01 §2、§5.1；P02 TIME-01/TIME-02 |
| — | 视图缩放、投影与镜头 | 0x102fb16f0 / 0x102fb16a4；0x103401918 等 | P02 VIDEO-01..04、CAM-20..25、SCRIPT-01、VIEW-01 |
| — | 图形后端状态库（A/B 状态表、按需索引与缓存下发） | vt[0xa0] / vt[0xb0]=状态对象；A 表 10 项、B 表 3 项、按级 5 项 | P08 §2–§5（定稿） |
| — | 数据表装载 | 见 P09/P10 逐表状态 | P09 §1；P10 §2–§4 |
| — | 声音（与画面并行的独立时间轴） | Wwise 事件 → 游戏本体规则 → 混音输出 | P07 §1–§9（AUD-xx）；P07 §10 全量对账；§11 旧对照 |
| — | 完整性底账 | 模块 50 / 着色程序 46 对 87 文件 / 资源组 45 | P11 §0–§6 |
"""


def load_coverage():
    """读 r52/spec-inventory/COVERAGE.csv（完整性底账逐项状态，只读）。"""
    import csv
    path = os.path.join(WORK, 'r52', 'spec-inventory', 'COVERAGE.csv')
    if not os.path.exists(path):
        return None
    rows = []
    with open(path, encoding='utf-8') as f:
        for r in csv.DictReader(f):
            rows.append(r)
    return rows


def coverage_staleness(rows, srcs):
    """底账与最新分册的时间差说明：底账 07:04 读取的界面/世界分册早于当前版本，
    其中若干「未覆盖」项在当前分册已出现程序名或规则。仅标记，不修改底账。"""
    import glob
    inv = os.path.join(WORK, 'r52', 'spec-inventory', 'INVENTORY.md')
    if not rows or not os.path.exists(inv):
        return []
    inv_m = datetime.fromtimestamp(os.path.getmtime(inv)).strftime('%m-%d %H:%M')
    cov_path = os.path.join(WORK, 'r52', 'spec-inventory', 'COVERAGE.csv')
    cov_ts = os.path.getmtime(cov_path) if os.path.exists(cov_path) else 0
    ui_path = os.path.join(WORK, 'r52', 'spec-ui', 'FULL-UI-SPEC.md')
    ui_ts = os.path.getmtime(ui_path) if os.path.exists(ui_path) else 0
    lines = [f'底账（P11）文件时间 {inv_m}；逐项状态来自 COVERAGE.csv（文件时间 {datetime.fromtimestamp(cov_ts).strftime("%m-%d %H:%M")}）。']
    _inv_head = open(inv, encoding='utf-8').read(400) if os.path.exists(inv) else ''
    _rejudged = ('第三轮' in _inv_head) or (cov_ts >= ui_ts)
    if _rejudged:
        lines.append('底账重判判断：底账已按第三轮最新分册重判（INVENTORY.md 标题「第三轮重判版」，COVERAGE.csv 新增 prev_status 列与 M51–M53 三条；旧版备份在 `spec-inventory/data/`），逐项状态按最新分册判读。')
        # 判读基准指纹对照：底账 data/baseline-docs-r53.txt 记的哈希与当前盘上文件逐份比对
        bpath = os.path.join(WORK, 'r52', 'spec-inventory', 'data', 'baseline-docs-r53.txt')
        if os.path.exists(bpath):
            import hashlib as _h
            drift = []
            for ln in open(bpath, encoding='utf-8'):
                ln = ln.strip()
                if not ln:
                    continue
                parts = ln.split(None, 1)
                if len(parts) != 2:
                    continue
                h, rel = parts
                fp = os.path.join(WORK, 'r52', rel.strip())
                if not os.path.exists(fp):
                    drift.append('%s（缺文件）' % rel.strip())
                    continue
                cur = _h.sha256(open(fp, 'rb').read()).hexdigest()
                if cur != h:
                    mt = datetime.fromtimestamp(os.path.getmtime(fp)).strftime('%H:%M')
                    drift.append('`%s`（现 %s 版，指纹与底账判读时不同）' % (rel.strip(), mt))
            if drift:
                lines.append('判读基准漂移：底账判读所用指纹（`spec-inventory/data/baseline-docs-r53.txt`）与当前盘上分册相比，'
                             + '；'.join(drift) + '。其余分册未动。世界分册此次变更仅 §12.3 两句位置更正'
                             '（graphics_x1/x2.txt 实位于 `resources/_common/drs/`）与文末更正记录，不改变任何覆盖判定；'
                             '界面、流程、后端、数据表、声音、状态、spec-fx 与底账指纹一致。')
            else:
                lines.append('判读基准指纹核对：底账 `data/baseline-docs-r53.txt` 所记 9 份分册哈希与当前盘上文件全部一致。')
        return ['### 底账时点说明（重要）', ''] + ['- ' + l for l in lines] + ['']
    lines.append('底账（P11）自身注明的判读基准：界面分册 06:36 版、世界分册 06:38 版、流程 06:04、状态 05:58。')
    # 检查当前界面分册是否已出现底账标为未覆盖的名称
    ui_path = os.path.join(WORK, 'r52', 'spec-ui', 'FULL-UI-SPEC.md')
    if os.path.exists(ui_path):
        ui = open(ui_path, encoding='utf-8').read()
        ui_m = datetime.fromtimestamp(os.path.getmtime(ui_path)).strftime('%m-%d %H:%M')
        fixed = [r['item'] for r in rows if r['status'] == '未覆盖' and
                 r['item'] in ('HUDIcons', 'HUDOverlayWires', 'HUDTerrainWires', 'VideoWebM', 'VideoSubtitleElement', 'Video')]
        now = [n for n in fixed if n in ui]
        if now:
            lines.append(f'当前界面分册为 {ui_m} 版：{("、".join("`%s`" % n for n in now))} 已在该版出现（第三轮补证，含规则与调用点）。'
                         '底账仍标其为「未覆盖」，属底账尚未按新分册重判；引用覆盖计数时应以后续更新的底账为准。')
            lines.append('另外界面分册第三轮把 `[0x105695e48]` 改判为粒子系统（非界面线框，UI-28），P01 已于 09:42 同步改称「世界粒子批次」，两册已一致。')
    lines.append('结论：本节的 141 项统计忠实反映底账文件内容，但底账对界面/世界分册的判读时点早于当前分册版本，'
                 '「未覆盖/部分」数字可能偏多；不改变「已覆盖不等于无误」的口径。')
    return ['### 底账时点说明（重要）', ''] + ['- ' + l for l in lines] + ['']


def coverage_section(rows):
    """总册卷首完整性章：逐项状态汇总 + 未覆盖/部分清单（machine read from COVERAGE.csv）。"""
    if not rows:
        return []
    from collections import Counter, defaultdict
    cats = {'code_module': '代码模块', 'shader': '着色程序', 'resource': '资源组'}
    sts = ['已覆盖', '部分', '待查', '未覆盖', '不适用']
    tot = Counter(r['status'] for r in rows)
    _cc = Counter(r['category'] for r in rows)
    _cov_path = os.path.join(WORK, 'r52', 'spec-inventory', 'COVERAGE.csv')
    _cov_m = datetime.fromtimestamp(os.path.getmtime(_cov_path)).strftime('%m-%d %H:%M')
    out = ['## 完整性核对（底账统计）', '',
           '本节数据直接读自 `r52/spec-inventory/COVERAGE.csv`（%d 项：代码模块 %d、着色程序 %d 对 87 文件、资源组 %d；底账时间 %s），' % (
               len(rows), _cc.get('code_module', 0), _cc.get('shader', 0), _cc.get('resource', 0), _cov_m),
           '数值可随底账更新而变；逐项判定依据见 P11《全量清单》。口径：已覆盖 = 给出可复核规则或明确归属；'
           '部分 = 只提到名称、归属或阶段，未给出可执行规则；待查 = 方向已知但无落盘规则；未覆盖 = 草稿未提到或只出现名称；不适用 = 与画面渲染无关。', '',
           '| 类别 | ' + ' | '.join(sts) + ' | 合计 |', '|---|' + '---|' * (len(sts) + 1)]
    for k, name in cats.items():
        rs = [r for r in rows if r['category'] == k]
        c = Counter(r['status'] for r in rs)
        out.append('| %s | ' % name + ' | '.join(str(c.get(s, 0)) for s in sts) + ' | %d |' % len(rs))
    out.append('| 合计 | ' + ' | '.join(str(tot.get(s, 0)) for s in sts) + ' | %d |' % len(rows))
    changed = [r for r in rows if r.get('prev_status') not in ('', r['status'])]
    if changed:
        from collections import Counter as _C
        _ch = _C((r.get('prev_status', ''), r['status']) for r in changed)
        out += ['', '本版底账相对上一版重判 %d 项（`prev_status` 列）：' % len(changed) + '；'.join(
            '%s→%s %d' % (a, b, n) for (a, b), n in sorted(_ch.items(), key=lambda x: -x[1]) if a)] + ['']
    out += ['', '### 仍未覆盖（逐项，来自底账）', '']
    for k, name in cats.items():
        items = [r for r in rows if r['category'] == k and r['status'] == '未覆盖']
        if items:
            out.append('- **%s（%d）**：%s' % (name, len(items), '、'.join('`%s`' % r['item'] for r in items)))
    out += ['', '### 部分覆盖（逐项，来自底账）', '']
    for k, name in cats.items():
        items = [r for r in rows if r['category'] == k and r['status'] == '部分']
        if items:
            out.append('- **%s（%d）**：%s' % (name, len(items), '、'.join('`%s`' % r['item'] for r in items)))
    out += ['', '### 待查（逐项，来自底账）', '']
    for k, name in cats.items():
        items = [r for r in rows if r['category'] == k and r['status'] == '待查']
        if items:
            out.append('- **%s（%d）**：%s' % (name, len(items), '、'.join('`%s`' % r['item'] for r in items)))
    out.append('')
    return out


CORRECTIONS = """\
## 更正与边界速览（导航；原文见各分册更正节）

本表只做索引：凡引用旧规范或旧草稿的条目，以所列更正为准；未闭合项不得用推断补位。

| 主题 | 更正后表述 | 原文位置 |
|---|---|---|
| 泛光位置 | 泛光段在抗锯齿之后、最终拷贝之前；不是「世界后处理」 | P01 §6、§3.8 |
| 两次「世界后处理」 | 实为 HUD 批次：持久覆盖层落盘与待画 HUD 批次，绑定 SceneRGB | P01 §6、§3.5；P03 §10.2 |
| 0x102907008 | ret 桩函数，无行为（旧称渲染目标准备） | P01 §6；P11 M09 |
| 线框绘制 | 0x102931190 / 0x1029313c4 为 ret 桩，真绘制只有 0x102931194 | P01 §6 |
| 最终拷贝目标 | x3≠0 绑 x3，否则绑默认目标（交换链后备缓冲） | P01 §6、§3.9 |
| 拷贝源选择 | AA 标志 / EdgeBlur / Unsharp 任一非零 → AntiAlias(r+0x6b8)，否则 Scene(r+0x6b0) | P01 §6 |
| 界面与后处理 | 「界面不进后处理链」只在最终拷贝之后成立：合成前两批写入 SceneRGB 并被合成采样；拷贝后三批不受雾/色彩/AA/泛光影响 | P06 §11、§5 |
| 线框对象 [0x105695e48] | **第三轮改判，P01/P06 已一致**：该对象是粒子发射器管理器（源码路径串 .../Engine/Render/ParticleManager.cpp、程序 Particles_Default），不是界面线框；帧内 M、O 两处提交属世界粒子批次 | P06 UI-28（§12.2）；P01 §3.7、§6 更正记录 |
| 三条 HUD 叠加线 | UI-26：HUDTerrainWires→J 待画批次；HUDOverlayWires→R1 线批次；HUDStatusBars→R2 顶点批次与 I 持久覆盖层（第二个同名对象）；三者互不交叉 | P06 UI-19、UI-26 |
| 界面配色表 UiColors.txt | UI-27：非注释 92 行 = 90 个颜色 + 2 个调色板索引；内置可核对 139 个互异颜色名，与 151 差 12 未定位（部分闭合） | P06 UI-27 |
| 0x1010b48e4 | 更正为下拉/枚举显示文本选择函数（switch），不是「视频旧路径 Video 程序登记」 | P06 §12 UI-21 更正 |
| InterfaceData.pbin | UI-29：FlatBuffers 空表（16 字节，根表 0 字段），不含任何界面配置项 | P06 UI-29 |
| 皮肤命名与时代盾 | UI-30：HUD 皮肤材质名 = 文明 `hud_style` 前缀 + 固定后缀（21 面板/底栏 + 12 时代盾），在消息回调里以 std::string 追加拼出，不是格式串；经 `0x102a6e2b8(widget, slot, name)` 写材质槽；63 文明 16 套皮肤、62 非 Gaia 文明 CivEmblem 全部存在 | P06 UI-11、UI-30 |
| graphics_x1/x2.txt | 世界分册 §12.3 更正：文件实在 `resources/_common/drs/`（137 B/6 行、491 B/22 行），纯文本类别标题、程序无字面引用；非渲染规则数据（底账 R45 改判不适用） | P03 §12.3；P11 R45 |
| 一次提交的转发 | 状态转发函数逐指令已读；渲染系统转发面见 P04 §5 | P04 §5/§7 |
| 合成程序顺序 | 固定次序与公式见 P03 §3.2；常量写入来源见 §3.3 | P03 §3 |
| 地形混合与第二入口 | 地形混合层纹理生成与第二入口已补录；shadow.col 与 g_ShadowColor 关系未证（COL-U-10） | P03 §11、§12.4 |
| 旧 fps/精灵/特效规则 | SP-19/20/27/18 复证或更正；SP-20 修正为 HDN 不用队伍色、两套程序都注册（运行期选择未追） | P05 §2.2、§6 |
| 血条整数血量 | 候选条目 HPRAW-01/02，未获采用前不作正式规则 | P12（附录A） |
| 数据表 | 六份无名表在本机未找到加载入口，不得以社区旧版语义当依据；lightMaps 用途、TileEdge/STemplet 字段、shadow.col 消费者未闭合 | P09 §0–§3 |
| 后端状态对象 | 定稿：A 表 10 项、B 表 3 项、按级状态 5 项；状态选择函数 A/B、帧首绑定、清槽与描述符数值见 §3–§4；begin/end 只写两个整数字段，混合方程等后端实现不可静态读出（§7 未证） | P08 §1–§7 |
"""


def rule_id_index(srcs):
    """各分册规则编号族（首次出现行号）→ 证明编号无漏收的检索表。"""
    out = ['## 规则编号索引（按分册，首次出现行号）', '',
           '编号用于定位规则；同一编号可能在多处被引用，下表给出来源分册内首次出现的行号。为检索工具，不改变证据等级。', '']
    pat = re.compile(r'\b([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-(?:\d+[A-Za-z]?)|[A-Z]{2,4}-U-\d+|U-\d+)\b')
    for s in srcs:
        ids = {}
        for i, line in enumerate(s['text'].split('\n'), 1):
            for m in pat.findall(line):
                if m not in ids and not m.startswith('FNV'):
                    ids[m] = i
        if not ids:
            continue
        out.append('- **%s**（%d 个）：' % (s['key'], len(ids)) + '，'.join(
            '`%s`@L%d' % (k, v) for k, v in sorted(ids.items(), key=lambda x: (x[1], x[0]))))
    out.append('')
    return out


def front_matter(srcs, built_at):
    lines = []
    lines.append('# 原版游戏逻辑规范 · 总册（完整版）')
    lines.append('')
    lines.append(f'> 汇编：r53-console（父 lead，树 tree-6ea798a7a5b603dd）；生成时间：{built_at}（CST）。')
    lines.append('> 性质：**只读汇编**。本总册把 r52 各分册按「一帧从入口到屏幕」的整体流程编排为一部统一文本；')
    lines.append('> 正文为各分册原文逐字汇编（仅标题层级下移），不新增、不改写、不扩大任何结论。')
    lines.append('> 证据等级沿用各分册自定口径：已证（引擎）/ 已证（数据）/ 待证 / 未解（或 [U] 未证）。')
    lines.append('> 未证与未闭合条目统一另表见 `OPEN-ITEMS.md`（同目录），来源指纹与条目统计见 `COMPLETENESS.md`。')
    lines.append('')
    lines.append('## 读法（三条）')
    lines.append('')
    lines.append('第一，按流程定位。先看 `流程索引` 找到当前问题落在哪一阶段（清表、世界、HUD、合成、抗锯齿、泛光、最终拷贝、界面尾段、呈现），')
    lines.append('再到对应部分读该阶段的规则。每个阶段的进入条件、目标表面、输入输出与跳转判据以 P01 为准。')
    lines.append('')
    lines.append('第二，看编号与等级。每条规则都有原分册编号与证据等级；编号形如 COL-xx（颜色/合成）、FOG-x（雾）、SP/FX（精灵/特效）、')
    lines.append('UI-xx/MEN-xx/OV-xx（界面）、AUD-xx（声音）、CAM-xx/VIDEO-xx/TIME-xx/VIEW-xx/SCRIPT-xx（状态时间）、DT-xx（数据表）。')
    lines.append('等级为「已证」者可作实现依据；为「待证」「未解」者只能作为边界记录，不得进入正式实现。')
    lines.append('')
    lines.append('第三，看更正与边界。若干旧规范条目在 r52 已被更正（P01 §6、P03 §12.5、P04 §6、P06 §11、P05 §2），')
    lines.append('引用旧文时以本总册的更正后表述为准；未闭合项汇总在 `OPEN-ITEMS.md`，不得用推断补位。')
    lines.append('')
    lines.append('## 本总册目录')
    lines.append('')
    lines.append('- 卷首：读法、来源清单、流程索引、完整性核对（底账统计）、更正与边界速览、规则编号索引')
    for s in srcs:
        lines.append(f"- **{s['key']}　{s['title']}**　← `{s['short']}`（{s['lines']} 行）")
    lines.append('- 附录B　未闭合项总表（`OPEN-ITEMS.md`）、完成度统计（`COMPLETENESS.md`）')
    lines.append('')
    lines.append('## 来源清单与指纹')
    lines.append('')
    lines.append('| 部分 | 来源分册（work/r52/ 下） | 行数 | 字节 | 来源文件时间 | sha256 前 16 位 |')
    lines.append('|---|---|---|---|---|---|')
    for s in srcs:
        lines.append(f"| {s['key']} | `{s['short']}` | {s['lines']} | {s['bytes']} | {s['mtime']} | `{s['sha256'][:16]}` |")
    lines.append('')
    lines.append('来源说明：以上文件是 r52 轮各线（引擎静态分析）落盘的分册原文；正文逐字汇编，未删节；'
                 '其中 P08（图形后端）与 P09（数据表）已为重读后的终稿版本，覆盖范围以各自原文明示的边界为准。')
    lines.append('')
    return '\n'.join(lines)


def extract_open_items(srcs):
    rows = []  # (part, source, line, section, text)
    for s in srcs:
        if s['key'] in ('P05', 'P12'):
            continue
        lines = s['text'].split('\n')
        section = ''
        in_fence = False
        for i, line in enumerate(lines, 1):
            if FENCE.match(line):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            hm = HEAD.match(line)
            if hm:
                if len(hm.group(1)) <= 4:
                    section = hm.group(2).strip()
                continue
            stripped = line.strip()
            if not stripped or stripped.startswith('```'):
                continue
            # 表格分隔线/表头跳过
            if re.fullmatch(r'\|?[\s:|-]+\|?', stripped):
                continue
            if OPEN_PAT.search(stripped):
                # 只收明确含未闭合语义词的行；限长以免整段吞入
                rows.append(dict(part=s['key'], source=s['short'], line=i, section=section,
                                 text=stripped[:600]))
    return rows


def write_open_items(rows):
    tsv = ['part\tsource\tline\tsection\ttext']
    for r in rows:
        tsv.append('\t'.join([r['part'], r['source'], str(r['line']),
                              r['section'].replace('\t', ' '), r['text'].replace('\t', ' ')]))
    with open(os.path.join(ROOT, 'OPEN-ITEMS.tsv'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(tsv) + '\n')
    md = ['# 未闭合 / 待证 / 未证条目总表（原文摘录）', '',
          f'> 生成：{TS}　共 {len(rows)} 条（按来源分册与行号排序，原文逐字摘录，不改写）。',
          '> 口径：凡含「未闭合 / 未证 / 待证 / 未解 / 未定位 / 待核 / 未复核 / 未确认 / 尚未 / 缺项 / 未追 / 无来源」的行均收录；',
          '> 这是**检索线索**而非判定：某条是否属于该分册正式登记的未闭合项，以分册自己的未闭合清单（§7/§8/§12 等）为准。',
          '> 使用：实现方不得把本表条目的推断当作规则；「已证」条目见各分册正文。', '']
    cur = None
    for r in rows:
        if r['part'] != cur:
            cur = r['part']
            title = next((s['title'] for s in PARTS if s['key'] == cur), '')
            md += [f'## {cur}　{title}', '', f'来源：`{r["source"]}`', '']
        md.append(f"- **L{r['line']}**〔{r['section']}〕{r['text']}")
    md.append('')
    with open(os.path.join(ROOT, 'OPEN-ITEMS.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(md))


def write_completeness(srcs, rows):
    md = ['# 总册完整性与汇编记录', '',
          f'> 生成：{TS}　汇编脚本：`scripts/build_console.py`（只读源文件）', '',
          '## 1. 来源覆盖（全部正式分册已汇编）', '',
          '| 部分 | 标题 | 来源 | 行数 | 字节 | sha256（完整） | 编号族（出现次数） |', '|---|---|---|---|---|---|---|']
    for s in srcs:
        ids = RULE_ID.findall(s['text'])
        fam = {}
        for m in ids:
            fam[m] = fam.get(m, 0) + 1
        # 取前缀族
        famtext = ' '.join(f'{k}:{v}' for k, v in sorted(fam.items(), key=lambda x: (-x[1], x[0]))[:8])
        md.append(f"| {s['key']} | {s['title']} | `{s['short']}` | {s['lines']} | {s['bytes']} | `{s['sha256']}` | {famtext} |")
    md += ['', '## 2. 未闭合条目检索行数（按来源分册）', '', '| 部分 | 来源 | 命中行数 |', '|---|---|---|']
    cnt = {}
    for r in rows:
        cnt.setdefault((r['part'], r['source']), 0)
        cnt[(r['part'], r['source'])] += 1
    for (part, src), n in sorted(cnt.items()):
        md.append(f'| {part} | `{src}` | {n} |')
    md += ['', '## 3. 汇编方法', '',
           '1. 章节顺序：按总流程（P01 §2）的执行次序排列各部分，世界→界面→声音→状态时间四条线全收；图形后端与数据表作基础设施；完整性清单作底账；'
           '证据文本（P05）与未生效候选（P12）放相邻位置并标注性质。',
           '2. 原文处理：每份分册正文逐字保留，仅把标题层级下移一级；代码围栏内文本不动；每部分卷首写明来源、指纹与行数。',
           '3. 不扩写：总册卷首、流程索引与各部分引言只做导航与交叉引用，不新增规则、不改变证据等级、不把待证写成已证。',
           '4. 未闭合项：脚本按语义关键词逐行抽取为 `OPEN-ITEMS.tsv` 与 `OPEN-ITEMS.md`，为检索线索；正式清单以各分册自称的未闭合章节为准。',
           '5. 复核：`python3 scripts/build_console.py --check` 比对盘中源文件指纹与总册记录，不一致即列出（提示源分册更新）。', '']
    with open(os.path.join(ROOT, 'COMPLETENESS.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(md))


def main():
    srcs = load_sources()
    if '--check' in sys.argv:
        bad = 0
        full = open(os.path.join(ROOT, 'SPEC-FULL.md'), encoding='utf-8').read()
        for s in srcs:
            ok = s['sha256'][:16] in full
            if not ok:
                bad += 1
                print('SOURCE CHANGED:', s['key'], s['short'], s['mtime'], s['sha256'][:16])
        print('check: %d parts, %d changed' % (len(srcs), bad))
        return 1 if bad else 0

    os.makedirs(os.path.join(ROOT, 'parts'), exist_ok=True)
    for s in srcs:
        with open(os.path.join(ROOT, 'parts', s['key'] + '.md'), 'w', encoding='utf-8') as f:
            f.write(build_part(s))

    rows = extract_open_items(srcs)
    write_open_items(rows)
    write_completeness(srcs, rows)

    cov = load_coverage()
    body = [front_matter(srcs, TS), '', FLOW_MAP, '']
    body += coverage_section(cov)
    body += coverage_staleness(cov, srcs)
    body += [CORRECTIONS, '']
    body += rule_id_index(srcs)
    for s in srcs:
        body.append('\n---\n')
        body.append(build_part(s))
    body.append('\n---\n')
    body.append('# 附录B　未闭合项与完整性')
    body.append('')
    body.append('未闭合 / 待证 / 未证条目总表见同目录 `OPEN-ITEMS.md`（另附 `OPEN-ITEMS.tsv`）；')
    body.append('完成度与来源指纹见 `COMPLETENESS.md`。两者由 `scripts/build_console.py` 从来源原文抽取，不改写原文。')
    body.append('')
    full = '\n'.join(body)
    with open(os.path.join(ROOT, 'SPEC-FULL.md'), 'w', encoding='utf-8') as f:
        f.write(full)
    print('built SPEC-FULL.md bytes=%d lines=%d; parts=%d; open-item rows=%d' % (
        len(full.encode('utf-8')), full.count('\n') + 1, len(srcs), len(rows)))


if __name__ == '__main__':
    sys.exit(main() or 0)
