<!-- r54:nav:start -->
# P07 §4 声音库数据面（全量枚举）

> r54 金字塔篇文件 · **V06-C03** · 所属卷：[V06　声音：配乐、音效、语音与混音](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L1936–L1952（17 行） |
| 原文字节 | 6,270 |
| 本篇原文 sha256 | `1b88035ffbcb0ab683ab6dc9fc2eb084e023a39d2ad1b157e4f4f253e371b264` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V06-C02](02-init-event-entry.md) · 下一篇：[V06-C04](04-selection-rules.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L1936　4. 阶段三：声音库数据面（全量枚举）

<!-- r54:nav:end -->
<!-- r54:src:start -->
### 4. 阶段三：声音库数据面（全量枚举）

| 编号 | 规则 | 依据 | 等级 |
|---|---|---|---|
| AUD-30 | 32 个 bank 的对象总量（逐 bank 全量计数）：CAkEvent 8,244 记录 / 8,241 个互异事件号；CAkSound 18,220；CAkRanSeqCntr 3,276；CAkSwitchCntr 385；CAkActorMixer 532；CAkLayerCntr 11；CAkBus 31；CAkAuxBus 1；CAkFxShareSet 12；CAkFxCustom 1；CAkAttenuation 13；CAkDialogueEvent 7；CAkMusicSwitchCntr 3；CAkMusicRanSeqCntr 17；CAkMusicSegment 143；CAkMusicTrack 140；CAkStinger 107；CAkAudioDevice 3；CAkConversionTable 41；去重后动作 8,629 条（Play 8,300、Stop 185、PlayEvent 109、SetState 11、Resume 10、Pause 9、SetAkProp 9）。**口径说明**：sub/sfx 报告的对象图以对象号为键，跨 bank 同号对象互相覆盖，故其 Sound 18,113、RanSeq 3,274、ActorMixer 504 偏低（差 107 / 2 / 28），属统计口径差异；本表逐 bank 全量为准。 | `results/hirc-inventory.json`（本稿复算合计）；`sub/sfx/REPORT.md` §5 | [数据] |
| AUD-31 | 事件 → 动作 → 目标：`CAkEvent{instanceLimit u16, cooldownTime f32, actions[]}`；`CAkActionPlay{idExt=目标, props{58 DelayTime,59 TransitionTime,60 Probability}, extra{eFadeCurve, bankID}}`。目标可以是 Sound、RanSeqCntr、SwitchCntr、ActorMixer、LayerCntr、音乐段/音乐开关容器。`CAkActionPlayEvent` 指向另一事件（嵌套，可解析率 100%）。全库 19,407 条事件→声音叶路径，14,210 个互异媒体源；6,895 个事件只有 1 个声音叶。事件落空全部已归因：无动作 33、有动作无目标 78、有目标但 0 声音叶 186（其中 `Base_Civilization_Music` 73 个只到音乐段）。 | `sub/voice/evidence/voice-events.json`；`sub/sfx/evidence/sfx-event-table.json`、`hirc-full-graph.json` | [数据] |
| AUD-32 | 媒体来源：`CAkSound.ulPluginID` 决定来源。VORBIS `0x00040001`、OPUS `0x00140001`、PCM `0x00010001`、ADPCM `0x00020001` 从内嵌 DIDX/DATA 或 pck 流式表取波形；`0x00080001`（EXTERNAL_SOURCE）无波形，由游戏运行时把外部文件名挂到占位声音；`0x00C80002` 是 Wwise Audio Input（1 个事件 2542349378）。全库 8,016 个事件可解出媒体时长（合计 186,334.2 s）；42 个事件时长不可知 = 41 个外部源 + 1 个音频输入。StreamType：Data 11,182、Streaming 5,040、PrefetchStreaming 1,891。 | `sub/voice/scripts/*`；`sub/sfx/REPORT.md` §1.3 | [数据] |
| AUD-33 | RanSeqCntr（随机/序列容器）语义来自 bank 字段：eMode Random 3,241 / Sequence 33；eRandomMode Shuffle 2,786 / Normal 488；循环 sLoopCount 1→3,242 个、0→32 个；防重复 wAvoidRepeatCount 1(3,014)/3(162)/2(32)/4(25)/0(13) 等；`playlist` 为 `[childID, weight]` 列表（权重 50000 为主），**播放顺序以 playlist 为准，children 顺序不能当播放顺序（两者仅 1,320/3,274 相同）**；eTransitionMode 3,228 个 Disabled、17 个 Delay，fTransitionTime 多为 1000 ms。具体抽签算法（随机消费顺序、权重语义）属 Wwise 运行时，未从原版指令证明。 | `sub/sfx/REPORT.md` §2.2；`hirc-full-graph.json` | [数据]+[公开语义] |
| AUD-34 | SwitchCntr 385 个：全部 eGroupType=0（Switch）；共有 3,667 条分支（SwitchPackage），不同 switchID 83 个；384 个有分支且默认分支在分支表内；1 个（373115949）无组。组分布：`3602987815`(InputType) 342 个、`1977672554`(Civilization) 41 个、`812013758` 1 个、组 0 1 个。文明组 64 分支中 62 个能与文明名 FNV 对应（如 britons→229411992）。分支过渡参数样本全 0。 | `sub/sfx/REPORT.md` §2.3；`sub/voice/evidence/switch-containers.json` | [数据] |
| AUD-35 | ActorMixer 是透传分组（504 个去重/532 个全量，80 个带定位位），LayerCntr 是层容器（11 个）。节点级实例与虚拟化字段：u16MaxNumInstance 非 0 的 Sound 879、RanSeq 574、Switch 42（ActorMixer 无此字段）；eVirtualQueueBehavior、eBelowThresholdBehavior、bKillNewest、bUseVirtualBehavior 等由 Wwise 运行时执行；**事件级 instanceLimit 与 cooldownTime 全库 8,244 条均为 0**。 | `sub/sfx/REPORT.md` §1.3、§3.5 | [数据] |
| AUD-36 | 模板事件（游戏本体用于外部源变体的占位事件）三套：① flags&0xa==0 → 事件 `0x62d4b3ec` → 动作 751965191 → Sound 417851578，source `0x7eee6ca3`，**3D、衰减 456373050、maxInst 50**，父 ActorMixer 328746371（OverrideBus = sfx 总线 393239870）；② flags&0xa!=0 → 事件 `0xc56602c8` → 动作 617642888 → Sound 481699849，source `0xd6736941`，**2D、无衰减、不限**；③ `0x5c267470`（CA 侧用）→ 动作 210357789 → Sound 394195365，source `0xe8fa71eb`，2D、maxInst 1，**不由选择器产生**，是对象选中音字段的默认事件号（`0x10320cf28` 兜底实参）。 | `sub/sfx/REPORT.md` §2.4；p1-sfx SFX-22/25/29 | [引擎]+[数据] |
| AUD-37 | `CAkDialogueEvent` 7 个：`Base_Civilization_Music` 1（63 键，文明组）、`Base_Music` 3（32/46/2 叶，组 2613926250、3108379122、3991942870）、`Pompeii_Music` 3（0/18/26 叶）。全部 uMode=BestMatch、深度 1、单 Switch 参数。**32 个 bank 内没有任何 Play 动作指向它们**，二进制里也没有它们的 32 位常量 → 触发者未证。其中 1550427076 的 63 个键与 `Play_Civilization_Jingle` 的键集相同但叶源全不同（见 AUD-71）。 | `sub/voice/evidence/dialogue-events.json` | [数据]+[未证] |
| AUD-38 | 3 个事件号在 `Base_SFX` 与 `Base_Music` 同时出现（1916399979、2238515198、4259331272）；`Base_Civilization_Music` 另有 73 个只到音乐段的事件、`Play_Civilization_Jingle` 1 个（§6）。80 条 Play 指向音乐段（76 CAkMusicSegment + 2 CAkMusicSwitchCntr），属配乐线；2 个未解析目标（123289202、1020841648）只在 idExt 出现，原因未定。 | `sub/sfx/REPORT.md` §1.2、§1.4 | [数据]+[未证] |
| AUD-39 | 事件名命中面：可执行文件字符串经 FNV-1 反查到 173 个事件名（含 `Play_Taunt_NN` 等）；另有 52 个文明文明名、若干组名（见 AUD-20）。其余事件号在二进制中无明文名，不得臆测命名。 | `results/event-name-hits.json` | [数据] |

---

<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V06-C02](02-init-event-entry.md) · 下一篇：[V06-C04](04-selection-rules.md)
<!-- r54:nav:end -->
