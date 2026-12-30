<!-- r54:nav:start -->
# P01 §6–§8 更正、边界与证据索引

> r54 金字塔篇文件 · **V01-C04** · 所属卷：[V01　总流程：一帧从入口到屏幕](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L360–L415（56 行） |
| 原文字节 | 7,506 |
| 本篇原文 sha256 | `f505c8a9ad98a8d01e0260815a495ccf445ae9919444bb5f2edff362a00cc466` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V01-C03](03-batching-loop-present.md) · 下一篇：[V02-C01](../v02-state/01-overview-zoom-tiers.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L360　6. 与旧规范（p1-engine）的差异与更正
- L378　7. 已证 / 未证边界
- L396　8. 证据索引（本目录）

<!-- r54:nav:end -->
<!-- r54:src:start -->
### 6. 与旧规范（p1-engine）的差异与更正

| 项 | 旧表述 | 本轮更正 / 确认 |
|---|---|---|
| 泛光位置 | 总表把泛光列在界面尾段之后（第 9 段） | 帧函数实际在抗锯齿之后、最终拷贝之前（0x10290d138–d148）；「最后一步」是最终拷贝合入泛光。 |
| 两个「世界后处理」 | 语义未解（U-02） | 已解：0x1029164c4 是持久 HUD 覆盖层落盘；0x102915eb4 是两组待画 HUD 批次（合成前，x1≠3）与线框批次（拷贝后，x1==3）。 |
| 0x102907008「渲染目标准备」 | 未解调用点 | 是 `ret` 空函数；返回 x0=r+0x10 供合成段取字段。 |
| 最终拷贝目标 | 未区分 | x3≠0 绑 x3；x3==0 先 0x10343753c 绑交换链后备缓冲（r+0x1ab8）。 |
| 最终拷贝源 | 未区分 | AA 最低位/EdgeBlur/Unsharp 任一非零 → AntiAlias 表；否则 Scene 表。 |
| 界面尾段时机 | 统称「界面尾段」 | 分两批：合成前两批（持久覆盖层 + 待画批次）；合成后三步（线框、[0x198] 批次、文字块落盘）再收尾。 |
| 0x103437620 语义（本册第一版误写） | 当作「绑定渲染目标/后备目标」 | **更正**：设备虚方法 0x90 的入参是 3 个描述量（缓冲指针、大小、步长）→ D3D12 的 IASetVertexBuffers，即设置顶点缓冲。三张缓冲：PositionedScreenVB（最终拷贝）、WholeSurfaceVB（AA）、ScaledGameViewVB（合成）；HUD 与第二入口用的 `[hud+0x200]` 等同样是各自的顶点缓冲。 |
| 0x10343767c | 未明 | 索引缓冲绑定（vt[0x98]，缓冲+0x68 指针、+0x70 大小）。 |
| 0x1034372c0 | 未明 | 绑渲染目标（vt[0x108]）+ 视口（vt[0x160]），缓存 r+0x1c70..1c84。 |
| 0x10343753c | 「状态收尾」 | 绑定默认目标（r+0x1ab8）并设视口（与 0x1034372c0 同一缓存三元组，x1=x3==0 时的分支）。 |
| 0x103437944 | 「应用渲染状态组」 | 以 w1 索引、w2 决定反射路径（0x10081b3e4），调 vt[0x40] 绑定/提交着色程序常量或参数组；参数语义按调用点记录。 |
| 0x102931190 / 0x1029313c4 | 线框绘制（旧称 HUD 线框） | 两者均为 `ret` 空桩；真正的绘制只在 0x102931194，是世界粒子批次（见 r52/spec-ui FULL-UI-SPEC UI-28）。 |
| 0x103434b6c | 「传回后端收尾」 | 0x103437294(x3)：与当前缓存目标比较，不同则经 0x103434b6c 走 0x103437850 类快速重设（读码：0x103434bbc 取 surface+0x88 的 RTV，0x103437850 为绑定常驻资源）。 |

### 7. 已证 / 未证边界

**已证（引擎，逐指令）**：帧函数全部顶层顺序与每个条件跳转（含世界关时的完整跳过路径与默认目标绑定路径）；三张清表对象与清法；合成段五张输入纹理名、输出表与顶点缓冲；抗锯齿进入条件、源/目标与顶点缓冲；泛光的调用点与它在拷贝之前；最终拷贝的源/目标选择与三个常量；界面四类批次的缓冲、计数、着色程序与目标；文字块 44 组、每条 0x30 字节、累计上限 0x400 的遍历；0x10291645c 的四处封档；0x1034f0654 的调用顺序与参数来源；0x1034ef744 分派器与时间闸门 0x100c85fa8 的结构与判据；0x103436be4 的调用链与错误码路径；0x1034357ac 的交换链/后备缓冲重建主路径；0x103437620/0x10343767c/0x1034372c0/0x10343753c 的语义与 D3D12 对应；调色板上传两张纹理、四种触发与块大小；0x102903b90/0x102906478 是颜色校正配置的加载与插值；第二入口 0x1035193d8 的完整语义与「无直接调用者」；0x10290c360 是 ScaledGameViewVB 的重建。

**已证（数据/既有分册）**：表面尺寸倍率与格式选择器（ENG-16）；画质选项到字段的映射与默认（ENG-12/14）；Combine 变体判据（ENG-17）；泛光抽头档位（ENG-18）。

**未证 / 未解（均标注边界与后续路径）**：
1. 第二入口 0x1035193d8 的调用方（无 BL/无静态指针 → 可能由运行期虚表或未用路径）；需在运行期定位其对象构造点或由 UI/状态线在设置/视频界面的对象表中查。
2. 文字块 44 组中各组的语义与写入方（渲染侧只给出遍历规则）；需 `r52-spec-ui` 从 HUD 写入函数逐组反查。
3. ~~线框对象 `[0x105695e48]` 的构造方与两个索引组的语义；同上由 UI/选择线补。~~ 第三轮已改判闭合：该对象是世界粒子发射器管理器（旧称 HUD 线框，见 r52/spec-ui FULL-UI-SPEC UI-28），两组索引是两批粒子发射器列表。
4. 世界开关关时最终拷贝对旧 AntiAlias 表的采样（静态分支确定，运行期是否出现待确认）；以及首帧未初始化状态。
5. 颜色校正插值中 `+0x295` 分支的完整逻辑（已读 102906478 的前 0x40 行，余下为字段逐个 fmla，结构一致）；0x102903814 的逐条映射（p1-engine ENG-12）。
6. `[0x1059eeca8]+0x120c` 的写入方（STRB 扫描未命中）与 `[appobj+0xc08]` 的写入方。
7. 交换链重建失败分支的完整错误文案与恢复（已见两处 logger 记录）。
8. 后端虚表（MacDoze D3D12-on-Metal）内部实现；本册只到前端虚方法调用与 D3D12 接口名对应层。
9. 时间源对象 x0 的类型与初始化（跨到引擎时间线分册；闸门判据已定）。
10. `0x10343a6d8` 全部内部（已读到：取设备与全局常量；按 shader+0x1d0 判是否按给定尺寸算 DPI 缩放，随后写视口/裁剪类常量并调 vt[0x70] 提交整理；逐步属于后端调用约定，未到 D3D 级别）。

### 8. 证据索引（本目录）

- `EVIDENCE-NOTES.md`：逐函数证据、地址、读法、第二轮新增证据与更正记录。
- `evidence/frame-0x10290c5c0-full.txt`：帧函数全文（838 行）。
- `evidence/caller-1034f0654.txt`、`evidence/frame-driver-head.txt`：帧驱动与主循环分支。
- `evidence/hud-102915eb4.txt`、`evidence/hud-helpers.txt`、`evidence/task2-hud240.txt`、`evidence/fn-10291612c.txt`、`evidence/fn-102916398.txt`、`evidence/fn-1029164d4.txt`、`evidence/fn-102915f38.txt`：HUD 各批次实现与 44 组遍历。
- `evidence/present.txt`、`evidence/present-extra.txt`：呈现与交换链重建。
- `evidence/surfaces-ops.txt`、`evidence/task2-bind-helpers.txt`、`evidence/task2-target-helpers.txt`：清表、绑目标、绑缓冲、绑常量转发函数的逐指令实现。
- `evidence/optionmap-head.txt`、`evidence/task2-opt-uv.txt`、`evidence/task2-palette.txt`：选项映射、颜色校正两函数、调色板上传、ScaledGameViewVB 重建。
- `evidence/task2-timegate*.txt`：时间闸门及其子函数。
- `evidence/task2-second-entry-full.txt`、`evidence/task2-second-entry-xref.txt`：第二入口全文与调用者扫描。
- `evidence/surface-create-0x10290ad10.txt`：9 张表面创建。
- `evidence/caller-103519470.txt`、`evidence/callers-state.txt`、`evidence/fn-*.txt`、`evidence/world-*.txt`：辅助证据。
- 脚本：`scripts/lib.py`（Mach-O 解析、capstone 封装、BL 调用者扫描）、`scripts/disfn.py`、`scripts/fieldscan.py`、`scripts/srefs.py` 等。

> 更正记录（2026-12-29）：原称 `[0x105695e48]` 为「HUD 线框对象」有误；据 `r52-spec-ui` 第三轮改判（FULL-UI-SPEC UI-28），该对象是世界粒子发射器管理器（ParticleManager），帧内 M、O 两处提交属世界粒子批次，非界面线框；本册相应称呼已改为「世界粒子批次」，地址与判据不变。


---

<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V01-C03](03-batching-loop-present.md) · 下一篇：[V02-C01](../v02-state/01-overview-zoom-tiers.md)
<!-- r54:nav:end -->
