# R47-fog-weakness：g_FogWeakness 写入点、暂停可见度与属性通道归属

日期：2026-12-28（Asia/Shanghai）。工作目录：`playback/game-ui/work/r47/fog-weakness/`。
性质：只读 `public/`（app.js c377afee，未改动、未建候选）；只读引擎反汇编与规范。未碰 `.git`、未写 `PROJECT-STATUS`、未写 metrics 账本、未启动原版游戏/Capture Age、未用浏览器。全部为 macOS 版（Steam `Age Of Empires II.app`）静态反汇编，未用 win-exe。

## 1. 结论

1. **g_FogWeakness 的写入点只有一个：渲染/调色对象重置函数 `0x102903750`，把对象 `+0x140..+0x14c` 四个 float 写为 `[1.0, 1.0, 1.0, 1.515]`（`+0x14c = 0x3fc1eb85` = 1.5149999）。** 选项读取函数 `0x102903814` 不写这个字段；全库扫描没有找到任何其它对渲染对象 `+0x14c` 的写入。合成常量缓冲每帧按名写入 `g_FogWeakness` 的函数 `0x10290c5c0` 读取的正是对象 `+0x14c`（`0x10290ca34 ldr s0,[x20,#0x14c]` → `0x10290ca3c bl 0x10343b308`，名串已核对为 `g_FogWeakness`）。
2. **静态值 1.515 与观测的 0.698 压暗矛盾。** `else` 公式 `color·attr.x·(w + (1−w)·attr.y)`，w=1.515 时对任意 attr.y≤1 系数为 `1.515 − 0.515·attr.y ≥ 1.0`（attr.y=0 时 1.515，attr.y=1 时 1.0），不会产生压暗；`colorpresets.json` 的 `fog_seen_land_mult=0.5` 也没有找到连到该字段的路径。因此 **w 的取值仍不能当作 0.5 或 0.70，只能作为未证项交运行期取证**（候选开放式条件：读原版运行时 `cb0[4].z`）。更可能的方向：已探索不可见区的 0.698 压暗来自 `attr.x`（可见度 R 通道的曲线），而不是 w。
3. **暂停态可见度未证。** 本轮只确认了两个静态事实：可见度纹理上传包装函数 `0x10295f22c / 0x102961ef8 / 0x102963a68` 在更新后无条件调用上传 `0x10323ab48` 并置标志 `[x19+0x350]/[x19+0x352]`；可见度更新函数 `0x10295ee1c` 开头读地图字节 `+0x5b81/+0x5b82` 并调用全局覆盖判定 `0x1033888d4`（非 0 则改由 `0x103386abc/0x103386ad8` 现查）。没有追完这些包装函数的调用者与暂停门控，也没有证实“暂停时冻结/全图可见/覆盖开关”。
4. **属性纹理通道归属：着色器侧已证 attr.x=可见度纹理 R 通道、attr.y=G 通道；但与 FOG-01 记录字节 1/2 的对应仍未证。** `TerrainAttributes_ps.asm` 程序行 9–13 推出：`attr.x = sat(2·(R−0.5)+0.5)`（边界关，小增益 2），`attr.y = sat(5·(G−0.5)+0.5)`（大增益 5）；边界开时换成 1.5/2。这一结果与 p1-fog SPEC§3.1 的“R=可见程度、G=已探索程度”一致，并把 SPEC 中“待运行期复核”的通道归属从着色器指令层面定死。**但 4 字节记录（FOG-01 字节 1/2）如何变成纹理 R/G 未查：** 上传 `0x10323ab48` 读类别表 `[x8+0x18]/[x8+0x1c]/[x8+0x20]` 后写记录字节 0、3 与第二缓冲类别字节，记录缓冲 `[x19+0x308]` → 可见度纹理 `[x19+0x2f0]` 的像素格式/通道顺序未追（FOG-05 调色表在运行期内存，静态读不到）。

## 2. 逐项依据

### 2.1 g_FogWeakness 写入链（静态已证）

- 写入方：`0x10290c5c0`（每帧合成常量上传），序言 `x20=this`（`10290c5ec: mov x20,x0`）。在 `logs/mac_combine_writer.txt:286–296`：
  - `10290ca34: ldr s0,[x20,#0x14c]`
  - `10290ca38: mov x0,x23`（常量缓冲对象）
  - `10290ca3c: bl #0x10343b308`（按名写 float）
  - 前后 `0x10417c000:0x410`、`0x41e` 名串；`0x417c410` 文件偏移处 NUL 串为 `g_FogWeakness`（已读二进制确认 `g_OptionFogBorderIntensity\0g_FogWeakness\0g_OptionGammaIntensity…`）。
- 该函数两个调用者：`0x1034f0854`、`0x103519470`（`scripts/find_bl.py`）。
- 对象 `+0x14c` 唯一写入：`0x102903750`（重置），`logs/mac_reset_102903750.txt:7–9`：
  - `102903768: ldr q1,[x8,#0x3e0]`（`0x1046143e0`）
  - `10290376c: fmov v2.4s,#1.0`
  - `102903770: stp q1,q2,[x0,#0x140]`
  - 常量内容已用 `scripts/read_va.py` 读取：`0x1046143e0` = `[1.0, 1.0, 1.0, 1.5149999857]`（`0x3f800000×3, 0x3fc1eb85`）；`0x104614430` = `[1.279, 1.0]`。
  - 重置函数唯一调用者 `0x102908c70`，在对象构造 `0x1029089a4` 尾部。
- 选项读取函数 `0x102903814`（调用者 `0x102906398`/`0x10290ebf8`）写入的是内部结构 `x20=this+0x10` 的偏移 `0x110..0x154`；其中 `[x20,#0x14c]`（`1029039b0`）= opt `0x21`/66.0，对应的是对象 `+0x15c`（不是 g_FogWeakness）。内部结构（x20=对象+0x10）偏移与选项号（除数：s8=100.0=0x42c80000，0x43480000=200.0，0x42840000=66.0）：0x110←opt 7/100、0x114←0x23、0x118←0x24/200、0x11c←0xb、0x120←0x20/100、0x124←0x27、0x128←0x28/100、0x12c←0xa、0x130←0x1e/100、0x134←0x11、0x138←0x22/100、0x140←1/0x2b、0x148←0xf、0x14c←0x21/66.0、0x150←0x29、0x154←0x2a/100（全表在 `logs/mac_optread.txt`）。其中内部 0x13c（即对象 +0x14c）在整函数里没有任何 store（已 grep 确认）；`0x12c←opt 0xa`、`0x130←opt 0x1e/1e5`、`0x134←opt 0x11` 是雾相关开关的候选来源，但不是 `+0x14c`。
- 扫描（可复跑 `scripts/scan_*.py`，日志 `logs/scan_*.txt`）：
  - 所有偏移覆盖 `+0x14c` 的 store（unscaled 宽写在内）5024 条（`logs/scan_cover_14c.txt`）；所有直接 `str s?, [x?, #0x14c]` 44 条（`logs/scan_14c.txt`）；所有 `ldr` 以 `d0` 等缩放形式读 `+0x14c` 的 72 条（`logs/scan_ldr_14c.txt`）；立即数 `0x13c/0x14c` 引用 776 条（`logs/scan_imm_13c.txt`）。
  - 逐条归类后，其它命中均为别的结构：`0x102956e80 / 0x1029571ec`（sprite 顶点参数）、`0x1029121a0`（另一对象 +0x130 宽写，布局不符，且先清 0x110..0x178）、`0x10292fe18`（相机/坐标结构）、`0x102a3c788`（另一结构）。没有第二个写渲染对象 `+0x14c` 的点。
- 含义：静态全图里 w=1.515（重置常量），无其它写入路径；`0.5`/`0.70` 都不是 w 的引擎值。

### 2.2 为什么 1.515 产生不了 0.698

`CombineTerrainSpriteSMP_ps.asm`（p1-fog/evidence，595 行）程序行 72–74 条件 `ne r1.zw, 0, cb0[3].xxxz` → `or r0.w, r1.z, r1.y` → `if_nz r0.w`：**只要 `FogBorder`(cb0[3].x) 或 `Fog`(cb0[2].y) 非 0 就进噪声雾分支**；`else`（545–549）只在两者都为 0 时走（参考机 AO_Fog=0、AO_FogBorder=0，符合）。
else 分支原文：
```
546:   mul r1.xyz, r0.xyzx, cb0[4].zzzz
547:   mad r0.xyz, -cb0[4].zzzz, r0.xyzx, r0.xyzx
548:   mad r0.xyz, r2.wwww, r0.xyzx, r1.xyzx
549:   mul r3.xyz, r2.xxxx, r0.xyzx
```
即输出 = `color·attr.x·(w + (1−w)·attr.y)`；`r2.x` 是可见度权重，`r2.w` 是探索权重（由行 47–53 的 `movc` 在可见/探索/1 之间挑选，r3.w 来自 t2 的 alpha）。w=1.515 时中括号对 attr.y∈[0,1] 取值 1.0–1.515，不可能到 0.698。故只有两种可能：运行期 `+0x14c` 被某条静态未见的路径改写（如别的模块/写对象基址算出的间接写、或常量缓冲按名槽位写错位），或 0.698 其实来自 `attr.x` 的 R 曲线而非 w。二者都要运行期直接读 `cb0[4].z` 或 `attr` 才能定，本轮不做拟合。

### 2.3 属性纹理 R/G（着色器侧已证）

`TerrainAttributes_ps.asm` 程序 9–13（`work/p1-spec/p1-fog/evidence/TerrainAttributes_ps.asm:22–26`）：
```
 9: sample r1.xyzw, v1.zwzz, t0.xyzw, s1
10: add r0.yz, r1.yyxy, (0,-0.5,-0.5,0)        → r0.y=G−0.5, r0.z=R−0.5
11: mad_sat r1.xy, r0.zyzz, (1.5,5,0,0), (0.5,0.5,0,0)  → r1.x=1.5·R 曲线, r1.y=5·G 曲线
12: mad_sat r1.zw, r0.yyyz, (0,0,2,2), (0,0,0.5,0.5)    → r1.z=2·G 曲线, r1.w=2·R 曲线
13: movc o0.xy, r0.xxxx, r1.xzxx, r1.wyww   (r0.x = cb0[1].x != 0)
```
- 边界开（cb0[1].x≠0）：`attr.x=1.5·R 曲线`，`attr.y=2·G 曲线`。
- 边界关（默认，cb0[1].x=0）：`attr.x=2·R 曲线`，`attr.y=5·G 曲线`。
结论：**attr.x 固定来自可见度纹理的 R 通道（小增益），attr.y 固定来自 G 通道（大增益）**；与 p1-fog SPEC§3.1 一致，把“通道归属待运行期复核”在着色器指令层面补实。`o0.zw` 来自另一纹理（光照贴图第一/二通道，行 14–15），与可见度无关。
未证：FOG-01 记录字节 1（可见）/字节 2（探索）如何变成 R/G —— 由 4 字节记录缓冲到 RGBA 纹理的上传格式/通道顺序决定，未读；FOG 类别调色表（决定记录字节 0/3 与 R/G 值的源）在运行期内存，静态不可得（FOG-05）。

### 2.4 暂停态可见度（未证，列出已知）

- world-next 观测（引：`work/r47/world-next/REPORT.md` §1、§3）：前 8 帧 playing 的 explored-not-visible 亮度比 0.698；后 9 帧 paused 为 0.986；两套网格（p1、union）在 paused 帧都给不出压暗。
- 本轮静态新读：上传包装函数三处 `0x10295f22c / 0x102961ef8 / 0x102963a68` 都是在调用 `0x10323ab48`（写纹理）之后置 `[x19+0x350]`（可见度已更新）与 `[x19+0x352]`；这本身不区分播放/暂停。可见度更新 `0x10295ee1c` 开头读 `[map+0x5b81]`、`[map+0x5b82]`、调用 `0x1033888d4(map)`（全局覆盖），非 0 时调用 `0x103386abc/0x103386ad8` 现查（SPEC FOG §2/§4）。
- 没有做：包装函数调用者、是否只在“逻辑推进”时调用（暂停不调用 → 纹理保留旧值）、`0x1033888d4` 是否被暂停置位。下一步：对 `0x10295f22c` 等三处下断点看在 paused 帧是否命中；或读参考 paused 帧的可见度纹理值（若仍 class1 值 0x70 却无压暗，则压暗被另一路关掉，比如 w 变 1.515、或 attr.x 变 1.0）。这个方向与 2.2 的 w=1.515 直接相连：**w=1.515 恰好会让 explored 区不压暗**——若播放时 w 被改为 0.5、暂停时回到 1.515，可同时解释 0.698 与 0.986（假设，待证，不可作结论）。

## 3. 本轮产出

- 未出候选（`cand/` 空）：三项未全部闭合，无引擎依据的 w 或暂停语义不能写进默认或试验开关（依据 AGENTS 总体原则 2）。
- `results/findings.json`：结构化结论与下一步。
- `scripts/`：`disasm_range.py`、`read_va.py`、`read_str.py`、`find_bl.py`、`scan_13c.py`、`scan_cover_14c.py`、`scan_imm_13c.py`、`scan_loads_gen.py`、`scan_page_refs.py`、`xref_str.py`、`dump_cstr_region.py`（均只读、可复跑，调用 `/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python` 与 capstone）。曾用的 `scan_14c.py.bak`、`_dbg.py` 已于收尾删除。
- `logs/`：`mac_combine_writer.txt`（0x10290c5c0 起 3072 行）、`mac_reset_102903750.txt`、`mac_optread.txt`、`mac_ctor_1029089a4.txt`、`mac_cc_parse_full.txt`、`mac_cc_parse.txt`、`mac_102956d80.txt`、`mac_102956f30.txt`、`scan_14c.txt`、`scan_cover_14c.txt`、`scan_13c.txt`、`scan_ldr_14c.txt`、`scan_imm_13c.txt`。
- `shots/` 空（未采集）。

## 4. 未证边界与下一步（按优先级）

1. **运行期读 w**：在原版回放里于 `CombineTerrainSpriteSMP` 的常量缓冲上传后读 `cb0[4].z`，分 playing/paused；若播放时=0.5、暂停=1.515 则假设 2.4 成立；若始终 1.515 则 0.698 来自 attr.x。
2. **运行期读 attr**：抓可见度纹理（对象 `+0x2f0`）或属性纹理，取一个 explored-not-visible 格的 R/G 值；并拿 FOG 调色表（对象 `+0xec` 表指针，步长 0xc，颜色字段 +0x18/+0x1c/+0x20）看 class1 格的 R/G。
3. **暂停语义**：断 `0x10295f22c/0x102961ef8/0x102963a68` 是否在 paused 命中；命中则查 `0x1033888d4` 是否在暂停被置；不命中则纹理保留旧值、需要看 w 或 attr.x 的暂停变化。
4. **记录字节 ↔ R/G**：追 `[x19+0x308]` 到纹理 `+0x2f0` 的格式/通道顺序（可能是 R8/RG8 的运行时创建参数）。
