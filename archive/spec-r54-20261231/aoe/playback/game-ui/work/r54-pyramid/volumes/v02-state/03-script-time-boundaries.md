<!-- r54:nav:start -->
# P02 §4–§8 脚本接口、视图结构、时间与边界

> r54 金字塔篇文件 · **V02-C03** · 所属卷：[V02　状态、时间、镜头与投影](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L549–L607（59 行） |
| 原文字节 | 5,357 |
| 本篇原文 sha256 | `eeed021944e18881b9733a0243033166bfc1f258fb057c891acb9e034b5fae2d` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V02-C02](02-camera-zoom.md) · 下一篇：[V03-C01](../v03-world-render/01-overview-surfaces.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L549　4. 脚本接口（对回放/剧本可见）
- L551　SCRIPT-01 xsGetPlayerColor / xsSetViewPosition / xsUnsyncGetZoom / xsSetZoom｜已证（引擎）
- L560　5. 视图与缩放/投影相关的其它结构
- L562　VIEW-01 视图对象构造与引用｜已证（引擎）
- L570　6. 时间与状态（本机静态线索 + 已验证数据）
- L572　TIME-01 每帧/每秒时长字段（渲染侧）｜已证（引擎）
- L578　TIME-02 回放帧与时间（数据层，旧结论保留）｜已证（数据，旧）
- L586　7. 待证与缺项（如实列出）
- L599　8. 证据与复现

<!-- r54:nav:end -->
<!-- r54:src:start -->
### 4. 脚本接口（对回放/剧本可见）

#### SCRIPT-01 xsGetPlayerColor / xsSetViewPosition / xsUnsyncGetZoom / xsSetZoom｜已证（引擎）

- 注册表（`0x1034c1340` 起）：`xsSetViewPosition(int playerId, BVector position, int duration)`（0x1034d1610）、`xsUnsyncGetZoom(int playerId)`（0x1034d1760）、`xsSetZoom(int playerId, float zoom, float duration)`（0x1034d1830）。
- `xsSetViewPosition`：`playerId!=-1` 时与当前玩家号比对，不等返回 0；取本地 view（`0x10337f164`）；`duration≥1` → `0x103412814`（平滑，从来不是别的函数）；`duration≤0` → `0x103401a7c`（写 int16 目标）+ `0x103401918`（立即到位，浮点）。返回 1。
- `xsUnsyncGetZoom`：若高精度日志开关（`0x105708000+0x7a8+0x2d`）非零则向 `0x102f8de48` 写一条日志；`playerId==−1` 或等于本地玩家号时返回 `[view+0xaa8]`（当前缩放，float），否则返回 `−1.0`。已读全（`0x1034d1760–0x1034d1828`）。
- 旧 EXE 的 CAM-02 与此一致（同签名、同分派）；本机已独立证实。

---

### 5. 视图与缩放/投影相关的其它结构

#### VIEW-01 视图对象构造与引用｜已证（引擎）

- 唯一构造调用者 `0x102fe4ec4` 调 `0x102f9f5c4`；构造函数内 `0x102f9fa08` 为子构造（返回结构体）。构造时 `+0xaac` 初值由 `0x102cb40d8` 给出（§1），并生成顶点表 `+0x40..`（§1 VIDEO-02）。本机全局单例对象指针存于 `0x105708000+0x280`；取当前 view 的函数 `0x102c9edb4` 返回该单例的 `+0x550` 字段（即 view 指针）。
- 未证：视图对象与旧 EXE 的「镜头对象 +0xb30」的字段映射不是一对一的（本机缩放字段是 `+0xaa8/+0xb10/+0xb20/+0xb28`，位置字段是 `+0x210`，而旧 EXE 位置是 `+0x228/+0x22c`）。两者为不同版本/不同结构，**规则按语义对齐，不按偏移对齐**。
- 视图可见范围/裁剪：本轮在 arm64 版本未定位等价于旧 CAM-21 的可见格范围计算；旧结论（`0x15c0f40` 写入 `+0x1c8..+0x1fc`）仅作旧 EXE 依据。

---

### 6. 时间与状态（本机静态线索 + 已验证数据）

#### TIME-01 每帧/每秒时长字段（渲染侧）｜已证（引擎）

- 世界对象字段 `[world+0x164]`（float，秒）由 `0x103037ce4` 更新：仅当 `vcall +0x248 的返回值 >0` 且当前值 `> 返回值` 时取更小值（即 `min` 单调），另 `+0x160/+0x168/+0x16c` 同型字段分别按同类规则更新。镜头平滑与缩放中心补偿用它作每帧步长（CAM-21、CAM-23）。
- 依据：evidence `world-dt-update-103037c40.txt`（0x103037c40–0x103037d38）。时间来源 `0x102a32d40` 经 `clock_gettime` → 减基准 → 乘倍率 → ×1e6 取整（微秒）。
- 未证：世界对象的时钟、暂停时 `+0x164` 是否为 0（本轮未读到暂停条件）；旧 U-1/U-2 仍未闭合。

#### TIME-02 回放帧与时间（数据层，旧结论保留）｜已证（数据，旧）

- 帧时间是唯一锚点：`Frame.time`（ms）与 `World.time` 全帧相等；9,487 帧、124–773,272 ms、相邻间隔 24–232 ms（非固定帧率）；结束取最后状态帧 773,272 ms；`sendingworldtime` 等为缓冲提示不是时钟；`VIEWLOCK` 共 11,304 条，只含 (x, y, player=1)，覆盖全部帧时间，不含缩放；帧到时间用「不晚于目标的最后一帧 + alpha 仅用于显示插值」。
- 依据：`work/p1-spec/p1-state/SPEC-FINAL.md` ST-01..ST-42 与 `work/p1-spec/p1-camera/SPEC.md` CAM-01。来源为回放数据与旧 EXE；本轮未重新统计，但与本机静态结论无冲突。
- 暂停与帧流（旧 U-1/U-2）：本轮在本机二进制未新增证据。事件表（`0x102ca9818` 等的「1.25 s 过渡窗口」与回放帧时刻无关，缩放过渡走墙钟微秒）。

---

### 7. 待证与缺项（如实列出）

1. **选项 0xe 的名称**：选项名表（旧证据 `option-id-table.txt`）唯一空名槽；本机内所有读取点（4 处）都以「==1」判真。与旧 EXE 的视图档位 +0xb34 是否同源未证。
2. **缩放上下限数值**：本机上下界经指针槽读取，值为外部/无符号 rebase，静态不可读；[0.75,1.25] 只有旧 EXE 依据。
3. **`xsUnsyncGetZoom`** 已读全（返回值 −1 或当前缩放）。
4. **缩放中心锚点 `+0xb14/+0xb18`**：仅 `0x102ca9718` 写入，未见其它写入者。
5. **`+0x5b50/+0x5b54/+0x5b60`（96k、48k、24k）消费者**：本轮未逐一定位。
6. **暂停/回放状态机**：旧 U-1（`Frame.time` 写入、帧调度）、U-2（暂停停发）本机未闭合。
7. **视图裁剪**：旧 EXE CAM-21 对应物在 arm64 版本未定位。
8. **跟随目标三档/自动镜头**：旧 CAM-07（Windows）未在本机复核；其 2/14 阈值与 `duration=−1` 调用与 `0x103412814` 的 `duration<1` 分支在语义上可对应（duration≤0 走无限时长分支），但未逐指令比照。

---

### 8. 证据与复现

- 摘录：`playback/game-ui/work/r52/spec-state/evidence/`（各函数反汇编文本）。
- 复现：`.venv-mac/bin/python playback/game-ui/work/r52/spec-state/scripts/dumpregions.py`（依赖 `scripts/lib.py` 与同仓库 `spec-flow/scripts` 习惯）；单函数：`scripts/fn.py 0x103401918 0x120`。
- 本研究为静态分析；未运行游戏或 Capture Age；未写交付代码。


---

<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V02-C02](02-camera-zoom.md) · 下一篇：[V03-C01](../v03-world-render/01-overview-surfaces.md)
<!-- r54:nav:end -->
