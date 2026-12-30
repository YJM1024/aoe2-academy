# r52a-sfx 报告：对局内音效与音效事件全量规则（Wwise bank 数据面 + 游戏本体静态规则）

对象：AoE2 DE macOS arm64 原版安装包（`Age Of Empires II`，VA−0x100000000）与游戏安装目录 Wwise bank（`banks_xml/*.xml`，wwiser 解析，bank 版本 172；31 个语言/内容 bank）。
只做静态取证：未启动游戏、未改 public/metrics/PROJECT-STATUS/.git、未删文件、未再派子代理。
产物：`REPORT.md`；`evidence/sfx-event-table.json`（事件表全量，8244 条记录）；`evidence/hirc-full-graph.json`（全 HIRC 节点图，约 14 MB）；`evidence/hirc-enrich-raw.json`（节点附加属性）；`evidence/asm-rng-variant.txt`（RNG 与变体抽取/模板选择的原始反汇编）；`scripts/build_graph.py`、`scripts/enrich_nodes.py`。

> 范围：对局内音效与音效事件的完整流程与规则。语音（单位回应语音、播报）、界面提示音、配乐状态机、混音总线/音量映射、字幕不在本册展开（分别见 sub/voice、sub/mix、sub/music）。

---

## 0. 结论摘要

1. **数据面已全量枚举。** 31 个 bank 中 8241 个不同事件（8244 条记录，3 个事件号在 Base 与 Base.1 重复出现）；每个事件记录其动作表、动作类型、播放目标与目标可达的全部节点（Sound / RanSeqCntr / SwitchCntr / ActorMixer / LayerCntr）。事件表统计见 §1.2。
2. **事件→动作→目标链**：8300 条 `CAkActionPlay`（直接播节点）、109 条 `CAkActionPlayEvent`（嵌套事件）、185 条 Stop、10 条 Resume、9 条 Pause、9 条 SetAkProp、11 条 SetState。80 条 Play 目标不是 SFX 节点，而是音乐段（76 个 CAkMusicSegment + 2 个 CAkMusicSwitchCntr）或 2 个无节点 ID；它们属于配乐线，不在音效册。158 个事件（159 条记录）的可达节点为空（只有 Stop/SetState/Pause 等控制动作，或只指向其它事件）。39 个事件直接播放 36 个外部源 Sound（EXTERNAL_SOURCE）。41 条记录（39 个不同事件号）**可达**外部源节点。
3. **Sound 属性**：bank 共 18113 个 CAkSound（含 en_/DLC 重复 bank），全部 13 类属性中与本册相关的是：Volume、Pitch、LPF/HPF、MakeUpGain、Priority、UserAuxSendVolume0、InitialDelay、Positioning_CenterPercent、PriorityDistanceOffset、DelayTime、TransitionTime、Probability、Loop、AttenuationID；另有播流类型（Data/Streaming/PrefetchStreaming）、外源媒体 ID、缓存大小、max instance、virtual queue、below-threshold 行为。
4. **定位与衰减是“点对点”的，不是全局一张表。** 13 张衰减表中 8 个不同 ID：全局环境默认引用 340447432（ENVS chunk，只有 8 条 dB/线性曲线，2 点 0→−1 dB、0→0 摆位），**但该表没有被任何 SFX 节点引用**（没有节点 pID 75=340447432）。真正被 SFX 节点引用的是其余 7 个 ID（共 51 处引用，其中 673356553 只被 1 个 RanSeqCntr 引用）。340447432 是“未被覆盖时的默认环境衰减”，不是 SFX 的共用衰减。3D 定位只在 15 个 Sound 记录（Base__0ddf6936 12 个 + Base__61a7d0be 2 个 + Pompeii__28a8799c 1 个，含跨 bank 的同 ID 重复，去重后 12 个不同 ID）与 9 个 RanSeqCntr 上启用（§4）。
5. **游戏本体侧的静态规则**（来自对 Mac 可执行文件的逐指令静态分析，上一轮 p1-sfx 已做，本轮复核并标出未证边界）：事件名→事件号 FNV-1；变体表抽取（RNG 15 位、取模表头、文明组先、通用组后、权重累加、roll<累计命中）；模板事件二选一（flags&0xa）；白名单分类器；实体触发入口的 flags 置位。**本轮新证据**：从事件名表（173 个 FNV-1 命中）→ 事件 → 动作 → 目标节点这条链在数据面已闭合；模板事件与外部源 Sound 在 bank 中的落点已逐一核对；**两套模板事件对应的外部源分别是带衰减 456373050 的 3D Sound（417851578，maxInst=50）与无衰减的 2D Sound（481699849，maxInst=0）**，即“外源变体”最终走哪个内置占位 Sound 取决于模板分支（见 §2.4）。

---

## 1. 数据面全量枚举

### 1.1 范围与计数

| 项 | 数值 | 来源 |
|---|---|---|
| bank 文件 | 31（Base 7 + DLC 6 + Pompeii 3 + en_ 15，含同内容重复 bank） | `banks_xml/*.xml` |
| CAkEvent 记录 | 8244（不同事件号 8241；3 个号在 Base__0ddf6936 与 Base__61a7d0be 各一条） | `hirc-full-graph.json.events` |
| CAkAction（去重） | 8629，全部被某事件引用；4 个动作被 2 个事件共享 | 同上 `.actions` |
| CAkSound | 18113 | `.sounds` |
| CAkRanSeqCntr | 3274 | `.rans` |
| CAkSwitchCntr | 385 | `.switch` |
| CAkActorMixer | 504 | `.actors` |
| CAkLayerCntr | 11 | `.layers` |
| CAkEvent 有名称 | 173 个事件号（FNV-1 命中 `audio-mix/results/event-name-hits.json`） | `sfx-event-table.json.counts` |

事件记录字段：`event`（十进制）、`name`（可空，来自 173 个 FNV-1 名字命中）、`bank`、`instanceLimit`、`cooldownTime`、`actions[{action,type,target,props|extra}]`、`reaches`（可达节点类型集合）、`reachesExternalSource`、`reachableNodes`（可达节点数）。全表见 `evidence/sfx-event-table.json`。

### 1.2 全表结构统计

动作类型分布（按动作条数）：

| 动作类型 | 条数 | 作用 |
|---|---|---|
| CAkActionPlay | 8300 | 播目标节点（Sound 或容器） |
| CAkActionStop | 185 | 停目标（多为总线/容器） |
| CAkActionPlayEvent | 109 | 嵌套触发另一事件 |
| CAkActionSetState | 11 | 设状态组 |
| CAkActionResume | 10 | 恢复 |
| CAkActionPause | 9 | 暂停 |
| CAkActionSetAkProp | 9 | 设置属性（多数目标是总线 3991942870/393239870） |

- **事件的可达目标类型**（按不同事件号）：仅 Sound 6682 条；RanSeqCntr+Sound 977；SwitchCntr+Sound 357；空 159；RanSeq+Snd+Switch 40；仅 RanSeq 18；LayerCntr+Sound 11；其余组合略。不同事件号计数见 §1.3 与 `sfx-event-table.json`。
- **外部源**：39 个事件号（41 条记录）可达一个 EXTERNAL_SOURCE Sound（pluginID 0x80001 = 524289）；36 个 EXTERNAL_SOURCE Sound 共 11 万余条属性，其中 12 个带 3D 定位（§4）。外源 Sound 的 sourceID 就是外部文件名/素材 ID，由游戏运行时按变体名替换，故 bank 里表现为“没有可编码媒体”的占位节点。
- **空可达**：158 个事件号（159 条记录）——只有 Stop/SetState/Pause/SetAkProp，或只嵌套事件。典型如 `30729851`（campaign 状态切换事件：只 SetState + SetAkProp）。`219304270` jungle / `491961918` Forest / `787898836` Snow / `1083137563` FOG / `1850388778` desert 等环境事件是**停止 4 个环境 RanSeq + 播/停状态切换**类事件（既有 Play 又有 Stop），不是普通音效事件。
- **播放目标不是音效节点**：80 条 CAkActionPlay 指向 76 个 CAkMusicSegment + 2 个 CAkMusicSwitchCntr + 2 个未解析 ID（123289202、1020841648，见 §1.4），涉及 80 个事件号（多名为 Play_* 的配乐/界面音乐事件），归配乐线。

### 1.3 物体属性字段

Sound 的 props（pID→值）统计（18113 个 Sound 中出现的次数）：
Volume 1903、Priority 1429、UserAuxSendVolume0 989、MakeUpGain 86、LPF 69、Loop 37、HPF 19、Pitch 15、InitialDelay 12、AttenuationID 10（仅 6 个不同的衰减 ID，见 §4）、其余 0 或极少。
- 另 `rangedProps` 22 个节点（pID 36 InitialDelay 的上下限形式）。
- Max instance（u16MaxNumInstance）：Sound 非 0 共 879 个（1:863、2:3、4:1、5:1、20:5、40:2、50:4 等）；RanSeq 非 0 574 个（1:292、2:215、3:32、4:7、5:16 等）；Switch 非 0 42 个（2:32、1:10）。0 表示不限。**ActorMixer 无该字段**。
- 虚拟队列 eVirtualQueueBehavior：1=FromElapsedTime 22715、0=FromBeginning 5、2=FromStart 7；低于阈值行为 eBelowThresholdBehavior：0=ContinueToPlay 22688、1=PlayFromStart 16、2=StopProcessing 22、3=StopProcessingAndRelease 1；bNormalizeLoudness / bEnableEnvelope 全 0。
- 流式类型 StreamType：0=Data（内嵌）11182、2=Streaming 5040、1=PrefetchStreaming 1891；inMemorySize>0 的 18076 个。pluginID：0x40001 VORBIS 10410、0x20001 ADPCM 7594、0x10001 PCM 72、0x80001 EXTERNAL_SOURCE 36、0x140001 OPUS 1。
- Sound 的父节点 DirectParentID 指向 ActorMixer/RanSeq/Switch；ActorMixer 形成树，顶层挂在总线（OverrideBusId 或父链）上。ActorMixer 504 个（有 children 列表）；其中 80 个有 uBitsPositioning≠0。

### 1.4 结构缺口与未解析

- 2 个 Play 目标（123289202、1020841648）在 31 个 bank 的 XML 里找不到带该 ulID 的对象（只在 idExt 中出现），原因未定（可能来自未收录的 bank 或被 wwiser 跳过）；它们所属的事件仍按“目标未知”保留在 JSON。
- 3 个事件号在 Base__0ddf6936 与 Base__61a7d0be 各有一条记录（`1916399979`、`2238515198`、`4259331272`），内容是否一致见 `sfx-event-table.json`（bank 字段标出）。
- 事件的 `gap20_0`/`ulActionListSize` 已提取；`instanceLimit`、`cooldownTime` 全表 8244 条均为 0（无事件级节流/冷却设置）。

---

## 2. 事件→动作→目标链（数据面）

### 2.1 链的形态

`CAkEvent{instanceLimit u16, cooldownTime f32, actions[]}` → `CAkActionPlay{idExt=目标节点, props{58 DelayTime,59 TransitionTime,60 Probability}, extra{eFadeCurve, bankID}}` → 目标可以是：
- `CAkSound`（叶子）；
- `CAkRanSeqCntr`（随机/序列容器）→ children（Sound/RanSeq/Switch…）与 playlist（子项 + 权重）；
- `CAkSwitchCntr`（开关容器：开关组、各分支子对象）；
- `CAkActorMixer`（分组树，透传到 children）；
- `CAkLayerCntr`（层容器，11 个，children 列表）。
`CAkActionPlayEvent{idExt=另一事件号}` 形成事件的嵌套引用（109 条）；`CAkActionStop/Pause/Resume` 的目标既可以是节点也可以是总线（本报告中总线 ID 出现在 actions 的 target 中，见 §1.2）。

### 2.2 RanSeqCntr 播放列表全量规则

3274 个 RanSeqCntr：
- 模式 `eMode`：Random 3241、Sequence 33。`eRandomMode`：Shuffle 2786、Normal 488（另有 33 个 eMode=Sequence 者 eRandomMode=0）。`eTransitionMode`：Disabled 3228、Delay 17、…其它 1/2/3/4/5 少量。
- 循环：`sLoopCount` 1 → 3242 个；0 → 32 个。`sLoopModMin/Max` 全为 0（无随机循环次数）。`fTransitionTime` 多为 1000 ms（3246 个），少数 50/100/200/300/15000/18000/20000 ms；`fTransitionTimeModMin/Max` 多为 0，仅少部分容器带 ±5000 ms 的随机过渡。
- 防重复：`wAvoidRepeatCount` 1（3014）、3（162）、2（32）、4（25）、0（13）、9（9）、5（7）、10（5）。
- `byBitVector`：18（0x12）3208 个、26（0x1A）66 个。位域：bit1 bResetPlayListAtEachPlay、bit3 bIsContinuous、bit4 bIsGlobal 在 26 中均为 1，在 18 中 bit1=1、bit3/4 依值而定（解码位表见 XML 的 byBitVector 子字段）；bit0 `_bIsUsingWeight` 在抽样中为 0——但全部 RanSeq 的 playlist 权重多数是 50000 等，权重为“是否使用权重”开关之外的固定字段。
- **playlist**：`[[childID, weight], ...]`，共 10782+ 条项；权重 50000 为主（10782），另有 30000/40000/20000/10000/5000/1000/60000 少量。playlist 长度分布：4（1218）、1（1145）、3（340）、6（195）、5（169）、2（85）、8（27）、0（18）。**playlist 顺序与 children 顺序相同的只有 1320/3274**——不能把 children 顺序当播放顺序；播放顺序以 playlist 顺序为准，权重用权重栏。
- 随机/序列模型由引擎（Wwise 运行时）实现：`eMode Random` 用 playlist 权重抽取（`_bIsUsingWeight`）或等概率；`eMode Sequence` 按顺序走。**本册不模拟引擎的随机消费次数**，只给静态字段与已知语义；具体抽签算法属 Wwise 运行时，未从游戏本体指令证明。

### 2.3 SwitchCntr（385 个）

- 全部 `eGroupType`=0（Switch）；`bIsContinuousValidation` 全 0。
- 384 个有 SwitchList：默认分支 `ulDefaultSwitch` 非 0 且 384/384 都对应 SwitchList 中的一个 switchID；1 个（373115949）无组（ulNumSwitchGroups=0），只有 1 个 child 与 rParams。385 个容器共有 3667 条 SwitchPackage（分支），**不同的 switchID 只有 83 个**。
- Switch 组（ulGroupID）：`3602987815` 342 个、`1977672554` 41 个、`812013758` 1 个、0 1 个。后面两个与小组：1977672554 是初始化 STMG 里登记的 SwitchGroup 之一（绝大多数据 64 个分支，分支 switchID 与文明名 FNV-1 一致：`britons→229411992` 等，64 个分支中 62 个能与 `de-key-civnames.json` 的文明名逐一对应），**因此 1977672554 可判定为“文明”开关组**：每个分支一个文明的变体，默认分支=某个文明。3602987815 的 342 个容器多为 2 分支（317 个），分支 ID 无法与已知名字对应，语义未证（猜测是时代/状态/单位类型，不写死）。
- 每分支的子对象列表在 `switchGroups[].items`（多数分支 1 个节点）；每个子节点的 FadeInTime/FadeOutTime 在 `switchParams`，样本全为 0；`rParams` 的 byBitVector bIsFirstOnly / bContinueAcrossSwitch 均为 0（样本）。
- `SwitchCntr` 的 maxInstances：2（32 个）、1（10 个）、0（343 个）。

### 2.4 模板事件与外部源模板（与本册的界面）

p1-sfx（前轮）已定：`0x10320cd7c` 依据 sound entry `+0x10` flags 字中 `(flags & 0xa)!=0` 与否二选一套模板事件→source。本轮在数据面核对模板事件在 bank 中的落点：

| 选择 | 模板事件 | 动作 | 目标 Sound | 外部源 source | 3D? | maxInst | 衰减 pID75 | 父 ActorMixer |
|---|---|---|---|---|---|---|---|---|
| flags&0xa == 0 | 0x62d4b3ec (1658106860) | 751965191 | 417851578 | 0x7eee6ca3 (2129554595) | 是（pos3 / bits3d10） | 50 | 456373050 | 328746371（OverrideBus=sfx 393239870） |
| flags&0xa != 0 | 0xc56602c8 (3311796936) | 617642888 | 481699849 | 0xd6736941 (3597887809) | 否（未写 3D） | 0（不限） | 无 | 328746371 |
| 另（CA 侧用） | 0x5c267470 (1546024048) | 210357789 | 394195365 | 0xe8fa71eb (3908727275) | 否 | 1 | 无 | 386081386 |

结论（已证·数据）：Wwise 里两套游戏本体模板的占位 Sound 确实存在且结构不同——flags 未置位那一路（62d4b3ec）的 Sound **是 3D 定位节点，带衰减 456373050、maxInst 50**；置位那一路（c56602c8）是 2D、无衰减、无实例上限。`5c267470` 模板只在 Base.pck 有 Event、没有被选择器产生（前轮已证）；是否游戏本体另有引用未证。

运行时外部源先经 `SetExternalSource(sourceID)` 把真实文件挂到占位 Sound，再 PostEvent 模板事件。**变体文件名（DAT `sound_list` 项的 filename 去掉 .wav）→ 外部源 ID 的关系**：直接试 FNV-1（小写、带/不带 .wav 各 4416 个）对 36 个外源 sourceID 命中 0 个——说明“变体名→外源ID”不是 hash，而是引擎在运行时用名字查表/命名对象（`0x7eee6ca3` 是固定常量 source 号）。**未证：真实文件名如何映射到 source 实例**（属引擎运行时，静态未定）。

---

## 3. 游戏侧的选择规则（前轮已证 + 本轮复核）

### 3.1 事件名→事件号

`FNV-1`（先乘后异或），名字小写，32 位无符号：`h=2166136261; h=h*16777619; h^=byte`（逐字节）。173 个已知事件名命中 173/173（`results/event-name-hits.json`）；sounds.json 53 个 Play_* 键 53/53 命中（前轮）。

### 3.2 变体抽取 `0x10320cbb0`

- 调用一次自研 RNG `0x102864728` 得 15 位 `rand15`（0..32767）；`roll = rand15 % total_probability`（s16 表头，有符号取模；本机 930 张表表头全 100）。
- 表结构：表头 +0x28 起为“按文明分组”的组表（元素 0x20 字节），每组给出一段 0x78 字节项的区间；表头 +0x08 为通用项列表。项字段：+0x18 s16 percent、+0x24 32 位 resource/sound id、+0x70 u8 字节、+0x28..+0x40 名字等。
- 两轮：先文明组（若 w2 传入有效文明号且组表非空），再通用列表；先按组（或通用）遍历累加 percent，`roll < 累计` 命中。若文明组未命中则**不重置累计**地继续加通用项。
- 命中后若项 +0x70 字节==0 → 返回 2（走旧表兜底路径）；若 ==1 → 返回 0 命中文档。
- 失败返回：w9 奇数 → 1（停止，不播）；偶数 → 2（兜底）。
- 语义未证：w2 参数是否就是当前文明编号（结构上像，前轮 CA 侧也是文明优先）；+0x70 是启用位还是别的字段；文明组空时是否回通用。
- **数据校验**（本机 DAT `sound_list` 930 行，TSV 经 `playback/audio/evidence/dat-sounds.tsv` 复核）：有变体的 439 张、共 5210 项；352 张各项和==表头 100、87 张不等；文明字段 -1（通用）1144 项、64 种取值（1..63）；`play_delay` 全 0、`cache_time` 全 300000、`total_probability` 全 100。所以“按表头取模”与“实际累加”在 87 张表上会走出不同的结果，必须以引擎的 `roll<累计` 累加为准，**不能归一化成除累加和**。

### 3.3 标志与白名单

- `0x1034ce5a4`（实体触发入口）对类型 `'F'`（0x46）的对象置 flag bit0；事件号在白名单 `0x102b0516c` 中置 bit2；调用方传非 0 置 bit3。bit1（0x2）未找到置位者。
- `0x10320cd7c` 用 `(flags & 0xa) != 0` 选模板（§2.4）。
- `0x102b0516c` 是事件号二分判定，短录像 44 个事件全为 0。
- `byBitVector`/flags 是两套不同的位：Wwise 节点自身的 AdvSettings/Positioning bit 与游戏入口的 sound entry flags 不是一回事。

### 3.4 触发来源（数据面，来自回放状态字段）

- 图形/Sprite：`mainSoundEvent`（图形级 `wwise_sound_id`）与 `soundList.frame0/1/2 → event0/1/2`（最多 3 个帧位）。
- 对象（主表/DAT）sound_event 字段：selected/created/damage/death/command/move/gather/deposit/construction/openClose 等，各为三字段 SoundEvent{eventId u32, flags u8, soundNum i32}。
- 短录像（9487 帧）统计：44 个事件号、419,313 条原始槽位、52,649 条去重；按来源分 25 个仅 soundList、11 个仅 mainSoundEvent、6 个两者、2 个对象字段；flags 全为 1。
- **已证边界**：这些字段与动画帧位只能说明“状态上可触发”；**谁在什么帧真正调用了触发入口**（调用点是间接的，前轮已全 text 段扫描无 BL 调用）未证，仍是状态差分推断。不得当作“动画帧到点即播”的规则写进实现。

### 3.5 节流/并发/实例上限（数据面）

- **事件级**：8244/8244 条 `instanceLimit=0`、`cooldownTime=0.0`（全表无事件级限制或冷却）。
- **节点级**：u16MaxNumInstance 分布在 Sound/RanSeq/Switch（§1.3）；ActorMixer 无该字段；bKillNewest、bUseVirtualBehavior、bIgnoreParentMaxNumInst 等位在 AdvSettings 中（样本多为默认）。Wwise 的实例上限语义由运行时执行（超限按 bKillNewest 杀新/杀旧、或进虚拟队列）；**游戏本体是否在调 PostEvent 前再限流未证**，但 Wwise 数据面已给出每个节点的实例上限。
- **虚拟队列** eVirtualQueueBehavior、低于阈值行为 eBelowThresholdBehavior、HDR 相关（bOverrideHdrEnvelope/bNormalizeLoudness/bEnableEnvelope 全 0）记录在属性文件里。
- `cache_time`（DAT 全 300000）与 `play_delay`（全 0）是 DAT 侧字段，未见其被本体调用的证据（前轮未定位，仍保持未证）。

### 3.6 变体/文明的 8 位位掩码说法复核

旧 p1-sfx 里没有找到“8 位位掩码”作为变体选择规则的文字（在 SPEC/CONTINUATION/THIRD/VARIANT-ARBITRATION 中检索“8 位/位掩码/bitmask”无命中）。相关但不同的三条：① 游戏入口 flags 的逐位含义（bit0 'F'、bit2 白名单、bit3 调用方；bit1 无置位者）；② 变体项 +0x70 是一个 u8 字节，**不是过滤位**（VARIANT-ARBITRATION 的最终结论：+0x70==0 只在命中后决定返回 2 兜底，不参与累加过滤；前轮曾误当过滤位，已在仲裁中更正）；③ Wwise 节点的 byBitVector 是各类布尔位。结论：本次没有发现可支撑“8 位掩码用于文明过滤”的代码证据；文明过滤是“按 w2 取组表”的二级索引，不是掩码。

---

## 4. 3D 定位与衰减（数据面）

### 4.1 启用了 3D 的音效对象

全 bank 中 `uBitsPositioning != 0` 的对象共 230 个：CAkMusicSegment 91、CAkActorMixer 80、CAkBus 31、CAkSound 15、CAkRanSeqCntr 9、CAkMusicSwitchCntr 3、CAkAuxBus 1。
- 其中 **SFX 侧**：CAkSound 15（Base__0ddf6936 12 个 + Base__61a7d0be 2 个 + Pompeii__28a8799c 1 个，含跨 bank 的同 ID 重复 Sound），CAkRanSeqCntr 9（Base__0ddf6936 5 个 + Pompeii__39953bd4 4 个）；CAkActorMixer 80 是分组定位（透传子节点）。
- 这 15 个 Sound 的 bits3d 解码：eSpatializationMode 2=PositionAndOrientation（多数）或 0=PositionOnly；bEnableAttenuation=1；bHoldEmitterPosAndOrient=0；bIsLooping=0；bHasListenerRelativeRouting=1（多数）。RanSeqCntr 9 个同为 PositionAndOrientation、bEnableAttenuation=1。
- 3D 的 Sound/容器只占 18113 Sound 的 0.08%、3274 RanSeq 的 0.27%——**对局音效几乎都是 2D**；3D 集中在环境/音乐段与 80 个 ActorMixer（透传分组）。

### 4.2 衰减表：13 张、8 个 ID、31 处节点引用

- `CAkAttenuation`：Base 7 + Pompeii 5 + 初始化 1 = 13 张；不同 ID 8 个：159455825、174285205、340447432、456373050、673356553、722337885、930387827、934608579。Pompeii 的 5 张与 Base 同 ID 同值重复。
- **全局 ENVS 引用 340447432**（`EnvSettingsChunk.attenuationID`，只出现在初始化 bank `Base__50c63a23.xml`）：该表 NumCurves=8，bIsHeightSpreadEnabled=1，bIsConeEnabled=0，curveToUse 数组前 8 个为 -1、位置 8..23 为曲线索引；实际曲线是 9 组“…→ dB：0 dB 到 −1 dB（0→100）”+“无缩放：0 到 100”的 2 点线性 `Linear` 曲线（dB 从 0→−1 dB、数值从 0→100 的距离轴）。这是 Wwise 的**环境默认音量衰减**（没有显式 Att ID 时的全局默认），不是某个具体音效的衰减。
- **SFX 节点实际引用的衰减**（pID 75，7 个 ID——8 个衰减 ID 中除 340447432 之外的全部）：456373050 17 处（sounds 5、rans 8、actors 4）、174285205 21（sounds1、actors20）、722337885 4、930387827 3、159455825 3、934608579 2、673356553 1（rans）；合计 51 处。340447432 **没有**被任何 SFX 节点引用。
- 被引用的 7 张 SFX 衰减表中，6 张是 3 曲线（dB、线性、无缩放各一）或 1 曲线（934608579）结构：第 1 条 dB 曲线典型点位 `(0,0) Constant → (30,0) Log1/Linear → (~99.5,−0.61) Exp1 → (200,−1) Linear`，即“30 距离内满音量、之后按对数/指数插值到 200 距离处 −1 dB/线性”；无缩放曲线把距离映射到 0..75 的 0..200 区间。**这是 Wwise 的衰减表定义（dB 缩放、插值枚举枚举 Linear/Log1/Exp1/Exp3/Constant），不是线性距离音量**。
- 每张表的完整点位、曲线类型、缩放、curveToUse 见 `sub/mix/results/attenuations.json`。

### 4.3 位置由谁传入

- 3D 节点上的位置在 Wwise 运行时由 Emitter（被播放对象）的坐标与朝向决定（eSpatializationMode 2 = PositionAndOrientation；bHoldEmitterPosAndOrient=0 表示跟随）。数据面能确认的是：只有 `uBitsPositioning!=0` 的 Sound/RanSeq/ActorMixer 会采用 emitter 位置。
- 游戏侧：sound entry 带 4 个 float 参数，前轮 `0x1034ce5a4` 已看到 0x102b0ee90 把浮点写入 3D 参数（kind=3）；**这些 float 是位置/朝向/距离中的哪几个未逐一证明**。`0x1034ce5a4` 的 w1=玩家匹配，x2/x3=对象指针，'F' 类型走 0x1034ce760 分支。
- 位置随单位/攻击点更新：**未证**（没有找到 setter 调用链）；本轮只确认数据面存在 3D 定位节点与位置参数入口。

---

## 5. 完整性核对表

| 核对项 | 枚举范围 | 数量 | 覆盖方式 |
|---|---|---|---|
| bank | `banks_xml/*.xml` 31 个（含重复） | 31 | 逐文件 iterparse/正则 |
| CAkEvent | 全部 bank | 8244 记录 / 8241 号 | `sfx-event-table.json` 全表 |
| CAkAction | 全部 | 8629 | 全动作表在 graph.actions |
| CAkSound | 全部 | 18113 | 全属性在 graph.sounds + enrich |
| CAkRanSeqCntr | 全部 | 3274 | 全 playlist/模式/循环/防重复 |
| CAkSwitchCntr | 全部 | 385 | 全 SwitchGroup/SwitchList/rParams |
| CAkActorMixer | 全部 | 504 | children/posBits/props |
| CAkLayerCntr | 全部 | 11 | children |
| 外源 Sound | pluginID 0x80001 | 36 个（39 事件可达） | 全属性 |
| 衰减表 | 全部 13 张 | 8 个 ID | `mix/results/attenuations.json` |
| 事件名→事件号 | 173 个已知名 | 173/173 FNV-1 命中 | `results/event-name-hits.json` |
| DAT sound_list | 930 行 | 439 张有项、5210 项 | `dat-sounds.tsv` 复核 |
| 模板事件 | 3 套 6 个常量 | 全在 bank / 全在 EXE 常量区 | §2.4 表 |

**未覆盖/未证（明确边界）**：
1. 触发时机（谁在什么帧调用 0x1034ce5a4）——只知状态字段与动画帧位，调用者链未定位（前轮全文段扫描无直接 BL，疑为回调/虚表）。
2. 位置、朝向、距离 4 个 float 参数的具体语义；位置 setter 调用链。
3. RNG 种子与是否逐回放重置（写 `0x105707000+0xf98` 的代码未找到）。
4. Wwise 运行时内部的 Random/Sequence 抽签消费顺序与权重语义（数据面给了 playlist，未从游戏本体指令证明抽签算法）。
5. 3602987815 这个 Switch 组（342 个容器）的语义；其分支 ID 无法对应已知名字。
6. 两个无法解析的 Play 目标 ID；3 个跨 bank 重复事件的内容差异。
7. 变体文件名→外部源实例的运行时映射；`0xe8fa71eb`（5c267470 模板）是否被本体使用。
8. 节流/并发：DAT `cache_time`/`play_delay` 是否被消费未证；节点 maxInst 由 Wwise 执行。

---

## 6. 与旧规范的差异/新增

- **更正旧 SFX-13（“没有检到限频字段”）**：数据面存在节点级 `u16MaxNumInstance`（879 Sound、574 RanSeq、42 Switch 非 0），且事件级 instanceLimit/cooldown 全 0；Wwise 运行时按这些上限与 KilledNewest/虚拟队列语义处理。旧说法只对“事件级”成立。
- **新增**：事件全表（8244 记录）、全节点图、13 张衰减中 340447432 只作环境默认且不被 SFX 引用、被引用的 7 个 SFX 衰减 ID 与 51 处引用、Templates 在外源 Sound 上的 3D/2D 结构差异、36 个外源 Sound、173 个事件名、`sound_list` 权重和校验 87/439 不等。
- **复核**：文明 Switch（1977672554）的 switchID 与文明名 FNV-1 对应（64 分支中 62 可对上）；playlist 顺序≠children 顺序（1320/3274）；`+0x70` 不是过滤位（旧仲裁结论成立，旧误述已标注）；8 位掩码说法无证据。
- 模板选择器（flags&0xa）与「‘F’ 建筑置 bit0 / 白名单置 bit2」已在上一轮 p1-sfx 证实，本轮未重做反汇编。

## 7. 文件清单

| 文件 | 内容 |
|---|---|
| `evidence/sfx-event-table.json` | 事件全量表（8244 条记录，schema `r52-sfx-event-table/1`），字段：event/name/bank/instanceLimit/cooldownTime/actions/reaches/reachesExternalSource/reachableNodes |
| `evidence/hirc-full-graph.json` | 全 HIRC 对象图（events/actions/sounds/rans/switch/actors/layers，含全部子对象、属性、playlist、SwitchGroup） |
| `evidence/hirc-enrich-raw.json` | 节点附加属性（media/buses/extras：advBits、virtualQueue、belowThreshold、maxInstances、posBits、bits3d、ranged、rtpcProps） |
| `evidence/asm-rng-variant.txt` | 0x102864728 RNG、0x10320cbb0 变体抽取、0x10320cd7c 模板选择器反汇编 |
| `scripts/build_graph.py`、`scripts/enrich_nodes.py` | 生成脚本（可复现） |
| `sub/mix/results/attenuations.json` | 13 张衰减表原始数据（引用） |
| `sub/mix/results/init-full.json` | 初始化 bank（ENVS 340447432、STMG） |
