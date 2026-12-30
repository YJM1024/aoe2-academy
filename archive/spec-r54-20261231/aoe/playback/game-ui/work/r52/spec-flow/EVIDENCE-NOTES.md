# R52 · spec-flow 证据记录（逐函数地址、读法、结论）

> 轨道 `r52-spec-flow`，2026-12-29。只读静态分析；程序为本机 Mac 版 `Age Of Empires II.app/Contents/MacOS/Age Of Empires II`（arm64，基址 0x100000000，`__text` 起 0x100014000）。配套正式文本见 `PIPELINE.md`；本文件是它引用的原始证据与推导过程，允许含地址、字段偏移、指令等实施细节。
> 标记：**[E]** = 已证实（引擎，逐指令）；**[D]** = 已证实（数据/既有分册）；**[P]** = 待证；**[U]** = 未解。

## 1. 方法

- `scripts/lib.py`：Mach-O 段表解析、VA→文件偏移、capstone 线性反汇编 `dis(va,n)`、`find_bl_callers(target)`（逐 4 字节扫描 BL 立即数）。
- `scripts/disfn.py`：从入口连续反汇编到 `ret`（注意会溢出到紧邻的下一个函数，读时按 `ret` 截断）。
- `scripts/xref.py` / `srefs.py` / `ptrref.py`：字符串与字段引用扫描；`fieldscan.py`：某字段偏移的读写扫描。
- 线性反汇编存在少量错位，故关键结论均以「原始字节 + 指令」核对；凡只有一条证据的标 [P]。

## 2. 帧函数 0x10290c5c0（主证据：`evidence/frame-0x10290c5c0-full.txt`，838 行全量）

入口 [E]：`stp x20,x19,[sp,#-0x30]!; …; mov x19,x3; mov x23,x2; mov x21,x1; mov x20,x0`。故 x0=渲染单例 r，x1=w21，x2=w23，x3=x19=显式最终目标。函数体只出现两个 BL 调用者（`find_bl_callers` 扫描 `__text` 结果：0x1034f0854、0x103519470）。

顶层顺序（地址：指令）[E]：

| 起址 | 调用 | 说明 |
|---|---|---|
| 10290c600–c604 | 0x102906398(r+0x10) | 选项→字段映射 |
| 10290c608–c60c | 0x103437850(r) | 常驻缓冲绑定 |
| 10290c610–c614 | 0x10290d2dc(r) | 调色板上传 |
| 10290c618–c61c | 0x10290c360(r) | UV 表重建 |
| 10290c620–c624 | 0x102907008(r+0x10) | `ret` 空函数；返回值即 x0=r+0x10，随后 `mov x22,x0` |
| 10290c630–c634 | `cbz w21, #10290d14c`；`cbz w23, #10290d14c` | 世界开关短路：任一为 0 跳过清表/世界/HUD 前置/合成/AA/泛光 |
| 10290c63c–c680 | 0x103434bcc ×3 | 清 r+0x698、r+0x6a8、r+0x6a0（v0–v3 全 0） |
| 10290c684–c6a4 | `[0x105696010]` 非空 → 0x1034372c0(r,[r+0x698]) → 0x102957910(world) | 世界绘制 |
| 10290c6a8–c6c0 | `[0x105695e38]`（HUD)非空 → 0x1029164c4(hud) → 0x102915eb4(hud,2,0) | 两批前置 HUD |
| 10290c6c4–c6d0 | 0x1034372c0(r,[r+0x6b0]) | 绑 Scene 表为合成目标 |
| 10290c6d4–… | 取 Combine 着色程序 `[r+0x1cf0]`，约 60 个按名常量 | 合成段（详见 p1-engine `evidence/INDEX-combine-constants.md`，本目录不重复抄） |
| 10290ceb0–cecc | HUD 线框对象 `[0x105695e48]` → 0x102931190 → 0x102931194(obj,0) | 合成后线框第 0 组 |
| 10290ced0–ced4 | `ldrb w8,[r+0x2a7]; tbnz` | AA 判据：AO_AntiAlias |
| 10290ced8–cee0 | `ldr s0,[r+0x158]; fcmp 0; b.ne` | EdgeBlur 字段 |
| 10290cee4–ceec | `ldr s0,[r+0x160]; fcmp 0; b.eq #10290d120` | Unsharp 字段；三者全 0 跳到 10290d120 |
| 10290cef0–… | 0x1034372c0(r,[r+0x6b8])；shader `[r+0x1cf8]`；gTexture0=[r+0x6b0] | AA 段写 AntiAlias 表 |
| 10290d120–d134 | 0x102931194(obj,1) → 0x1029313c4 | 合成后线框第 1 组 |
| 10290d138–d148 | `ldr s0,[r+0x12c]; fcmp 0; b.eq #10290d14c; bl 0x10290e7b0` | 泛光条件段；在最终拷贝之前 |
| 10290d14c–d158 | `cbz x19, #10290d2a8; mov x1,x19; bl 0x1034372c0` | 最终拷贝前绑显式目标（若有） |
| 10290d15c–d16c | `cbz w21, #10290d2b0; ldr x1,[r+0x1cc8]; bl 0x103437620(r,x1,0)` | 无显式目标时绑定后备目标 |
| 10290d170–d178 | 0x10343722c(r,0) | 状态归 0 |
| 10290d17c–d18c / d2c0–d2d4 | 见下 | 最终拷贝源选择 |
| 10290d194–d234 | g_Texture=[r+x23]、gDoBloom=[r+0x12c]、g_BloomTexture=[r+0x680]；0x10343a6d8(shader,0,0,0)；0x103437204(r,6,1,0,0)；0x10343aa90 | CopyDirect 最终拷贝（全屏 6 顶点） |
| 10290d238–d258 | HUD 非空 → 0x102915eb4(hud,3,x21[源表]) → 0x102916350(hud) → 0x102916240(hud) | 界面尾段 |
| 10290d25c–d26c | x19≠0 → 0x10343753c(r) → 0x103434b6c(x19) | 显式目标的收尾 |
| 10290d270–d2a4 | 栈保护检查（0x1047da000+0xb78）→ 返回 | — |

**跳过目的地（10290d14c 起）逐条复核 [E]**：从 10290c630 的直接目标 10290d14c 读起：
```
10290d14c: mov x0,x20
10290d150: cbz x19,#10290d2a8
10290d154: mov x1,x19
10290d158: bl 0x1034372c0
10290d15c: cbz w21,#10290d2b0
10290d160: ldr x1,[x20,#0x1cc8]
10290d164..d16c: bl 0x103437620
```
- `cbz w21, #10290d2b0` [E]：**w21==0（世界开关关）时不做后备目标绑定**，直接去 10290d2b0：置 w21=0，若 HUD 非空去 10290d240 做尾段；否则去 10290d25c。
- x19==0 的另一条：10290d2a8 `bl 0x10343753c` → `cbnz w21,#10290d160`；即无显式目标时先调 0x10343753c，再按 w21 决定是否绑定后备目标。
- 因而当 w21==0 且 x19==0 时，最终拷贝所用的当前目标就是上一次绑定留下的默认目标；w21==0 时只是不重新绑定。
- 结论表述改为（PIPELINE §2 的概括）：**无论世界开关是否打开，最终拷贝与界面尾段都在 w21==0 时照常执行**；w21==0 仅跳过清表、世界、两批前置 HUD、合成、AA、泛光，并跳过后备目标绑定。最终拷贝的源此时是 `r+0x6b0` 还是 `r+0x6b8` 仍按三个字段当前值判定（若三个字段非零而 AA 段没跑，会读到上一帧的 AntiAlias 表；这是读代码得到的分支行为，不是臆测——记 [P] 待运行确认是否会出现该组合）。

**最终拷贝源判定 [E]**：
```
10290d17c: ldrb w8,[x20,#0x2a7]; tbnz w8,#0,#10290d190
10290d184: ldr s0,[x20,#0x158]; fcmp s0,#0.0; b.eq #10290d2c0
10290d190: mov w23,#0x6b8
10290d194: ldr x21,[x20,x23]
...
10290d2c0: ldr s0,[x20,#0x160]; mov w8,#0x6b8; fcmp s0,#0.0; mov w9,#0x6b0; csel x23,x8,x9,ne; b #10290d194
```
即：AA 开关或 EdgeBlur 非零 → 0x6b8；否则 Unsharp 非零 → 0x6b8；否则 0x6b0。与 AA 段的进入判据逐位相同（区别是 AA 段里 AA 开关是字节判非 0，拷贝这里 `tbnz #0` 判最低位——字面上不同；写入源应为 0/1，记 [P] 注意）。

**合成段常量 [E]/[D]**：地址、名字、来源操作数逐条见 `work/p1-spec/p1-engine/evidence/INDEX-combine-constants.md`（72 行），本函数内按名取常量入口 0x10343a20c(shader, name) → 写 0x10343b308（标量）/0x10343b2a8（纹理）/0x10343b420（float2）/0x10343b440（float3）。五张纹理绑定在 10290c6e4–c774：g_TerrainTexture=[r+0x6c0]、g_TerrainAttributeTexture=[r+0x6c8]、g_SceneRGBTexture=[r+0x698]、g_ModulationTexture=[r+0x6a0]、g_MetaTexture=[r+0x6a8]，名字字串 VA 分别为 0x10417c28b/29c/2b6/2c8/2dc。AA 段在 10290cef0–d11c 的常量名串（0x62c、0x636、0x648、0x659、0x673、0x683、0x69c、0x6a9、0x6b6、0x6c7、0x6d7、0x6e6）与 g_OptionEdgeBlur 等对应，逐条见 p1-engine 索引。

**AA 段补充 [E]**：`[r+0x2a7]` 为字节，`cmp w8,0; fcsel s0,1.0,filed` 写 g_OptionAntiAlias（只写这一位），`[r+0x158]` 写 g_OptionEdgeBlur，`[r+0x15c]` 写 g_OptionEdgeBlurIntensity，`[r+0x160]` 写 g_OptionUnsharp，`[r+0x164]` 写 g_OptionUnsharpIntensity（偏移 0x164 而非 0x160 的相邻字段），`x22+0xf8` 写 2 个 float（g_BlurBorder 等，x22 是 r+0x10），`x22+0x100/0x104/0x108/0x10c` 写 g_BlurRadius/Smoothness/Intensity 等；`[x26+0x30]` 两整数转浮点取倒数写 g_AASampleSize（x26 由前段赋值为指向 r+0x5bc 或类似——实现时按 p1-engine ENG 对应核对）；最终 0x103437620(r,[r+0x1cd0],0) 绑另一纹理，状态 0，0x10343a6d8(shader,0,0,0)，0x103437204(r,6,1,0,0)，0x10343aa90。

**泛光调用点 [E]**：0x10290e7b0 在本函数唯一 BL 为 10290d148；调用入参 x0=r。其余细节 [D] 见 p1-engine ENG-18。

## 3. 帧驱动 0x1034f0654（证据 `evidence/caller-1034f0654.txt`）

按地址顺序 [E]：
- 1034f0678–684：`ldr x0,[0x105695e20]`（渲染单例）→ `ldr x8,[x0]; ldr x8,[x8,#0x50]; blr x8`（帧开始回调）。
- 1034f0690–6a4：`0x102caba98([0x105708000+0x280])` → `vt[0x40]()`；返回非 0 → `0x100c84c50([x19+0x30],0)`，跳到尾声（本帧不画）。
- 1034f06bc–6c4：`0x1034f15a4(x19)` → w19（0x1034f06c4 `mov x19,x0`）。
- 1034f06c8–…：0x102f655f0 / 0x103dc2d94 / 0x103236134 等资源释放；0x102c9edb4 查询写 w21（后文 1034f0754–77c 可见）。
- 1034f0800–814：`ldr x8,[x19]; vt[0x10]` → 帧前状态；0x103dc2800。
- 1034f0818–81c：`ldr x0,[x23]; bl 0x10290c570`（界面批次预备）。
- 1034f0820–850：`w1 = [appobj+0xc08]`（`ldrb`）；`x8=[0x1059eec000+0xca8]`（0x1059eeca8）；非空取 `[x8+0x120c]`（字节）否则 1；`and w2,w8,#1; mov x3,#0; bl 0x10290c5c0`（1034f0854）。
- 1034f0858–86c：0x102ca9a98()；0x1034351cc；0x1034351d0；0x103436be4(renderer)；0x1028de910；`[appobj+0xb48]+=1`。
- 后续 1034f0800 之前的分支（w19/w21/w8 状态）详见反汇编全文；帧驱动是连续单函数（0x1034f0654 起），不是旧记录所说的 0x1034f0854——**旧分册称「调用者 0x1034f0854」，0x1034f0854 是 BL 指令地址，函数入口是 0x1034f0654**；本册统一用 0x1034f0654。 [E]

另：0x1034f15a4 / 0x1034f0800 等子函数语义未逐条解（不属于渲染链主流程，记 [U]）。

## 4. 主循环调用的入口 0x1034ef744（证据 `evidence/caller-1034f0654.txt` 与 `evidence/frame-driver-head.txt`）

- 入口 0x1034ef744：`sub sp,#0xa0` 等（prologue 于 1034ef744–760），x0..x4 保存为 x24,x21,x22,x20,x19；1034ef780 取 `[0x105708000+0x280]` 做前置状态判断。函数体极长（含按 w22 多路分支），不是专用帧函数，而是消息/事件处理分派。
- 1034efc18–c6c 是到帧驱动的分支 [E]：
```
1034efc18: ldrb w8,[x24,#0x9d]; cmp #1; b.ne ...
1034efc24: adrp x26,#0x105610000; ldrb w8,[x26,#0xf98]; cbnz ...
1034efc30: ldrb w8,[x24,#0x93]; tbnz w8,#0,...
1034efc38: add x1,sp,#8; mov x0,x21; bl 0x100c85fa8; cbz w0,...
1034efc48: ldr w8,[sp,#0x10]; ldr w9,[sp,#8]; cmp w8,w9; b.le ...
1034efc58: mov w8,#1; strb w8,[x26,#0xf98]
1034efc60: mov x0,x24; bl 0x1034f0654; strb wzr,[x26,#0xf98]
```
即：app 对象字节 +0x9d==1；全局防重入字节 [0x105610000+0xf98]==0；+0x93 位 0 为 0；时间闸门 0x100c85fa8(sp+8 写两时刻，返回真且 sp+0x10 > sp+8) 通过 → 调帧驱动并置/清防重入字节。
- `find_bl_callers(0x1034ef744)` 为空 → 由间接调用进入（消息分派），免于被当作死代码。
- 时间函数 0x100c85fa8 的内部未读（只确认参数与比较） [U]。

## 5. 主循环第二入口 0x103519470（证据 `evidence/caller-103519470.txt`）

- 所属函数头 0x1035193d8：入口比较 `[x20+0x78]/[x20+0x7c]` 与 `[r+0x5cc]/[r+0x5d0]`，不等时先 0x1035195d0(r,x20) 再 0x103519714，然后置 `[x20+0x88]=1`；相等时不重建。
- 103519460–490：`0x10290c5c0(r, 0, 0, 0)`（x1=0、x2=0、x3=0）；然后 `0x10343753c(r)`、`0x103437a6c(r)`、`0x103437620(r, [x20+0x50], 0)`、`0x10343722c(r,0)` 等，再按 x20 的缓冲做自家界面/文字拷贝。
- 无 BL 调用者 → 间接调用。作用：另一条绘制入口（参数全 0，走无世界/默认目标路径）。是否用于截图/编辑器/初始化界面 [P]。

## 6. 清表、绑目标、收尾（`evidence/surfaces-ops.txt`、`evidence/fn-1034*.txt`）

- `0x103434bcc(surface, v0..v3)`：取全局渲染单例 `[0x105695e20]` 或 surface 的 RTV（surface+0x88）；调 `vt[0x190]` 传 4 个 float。帧函数调用时 v0–v3=0 → 清为全 0。 [E]
- `0x103434b6c(x0)`：`0x103437294(x0)`；返回 0 则 `0x103437850(x0)` [E，见 fn-103434b6c.txt]。
- `0x1034372c0(r,surface)`：缓存目标、设 RTV、调 vt[0x108]/[0x120]/[0x160]（具体语义 [P]）。
- `0x10343722c(r,idx)`：状态索引→选一组预置渲染状态（表 `[r+0x1c10]`，缓存 `[r+0x1c28]`，vt[0x118]）[E]。
- `0x103437620(r,surface,w2)`：绑定渲染目标（vt[0x90]；surface 字段 +0x1c/+0x40）[E]。
- `0x10343767c(r,buf)`：绑定缓冲（vt[0x98]）[E]。
- `0x103437944(r,idx,mode)`：按索引应用状态组 [E]。
- `0x103437204(r,count,1,0,0)` / `0x103437214(r,count,1,0,0,0)`：提交绘制（vt[0xa8] 前 walk [P]；参数可读出）。
- `0x10343a6d8(shader,w,h,flag)`：以表面尺寸或显式 w/h 做一次全屏绘制准备 [E/P]（见 fn-10343a6d8.txt）。
- `0x10343aa90(shader)`：绘制结束，释放该次 shader 绑定状态 [E]。
- `0x10343753c(r)`：目标/状态收尾（vt 调用）[E 调用点；内部 [P]]。
- `0x103437850(r)`：设常驻常量缓冲槽 5（r+0x1bd0）与两个常驻缓冲（r+0x1bf8、r+0x1c10）[E]。
- `0x1034376b4(r,flag)`：切换/恢复某状态标志 [E 调用点；内部 [P]]。
- `0x103437904(r,5)`：查特性级别表（Combine 变体判据，p1-engine ENG-17）[D]。

## 7. 呈现 0x103436be4（`evidence/present.txt`、`present-extra.txt`）

- 入口检查：`[0x10560b0a1]` 与 `[r+0x1941]`（或相邻字节）比较，变化则释放 `[r+0x1ab8]`、`[r+0x1aa8]`，调 0x1034357ac(r)（重建交换链，内部用 0x103dc2d94 工厂）并置位 [E]。
- `0x1028dc8d0(r+0x1930)` → x22（设备/上下文封装）；若返回等条件满足再调 0x1028dc3e4。
- `[r+0x1aa8]` 非空时：`w20` = 0x200 或 0（由 `[r+0x5dc]` 与 `[0x105695e28]+0x138` 位组合），通过 `vt[0x40](w21,w20)` 调 Present。
- `w20<0`：比较 0x887a0005 等错误码；logger 0x102f8de48 打印 `"TDrawSystemD3D11::Paint: Present failed, hresult = %08x"`（0x1042260b2）或 `"IDXGISwapChain::Present: hresult = 0x%08x, Device lost reason = 0x%08x"`（0x1042260f9）；错误码存 `[0x10560b000+0x8c0]` 去重打印 [E]。
- 尾声：`0x102a32d40()` 取时间 → `[r+0x1ab0]`；`[r+0x718]+=1`（呈现计数）；另有 `[r+0x1c98]` 等时刻字段 [E]。
- 未逐条：0x1034357ac 的完整重建、vt 表背后的 D3D 调用 [U]。
- 0x1034351cc / 0x1034351d0 / 0x102907008 / 0x1034351d4：纯 `ret` [E]。

## 8. HUD 批次（`evidence/hud-102915eb4.txt`、`hud-helpers.txt`、`fn-10291612c.txt`、`fn-102916398.txt`、`fn-1029164d4.txt`、`fn-102915f38.txt`）

- **0x1029164c4(hud)** [E]：`ldar w8,[hud+0x7b4]; cbz → ret`；否则 `vt[0x38](renderer,1,1)` begin pass → 0x1034372c0(r,[r+0x698]) → 0x1034376b4(r,1) → 0x10343722c(r,2) → 0x103437620(r,[hud+0x7d0],0) → 0x10343767c([hud+0x7d8]) → shader `[hud+0x7e0]`?（见 fn 文件，此处以 fn-1029164d4.txt 为准）→ 0x10343a6d8 用 SceneRGB 宽高 → 0x103437204(r,[hud+0x7b4],1,0,0) → 0x10343aa90 → 0x10343722c(r,0) → end pass → `stlr wzr,[hud+0x7b4]`。**持久覆盖层批次**。
- **0x102915eb4(hud,x1,x2)** [E]：先 `0x10290c570(r)`（r 来自全局 `[0x105695e20]`）；`cmp w21,3`：等 → `0x10291612c(hud,r)` 后清零 `[hud+0x1c0]`；不等 → `0x102915f38(hud,r)` 后清零 `[hud+0x1b8]` 与 `[hud+0x1bc]`（`stlr`）。x2 未使用于该分支（保留形参）。
- **0x102915f38** [E]：若 `[hud+0x1b8]` 与 `[hud+0x1bc]` 都为 0 直接到尾声；否则 begin pass(1,1)、RT=r+0x698、0x1034376b4(r,0)、状态 2；shader `[hud+0x20]`；常量 `[hud+8]` = float2(SceneRGB 的宽、高)（`ldr d0,[r+0x6a8+8]; ucvtf`）；纹理 `[hud+0x10]` = `[r+0x6a8]`（Sprite depth/meta）；两组计数分别处理：`[hud+0x1b8]` 用缓冲 `[hud+0x1e0]`/`[hud+0x1f0]`，`[hud+0x1bc]` 用 `[hud+0x1e8]`/`[hud+0x1f8]`；各 `0x103437620(r,buf,0)`、`0x10343767c(vbuf)`、`0x103437214(r,6*(cnt>>2),1,0,0,0)`（原文：`lsr #2; add w8,w8,w8,lsl #1; lsl w1,w8,#1` = 6×(cnt>>2)）；结束状态 0 → end pass。**合成前待画 HUD 批次**。
- **0x10291612c** [E]：`[hud+0x1c0]==0` 直接尾声；否则 0x1034376b4(r,0)、0x103437620(r,[hud+0x200],0)、0x10343767c([hud+0x208])；shader `[hud+0x28]`；常量 `[hud]` = float2([r+0x5d4],[r+0x5d8])（当前视口整尺寸）；0x10343a6d8(shader, SceneRGB? 实际读 `[r+0x698]` 的 w/h 或 0,0,0 若空，1)；`0x103437214(r, 6*(cnt>>2), 1,0,0,0)`；末尾 `0x10343aa90`。**画到当前绑定目标**（调用时已由最终拷贝或 AA 段绑定）。
- **0x102916350(hud)** [E：fn-102916398 为其实体]：`[hud+0x198]==0` → 去 `0x10343722c(r,0)` 并返回；否则先 `0x103444130(hud+0x1a0,...)`（hud-helpers 里 0x102916350 本体）→ 0x102916398：0x1034376b4(r,0)、0x103437620(r,[hud+0x1a8],0)、0x10343767c([hud+0x1b0])；shader `[hud+0x18]`；0x10343a6d8(shader, 视口 w/h, 1)；0x103437214(r, 6*(cnt>>2),1,0,0,0)；0x10343aa90；0x10343722c(r,0)；清零 `[hud+0x198]`。
- **0x102916240(hud)** [E 见 hud-helpers 尾部]：44 组、每组 0x28 字节、单组计数 `(end-start)>>5` 乘魔数 0x3333…，≥0x401 归零；对每组调 0x103dc415c 落盘、最后 0x1034440dc；清 `[hud+0x210]`。**文字/小部件块落盘**，不直接画。
- **0x10290c570(r)** [E]：`ldr w8,[r+0x720]; ldr w9,[r+0x718]; cmp; b.eq ret`；`ldr x0,[0x105695e38]; cbz ret`；调 `0x10291645c(hud)`；`str w9,[r+0x720]`。即「帧计数（呈现计数）变了且 HUD 存在才同步一次」。
- **0x102931194(obj,x1)** [E]：索引组在 `obj + 0xd0 + x1*0x18`（计数）与 `+0x118 + x1*4`（清零处可反推）；非零时：0x1034376b4(r,0)；0x10343722c(r,2)；0x103437620(r,[obj+0x88],0)；0x10343767c([obj+0x90])；视口 `[r+0x65c]` 尺寸；shader `[obj+0x190]`；纹理 `[obj+0x1a0]`=[r+0x6a8]；常量 [obj+0x1a8]=[r+0x5f8]（float2）、[obj+0x1b0] 视角、[obj+0x1b8] 四元（由 r+0x16c 缩放算）、[obj+0x1c8]=r+0x16c；再遍历组内顶点列表（每项 texIndex, count）绑 `[obj+0x70 + tex*8]` 后 `0x103437214(r,6*(n>>2),1,0,0,0)`；清 `[obj+0x118+x1*4]`。该对象由全局 `[0x105695e48]` 持有，独立于常规 HUD 对象 `[0x105695e38]`。**线框/线条批次**。
- 0x102931190、0x1029313c4 为薄包装（见 evidence）。

## 9. 表面创建 0x10290ad10（`evidence/surface-create-0x10290ad10.txt`）

字段落点与所用字串（全部 [E]，字串索引为 `0x10417c000+offset`）：0x6b0←`+0x13e`；0x6b8←`+0x14c`；0x6c0←`+0x15e`；0x6c8←`+0x175`；0x6d0←`+0x18f`；0x698←`+0x1b1`；0x6a0←`+0x1c3`；0x6a8←`+0x1d2`；0x680/0x688←`+0x1ef`（两次，尺寸减半）。对应 p1-engine 已读字串：「Scene Surface」「AntiAlias Surface」「Terrain render surface」「Terrain attribute surface」「WaterBeach Blend Strength Surface」「Scene RGB Surface」「Shadow Surface」「Sprite depth/metadata buffer」「quarter Surface」×2。字段 0x690/0x694=宽/高（池），0x698 等为表面对象指针。

## 10. 与 p1-engine 证据的对照及修正

| 旧记录 | 本轮事实 | 状态 |
|---|---|---|
| 「调用者 0x1034f0854」 | 该地址是 BL 指令；函数入口 0x1034f0654 | [E] 修正 |
| 「帧末 0x10290e7b0 泛光在 HUD 与 0x103434b6c 之后」 | 0x10290d138–d148 在 0x103437620/最终拷贝之前；HUD 尾段 0x10290d238–d258 在其后 | [E] 修正 |
| 「合成后 0x102915eb4(hud,2,0)」（旧记录顺序） | 实际在 10290c6a8–c6c0 合成之前；只有 `hud,3,src` 在最终拷贝后 | [E] 修正 |
| 「0x102907008 渲染目标准备」 | 一条 `ret`，返回 r+0x10 | [E] 修正 |
| 「0x103437944(this,3,1)」在合成末 | 确认：10290cea4–ceac `mov w1,3; mov w2,1` | [E] 一致 |
| 「0x1034351d4 为 ret 桩」 | 0x1034351cc、0x1034351d0 已确认 ret；0x1034351d4 属下一个函数首址，旧记录写法有误 | [E] 修正 |
| 「世界入口被调用后直接 HUD」 | 中间还有 `cbz [0x105696010]` 空判断（世界对象空则跳过世界绘制但仍继续） | [E] 补充 |

## 11. 未解清单（本轨道范围内）

1. `0x102903b90`、`0x102906478` 两个派生计算（仅知道调用条件与位置）。
2. `0x10290d2dc` 上传体的完整分支。
3. 所有 D3D 后端虚表实现（状态、深度、混合、采样器）；本册只追到渲染系统对象的转发函数。
4. `0x1034ef744` 完整消息表、0x1034f15a4/0x1034f0800 等子函数语义、时间闸门 0x100c85fa8 内部。
5. 第二入口 `0x103519470` 的调用方与用途（截图/初始化等）。
6. `[0x105695e48]` 线框对象的构造与 0x1029313c4 内部。
7. HUD 44 组文字块各自数据来源。
8. `0x1034357ac` 交换链重建细节与失败处理。
9. `[r+0x6b0]/[r+0x6b8]` 在 w21==0 条件下的旧帧残留语义（静态分支可见，需运行确认是否会出现）。

## 12. 证据文件与脚本

| 文件 | 内容 |
|---|---|
| `evidence/frame-0x10290c5c0-full.txt` | 帧函数全文 |
| `evidence/caller-1034f0654.txt` | 帧驱动全文（0x1034f0654 起） |
| `evidence/frame-driver-head.txt` | 0x1034ef744 分派器与到帧驱动的分支 |
| `evidence/caller-103519470.txt` | 第二入口所在函数全文（0x1035193d8 起） |
| `evidence/callers-state.txt` | BL 调用者扫描结果汇总 |
| `evidence/hud-102915eb4.txt`、`hud-helpers.txt` | HUD 各函数全文 |
| `evidence/fn-102915f38.txt`、`fn-10291612c.txt`、`fn-102916398.txt`、`fn-1029164d4.txt` | HUD 子函数 |
| `evidence/present.txt`、`present-extra.txt` | 呈现函数与交换链重建 |
| `evidence/surfaces-ops.txt` | 清表、绑目标、状态与提交转发函数 |
| `evidence/optionmap-head.txt` | 选项映射入口、0x102907008、UV 表入口 |
| `evidence/surface-create-0x10290ad10.txt` | 9 张表面创建 |
| `evidence/fn-10290c360.txt`、`fn-10290d2dc.txt`、`fn-102906398.txt`、`fn-102907008.txt` | 帧前段各函数 |
| `evidence/fn-103437850.txt`、`fn-103437904.txt`、`fn-10343a6d8.txt` | 常驻缓冲、特性查询、全屏绘制准备 |
| `evidence/world-0x102957910.txt`、`world-pass-0x102957e94.txt` | 世界入口（与 world-next 交叉核对用） |
| `scripts/lib.py`、`disfn.py`、`xref.py`、`srefs.py`、`fieldscan.py`、`ptrref.py`、`macho.py` | 只读反汇编脚本 |

## 13. 第二轮补证（2026-12-29 06:0x，对应 PIPELINE.md v2）

> 本轮按 lead 指示，把 §11 未解清单中可在静态分析内闭合的条目补全；每项均以指令为准，并对上一轮记录中因解码粗糙而误判的语义做了更正（加粗行）。

### 13.1 绑定与转发函数语义更正（`evidence/task2-bind-helpers.txt`、`task2-target-helpers.txt`）

| 函数 | 读法（入参 → 设备虚方法 → 对应 D3D12 接口） | 结论 |
|---|---|---|
| **0x103437620(r, buf, slot)** | 解析参数：x2=槽号，x3=计数 1，x4=视图结构 {ptr=[buf+0x40], size=[buf+0x1c], stride=buf+0x50?}；调用设备 vt[0x90] | **IASetVertexBuffers（设置顶点缓冲）**。上一轮记「绑渲染目标」错误，已更正。帧函数中三次调用分别绑 PositionedScreenVB（最终拷贝）、WholeSurfaceVB（AA）、ScaledGameViewVB（合成）。 |
| 0x10343767c(r, buf) | vt[0x98]，入参 [buf+0x68]、[buf+0x70] | IASetIndexBuffer（索引缓冲） |
| 0x1034372c0(r, surface) | vt[0x108]（OMSetRenderTargets）+ vt[0x160] 视口；缓存 r+0x1c70..1c84 | 绑渲染目标并设视口 |
| 0x10343753c(r) | 以 r+0x1ab8（交换链后备缓冲 RTV）走同一缓存/绑定路径 | 绑**默认目标**（后备缓冲）并设视口 |
| 0x10343722c(r, idx) | 查 r+0x1c10[idx] → 缓存 r+0x1c28 → vt[0x118] | 选一组预置管线状态（D3D12 RSSetState 类） |
| 0x103437944(r, w1, w2) | w2≠0 走 0x10081b3e4 反射路径，否则直接以 w1 索引后 vt[0x40] | 绑定着色程序常量/参数组 |
| 0x103437a6c(r) | vt[0x190]，传 r+0x1ab8 与 0x104280180 的 4 个 float | 默认目标上的全屏视口/目标相关参数 |
| 0x10343a6d8(shader, w, h, flag) | 取设备与全局量；按 shader+0x1d0 判是否用传入 w/h 或目标尺寸算缩放 | 一次全屏绘制准备（写视口/裁剪常量） |
| 0x10343aa90 | 释放该次 shader 绑定状态 | 绘制收尾 |
| 0x103437204(r, count, 1, 0, 0) | vt[0xa8]，以 count 提交 | 提交绘制 |
| 0x102931190 / 0x1029313c4 | 均为 `ret` | 空桩；绘制只在 0x102931194 |

### 13.2 三张顶点缓冲（字串与构造点）

- 0x10417c24a `PositionedScreenVB`：6 顶点，构造于 0x10290be5c，对象存 r+0x1cc8；最终拷贝 0x10290d160 绑定。
- 0x10417c25d `WholeSurfaceVB`：6 顶点整屏四边形，构造于 0x10290bf30，存 r+0x1cd0；AA 段 0x10290d0d0 绑定。
- 0x10417c27a `ScaledGameViewVB`：6 顶点、顶点声明 0x18、对象 0x70 字节，构造于 0x10290c3f8/430，存 r+0x1cd8；合成段 0x10290ce50 绑定。重建函数 0x10290c360：比较 [r+0x16c] 与全局 0x104d2f000+b38..b48 的四整数，一致则跳过，否则重算四角位置与 uv。

### 13.3 最终拷贝目标/源的精确路径（`evidence/frame-0x10290c5c0-full.txt` 0x10290d14c–d178）

- 0x10290d14c `mov x0,x20; cbz x19,#0x10290d2a8`。
- 0x10290d2a8 `bl 0x10343753c; cbnz w21,#0x10290d160; b 0x10290d2b0`。⇒ **x3==0 时默认目标绑定无条件发生**（与 w21 无关）；仅 0x10290d160 的 `bl 0x103437620(r,[r+0x1cc8],0)`（绑定 PositionedScreenVB）在 w21==0 时跳过。
- 0x10290d2b0：`mov x21,#0; ldr x0,[x25]; cbz x0,#0x10290d25c`（HUD 空则直接收尾），否则 0x10290d240（三连 HUD 尾段调用）。
- 源选择：0x10290d17c–d1f8，`[r+0x2a7]` 按位或 `[r+0x158]`、`[r+0x160]` 判断 → r+0x6b8（AntiAlias）或 r+0x6b0（Scene）。
- x19≠0 时末尾 0x10290d260：`bl 0x10343753c` → `bl 0x103434b6c(x19)`（0x103437294：缓存目标等于 x19 则 ret，否则重设）。

### 13.4 时间闸门 0x100c85fa8（`evidence/task2-timegate.txt` 等）

- 调 0x100c85880(x0,x1)：校验非空、8 字节对齐、`[x0+0xc]==0x1d`；0x100c59cec(x0,0) 读 4 个 float，`fcvtzs` 转 int，经 0x100bea2a0 打包写入 x1 的 4 个 int（stp w1,w2,[x0]; stp w3,w4,[x0+8]）；返回 1，失败记日志返回 0。
- 然后 `ldp d1,d0,[x1]; sub v0.2s, v0.2s, v1.2s; str d0,[x1+8]; str xzr,[x1]`：取后 2 个分量减前 2 个分量。
- 调用方 0x1034f0654：`ldr w8,[sp+0x10]; ldr w9,[sp+8]; cmp w9,w8; b.gt skip` → **仅当时间差第二分量 > 第一分量（时间在前进）才进入帧函数**；首帧或时间不前进则整帧跳过。

### 13.5 选项映射两个「派生计算」= 颜色校正配置加载/插值，调色板上传两张纹理（`evidence/task2-opt-uv.txt`、`task2-palette.txt`）

- 0x102906398：`[+0x2e9]==1` → 调 0x102903b90（重建配置数组 +0x2c0/+0x2c8，每项 0x110；函数内字串 `colorcorrection_json\colorcorrection.json`；解析填数组，页面 0x10299c954 为解析器）。`[+0x2e4]` 符号位清为 0 时调 0x102906478：读 `+0x164`（目标值）与 `+0x2e0`（当前值），因子 `t=(164-2e0)/(1000*2e4)`，在配置数组索引 `+0x2d8`/`+0x2dc` 间按字段（+0x50..+0x7c、+0x10c）线性插值写回。`+0x295==1` 为特殊分支（比较 +0x2d8 与可用项数）。
- 0x10290d2dc：第一张纹理 r+0x1cb8：触发条件 `[r+0x5a0]` 位 0 或 `[r+0x5a1]==1`；经 0x103440fd4 映射；拷 4 组环缓冲块（r+0x318(+0xc 头)、0x328、0x338、0x348 一带）各 0x400 字节（256 个 32 位色）；清 5a0；`[r+0x5a1]==1` 时再传一段并清 5a1、调 0x1034411e0 解锁提交。第二张纹理 r+0x1cc0：触发 `[r+0x5a2]` 位 0 或 `[r+0x5a0]==1`；按偏移表 r+0x3a0[i]（i=0..63）逐块 0x1000 字节共 64 块拷入映射缓冲；解锁清 5a2；ret 0x10290e7a0，紧接泛光 0x10290e7b0。

### 13.6 交换链重建 0x1034357ac（`evidence/present-extra.txt`）

- 释放旧对象 → 工厂 [r+0x1a80] → 建描述 → vt[0x50]（CreateSwapChainForHwnd 类）写 r+0x1aa8，失败 0x10298a2c0 记行号；vt[0x48] 取 buffer 0 → r+0x1ab8（出参 r+0x1ab8 由函数参数 x20 带入）；vt[0x50] GetDesc → 宽高写 r+0x1ac0/+0x1ac4；vt[0x28] 传 `w<<1, h<<1` 通知渲染器尺寸变化。⇒ **r+0x1ab8 = 交换链后备缓冲 RTV**。

### 13.7 第二入口 0x1035193d8（`task2-second-entry-full.txt`、`task2-second-entry-xref.txt`）

- 无任何直接 BL 调用者；数据段无该入口指针静态引用。结构：`[self+0x30]` 空 → 返回 0；比较 `[renderer+0x5cc/5d0]` 与 `[self+0x78/7c]`，变了 → 0x1035195d0 重建主四边形（映射 [self+0x50]，按视图比例写四角 uv）并置 [self+0x88]=1；若非零 → 0x103519714 重建列表（[self+0x38] 链表每项 0x20 字节），清标志。然后 `0x10290c5c0(renderer,0,0,0)`（世界/缓冲关、无显式目标 → 只跑前段 + 最终拷贝 + 界面尾段）。随后绑默认目标、全屏 shader [self+0x40] 纹理 [self+0x30]+0x118；再绑 [self+0x58]、遍历列表项（绑纹理 item[0]、常量 item+8、shader [self+0x48]）每项画 6 顶点；调桩 0x1034351cc/1d0；呈现 0x103436be4；返回 [self+0x30]≠0。**用途判定：默认后备缓冲上的纯 2D 合成入口（等宽缩放 + 黑边 + 列表图块），调用方未知。**

### 13.8 文字块 44 组遍历与四路界面封档（`task2-hud240.txt`、`fn-1029164d4.txt`）

- 0x102916240：加锁 0x103dc2944(hud+0xa10)；`[hud+0x210]==0` 或 0x103443f54 映射 [hud+0x218] 失败 → 清标志直接尾；否则 44 组（w23=0x2c）：rodata 0x105a4a6f4 的 u32 表 {0,1,4,5,10,12,15,17,20,24,28,33,36,40,44,48,...} 为每组起点；组 i 起止指针 `[hud+0x230 + i*0x18]` 与 `[..+8]`；记录 0x30 字节（/0x30 用 `>>5 * 0x3333333333333334>>64` 魔数）；项数写 `[hud+0x648 + i*8]`；累计和超 0x401 → 该项数 0、指针复位、不拷；否则 0x103dc415c 拷至映射缓冲偏移 = 累计×0x28；结束 0x1034440dc 提交、清 [0x210]、解锁 0x103dc2950。**44 组语义由写入方决定**（记 [U]）。
- 0x10291645c：四处封档 `0x103444130(a,b,c)`：(hud+0x1e0,1c8,1b8)、(1e8,1d0,1bc)、(200,1d8,1c0)、(7d0,7b8,7b4)；随后存 [r+0x720]=[r+0x718]。
- 0x1034f0654 调帧函数参数确认：w1=[appobj+0xc08]；w2 = [x8+0x120c]（x8=[0x1059eec000+0xca8]），为 0 时默认 1，`and #1`；x3=0。

### 13.9 本轮写入的证据文件

`task2-bind-helpers.txt`、`task2-target-helpers.txt`、`task2-opt-uv.txt`、`task2-palette.txt`、`task2-hud240.txt`、`task2-timegate.txt`、`task2-timegate2.txt`、`task2-timegate3.txt`、`task2-second-entry-full.txt`、`task2-second-entry-xref.txt`、`task2-e48-scan.txt`。PIPELINE.md 已同步为 v2（含 §6 差异更正表）。
