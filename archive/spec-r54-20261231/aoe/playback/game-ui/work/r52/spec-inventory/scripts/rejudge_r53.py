#!/usr/bin/env python3
"""r53 第三轮重判：按 2026-12-29 09:39–09:42 版分册重判 COVERAGE.csv 的 141 项，并补入 3 个新条目。
输入: data/COVERAGE-r52-0704.csv (第二轮 07:04 版备份)
输出: COVERAGE.csv (加 prev_status 列), data/rejudge-log-r53.tsv
"""
import csv, os, collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, 'data', 'COVERAGE-r52-0704.csv')

# item_id: (new_status, new_note)
CH = {
 # ---- shaders (14) ----
 'SHADER-HUDIcons': ('已覆盖', 'UI-18：vs 变换、ps sample(g_icon,sPoint)*v2、常量仅 g_default_transform；程序名无直接引用、调用方未定位'),
 'SHADER-HUDOverlayWires': ('已覆盖', 'UI-19：vs 变换、ps 顶点色直通且 alpha 置 1、常量 g_viewSizes；绑定 R1 线批次 0x10291612c'),
 'SHADER-HUDTerrainWires': ('已覆盖', 'UI-19：vs 变换、ps 特殊路径 v2.w==50/51、常量 g_viewResXY；绑定 J 待画批次 0x102915f38'),
 'SHADER-MouseIcon': ('已覆盖', 'UI-18：g_pos_scale/g_pos_base/g_uv_scale/g_uv_base/g_color 与 ps 规则；调用方未定位'),
 'SHADER-TerrainSelect': ('已覆盖', '世界分册 §12.1：逐指令规则、绘制入口 0x103238ddc、g_SelectionIntensity'),
 'SHADER-TerrainSolidLayer': ('已覆盖', '世界分册 §12.1：逐指令叠层公式、帧段 0x103238508、g_OverlayForEdges'),
 'SHADER-TerrainWireframe': ('已覆盖', '世界分册 §12.1：常量色直通、线框几何 0x1029164c4、状态设置段'),
 'SHADER-Video': ('已覆盖', 'UI-21：vs 直通、ps sample + alpha 置 1；无直接调用方（0x1010b48e4 不是入口）'),
 'SHADER-VideoSubtitleElement': ('已覆盖', 'UI-21：g_default_transform/g_Color，单通道贴图 × 字色 alpha'),
 'SHADER-VideoWebM': ('已覆盖', 'UI-21：vs 直通、ps sample + alpha 置 1、videoQuad 几何；构造 0x1035188c4'),
 'SHADER-font': ('已覆盖', 'UI-20：文字入口 0x102aa27a0 四程序选择与 font 程序规则（反射）'),
 'SHADER-mdsf_font': ('已覆盖', 'UI-20：mdsf_font 常量与 ps 规则（反射）'),
 'SHADER-mdsf_font_multiple': ('已覆盖', 'UI-20：多页 MSDF、六个纹理槽按 v2.x 选页、filtering 常量'),
 'SHADER-widgetui': ('已覆盖', 'UI-17：三条像素路径规则、三个常量、入口 0x103441d14 与缓冲登记'),
 # ---- code modules ----
 'M19': ('已覆盖', '流程分册 §3.8、世界分册 §10.3：0x10290bb08 初始化 downsample4 与四档 bloom；抽头与合入规则已写'),
 'M25': ('已覆盖', '世界分册 §12.1：装载器 0x103235b84 建 10 个程序对象，逐槽位与调用者 0x103235b5c/0x103235f30 已列'),
 'M26': ('已覆盖', '世界分册 §12.2 已引 0x103236d78（调用者 0x103236464）；§12.1 给地形四条程序规则'),
 'M27': ('部分', '世界分册 §12.2 仅列子段 0x10323894c，0x103239068 仍未被引；水体规则沿用旧文'),
 'M30': ('部分', '世界分册 §12.1 给出 TerrainLightmapDebug 逐指令规则与读槽 +0x70；调用者未闭合（W-U-06）'),
 'M31': ('已覆盖', 'spec-fx §4/§6 引 0x10295560c：ctx 三程序注册、槽表与四遍派发；旧 SP 复核见 ALIGN §2.1'),
 'M32': ('部分', 'ALIGN §2.2 指 0x1029200d4..0x102922e20 为 FX-21 Timer 解析所在，旧称「精灵覆盖层提交」未被证实'),
 'M33': ('已覆盖', 'UI-28 给 0x10292da48 的程序构造、常量槽位与两组发射器列表提交；世界分册 §12.2 列入口'),
 'M38': ('已覆盖', 'UI-17：入口 0x103441d14 三个常量句柄与缓冲登记 0x102982e80'),
 'M39': ('已覆盖', 'UI-20：入口 0x102aa27a0 四程序对象与选择'),
 'M40': ('已覆盖', 'UI-21：构造 0x1035188c4、VideoWebM/VideoSubtitleElement、videoQuad 两组缓冲、常量槽'),
 'M41': ('不适用', '已被证据否定（UI-21 更正）：0x1010b48e4 为下拉/枚举显示文本选择函数，不产生着色程序调用'),
 # ---- resources ----
 'R02': ('部分', 'UI-25 已清点：304 文件 / 40,906,691 字节（bina 134 + slp 170）；读取方未逐一闭合'),
 'R04': ('部分', '世界分册 §12.3：104 个 .sld，串在 0x10417db85；加载入口未闭合（W-U-05）'),
 'R05': ('已覆盖', 'UI-25 清点：2,960 文件 / 1,208,923,586 字节（png 2631、xaml 231、dds 28、ttf 24、jpg 22、dx11 10、ps 10、txt 4）'),
 'R15': ('已覆盖', 'UI-18 + UI-25：60 个 .cur（32²、48² 两档）、文件名语义与 MouseIcon 程序规则；两档选择依据未闭合'),
 'R17': ('部分', 'UI-21：_common/movies 3 个文件已列名；解码/上传/播放时钟未闭合'),
 'R20': ('部分', '数据表终稿 DT-06 给字节结构（4 字节头 + 18×4096）；用途与加载入口未证（DT-U-05 / COL-U-09）'),
 'R21': ('部分', 'DT-05/DT-07 给字节结构与「无文件名串」否定证据；本机加载入口未闭合'),
 'R22': ('部分', 'DT-02 给 40 块×(4+4096) 结构；含义与加载入口未证'),
 'R23': ('部分', 'DT-05/DT-07 同 R21；本机加载入口未闭合'),
 'R24': ('已覆盖', 'UI-23：HUD 构造器 0x103312f0c 唯一调用读取函数 0x1033134e4；字段语义部分'),
 'R25': ('部分', 'DT-03 给 17 层偏移表 + 变长行结构；本机用途与消费者未证'),
 'R26': ('部分', 'DT-04 给首部与结构；加载入口未证'),
 'R27': ('部分', 'DT-01 给 10×32×32×32 索引表结构（社区文档释义非本机证据）；消费者未证'),
 'R28': ('部分', '世界分册 §12.4/§10.4：读取 0x102cf1020 读 256 项，调用方 0x1033713f8 挂 [BaseWorld+0xe8]；消费者与 g_ShadowColor 关系未证（COL-U-10）'),
 'R29': ('已覆盖', 'UI-22 + UI-27：120 行（92 非注释 = 90 色 + 2 索引）、读取 0x102a41d8c；内置 151 色仍有 12 名未恢复'),
 'R30': ('已覆盖', 'UI-23：读取 0x103313a48（17 指针 → 全局 0x1059ef1d8），HUD 构造器调用；字段语义部分'),
 'R31': ('已覆盖', 'UI-29：InterfaceData.pbin 为 FlatBuffers 空表，CampaignData/EntitlementData 有字段；读取链 0x103bf2b1c/0x103bf3774/0x103bf2afc（界面数据，非画面规则）'),
 'R37': ('已覆盖', 'UI-25 清点：7,397 文件 / 3,533,263,239 字节（png 5537、dds 1652、jpg 206、ps1 2）；未给逐张贴图规则'),
 'R42': ('部分', 'UI-21 记其余语言目录战役影片同构；语言字符串类非渲染'),
 'R45': ('不适用', '更正世界分册 §12.3：文件实在 resources/_common/drs/graphics_x1.txt（137 B，6 行）与 graphics_x2.txt（491 B，22 行），纯文本分类标题，程序无字面引用；非渲染规则数据'),
}

NEW = [
 ('M51', 'code_module', '粒子系统（ParticleManager）构造/初始化/析构/列表提交', '0x10292ca80 / 0x10292d068 / 0x10292d06c / 0x102931198',
  '构造、默认粒子图集装载（4096²）、析构、两组发射器列表提交',
  '', '已覆盖', 'UI-28（第三轮改判）：原「界面线框对象」[0x105695e48] 实为粒子系统；流程分册 §2 M/O 同步'),
 ('M52', 'code_module', '精灵渲染上下文与三程序注册', '0x102955558 / 0x10295560c',
  'ctx（0x2a0）构造；Sprites_Default / SpritesSLD_Default / SpriteShadows_Default 注册',
  '', '已覆盖', 'spec-fx §4 与 ALIGN §1.1：槽表、程序→遍/组映射；全局 0x105696010'),
 ('M53', 'code_module', '通用着色程序构造与常量句柄', '0x1034387e4 / 0x10343a20c',
  '按名加载着色程序并反射、取常量句柄',
  '', '已覆盖', 'UI-17 说明调用约定；UI-19/20/28 与 ALIGN §1 多处引用'),
]

rows = list(csv.DictReader(open(SRC, encoding='utf-8')))
log = []
for r in rows:
    r['prev_status'] = r['status']
    if r['item_id'] in CH:
        st, note = CH[r['item_id']]
        log.append((r['item_id'], r['prev_status'], st, note))
        r['status'], r['note'] = st, note
old_ids = {r['item_id'] for r in rows}
for it in NEW:
    assert it[0] not in old_ids
    item_id, cat, item, loc, scale, callers, st, note = it
    rows.append(dict(item_id=item_id, category=cat, item=item, location=loc, scale=scale,
                     callers=callers, status=st, note=note, prev_status='(新增)'))
    log.append((item_id, '(新增)', st, note))

cols = ['item_id', 'category', 'item', 'location', 'scale', 'callers', 'status', 'note', 'prev_status']
with open(os.path.join(ROOT, 'COVERAGE.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    for r in rows:
        w.writerow({k: r.get(k, '') for k in cols})

with open(os.path.join(ROOT, 'data', 'rejudge-log-r53.tsv'), 'w', encoding='utf-8') as f:
    f.write('item_id\tprev_status\tstatus\tbasis\n')
    for a, b, c, d in log:
        f.write(f'{a}\t{b}\t{c}\t{d}\n')

print('items:', len(rows), 'changed:', len(log))
bycat = collections.defaultdict(collections.Counter)
for r in rows:
    bycat[r['category']][r['status']] += 1
print('total:', dict(collections.Counter(r['status'] for r in rows)))
for c, k in bycat.items():
    print(c, len([r for r in rows if r['category'] == c]), dict(k))
