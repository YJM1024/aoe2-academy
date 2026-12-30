# SUMMARY-TO-LEAD（r53-console）

日期：2026-12-29 10:15（CST）。轨道 `r53-console`（父 lead，树 tree-6ea798a7a5b603dd）。性质：**只读汇编**——未改 r52 任何文件、未启动游戏/Capture Age、未删文件、未 git 提交。

## 一、已落盘产物（work/r53/console/）

- `SPEC-FULL.md`：总册《原版游戏逻辑规范 · 总册（完整版）》，444,639 字节、3,115 行。按「一帧从入口到屏幕」整体流程编排，13 部分逐字汇编（P01–P13），正文不改写、不扩写。sha256 f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4。
- `parts/P01.md … P13.md`：各部分单册（与总册正文一致，便于引用）。
- `OPEN-ITEMS.md` 与 `OPEN-ITEMS.tsv`：未闭合 / 待证 / 未证条目检索表，200 条（按来源分册与行号，原文逐字摘录）。
- `COMPLETENESS.md`：来源覆盖（全部正式分册已汇编）、每份 sha256 指纹、行数/字节、编号族统计、未闭合命中行数、汇编方法。
- `scripts/build_console.py`：只读汇编脚本（`--check` 比对源文件指纹）；`scripts/verify_console.py`：自检（逐字包含、指纹一致、章节存在），当前结果 PASS（13/13）。

## 二、章节编排（= 一帧流程的阅读顺序）

卷首：读法 → 目录 → 来源清单与指纹 → 流程索引（每阶段挂接的分册与编号）→ 完整性核对（读自 COVERAGE.csv 的 144 项统计与未覆盖/部分逐项清单）→ 底账时点说明（判读基准、指纹漂移）→ 更正与边界速览 → 规则编号索引（按分册首次出现行号）。

- P01 总流程：一帧从入口到屏幕（spec-flow/PIPELINE.md，09:42 版，232 行：世界粒子批次改名、六类批次；§7 未证边界）
- P02 状态、时间、镜头与投影（spec-state/SPEC.md，05:58 版，181 行）
- P03 世界渲染：合成、光照、可见度与雾（world-next/WORLD-RENDER-SPEC.md，10:13 版，459 行：§12.3 graphics_x1/x2 位置更正 + 文末更正记录）
- P04 世界绘制：批次、精灵、特效与覆盖层共用渲染状态（spec-fx/SPEC-WORLD-PASS.md，156 行）
- P05 槽名对齐与旧精灵/特效规范复核（证据）（spec-fx/evidence/ALIGN-LEGACY-FINDINGS.md，185 行）
- P06 界面与交互（spec-ui/FULL-UI-SPEC.md，10:10 版，405 行：UI-26/27/28/29/30 + §11 更正）
- P07 声音：配乐、音效、语音与混音（audio-mix/REPORT.md，361 行）
- P08 图形后端：渲染器状态选择、状态库构造与 begin/end（backend/SPEC-BACKEND.md，216 行，09:38 终稿：A 表 10 项 + B 表 3 项 + 5 个按级状态；Controller 侧闭合，混合/深度/栅格化方程在后端实现中不可静态读出）
- P09 数据表（data-tables/SPEC-DATA-TABLES.md，68 行；r53-tables 终稿 09:27：DT-00…DT-08 + DT-U-01…05）
- P10 未证数据表的静态定位（spec-inventory/DATA-TABLES.md，87 行，前置证据）
- P11 全量清单（spec-inventory/INVENTORY.md，10:11 第三轮重判版，296 行，完整性底账）
- P12 附录A 血条整数血量规范条目候选（hpraw/SPEC-ENTRY-hp-int.md，41 行；标注「未获采用前不作正式规则」）
- P13 附录C 旧规范外遗漏候选（spec-inventory/LEGACY-OUTSIDE.md，108 行）

## 三、当前可核对的数字（10:15 重建后）

- 底账 144 项（旧 141 + 新增 M51/M52/M53）：已覆盖 95、部分 28、未覆盖 11、不适用 10、待查 0；相对上一版重判 46 项（部分→已覆盖 17、未覆盖→已覆盖 12、未覆盖→部分 11、新增→已覆盖 3、未覆盖→不适用 2、待查→部分 1）。
- 分族：代码模块 53（40/9/0/3/1）、着色程序 46 对 87 文件（39/0/0/7/0）、资源组 45（16/19/0/1/9）。
- 未覆盖 11：代码模块 3（设置读取、小部件顶点/文字、渲染线程/任务）、着色程序 7（ImGui_SLD、ImGui_SMX、TestPositionColorRot、TestPositionUv、TransformPCT、TriangleTest、colorPT，均测试/调试类）、资源组 1（pal_2..6.pal / clf_pal.pal）。
- 未闭合检索行 200 条（关键词口径；正式清单以各分册自称的未闭合章节为准）。
- 自检：verify_console.py RESULT: PASS；13 部分逐字包含、指纹一致。

## 四、本轮并入的三处终稿

1. **P11 第三轮重判版**（10:11/10:08）：INVENTORY 296 行、COVERAGE 144 项、SUMMARY 119 行；卷首完整性章已动态重算并显示 `prev_status` 重判统计；底账时点说明改述「已按第三轮最新分册重判」。
2. **P06 10:10 版（405 行）**：新增 UI-30 `hud_style` 皮肤命名与时代盾拼接点（`hud_style` 前缀 + 固定后缀，消息回调里 std::string 追加，`0x102a6e2b8` 写材质槽；21 面板/底栏 + 12 时代盾；63 文明 16 套皮肤、62 非 Gaia 文明 CivEmblem 全存在），取代 UI-11 的未闭合注记。
3. **P03 10:13 版（459 行）**：§12.3 更正 graphics_x1/x2.txt 实际位置为 `resources/_common/drs/`（137 B/6 行、491 B/22 行），纯文本类别标题、程序无字面引用，非渲染规则；结论不变。卷首更正表已加 UI-30 与 graphics_x1/x2 两行。

## 五、底账判读基准与漂移（重要）

- 底账 `spec-inventory/data/baseline-docs-r53.txt` 记着 9 份分册指纹；当前盘上 8 份一致，唯 `world-next/WORLD-RENDER-SPEC.md` 因 10:13 的 §12.3 位置更正与文末更正记录而变化。该变更不改变任何覆盖判定；卷首「底账时点说明」已自动列出此漂移。若后续要求底账指纹与当前分册完全一致，需由 inventory 线重算 baseline 文件或确认无碍。
- 底账判读基准：界面 10:10（405 行，含 UI-30）、流程 09:41、世界 07:36（重判时）、spec-fx 09:13、ALIGN 09:10、后端 09:38、数据表 09:27、声音 07:45、状态 05:58。

## 六、待办与口径

1. 源分册若再更新：运行 `python3 scripts/build_console.py` 重建，再 `python3 scripts/verify_console.py` 自检；`--check` 可快速比对指纹。
2. 口径声明沿用：本总册唯一标准是原版引擎静态分析；待用户确认；未进入实现、未做任何实机对照；未改交付应用；工作区内未删任何文件。
3. 无阻塞项；三处终稿均已并入并复检通过。若任一源分册再更新，请知会，我重读重建并回报。
