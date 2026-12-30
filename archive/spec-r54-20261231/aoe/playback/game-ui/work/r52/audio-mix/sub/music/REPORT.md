# r52a-music 报告：配乐系统的全量静态提取（3 个音乐 bank）

对象：AoE2 DE macOS arm64 原版安装包内 Wwise 声音库（`banks_xml/*.xml`，wwiser 2025 解析）。
范围：所有含音乐对象的 bank（`Base__61a7d0be`、`Base__4dd01702`、`Pompeii__28a8799c`）以及音乐用到的总线、曲线、动作与引擎分派代码。
只做静态取证：未启动游戏 / Capture Age，未改 public，未删任何文件，未提交 git。
所有地址为 VA（__TEXT 段 `0x100014000` 起，文件偏移 `0x14000`）。结论分级：**已证实（数据）**= bank 字段直读；**已证实（引擎）**= 可执行文件指令/常量直读；**未证**= 只有间接线索。

## 一、结论摘要

1. 全 32 个 bank 中只有 3 个含音乐对象：`Base__61a7d0be`（base_music，80 对象、111 媒体）、`Base__4dd01702`（base_civilization_music，286 对象、212 媒体）、`Pompeii__28a8799c`（pompeii_music，52 对象、58 媒体）。其余 29 个 bank（含 41 个普通开关容器与 342 个语音开关容器）不含任何音乐对象。
2. 三个 bank 各有一个名为 `music` 的音乐状态切换容器（61 与 4dd 同号 `24633563`，Pompeii 为 `542385779`），按状态分支到各自的音乐容器。61 有 9 个分支、6 条转场规则；Pompeii 有 8 个分支、4 条转场规则（无 `0x85ddac18` 分支）；4dd 的分支表与 61 同键同叶，但其自身子对象只有 `744090663`（history 配乐）。
3. 配乐单位是**播放列表**而非单段：map 为单段循环长曲；win/lose 步进随机；lobby 连续随机+洗牌；frontend 与未知状态为「长曲段 + 静音占位段」；history/no/credits 单段。每段时长、循环计数、轨道与媒体引用已在 `evidence/music-flow-static.json` 全量保存。
4. 事件-动作链完整：61 有 8 个事件（4 个对状态容器 Play/Resume/Stop/Pause，2 个播独立声音，2 个同时 Play 一个 RanSeq 与暂停/恢复总线）；Pompeii 有 7 个同构事件；4dd 有 74 个事件（73 个播 73 个不同音乐段、1 个 `Play_Civilization_Jingle` 触发文明开关容器 `888132654`）。
5. 音乐总线链 `1053990387 → 2222654536 → 3991942870(music) → 3803692087(Master)`；音量设置函数五通道、选项编号 4/5/9/53、0–100 滑杆到 0–100 Wwise 参数的换算已复核，与旧规范一致。
6. 本轮的**新增/更正**见 §八，剩余未闭合项见 §九。旧规范 `work/p1-spec/p1-music/SPEC-FINAL.md` 的 MUS-01–20 均无与本轮数据矛盾之处，只有若干项要补充限定（见 §八）。

## 二、对象清单

| bank | 对象 | 数量 | 说明 |
|---|---|---|---|
| Base__61a7d0be | CAkMusicSwitchCntr | 1 | `24633563`，组 `3991942870`(music) |
| | CAkMusicRanSeqCntr | 8 | 8 个状态的播放列表 |
| | CAkMusicSegment | 35 | 33 个有轨可播（合计 2726.9 s）+ 2 个无轨空段（1.0 s 占位） |
| | CAkMusicTrack | 33 | 有轨段各 1 轨 |
| | CAkDialogueEvent | 3 | 31/45/1 键，目标均为 CAkSound（语音/音效，不属音乐） |
| Base__4dd01702 | CAkSwitchCntr | 1 | `888132654` 文明选择容器（普通开关） |
| | CAkMusicSwitchCntr | 1 | `24633563`（与 61 同号） |
| | CAkMusicRanSeqCntr | 1 | `744090663`（history，2 项） |
| | CAkMusicSegment / Track | 89 / 89 | 73 个事件直接播 73 个不同段；余 16 段见 §五 |
| | CAkStinger | 104 | 挂在 `744090663`(98) 与 6 个段(各1)；另有 Pompeii 3 条 |
| | CAkDialogueEvent | 1 | `1550427076` 62 键→CAkSound |
| Pompeii__28a8799c | CAkMusicSwitchCntr | 1 | `542385779`，组 `1198514970` |
| | CAkMusicRanSeqCntr | 8 | 8 个状态播放列表 |
| | CAkMusicSegment / Track | 19 / 18 | 14 个有轨（1124.6 s）；props：8 空、2×−2 dB、2×−3 dB、1×−1 dB、1×[−3,6→95] |
| | CAkStinger | 3 | history 播放列表 `662440656` 的 stinger |
| | CAkDialogueEvent | 3 | 0/17/25 键→CAkSound |

61 与 Pompeii 各有一个段属性 `[0=−6 dB]` 等（61：1 段 −6 dB；Pompeii 见上表），其余为单轨。

## 三、状态切换容器

- 三个容器的公共形态（已证实·数据）：`eGroupType=Switch`，`uMode=BestMatch`，`uTreeDepth=1`，`bIsContinuePlayback=1`；61 的节点 `OverrideBusId=1053990387`。
- **状态名与键**（FNV-1 小写，r50/results/fnv-key-match.json 逐键复核）：

| 状态 | FNV-1 键 | 61/4dd 叶 | Pompeii 叶 |
|---|---|---|---|
| lose | 221232726 | 223468709 | 907428094 |
| lobby | 290285391 | 270503669 | 1013968053 |
| win | 979765101 | 217963589 | 310598407 |
| map | 1048449605 | 440528055 | 739968337 |
| history | 1258712283 | 744090663（属 4dd） | 662440656 |
| no | 1668749452 | 154533101 | 179970406 |
| credits | 2201105581 | 238067564 | 537267776 |
| 0x85ddac18（名未反查） | 2245897240 | 48047984 | — |
| frontend | 4212191649 | 36051963 | 1049563787 |

- **4dd 的限定**：分支表与 61 完全一致（9 键），但 4dd 自身子对象列表只有 `744090663`；其余 8 个叶对象都在 61 bank 内。因此「两库同号容器谁生效」的问题应表述为：61 自带全部 9 个叶槽位（含 history→4dd 对象），4dd 只自带 history 叶；未见两侧互相覆盖的证据。
- **4dd 的分支目标**全部能在 3 个音乐 bank 中找到对象（history 叶在 4dd，其余 8 叶在 61）；Pompeii 的 8 叶均在自身。
- **状态分派函数**（已证实·引擎）：`0x103203fd0`（Phoenix，Base）与 `0x103208c80`（Pompeii）各读一张 7 项常量表 `0x10464479c` / `0x1046448bc` = `[credits, frontend, history, lobby, lose, map, win]`（索引 1..7），以 event `0xedf036d6`（名 `music`，w2=1）写 `SetSwitch`。Base 另有一张 8 项表 `0x104644780` = `[credits, 0x85ddac18, history, lobby, lose, 0x85ddac18, win, credits]`（索引 1..8），其上位测试（`[ctx+0x600]`）通过与否决定用哪张表；即 8 项表会用 `0x85ddac18` 走 state 2/8。Pompeii 的 `0x103208c80` 另发 event `0x476fe31a`，该 event 不在任何 bank（数据中不存在）。
- **调用时机**仍无直接调用者（见 §九 U-01）：`0x102b03f14` 写 state 到 `[ctx+0xa8]`、flag→`[ctx+0xac]`，`[ctx+0xa0]` bit0，`ctx+0xb0`=PhoenixMusicPlaylist、`ctx+0xb8`=PompeiiMusicPlaylist；state==8 有单独分支。`0x102b0492c` 字符串命令分派：`'?'` 前缀走 `0x10569c000+0xd38` 表，否则 `0x10115958c→0x102b043c0`。

## 四、播放列表与转场规则

### 4.1 61（base_music）8 个状态容器

| 状态 | 容器 | 规则类型/项数 | 总时长 | 备注 |
|---|---|---|---|---|
| lose | 223468709 | StepRandom 3 项 | 226.5 s | |
| lobby | 270503669 | ContinuousRandom 19 项 | 1433.0 s | 洗牌 |
| win | 217963589 | StepRandom 5 项 | 337.8 s | |
| map | 440528055 | ContinuousSequence 1 项 | 117.3 s | 单段：段 `312391628` 长 117251.917 ms；轨 `835777618` 媒体 118153.854 ms，trim −901.9375 ms，Loop=1 |
| history | → 744090663 | 在 4dd | — | |
| no | 154533101 | ContinuousSequence 1 项 | 1.0 s | 空段，无轨 |
| credits | 238067564 | ContinuousSequence 1 项 | 423.3 s | |
| 0x85ddac18 | 48047984 | ContinuousSequence 2 项 | 157.6 s | 156.6 s Loop=1 + 1.0 s Loop=10（空段） |
| frontend | 36051963 | ContinuousSequence 2 项 | 108.5 s | 107.5 s（−6 dB，Loop=1）+ 1.0 s Loop=60（无轨空段） |

### 4.2 Pompeii 8 个状态容器

| 状态 | 容器 | 规则类型/项数 | 总时长 |
|---|---|---|---|
| lose | 907428094 | StepRandom 3 | 164.2 s |
| lobby | 1013968053 | StepRandom 1 | 219.0 s |
| win | 310598407 | StepRandom 3 | 74.6 s |
| map | 739968337 | ContinuousSequence 1 | 75.0 s |
| history | 662440656 | ContinuousSequence 1 | 219.0 s |
| no | 179970406 | 1.0 s 空段 | 1.0 s |
| credits | 537267776 | 1 项 | 174.0 s |
| frontend | 1049563787 | ContinuousSequence 4 项 | 258.8 s |

### 4.3 转场规则（数据直读；枚举名来自 wwiser valuefmt）

61 与 4dd 各 6 条、Pompeii 4 条，字段逐条照抄 `evidence/music-flow-static.json → banks.*.switch[0].rules`。语义枚举：`eFadeCurve 4 = Linear`；`eSyncType 0=Immediate, 2=NextBar, 7=ExitMarker`；`eEntryType 0=EntryMarker, 1=SameTime, 3=RandomUserMarker`。

| 源→目标 | 源转场 | 对齐 | 目标转场 | 入口 |
|---|---|---|---|---|
| 任何→任何（默认，`srcIDs=-1`） | 2000 ms、源偏移 +1000 ms | Immediate | 2000 ms、目标偏移 −1000 ms | RandomUserMarker |
| 61：frontend→map | 3000 ms、+2000 ms | NextBar | 2000 ms、−1000 ms | RandomUserMarker |
| 61：0x85ddac18→map | 3000 ms、+2000 ms | NextBar | 2000 ms、−1000 ms | RandomUserMarker |
| 61：map→frontend | 2000 ms、+1000 ms | NextBar | 2000 ms、−1000 ms | EntryMarker |
| 61：map→0x85ddac18 | 2000 ms、+1000 ms | NextBar | 2000 ms、−1000 ms | EntryMarker |
| 61：map→map | 0 ms | NextBar | 0 ms | SameTime |
| Pompeii：frontend→map | 3000 ms、+2000 ms | NextBar | 2000 ms、−1000 ms | RandomUserMarker |
| Pompeii：map→frontend | 2000 ms、+1000 ms | NextBar | 2000 ms、−1000 ms | EntryMarker |
| Pompeii：map→map | 0 ms | NextBar | 0 ms | SameTime |

## 五、事件、动作与 Stinger

`results/events-actions.json` 保存了全部 event→action→target。动作类型分布：Play 8298、Stop 184、SetState 11、SetAkProp 9、PlayEvent 109、Pause 9、Resume 9。

- **61 的 8 个事件**：`1228139402` Play→24633563；`1665620667` Resume→24633563；`2505149896` Stop→24633563；`3486127648` Pause→24633563；`1916399979` Play→565628648（独立 CAkSound，Loop=0，媒体 2665131818，OverrideBus 2316204200）；`4259331272` Play→595136707（Loop=0，媒体 2960058543，OverrideBus 3356399930）；`3473582580` = Play 944756400 + Pause 2222654536（bIsBus=1）；`2238515198` = Stop 944756400 + Resume 2222654536（bIsBus=1）。`944756400` 为 CAkRanSeqCntr（6 子，pID0 Volume 1.0）。
- **Pompeii 的 7 个事件**：`1610080846` Play→542385779；`3416227348` Pause；`3538624092` Stop；`3673757439` Resume→542385779；`371476008` Play→856511352；`1838630125` Play→253911923；`2510286108` Play→400268951。
- **4dd 的 74 个事件**全部是 CAkActionPlay：73 个→73 个不同的 CAkMusicSegment（无重复）；1 个 `3881893119` `Play_Civilization_Jingle`→CAkSwitchCntr 888132654。所有事件 instanceLimit 0、cooldown 0.0。具名：`221443713 Play_The_Mongols`→143219018、`2694515022 Play_The_Crusades`→1007889742；6 个 stinger 段事件 `73190374`→75722337、`895864019`→89605324、`2579025038`→67926115、`2947174971`→870934485、`3122368846`→158033638、`4225309976`→948316161。
- **未直接引用的 16 段** = 15 个 stinger 目标段（12 s，各 2 marker、1 轨，属 stinger 目标）+ `52800749`（47.63152 s，是 744090663 的播放列表叶子，不是 stinger）。
- **Stinger**（挂载关系）：`744090663` 98 条；6 个段各 1 条（目标即上面 6 段，`SyncPlayAt=2`，`DontRepeatTime=0`，lookAhead=1）；Pompeii `662440656` 3 条→`856511352`(sync 2)、`400268951`(sync 0)、`253911923`(sync 0)。`TriggerID` 均不是任何 bank 的 event ID，名称未能反查；61/Pompeii 容器节点的 stinger 列表为空。
- **文明选择音 888132654**（CAkSwitchCntr）：组 `1977672554`(civilization)，默认 `3048058352`(=FNV1 random)，63 子、64 个 switch package（62 个与对话 `1550427076` 的键相同 + `635371783` + 默认键），OverrideBus `2142855746`，DirectParentID `961832598`，pID0 Volume −12.0，MaxNumInstance 1；dialogue 的 62 键全部在 packages 内。52 键匹配到文明/领袖名（Aztecs…Wei/Wu、Cumans、Tatars、Danes、Saxons、Teutons、Armenians、Georgians、Jurchens、Khitans、Shu、Wei、Wu 等），10 键未匹配（`evidence/civ-jingle-switch-map.json`：`1821485999, 2259257401, 3104110365, 3241112222, 3410617440, 3489633496, 4050180800, 4236224591, 577206773, 739217563`，对应 sound `626886009, 667248958, 47606740, 854075863, 609045922, 708863854, 1032079428, 888719743, 940803355, 906308093`）。尝试更多候选名反查均失败，不猜测，保留为未匹配。

## 六、总线、曲线与音量

- **音乐链路**（与 r52a-mix 一致）：`1053990387 → 2222654536 → 3991942870(music) → 3803692087(Master)`；`2316204200`、`2940432316` 同为 `2222654536` 的子（后者挂 FX `721991581`、有 `2575552183` 曲线）；`1053990387` 与 `2316204200` 带 `2575552183`、`256615732` 两条曲线。
- **music 总线 `3991942870` 六条 RTPC**：`3453843113`、`1006694123`（music_volume，0→−1 Exp1、100→0 线性）、`1075166330`、`3731624733`、`4008182866`、`1702039148`；主总线 `3803692087`：`3282942556`（MaxNumInstances）与 `2115185289`（global_volume 0→−1、100→0 线性）。eScaling=dB_96_3，Additive，ParamID BusVolume（详见 r52a-mix 报告）。
- **SetBusVolume 类动作**（base_sfx）：对 music 总线 `3991942870` 的 5 条 CAkActionSetAkProp（actionType 3074 = SetBusVolume_M，bIsBus=1，pID 59，eValueMeaning 1 Independent，eFadeCurve 4 Linear）：事件 `30729851`('campaign', pValue 2000, base −96)、`702482391`('game', 2000, base 0)、`672175007`(1000, base 0)、`1359982855`(1000, base 0)、`2772308904`(1000, base −12)。**pID 59 在 wwiser 的 AkPropID 表中非 BusVolume 键**（各表分别叫 InitialDelay / TransitionTime / UserAuxSendVolume3），精确语义**未证**，只能表述为「对音乐总线设置与时间相关的参数（1000/2000 ms，base 0/−12/−96 dB）」。
- **玩家音量**（复核旧规范，无矛盾）：选项编号 4 音乐、5 音效、9 人声、53 旁白；滑杆存 0–100 整数；读回调 ÷100 夹到 [0,1]；写回调 0–1→×100→0–100 并 tail 调用五个设置函数（音乐 `0x102b07dd4` 等）；统一应用函数 `0x102f6739c`。对应 Wwise 全局参数：`global_volume 0x7e132a89`、`music_volume 0x3c00eeeb`、`sfx_volume 0x5d3b9143`、`vo_volume 0x88d26d11`、`narrator_volume 0x45c7f207`。

## 七、与旧规范（`work/p1-spec/p1-music/SPEC-FINAL.md`）的对照

- MUS-01/02/03/04/15：无矛盾，本轮数据细化（4dd 分支、Pompeii 规则、段/s 精确值、props 偏移、空段 Loop 60/10 已入 §四）。
- MUS-05：**已复核**，`3473582580` 的 Pause/Resume 确实指向总线 `2222654536`（bIsBus=1），不是解析偏移；它同时操作 `944756400`。所以这是数据事实，不再是「疑似巧合」；但该事件何时触发仍属 U-01。
- MUS-06（11 项轨道表 `0x10461cdf4`）：本轮未复核，保留旧结论。
- MUS-09（两声音 3D 定位）/MUS-08（衰减表）：本轮未复核。
- MUS-10：文明 jingle 的全量候选、默认 `random`、−12 dB、DirectParent `961832598` 已补。
- MUS-11：对象数按本轮全量提取值为准（61=80、4dd=286、Pompeii=52；旧稿的 197/458 计数口径不同，不采用）。
- MUS-12：本轮未重复外部源核对，保留旧结论（9 个外部源）。
- MUS-17：复核一致；本轮补 1053990387/2316204200 的 RTPC 与 2940432316 的 FX。
- MUS-18–20：复核一致（见 §六）。
- 旧说法「4dd 与 61 冲突」：本轮静态上 4dd 只覆盖 1 个叶（history），且 61 的 history 叶本就指向 4dd 的 744090663；两者是互补而非覆盖。

## 八、未闭合边界（静态止步处）

| 编号 | 事项 | 现状 |
|---|---|---|
| U-01 | 状态切换的调用栈与时刻（map/win/lose/frontend/history/credits 何时切） | 两分派函数、状态表、writes 已读；无直接调用者，属命令/消息分派。`0x476fe31a` 不存在于任何 bank。 |
| U-02 | 重复引用同一段在洗牌（lobby）中的计数 | 未查到说明。 |
| U-03 | 音乐事件中 3D/定位是否生效、衰减表是否被使用 | 未复核。 |
| U-04 | pID 59 的 SetBusVolume 语义（TransitionTime?）、触发时机 | 值已读、语义未证。 |
| U-05 | 环境声与配乐是否叠加 | 总线分支已分清，数据无关联字段。 |
| U-06 | 10 个文明键的名字 + 所有 TriggerID 的 event 名 | 候选名穷举失败，保留原值。 |
| U-07 | 滑杆分派路径、旁白 Sc_ 曲线与音乐曲线是否联动（r52a-mix 线继续） | 旧规范已给函数体。 |
| U-08 | 运行期实际加载的 bank 与同号容器生效者 | 静态显示 61 全量自足、4dd 仅 history 叶。 |

## 九、证据索引（本目录内）

- `evidence/music-flow-static.json`：三个 bank 的结构化全量（对象计数、状态容器含分支与规则、对话键、RanSeq 含 playlist/initial/rules、stinger owner）。
- `evidence/civ-jingle-switch-map.json`：52 个已匹配 + 10 个未匹配的文明开关键→sound。
- `results/music-tree-*.json`：逐对象完整字段（Track/Segment/RanSeq/Switch/DialogueEvent）。
- `results/stingers-raw.json`、`results/stingers-by-owner.json`：全部 107 条 stinger 原始字段与归属。
- `results/events-actions.json`：全 32 bank 的 event→action→target 与动作参数。
- `results/music-object-counts.json`、`results/hirc-inventory.json`：全 bank 对象盘点（证明仅 3 个 bank 含音乐对象）。
- `logs/fn_*.txt`：引擎函数反汇编摘录（state dispatch、event dispatch、msg enqueue、Phoenix/Pompeii setswitch）。
- `logs/states-*.txt`：三个 bank 的状态容器导出。
- `scripts/`：`extract_music_tree.py`、`build_evidence.py`、`summarize_states.py`、`ann2.py` 等可重跑脚本。
