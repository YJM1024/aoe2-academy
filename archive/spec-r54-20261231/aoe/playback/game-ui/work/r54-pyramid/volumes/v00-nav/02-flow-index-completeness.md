<!-- r54:nav:start -->
# 流程索引、完整性核对、更正与边界速览

> r54 金字塔篇文件 · **V00-C02** · 所属卷：[V00　导航与卷首](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L60–L152（93 行） |
| 原文字节 | 10,814 |
| 本篇原文 sha256 | `a743c55835cf1810c01dc6414cd44b1e4763e2f8ecee4678f32c5672cec9b88d` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V00-C01](01-frontmatter-reading.md) · 下一篇：[V00-C03](03-rule-index.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L60　流程索引：一帧各阶段挂接的分册与编号
- L89　完整性核对（底账统计）
- L104　仍未覆盖（逐项，来自底账）
- L110　部分覆盖（逐项，来自底账）
- L115　待查（逐项，来自底账）
- L118　底账时点说明（重要）
- L124　更正与边界速览（导航；原文见各分册更正节）

<!-- r54:nav:end -->
<!-- r54:src:start -->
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


## 完整性核对（底账统计）

本节数据直接读自 `r52/spec-inventory/COVERAGE.csv`（144 项：代码模块 53、着色程序 46 对 87 文件、资源组 45；底账时间 12-29 10:08），
数值可随底账更新而变；逐项判定依据见 P11《全量清单》。口径：已覆盖 = 给出可复核规则或明确归属；部分 = 只提到名称、归属或阶段，未给出可执行规则；待查 = 方向已知但无落盘规则；未覆盖 = 草稿未提到或只出现名称；不适用 = 与画面渲染无关。

| 类别 | 已覆盖 | 部分 | 待查 | 未覆盖 | 不适用 | 合计 |
|---|---|---|---|---|---|---|
| 代码模块 | 40 | 9 | 0 | 3 | 1 | 53 |
| 着色程序 | 39 | 0 | 0 | 7 | 0 | 46 |
| 资源组 | 16 | 19 | 0 | 1 | 9 | 45 |
| 合计 | 95 | 28 | 0 | 11 | 10 | 144 |

本版底账相对上一版重判 46 项（`prev_status` 列）：部分→已覆盖 17；未覆盖→已覆盖 12；未覆盖→部分 11；(新增)→已覆盖 3；未覆盖→不适用 2；待查→部分 1


### 仍未覆盖（逐项，来自底账）

- **代码模块（3）**：`设置读取`、`小部件顶点/文字`、`渲染线程/任务`
- **着色程序（7）**：`ImGui_SLD`、`ImGui_SMX`、`TestPositionColorRot`、`TestPositionUv`、`TransformPCT`、`TriangleTest`、`colorPT`
- **资源组（1）**：`resources/_common/dat/pal_2..6.pal / clf_pal.pal`

### 部分覆盖（逐项，来自底账）

- **代码模块（9）**：`3D 水面绘制`、`光照贴图调试绘制`、`精灵覆盖层/线框提交`、`火星绘制`、`HUD 顶点/文字批次`、`选项解析与配置装载`、`文字排版/字形准备`、`特效与精灵表解析`、`交换链重建失败路径`
- **资源组（19）**：`resources/_common/drs/interface`、`resources/_common/drs/small-trees`、`resources/_common/particles`、`resources/_common/terrain/water`、`resources/_common/dat`、`resources/_common/palettes`、`resources/_common/fonts`、`resources/_common/movies`、`resources/_common/dat/lightMaps.dat`、`resources/_common/dat/FilterMaps.dat`、`resources/_common/dat/PatternMasks.dat`、`resources/_common/dat/LoQMaps.dat`、`resources/_common/dat/BlkEdge.Dat`、`resources/_common/dat/blendomatic_x1.dat`、`resources/_common/dat/view_icm.dat`、`resources/_common/dat/shadow.col`、`widgetui/templates/textvoicechat.json`、`modes/Pompeii（3,350 文件，3,083 MiB）`、`resources/en/campaign/movies（cm1..cm9 各 webm+wmv）、resources/*/ 其余语言资源（1,905 文件）`

### 待查（逐项，来自底账）


### 底账时点说明（重要）

- 底账（P11）文件时间 12-29 10:11；逐项状态来自 COVERAGE.csv（文件时间 12-29 10:08）。
- 底账重判判断：底账已按第三轮最新分册重判（INVENTORY.md 标题「第三轮重判版」，COVERAGE.csv 新增 prev_status 列与 M51–M53 三条；旧版备份在 `spec-inventory/data/`），逐项状态按最新分册判读。
- 判读基准漂移：底账判读所用指纹（`spec-inventory/data/baseline-docs-r53.txt`）与当前盘上分册相比，`world-next/WORLD-RENDER-SPEC.md`（现 10:13 版，指纹与底账判读时不同）。其余分册未动。世界分册此次变更仅 §12.3 两句位置更正（graphics_x1/x2.txt 实位于 `resources/_common/drs/`）与文末更正记录，不改变任何覆盖判定；界面、流程、后端、数据表、声音、状态、spec-fx 与底账指纹一致。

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


<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V00-C01](01-frontmatter-reading.md) · 下一篇：[V00-C03](03-rule-index.md)
<!-- r54:nav:end -->
