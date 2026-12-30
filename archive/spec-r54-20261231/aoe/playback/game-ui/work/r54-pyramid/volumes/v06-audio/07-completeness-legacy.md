<!-- r54:nav:start -->
# P07 §10–§11 完整性核对与旧规范对照

> r54 金字塔篇文件 · **V06-C07** · 所属卷：[V06　声音：配乐、音效、语音与混音](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L2049–L2168（120 行） |
| 原文字节 | 8,221 |
| 本篇原文 sha256 | `a9efcf96d43af876e50857dbff960ba15cb9c0c9d606a63baf44a46c74fc9d3c` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V06-C06](06-mix-dynamic-events.md) · 下一篇：[V06-C08](08-open-items-pointers.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L2049　10. 完整性核对（全量枚举，逐项对账）
- L2075　11. 与旧规范全量条目的对照
- L2077　11.1 旧 MUS（p1-music/SPEC-FINAL.md + CONTINUATION.md）
- L2106　11.2 旧 SFX（p1-sfx/SPEC.md、CONTINUATION.md SFX-21..28、THIRD.md SFX-29..33）
- L2142　11.3 旧 VOI（p1-voice/SPEC.md）
- L2163　11.4 旧 p1-state 与声音相关的条目

<!-- r54:nav:end -->
<!-- r54:src:start -->
### 10. 完整性核对（全量枚举，逐项对账）

| 对象/范围 | 枚举范围 | 数量 | 覆盖方式 |
|---|---|---|---|
| pck / bank | 安装目录 `wwise/` | 18 pck / 32 bank（根层 14 + en 层 18） | `results/pck-banks.json`；`banks/`、`banks_xml/` 32 份 |
| CAkEvent | 32 bank | 8,244 记录 / 8,241 号 | `results/hirc-inventory.json`、`sub/sfx/evidence/sfx-event-table.json`、`sub/voice/evidence/voice-events.json` |
| 动作 | 32 bank | 去重 8,629（Play 8,300 等见 AUD-30） | `sub/sfx/evidence/hirc-full-graph.json.actions` |
| CAkSound | 32 bank | 18,220 | `hirc-inventory`、`hirc-full-graph.json.sounds`（去重键 18,113） |
| RanSeq / Switch / ActorMixer / Layer | 32 bank | 3,276 / 385 / 532 / 11 | 同上 + `sub/sfx/REPORT.md` §5 |
| 事件→声音叶路径、媒体源 | 32 bank | 19,407 / 14,210 | `sub/voice/evidence/voice-events.json` |
| 媒体时长 | 内嵌 DIDX + pck 流式表 | 8,016 事件有、42 事件无（41 外源 + 1 音频输入） | `stream-durations-by-id.json`、`stream-sources.json` |
| 音乐对象 | 3 个音乐 bank | MusicSwitch 3、MusicRanSeq 17、MusicSegment 143、MusicTrack 140、Stinger 107、Dialogue 7 | `hirc-inventory`、`sub/music/REPORT.md` §二 |
| 总线 / FX / 衰减 / 设备 | Init（+内容 bank 衰减） | 31 / 1 / 12 / 13 张 8 ID / 3 | `sub/mix/results/init-full.json`、`attenuations.json` |
| 节点 RTPC / 总线 RTPC | 全量 | 对象 7 条（RanSeq）；总线 53 条 | `init-full.json`、`object-rtpcs.json` |
| 3D 节点 | 全 bank | 230 个（分类见 AUD-113） | `sub/mix/results/positioning-stats.json` |
| 事件名 → 事件号 | 可执行文件字符串 | 173 个命中 | `results/event-name-hits.json` |
| sounds.json | 53 键 | 52 可播 / 1 事件壳 | `sub/voice/evidence/sounds-json-53.json` |
| 单位语音 DAT | 选中/训练/死亡等 | 122 个互异事件 | `unit-voice-map.json` |
| DAT sound_list | 930 行 | 439 张有项、5,210 项 | `playback/audio/evidence/dat-sounds.tsv` |
| 引擎函数 | WwiseManager 区间 `0x102aff138–0x102b0efb4` | 253 个起址全列 | `sub/flow/logs/funcs_wwise_range.json` |
| 可执行文件字符串 | Wwise 区间 | 199 条 | `sub/flow/logs/strings_wwise_range.txt` |

**全量枚举未覆盖的领域（明确边界）**：Wwise 内部 DSP 的机器码求值（滤波器/压缩器/混响）只解出参数块与 Meter 弹道；DSP 的采样级实现、重采样、输出设备行为未做；Windows/Steam 平台差异未取；中文语音层本机无包。

---

### 11. 与旧规范全量条目的对照

#### 11.1 旧 MUS（p1-music/SPEC-FINAL.md + CONTINUATION.md）

| 旧编号 | 本轮对新编号/状态 |
|---|---|
| MUS-01 状态名与分支 | AUD-61/62（9 键含 0x85ddac18 未反查；Pompeii 8 键） |
| MUS-02 每状态播放列表 | AUD-65（细化到项数、时长） |
| MUS-03 map 单段长曲 | AUD-65（117251.917 / 118153.854 / trim −901.9375） |
| MUS-04 六条转场 | AUD-66（含 Pompeii 4 条） |
| MUS-05 8 个事件、Pause/Resume 指向同号总线 | AUD-67 **已复核为真**（bIsBus=1，不再是「疑似偏移」） |
| MUS-06 11 项轨道表 `0x10461cdf4` | 本轮未复核，保留旧结论；通道默认事件见 AUD-56（VO-20） |
| MUS-07 音乐总线链 | AUD-100（复核一致） |
| MUS-08 全局衰减表 340447432 | AUD-114（只作 ENVS 全局默认，SFX 不引用） |
| MUS-09 两个音乐声音 3D 定位位=3 | AUD-73（仍未证是否使用） |
| MUS-10 文明选择音 | AUD-69（全量 63 叶、默认 random、−12 dB） |
| MUS-11 对象规模 | AUD-30（口径改为逐 bank 全量；旧 197/458 不采用） |
| MUS-12 11 项表 10 个事件在 Base_SFX、9 外源 | 保留；外部源 Sound 与模板见 AUD-36；通道默认表见 AUD-56 |
| MUS-13 bank 名 | AUD-04、AUD-30（全部 32 bank 名表已核） |
| MUS-14 状态切换函数无直接调用者 | **已推进**：`0x102b03f14` 有 50 个调用者，胜负在前端结果屏（AUD-64）；回放结束时机仍 AUD-70 未证 |
| MUS-15 Loop/Shuffle 语义 | AUD-65（[公开语义]） |
| MUS-16/18/19/20 音量选项与五个设置函数 | AUD-105、AUD-106、AUD-125（复核一致） |
| MUS-17 总线初值/曲线 | AUD-101–103、AUD-107 |
| MUS-U-01 状态切换时机 | AUD-64、AUD-70（部分推进） |
| MUS-U-02 洗牌重复计数 | 未变，未证 |
| MUS-U-03 9 个外部源运行期数据 | AUD-49（文件名→源实例机制未证） |
| MUS-U-04 Pause/Resume 同号总线 | **已关闭**（AUD-67） |
| MUS-U-05 滑杆分派/旁白联动 | AUD-106、AUD-107（部分） |
| MUS-U-06 环境声与配乐是否叠加 | 未变，未证 |
| MUS-U-07 两库同号状态容器加载取舍 | AUD-62（结构上互补；运行期取舍未证） |

#### 11.2 旧 SFX（p1-sfx/SPEC.md、CONTINUATION.md SFX-21..28、THIRD.md SFX-29..33）

| 旧编号 | 本轮对照 |
|---|---|
| SFX-01 FNV-1 事件号 | AUD-20（173 名 + 53 键全中） |
| SFX-02 53 项 sounds.json | AUD-23（52 可播、8 键大小写不同） |
| SFX-03 ClickSound `?` 写法 | AUD-24（284 处 5 种值） |
| SFX-04 Wwise 库结构 | AUD-30–32（全量 32 bank） |
| SFX-05 DAT sound_list 930 表 | AUD-42（439 张 5210 项、87 张和不等） |
| SFX-06 CA 的变体抽取（参考） | **已被本体取代**：AUD-40/41（本体逐指令） |
| SFX-07 本体与 CA 共用模板 | AUD-36（三套模板、两路 3D/2D） |
| SFX-08 SoundEvent 三字段 | AUD-48 |
| SFX-09 CA flags 位义 | 仅 CA 参考；本体 flags 见 AUD-43 |
| SFX-10 触发来源字段 | AUD-48 |
| SFX-11 短录像 44 事件统计 | AUD-120 |
| SFX-12 一次触发选一个变体 | AUD-40（本体证实） |
| SFX-13 同事件多帧重复触发无显式限频 | 更正：AUD-35 节点级 maxInstances；事件级全 0 |
| SFX-14 回放可推导量 | AUD-120 |
| SFX-15 CA 的选中/界面触发 | 仅参考；AUD-25/46/84 |
| SFX-16 参考录音不能归因 | AUD-123 |
| SFX-17 CA 的 MT19937 | **已被本体取代**：AUD-41（自制 16 字 RNG） |
| SFX-18 节流并发 | AUD-122（节点级数据有，运行未证） |
| SFX-19 11 项轨道表 | AUD-56（10 事件存在，1 缺目标） |
| SFX-20 三类事件在音乐 bank | AUD-85 |
| SFX-21 变体抽取指令 | AUD-40 |
| SFX-22 模板事件二选一 | AUD-44、AUD-36 |
| SFX-23 自制 RNG 15 位 | AUD-41 |
| SFX-24 RNG 共用 | AUD-41 |
| SFX-25 模板在库中落点 | AUD-36 |
| SFX-26 白名单分类器 | AUD-45 |
| SFX-27 实体触发入口 | AUD-46 |
| SFX-28 回放可推导量清单 | AUD-120 |
| SFX-29 flags 位义（bit1 无置位者） | AUD-43/44 |
| SFX-30 触发时机间接通路 | AUD-46/121 |
| SFX-31 回放可推导数据表 | `work/p1-spec/p1-sfx/data/event-variants.json`（旧目录）；本轮不重出。旧 THIRD 的 32/33 未出现在旧文本条目中（核实只有 29..31） |

#### 11.3 旧 VOI（p1-voice/SPEC.md）

| 旧编号 | 本轮对照 |
|---|---|
| VOI-01/02 名称解析 | AUD-20/22；AUD-51（InputType 组） |
| VOI-03 界面音在根层、语音在语言层 | AUD-83（更正：单位语音在根层，语言层只含战役/场景旁白与骂阵） |
| VOI-04 53 键 52 可播 | AUD-23 |
| VOI-05/06/07 控件声音字段与 `no sound` | AUD-24 |
| VOI-08 100 处调用、24 键 | AUD-25 |
| VOI-09 事件分发 1..169 | AUD-84 |
| VOI-10 科技/升时代选键 | AUD-84 |
| VOI-11 胜负选键 | AUD-84 |
| VOI-12 骂阵格式化 | AUD-82 |
| VOI-13 CA 事件语义 | 仅参考 |
| VOI-14 受伤/死亡语字段几乎全 0 | 未重验；AUD-80 给出有值事件 3 个 |
| VOI-15 单位语音 DAT 字段 | AUD-80 |
| VOI-16 选中/训练各缺 1 个 | **已更正**：两个事件都在 Pompeii_SFX（AUD-80） |
| VOI-17 变体抽取（CA） | **已取代**：AUD-40/41 |
| VOI-18 权重和不等于 100 | AUD-42 |
| VOI-19 63 文明行重复 | 未重验（属 DAT 结构，非声音规则） |

#### 11.4 旧 p1-state 与声音相关的条目

p1-state 四份文档（SPEC-FINAL / CONTINUATION / THIRD / FOURTH）全文未含声音、音乐、音频规则条目；声音卷不含状态/时间线的其它规则，二者只在「每帧更新末尾提交渲染」「回放结束是否进结果屏」两处相交（AUD-10、AUD-70）。

---

<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V06-C06](06-mix-dynamic-events.md) · 下一篇：[V06-C08](08-open-items-pointers.md)
<!-- r54:nav:end -->
