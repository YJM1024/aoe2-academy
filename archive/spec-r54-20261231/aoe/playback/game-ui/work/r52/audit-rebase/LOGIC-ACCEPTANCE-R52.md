# R52 逻辑一致性验收台账（重基到当前正式默认并重新归类）

- 日期：2026-12-29（Asia/Shanghai）。被测对象：`playback/game-ui/public` 当前正式默认（无 URL 开关）。
- 被测哈希（sha256 前缀 / 字节）：app.js 2ec6dd0a / 426255；index.html 68584084 / 21839；app.css 868f40f1 / 29308；audio-music.js 7f28509e；audio-game-music.js 82b0f20e；audio-volume.js 599f8baf；server.mjs a235339d。
- 基线：R44 逻辑台账（351 条，app.js 494cd0d5，418276 B）。R44→R52 间 `public/` 只改 app.js（5159→5255 行），并新增 hp-window-drops.json；其余文件哈希不变。
- 口径：AGENTS.md 第九条之 5、第九之二节、第十三节（规范先行）、第十四节（先逻辑一致、后精确对比）、第十五节（完整规范产出后停下待确认）。只读核对；未启动原版游戏、Capture Age 或浏览器；未做像素或听感评分；未改 `public/`、未提交 git。
- 一句话：**第一步逻辑一致性验收仍不能整体通过**。351 条中一致 93，部分 132，缺失 76，未证 39，仅开关 9，硬冲突 2；相对 R44 只有 1 条状态改判（HUD-F-10-04 未证→部分），9 条补依据/缺口而状态不变。按「规范已证规则 vs 规范缺口」重新归类：A 类已证且无缺口 245 条；B 类主体已证但边界挂缺口 67 条；C1 类条文停在未证、静态可继续闭合 21 条；C2 类作废/被修订/仅 CA 参考/纯统计 18 条。缺口合计 106 条，其中 B+C1 共 88 条属静态分析可继续闭合的规范缺口。

## 一、计数（351 条）

| 状态 | R44 | R52 | 变化 |
|---|---:|---:|---:|
| 一致 ALIGNED | 93 | **93** | 0 |
| 部分 PARTIAL | 131 | **132** | +1 |
| 缺失 ABSENT | 76 | **76** | 0 |
| 冲突 CONFLICT | 2 | **2** | 0 |
| 未证 UNPROVEN | 40 | **39** | −1 |
| 仅开关 OPTIN | 9 | **9** | 0 |

### 1.1 四轨计数

| 轨道 | 条数 | ALIGNED | PARTIAL | ABSENT | CONFLICT | UNPROVEN | OPTIN |
|---|---:|---:|---:|---:|---:|---:|---:|
| camera-state-controls-engine | 91 | 38 | 19 | 22 | 0 | 9 | 3 |
| hud-menus-overlays | 75 | 25 | 33 | 10 | 0 | 7 | 0 |
| world-color-fog-terrain-sprites-fx | 113 | 17 | 41 | 35 | 2 | 12 | 6 |
| audio | 72 | 13 | 39 | 9 | 0 | 11 | 0 |

## 二、相对 R44 的状态改判（1 条）

| 编号 | R44 | R52 | 依据（当前默认实读） |
|---|---|---|---|
| HUD-F-10-04 | UNPROVEN | **PARTIAL** | R44 hud-evidence 14:01 晋升：古典五风格（CivPersian/CivGreek/CivMacedonian/CivThracian/CivPuru）盾牌材质名 = hud_style + eras.json 该时代 ShieldMaterialName + Normal，20 张原版 Normal 盾图已入 data/ui-afri，默认开启（?classicshield=0 回退）；其余 11 套基础风格仍回退 CivAsia/CivAfri 两套，运行时拼接点未定位。 |

## 三、依据/缺口更新但状态不变（9 条）

- **ST-22**（ALIGNED）：撤销「0.5/1/2/4/8 为 CA 倍率未互证」备注。R46 已从引擎速度率函数 0x1032bff5c 取得倍率表（索引 0/1/2/3 → 0.5/1/4.0/8.0；16.0 仅 FASTREPLAY 非 0 时）；R48 起默认 SPEEDMAP 开（?speedmap=0 回退 1×），四按钮按 data-slot 取引擎倍率。
- **CTL-08**（PARTIAL）：撤销「速度倍率未证」。其余同 ST-22；WatchPlayer 仍无功能。
- **HUD-F-09-06**（PARTIAL）：补 R46 倍率表与 R48 默认开；仍缺按钮提示词、Disabled/GroupActive 时机、热键触发索引范围。
- **HUD-F-10-01**（PARTIAL）：补 R44 古典五套 Normal 盾；16 套皮肤贴图仍只有 afri/asia 两套 + 古典五套 Normal 盾，Active/Hover 态缺。
- **HUD-F-10-02**（PARTIAL）：补古典五风格材质名接入；盾三态/StateGroup 仍缺。
- **OV-01**（PARTIAL）：R50 起受伤显示窗口由 hp-window-drops.json 逐实体重建并默认开（HPWIN_REBUILD 默认真，?hpwin=legacy|off 回退；47,193 实体/88,444 条）；M 数值→模式映射、flag/普通单位选中路仍未证。
- **OV-02**（PARTIAL）：补 R50 hpbar-geometry 证据：填充右界原版为连续浮点不取整，当前 Math.round 偏离；三段 canvas 矩形、s14 未乘、alpha 0x80 与参考不透明纯色不符未解。
- **OV-03**（PARTIAL）：补 y 锚点取原版逐实体投影字段 [ov+0x140..0x146]，当前 spriteScreen 近似实测差 75–183px；s14 未乘。
- **OV-04**（ALIGNED）：补 alpha 混合未证（0x80 source-over vs 参考 alpha=255）；状态仍 ALIGNED。

## 四、按「规范已证规则 vs 规范缺口」归类（351 条）

归类脚本 `scripts/classify_gaps.py`，逐条结果 `results/gap-classification.tsv`（8 列：rule_id、track、status、bucket、prefix、spec_line、gap_marker、note）。口径：

- **A_CLOSED（245）**：主体规则已证，条文/依据/缺口/备注无「未解/未定/未证/未恢复/未找到/未定义/无法核对/待验证/待证/未反查/未追/未确认/未验/未明确/未核对」标记 → 属「规范已证规则」。实现状态仍见 status 列（ALIGNED/PARTIAL/ABSENT/OPTIN），与规范是否已证无关。
- **B_EDGE（67）**：主体规则已证（status 非 UNPROVEN），但边界挂规范缺口（调用节奏、量纲、默认值、数据表、状态时机、缺表等）。
- **C1_STATIC（21）**：条文本身停在 UNPROVEN，属引擎程序/数据/资源的静态分析可继续闭合的缺口。
- **C2_NOTRULE（18）**：未证项中已作废、已被后条修订、仅 CA 参考、纯数据统计或规范缺正文编号，不是可补的实现规则。

| 主线 | A_CLOSED | B_EDGE | C1_STATIC | C2_NOTRULE | 缺口合计 B+C1 | 缺口合计 B+C1+C2 |
|---|---:|---:|---:|---:|---:|---:|
| 画面 | 90 | 11 | 6 | 6 | 17 | 23 |
| 界面与交互 | 57 | 24 | 8 | 0 | 32 | 32 |
| 声音 | 42 | 19 | 6 | 5 | 25 | 30 |
| 状态与时间 | 56 | 13 | 1 | 7 | 14 | 21 |
| 合计 | **245** | **67** | **21** | **18** | **88** | **106** |

### 4.1 缺口按编号前缀（B+C1，共 88）

HUD 14、SFX 12、SP 10、CAM 9、OV 9、VOI 7、CTL 6、MUS 6、ST 4、COL 4、MEN 3、FOG 2、ENG 1、TER 1（FX 缺口全为 CA 参考，不入可闭合）。

### 4.2 C1_STATIC 21 条（静态可闭合）

CTL-14（小地图输入 0x22 消费方）、ENG-20（预设档位默认值表）、HUD-F-02-07（盾三态材质与拼接点）、HUD-F-03-03（计时文本是否带速度后缀）、HUD-F-11-05（73 条原文核对）、OV-06（选中/轮廓/名字牌）、OV-08（描边触发调用者）、OV-10（damageSprites 强度写入者）、OV-12（射程圈/集结点函数体）、COL-17（参考机颜色校正/伽马选项）、FOG-05（迷雾调色表本体）、SP-03（facet 含义）、SP-06（子精灵负朝向/负帧语义）、SP-14（朝向编号语义）、SP-35（gTeamLuminance 运行期改写）、MUS-09（音乐对象 3D 定位）、MUS-11（音乐数据规模）、MUS-14（状态切换函数调用点）、SFX-11（触发时刻）、SFX-13（重复触发/限频）、SFX-18（节流并发限制）。

### 4.3 C2_NOTRULE 18 条

CAM-08、CAM-10、CAM-11、CAM-16、ST-04、ST-09、ST-12、COL-04、SP-09、FX-07、FX-08、FX-09、FX-10、SFX-16、SFX-25、SFX-32、SFX-33、VOI-18（各自原因见 gap-classification.tsv 的 note 列）。

### 4.4 建议下一轮规范线（按缺口体量与静态可闭合度）

1. **界面与交互 / HUD 线（14 条缺口，最大）**：HUD 材质名拼接（古典五套以外的皮肤）、盾三态/StateGroup、计时文本后缀、73 条原文、按钮提示词与 Disabled/GroupActive 时机。另 OV 线（9）同属界面：选中绘制、描边触发、damageSprites 强度写入者、射程圈/集结点。
2. **画面 / SP 线（10 条）**：facet 语义、子精灵负朝向与负帧、朝向编号、gTeamLuminance 运行期改写；可继续并入 颜色/合成线（COL 4、FOG 2、TER 1）。
3. **声音线（MUS 6、SFX 12、VOI 7）**：音乐对象定位/衰减与状态切换调用点、SFX 触发时刻与限频并发、人声事件分发与文案表。
4. **状态与时间（CAM 9、ST 4、CTL 6、ENG 1）**：相机轨道第三字段/缩放量纲、相机夹取高度与上界、0xf561a0 调用节奏、小地图输入 0x22 消费方、预设默认值表。
5. 以上 88 条均属静态可继续闭合；但按用户 04:59 新指令，本轮主线只保留「完整规范」相关任务，本台账重基不再作为主线，后续规范线以完整规范收齐为准，勿以旧缺口清单为边界。

## 五、方法与校验

1. `scripts/build_linemap.py`：对唯一变化文件 app.js 用 difflib 逐行相等块建 R44→当前行映射（5159→5255，映射 5148，未映射 11），并核对 460 个 public 文件哈希（改 1、增 1、删 0）。
2. `scripts/rebase_r52.py`：从 `work/r44/audit-rebase/tracks` 原件重算，只重定位 `public/<file>:行` 引用；statement 与 rule_id 与 R44 逐字节相同（验证差 0）；impl_ref 共 191 行变化、374 处 app.js 引用。
3. `scripts/patch_r52.py`：施加 10 条人工核对后的依据/状态（含 1 条状态改判）。
4. `scripts/classify_gaps.py`：按上述口径归类 351 条并回写 ledger-summary.json 的 gap_classification 段。
5. 校验：351 行 7 列；584 处文件行号引用全部在对应文件行数内、0 坏；计数与 gap-classification 一致。

## 六、交付物

tracks/*.tsv（4 份，351 行）、results/app.js.line-map.json、results/linemap-summary.json、results/ledger-summary.json、results/gap-classification.tsv、scripts/build_linemap.py、rebase_r52.py、patch_r52.py、classify_gaps.py、本文件、SUMMARY-TO-LEAD.md、CLEANUP-LOG.md。
