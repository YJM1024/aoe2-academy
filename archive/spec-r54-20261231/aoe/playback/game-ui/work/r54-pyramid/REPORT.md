# r54 金字塔文档重组报告

## 1. 结论与交付物

**结论先行**：r53 总册《原版游戏逻辑规范》（444,639 字节、3,115 行）已按既定切分计划重组为 10 卷、48 篇的三层金字塔；全部原文逐字保留，48 篇按源行区间连续、不重叠、完整覆盖 L1–L3115，原文载荷合计 444,639 字节；构建自测通过（见第 6 节）；独立校验结论：PASS（9 项检查全部通过，`scripts/verify_pyramid.py` 退出码 0；详见第 6.2 节与 `scripts/VERIFY-RESULT.md`）。

**交付物与顶层路径**（均在 `playback/game-ui/work/r54-pyramid/` 下）：

- 顶层入口：[INDEX.md](INDEX.md)（10,693 字节；上限 15,000 字节）
- 卷 README：10 个（`volumes/v00-nav/README.md` … `volumes/v09-ledger/README.md`）
- 篇文件：48 个（`volumes/vXX-slug/NN-*.md`），每篇为「头 nav 块 + src 原文载荷块 + 尾 nav 块」
- 附录：[appendices/README.md](appendices/README.md) 与三份 r53 原文副本（[OPEN-ITEMS.md](appendices/OPEN-ITEMS.md)、[OPEN-ITEMS.tsv](appendices/OPEN-ITEMS.tsv)、[COMPLETENESS.md](appendices/COMPLETENESS.md)）
- 构建脚本：[scripts/build_pyramid.py](scripts/build_pyramid.py)（只用 Python 3 标准库；`python3 scripts/build_pyramid.py` 一次重建全部产物并自测，`python3 scripts/build_pyramid.py --check` 只做自测）
- 设计契约与机器可读计划（只读输入）：[PLAN.md](PLAN.md)、[scripts/split-plan.json](scripts/split-plan.json)
- 校验脚本与结果（独立校验者写入，本构建只读引用）：`scripts/verify_pyramid.py`、`scripts/VERIFY-RESULT.md`、`scripts/SHA256SUMS`（70 条）
- 本报告：[REPORT.md](REPORT.md)

## 2. 规模与篇幅

| 卷 | 卷名 | 源行范围 | 篇数 | 原文载荷字节 | 卷 README |
|---|---|---|---|---|---|
| V00 | 导航与卷首 | L1–L172 | 3 | 24,804 | [V00 README](volumes/v00-nav/README.md) |
| V01 | 总流程：一帧从入口到屏幕 | L173–L415 | 4 | 38,670 | [V01 README](volumes/v01-flow/README.md) |
| V02 | 状态、时间、镜头与投影 | L416–L607 | 3 | 20,892 | [V02 README](volumes/v02-state/README.md) |
| V03 | 世界渲染：合成、光照、可见度与雾 | L608–L1077 | 5 | 58,263 | [V03 README](volumes/v03-world-render/README.md) |
| V04 | 世界绘制与槽名复核 | L1078–L1440 | 5 | 51,082 | [V04 README](volumes/v04-world-draw/README.md) |
| V05 | 界面与交互 | L1441–L1856 | 8 | 78,110 | [V05 README](volumes/v05-ui/README.md) |
| V06 | 声音：配乐、音效、语音与混音 | L1857–L2228 | 8 | 69,676 | [V06 README](volumes/v06-audio/README.md) |
| V07 | 图形后端 | L2229–L2455 | 2 | 17,949 | [V07 README](volumes/v07-backend/README.md) |
| V08 | 数据表：加载语义与静态定位 | L2456–L2632 | 2 | 22,221 | [V08 README](volumes/v08-data/README.md) |
| V09 | 完整性底账与证据附录 | L2633–L3115 | 8 | 62,972 | [V09 README](volumes/v09-ledger/README.md) |
| 合计 | 10 卷 | L1–L3115 | 48 | 444,639 | — |

- 单篇原文载荷范围：266 – 14,127 字节（最短 V09-C08，最长 V05-C04）。
- 篇幅分布：47/48 篇落在 5,000–15,000 字节的目标带内；唯一 5KB 以下例外为 V09-C08（266 字节）。理由：该篇是源文件末尾独立的「附录B 未闭合项与完整性」桥接段（L3111–L3115，含文件末尾空行 L3115），天然一整块，单列成篇以保持附录边界，不并入 P13 附录C。
- 覆盖：48 篇按 `sourceStart` 排序后首篇起 L1、末篇止 L3115，相邻篇 `sourceEnd + 1 == 下一篇.sourceStart`，无重叠、无缺口；Σ bytes = 444,639 = 源文件字节数。
- 源文件 sha256：`f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4`（与 split-plan 记录一致；源文件只读未改）。

## 3. 目录树（含每文件字节数）

> 构建完成时的 r54-pyramid 目录树；文件字节数为磁盘实际大小（篇文件 = nav 块 + 原文载荷）。

```text
r54-pyramid/
├── appendices/
│   ├── COMPLETENESS.md  (4,821 B)
│   ├── OPEN-ITEMS.md  (69,559 B)
│   ├── OPEN-ITEMS.tsv  (71,647 B)
│   └── README.md  (2,768 B)
├── scripts/
│   ├── SHA256SUMS  (7,211 B)
│   ├── VERIFY-RESULT.md  (25,139 B)
│   ├── baseline-readonly.sha256  (90,752 B)
│   ├── build_pyramid.py  (57,282 B)
│   ├── split-plan.json  (70,725 B)
│   └── verify_pyramid.py  (48,323 B)
├── volumes/
│   ├── v00-nav/
│   │   ├── 01-frontmatter-reading.md  (6,395 B)
│   │   ├── 02-flow-index-completeness.md  (12,411 B)
│   │   ├── 03-rule-index.md  (10,293 B)
│   │   └── README.md  (1,704 B)
│   ├── v01-flow/
│   │   ├── 01-overview-pipeline.md  (9,787 B)
│   │   ├── 02-stage-details.md  (15,350 B)
│   │   ├── 03-batching-loop-present.md  (10,953 B)
│   │   ├── 04-corrections-boundaries-evidence.md  (8,935 B)
│   │   └── README.md  (1,807 B)
│   ├── v02-state/
│   │   ├── 01-overview-zoom-tiers.md  (8,260 B)
│   │   ├── 02-camera-zoom.md  (11,017 B)
│   │   ├── 03-script-time-boundaries.md  (7,257 B)
│   │   └── README.md  (1,710 B)
│   ├── v03-world-render/
│   │   ├── 01-overview-surfaces.md  (9,611 B)
│   │   ├── 02-combine-program.md  (11,873 B)
│   │   ├── 03-lighting-fog-evidence.md  (14,821 B)
│   │   ├── 04-round2-round3.md  (15,597 B)
│   │   ├── 05-round4.md  (15,597 B)
│   │   └── README.md  (1,984 B)
│   ├── v04-world-draw/
│   │   ├── 01-overview-passes.md  (9,642 B)
│   │   ├── 02-dispatcher-forwarding.md  (12,540 B)
│   │   ├── 03-legacy-comparison-evidence.md  (6,958 B)
│   │   ├── 04-slot-alignment.md  (15,697 B)
│   │   ├── 05-review-legacy-items.md  (14,095 B)
│   │   └── README.md  (2,030 B)
│   ├── v05-ui/
│   │   ├── 01-overview-parser.md  (11,172 B)
│   │   ├── 02-layout-state.md  (10,116 B)
│   │   ├── 03-text-widgets.md  (8,653 B)
│   │   ├── 04-hud-overlays-text.md  (16,016 B)
│   │   ├── 05-submit-points-hud-menus.md  (14,345 B)
│   │   ├── 06-open-items-completeness.md  (7,998 B)
│   │   ├── 07-boundaries-round3.md  (14,248 B)
│   │   ├── 08-round3-items.md  (9,091 B)
│   │   └── README.md  (2,465 B)
│   ├── v06-audio/
│   │   ├── 01-overview-flow.md  (6,706 B)
│   │   ├── 02-init-event-entry.md  (11,616 B)
│   │   ├── 03-soundbank-data.md  (7,593 B)
│   │   ├── 04-selection-rules.md  (10,186 B)
│   │   ├── 05-music-voice-ui.md  (13,054 B)
│   │   ├── 06-mix-dynamic-events.md  (13,895 B)
│   │   ├── 07-completeness-legacy.md  (9,872 B)
│   │   ├── 08-open-items-pointers.md  (8,140 B)
│   │   └── README.md  (2,369 B)
│   ├── v07-backend/
│   │   ├── 01-overview-renderer.md  (8,207 B)
│   │   ├── 02-state-tables-boundaries.md  (13,597 B)
│   │   └── README.md  (1,618 B)
│   ├── v08-data/
│   │   ├── 01-dt-rules.md  (10,844 B)
│   │   ├── 02-unproven-tables.md  (14,731 B)
│   │   └── README.md  (1,509 B)
│   └── v09-ledger/
│       ├── 01-overview-enumeration.md  (7,725 B)
│       ├── 02-code-modules.md  (11,919 B)
│       ├── 03-shader-programs.md  (10,553 B)
│       ├── 04-resource-groups.md  (12,184 B)
│       ├── 05-uncovered-boundaries.md  (7,424 B)
│       ├── 06-appendix-a-hpraw.md  (8,070 B)
│       ├── 07-appendix-c-outside.md  (15,203 B)
│       ├── 08-appendix-b-bridge.md  (1,506 B)
│       └── README.md  (2,414 B)
├── INDEX.md  (10,693 B)
├── PLAN.md  (28,282 B)
└── REPORT.md  (24,686 B)
```

## 4. 每卷划分理由

- **V00　导航与卷首**：承载总册卷首全部原文（读法、总册目录、来源清单、流程索引、完整性核对、更正速览、规则编号索引）；因顶层 INDEX 有 15KB 上限，卷首原文单列为导航卷，INDEX 只放摘要与链接。
- **V01　总流程：一帧从入口到屏幕**：按「一帧从入口到屏幕」的主链起卷，完整承载 P01 总流程（阶段顺序、进入条件、表面与接口锚点）。
- **V02　状态、时间、镜头与投影**：镜头、缩放、视图与时间字段是流程入口的派生量，按 P02 独立成卷。
- **V03　世界渲染：合成、光照、可见度与雾**：世界渲染的合成、光照、可见度与雾及其多轮补录同属 P03，聚为一卷便于连续查阅。
- **V04　世界绘制与槽名复核**：P04 世界绘制规则与 P05 槽名对齐复核证据同属世界绘制主题，按 P04 / P05 边界分篇合卷。
- **V05　界面与交互**：界面与交互内容量最大（P06），独立成卷并按节切为 8 篇，过大节在 `####` 标题处二次切分。
- **V06　声音：配乐、音效、语音与混音**：声音是独立于画面的时间轴，按 P07 的八阶段流程独立成卷。
- **V07　图形后端**：图形后端的状态选择、状态库构造与 begin/end 是渲染基础设施，按 P08 独立成卷。
- **V08　数据表：加载语义与静态定位**：P09 数据表规则册与 P10 未定位数据表静态定位子报告同属数据表主题，合卷。
- **V09　完整性底账与证据附录**：P11 全量清单与 P12 / P13 附录、文末附录B 桥接段同属完整性底账与证据，合卷；附录B 源文末天然 266 字节单列一篇。

## 5. 顶层 INDEX 与卷 README 的边界

- `INDEX.md`、10 卷 `README.md`、`appendices/README.md` 是导航文件，不逐字复制源行，不参与原文逐字校验；INDEX 只保留入口、卷列表、速查与来源指纹，规范结论一律指向原文。
- 原文的唯一载体是 48 篇篇文件的 src 载荷块。篇文件头部 nav 块中的篇名、小目录与来源指纹均为导航信息；源文标题层级未被调整。

## 6. 校验方法与自测结果

### 6.1 可机器复核的判定公式

- **判定 A（逐字相等）**：对每篇取文件字节 F，剥离全部 `<!-- r54:nav:start -->` … `<!-- r54:nav:end -->` 块得 T；取 `<!-- r54:src:start -->` 与 `<!-- r54:src:end -->` 之间的字节 P；要求 `P == 源字节[off[a-1]:off[b]]`（a/b 为 `sourceStart/sourceEnd`，`off[i]` 为前 i 行字节数），`len(P) == bytes`，且 `sha256(P)` 与独立计算的区间 sha256 一致。
- **判定 B（覆盖）**：按 `sourceStart` 排序后，首篇 `sourceStart == 1`；每篇 `sourceEnd == 下一篇.sourceStart - 1`；末篇 `sourceEnd == 3115`；Σ bytes = 444,639；无源行未被覆盖或重复。
- **判定 C（边界）**：每篇起始行（首篇除外）为代码围栏之外的标题行；载荷内 ``` / ~~~ 围栏成对且篇末关闭；`firstLine` 与源行 `a` 逐字相等；源文 H1 行与 nav 篇名 H1 并存属保留原文（V09-C08 含源文 `# 附录B`）。
- **判定 D（导航文件）**：INDEX.md ≤ 15,000 字节；各卷 README ≤ 6,000 字节（建议上限）；INDEX.md、各卷 README、appendices/README.md 中不出现任何长度 ≥ 24 字节的源行逐字拷贝。
- **判定 E（附录副本）**：appendices/ 下三份副本与 r53 原件 sha256 相等，且与 split-plan 记录一致。
- **判定 F（链接）**：INDEX.md、各卷 README、篇文件 nav 块、appendices/README.md、REPORT.md 中所有相对 Markdown 链接的目标存在。

复跑方式：`cd playback/game-ui/work/r54-pyramid && python3 scripts/build_pyramid.py --check`（构建自测）；独立校验（可复跑）：`cd playback/game-ui/work/r54-pyramid && python3 scripts/verify_pyramid.py`（退出码 0 = PASS；`--write-sums` 重写 `scripts/SHA256SUMS` 后再校验；`--quiet` 只打印结论），结果文件 `scripts/VERIFY-RESULT.md`，校验和清单 `scripts/SHA256SUMS`。

### 6.2 自测结果

- **独立校验结论：PASS**（9 项检查全部通过，`verify_pyramid.py` 退出码 0；逐篇逐字 48/48；覆盖 L1–L3115；拼接 sha256 与源一致；附录 3/3 逐字节相等；只读基线 702 项 0 改动；SHA256SUMS 70 条一致）。
  - 校验脚本：`scripts/verify_pyramid.py`（独立实现，不导入生成器）；结果文件：`scripts/VERIFY-RESULT.md`；校验和清单：`scripts/SHA256SUMS`（70 条）。上述结论取自独立校验报告；校验脚本与结果文件属独立校验者写入范围，本构建不生成、不改写。
  - 可复跑命令：`cd playback/game-ui/work/r54-pyramid && python3 scripts/verify_pyramid.py`（退出码 0 = PASS；`--write-sums` 重写 SHA256SUMS 后再校验；`--quiet` 只打印结论）。

- **构建自测结果（写 REPORT 前对全部已生成产物执行，全部通过）**：
  - 篇文件：48/48 篇剥离全部 nav 块后，src 标记之间的载荷与源行区间逐字节相等；字节数、sha256、firstLine、围栏闭合检查一致。
  - 区间覆盖：48 篇首尾相接、不重叠，覆盖 L1–L3115；Σ 原文载荷 = 444,639 字节 = 源文件字节数。
  - 附录副本：3/3 份 sha256 与 split-plan 记录一致，并与 r53 原件逐字节相同。
  - 导航文件尺寸：INDEX.md 10,693 字节（≤ 15,000）；10 卷 README 最大 2,465 字节（≤ 6,000）。
  - 导航文件防源行拷贝检查：阈值 ≥ 24 字节的源行逐字命中 0 处。
  - 相对链接检查：INDEX.md、10 卷 README、48 篇 nav 块、appendices/README.md 中的相对链接共 583 条，目标全部存在（REPORT.md 内的链接在写入后由 `--check` 再检）。
  - 结论：**构建自测通过**。独立校验的最终结论以 `scripts/VERIFY-RESULT.md` 为准。

## 7. 篇原文载荷 sha256 清单

| 篇 | 篇名 | 源行范围 | 载荷字节 | 原文载荷 sha256 |
|---|---|---|---|---|
| V00-C01 | 卷首导言、读法（三条）、本总册目录、来源清单与指纹 | L1–L59 | 5,042 | `04b08ca87196ff6326df85f7d285a7538be512160364b111a5e904cfe1678df1` |
| V00-C02 | 流程索引、完整性核对、更正与边界速览 | L60–L152 | 10,814 | `a743c55835cf1810c01dc6414cd44b1e4763e2f8ecee4678f32c5672cec9b88d` |
| V00-C03 | 规则编号索引（按分册首次出现行号） | L153–L172 | 8,948 | `fa5980c364e79d71bb967944933a78cbda54f303c9d856d85a3e4669c3172ba6` |
| V01-C01 | P01 总览：入口、适用范围与一帧总流程 | L173–L246 | 8,361 | `d67acbe7d09e79a4ddf9dfc3e677288bbc7323a541a28f433fc98e23650d15e0` |
| V01-C02 | P01 §3 各阶段细则 | L247–L318 | 13,422 | `88b0feb99bc38d3661b11da0f7c99d7063ea44d181a04f73be6f6401e32798cd` |
| V01-C03 | P01 §4 界面分批与 §5 帧循环、呈现、第二入口 | L319–L359 | 9,381 | `48a348575985b3876e580c319697450864c89197abd2500829c56a82a23428d8` |
| V01-C04 | P01 §6–§8 更正、边界与证据索引 | L360–L415 | 7,506 | `f505c8a9ad98a8d01e0260815a495ccf445ae9919444bb5f2edff362a00cc466` |
| V02-C01 | P02 总览与 §1 缩放档位、视图派生量 | L416–L474 | 6,432 | `b90323aa3f555a101e19f74304795d38fcc01b8d98e8619ebecac19586930e9a` |
| V02-C02 | P02 §2 镜头位置与 §3 缩放 | L475–L548 | 9,103 | `05056b70f378f5ec80112b728eb63bae8891bec7a4b95e5a4765851ee2fcd53d` |
| V02-C03 | P02 §4–§8 脚本接口、视图结构、时间与边界 | L549–L607 | 5,357 | `eeed021944e18881b9733a0243033166bfc1f258fb057c891acb9e034b5fae2d` |
| V03-C01 | P03 总览、一帧顺序与中间表面 | L608–L682 | 8,051 | `30da6b3896df12df6cf2b966fa19de216e8374041d526e81d13221baadccdc45` |
| V03-C02 | P03 §3 合成程序 CombineTerrainSpriteSMP | L683–L744 | 10,044 | `d42d0854e818d73a96245a54de27e381784d2b0f8635f1c45081adb1f15ac313` |
| V03-C03 | P03 §4–§9 光照、可见度与雾、其它 pass、完整性与证据 | L745–L865 | 12,612 | `132367a2e73381fc1fd28400e1e79765bced530df10d491c0f399577c2a163da` |
| V03-C04 | P03 §10–§11 第二轮静态闭合与第三轮补录 | L866–L939 | 13,810 | `571817b7d26b9d65c4eeba9152dcf4a2ea21dd0ffa8b2c0932df749ee4cb79ec` |
| V03-C05 | P03 §12 第四轮补录 | L940–L1077 | 13,746 | `fa2343f18b2849f955e302bc070159542df43c5d6cc41ebbbd0e71eb3e1a95bf` |
| V04-C01 | P04 总览与四遍四组编码 | L1078–L1149 | 8,070 | `00dd1760c5747832fef7711c7430c2b526c1add1cd3d14e519c1fd731da50785` |
| V04-C02 | P04 §4 派发器与 §5 渲染系统转发函数 | L1150–L1204 | 11,123 | `edce1589e504b79209fe4741f6c79710916b1795ede487cf5fbd39307f10c411` |
| V04-C03 | P04 §6–§8 旧规范对照、未闭合项与证据 | L1205–L1244 | 5,566 | `be5905a507858d89051a08d06ae676c406245c31fcb596d77f135b133c450b78` |
| V04-C04 | P05 槽名对齐：名字句柄表与逐槽对齐 | L1245–L1344 | 14,070 | `26b17f0a3fdf6a990e0f4a0d480809b73f1724eb6b6e1b9c8d307aebac48182d` |
| V04-C05 | P05 派发器读取表面、旧规范逐条复核与未解 | L1345–L1440 | 12,253 | `b2e8330ffa14bed832d53f512ee949802158ff7bb02df5f4c1563c8698549216` |
| V05-C01 | P06 总览、界面数据面与解析器 | L1441–L1502 | 9,425 | `3d5976a5df611d43a7c654492324506633c701d6fb758ba6355987b085293553` |
| V05-C02 | P06 §2 布局数学与 §3 状态、材质 | L1503–L1549 | 8,335 | `f482b91ef34416f468292b267baace07e2f23d8fe8c259a0713e6128cec5fc5b` |
| V05-C03 | P06 §4 文字与自绘控件（UI-13–UI-18） | L1550–L1584 | 6,900 | `eace0ef96329aa20cf506a96a8eae4aed9ac602d80f0cf5b968896a7a61c61b3` |
| V05-C04 | P06 §4 续 HUD 叠加线与文字着色（UI-19–UI-25） | L1585–L1640 | 14,127 | `65acecd4ac253b9d0acf716bf6c1f21f03d1050d29f24308f6e14993d2f946e1` |
| V05-C05 | P06 §5–§8 五个提交点、常驻 HUD、菜单与叠加层 | L1641–L1710 | 12,731 | `73730967d3c0314af24265649ce0ae0c87ddd924dd7d4dc9349f00bc974fbef4` |
| V05-C06 | P06 §9–§11 未闭合项、完整性核对与更正 | L1711–L1764 | 6,583 | `ca4234418271cb1e2f37f74fa6059281d39890dd3bd82b0242d66e6e5fb0c872` |
| V05-C07 | P06 §12 边界与下一步、第三轮补写（UI-26–UI-27） | L1765–L1827 | 12,561 | `bf4d52efaf66c1724086047a9ace24b767fc00a8671fcfe237b0486ff1917f30` |
| V05-C08 | P06 UI-28–UI-30 第三轮改判与闭合条目 | L1828–L1856 | 7,448 | `7ca28c3437f16262f967cedd688ee5ce9fba93b6a6749cd293c550eac3c9aa67` |
| V06-C01 | P07 性质与读法、整体流程 | L1857–L1899 | 5,267 | `e9c346d6cde6494e53c1bdcbec076b1b9b69a9c0fc26c997b329bbbf819a5a27` |
| V06-C02 | P07 §2–§3 初始化、生命周期与事件投递入口 | L1900–L1935 | 10,229 | `7826d830db10436eb4f6f5c90263bc75f91f340e9ee652e6fc6f0b18f57d4fda` |
| V06-C03 | P07 §4 声音库数据面（全量枚举） | L1936–L1952 | 6,270 | `1b88035ffbcb0ab683ab6dc9fc2eb084e023a39d2ad1b157e4f4f253e371b264` |
| V06-C04 | P07 §5 游戏本体的选择规则 | L1953–L1976 | 8,836 | `cb049ca8114b7ff89c38fd920428108c2cd81fcd8b4ddd1124814bd89b3261f7` |
| V06-C05 | P07 §6–§7 配乐、语音、骂阵与界面提示音 | L1977–L2011 | 11,640 | `1e85eb3e549c78dd0dbef16996b3a488dd2800d918b1980504786e02e0562c59` |
| V06-C06 | P07 §8–§9 混音路由与动态事件 | L2012–L2048 | 12,499 | `53ed97891b6f4ce7d905a8600c0fb96164c5065cf9da5c770fd7a54818c843fd` |
| V06-C07 | P07 §10–§11 完整性核对与旧规范对照 | L2049–L2168 | 8,221 | `a9efcf96d43af876e50857dbff960ba15cb9c0c9d606a63baf44a46c74fc9d3c` |
| V06-C08 | P07 §12–§13 未闭合项与证据文件指针 | L2169–L2228 | 6,714 | `97aa7a32c0427d4174458750817556ca8c113a5c97bec25ab29601884f86e115` |
| V07-C01 | P08 结论与 §2 渲染器对象、begin/end | L2229–L2312 | 6,457 | `724f1fc2a1d57feb0e6bece2f8457aaea3c42f56470496ebe07f6cd150edd7e6` |
| V07-C02 | P08 §3–§8 状态选择、状态库构造、目标创建与边界 | L2313–L2455 | 11,492 | `2172e4ca58b55ed4da32e26354a594645e8c9295a274e0d0368e9334a722767c` |
| V08-C01 | P09 数据表加载与语义（DT 规则册） | L2456–L2534 | 9,278 | `c1fbaa3f57be49300968562e708d828c4c07a500b2fdf94119d879d53d8c8103` |
| V08-C02 | P10 未证数据表的静态定位（子报告） | L2535–L2632 | 12,943 | `1a267998e3a3f1ecf4a6639f55892f6ad111b5a8cb8ac057ffee106df5e8dad5` |
| V09-C01 | P11 一页结论与 §1 枚举方法 | L2633–L2689 | 6,291 | `93b353005dc148e6659df435ee8e66acdcbca18088bd421a3b767bb2e08b7c6a` |
| V09-C02 | P11 §2 代码模块（53 项） | L2690–L2749 | 10,611 | `9e4c0ac73046b64a14adaa81d2df1604eafb527da32d69afdb4245985070b6b0` |
| V09-C03 | P11 §3 着色器程序（46 程序 / 87 文件） | L2750–L2810 | 9,244 | `346e6a3093be23a45aa0dae91f9d0dbdf4a66172a2a945a6ae447247acc9a685` |
| V09-C04 | P11 §4.1–§4.2 资源组与目录统计 | L2811–L2893 | 10,815 | `7166d442c1aa235601af7657ee35e27ffd654972aab6f19a314c0f7b9a752784` |
| V09-C05 | P11 §4.3–§7 未覆盖数据、核对边界、建议与历史记录 | L2894–L2939 | 5,957 | `0f581c714c9410d22055698b65607a57c25dcea6f236dba421a5247fed0d5c2b` |
| V09-C06 | P12 附录A 血条整数血量候选（未生效） | L2940–L2991 | 6,450 | `68fa5c291f62efe6ef7573b17114437cab3b146c38186bb8ccc6aa5823138aa9` |
| V09-C07 | P13 附录C 旧规范外遗漏候选（完整性证据） | L2992–L3110 | 13,338 | `01f2b11743c1e47ecb52db0f146e3d97869e7c93393e6f5e163f8964c9ac7017` |
| V09-C08 | 附录B 未闭合项与完整性（桥接段） | L3111–L3115 | 266 | `32f3e5821dde00341b2e31ca39e2a85e0ccf6700a055ed48056f1c677a2ee488` |

源文件：`playback/game-ui/work/r53/console/SPEC-FULL.md`，sha256 `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4`，444,639 字节，3,115 行。

## 8. 未闭合项与附录处理

- r54 自包含：把 r53 同目录的 OPEN-ITEMS.md、OPEN-ITEMS.tsv、COMPLETENESS.md 逐字节复制到 `appendices/`，文件名不变，并新增 [appendices/README.md](appendices/README.md) 作为入口说明。
- 三份副本未做新的分类、筛选或改写；r53 原件仍为权威来源，路径 `playback/game-ui/work/r53/console/`，只读未动。
- OPEN-ITEMS 表是 r53 按关键词逐行抽取的检索线索，不是正式判定；正式未闭合清单以各分册自称的未闭合章节为准。

| 附录副本 | 字节 | 行数 | sha256 |
|---|---|---|---|
| [OPEN-ITEMS.md](appendices/OPEN-ITEMS.md) | 69,559 | 251 | `68a4192ce082128a4adc0c73c5d0cb324e4a984d6d9c518d93055fa541d9a5f4` |
| [OPEN-ITEMS.tsv](appendices/OPEN-ITEMS.tsv) | 71,647 | 201 | `590d5bac56b2a3b302249062714e593fc065e6196230b8d077b8442e47a9e2ff` |
| [COMPLETENESS.md](appendices/COMPLETENESS.md) | 4,821 | 45 | `4eaea47f52ff5935cbd5797b29a67e9da6bbea32ec38b4d1a8425d71e681668c` |

## 9. 未决边界与后续注意

1. **导航文件为自拟说明**：INDEX.md、10 卷 README.md、appendices/README.md 与篇文件 nav 块中的文字由构建脚本自拟，只做导航、计数与来源指纹，不改写、不新增任何规范结论；一切结论以篇文件原文为准；源文标题层级未被调整。
2. **篇名为导航性命名**：48 篇篇名由切分计划给定，是导航性篇名；V08-C01、V08-C02 两个篇名与源文对应 H2 标题文本一致（P09 / P10 整册成篇，命名沿用），不写入源文载荷；`split-plan.json` 的 `firstLine` 保留源首行原文。
3. **唯一 <5KB 例外 V09-C08（266 字节）**：源文末尾独立附录桥接段（L3111–L3115，含末尾空行），保持单列，不并入 P13 附录C；其 src 载荷以换行结尾，按行区间严格比对。
4. **两处 `####` 级切点**：P06 §4 在 L1585（`#### UI-19`）、P06 §12 在 L1828（`#### UI-28`）；切点均在代码围栏之外且围栏闭合，前后文不被割裂。
5. **OPEN-ITEMS 为关键词检索线索而非正式判定**：r54 不做新的判断性分类或汇总；三份附录副本不属于章节原文载体，不参与源行区间校验，只按 sha256 字节相等校验。
6. **校验结果交接**：独立校验已通过（PASS，9 项检查全部通过，`verify_pyramid.py` 退出码 0），结论记录于第 6.2 节，明细见 `scripts/VERIFY-RESULT.md`，校验和清单为 `scripts/SHA256SUMS`（70 条）；校验脚本与结果文件属独立校验者写入范围，本构建不生成、不改写。
7. **只读保证**：r52、r53 全部文件只读未改；本构建只写 r54-pyramid 内约定范围，未改动 `scripts/split-plan.json`、`PLAN.md`、`scripts/baseline-readonly.sha256` 等他人写入范围文件。

*本报告由 `scripts/build_pyramid.py` 生成；当前 REPORT.md 大小 24,686 字节。*
