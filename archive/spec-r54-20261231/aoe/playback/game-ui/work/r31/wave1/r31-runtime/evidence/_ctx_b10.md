[assistant • bash]
{"description":"Read outline continuation and RUNTIME probe notes","command":"cd /Users/yangjunmin/dsh-workspaces/aoe/work/p1-spec/p1-overlays; sed -n 1,80p CONTINUATION.md | cut -c1-700; echo ====; sed -n 30,80p RUNTIME-PROBES.md | cut -c1-500"}

[tool • bash]
<acp tokens="4.2K" type="bash" time="2026-12-26 23:30:33">m00288</acp>
# 第一轮续作（第二轮）· 各缺口补齐进展

> 日期：2026-12-26（CST）· 轨道 `p1-overlays` · 追加记录，第一轮 SPEC.md 与已冻结证据保持不变。

## 1. 原版血条绘制函数与取色表 —— 已定位（程序证实）

### 1.1 提交函数 `SubmitStatusBar` 0x1029145c4（82 条指令，已归档 `evidence/disasm/orig_SubmitStatusBar_1029145c4.asm`）

- 参数：x0=HUD 状态对象（全局 `[0x105695000+0xe38]`），w1/w2/w3=三个颜色索引（高 8 位可携带「原样保留」标志 0x80000000，为 0 时补 `0xFF000000`），s0..s5=六个浮点：`x, y, width, height, borderThickness, hpRatio`。
- **着色程序不参与任何几何**：`HUDStatusBars_ps` 为 `mov o0,v1`，`HUDStatusBars_vs` 为 `mad o0 = v0*cb0 + (-1,1,0,1)`、`o1=v1`，所以条的全部形状与颜色在 CPU 顶点里。
- **三段四顶点**（共 12 顶点，每顶点 16 B = x,y,0,color）：先画外框四边形 `(x,y)–(x+w,y+h)`，颜色取 w3 的索引；再画内芯（四周各内缩 borderThickness），颜色取 w1 的索引；最后画收益/生命段：`x` 到 `x + border + hpRatio*(w − 2*border)`，颜色取 w2 的索引。坐标/厚度/宽高在函数内统一乘 2（`fadd s6,s0,s0` 等），说明调用方传的是半分辨率单位。
- 顶点池：`[hud+0x1a0]`（`0x102912148` 中创建，`StatusBarVerts`，0x4000 条 ×16 B = 0x10000 级），已用计数 `[hud+0x198]`，上限 `0x3ff4`；缓冲对象 `[hud+0x1a8]`、索引 `StatusBarIndices` → `[hud+0x1b0]`。
- **取色表**：`x8=[0x105695000+0xe20]; x8=[x8+0x318]; x12=x8+0xc; color=u32[x12+4*(index&0xff)]`。即一张 256 项的运行时颜色表，索引来自实体颜色字段。该表从哪份文件生成本轮未追（文件格式可能是 spritecolors 或 UIColors 的合成表）。

### 1.2 逐实体血条绘制函数 0x1030cae38（448 条，`evidence/disasm/orig_HealthBarDraw_1030cae38.asm`；调用者只有 0x1030cab38）

- 入口 x0=实体叠加记录（`x19`），x1/x2（`w20/w21`）= 屏幕偏移；`[x19+0x10]` 是实体对象，`[x8+0x20]` 是类型 ID。
- **过滤分支**（程序证实）：类型 0xB(11) 与 0x25(37) 直接跳过；`[x19+0xf]==0x50`（建筑类）且 `[x19+0x7b8]` 非空跳过；`[x8+0xfc] & 2` 且 `[x8+0xf9]==0` 跳过。
- 关系分类 `0x10340e098`→`0x10340e100`（返回 `0..3` 与 `0xF` 哨兵；读 `[x19+0x158]`、`[x19+0x15c]` 两个 int，与 `[x8+0x89]/[x8+0x8b]` 标志、`[x10+0x30]`/`[x10+0x34]` 等比较）——调用者按返回值分流，`0xF` 视为不显示。**这应是「己方/盟友/敌方/中立」判定，枚举值含义未逐条钉死，属待验证。**
- **显示开关**分发到全局设置对象 `[0x105708000+0x280]`；`0x102cabff4 = ldrb w0,[x0,#0xb2c]` 读到设置对象里的一个 0..3 字节；在血条函数里 `cmp w0,#3` 用于切换实体矩形的两组字段偏移：等于 3 时用 `[x8+0x5c]/[x8+0x54]/[x8+0x58]`，否则用 `[x8+0x108]/[x8+0x100]/[x8+0x104]`（两套矩形，具体哪套对应「经典/始终」待与设置枚举对齐，**属推断**）。另 `0x102cabf58` 取 `[x0+0xa10]`→`[x0+0x16c]` 界面放大系数（`s14`）。
- **缩放**：`0x102ca1954` 返回界面缩放 `s`（读 `[x0+0xaa8]`、`[0x105708000+0x280]` 的 `[+0xaac]`，做 `(1.25−s)*...` 与 `1.5` 插值），`0x102ca2680` 返回 1 或 2；函数组合得 `u = 2.5−s13`，最终固定点 `w24 = fcvtzs(scale, #5)`（×32）与 `w8 = fcvtzs(scale, #2)`（×4），即条高、内芯宽以 1/32 像素单位表示。
- **投影** `0x102fb16a4`（`proj(worldX, worldY, scale, outX, outY, screenOffX, screenOffY)`）：`outX = screenOffX + (int)((v0+v1)*p[0xb5c])`，`outY = screenOffY + (int)((v1+1−v0−v2)*p[0xb58])`。条在 CPU 上按世界坐标投影后居中（`w9 = w20 − ((w24+sign)>>1)`）。
- **颜色**：填充/主色 `0x10340b3fc = ldr w0,[x0,#0x638]`；底槽/次色 `0x10340b404 = ldr w0,[x0,#0x63c]`；调用时 `orr w1,w20,#0x80000000; orr w2,w0,#0x80000000; w3=0x80000000`（外框透明）。若 `[x19+0x1c0]` 为负，填充索引改走 `0x10340cd158`。**实体颜色索引的来源**：setter `0x10340b2a4` 写 `[+0x638]`、`[+0x63c]`、`[+0x640]`，读取设置键 `0x49`(73) 与 `0x3c`(60)、开关 `[+0x630]`、玩家号 `[+0x1e0]`；用了常量表 `0x104654590`/`0x1046545d0`/`0x104654610`/`0x104654650`（16 dword 一棵，经指针表 `0x104a0b590` 选）与字节 `0x104d38000+0x163/0x164`。表 0x104654590 的 16 个值是 `255,20,36,241,243,251,252,13,85,255,13,255,255,255,255,255` —— 数值范围 0..255，含义是**颜色索引**（进 256 项颜色表），不是颜色值——**属推断**（取值分布像索引）。
- **第二条叠加条（受击闪条）** 在 `0x1030cb500` 再调一次 SubmitStatusBar：条件 `ldrsb [x19+0x198] > −1` 且 `w27` 非零；颜色 w1=字节 `0x104d38000+0x160`、w2=0x80000082、w3=0x80000000；`v5` 取 `[x19+0x198]` 低 8 位 × `0.01`（`0x3c23d70a`），几何宽度为从条右端附近起的宽段，y 偏移固定 +0xF。**结论：`[x19+0x198]` 是 0..100 的「受伤闪条」百分比，不是血量。**（原函数只读 `ldrsb`）触发条件与刷新时机未追。

### 1.3 调用链
`0x1030ca7b0`（逐实体叠加，设全局 `[0x105695000+0xe58/+0xe5c]`）→ `0x1030cab38: bl 0x1030cae38`；之后 `bl 0x1030cb53c`。`0x1030ca7b0` 的调用者：0x1030aeb9c、0x1030ff880。

### 1.4 HealthBarVisibility 设置值的读写
- 写入/回写点：`0x103533a20` 调 `0x102cb0268`（`strb w1,[x0,#0xb2c]`），把模式映射成 `mode3→0, mode2→3, 其余→2`——这是内部枚举与设置枚举的换算，不是显示逻辑。
- 设置文件的读取/写回在 `0x1029e61d0`、`0x1029e4fb0`、`0x1029e6af0`、`0x1029e6aa4`（`.plist` 序列化路径，不是运行时内存读取）；运行期读取就是 `0x102cabff4`。
- 方案：规范应把「显示条件」从单条 `selected || hp<mh` 改为（设置模式, 敌我关系, 是否选中, 是否受伤, 受伤闪条计时）五输入，具体每模式对每种关系返回何值需把 `0x1030cae38` 后半段（`w22/w26/w27/w28`）逐条读完。

## 2. occlusion_mode 与描边触发 —— 仍为最大缺口

- 本轮确认：`OUTLINE_STATE` 是 `RGE_Sprites::draw` 与 `RGE_Sprites::cacheOutlineState` 的**形参**（RTTI 签名 `drawEsffftssssPK15RGE_Color_Tablebbb13OUTLINE_STATE`，位于 0x4fde978；`cacheOutlineStateE13OUTLINE_STATE` 0x4e534ee、0x4f6302d；`RGE_Sprite::cacheOcclusionEbb` 与 `SetOcclusionEbb`）。即描边是**每次精灵绘制传入/缓存的状态**，不是全局开关。
- 两个 setter 名 `SetOutlineState` / `GetOutlineState` 只在 RTTI 名段出现，无导出符号、无指针引用；原版可执行文件是剥离符号的，函数体只能靠调用点找——本轮未找到调用者（`bl` 目标表里也没有任何符号可对应）。
- 二进制中**没有** `occlusion_mode` 字面串（DAT 字段靠偏移访问）；也未找到读该字段的指令。**DAT 的 `occlusion_mode` 取值语义仍未证实**（多值 0/1/2/3/6/10/11，常见建筑 6、TC 2、磨坊 3、伐木场 0、树 10）。
- 已排除：`OUTLINE_STATE` 不是全局单一开关，不能推出「有描边=开启」。

## 3. damage 强度来源 —— 未找到

- 原版精灵顶点 `v2.x` 的 damage 强度写入者仍未定位。二进制里与 `damage` 相关的串大量是平衡/统计/AI 文本，无 `damage_strength` 之类字段名。
- 唯一可提的线索：受击闪条 `[x19+0x198]`（0..100，见 §1.2）与血量同源显示，但它写的是状态条而不是精灵顶点。
- 结论：**待验证（未解决）**。

## 4. 标记类（射程圈/集结点/攻击/移动）
- CA 的 `GatherPointDrawer::Draw`（0x1801ef050，`evidence/native/CA_GatherPointDrawer_1801ef050.disasm.txt`）：读 `[rcx+0x30]` 集结点数据、建 D2D1 PathGeometry，用 `D2D1::ColorF::LightCyan` 玩家色画刷。几何在 `0x1801eecd0`（未反汇编）。
- CA 的 `RangeCircleDrawer`（0x1801f1250–0x1801f2b28，1500 条，`evidence/native/CA_RangeCircleDrawer_1801f1250.disasm.txt`）：建 GeometryGroup（ANIMATE/ALTERNATE）、两圈 min/max 半径，读 `[r13+0x10]`→`0x1801382f0` 取视图，半径 = 视图值 × 常数 → 加倍，径向渐变画刷、LightCyan。
- 原版对应函数 `DoDrawRangeIndicator`、`SetGatherPointForSelected` 仅有 RTTI 名，未落到函数体。
- 结论：**CA 结构参照已有，原版几何与触发仍未恢复**。

## 5. 原版 overlay 合成路径
- 沿用 p1-engine 结论：界面与覆盖层尾段在 `0x102915eb4 → 0x102916350 → 0x102916240 → 0x10343753c → 0x103434b6c`，状态条初始化 `0x102912148` 创建 `HUDStatusBars`、`HUDOverlayWires`、`HUDTerrainWires` 等缓冲。
- 本轮新增：血条是 CPU 把屏幕空间顶点写进顶点池 `StatusBarVerts` 后统一提交，不使用精灵/D2D 路径；与 CA 用 D2D1 画刷的路径不同。**逐条调用点与绑定顺序未逐条读完**，仍属待补。

## 6. 与网页当前实现的对照（只列结论，不做改动）
- 血条规则：网页 `selected || hp<mh` 缺「设置模式 / 敌我关系 / 受伤闪条」三输入。
- 血条几何：网页硬编码 32×7 / 2px / 28×3 无原版依据；原版为「外框 + 内缩内芯 + 按比例填充」三段顶点，尺寸由界面缩放与 1/32 固定点公式算出，颜色为 256 项运行时色表的索引（索引来自实体颜色字段）。
- 描边、受损强度、射程圈、集结点：无原版触发或几何依据，仍待验证。

## 7. 着色器两端差异的核对（回应 p1-tools 通报）

- `HUDCircles_vs/ps`（仅 Windows 有两份，Mac 安装没有）：输入为 POSITION、TEXCOORD、COLOR、TEXCOORD1、TEXCOORD2；ps 以距离场方式画圆（`add r0.y, r0.y, -1.0` 后与内半径比较）。它是**圆形控件着色程序**，与状态条（`HUDStatusBars`）无关，也不参与世界血条/遮挡描边/受损层。Mac 端无该文件，`HUDCircles` 字符串在两端可执行文件里都不存在（可能由数据侧按名加载）；对血条与描边规则无影响。
- `HUDStatusBars_vs`（Mac 900 B / Windows 968 B）：两端同为 vs_4_0，输出仅差在位置常量补 1 的写法（Mac 用 v0.xyzw 直接 mad，Windows 取 xyz 再补 w=1）。对顶点色直通的结论无实质改变；血条几何仍在 CPU 顶点里。
- 结论：两端差异不影响本线已有规则，仅记录在案。
====
- 每次实验只改一个变量（选中 / 遮挡 / 类型 / 设置模式），每项至少两个相反条件的对照。
- 记录原始值，不在记录阶段写结论；判定按第 3 节标准执行。
- 不改变游戏安装目录与存档；探针只读取内存与寄存器，不对内存写入（除调试器自身的断点指令）。

---

## 1. 探针 P1 · 描边触发（`OUTLINE_STATE` 与 `v3.y`）

### 1.1 要回答的问题

1. `RGE_Sprites::draw` 的形参 `OUTLINE_STATE` 由谁传入、值是什么、值域有哪几种。
2. `OUTLINE_STATE` 如何变成顶点属性 `v3.y`（着色器里 `passID==2` 的门控：`v3.y==0`，或 `v3.y==3` 且 `code!=3`）。
3. 它与 DAT 的 `occlusion_mode`（取值 0/1/2/3/6/10/11）以及「是否被树/建筑/友军遮挡」的对应关系。

### 1.2 待断地址（先定位，再设断）

| 编号 | 目标 | 定位方法 | 断点与读取内容 |
|---|---|---|---|
| P1-A | `RGE_Sprites::draw` 入口 | **待定位**。用签名串 `drawEsffftssssPK15RGE_Color_Tablebbb13OUTLINE_STATE`（文件偏移约 `0x4fde978`）找其 RTTI/名称引用；或对 `cacheOutlineStateE13OUTLINE_STATE`（文件偏移 `82130139`）做调用点回溯，从缓存函数反推 `draw` 入口 | 入口下断；按签名参数：整型/指针走 `x0..x7`，浮点走 `s0..s7`，超出在调用者栈上。至少读 `x0`（this）、`x1`、`x2`、`x3`，`s0..s3`，以及 `[sp, #0x0..0x20]` 的 64 字节（按值传入的 `OUTLINE_STATE` 结构，约 13 字节 + 填充）。`OUTLINE_STATE` 的 13 字节原始值全部记录，不解读 |
| P1-B | `cacheOutlineState` 入口 | **待定位**（同上符号，或由 P1-A 函数体内的 `bl` 目标反查） | 断在同一帧内先于 `draw` 触发；读同一个 `OUTLINE_STATE` 值，确认缓存前后是否一致 |
| P1-C | 设置读取 | **已定位**：函数 `0x102cabf54`（`M`）、`0x102cabfbc`（`SET+0xa88` 的 22 值开关） | 在返回处读 `x0`；同时在任意时刻直接读 `[SET+0xb2c]` 与 `[SET+0xa88]` 并记录 |
| P1-D | 关系判定 | **已定位**：`0x10340e098` | 入口读 `x0`（世界）、`x1`（实体）；在返回处读 `x0`（`0..3`、`0xF`、`0x80`） |
| P1-E | 实体状态位 | **已定位**：`0x1030cae38` 入口 | 读 `x0`（实体叠加记录）；`[x0+0x14c]` 字节位域、`[x0+0xf]` 类目码、`[[x0+0x10]+0x20]` 类型 ID、`[x0+0x164]` 状态码。作为「该实体当时被游戏认为处于什么状态」的旁证 |

### 1.3 触发时机

进入一局录像回放（不操作游戏逻辑，只做观察）后，按下列对照成对采样，每对之间只差一个变量：

1. **选中/未选中**：同一单位先不选，再选中。
2. **遮挡/未遮挡**：把同一个单位分别置于树后、建筑后（被遮挡）与开阔地（无遮挡）。
3. **类型（ occlusion_mode ）**：分别格选 `occlusion_mode` 已知的代表实体——兵营（6）、磨坊（3）、城镇中心（2）、攻城厂（1）、伐木场（0）、树（10）。
4. **敌我**：己方 / 盟友 / 敌方同类单位。
5. **设置**：把「生命值条」从默认依次切到经典、始终启用，重复第 2 步一次，观察 `OUTLINE_STATE` 是否受设置影响。
6. **受击**：让一个单位受击前后各采一帧，与血条受伤窗口（`[x19+0x250/0x254]`）时刻对照。

每条记录：时间、类型 ID、`occlusion_mode`、是否选中、是否被遮挡、`[x0+0x14c]`、关系判定返回值、`SET+0xb2c`、`OUTLINE_STATE` 13 字节原值、`v3.y` 实测值。

`v3.y` 的读法：在 P1-A 命中后沿同一帧到顶点缓冲（若一时不好取，先只记录 `OUTLINE_STATE`，`v3.y` 由着色器输入布局的语义反推，或抓帧看）。

### 1.4 预期观测与判定

| 观测 | 判定 |
|---|---|
| `OUTLINE_STATE` 的值在「被遮挡 → 无遮挡」之间翻转（或从放行值变为不放行值），且值域与门控（0 / 3）吻合 | 触发就是该状态：下一步在该状态的**赋值处**下硬件断点，追它由 `occlusion_mode` 或遮挡检测算出 |
| `OUTLINE_STATE` 在所有条件下恒定不变 | 触发不在此参数，而在更早的批次选择（例如是否提交 `passID==2` 的 draw call）。改断到「提交/绑定 passID 的调用」或「按 passID 分支的渲染循环」 |
| `occlusion_mode=0` 的实体（伐木场、农田）从不出现放行值，而 6/10 等出现 | 支持「`occlusion_mode` 控制描边」的假设，但只支持「有/无」，还需把 1/2/3/6/10/11 的值与状态逐一对应才能定语义 |
| `OUTLINE_STATE` 随「选中」变化 | 选中态直接进入描边状态，需与 CA 的 SelectionOutline 区分开（CA 不等于原版） |
| 值域出现 0/3 以外的值 | 记录该值并回到 `cacheOutlineState` 看转换规则；不得凭命名推断其含义 |

---



[assistant • bash]
{"description":"Read COVERAGE section 2 unresolved summary","command":"cd /Users/yangjunmin/dsh-workspaces/aoe; sed -n 20,56p work/p1-spec/p1-arch/integration/COVERAGE.md | cut -c1-1200"}

[tool • bash]
<acp tokens="1.6K" type="bash" time="2026-12-26 23:30:39">m00290</acp>
| p1-state | 33 | SPEC-FINAL.md |
| p1-sfx | 31 | SPEC.md + CONTINUATION.md + THIRD.md + VARIANT-ARBITRATION.md |
| p1-music | 19 | SPEC-FINAL.md |
| p1-voice | 19 | SPEC.md + THIRD.md |

**合计**：351 条规则编号条目（按终版文件扫描规则前缀编号去重；含修订编号与分节内的编号，不含未解项编号），覆盖 15 条分析轨道 + 1 条工具轨（p1-tools 不产规范条目）。

## 二、逐轨未解项与仍需运行期取证的关键项

| 轨道 | 未解项摘要 | 需运行期取证/补完的关键项 |
| --- | --- | --- |
| p1-camera | 4 项（终版残留未解）：VIEWLOCK→写入链最后一步、缩放倍率默认值、可见格范围精确式、哨兵清历史的释义；另 3 条待验证 | VIEWLOCK 解析→相机写入者；缩放倍率默认值；视野范围换算公式 |
| p1-terrain | U1–U7：shape 核、贴图相位/mip、blend_type→九表、混合 id、掩码 +0x18、九子顶点 UV、图外区域 | 地形类型→混合 id；贴图相位；九子顶点 UV |
| p1-sprites | 12 项：4 项核心 U-A~U-D + R3-U-01/02 + U-03/04/05/08/09/10（另 HDN 调色板表）。四项核心为运行期状态取证 | 四支 pass 混合/深度状态；阴影写入端混合；damage 强度写入者；火焰 flag |
| p1-color | 5 项：COL-U-01、02、07、08、09（交换链像素格式、界面 1.00 对应浮点值、颜色预设选择规则、16 路权重公式已由 COL-30 闭合（144/144 仿真一致），剩余为编号→地形名对应、输出标量下游读取者等语义；lightMaps.dat 用途） | 交换链像素格式；预设选择规则；编号→地形名对应；输出标量下游读取者 |
| p1-fog | 6 项仍开放（U-1、2、7、8、9、10）；U-3、U-4/5/6 已闭合（9 权重卷积、实体雾中控制骨架、噪声结构、跨平台着色器） | 调色表运行期值；9 权重数组初始化值；小地图迷雾 |
| p1-fx | 终版列 FX-U-01、02、03、04、04b、05、06、07（8 项）：生成触发方、混合/深度状态、雾中规则等 | 混合/深度模板状态；雾中可见性触发；Spawn 触发方 |
| p1-overlays | 5 项未解：描边触发（OUTLINE_STATE 调用者）、受损强度写入者、射程圈/集结点/选中轮廓几何、M 取值与下拉文本、256 色表来源 | 描边触发门控；受损强度写入者；射程圈/集结点几何 |
| p1-hud | 15 条未解（HUD-F §3）：分数榜 s9/玩家色/图标替换/玩家数上限、记录表内边距、时代盾拼接点、回放按钮时机等 | 玩家上限与配色取值；s9 赋值处；记录表内边距；回放按钮时机 |
| p1-menus | 终版以「未定」段列约 9 项：CA 旁观显示条件、状态字段业务名、时间表采样步长与统计链写入方、统计总览五桶与汇总取值器、研究分母完整谓词、热键页坐标与 1080p 实拍复核 | 统计总览五桶与汇总取值器；时间表采样/写入方；热键页坐标 |
| p1-controls | 9 项未解（U-1..U-9）：队列滚动偏移、可见格数判据、按钮反馈时序等 | 队列滚动与可见格判据；按钮按下/悬停状态到素材的映射 |
| p1-engine | 未解 U-01/02/03/05/08/10/11/12（U-06、U-09 已解；U-04 收窄为着色器基名加载） | 渲染入口调用顺序与全局状态初值 |
| p1-state | 4 项未解：状态帧调度与 patch 写入口、暂停帧流、reversepatch 触发、facet 角度 | 状态帧调度；暂停帧流；facet 角度枚举 |
| p1-sfx | 7 项未解（SPEC §8）：实体触发时刻/节流并发、flags 位、RNG 种子、3D 衰减、文明字段偏移等；变体抽取已由仲裁确定（同一函数 0x10320cbb0：一次随机、先按上下文索引分组累加、未命中续通用列表、同一累计和连续累加；偶数项不跳过；分组=文明未证；返回码 0=选到、1=不发声、2=回退旧路径） | 音效触发时机；节流并发；RNG 种子 |
| p1-music | 7 项 MUS-U-01..07：状态切换调用栈与时机、重复引用计数、外部源数据、同号总线、环境声叠加、同号状态容器、滑块回调分派 | 状态切换调用栈与时机；九个外部源真实音频数据；环境声是否叠加 |
| p1-voice | 5 项（§9.2）：选中语音调用点、动态键 0x1034d0e4c、距离衰减数值/优先级、+0x70 字节语义与分组派生、类别默认表含义等；变体抽取已与 p1-sfx 仲裁统一 | 选中语音调用点；动态键来源；距离衰减数值 |

## 三、说明与边界

- 等级统计来自合并脚本对每条规则「等级」字段的归一化；「未标等级」「等级措辞不在词表内」等告警见 `merged/WARNINGS.md`，告警只提示、不阻断合并。
- 分节条目（`-S` 编号）是终版仍以分节散文/表格承载规则的轨道产物，待作者在后续版本补全编号与字段；其已证实结论在正文中，统计时计入「待验证/未解」的仅是从标题提取到等级的条目，可能低估。
- 已证实等级只表示静态证据可复核，不等于已通过验收；实现状态为作者自述，见 `merged/TRACE.md`。
- 未解项一律不得用对拍、试值、拟合替代（见总体原则）。

## 四、第一阶段收束数字（2026-12-26 20:21，含 COL-30 增量）
- 已交稿 15/15 条分析轨道；规则编号条目（按前缀去重扫描）**351** 条（p1-color 30）；脚本解析（旧格式）编号规则 133 + 分节条目 107；告警 **110** 条（不阻断）；开放未解项约 **105** 项（逐轨口径见第二节，部分为同一事项多编号，直接累加）。
- 本表为第一阶段收束版；后续各轨修订后重跑 `build_canonical.mjs` → `merge_specs.mjs` → `trace_matrix.mjs` → `coverage.mjs` 即更新。


[assistant • bash]
{"description":"Look for RGE_Sprites::draw in sprites evidence","command":"cd /Users/yangjunmin/dsh-workspaces/aoe/work/p1-spec/p1-sprites; ls; ls evidence | head -30; grep -rln \"Sprites::draw\\|RGE_Sprites\" evidence 2>/dev/null | head; echo ---; grep -rn \"drawEsffft\\|0x102957004\\|cacheOutline\" *.md | head -10 | cut -c1-300"}

[tool • bash]
<acp tokens="466" type="bash" time="2026-12-26 23:30:43">m00292</acp>
CONTINUATION.md
MANIFEST-SHA256.txt
RUNTIME-PROBES.md
SPEC-FINAL.md
SPEC.md
SUMMARY.md
THIRD.md
evidence
tools
data
palette
round2
round3
shader
summaries
---
RUNTIME-PROBES.md:23:3. 可用的锚点调用（静态已确认）：世界渲染入口 `0x102957910`、逐层设常量 `0x102957e94`、绘制循环 `0x102957004`。在 `0x102957e94` 入口断下可确认当前是哪个 pass（读常量缓冲中的 pass 编号），在绘制调用返回后查看目标状态。
RUNTIME-PROBES.md:50:1. 在渲染循环 `0x102957004` 内，按调用参数识别阴影 pass（设常量函数 `0x102957e94` 写入的 pass 编号对应阴影分支；目标表面为 A8_UNORM、与屏幕同尺寸、非 sRGB——该表面指针在全局渲染对象构造期创建，字段见 `THIRD.md`）。
RUNTIME-PROBES.md:79:1. 在顶点缓冲组装层找写入者：已知 `0x102957004` 循环是逐层绘制循环，其上一层为精灵四边形与顶点数据生成。对「写 POSITION / COLOR0 / COLOR1 / TEXCOORD 数组的代码」下读断点；候选判别依据：该函数被 `0x102957004` 或其上游调用、每条顶点 4 个、结构含 4 个 float 颜色分量。
SPEC-FINAL.md:113:| U-C（原 R2-U-04 / T-04 / 首轮 U-07） | `COLOR1.x`（damage 强度）由哪个状态字段、何时置位；写该顶点属性的提交函数未定位 | SLD 受损层何时显示、变暗多少 | 定位精灵顶点缓冲组装者（写 POSITION/COLOR/TEXCOORD 的代码）；`0x102957004` 循环的上一层。见 `RUNTIME-PROBES.md` P-3 |
THIRD.md:31:- T-04：定位精灵顶点缓冲组装者（写 POSITION/COLOR/TEXCOORD 的代码）；`0x102957004` 所在循环的上一层。


[assistant • bash]
{"description":"Inspect disassembly helper scripts","command":"cd /Users/yangjunmin/dsh-workspaces/aoe; cat work/p1-spec/p1-overlays/scripts/macho_dis.py | head -60; echo ====; cat playback/game-ui/work/r31/wave1/r31-runtime/evidence/scan_imm.py"}

[tool • bash]
<acp tokens="661" type="bash" time="2026-12-26 23:30:51">m00295</acp>
#!/usr/bin/env python3
"""Disassemble the Mac AoE2DE arm64 binary at given VA (file offset = VA-0x100000000).
Usage: mac_dis.py VA [n_insns]
"""
import sys, os
sys.path.insert(0, '/private/tmp/pycam')
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
BIN = "/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
BASE = 0x100000000

def main():
    va = int(sys.argv[1], 16)
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 120
    d = open(BIN, 'rb').read()
    off = va - BASE
    md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
    for i, ins in enumerate(md.disasm(d[off:off + n * 4], va)):
        print('%x: %s %s' % (ins.address, ins.mnemonic, ins.op_str))
        if ins.mnemonic in ('ret', 'b') and i > 3:
            if ins.mnemonic == 'ret':
                break

if __name__ == '__main__':
    main()
====
#!/usr/bin/env python3
"""Scan __text for unsigned-offset LDR/STR with a fixed byte offset.
Usage: scan_imm.py OFFSET [--size 8|4|1] [--op str|ldr|any]
Accurate: imm12 is scaled by access size.
"""
import sys
sys.path.insert(0, '/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/lib/python3.12/site-packages')
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
BIN = "/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF = 0x14000; TEXT_VA = 0x100014000; TEXT_SIZE = 0x3daaa80
args = sys.argv[1:]
off = int(args[0], 0); size = 8; opf='any'
i=1
while i < len(args):
    if args[i]=='--size': size=int(args[i+1]); i+=2
    elif args[i]=='--op': opf=args[i+1]; i+=2
    else: i+=1
scale = {8:3, 4:2, 2:1, 1:0}[size]
if off % size: print('offset not multiple of size'); sys.exit(1)
imm = off // size
if imm >= 0x1000: print('too big'); sys.exit(1)
data = open(BIN,'rb').read()[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
mask = 0xFFC00000
base = {8:{'str':'F9000000','ldr':'F9400000'}, 4:{'str':'B9000000','ldr':'B9400000'}, 1:{'str':'39000000','ldr':'39400000'}, 2:{'str':'79000000','ldr':'79400000'}}[size]
res=[]
for i in range(0, len(data)-4, 4):
    w = int.from_bytes(data[i:i+4],'little')
    if (w & mask) not in (int(base['str'],16), int(base['ldr'],16)): continue
    if ((w>>10)&0xfff) != imm: continue
    isstr = ((w & mask) == int(base['str'],16))
    if opf=='str' and not isstr: continue
    if opf=='ldr' and isstr: continue
    va = TEXT_VA+i
    ins = list(md.disasm(data[i:i+4], va))[0]
    res.append('%x  %s %s' % (va, ins.mnemonic, ins.op_str))
print('\n'.join(res)); print('n=', len(res))


[assistant • bash]
{"description":"Scan writers of overlay fields 0x250/0x254/0x198","command":"cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/wave1/r31-runtime/evidence; P=/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python; for o in 0x250 0x198 0x164; do echo \"== $o\"; $P scan_imm.py $o --size 4 --op str 2>/dev/null | grep -E \"^1030c|^1030d\" | head; done; echo \"== 0x254 near\"; $P scan_imm.py 0x254 --size 4 --op str 2>/dev/null | grep -E \"^1030c|^1030d\" | head"}

[tool • bash]
<acp tokens="44" type="bash" time="2026-12-26 23:31:22">m00297</acp>
== 0x250
1030c620c  str w9, [x19, #0x250]
1030cb150  str w23, [x19, #0x250]
== 0x198
== 0x164
== 0x254 near
1030c6210  str wzr, [x19, #0x254]
1030cb14c  str w8, [x19, #0x254]


[assistant • bash]
{"description":"Disassemble around 0x1030c620c writer and scan byte writes","command":"cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/wave1/r31-runtime/evidence; P=/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python; $P /Users/yangjunmin/dsh-workspaces/aoe/work/p1-spec/p1-overlays/scripts/macho_dis.py 0x1030c6160 90 2>/dev/null | head -100; echo ===; $P scan_imm.py 0x198 --size 1 --op str 2>/dev/null | head -30; echo ===; $P scan_imm.py 0x164 --size 2 --op str 2>/dev/null | head -30"}

[tool • bash]
<acp tokens="1.1K" type="bash" time="2026-12-26 23:31:39">m00299</acp>
1030c6160: add x29, sp, #0x30
1030c6164: mov x20, x3
1030c6168: mov v8.16b, v2.16b
1030c616c: mov v9.16b, v1.16b
1030c6170: mov v10.16b, v0.16b
1030c6174: mov x19, x0
1030c6178: strb wzr, [x0, #0x19d]
1030c617c: stp xzr, xzr, [x0, #0x1c8]
1030c6180: stp x2, xzr, [x0, #0x20]
1030c6184: str x1, [x0, #0x10]
1030c6188: ldr x8, [x0, #0x120]
1030c618c: cbz x8, #0x1030c61b0
1030c6190: str xzr, [x19, #0x120]
1030c6194: ldrb w8, [x19, #0x129]
1030c6198: cmp w8, #1
1030c619c: b.ne #0x1030c61b0
1030c61a0: strb wzr, [x19, #0x129]
1030c61a4: mov x0, x19
1030c61a8: bl #0x1030cf510
1030c61ac: ldr x1, [x19, #0x10]
1030c61b0: mov w8, #0
1030c61b4: ldrsh w9, [x1, #0x4a]
1030c61b8: cmp w9, #0
1030c61bc: cset w10, gt
1030c61c0: strb w10, [x19, #0x165]
1030c61c4: str xzr, [x19, #0x130]
1030c61c8: scvtf s0, w9
1030c61cc: str s0, [x19, #0x118]
1030c61d0: ldrb w10, [x1, #8]
1030c61d4: cmp w10, #0x19
1030c61d8: cset w10, eq
1030c61dc: strb w10, [x19, #0x166]
1030c61e0: strb wzr, [x19, #0xe]
1030c61e4: mov w10, #0xc000
1030c61e8: movk w10, #0xc479, lsl #16
1030c61ec: dup v0.2s, w10
1030c61f0: str d0, [x19, #0x158]
1030c61f4: str wzr, [x19, #0x160]
1030c61f8: strb wzr, [x19, #0x1a0]
1030c61fc: str xzr, [x19, #0x140]
1030c6200: movi v0.2d, #0000000000000000
1030c6204: stp q0, q0, [x19, #0x200]
1030c6208: str q0, [x19, #0x1f0]
1030c620c: str w9, [x19, #0x250]
1030c6210: str wzr, [x19, #0x254]
1030c6214: ldrb w9, [x19, #0xf]
1030c6218: cmp w9, #0x46
1030c621c: b.lo #0x1030c6228
1030c6220: ldr s0, [x19, #0x5e0]
1030c6224: fcvtzs w8, s0
1030c6228: str w8, [x19, #0x258]
1030c622c: str wzr, [x19, #0x25c]
1030c6230: strb wzr, [x19, #0x14c]
1030c6234: str wzr, [x19, #0x168]
1030c6238: mov w8, #2
1030c623c: strb w8, [x19, #0x164]
1030c6240: strb wzr, [x19, #0xd]
1030c6244: strb wzr, [x19, #0x167]
1030c6248: stp xzr, xzr, [x19, #0x178]
1030c624c: adrp x8, #0x1044c4000
1030c6250: ldr d0, [x8, #0x680]
1030c6254: str d0, [x19, #0x1e8]
1030c6258: mov w8, #0x100
1030c625c: strh w8, [x19, #0x19e]
1030c6260: mov w8, #-1
1030c6264: str w8, [x19, #0x38]
1030c6268: ldrsb w8, [x19, #0x57]
1030c626c: tbnz w8, #0x1f, #0x1030c627c
1030c6270: add x8, x19, #0x40
1030c6274: strb wzr, [x19, #0x57]
1030c6278: b #0x1030c6284
1030c627c: str xzr, [x19, #0x48]
1030c6280: ldr x8, [x19, #0x40]
1030c6284: strb wzr, [x8]
1030c6288: mov w9, #0xffff
1030c628c: strh w9, [x19, #0x148]
1030c6290: str wzr, [x19, #0x150]
1030c6294: ldr x8, [x19, #0x10]
1030c6298: ldrb w10, [x8, #0xa4]
1030c629c: cbnz w10, #0x1030c62b8
1030c62a0: ldrh w10, [x8, #0x86]
1030c62a4: cmp w10, w9
1030c62a8: b.eq #0x1030c62b8
1030c62ac: strh w10, [x19, #0x148]
1030c62b0: ldr s0, [x8, #0x8c]
1030c62b4: str s0, [x19, #0x150]
1030c62b8: ldrb w9, [x8, #0xa5]
1030c62bc: cbnz w9, #0x1030c62dc
1030c62c0: ldrh w9, [x8, #0x88]
1030c62c4: mov w10, #0xffff
===
1002fb178  strb wzr, [x22, #0x198]
1002fb954  strb wzr, [sp, #0x198]
1002fba24  strb w25, [sp, #0x198]
1002fba50  strb wzr, [sp, #0x198]
1002fba94  strb wzr, [sp, #0x198]
1002fc128  strb wzr, [x20, #0x198]
1008a1460  strb w8, [x19, #0x198]
100d525d8  strb w8, [x19, #0x198]
10124d8f8  strb wzr, [x0, #0x198]
10124d974  strb w8, [x19, #0x198]
10125a8e8  strb wzr, [sp, #0x198]
10125a908  strb wzr, [sp, #0x198]
101261248  strb w9, [x0, #0x198]
1012658b0  strb w8, [x0, #0x198]
101265a90  strb w8, [x0, #0x198]
101265d08  strb w8, [x19, #0x198]
1012660b8  strb wzr, [x0, #0x198]
10126a688  strb w9, [x21, #0x198]
10126a958  strb w8, [x21, #0x198]
10126ab78  strb w8, [x21, #0x198]
10126b504  strb w9, [x21, #0x198]
10126b70c  strb w8, [x21, #0x198]
10126c0f0  strb w9, [x25, #0x198]
10126c3a8  strb w8, [x25, #0x198]
101b0f054  strb w8, [x19, #0x198]
101b10b0c  strb wzr, [x19, #0x198]
101b54c74  strb wzr, [x19, #0x198]
101b54d20  strb wzr, [x22, #0x198]
101b55404  strb wzr, [x22, #0x198]
101b554ac  strb wzr, [x22, #0x198]
===
1001443e4  strh w21, [x0, #0x164]
100144430  strh w21, [x23, #0x164]
100144498  strh w9, [x0, #0x164]
100798124  strh w11, [x24, #0x164]
1014b9f00  strh w8, [sp, #0x164]
1014ba09c  strh w8, [sp, #0x164]
1014ba21c  strh w8, [sp, #0x164]
1019985fc  strh w8, [x19, #0x164]
101fdf0f4  strh w8, [sp, #0x164]
102bb2688  strh w8, [x0, #0x164]
102bb2850  strh w8, [x0, #0x164]
102bb2a18  strh w8, [x0, #0x164]
n= 12


[assistant • bash]
{"description":"Grep 0x198 writes in 0x1030 range and find function start","command":"cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/wave1/r31-runtime/evidence; P=/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python; $P scan_imm.py 0x198 --size 1 --op any 2>/dev/null | grep -E \"^1030\" | head -30; echo ===; $P scan_imm.py 0x198 --size 4 --op any 2>/dev/null | grep -E \"^1030\" | head; echo ===; $P xref_bl.py 0x1030c6160 2>/dev/null || true"}

[tool • bash]
<acp tokens="126" type="bash" time="2026-12-26 23:32:03">m00301</acp>
1030bea70  ldrb w8, [x8, #0x198]
1030f0600  strb w8, [x19, #0x198]
1030f067c  strb w8, [x19, #0x198]
1030ff70c  strb w8, [x23, #0x198]
1030ff738  strb w9, [x23, #0x198]
1030ff77c  strb w8, [x23, #0x198]
1030ff7f4  strb w8, [x23, #0x198]
1030ff868  strb w0, [x23, #0x198]
===
103053518  str wzr, [x19, #0x198]
1030535f0  str wzr, [x19, #0x198]
103053abc  str wzr, [x19, #0x198]
10305996c  str wzr, [x8, #0x198]
103059ea8  ldr w9, [x9, #0x198]
1030a4cbc  str w8, [sp, #0x198]
===
0x1030c6160 callers: 0



[assistant • bash]
{"description":"Disassemble flash writers near 0x1030f0600 and 0x1030ff70c","command":"cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/wave1/r31-runtime/evidence; P=/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python; $P /Users/yangjunmin/dsh-workspaces/aoe/work/p1-spec/p1-overlays/scripts/macho_dis.py 0x1030f0520 120 2>/dev/null | sed -n 1,140p"}

[tool • bash]
<acp tokens="111" type="bash" time="2026-12-26 23:32:08">m00303</acp>
1030f0520: ldp x26, x25, [sp, #0x80]
1030f0524: ldp x28, x27, [sp, #0x70]
1030f0528: add sp, sp, #0xd0
1030f052c: ret 
1030f0530: cmp w0, #1
1030f0534: b.lt #0x1030f0558
1030f0538: sub w8, w0, #3
1030f053c: and w9, w8, #0xffff
1030f0540: cmp w9, #0x20
1030f0544: b.hs #0x1030f0560
1030f0548: mov w9, #0x241
1030f054c: movk w9, #0xa000, lsl #16
1030f0550: lsr w8, w9, w8
1030f0554: tbz w8, #0, #0x1030f0560
1030f0558: mov w0, #1
1030f055c: ret 


[assistant • bash]
{"description":"Create disasm viewer and view flash writer","command":"cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/wave1/r31-runtime/evidence; cat > dis.py <<'EOF'\n#!/usr/bin/env python3\n\"\"\"Disassemble Mac binary by VA range: dis.py VA [n_insns]. Stops at function end heuristic optional.\"\"\"\nimport sys\nsys.path.insert(0, '/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/lib/python3.12/site-packages')\nfrom capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN\nBIN = \"/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II\"\nBASE = 0x100000000\nva = int(sys.argv[1], 16)\nn = int(sys.argv[2]) if len(sys.argv) > 2 else 80\nd = open(BIN, 'rb').read()\noff = va - BASE\nmd = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)\nout = []\nfor ins in md.disasm(d[off:off + n * 4], va):\n    out.append('%x: %s %s' % (ins.address, ins.mnemonic, ins.op_str))\nprint('\\n'.join(out))\nEOF\nP=/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python; $P dis.py 0x1030f0500 110"}

[tool • bash]
<acp tokens="241" type="bash" time="2026-12-26 23:32:22">m00305</acp>
[stderr]
Traceback (most recent call last):
  File "/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/wave1/r31-runtime/evidence/dis.py", line 5, in <module>
    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
  File "/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/lib/python3.12/site-packages/capstone/__init__.py", line 354, in <module>
    import inspect
  File "/Users/yangjunmin/.local/share/uv/python/cpython-3.12.16-macos-aarch64-none/lib/python3.12/inspect.py", line 146, in <module>
    import dis
  File "/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/wave1/r31-runtime/evidence/dis.py", line 5, in <module>
    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
ImportError: cannot import name 'Cs' from partially initialized module 'capstone' (most likely due to a circular import) (/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/lib/python3.12/site-packages/capstone/__init__.py)
[exit code: 1]

[assistant • bash]
{"description":"Rename disassembler to avoid stdlib clash and run","command":"cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/wave1/r31-runtime/evidence; mv dis.py mdis.py; P=/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python; $P mdis.py 0x1030f0500 110"}

[tool • bash]
<acp tokens="796" type="bash" time="2026-12-26 23:32:26">m00307</acp>
1030f0500: mov x1, #0
1030f0504: mov x2, #0
1030f0508: mov x7, x22
1030f050c: bl #0x102fa2a98
1030f0510: ldp x29, x30, [sp, #0xc0]
1030f0514: ldp x20, x19, [sp, #0xb0]
1030f0518: ldp x22, x21, [sp, #0xa0]
1030f051c: ldp x24, x23, [sp, #0x90]
1030f0520: ldp x26, x25, [sp, #0x80]
1030f0524: ldp x28, x27, [sp, #0x70]
1030f0528: add sp, sp, #0xd0
1030f052c: ret 
1030f0530: cmp w0, #1
1030f0534: b.lt #0x1030f0558
1030f0538: sub w8, w0, #3
1030f053c: and w9, w8, #0xffff
1030f0540: cmp w9, #0x20
1030f0544: b.hs #0x1030f0560
1030f0548: mov w9, #0x241
1030f054c: movk w9, #0xa000, lsl #16
1030f0550: lsr w8, w9, w8
1030f0554: tbz w8, #0, #0x1030f0560
1030f0558: mov w0, #1
1030f055c: ret 
1030f0560: cmp w0, #0xc7
1030f0564: b.hi #0x1030f0580
1030f0568: stp x29, x30, [sp, #-0x10]!
1030f056c: mov x29, sp
1030f0570: and w0, w0, #0xff
1030f0574: bl #0x10323b8b0
1030f0578: ldp x29, x30, [sp], #0x10
1030f057c: b #0x10323b6c4
1030f0580: mov w0, #0
1030f0584: ret 
1030f0588: ldr x8, [x0, #0x10]
1030f058c: ldrh w8, [x8, #0x18]
1030f0590: cmp w8, #0x113
1030f0594: b.gt #0x1030f05ac
1030f0598: cmp w8, #0x32
1030f059c: b.eq #0x1030f05bc
1030f05a0: cmp w8, #0xc7
1030f05a4: b.eq #0x1030f05bc
1030f05a8: b #0x1030f05c0
1030f05ac: cmp w8, #0x114
1030f05b0: b.eq #0x1030f05bc
1030f05b4: cmp w8, #0x4a3
1030f05b8: b.ne #0x1030f05c0
1030f05bc: ret 
1030f05c0: b #0x103067ab4
1030f05c4: sub sp, sp, #0x60
1030f05c8: stp x26, x25, [sp, #0x10]
1030f05cc: stp x24, x23, [sp, #0x20]
1030f05d0: stp x22, x21, [sp, #0x30]
1030f05d4: stp x20, x19, [sp, #0x40]
1030f05d8: stp x29, x30, [sp, #0x50]
1030f05dc: add x29, sp, #0x50
1030f05e0: mov x20, x4
1030f05e4: mov x21, x3
1030f05e8: mov x22, x2
1030f05ec: mov x23, x1
1030f05f0: mov x19, x0
1030f05f4: ldrb w8, [x0, #0x164]
1030f05f8: cbz w8, #0x1030f06f0
1030f05fc: mov w8, #0xff
1030f0600: strb w8, [x19, #0x198]
1030f0604: ldrb w8, [x19, #0x14c]
1030f0608: cbz w8, #0x1030f0680
1030f060c: ldr x8, [x19, #0x20]
1030f0610: ldr w24, [x8, #0x630]
1030f0614: adrp x8, #0x105708000
1030f0618: add x8, x8, #0x280
1030f061c: ldr x0, [x8]
1030f0620: bl #0x102ca9870
1030f0624: ldr w8, [x0, #0x630]
1030f0628: cmp w24, w8
1030f062c: b.ne #0x1030f0680
1030f0630: mov w8, #0xffff
1030f0634: strh w8, [sp, #0xe]
1030f0638: strh wzr, [sp, #0xc]
1030f063c: ldr x0, [x19, #0x7f8]
1030f0640: bl #0x102b61e90
1030f0644: cbz x0, #0x1030f0680
1030f0648: ldrh w8, [x0, #8]
1030f064c: cmp w8, #0x67
1030f0650: b.eq #0x1030f0754
1030f0654: cmp w8, #0x66
1030f0658: b.ne #0x1030f0680
1030f065c: add x1, sp, #0xe
1030f0660: add x2, sp, #0xc
1030f0664: mov x3, #0
1030f0668: mov w4, #0
1030f066c: bl #0x102b8467c
1030f0670: ldrsh w8, [sp, #0xc]
1030f0674: cmp w8, #1
1030f0678: b.lt #0x1030f0680
1030f067c: strb w8, [x19, #0x198]
1030f0680: ldrb w24, [x19, #0x14c]
1030f0684: ldr x8, [x19, #0x7b8]
1030f0688: cbz x8, #0x1030f06b4
1030f068c: ldrb w8, [x8, #0x14c]
1030f0690: strb w8, [x19, #0x199]
1030f0694: cbnz w24, #0x1030f06b4
1030f0698: cbz w8, #0x1030f06b4
1030f069c: ldr x9, [x19, #0x10]
1030f06a0: ldrh w9, [x9, #0x20]
1030f06a4: cmp w9, #0x27
1030f06a8: b.ne #0x1030f06b4
1030f06ac: orr w8, w8, #0x11111111
1030f06b0: strb w8, [x19, #0x14c]
1030f06b4: mov x0, x19


[assistant • bash]
{"description":"View second flash writer region","command":"cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/wave1/r31-runtime/evidence; P=/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python; $P mdis.py 0x1030ff640 120"}

[tool • bash]
<acp tokens="823" type="bash" time="2026-12-26 23:32:41">m00309</acp>
1030ff640: bl #0x103dc1954
1030ff644: mov x20, x0
1030ff648: mov x0, x19
1030ff64c: bl #0x10285fd18
1030ff650: mov x0, x20
1030ff654: bl #0x103dc1954
1030ff658: mov x20, x0
1030ff65c: mov x0, x19
1030ff660: bl #0x10285fd18
1030ff664: mov x0, x20
1030ff668: bl #0x103dc1954
1030ff66c: mov x20, x0
1030ff670: mov x0, x19
1030ff674: bl #0x10285fd18
1030ff678: mov x0, x20
1030ff67c: bl #0x103dc1954
1030ff680: mov x20, x0
1030ff684: mov x0, x19
1030ff688: bl #0x10285fd18
1030ff68c: mov x0, x20
1030ff690: bl #0x103dc1954
1030ff694: mov x20, x0
1030ff698: mov x0, x19
1030ff69c: bl #0x10285fd18
1030ff6a0: mov x0, x20
1030ff6a4: bl #0x103dc1954
1030ff6a8: mov x20, x0
1030ff6ac: mov x0, x19
1030ff6b0: bl #0x10285fd18
1030ff6b4: mov x0, x20
1030ff6b8: bl #0x103dc1954
1030ff6bc: mov x20, x0
1030ff6c0: mov x0, x19
1030ff6c4: bl #0x10285fd18
1030ff6c8: mov x0, x20
1030ff6cc: bl #0x103dc1954
1030ff6d0: sub sp, sp, #0x50
1030ff6d4: stp x24, x23, [sp, #0x10]
1030ff6d8: stp x22, x21, [sp, #0x20]
1030ff6dc: stp x20, x19, [sp, #0x30]
1030ff6e0: stp x29, x30, [sp, #0x40]
1030ff6e4: add x29, sp, #0x40
1030ff6e8: mov x19, x4
1030ff6ec: mov x20, x3
1030ff6f0: mov x21, x2
1030ff6f4: mov x22, x1
1030ff6f8: mov x23, x0
1030ff6fc: ldrb w8, [x0, #0xf]
1030ff700: cmp w8, #0x46
1030ff704: b.ne #0x1030ff710
1030ff708: mov w8, #0xff
1030ff70c: strb w8, [x23, #0x198]
1030ff710: ldr s0, [x23, #0x5e0]
1030ff714: ldr x8, [x23, #0x10]
1030ff718: ldr s1, [x8, #0x388]
1030ff71c: fcmp s0, s1
1030ff720: b.pl #0x1030ff73c
1030ff724: mov w9, #0x42c80000
1030ff728: fmov s2, w9
1030ff72c: fmul s0, s0, s2
1030ff730: fdiv s0, s0, s1
1030ff734: fcvtzs w9, s0
1030ff738: strb w9, [x23, #0x198]
1030ff73c: ldr x9, [x23, #0x20]
1030ff740: ldr x0, [x9, #8]
1030ff744: ldr w1, [x9, #0x630]
1030ff748: ldrsh w2, [x8, #0x18]
1030ff74c: mov w3, #0x68
1030ff750: bl #0x1033c4760
1030ff754: cbz w0, #0x1030ff780
1030ff758: ldrh w8, [x23, #0x148]
1030ff75c: cmp w8, #0x22
1030ff760: b.ne #0x1030ff780
1030ff764: ldr s0, [x23, #0x150]
1030ff768: mov w8, #0x42c80000
1030ff76c: fmov s1, w8
1030ff770: fcmp s0, s1
1030ff774: b.pl #0x1030ff780
1030ff778: fcvtzs w8, s0
1030ff77c: strb w8, [x23, #0x198]
1030ff780: ldrb w8, [x23, #0x14c]
1030ff784: cbz w8, #0x1030ff7f8
1030ff788: ldr x8, [x23, #0x20]
1030ff78c: ldr w24, [x8, #0x630]
1030ff790: adrp x8, #0x105708000
1030ff794: add x8, x8, #0x280
1030ff798: ldr x0, [x8]
1030ff79c: bl #0x102ca9870
1030ff7a0: ldr w8, [x0, #0x630]
1030ff7a4: cmp w24, w8
1030ff7a8: b.ne #0x1030ff7f8
1030ff7ac: mov x0, x23
1030ff7b0: bl #0x103cf09d0
1030ff7b4: cmp w0, #0x40
1030ff7b8: b.lo #0x1030ff7f8
1030ff7bc: ldr x0, [x23, #0x3d8]
1030ff7c0: bl #0x102b61e90
1030ff7c4: cbz x0, #0x1030ff7f8
1030ff7c8: ldrh w8, [x0, #8]
1030ff7cc: and w8, w8, #0xfffe
1030ff7d0: cmp w8, #0x7c
1030ff7d4: b.ne #0x1030ff7f8
1030ff7d8: add x1, sp, #0xe
1030ff7dc: add x2, sp, #0xe
1030ff7e0: add x3, sp, #0xe
1030ff7e4: mov x0, x23
1030ff7e8: bl #0x1030ff89c
1030ff7ec: cbz w0, #0x1030ff7f8
1030ff7f0: ldrb w8, [sp, #0xe]
1030ff7f4: strb w8, [x23, #0x198]
1030ff7f8: ldr x8, [x23]
1030ff7fc: ldr x8, [x8, #0x7e8]
1030ff800: mov x0, x23
1030ff804: blr x8
1030ff808: cbz w0, #0x1030ff820
1030ff80c: ldr x8, [x23]
1030ff810: ldr x8, [x8, #0x7f0]
1030ff814: mov x0, x23
1030ff818: blr x8
1030ff81c: b #0x1030ff868


[assistant • bash]
{"description":"Inspect xref_str helper and RTTI signature bytes","command":"cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/wave1/r31-runtime/evidence; cat xref_str.py; P=/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python; $P - <<'EOF'\nBIN=\"/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II\"\nd=open(BIN,'rb').read()\nfor off in (0x4fde978, 0x4e534ee, 0x4f6302d):\n    print(hex(off), d[off:off+90])\nEOF"}

[tool • bash]
<acp tokens="699" type="bash" time="2026-12-26 23:32:46">m00311</acp>
#!/usr/bin/env python3
"""Find ADRP+ADD pairs whose computed address equals a target VA (string xref)."""
import sys
sys.path.insert(0, '/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/lib/python3.12/site-packages')
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
from capstone.arm64 import ARM64_OP_REG, ARM64_OP_IMM, ARM64_OP_MEM
BIN = "/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
BASE=0x100000000; TOFF=0x14000; TVA=0x100014000; TSIZE=0x3daaa80
targets = [int(a,16) for a in sys.argv[1:]]
data = open(BIN,'rb').read()
text = data[TOFF:TOFF+TSIZE]
md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
md.detail = True
tgt = {t:i for i,t in enumerate(targets)}
res = {t:[] for t in targets}
for i in range(0, len(text)-4, 4):
    w = int.from_bytes(text[i:i+4],'little')
    # ADRP: opc 1x10000 immlo(2) 1 0000 immhi(19) Rd(5)
    if (w & 0x9F000000) != 0x90000000: continue
    va = TVA+i
    ins = list(md.disasm(text[i:i+4], va))[0]
    pc = va
    rd = ins.operands[0].reg if ins.operands else None
    page = ins.operands[1].imm
    # look ahead up to 6 instructions for ADD Xd, Xd(or same reg), #imm
    for j in range(1, 7):
        if i+4*j+4 > len(text): break
        w2 = int.from_bytes(text[i+4*j:i+4*j+4],'little')
        try:
            ins2 = list(md.disasm(text[i+4*j:i+4*j+4], va+4*j))[0]
        except Exception:
            break
        if ins2.mnemonic == 'add' and len(ins2.operands)==3 and ins2.operands[1].type==ARM64_OP_REG and ins2.operands[1].reg==rd and ins2.operands[2].type==ARM64_OP_IMM:
            addr = page + ins2.operands[2].imm
            if addr in tgt:
                res[addr].append((va, va+4*j))
            break
        # also allow ldr Xd, [Xpage, #imm]
        if ins2.mnemonic == 'ldr' and len(ins2.operands)==2 and ins2.operands[1].type==ARM64_OP_MEM and ins2.operands[1].mem.base==rd:
            addr = page + ins2.operands[1].mem.disp
            if addr in tgt:
                res[addr].append((va, va+4*j))
            break
        # if rd overwritten, stop
        if ins2.mnemonic.startswith('bl'): break
for t in targets:
    print(hex(t), len(res[t]))
    for a,b in res[t]:
        print('   %x / %x' % (a,b))
0x4fde978 b'OUTLINE_STATE\x00\xbb\xf0\x87\x01loadEP6StreamRK6TArrayIP10RGE_SpriteLi109098EE\x00\xc2\xf0\x87\x01saveEP6Stream\x00\xc9\xf0\x87\x01\x05\x00\xc8'
0x4e534ee b'OUTLINE_STATE\x00\xcb\x87%heck_for_shadowsEv\x00\xd2\x87%\x05\x00\xf8\xbc\xa5+\x00\x05\x00\xd4\xb7\xd0\x14\x00\x00\x02_renderTelemetryE\x00\x95\x88%et_frame_min_m'
0x4f6302d b'OUTLINE_STATE\x00\x8a\xfehheck_for_shadowsEv\x00\x91\xfeh\x00\x050\x00\xda\xfch2\x00\x92\xfdh4\x00\xd8\xfdh5setToFirstFrameEv\x00\x83\xfeh7c\x00\x98\xfeh\x05\x00\xc0\xe1\x83\x19'


[assistant • bash]
{"description":"Search binary for endgame text strings","command":"cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/wave1/r31-runtime/evidence; P=/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python; $P - <<'EOF'\nBIN=\"/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II\"\nd=open(BIN,'rb').read()\nfor s in [b\"IDS_MSG_REPLAY_DONE\", b\"endgame_text\", b\"REPLAY_COMPLETE\", b\"replay_done\", b\"IDS_MSG_REPLAY\", b\"IDS_REPLAY_COMPLETE\"]:\n    i=0; hits=[]\n    while True:\n        j=d.find(s,i)\n        if j<0: break\n        hits.append(j); i=j+1\n        if len(hits)>12: break\n    print(s, [hex(h) for h in hits[:12]])\nEOF"}

[tool • bash]
<acp tokens="36" type="bash" time="2026-12-26 23:32:53">m00313</acp>
b'IDS_MSG_REPLAY_DONE' []
b'endgame_text' ['0x421317b']
b'REPLAY_COMPLETE' []
b'replay_done' []
b'IDS_MSG_REPLAY' []
b'IDS_REPLAY_COMPLETE' []


[assistant • bash]
{"description":"Xref endgame_text string","command":"cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/wave1/r31-runtime/evidence; P=/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python; $P xref_str.py 0x10421317b 2>/dev/null | head; python3 - <<'EOF'\nd=open(\"/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II\",'rb').read()\no=0x421317b\nprint(d[o-200:o+120])\nEOF"}

[tool • bash]
<acp tokens="99" type="bash" time="2026-12-26 23:33:14">m00315</acp>
0x10421317b 1
   1032c0b78 / 1032c0b7c
b't speed\x00ERROR: invalid context!\x00/Users/bob/BobBuild/ageofempires2_1_3/Companies/Feral/Development/Products/AgeOfEmpires2/Source/Aoc/Source/Game/ui/GameScreenBase.cpp\x00mCountDownClock[i]->Save(outfile)\x00endgame_text\x00?victory\x00?defeat\x00ScreenHotKeyMenu\x00ConnectionIssuesStartingGame\x00GameScreen::handle_game_update\x00dialogconfirm'


[assistant • bash]
{"description":"Disassemble endgame text drawing region","command":"cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/wave1/r31-runtime/evidence; P=/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python; $P mdis.py 0x1032c0a90 200 | tee /tmp/endgame_1032c0a90.txt | sed -n 1,200p"}

[tool • bash]
<acp tokens="1.4K" type="bash" time="2026-12-26 23:33:16">m00317</acp>
1032c0a90: add x21, x21, #0x5d8
1032c0a94: ldr x0, [x21]
1032c0a98: bl #0x102d11980
1032c0a9c: cbz w0, #0x1032c0d58
1032c0aa0: ldr x0, [x21]
1032c0aa4: bl #0x102d1d830
1032c0aa8: bl #0x102d74b34
1032c0aac: mov w8, #1
1032c0ab0: ldr s0, [x19, #0xcb0]
1032c0ab4: cmp w8, #1
1032c0ab8: str w8, [sp, #0x28]
1032c0abc: b.eq #0x1032c0d7c
1032c0ac0: b #0x1032c0d94
1032c0ac4: mov w26, #0
1032c0ac8: mov x0, x27
1032c0acc: bl #0x1028f6834
1032c0ad0: str w26, [x19, #0x1210]
1032c0ad4: cmp w26, #1
1032c0ad8: adrp x26, #0x105708000
1032c0adc: add x26, x26, #0x280
1032c0ae0: b.lt #0x1032c0af0
1032c0ae4: ldr x0, [x26]
1032c0ae8: bl #0x102ca9870
1032c0aec: strb w23, [x0, #0x89]
1032c0af0: cmp w28, #4
1032c0af4: b.ne #0x1032c0ba0
1032c0af8: mov w8, #7
1032c0afc: str w8, [x19, #0x1214]
1032c0b00: ldr x0, [x26]
1032c0b04: mov w1, #0x2338
1032c0b08: bl #0x102caa4c8
1032c0b0c: mov x1, x0
1032c0b10: mov w8, #0x437f0000
1032c0b14: fmov s0, w8
1032c0b18: adrp x10, #0x105698000
1032c0b1c: add x10, x10, #0x1c0
1032c0b20: ldp s1, s2, [x10]
1032c0b24: fmul s1, s1, s0
1032c0b28: fcvtzu w8, s1
1032c0b2c: fmul s1, s2, s0
1032c0b30: fcvtzu w9, s1
1032c0b34: ldp s1, s2, [x10, #8]
1032c0b38: fmul s1, s1, s0
1032c0b3c: fcvtzu w10, s1
1032c0b40: lsl w9, w9, #0x10
1032c0b44: orr w8, w9, w8, lsl #24
1032c0b48: orr w8, w8, w10, lsl #8
1032c0b4c: fmul s0, s2, s0
1032c0b50: fcvtzu w9, s0
1032c0b54: mov w10, #0x42800000
1032c0b58: fmov s0, w10
1032c0b5c: mov w10, #0x447a0000
1032c0b60: fmov s3, w10
1032c0b64: mov w10, #0x42c80000
1032c0b68: fmov s2, w10
1032c0b6c: mov w23, #1
1032c0b70: orr w3, w8, w9
1032c0b74: movi v1.2d, #0000000000000000
1032c0b78: adrp x0, #0x104213000
1032c0b7c: add x0, x0, #0x17b
1032c0b80: mov w2, #1
1032c0b84: mov w4, #0
1032c0b88: mov w5, #5
1032c0b8c: mov w6, #5
1032c0b90: mov v4.16b, v2.16b
1032c0b94: mov w7, #5
1032c0b98: bl #0x1032f0a10
1032c0b9c: b #0x1032c0eec
1032c0ba0: adrp x8, #0x1056a0000
1032c0ba4: add x8, x8, #0x5d8
1032c0ba8: ldr x0, [x8]
1032c0bac: bl #0x102d11980
1032c0bb0: cbz w0, #0x1032c0bc8
1032c0bb4: cmp w28, #5
1032c0bb8: mov w8, #3
1032c0bbc: cinc w8, w8, eq
1032c0bc0: mov w23, #1
1032c0bc4: b #0x1032c0e00
1032c0bc8: adrp x8, #0x1056a0000
1032c0bcc: add x8, x8, #0x754
1032c0bd0: ldr w8, [x8]
1032c0bd4: cbz w8, #0x1032c0be4
1032c0bd8: mov w23, #0xb
1032c0bdc: mov w8, #5
1032c0be0: b #0x1032c0e00
1032c0be4: ldr x0, [x26]
1032c0be8: bl #0x102ca9870
1032c0bec: ldrb w8, [x0, #0x89]
1032c0bf0: cmp w8, #1
1032c0bf4: b.ne #0x1032c0c00
1032c0bf8: mov w23, #6
1032c0bfc: b #0x1032c0e00
1032c0c00: ldr x0, [x26]
1032c0c04: bl #0x102c9edb4
1032c0c08: bl #0x103388950
1032c0c0c: tbz w0, #0, #0x1032c0dc0
1032c0c10: mov w23, #1
1032c0c14: mov w8, #7
1032c0c18: b #0x1032c0e00
1032c0c1c: bl #0x1028f6834
1032c0c20: bl #0x102ac3738
1032c0c24: mov x21, x0
1032c0c28: adrp x1, #0x10418a000
1032c0c2c: add x1, x1, #0x92d
1032c0c30: bl #0x102ac5a58
1032c0c34: mov x0, x21
1032c0c38: adrp x1, #0x1041b6000
1032c0c3c: add x1, x1, #0x6b0
1032c0c40: bl #0x102ac5a58
1032c0c44: mov x0, x21
1032c0c48: adrp x1, #0x104213000
1032c0c4c: add x1, x1, #0x1e6
1032c0c50: bl #0x102ac5a58
1032c0c54: mov w8, #1
1032c0c58: strb w8, [x19, #0xae4]
1032c0c5c: ldr w8, [x19, #0x1214]
1032c0c60: sub w8, w8, #5
1032c0c64: cmp w8, #2
1032c0c68: b.lo #0x1032c0c7c
1032c0c6c: ldr x8, [x19]
1032c0c70: ldr x8, [x8, #0x300]
1032c0c74: mov x0, x19
1032c0c78: blr x8
1032c0c7c: ldrb w8, [x20, #0x218]
1032c0c80: tbnz w8, #0, #0x1032c0f24
1032c0c84: bl #0x102a32d84
1032c0c88: ldr w8, [x19, #0xadc]
1032c0c8c: sub w8, w0, w8
1032c0c90: mov w9, #0x1389
1032c0c94: cmp w8, w9
1032c0c98: b.lo #0x1032c0f24
1032c0c9c: str wzr, [x19, #0xae0]
1032c0ca0: ldr x0, [x26]
1032c0ca4: add x8, sp, #0x68
1032c0ca8: bl #0x102ca22dc
1032c0cac: ldr x0, [sp, #0x68]
1032c0cb0: bl #0x1031aa924
1032c0cb4: tbz w0, #0, #0x1032c0cc8
1032c0cb8: ldr x0, [sp, #0x68]
1032c0cbc: cbz x0, #0x1032c0cdc
1032c0cc0: bl #0x1028f6834
1032c0cc4: b #0x1032c0cdc
1032c0cc8: ldr w21, [x19, #0xc4c]
1032c0ccc: ldr x0, [sp, #0x68]
1032c0cd0: cbz x0, #0x1032c0cd8
1032c0cd4: bl #0x1028f6834
1032c0cd8: cbz w21, #0x1032c0fd8
1032c0cdc: bl #0x102d972e0
1032c0ce0: cbz w0, #0x1032c0cec
1032c0ce4: mov x0, #0
1032c0ce8: bl #0x1032f0bd4
1032c0cec: cmp w28, #1
1032c0cf0: b.eq #0x1032c0d08
1032c0cf4: cmp w28, #4
1032c0cf8: b.eq #0x1032c0d08
1032c0cfc: ldr w8, [x19, #0x1214]
1032c0d00: cmp w8, #6
1032c0d04: b.ne #0x1032c0d50
1032c0d08: ldr x8, [x19, #0xaa0]
1032c0d0c: ldr x8, [x8, #0x98]
1032c0d10: ldr x0, [x8, #0x5bb8]
1032c0d14: mov x1, #0x6000000060000000
1032c0d18: bl #0x10313bddc
1032c0d1c: ldr x0, [x19, #0xaa0]
1032c0d20: ldr x8, [x0]
1032c0d24: ldr x8, [x8, #0x88]
1032c0d28: mov w1, #0
1032c0d2c: blr x8
1032c0d30: ldr x0, [x26]
1032c0d34: mov w1, #1
1032c0d38: bl #0x102cb0228
1032c0d3c: ldr x0, [x26]
1032c0d40: mov w1, #0
1032c0d44: bl #0x102cb0218
1032c0d48: ldr x0, [x26]
1032c0d4c: bl #0x102ca7b78
1032c0d50: str wzr, [x19, #0xc4c]
1032c0d54: b #0x1032c0f24
1032c0d58: add x1, sp, #0x68
1032c0d5c: ldr x0, [sp, #0x20]
1032c0d60: bl #0x102cff750
1032c0d64: mov x8, x0
1032c0d68: ldr w0, [sp, #0x68]
1032c0d6c: ldr s0, [x19, #0xcb0]
1032c0d70: cmp w8, #1
1032c0d74: str w8, [sp, #0x28]
1032c0d78: b.ne #0x1032c0d94
1032c0d7c: cmp w0, #0x1f4
1032c0d80: mov w8, #0x1f4
1032c0d84: csel w8, w0, w8, lo
1032c0d88: ucvtf s1, w8
1032c0d8c: fadd s0, s0, s1
1032c0d90: str s0, [x19, #0xcb0]
1032c0d94: fcmp s0, s8
1032c0d98: b.ge #0x1032c0dac
1032c0d9c: add w8, w24, #1
1032c0da0: cmp w8, w23
1032c0da4: cinc w23, w23, eq
1032c0da8: b #0x1032c0db4
1032c0dac: fsub s0, s0, s8


[assistant • bash]
{"description":"Disassemble endgame text draw function","command":"cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/wave1/r31-runtime/evidence; P=/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python; $P mdis.py 0x1032f0a10 90"}

[tool • bash]
<acp tokens="678" type="bash" time="2026-12-26 23:33:20">m00319</acp>
1032f0a10: stp d13, d12, [sp, #-0x90]!
1032f0a14: stp d11, d10, [sp, #0x10]
1032f0a18: stp d9, d8, [sp, #0x20]
1032f0a1c: stp x28, x27, [sp, #0x30]
1032f0a20: stp x26, x25, [sp, #0x40]
1032f0a24: stp x24, x23, [sp, #0x50]
1032f0a28: stp x22, x21, [sp, #0x60]
1032f0a2c: stp x20, x19, [sp, #0x70]
1032f0a30: stp x29, x30, [sp, #0x80]
1032f0a34: add x29, sp, #0x80
1032f0a38: mov x23, x7
1032f0a3c: mov v11.16b, v4.16b
1032f0a40: mov v12.16b, v3.16b
1032f0a44: mov x20, x6
1032f0a48: mov v9.16b, v2.16b
1032f0a4c: mov v10.16b, v1.16b
1032f0a50: mov x24, x5
1032f0a54: mov v8.16b, v0.16b
1032f0a58: mov x22, x4
1032f0a5c: mov x27, x3
1032f0a60: mov x21, x2
1032f0a64: mov x25, x1
1032f0a68: mov x28, x0
1032f0a6c: mov w0, #0x80
1032f0a70: bl #0x103dc2cbc
1032f0a74: mov x19, x0
1032f0a78: adrp x8, #0x104a04000
1032f0a7c: add x8, x8, #0xf88
1032f0a80: add x8, x8, #0x10
1032f0a84: str x8, [x0]
1032f0a88: movi v0.2d, #0000000000000000
1032f0a8c: mov x26, x0
1032f0a90: str q0, [x26, #0x54]!
1032f0a94: stur q0, [x0, #0x28]
1032f0a98: stur q0, [x0, #0x38]
1032f0a9c: str q0, [x0, #0x18]!
1032f0aa0: stur q0, [x19, #0x64]
1032f0aa4: mov w8, #0x68
1032f0aa8: str w8, [x19, #0x10]
1032f0aac: adrp x8, #0x104649000
1032f0ab0: ldr d0, [x8, #0xa88]
1032f0ab4: str d0, [x19, #8]
1032f0ab8: movi v0.2s, #1
1032f0abc: str d0, [x19, #0x48]
1032f0ac0: str wzr, [x19, #0x74]
1032f0ac4: mov x1, x28
1032f0ac8: bl #0x103dc23bc
1032f0acc: cbz x25, #0x1032f0b54
1032f0ad0: ldrb w8, [x25]
1032f0ad4: cbz w8, #0x1032f0b54
1032f0ad8: add x0, x19, #0x5c
1032f0adc: mov v0.16b, v12.16b
1032f0ae0: mov v1.16b, v11.16b
1032f0ae4: bl #0x102a691bc
1032f0ae8: lsr w8, w27, #0x10
1032f0aec: fmov s0, w27
1032f0af0: ushr v1.4s, v0.4s, #0x18
1032f0af4: mov v0.s[1], w8
1032f0af8: lsr w8, w27, #8
1032f0afc: mov v0.s[2], w8
1032f0b00: mov v0.s[3], w27
1032f0b04: movi v2.2d, #0x0000ff000000ff
1032f0b08: and v0.16b, v0.16b, v2.16b
1032f0b0c: mov v0.s[0], v1.s[0]
1032f0b10: ucvtf v0.4s, v0.4s
1032f0b14: mov w8, #0x437f0000
1032f0b18: dup v1.4s, w8
1032f0b1c: fdiv v0.4s, v0.4s, v1.4s
1032f0b20: stur q0, [x19, #0x64]
1032f0b24: stp w23, w24, [x19, #0x4c]
1032f0b28: add x0, x19, #0x30
1032f0b2c: mov x1, x25
1032f0b30: bl #0x103dc23bc
1032f0b34: mov x0, x26
1032f0b38: mov v0.16b, v10.16b
1032f0b3c: mov v1.16b, v9.16b
1032f0b40: bl #0x102a691bc
1032f0b44: str w20, [x19, #0x48]
1032f0b48: str w22, [x19, #0x74]
1032f0b4c: str s8, [x19, #0x78]
1032f0b50: strb w21, [x19, #0x7c]
1032f0b54: bl #0x102ac3738
1032f0b58: adrp x1, #0x104213000
1032f0b5c: add x1, x1, #0x32c
1032f0b60: adrp x4, #0x104214000
1032f0b64: add x4, x4, #0xba0
1032f0b68: mov x2, x19
1032f0b6c: mov w3, #0x80
1032f0b70: bl #0x102ac611c
1032f0b74: tbz w0, #0, #0x1032f0ba0


[assistant • bash]
{"description":"Parse Mach-O sections for data VA mapping","command":"cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/wave1/r31-runtime/evidence; P=/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python; $P - <<'EOF'\nimport struct\nBIN=\"/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II\"\nd=open(BIN,'rb').read()\n# parse mach-o load commands for segments\nncmds=struct.unpack_from('<I',d,16)[0]\noff=32\nfor _ in range(ncmds):\n    cmd,sz=struct.unpack_from('<II',d,off)\n    if cmd==0x19:\n        name=d[off+8:off+24].rstrip(b'\\0').decode()\n        vmaddr,vmsize,fileoff,filesize=struct.unpack_from('<QQQQ',d,off+24)\n        print(name, hex(vmaddr), hex(vmsize), hex(fileoff), hex(filesize))\n        if vmaddr<=0x1056981c0<vmaddr+vmsize:\n            fo=fileoff+(0x1056981c0-vmaddr)\n            print('  float4:', struct.unpack_from('<4f',d,fo))\n            print('  bytes:', d[fo:fo+16].hex())\n    off+=sz\nEOF"}

[tool • bash]
<acp tokens="106" type="bash" time="2026-12-26 23:33:26">m00321</acp>
__PAGEZERO 0x0 0x100000000 0x0 0x0
__TEXT 0x100000000 0x47d8000 0x0 0x47d8000
__DATA_CONST 0x1047d8000 0x324000 0x47d8000 0x324000
__DATA 0x104afc000 0xf10000 0x4afc000 0x244000
[stderr]
Traceback (most recent call last):
  File "<stdin>", line 15, in <module>
struct.error: unpack_from requires a buffer of at least 90800592 bytes for unpacking 16 bytes at offset 90800576 (actual buffer size is 89088304)
[exit code: 1]

[assistant • bash]
{"description":"Xref runtime color global","command":"cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/wave1/r31-runtime/evidence; P=/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python; $P xref_str.py 0x1056981c0 2>/dev/null | head -20"}

[tool • bash]
<acp tokens="123" type="bash" time="2026-12-26 23:33:43">m00323</acp>
0x1056981c0 83
   102a695a8 / 102a695b4
   102a827e0 / 102a827e4
   102a90ce0 / 102a90ce4
   102a92818 / 102a9281c
   102a92d90 / 102a92d94
   102a93370 / 102a93374
   102a94704 / 102a94708
   102aa5e24 / 102aa5e28
   102aa7ae4 / 102aa7ae8
   102ad1834 / 102ad1838
   102ad1b28 / 102ad1b2c
   102ad7058 / 102ad705c
   102f7cb70 / 102f7cb74
   102f7cd04 / 102f7cd08
   1032c0b18 / 1032c0b1c
   1032c2e58 / 1032c2e5c
   1032decc8 / 1032deccc
   1032f0bd8 / 1032f0bdc
   1032f4120 / 1032f4124


[assistant • bash]
{"description":"Read float4 and next function for endgame text","command":"cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/wave1/r31-runtime/evidence; P=/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python; $P mdis.py 0x1032f0b74 40; python3 - <<'EOF'\nd=open(\"/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II\",'rb').read()\n# VA 0x1056981c0 -> file off = va - 0x100000000 since __TEXT extends to 0x1047d8000 file; DATA_CONST has fileoff=0x47d8000 va=0x1047d8000 -> off=va-0x100000000\nimport struct\no=0x1056981c0-0x100000000\nprint(struct.unpack_from('<4f',d,o)); print(d[o:o+16].hex())\nEOF"}

[tool • bash]
<acp tokens="377" type="bash" time="2026-12-26 23:33:45">m00325</acp>
1032f0b74: tbz w0, #0, #0x1032f0ba0
1032f0b78: ldp x29, x30, [sp, #0x80]
1032f0b7c: ldp x20, x19, [sp, #0x70]
1032f0b80: ldp x22, x21, [sp, #0x60]
1032f0b84: ldp x24, x23, [sp, #0x50]
1032f0b88: ldp x26, x25, [sp, #0x40]
1032f0b8c: ldp x28, x27, [sp, #0x30]
1032f0b90: ldp d9, d8, [sp, #0x20]
1032f0b94: ldp d11, d10, [sp, #0x10]
1032f0b98: ldp d13, d12, [sp], #0x90
1032f0b9c: ret 
1032f0ba0: ldr x8, [x19]
1032f0ba4: ldr x1, [x8, #8]
1032f0ba8: mov x0, x19
1032f0bac: ldp x29, x30, [sp, #0x80]
1032f0bb0: ldp x20, x19, [sp, #0x70]
1032f0bb4: ldp x22, x21, [sp, #0x60]
1032f0bb8: ldp x24, x23, [sp, #0x50]
1032f0bbc: ldp x26, x25, [sp, #0x40]
1032f0bc0: ldp x28, x27, [sp, #0x30]
1032f0bc4: ldp d9, d8, [sp, #0x20]
1032f0bc8: ldp d11, d10, [sp, #0x10]
1032f0bcc: ldp d13, d12, [sp], #0x90
1032f0bd0: br x1
1032f0bd4: mov x1, x0
1032f0bd8: adrp x8, #0x105698000
1032f0bdc: add x8, x8, #0x1c0
1032f0be0: mov w9, #0x437f0000
1032f0be4: fmov s0, w9
1032f0be8: ldp s1, s2, [x8]
1032f0bec: fmul s1, s1, s0
1032f0bf0: fcvtzu w9, s1
1032f0bf4: fmul s1, s2, s0
1032f0bf8: fcvtzu w10, s1
1032f0bfc: lsl w10, w10, #0x10
1032f0c00: orr w9, w10, w9, lsl #24
1032f0c04: ldp s1, s2, [x8, #8]
1032f0c08: fmul s1, s1, s0
1032f0c0c: fcvtzu w8, s1
1032f0c10: orr w8, w9, w8, lsl #8
[stderr]
Traceback (most recent call last):
  File "<stdin>", line 5, in <module>
struct.error: unpack_from requires a buffer of at least 90800592 bytes for unpacking 16 bytes at offset 90800576 (actual buffer size is 89088304)
[exit code: 1]

[assistant • bash]
{"description":"Find callers of flash writers","command":"cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/wave1/r31-runtime/evidence; P=/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python; $P xref_bl.py 0x1030ff6d0 0x1030f05c4 0x1030f0588 0x1030ff89c 2>/dev/null"}

[tool • bash]
<acp tokens="33" type="bash" time="2026-12-26 23:33:58">m00327</acp>
0x1030ff6d0 callers: 1
  1030f06c8
0x1030f05c4 callers: 0

0x1030f0588 callers: 0

0x1030ff89c callers: 2
  1030ff7e8
  1033ef22c


[assistant • bash]
{"description":"View remainder of flash writer function","command":"cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/wave1/r31-runtime/evidence; P=/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python; $P mdis.py 0x1030f06b4 90"}

[tool • bash]
<acp tokens="654" type="bash" time="2026-12-26 23:34:02">m00329</acp>
1030f06b4: mov x0, x19
1030f06b8: mov x1, x23
1030f06bc: mov x2, x22
1030f06c0: mov x3, x21
1030f06c4: mov x4, x20
1030f06c8: bl #0x1030ff6d0
1030f06cc: strb w24, [x19, #0x14c]
1030f06d0: strb wzr, [x19, #0x199]
1030f06d4: ldp x29, x30, [sp, #0x50]
1030f06d8: ldp x20, x19, [sp, #0x40]
1030f06dc: ldp x22, x21, [sp, #0x30]
1030f06e0: ldp x24, x23, [sp, #0x20]
1030f06e4: ldp x26, x25, [sp, #0x10]
1030f06e8: add sp, sp, #0x60
1030f06ec: ret 
1030f06f0: ldr s0, [x19, #0x850]
1030f06f4: fcmp s0, #0.0
1030f06f8: b.ne #0x1030f05fc
1030f06fc: ldr x24, [x19, #0x20]
1030f0700: adrp x25, #0x105708000
1030f0704: add x25, x25, #0x280
1030f0708: ldr x0, [x25]
1030f070c: bl #0x102ca9870
1030f0710: mov x1, x0
1030f0714: mov x0, x24
1030f0718: mov w2, #0
1030f071c: bl #0x1034023a4
1030f0720: cbz w0, #0x1030f073c
1030f0724: ldr x0, [x25]
1030f0728: bl #0x102ca9870
1030f072c: ldr x1, [x19, #0x20]
1030f0730: mov w2, #0
1030f0734: bl #0x1034023a4
1030f0738: tbnz w0, #0, #0x1030f05fc
1030f073c: ldr x8, [x19, #0x20]
1030f0740: ldr x8, [x8, #8]
1030f0744: ldr x0, [x8, #0x98]
1030f0748: bl #0x102fb2c04
1030f074c: cbnz w0, #0x1030f05fc
1030f0750: b #0x1030f06d4
1030f0754: add x1, sp, #0xe
1030f0758: add x2, sp, #0xc
1030f075c: mov x3, #0
1030f0760: mov w4, #0
1030f0764: bl #0x102b86700
1030f0768: ldrsh w8, [sp, #0xc]
1030f076c: cmp w8, #1
1030f0770: b.ge #0x1030f067c
1030f0774: b #0x1030f0680
1030f0778: stp x20, x19, [sp, #-0x20]!
1030f077c: stp x29, x30, [sp, #0x10]
1030f0780: add x29, sp, #0x10
1030f0784: mov x19, x0
1030f0788: bl #0x10310b3dc
1030f078c: ldr w8, [x19, #0x82c]
1030f0790: sub w0, w0, w8
1030f0794: ldp x29, x30, [sp, #0x10]
1030f0798: ldp x20, x19, [sp], #0x20
1030f079c: ret 
1030f07a0: stp x20, x19, [sp, #-0x20]!
1030f07a4: stp x29, x30, [sp, #0x10]
1030f07a8: add x29, sp, #0x10
1030f07ac: mov x19, x0
1030f07b0: ldr x0, [x0, #0x3d8]
1030f07b4: bl #0x102b61d50
1030f07b8: cbz w0, #0x1030f07cc
1030f07bc: mov w0, #1
1030f07c0: ldp x29, x30, [sp, #0x10]
1030f07c4: ldp x20, x19, [sp], #0x20
1030f07c8: ret 
1030f07cc: ldr x0, [x19, #0x7f8]
1030f07d0: bl #0x102b61d50
1030f07d4: cmp w0, #0
1030f07d8: cset w0, ne
1030f07dc: ldp x29, x30, [sp, #0x10]
1030f07e0: ldp x20, x19, [sp], #0x20
1030f07e4: ret 
1030f07e8: stp x20, x19, [sp, #-0x20]!
1030f07ec: stp x29, x30, [sp, #0x10]
1030f07f0: add x29, sp, #0x10
1030f07f4: mov x19, x0
1030f07f8: ldr x0, [x0, #0x3d8]
1030f07fc: bl #0x102b61d50
1030f0800: cbz w0, #0x1030f0814
1030f0804: mov w0, #0
1030f0808: ldp x29, x30, [sp, #0x10]
1030f080c: ldp x20, x19, [sp], #0x20
1030f0810: ret 
1030f0814: ldr x0, [x19, #0x7f8]
1030f0818: bl #0x102b61d50
