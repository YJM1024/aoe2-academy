<!-- r54:nav:start -->
# P05 派发器读取表面、旧规范逐条复核与未解

> r54 金字塔篇文件 · **V04-C05** · 所属卷：[V04　世界绘制与槽名复核](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L1345–L1440（96 行） |
| 原文字节 | 12,253 |
| 本篇原文 sha256 | `b2e8330ffa14bed832d53f512ee949802158ff7bb02df5f4c1563c8698549216` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V04-C04](04-slot-alignment.md) · 下一篇：[V05-C01](../v05-ui/01-overview-parser.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L1345　1.4 派发器读取表面（与着色器槽对照）
- L1350　1.5 程序对象 p 的来源（ctx+0x10/0x18/0x20）与粒子程序（对照）
- L1355　1.6 对 `SPEC-WORLD-PASS.md` 的补充（不改正文）
- L1361　2. 旧规范逐条复核（本机 v.s. 旧文）
- L1365　2.1 精灵着色条目（本轮复证）
- L1384　2.2 特效（FX）运行期地址复核（现行二进制，全成立）
- L1404　2.3 旧 U 项 / FX-U 状态
- L1418　3. SP-01..11 / FX-03..06（未做）
- L1422　4. 复核方法与可复跑
- L1428　5. 未解 / 待核

<!-- r54:nav:end -->
<!-- r54:src:start -->
#### 1.4 派发器读取表面（与着色器槽对照）

- 世界入口 `0x10295793c..948`：`[ctx+0x1f8] = renderer+0x698`；**`ldr q0,[renderer+0x6a0]; str q0,[ctx+0x200]`** → 16 字节写，**ctx+0x200 = renderer+0x6a0（Shadow Surface）、ctx+0x208 = renderer+0x6a8（Sprite depth/metadata buffer）**。所以 pass0 目标 = `ctx+0x208`（深度/元数据表面）、pass3 目标 = `ctx+0x200`（阴影表面）、pass1/2 目标 = `ctx+0x1f8`（SceneRGB）——与 SPEC §4 一致。
- 表面绑定小结：pass0 → ctx+0x208（先清 meta 槽，目标=元数据缓冲）；pass1 → ctx+0x1f8，绑 terrainAttrSurface→renderer+0x6c8；pass2 → ctx+0x1f8，清 terrainAttr 槽后绑 meta→ctx+0x208；pass3 → ctx+0x200，绑 shadow 程序的 meta(ctx+0x50)→ctx+0x208 与 g_shadowAtlases→obj+0x1d0。

#### 1.5 程序对象 p 的来源（ctx+0x10/0x18/0x20）与粒子程序（对照）

- 见 §1.1：`ctx+0x10`=Sprites(HDN)、`ctx+0x18`=SpritesSLD、`ctx+0x20`=SpriteShadows，全部在 `0x10295560c` 用 `0x1034387e4` + 资源名 `*_Default` 构造。程序名与反射表 `Sprites` / `SpritesSLD` / `SpriteShadows` 对应（资源名带 `_Default` 后缀）。
- 粒子程序（不在世界派发器内，供对照）：`0x10292da48` 调 `0x1034387e4` 用 `0x10417d36a`=`Particles_Default` 建对象存 `[renderer+0x190]`，按名注册 `g_AtlasTexture`/`g_DepthTexture`/`g_mWorldViewProjection`/`g_smpUVoffset`/`g_DepthTransform`/`g_XYRes`/`g_Zoom` 到 `+0x198..+0x1c8`（`0x10292db08..84`）；`ember` 程序在 `0x10292f26830` 用 `0x1041d6e1b`=`ember` 构造（`0x102f26890`），`Aspect`（0x1041d6e4a）在 `0x102f2768c`/`0x102f27774` 按名查并 `0x10343b308` 写 float（`w/x` 整数比，`fdiv`）——即旧 FX-11 的 Aspect 常量写入点。

#### 1.6 对 `SPEC-WORLD-PASS.md` 的补充（不改正文）

- §4「`h` 的两个常量/句柄块（ctx+0 或 ctx+8）」：本轮证为 **HDN/SLD 两个程序的同名槽块**，不是任意两块（§1.3 全表验证）。
- §4.3「`[h+0x68]` 4 个四字节：A、B…」：A/B 即 `renderer+0x5d4/+0x5d8` 两个**视口整数**（`g_viewSizes` 的 x/y），第 4 项是 `[listObj+0x28]`（列表对象构造默认 0x800、实际为这次 drawing 的 viewport 宽），SLD_ps 用 `1/w` 作描边邻域步长。
- §4.2 采样器：`ctx+0x268/0x270` 实为 `0x103443cc4` 构造的两采样器对象，不是程序对象；与 `ctx+0x10+8·progIndex` 无关。

### 2. 旧规范逐条复核（本机 v.s. 旧文）

口径：旧文 `work/p1-spec/p1-sprites/SPEC-FINAL.md`（SP-01..SP-36，缺 SP-14）与 `work/p1-spec/p1-fx/SPEC-FINAL.md`（FX-01..FX-23，部分编号为 CA 参考）。本机=同一可执行文件（地址基址 0x100000000）。**旧 FX 文档用文件偏移，VA=0x100000000+偏移**（THIRD.md 首行明确）。

#### 2.1 精灵着色条目（本轮复证）

| 条目 | 本轮结论 | 依据 |
|---|---|---|
| SP-27（四支四遍） | **复证** | SLD_ps/SLD_vs/HDN_ps 的 `g_passID` 分支（§1.3 读点）；`g_passID` 句柄已对齐（HL SLD cb0[28]、HDN cb0[10]） |
| SP-17（主通道 pass1 公式） | **部分复证** | SLD_ps pass1 支：tint 表 `cb0[1+r0.w]`、team `cb0[9+r0.w]`、luminance `cb0[30].y`、terrainTint `cb0[28].yzw`、optionColorCorrection `cb0[29].x`、时间脉冲 `cb0[29].y*z` 的 sincos；公式逐指令未再核 |
| SP-18（描边 pass2 邻域） | **复证** | SLD_ps `div 1/cb0[27].w`（g_viewSizes.w）、meta `t14` 奇偶 `round(a*32)`、`t0..t4` 四邻域、写 `cb0[18+r0.z]` |
| SP-19（阴影输出 s,s,s,s） | **复证+补充** | `SpriteShadows_ps` `mov o0.xyzw, r0.xxxx`；discard 需 meta 奇偶 AND `v1.w!=0` |
| SP-20（HDN 不用队伍色） | **修正** | HDN 程序/槽齐全（`ctx+0x10`），且无 team/outline 表；「本机只有 SLD 走 SLD 路径」措辞不准（两套程序都注册在 ctx；运行期选择未追） |
| SP-21（alpha 硬切 0.5） | **复证** | SLD_ps pass0/3 `ge 0.5,r0.x`→pack→`discard_nz r0.x`（§1.3） |
| SP-28/29（每帧清 Shadow/metadata；元数据来自屏幕缓冲） | **未复核**（引 p1-color 旧文；本机字符串 "Shadow Surface"/"Sprite depth/metadata buffer"/"Scene RGB Surface" 在 0x10417c1b1..1d2 仍可读） |
| SP-30（每精灵层调派发器；常数 0.0025） | **复证（常量）** | `g_tintPulseFreq` 句柄→0x3b23d70a 写点 `0x102958000..014`；构造→注册链见 §1.1 |
| SP-31（阴影最终合成在 CombineTerrainSpriteSMP） | **未复核**（旧文 p1-color） |
| SP-34（全局绘制对象 0x1d68，槽 0x105695000+0xe20） | **补充发现** | 0x105695e20 是 renderer（派发器 x1）；**另有独立对象 `ctx`（0x2a0 字节，由 `0x102955558` 分配，全局 `0x105696010` 指向）** = 精灵渲染器句柄/程序容器（含 ctx+0x10/18/20 程序对象与句柄）。旧文「绘制描述对象=全局对象」只对 renderer，不应与 ctx 混同。**
| SP-35（+0x178=1.0、+0x17c=1、+0x16c=1.0 默认） | **复证（使用端）** | `0x102958018/028` 读 `renderer+0x178/0x17c`；构造默认值沿用旧文（未重证） |
| SP-36（两套队伍色表） | **复证+闭合** | 写入：renderer+0x180→g_spriteTeamColors（h+0xd8）、renderer+0x210→g_spriteOutlineColors（h+0xe8）；**JSON 覆盖**：`0x102905dbc(ctx,name=null)` 读 `"spritecolors"`（0x10417bfe3）→`TeamColors`（0x10417bff0，键 Player 1..8/Gaia 在 0x10417bffb..0x43）写 `ctx+0x17c` 起 9×0x10；`OutlineColors`（0x10417c048）写 `ctx+0x20c` 起 9×0x10；调用链 `0x102903a64→0x102905dbc`（在 base ctor 内 `0x1029090ac` 调用）、`0x103314480→0x103315608` 也调同一加载器；资源 `resources/_common/palettes/spritecolors.json`（另有 protanopia/deuteranopia/tritanopia 三变体）。**写同一 ctx → JSON 在构造后覆盖内置表**；色盲变体选择子未追 |
| SP-13（受损层 clamp 0.65） | **复证（常量）** | SLD_ps `min r0.w, r0.w, 0.650000f`（行 218）；其余逐指令未核 |
| SP-12/22..26/32/33（数据/状态） | **未复核**（沿用旧文） |

#### 2.2 特效（FX）运行期地址复核（现行二进制，全成立）

| 条目 | 旧地址（文件偏移） | 现行 VA / 函数 | 结论与指令 |
|---|---|---|---|
| FX-15 分配 | 0x292dcb0 | 0x10292dcb0（..0x10292ddd0） | **成立**：`ldr x9,[x19,#0x20]`(池基) + `mov w10,#0x140; madd x20,x21,x10,x9`（步长 0x140）；池栈 `[+0x38]/[+0x40]` |
| FX-15 回收 | 0x292bab0 | 0x10292bab0（..0x10292bb40） | 成立（69 个 bl 调用点） |
| FX-16 更新循环 | 0x292f3c4 | 0x10292f3c4（函数 0x10292f328..0x10292fc74） | **成立**：`ldrb w8,[x20,#0x24]; cmp #1; b.ne`；`ldrb #0x25; cmp #1` |
| FX-17 轨迹步 | 0x292f3c4 区间 | 0x10292f328 函数内 | **成立**：`add x24,x24,#0x14`@0x10292f45c；`[+0x8c]`@53c/5cc/8d8、`[+0x78]`活动、`[+0xa8]`毫秒@68c、`[+0x84]`@6b0/6e8、`[+0x9c]`速度/`[+0xa4]`方向@788/79c/858/868、`[+0x14]`总时长@690 |
| FX-19 定义实例表 | 0x292ee20 | 0x10292ee20（..0x10292eed4） | **成立**：`ldp x20,x21,[x19,#0x1d0]`(活动表)；命中 `ldr w8,[x19,#4]; add #1; str w8,[x19,#4]`（引用计数+1）；未复核摘除（0x292ee1c） |
| FX-20 Spawn | 0x292e440 | 0x10292e440（..0x10292e534） | **成立**：`fcmp s1,#0.0; b.mi`；`ldr s2,[x8,#0x30]; scvtf`；`ldr s1,[x8,#0x34]`；`0x10292dcb0` 取槽 @e4dc；`0x10292b710` @e4f0 |
| FX-20 初始化 | 0x292b710 | 0x10292b710（..0x10292b730） | **成立**：`ldr w8,[x1,#0x78]; str w8,[x0,#0x2c]`（定义计时器选择子→实例+0x2c） |
| FX-20 存档分支 | 0x292e534 | 0x10292e534（..0x10292e5e0） | 成立（函数起点） |
| FX-21 Timer 解析 | 0x2922730 | 0x102922730（函数 0x1029200d4..0x102922e20） | **成立**：`str w8,[x19,#0x78]`@1029229b4（Pausable→2）、`str wzr,[x19,#0x78]`@bbc（默认 0）、`str w9,[x19,#0x78]`@c24（1） |
| FX-22 火星 | 0x2f25608 / 0x2f26288 | 0x102f25608（函数 0x102f252f0..0x102f2584c）/ 0x102f26288 | **成立**：`bl 0x10292e440` @0x102f26288，`w4=0`（@0x102f26284） |
| FX-23 调用点 | 10 处 | `find_bl_callers(0x10292e440)` = **10**：0x10293170c、0x102931d3c、0x10292f26288（=0x102f26288）、0x1030d3ce8、0x1030d93ec、0x103215d24、0x10331c038、0x10332a87c、0x10332b73c、0x10332c1ac | **成立**（与旧文 10 处一一对应：读入 2、火星 1、删除/同步 1、未归类 6；旧文写「7 处未归类」但只列了 6 个函数名 `30d91cc、3215770、331bfbc、332a3cc、332b5f0、332b900`；实际第 7 个 bl 在 `0x1030d93ec`，位于旧文列的 `0x30d91cc` 同函数族里未被单列）。**旧文把「函数起点」当「bl 调用点」列，是表述混用而非地址失效** |
| FX-12 启动建资源 | 0x292d06c | 0x10292d06c（..0x10292d310） | **成立**：`mov w1,#0x4000`（池容量）、`#0x1000`+`#0x1000`（图集 4096×4096）、`#0x30`/`#0x10000`（ParticleVB）、`#0x18000`/`#0x40`（ParticleQuadIB） |
| FX-13 每帧短路 | 0x3236a2c | 0x103236a2c（..0x103236d78） | **成立**：`ldr x8,[x0,#0x18]`→`ldr x22,[x8,#0x508]`；`ldr x20,[x8,#0x4f8]`；`ldr w27,[x8,#0xf4]`；`ldr w26,[x8,#0xf0]`；`cbz` 走 0x103236d58 返回 |

**结论**：FX-12/13/15/16/17/19/20/21/22/23 的旧运行时地址在本机 v.s. **全部仍成立**（旧文件偏移+0x100000000=现行 VA）；无失效、无矛盾。未复核：FX-01/02/11（着色器公式，旧文）、FX-03..06（数据）。

#### 2.3 旧 U 项 / FX-U 状态

| 项 | 本轮状态 |
|---|---|
| U-A 混合/深度/光栅状态 | **仍未解**（设备层边界，同 SPEC §5） |
| U-B 阴影 pass 写 A8 混合 | **仍未解** |
| U-C COLOR1.x damage 强度来源 | **仍未解**（本轮未追顶点组装者；SLD_ps 只读到 `v2.x>0` 的用法按旧文） |
| U-D 火焰 flag | **仍未解**（数据类，本轮未做） |
| FX-U-01..07 | **未复核**（本轮未做粒子/实体触发线） |
| R3-U-01 运行期改写 +0x178/+0x17c/+0x16c/+0x16c | **部分**：读到写入源（0x102958018/028）；运行期是否另有写点未穷举 |
| R3-U-02 JSON 覆盖内置表 | **闭合（静态）**：`0x102905dbc` 写 `ctx+0x17c` 起（TeamColors）与 `ctx+0x20c` 起（OutlineColors），`ctx` = 渲染器上下文；两处调用者 `0x102903a64`(base ctor 链) 与 `0x103314480→0x103315608` |
| U-03 g_viewSizes.w | **闭合**：`1/cb0[27].w` 描边步长；.w=视口宽（列表对象 +0x28 默认 0x800=2048） |
| U-04 unitTexScale 常数 | **未复核** |

### 3. SP-01..11 / FX-03..06（未做）

时间不足，未重证；保留旧文口径，标「未复核」。

### 4. 复核方法与可复跑

- `.venv-mac/bin/python`（capstone） + `playback/game-ui/work/r52/spec-flow/scripts/lib.py` 的 `read/dis/find_bl_callers`、`macho.func_containing`；`xref.py::refs(va)` 查 adrp 引用；`shader-reflection.tsv` 为变量偏移/size 底账。
- 关键反汇编：`dx.py dis 0x10295560c`（构造+注册）、`dx.py dis 0x102957e94`（派发器）、`dx.py dis 0x102958018 --full` 等；`dx.py dis 0x10292f328`（FX-16/17）、`dx.py dis 0x10292e440`（Spawn）、`dx.py dis 0x103236a2c`（FX-13）。
- 旧着色器字节码反汇编：`work/p1-spec/p1-sprites/evidence/shader/Sprites*_*.asm`（PS 文件 394 行等，含 ISGN/OSGN 与指令行号）。

### 5. 未解 / 待核

1. （已消解，原「pass0 清 h+0x48」系误读：实际是 `[h+0x40]`；ctx+0x48 作为 h+0x40 在 SLD 组被取到，无跨程序槽问题。）仍旧未解：HDN/SLD 两程序同名 meta 变量的槽偏移是否一致未解析程序常量表；pass1 是否还绑 meta（在 0x1029581e0 已清槽，pass1 未再绑）待运行时确认。
2. U-A/U-B/U-C/U-D、FX-U-01..07 全部未闭合（同旧文）。
3. SP-01..11、FX-03..06 未复核；SP-12/13 逐指令、SP-22..26/28/29/32/33 沿用旧文。
4. HDN/SLD 运行期选择条件未追（哪个组/条件用 ctx+0x10 与 ctx+0x18——由派发器 `group==0x10` 选，但上层列表写入者归类未证）。
5. `spritecolors` 色盲变体选择子未追；`0x1029090ac` 上下文未深追。
6. `0x102955558` 构造入口无 bl 调用者（应为函数指针/vtable），未定位调用点。
7. `g_viewSizes.x/y` 的 A/B 两项语义未在 shader 所有用点核对（SLD_ps 只用 w）。


---

<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V04-C04](04-slot-alignment.md) · 下一篇：[V05-C01](../v05-ui/01-overview-parser.md)
<!-- r54:nav:end -->
