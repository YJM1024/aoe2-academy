<!-- r54:nav:start -->
# P07 §12–§13 未闭合项与证据文件指针

> r54 金字塔篇文件 · **V06-C08** · 所属卷：[V06　声音：配乐、音效、语音与混音](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L2169–L2228（60 行） |
| 原文字节 | 6,714 |
| 本篇原文 sha256 | `97aa7a32c0427d4174458750817556ca8c113a5c97bec25ab29601884f86e115` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V06-C07](07-completeness-legacy.md) · 下一篇：[V07-C01](../v07-backend/01-overview-renderer.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L2169　12. 未闭合项清单（静态边界与后续获取路径）
- L2201　13. 子线报告与证据文件指针

<!-- r54:nav:end -->
<!-- r54:src:start -->
### 12. 未闭合项清单（静态边界与后续获取路径）

| 编号 | 事项 | 现状 | 后续获取路径 |
|---|---|---|---|
| AUD-U-01 | 事件触发时机（谁在什么帧调用 `0x1034ce5a4` / `0x10320cd7c`） | 无直接调用者；已知观察者/回调结构（AUD-46） | 静态追虚表/回调注册点；或运行期在 `0x102b07994` 下断点抓 (eventId, source, flags) 与调用栈 |
| AUD-U-02 | RNG 种子与初值写入方、是否随回放重置 | 状态对象 `0x105707000+0xf98`，写入 code 未找到 | 追写入该全局的 code；或运行期对照 |
| AUD-U-03 | flags bit1 的语义与置位者 | 全文本无置位点（AUD-43） | 追调用者传入；或运行期抓 |
| AUD-U-04 | 变体文件名 → 外部源实例的映射 | 非 FNV（AUD-49） | 追 SetExternalSource 类调用点或运行期 |
| AUD-U-05 | 2 个无节点目标（123289202、1020841648） | 只在 idExt 出现 | 检查未安装 DLC bank 或 wwiser 跳过项 |
| AUD-U-06 | `0xfb338bb8` 的 idExt 123289202；越界默认 0x4f0d7d24 | 前者 0 声音叶、后者不在任何 bank | 同上 |
| AUD-U-07 | 7 个 DialogueEvent 触发者；InputType 第三值名 | 无 Play 动作指向；名字未反查 | 追运行期参数设置；或更全词表 |
| AUD-U-08 | 事件号从无明文名的 52 个文明键 + 26 个文明开关值名 | 38/64 有名字 | 找引擎文明名表 |
| AUD-U-09 | 4 处动态键（0x10339a20c 等） | 未还原 | 追寄存器来源 |
| AUD-U-10 | 选中语音引擎调用点 | 同 AUD-U-01 | 同上 |
| AUD-U-11 | 本机无 `zh/` 语音层 | 只有 en 层 | 取 Windows/中文语音包；或用户提供 |
| AUD-U-12 | 回放结束时是否自动进结果屏 → 切胜负曲 | 全二进制只有结算/统计屏初始化能置 win/lose（AUD-70） | 追结果屏初始化的调用者（UI 虚表）；或运行期 |
| AUD-U-13 | 音乐 state 8 语义、`0x102b03f14` 的 flag、`0x476fe31a` 事件 | 未证 | 读 `0x102b03f14` 后半段；查未安装 bank |
| AUD-U-14 | 洗牌重复引用计数（MUS-U-02） | 无数据 | Wwise 文档/运行期 |
| AUD-U-15 | 环境声与配乐是否叠加、ambience 事件触发 | 总线分支已分；触发未证 | 追 ambience 事件（219304270 等环境事件）的调用点 |
| AUD-U-16 | 3D 定位运行期求值；4 个 float 语义；哪些节点实际走 3D | 只有数据面 | 追 setter 调用链；或运行期 |
| AUD-U-17 | 衰减曲线 24 槽的槽名映射与 −2 含义 | 只有 Wwise 文档候选 | 对照 Wwise SDK 头/官方文档，不能从 bank 自证 |
| AUD-U-18 | Compressor 字段名与时间单位；EQ ParamID 203/303 语义；RoomVerb DSP | 参数块已解，字段名未证 | Wwise 插件 ID 对照表/Win 版二进制 |
| AUD-U-19 | Meter counter 初值、取样方式、与 RTPC 曲线联动 | 弹道已转写，其余未证 | 运行期埋点 |
| AUD-U-20 | 旁白闪避触发源与起止（哪种信号算旁白活跃） | bank 无阈值数据 | 追旁白事件路径/RTPC 写入点 |
| AUD-U-21 | 音乐总线 5 条 CAkActionSetAkProp（pID 59）语义 | 见 AUD-72 | 查 pID 59 在 SetAkProp 中的真实属性 |
| AUD-U-22 | 音乐选项 4 首字段 250 是否默认值 | 见 AUD-106 | 追选项初始化路径；运行期读设置文件 |
| AUD-U-23 | 输出采样率、设备参数块、AudiodDevice 12 字节 | 静态无 | 运行期/硬件 |
| AUD-U-24 | 恢复/暂停事件 3473582580、2238515198 的触发时机 | 数据已证 | 追调用点 |
| AUD-U-25 | 3 个跨 bank 重复事件内容是否一致；SDK SetListener 具体哪条 | 数据可查 | 逐条对比 JSON |

---

### 13. 子线报告与证据文件指针

所有文件在 `playback/game-ui/work/r52/audio-mix/`：

| 子线 | 报告 | 关键证据 |
|---|---|---|
| flow（整体流程/入口） | `sub/flow/REPORT.md` | `sub/flow/logs/fn_*.txt`、`funcs_wwise_range.json`、`strings_wwise_range.txt`、`table_game_wwise_methods.txt`、`table_sdk_methods.txt`、`results/evidence-flow.json` |
| sfx（对局音效） | `sub/sfx/REPORT.md` | `sub/sfx/evidence/sfx-event-table.json`、`hirc-full-graph.json`、`hirc-enrich-raw.json`、`asm-rng-variant.txt` |
| voice（语音/提示音） | `sub/voice/REPORT.md` | `sub/voice/evidence/*.json`（15 份）：voice-events、voice-bank-summary、bank-names、dialogue-events、dialogue-keys-named、sounds-json-53、unit-voice-map、switch-containers、switch-group-reach、channel-default-event-table、sound-positioning、stream-durations-by-id、stream-sources、zh-events-summary、bnk-names-in-binary |
| music（配乐） | `sub/music/REPORT.md` | `sub/music/evidence/music-flow-static.json`、`civ-jingle-switch-map.json`、`results/music-tree-*.json`、`stingers-*.json` |
| mix（混音/总线/衰减/FX） | `sub/mix/REPORT.md` | `sub/mix/results/evidence-mix.json`、`init-full.json`、`attenuations.json`、`object-rtpcs.json`、`positioning-stats.json` |
| 父线全量提取 | `README-banks.md` | `results/pck-banks.json`、`bank-object-counts.json`、`hirc-inventory.json`、`events-actions.json`、`event-name-hits.json`、`init-mix-graph.json`、`de-key-civnames.json`；`banks_xml/` 32 份 XML；`banks/` 32 份 bnk |
| 前轮承接（只读） | `work/r49/audio-next2/REPORT.md`（Meter/Compressor/EQ）、`work/r47/audio-mixrules/REPORT.md`（闪避/总线曲线）、`work/r50/audio-musicstate/REPORT.md`（状态分派） | 各目录 results/evidence |
| 旧规范（只作核对） | `work/p1-spec/p1-music/SPEC-FINAL.md`、`p1-sfx/{SPEC,CONTINUATION,THIRD}`、`p1-voice/SPEC.md`、`p1-state/*` | — |

**自测与复算**（本稿新增的核对，均可复跑）：
1. 32 bank 的 HIRC 对象逐型合计与 `results/hirc-inventory.json` 对账一致（AUD-30 数字为本稿从 inventory 直接求和）；与 sub/sfx 图文件计数差异已定位为跨 bank 同号去重口径，并已列入 AUD-30 说明。
2. FNV-1 复算：Civilization、InputType、music、sfx、ui、vo、narration、campaign、ambience、master audio bus、britons、random、Keyboard、Controller、Play_Civilization_Jingle、8 个音乐状态名与 0x10461cde8 两值——全部与本稿写的哈希一致。
3. 逐子线报告与旧规范条目的覆盖对照表（§11）163 条编号全部有落点（旧 MUS 19 条 + MUS-U 7 条；SFX 31 条；VOI 19 条；p1-state 0 条声音条目）。
4. 本稿引用的每个地址、对象号均可在对应子线报告与 evidence 文件中查得；无本稿新造的数值。

---

*本分册按「整体流程 → 各阶段 → 每条规则（规则·依据·适用范围与已证/未证边界）」组织；未闭合项不以边界结案，如实标注并给后续路径。规范产出后停止执行，等用户确认。*


---

<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V06-C07](07-completeness-legacy.md) · 下一篇：[V07-C01](../v07-backend/01-overview-renderer.md)
<!-- r54:nav:end -->
