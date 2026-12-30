#!/usr/bin/env python3
"""Build COVERAGE.csv: full inventory vs final-round spec drafts (world-next, spec-flow, spec-state).
Coverage judgement = whether the *current round* spec drafts describe the item;
legacy merged SPEC.md is recorded separately in data/*.tsv and LEGACY-OUTSIDE.md.
Inputs: data/shader-files.tsv, data/resource-stats.tsv, data/resource-tree.tsv
Output: COVERAGE.csv
"""
import csv, os, collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

docs = {
    'world': os.path.join(ROOT, '..', 'world-next', 'WORLD-RENDER-SPEC.md'),
    'flow': os.path.join(ROOT, '..', 'spec-flow', 'PIPELINE.md'),
    'state': os.path.join(ROOT, '..', 'spec-state', 'SPEC.md'),
}
txt = {k: open(v, encoding='utf-8', errors='ignore').read() for k, v in docs.items()}

rows = []
def add(**kw): rows.append(kw)

# ---------------- 1. shaders (46 stems / 87 files) ----------------
COVERED = {'CombineTerrainSpriteSMP', 'TerrainAttributes', 'TerrainBlend', 'TerrainSolid',
           'TerrainLightmapDebug', 'Water', 'WaterBlend', 'WaveAnim', 'Sprites', 'SpritesSLD',
           'SpriteShadows', 'Particles', 'ember', 'antialias', 'downsample4', 'CopyDirect',
           'bloomfilterhorz4', 'bloomfilterhorz8', 'bloomfilterhorz12', 'bloomfilterhorz16',
           'bloomfiltervert4', 'bloomfiltervert8', 'bloomfiltervert12', 'bloomfiltervert16'}
NAMED_ONLY = {'HUDStatusBars', 'MouseIcon', 'font', 'widgetui'}
UI_PENDING = {'HUDIcons', 'HUDOverlayWires', 'HUDTerrainWires', 'TerrainSelect', 'TerrainSolidLayer',
              'TerrainWireframe', 'Video', 'VideoSubtitleElement', 'VideoWebM',
              'mdsf_font', 'mdsf_font_multiple'}
DEBUG = {'TestPositionColorRot', 'TestPositionUv', 'TransformPCT', 'TriangleTest', 'colorPT',
         'ImGui_SLD', 'ImGui_SMX'}

sh = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, '..', 'data', 'shader-files.tsv'))][1:]
for r in sh:
    stem, nf, files, psb, vsb, callers = r
    stages = ('ps+vs' if int(psb) and int(vsb) else ('ps only' if int(psb) else 'vs only'))
    if stem in COVERED:
        st = '已覆盖'
        note = '世界/流程分册给出规则与调用点（glow 8 个程序由世界分册按档位合并描述）'
    elif stem in NAMED_ONLY:
        st = '部分'
        note = '仅在世界分册的归属表/差异注中出现名称，无独立规则；界面线 spec-ui 尚未落盘'
    elif stem in UI_PENDING:
        st = '待查'
        note = '属界面/视频线，spec-ui 尚未落盘（世界分册未提及）'
    elif stem in DEBUG:
        st = '未覆盖'
        note = '测试/调试/着色器测试类（无正式画面路径）；旧规范有提及无规则'
    else:
        st = '未覆盖'
        note = ''
    add(item_id='SHADER-' + stem, category='shader', item=stem, location='resources/_common/shaders/d3d11/' + stem + '_{ps,vs}.so',
        scale=f'{nf} file(s), {stages}', callers=callers, status=st, note=note)

# ---------------- 2. key code modules (render pipeline functions) ----------------
MOD = [
 ('M01', '帧循环分派', '0x1034ef744', '分派每帧驱动', '已覆盖', '流程分册 §5.1'),
 ('M02', '时间闸门', '0x100c85fa8', '帧时长判定', '已覆盖', '流程分册 §5.1'),
 ('M03', '每帧驱动入口', '0x1034f0654', '一帧五步：界面批次预备→渲染单例→桩→呈现→帧计数', '已覆盖', '流程分册 §5.1'),
 ('M04', '主帧函数', '0x10290c5c0', 'A–S 全阶段顺序、条件、常量与目标绑定', '已覆盖', '流程分册 §2/§3；世界分册 §10.1'),
 ('M05', '画质选项→渲染字段', '0x102906398', '每帧映射，必要时重载颜色校正并插值', '已覆盖', '流程分册 §3.1；世界分册 §10.2'),
 ('M06', '常驻缓冲绑定', '0x103437850', '常量缓冲槽与两张常驻几何表', '已覆盖', '流程分册 §3.2'),
 ('M07', '调色板纹理上传', '0x10290d2dc', '每帧上传两张调色板纹理（脏标志）', '已覆盖', '流程分册 §3.2'),
 ('M08', 'ScaledGameViewVB 重建', '0x10290c360', '视图尺寸变化时重建全屏四边形；=世界标题里说的常量刷新', '已覆盖', '流程分册 §3.2；世界分册 §10.2'),
 ('M09', '桩函数', '0x102907008', 'ret；旧称渲染目标准备', '部分', '流程分册 §6（已证为桩，返回 r+0x10）'),
 ('M10', '清三张表', '0x103434bcc', 'Sprite depth/meta、SceneRGB、Shadow 清 0', '已覆盖', '流程分册 §2 F'),
 ('M11', '绑渲染目标+视口', '0x1034372c0', 'vt[0x108]+视口，缓存 r+0x1c70..1c84', '已覆盖', '流程分册 §6'),
 ('M12', '世界绘制入口', '0x102957910', '四组列表 11 处提交（地形/水/精灵/粒子/线框）', '已覆盖', '世界分册；流程分册 §3.4；spec-fx §2/§3 全量指令级重证'),
 ('M13', '世界内部提交循环', '0x102957e94', '按 pass 组提交四组列表', '已覆盖', '世界分册 §10.1；spec-fx §4 全量指令级重证'),
 ('M14', 'HUD 持久覆盖层落盘', '0x1029164c4', '把覆盖层顶点表画到 SceneRGB（旧称「世界后处理1」）', '已覆盖', '流程分册 §3.5；世界分册 §10.2 更正'),
 ('M15', 'HUD 待画批次/线框', '0x102915eb4', '两批待画 HUD（合成前）与线框批次（拷贝后 x1==3）', '已覆盖', '流程分册 §3.5/§3.10'),
 ('M16', '合成段', '0x10290c5c0 段 L（Combine r+0x1cf0）', '约 60 个常量写入与合成调用 0x10343a20c', '已覆盖', '世界分册 §3.2；流程分册 §3.6'),
 ('M17', '抗锯齿段', '0x10290ced0–0x10290d120', '条件段：AA/EdgeBlur/Unsharp 任一开启', '已覆盖', '世界分册 §3.2 第 12 步；流程分册 §3.7'),
 ('M18', '泛光段', '0x10290e7b0', 'downsample4→4 级横纵模糊→CopyDirect 相加', '已覆盖', '世界分册 §6；流程分册 §3.8'),
 ('M19', '泛光着色器初始化', '0x10290bb08', '登记 downsample4 与 bloomfilterhorz/vert 4..16', '部分', '世界分册归属表提及，未逐常量展开'),
 ('M20', '最终拷贝', 'CopyDirect r+0x1ce8（0x10343a... 调用点）', '源=AA 或 Scene，gDoBloom/g_BloomTexture', '已覆盖', '流程分册 §3.9'),
 ('M21', '默认目标绑定', '0x10343753c', '绑交换链后备缓冲并设视口', '已覆盖', '流程分册 §6'),
 ('M22', '呈现', '0x103436be4', 'Present 调用链与错误码', '已覆盖', '流程分册 §5.2'),
 ('M23', '表面表创建', '0x10290ad10', '8 张中间表面（Scene/AntiAlias/Terrain/TerrainAttr/WaterBeach/SceneRGB/Shadow/SpriteDepth）', '已覆盖', '流程分册 §3.6；世界分册 §1'),
 ('M24', '设备层绑定原语', '0x103437294/0x103434b6c/0x103437620/0x10343767c/0x103437944/0x103437a6c', '目标切换、顶点/索引缓冲、着色器状态组、全屏视口', '已覆盖', '流程分册 §6 更正表'),
 ('M25', '着色器名/程序登记表', '0x103235b84', '把 Attributes/SolidTiles/TerrainSolid/…/Water/WaveAnim 等 22 串登记为程序（每名对应 ps+vs）', '部分', '世界分册只按名归属；未逐常量展开（旧 shader-inventory 有参数表）'),
 ('M26', '地形瓦片绘制', '0x103236d78', 'TerrainSolid/TerrainBlend 常量与枚举（g_mapWidth/Height、g_LightmapTexture）', '部分', '世界分册按阶段描述；未引本函数地址'),
 ('M27', '3D 水面绘制', '0x103239068 / 0x10323894c', 'Water/WaterBlend 常量（g_SkyDomeTexture、g_WaterDepthTexture、g_WaterBeachBlendStrengthSurface 等）', '部分', '世界分册 §5 描述水体；未引本函数地址'),
 ('M28', '地形混合层纹理生成', '0x10295cf20', 'GenerateBlendTextureLayers / TerrainBlendVB/IB（CPU 生成混合层纹理）', '未覆盖', '新分册均未提；旧规范未提'),
 ('M29', '光照贴图生成', '0x102960114', '"Updating lightmap texture diffuse"、GenerateBlendTextureLayers', '部分', '世界分册 §5.1 有描述但未写明该地址'),
 ('M30', '光照贴图调试绘制', '0x103238c64', 'TerrainLightmapDebug（"Rendering lighting/ambient occlusion texture if debugging"）', '部分', '世界分册只列名（调试路径）'),
 ('M31', '精灵绘制', '0x10295560c', 'Sprites/SpritesSLD/SpriteShadows 常量与 g_metaTexture', '部分', '世界分册 §5 与 SP/FX 条目；spec-fx §4/§6 已给世界入口四遍提交与状态转发，未引本地址'),
 ('M32', '精灵覆盖层/线框提交', '0x1029200d4', 'Sprites 相关 42 串（含覆盖层）', '待查', '旧规范有 SP 规则；spec-fx 只追世界入口之内的派发，本函数为入口外类型名表'),
 ('M33', '粒子绘制', '0x10292da48', 'Particles 常量与 g_AtlasTexture/g_DepthTexture/g_Zoom', '部分', '世界分册 §5 列出 Particles；spec-fx §4/§6 给提交批次与状态转发（程序→遍/组精确映射未证），粒子公式沿用旧 FX 结论未重证'),
 ('M34', '火星绘制', '0x102f26830 / 0x103b15e68', 'ember 顶点/索引缓冲与 ember_alpha/ember_additive', '部分', '世界分册 §5 列出 ember；spec-fx §6 注 ember 衰减沿用旧 FX-11 未重证'),
 ('M35', 'HUD 顶点/文字批次', '0x102912148', 'StatusBarVerts/GridWireVerts/SpriteWireVerts/OverlayWireVerts 及各索引表', '部分', '流程分册 §2/§3.10 描述批次与着色程序；地址未引'),
 ('M36', '选项解析与配置装载', '0x1029e4d20', '147 串：GameLanguage/DisplayMode/Render3DWater/Particles/GraphicsPreset/字体族名…', '待查', '流程分册 §3.1 有选项映射；本函数（选项表）未引'),
 ('M37', '设置读取', '0x103784374', '43 串：DisplayMode/Particles/HealthBarVisibility/字体名/GraphicsPresets', '待查', '属设置界面/界面线 spec-ui（未落盘）'),
 ('M38', 'widgetui 着色程序入口', '0x103441d14', 'g_Texture/g_ColorOnly/g_FilterEnable 常量设置后调 widgetui', '待查', '界面线 spec-ui（未落盘）'),
 ('M39', '文字（MSDF 字体）着色程序入口', '0x102aa27a0', 'font / mdsf_font / mdsf_font_multiple / mdsf_font_multiples 程序选择', '部分', '世界分册 §5 归属表提及 font；细则在 spec-ui'),
 ('M40', '视频播放着色程序', '0x1035188c4', 'VideoWebM / videoQuad / VideoSubtitleElement / g_Color', '待查', '界面/视频线 spec-ui（未落盘）'),
 ('M41', '视频旧路径', '0x1010b48e4', 'Video 程序登记（DLC/Testing/... 同函数字符串）', '待查', '同上'),
 ('M42', '文字排版/字形准备', '0x1029a5840', '字形排版（旧称）；92 字节函数、无字符串', '待查', '旧规范 HUD-F-11（MSDF 6 页 2048²、7755 字形）；新分册未提'),
 ('M43', '小部件顶点/文字', '0x102982cd8', '小部件顶点与文字缓冲（旧称）', '待查', 'spec-ui 未落盘'),
 ('M44', '渲染线程/任务', '0x102983408', '渲染线程（旧称）', '待查', '流程分册只到尾段，未描述线程模型'),
 ('M45', '特效与精灵表解析', '0x10291ffbc', '特效/精灵表解析（旧称）', '待查', 'spec-fx 未落盘'),
 ('M46', '线框绘制真实入口', '0x102931194', 'HUD 线框批次的真正绘制（0x102931190/0x1029313c4 为桩）', '已覆盖', '流程分册 §2 M/O'),
 ('M47', 'HUD 尾段收尾', '0x102916350 / 0x102916240', '文字块落盘与收尾', '已覆盖', '流程分册 §3.10'),
 ('M48', '第二入口', '0x1035193d8', '另一渲染入口（字符串 g_Texture），调用方未定位', '未覆盖', '流程分册 §7 列为未解 1'),
 ('M49', '交换链重建失败路径', '流程分册 §7.7', '错误文案与恢复', '部分', '流程分册列为未解 7'),
 ('M50', '界面批次预备', '0x10290c570', '帧计数变化且 HUD 存在时同步上一帧缓冲写入量', '已覆盖', '流程分册 §2 ①'),
]
for mid, name, va, desc, st, note in MOD:
    add(item_id=mid, category='code_module', item=name, location=va, scale=desc,
        callers='', status=st, note=note)

# ---------------- 3. resource groups ----------------
RES = [
 ('R01', 'resources/_common/drs/graphics', '游戏世界精灵/地形/建筑的旧式资源集：sld 7,743 / slp 35 / smp 19 + graphics_x1/x2.txt 索引', '已覆盖', '世界分册 §5 精灵/地形；旧规范 ENG-11 格式串'),
 ('R02', 'resources/_common/drs/interface', '界面位图 134 bina + 170 slp', '待查', 'spec-ui 未落盘'),
 ('R03', 'resources/_common/drs/gamedata_x2', '随机地图/脚本模板（rms 180、inc 81、scx 50…）', '不适用', '非渲染（地图生成）'),
 ('R04', 'resources/_common/drs/small-trees', '小树替换精灵 104 sld', '待查', '世界分册未提'),
 ('R05', 'resources/_common/wpfg', '设置/大厅/发布页前端资源（2929 文件：png/xaml/dds/ttf/dx11/ps 等）', '待查', 'spec-ui 未落盘'),
 ('R06', 'resources/_common/particles', '粒子定义与图集（255 json + 135 png + 61 dds）', '部分', '旧规范 FX 183 份定义；世界分册只列 Particles shader；spec-fx 只涉世界入口批次，未涵盖粒子定义数据'),
 ('R07', 'resources/_common/terrain/textures', '地形纹理 85 dds（2x 目录）', '已覆盖', '世界分册 §5「地形 134 类型、85 张贴图」'),
 ('R08', 'resources/_common/terrain/water', '水体贴图 35（skydome 1–4、normal 0–3、seaFloor、waterSurface、hack_* 等）', '部分', '世界分册按水体类型描述；单文件未逐一列'),
 ('R09', 'resources/_common/terrain/masks', '地形遮罩 26 png', '已覆盖', '世界分册 §5 遮罩缓存 + TER-04..06'),
 ('R10', 'resources/_common/terrain/blends', '地形混合层 10 png（9 有效 + reserved）', '已覆盖', '世界分册 §5「9 张混合纹理（0..8）」'),
 ('R11', 'resources/_common/terrain/water_json/water_def.json', '21 组水体类型定义', '已覆盖', '世界分册 §5；§10.3 注明 Pompeii 另有独立一份'),
 ('R12', 'resources/_common/terrain/colorcorrection_json/colorcorrection.json', '19 套颜色校正预设（每套 43 字段）', '已覆盖', '世界分册 §5.3 / COL-16/22'),
 ('R13', 'resources/_common/dat', '数据目录 106 文件：JSON 83 + dat 10 + pal 7 + pbin 3 + txt 2 + col 1，含渲染相关数据表', '部分', '逐表见 R20–R36 与 data/resource-tree.tsv'),
 ('R14', 'resources/_common/palettes', '80：b_* 文明调色板 13、player color、n_*.palx 5、spritecolors(.json)、色觉辅助 4 套 conf 与 2 json', '部分', '世界分册 §5 只写水体/颜色预设；旧规范提到 spritecolors.json'),
 ('R15', 'resources/_common/cursors', '鼠标光标 60 .cur（32/48 px 两档）', '待查', 'spec-ui 未落盘；世界分册仅在归属表提 MouseIcon shader'),
 ('R16', 'resources/_common/fonts', '字体 51：combined 6 页 2048² MSDF 图集+.box+.txt、combined_sansserif 6 页、georgia_european、basic_bold_16.fnt、18 ttf', '部分', '旧规范 HUD-F-11 有字号与 combined 描述；新分册只有归属表提 font'),
 ('R17', 'resources/_common/movies', '影片 3：intro_feral.webm、aoeiide_titlevideo.{webm,wmv}', '待查', 'spec-ui 未落盘'),
 ('R18', 'resources/_common/campaign', '战役数据 145（json 91、aoe2campaign 42、gpv 11）', '不适用', '非渲染'),
 ('R19', 'resources/_common/shaders', '87 文件 / 46 个程序（见 SHADER-* 行）', '已覆盖', '见逐项；反射表 data/shader-reflection.tsv'),
 ('R20', 'resources/_common/dat/lightMaps.dat', '73,800 B：72 字节头 + 18 块 64×64 字节矩阵（值 0..16）', '待查', '世界分册 §10.4 COL-U-09 订正为「文件存在、加载入口未定位」；旧规范标未解'),
 ('R21', 'resources/_common/dat/FilterMaps.dat', '300,124 B 过滤图数据（名称未出现在二进制串表）', '未覆盖', '新/旧 SPEC 均未提；加载入口未定位'),
 ('R22', 'resources/_common/dat/PatternMasks.dat', '164,000 B 图案遮罩（未见二进制串）', '未覆盖', '同上'),
 ('R23', 'resources/_common/dat/LoQMaps.dat', '124,623 B 低质量/远景图数据（未见二进制串）', '未覆盖', '同上'),
 ('R24', 'resources/_common/dat/TileEdge.Dat', '209,287 B 瓦片边缘数据（二进制有该字面串 0x4214daf）', '未覆盖', '新/旧 SPEC 均未提'),
 ('R25', 'resources/_common/dat/BlkEdge.Dat', '84,471 B 方块边缘数据（未见二进制串）', '未覆盖', '同上'),
 ('R26', 'resources/_common/dat/blendomatic_x1.dat', '741,518 B 旧版混合数据（未见二进制串）', '未覆盖', '同上'),
 ('R27', 'resources/_common/dat/view_icm.dat', '327,680 B 视图/色彩管理数据（未见二进制串）', '未覆盖', '同上'),
 ('R28', 'resources/_common/dat/shadow.col', '1,167 B 阴影颜色（二进制有字面串 0x41bcb53）', '未覆盖', '世界分册占位写 g_ShadowColor 来自合成常量，未提该文件'),
 ('R29', 'resources/_common/dat/UiColors.txt', '3,524 B 界面配色（二进制有字面串 0x4188a8e）', '待查', 'spec-ui 未落盘'),
 ('R30', 'resources/_common/dat/STemplet.dat', '7,208 B 模板数据（未见二进制串）', '未覆盖', '未提'),
 ('R31', 'resources/_common/dat/InterfaceData.pbin / CampaignData.pbin / EntitlementData.pbin', '16 / 13,532 / 20,612 B 打包界面/战役/权益数据', '未覆盖', '未提'),
 ('R32', 'resources/_common/dat/pal_2..6.pal / clf_pal.pal', '7 个底色调色板', '未覆盖', '世界分册只引 presets JSON'),
 ('R33', 'resources/_common/dat/empires2_x2_p1.dat', '11.96 MB 主数据表（单位/科技/地形定义等）', '已覆盖', '世界分册 §5 引用地形条目；旧规范多处'),
 ('R34', 'resources/_common/dat/hotkeys.json / maps.json', '热键 490 KB、地图清单 128 KB', '不适用', '非渲染'),
 ('R35', 'resources/_common/dat/futuravailableunits.json 等', '未来可用单位表', '不适用', '非渲染'),
 ('R36', 'widgetui/*.json（根 132 json + 2 ps1）', '界面布局/控件定义（含 screenoptions.json 等 132 份）', '待查', 'spec-ui 未落盘；旧规范有 HUD-F 大量条目'),
 ('R37', 'widgetui/textures（7,397 文件，3,369 MiB）', '界面图集与散图：atlas 120、campaign 3050、ingame 2389、menu 1824、backgrounds 10 等', '待查', 'spec-ui 未落盘'),
 ('R38', 'widgetui/templates/textvoicechat.json', '1 个模板', '待查', 'spec-ui 未落盘'),
 ('R39', 'modes/Pompeii（3,350 文件，3,083 MiB）', 'Pompeii 模式独立资源：独立 water_def.json、colorcorrection.json、b_pompeii_*.pal、P_ColorCorrection.inc 等', '部分', '世界分册 §10.3 补充；mode 专属精灵量未逐项'),
 ('R40', 'wwise/*.pck（18 个，2,143 MiB）', '音频包（Base/Base.1、DLC1–4/7、DLCParis、Pompeii，各含 en 版）', '不适用', '声音线（本轮不在范围）'),
 ('R41', 'extras/soundtrack（42 mp3，269 MiB）', '原声带', '不适用', '非渲染'),
 ('R42', 'resources/en/campaign/movies（cm1..cm9 各 webm+wmv）、resources/*/ 其余语言资源（1,905 文件）', '战役影片、语言字符串', '待查', '影片播放归 spec-ui；非渲染部分不适用'),
 ('R43', 'Docs / SoftwareLicenses / certificates / Schema', '文档与许可（127 文件）', '不适用', '非渲染'),
 ('R44', 'resources/_common/ai（55）、xs（8）', 'AI 脚本与扩展脚本', '不适用', '非渲染'),
 ('R45', 'resources/_common/drs/graphics/graphics_x1.txt|graphics_x2.txt', '旧资源集索引表', '未覆盖', '未提'),
]
for rid, name, desc, st, note in RES:
    add(item_id=rid, category='resource', item=name, location=name, scale=desc, callers='', status=st, note=note)

# ---------------- 4. Round-2 re-judgement, 2026-12-29 06:57 ----------------
# spec-ui/FULL-UI-SPEC.md landed 06:36 (246 lines); world 3rd round added M28/M48 (06:38);
# flow §5.3 gave 0x1035193d8 full semantics. Re-judge the earlier 待查 rows and the
# rows whose notes said "spec-ui 未落盘".
OVR = {
 'SHADER-HUDStatusBars': ('已覆盖', '界面分册 §8 OV-02：血条叠加程序，顶点色直通（mov o0,v1），三段四顶点几何；世界分册归属表亦列'),
 'SHADER-MouseIcon': ('部分', '界面分册未提该程序；仅世界分册归属表列名'),
 'SHADER-font': ('部分', '界面分册 UI-13 给出文本测量/绘制链与 MSDF 图集；着色程序 font 的规则未写'),
 'SHADER-widgetui': ('部分', '界面分册 §5/§7 给出界面批次与控件绘制；widgetui 着色程序的规则未写（流程分册 §3.10 给批次）'),
 'SHADER-HUDIcons': ('未覆盖', '界面分册未提该程序（06:36 版 FULL-UI-SPEC 全文无 HUDIcons）'),
 'SHADER-HUDOverlayWires': ('未覆盖', '界面分册未提；世界分册归属表亦无'),
 'SHADER-HUDTerrainWires': ('未覆盖', '界面分册未提'),
 'SHADER-TerrainSelect': ('部分', '地形类；世界分册 §10.3 归属表列名，无规则'),
 'SHADER-TerrainSolidLayer': ('部分', '地形类；世界分册 §10.3 归属表列名，无规则'),
 'SHADER-TerrainWireframe': ('部分', '地形线框；世界分册 §10.3 归属表列名，无规则'),
 'SHADER-Video': ('未覆盖', '界面分册未含视频章节；属界面线待补'),
 'SHADER-VideoSubtitleElement': ('未覆盖', '界面分册未含视频章节'),
 'SHADER-VideoWebM': ('未覆盖', '界面分册未含视频章节'),
 'SHADER-mdsf_font': ('部分', '界面分册 UI-13 给文字绘制入口与 MSDF 图集规则；mdsf_font 程序名与常量未写'),
 'SHADER-mdsf_font_multiple': ('部分', '界面分册 UI-13 未写着色程序名与规则'),
 'M09': ('已覆盖', '流程分册 §6 已证为桩函数（ret，无行为）；世界分册归属表列'),
 'M19': ('部分', '世界分册 §10.3 归属表列地址一次，未展开登记常量'),
 'M25': ('部分', '世界分册按名归属（§10.3），未逐项展开 22 个程序名'),
 'M26': ('部分', '世界分册按阶段描述地形绘制；本函数地址未被引用'),
 'M27': ('部分', '世界分册 §5 描述水体；本函数地址未被引用'),
 'M28': ('已覆盖', '世界分册 §11.1 第三轮补录：输入结构、7 步生成流程（层遍历→逐格扫描→邻接掩码→记录→缓冲 TerrainBlendVB/IB）与未证语义边界'),
 'M29': ('已覆盖', '世界分册 §5.1/§4.3 引 0x102960114 并给光照贴图生成的数据流'),
 'M30': ('部分', '世界分册只列名（调试路径 TerrainLightmapDebug），无规则'),
 'M31': ('部分', '世界分册 §5 与旧 SP 规则；spec-fx §4/§6 给世界入口四遍提交与状态转发，未引本地址'),
 'M32': ('部分', 'spec-fx §4/§6 覆盖世界入口内提交链；本函数（Sprites 名称调用方）未被引；旧 SP 规则未重证'),
 'M33': ('部分', '世界分册 §5 列 Particles；spec-fx 给提交批次与状态转发；粒子公式沿用旧 FX 未重证'),
 'M34': ('部分', '世界分册 §5 列 ember；spec-fx 注 ember 衰减沿用旧 FX-11 未重证'),
 'M35': ('部分', '界面分册 §9 已引本函数：每帧 HUD 函数、44 组写入者候选；44 组语义未闭合'),
 'M36': ('部分', '流程分册 §3.1 有画质选项→渲染字段映射；本函数（选项表/配置装载）地址未引'),
 'M37': ('未覆盖', '界面分册未提；属设置读取（DisplayMode/Particles/HealthBarVisibility 等）'),
 'M38': ('部分', '界面分册 §5/§7 与流程分册 §3.10 给 widgetui 批次；本入口地址未引'),
 'M39': ('部分', '界面分册 UI-13 给文字测量/绘制链与字号换算；本入口地址未引'),
 'M40': ('未覆盖', '界面分册未含视频章节；属界面线待补'),
 'M41': ('未覆盖', '同上'),
 'M42': ('部分', '界面分册 UI-13 给文本链与字号换算（0x102a9e04c 等）；本地址未引'),
 'M43': ('未覆盖', '界面分册未提该函数与小部件缓冲；旧规范只给名称'),
 'M44': ('未覆盖', '流程分册只到呈现尾段，未描述渲染线程模型'),
 'M45': ('部分', 'spec-fx 承接旧 FX 规则；本解析函数地址未被引'),
 'M48': ('已覆盖', '流程分册 §5.3 给完整语义（世界开关与缓冲开关双关时的一帧纯 2D 合成），世界分册 §11.2 交叉引用'),
 'R02': ('未覆盖', '界面分册未清点 drs/interface（134 bina + 170 slp）；界面分册只清点 widgetui 资源'),
 'R04': ('未覆盖', '世界分册未提小树替换精灵（104 sld）'),
 'R05': ('部分', '界面分册 MEN-22 提到 XAML 模板与本机 PC 以 XAML 为准；wpfg 目录未清点'),
 'R06': ('部分', '旧规范 FX 183 份定义；世界分册只列 Particles 程序，spec-fx 只涉提交批次，未涵盖粒子定义数据'),
 'R08': ('部分', '世界分册按水体类型描述；单文件未逐一列'),
 'R13': ('部分', '逐表见 R20–R36 与 data/resource-tree.tsv'),
 'R14': ('部分', '世界分册 §5 只写水体/颜色预设；旧规范提到 spritecolors.json'),
 'R15': ('未覆盖', '界面分册未提鼠标光标资源（60 .cur）；MouseIcon 程序亦无规则'),
 'R16': ('部分', '界面分册 UI-13 给字号换算与中文字形 MSDF 图集（6 页 2048²、7755 字形）；FontIndex→字体文件绑定未闭合'),
 'R17': ('未覆盖', '界面分册未含视频/影片章节（3 个影片文件）'),
 'R36': ('已覆盖', '界面分册 UI-01..UI-05 全量清点：132 JSON、11,204 节点、35 Type、4,352 键、34 解析器；UI-06..UI-16 给布局/材质/文字/自绘规则'),
 'R37': ('部分', '界面分册 UI-01 只记 textures/ 目录与五类子目录名；未给贴图清点与规则'),
 'R38': ('部分', '界面分册 UI-01 只记该模板存在（TextVoiceChatPanel 6 节点见 UI-02）'),
 'R42': ('未覆盖', '界面分册未含影片章节；语言字符串类非渲染'),
}
for r in rows:
    if r['item_id'] in OVR:
        r['status'], r['note'] = OVR[r['item_id']]

# data-tables round (07:00): note the located reader for the four tables; status unchanged
# unless the spec now describes them.
DT = {
 'R29': ('未覆盖', '界面分册 §5 只写 widgetui/UIColors.json，未写本文件；已定位读取函数 0x102a41d8c（调用 0x102f4f590），151 色、硬编码颜色名，见 DATA-TABLES.md §2'),
 'R24': ('未覆盖', '已定位读取函数 0x1033134e4，由 HUD 对象构造器 0x103312f0c 唯一调用（与 STEMPLET 同处）；规则未写，见 DATA-TABLES.md §2'),
 'R30': ('未覆盖', '已定位读取函数 0x103313a48（17 个指针→全局 0x1059ef1d8），由 HUD 对象构造器 0x103312f0c 调用；语义未证，见 DATA-TABLES.md §2'),
 'R28': ('未覆盖', '已定位读取函数 0x102cf1020（256 个整数→256 字节表），经 0x1033713f8 调用；与世界分册 g_ShadowColor 的关系未证，见 DATA-TABLES.md §2'),
 'R31': ('未覆盖', '3 个读取函数与调用点已定位（FlatBuffers 类型，非渲染规则），见 DATA-TABLES.md §3'),
 'R21': ('未覆盖', '无文件名串（ASCII/UTF-16 均 0 次），加载入口未定位；字节线索见 DATA-TABLES.md §4'),
 'R22': ('未覆盖', '同 R21'),
 'R23': ('未覆盖', '同 R21'),
 'R25': ('未覆盖', '无文件名串；与 TileEdge 同构偏移表，见 DATA-TABLES.md §4'),
 'R26': ('未覆盖', '无文件名串；含 4×4 权重矩阵，见 DATA-TABLES.md §4'),
 'R27': ('未覆盖', '无文件名串；平滑字节表，见 DATA-TABLES.md §4'),
}
for r in rows:
    if r['item_id'] in DT:
        r['status'], r['note'] = DT[r['item_id']]

out = os.path.join(ROOT, 'COVERAGE.csv')
cols = ['item_id', 'category', 'item', 'location', 'scale', 'callers', 'status', 'note']
with open(out, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    for r in rows:
        w.writerow({c: r.get(c, '') for c in cols})
cnt = collections.Counter(r.get('status', '') for r in rows)
cat = collections.Counter((r.get('category'), r.get('status')) for r in rows)
print('rows', len(rows), dict(cnt))
for k, v in sorted(cat.items()):
    print(k, v)
