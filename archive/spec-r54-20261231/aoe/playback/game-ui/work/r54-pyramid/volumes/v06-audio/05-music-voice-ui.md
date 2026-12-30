<!-- r54:nav:start -->
# P07 §6–§7 配乐、语音、骂阵与界面提示音

> r54 金字塔篇文件 · **V06-C05** · 所属卷：[V06　声音：配乐、音效、语音与混音](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L1977–L2011（35 行） |
| 原文字节 | 11,640 |
| 本篇原文 sha256 | `1e85eb3e549c78dd0dbef16996b3a488dd2800d918b1980504786e02e0562c59` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V06-C04](04-selection-rules.md) · 下一篇：[V06-C06](06-mix-dynamic-events.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L1977　6. 阶段五：配乐（音乐状态机、播放列表、转场）
- L1998　7. 阶段六：语音、骂阵与界面提示音

<!-- r54:nav:end -->
<!-- r54:src:start -->
### 6. 阶段五：配乐（音乐状态机、播放列表、转场）

| 编号 | 规则 | 依据 | 等级 |
|---|---|---|---|
| AUD-60 | 全库 32 个 bank 中只有 3 个含音乐对象：`Base__61a7d0be`（base_music）、`Base__4dd01702`（base_civilization_music）、`Pompeii__28a8799c`（pompeii_music）。其余 29 个 bank 不含任何音乐对象。 | `sub/music/REPORT.md` §二；`hirc-inventory.json` | [数据] |
| AUD-61 | 音乐选曲是 **Wwise Switch 组**（不是 State 组）：组名哈希 `3991942870` = FNV1("music")（同时也是 music 总线的哈希，二者同值不同物）。三个 bank 各有一个音乐状态切换容器：`24633563`（61 与 4dd 同号）、`542385779`（Pompeii）；公共字段 eGroupType=Switch、uMode=BestMatch、uTreeDepth=1、bIsContinuePlayback=1。全库 StateChunk 的 State 组为空；Init STMG 只登记 2 个 State 组（ambience 85412153 及一个未反查名）与 4 个 Switch 组（85412153、812013758、1977672554、2568714709）。 | r50/audio-musicstate §1.1；sub/music §三 | [数据] |
| AUD-62 | 九个状态分支键（FNV-1 小写）：credits 2201105581、frontend 4212191649、history 1258712283、lobby 290285391、lose 221232726、map 1048449605、win 979765101、no 1668749452，以及一个**名字未反查出的恒定值 0x85ddac18（2245897240）**，不得写死为 "unknown"。61/4dd 分支表 9 键同键同叶；Pompeii 8 键（无 0x85ddac18）。4dd 只自带 history 叶（744090663），其余 8 叶在 61 内；故「两库同号容器谁生效」应表述为互补而非覆盖，运行期加载取舍未证。 | sub/music §三；r50 §1.1 | [数据] |
| AUD-63 | 状态分派函数两套：`0x103203fd0`（Phoenix/Base）读 7 项表 `0x10464479c`（1..7 = credits, frontend, history, lobby, lose, map, win）或 8 项表 `0x104644780`（含 0x85ddac18 走 state 2/8，由 `[ctx+0x600]` 测试决定用哪张），以事件 `0xedf036d6`（FNV1("music")，参数 1）经 `0x10115c830` 写 SetSwitch；越界回落 FNV1("no")。`0x103208c80`（Pompeii）同型，读表 `0x1046448bc`（7 项），另发事件 `0x476fe31a`（**32 个 bank 中都不存在该事件**）。 | sub/music §三；r50 §1.3 | [引擎]+[未证] |
| AUD-64 | 高层分派 `0x102b03f14(ctx, state, flag)`：写 `[ctx+0xa8]` state、`[ctx+0xac]` flag、`[ctx+0xa0]` bit0，并在 `[ctx+0xb0]`（PhoenixMusicPlaylist）与 `[ctx+0xb8]`（PompeiiMusicPlaylist）之间切换；state==8 有单独分支。state 语义（由调用点字符串判定）：0=停止、1=credits、2=frontend、3=history、4=lobby、5=lose、6=map、7=win。共 50 个调用者：win(7)/lose(5) 仅 2 处，均在**结算/统计屏幕初始化**（`0x10363ce0c`、`0x103992c40`，读 `[screenObj+0x89]`==1→win 否则 lose）；frontend(2) 在主菜单初始化；history(3) 在历史页面；lobby(4) 在多人大厅；credits(1) 在 mod 管理器；**对局内收到 `?victory`/`?defeat`/`?player_eliminated` 叙述消息时置 state 0（停乐），不切胜负曲**。 | r50 §1.2；`results/all-callers-102b03f14.txt` | [引擎] |
| AUD-65 | 播放列表语义（Wwise 公开文档 + bank 数据）：每个状态对应一个 `CAkMusicRanSeqCntr`。61：lose StepRandom 3 项 226.5 s；lobby ContinuousRandom 19 项 1433.0 s（洗牌）；win StepRandom 5 项 337.8 s；map ContinuousSequence 1 项 117.3 s（单段 312391628 长 117251.917 ms，轨 835777618 媒体 118153.854 ms、trim −901.9375 ms、Loop=1）；no 空段 1.0 s；credits 1 项 423.3 s；0x85ddac18 2 项 157.6 s（156.6 s Loop=1 + 1.0 s Loop=10）；frontend 2 项 108.5 s（107.5 s −6 dB Loop=1 + 1.0 s Loop=60 空段）。Pompeii：lose 3 项、lobby 1 项 219 s、win 3 项、map 1 项 75 s、history 1 项 219 s、no 1 s、credits 174 s、frontend 4 项 258.8 s。**对局配乐 map 是单段循环长曲；音乐变化只来自状态切换，不在时间轴上切段。** Loop 计数 0=无限、1=播一次；Continuous 整组播、Step 每次一项；Shuffle 播完全部前不重复；Avoid Repeat 为间隔个数。 | sub/music §四；p1-music MUS-02/03/15 | [数据]+[公开语义] |
| AUD-66 | 转场规则（61/4dd 各 6 条、Pompeii 4 条）：默认（任何→任何）源 2000 ms、偏移 +1000 ms，Immediate；目标 2000 ms、偏移 −1000 ms，入口 RandomUserMarker，eFadeCurve=Linear。61：frontend→map 与 0x85ddac18→map 源 3000 ms/+2000 ms、对齐 NextBar；map→frontend 与 map→0x85ddac18 源 2000 ms/+1000 ms、NextBar、入口 EntryMarker；map→map 0 ms、NextBar、SameTime。Pompeii：frontend→map（同上述）、map→frontend、map→map。 | sub/music §4.3；`evidence/music-flow-static.json` | [数据] |
| AUD-67 | 音乐事件：61 有 8 个（Play/Resume/Stop/Pause→状态容器 4 个；2 个播独立声音 565628648、595136707（Loop=0，媒体 2665131818、2960058543，OverrideBus 2316204200、3356399930）；`3473582580` = Play 944756400 + Pause 总线 2222654536（bIsBus=1）；`2238515198` = Stop 944756400 + Resume 2222654536）。**旧 MUS-05 的「Pause/Resume 指向总线 2222654536 疑似偏移」已被数据复核为真**（bIsBus=1）。Pompeii 7 个同构事件。4dd 74 个事件：73 个各播一个 MusicSegment（无重复），1 个 `3881893119` Play_Civilization_Jingle → SwitchCntr 888132654。所有事件 instanceLimit 0、cooldown 0。 | sub/music §五；results/events-actions.json | [数据] |
| AUD-68 | Stinger（插播）：107 条（4dd 104、Pompeii 3）。61 的 4dd history 播放列表 744090663 挂 98 条；6 个段各 1 条（SyncPlayAt=2，DontRepeatTime=0，lookAhead=1）；Pompeii 662440656 挂 3 条（同步 2/0/0）。TriggerID 都不是 bank 内事件 ID，名字未反查。15 个未被直接引用的事件段是 6 个 stinger 目标段（12 s 各 2 marker）+ 1 个 playlist 叶（52800749）。 | sub/music §五 | [数据]+[未证] |
| AUD-69 | 文明选择音 `Play_Civilization_Jingle`（事件 3881893119）→ CAkSwitchCntr `888132654`：组 Civilization（1977672554），**默认键 3048058352 = FNV1("random")**，63 个子、64 个 switch package（62 与对话 1550427076 同键 + 635371783 + 默认键）；OverrideBus 2142855746，DirectParent 961832598，pID0 Volume −12.0，MaxNumInstance 1；63 叶各 1 个 Sound，时长 3.82–16.26 s。52 个键匹配文明/领袖名（Aztecs…Wei/Wu、Cumans、Tatars、Danes、Saxons、Teutons、Armenians、Georgians、Jurchens、Khitans、Shu、Wei、Wu 等），10 个未匹配（1821485999、2259257401、3104110365、3241112222、3410617440、3489633496、4050180800、4236224591、577206773、739217563），不做猜测。 | sub/music §五；`civ-jingle-switch-map.json` | [数据]+[未证] |
| AUD-70 | 对局结束音乐（原旧 MUS-U-01）的确定边界：全二进制设置 win/lose 音乐状态的唯一位置是结算/统计屏幕的初始化；回放引擎的结束回调不直接切歌。**回放结束时原版是否自动进入结果屏幕、从而切到胜负曲 —— 未证**。排除的做法：「回放推进到最后一帧就按胜负切歌」没有依据；对局内叙述消息只停乐。 | r50 §0、§1.4 | [引擎]+[未证] |
| AUD-71 | 7 个 `CAkDialogueEvent` 中 1550427076 的 63 个开关键与 `Play_Civilization_Jingle` 同集合，但叶源全不同；无任何 Play 动作指向 7 个对话事件（AUD-37）。 | sub/voice evidence/dialogue-events.json | [数据]+[未证] |
| AUD-72 | 音乐总线上的 SetBusVolume 类动作：base_sfx 有 5 条 `CAkActionSetAkProp`（actionType 3074，bIsBus=1，pID 59，eValueMeaning Independent，Linear），目标 music 总线 3991942870：事件 `30729851`("campaign"，2000 ms，base −96)、`702482391`("game"，2000 ms，base 0)、`672175007`(1000 ms，0)、`1359982855`(1000 ms，0)、`2772308904`(1000 ms，−12 dB)。**pID 59 在 wwiser 的 AkPropID 表中不是 BusVolume 键，精确语义未证**；只能表述为「对音乐总线设置与时间相关的参数（1000/2000 ms，base 0/−12/−96 dB）」。 | sub/music §六 | [数据]+[未证] |
| AUD-73 | 音乐 3D 与衰减：base_music 的 2 个独立声音 565628648、595136707 的定位位为 3（启用 3D）；其余音乐对象是否使用、由谁给位置未证。 | p1-music MUS-09；sub/mix §2.5 | [数据]+[未证] |

---

### 7. 阶段六：语音、骂阵与界面提示音

| 编号 | 规则 | 依据 | 等级 |
|---|---|---|---|
| AUD-80 | 单位语音的 DAT 映射：单位行的 `wwise_selection`、`wwise_train`、`wwise_dying` 等字段指向事件号。本轮 32 个 bank 全查：**选中 106 个事件 / 1,885 个声音叶；训练 71 / 296；死亡 3 / 14；去重 122 个事件全部在根层 `Base_SFX`，媒体也在根层内解析**。英文语言层 18 个 bank 与这 122 个事件号零交集。旧规范「选中/训练各缺 1 个事件（0xbcd28b9f、0x38f68419）只在 Pompeii.pck」—— 实测这两个就在 `Pompeii_SFX`（bank 39953bd4），各 4 个声音叶、1.0009 s。 | `sub/voice/evidence/unit-voice-map.json`；VO-19 | [数据] |
| AUD-81 | 单位语音的事件可带文明 Switch（AUD-50：Base_SFX 40 个文明组容器中 7 个是 DAT 选中/训练事件）→ 同一事件按文明路由到不同声音叶。 | voice evidence switch-group-reach.json | [数据] |
| AUD-82 | 骂阵：`sounds.json` 键 `random_laugh` → `Play_Taunt_11_Random`（0x488fdce7，6 叶，1.85–5.02 s）；英文层 `Base_Taunts`（bank 6558328e）有 105 个 `Play_Taunt_NN` 数字名事件（01..105 连续，0.55–4.99 s，合计 200.6 s）；另 `en_Pompeii__8df89450` 同名系列 105 个。事件名由格式化串 `Play_%sTaunt_%02d` 拼出（`0x103219e0c`），`%s` 前缀未还原。Base_SFX 另有 4 个非编号别名：PLAY_TAUNT_ALLY、PLAY_TAUNT_ENEMY、PLAY_TAUNT_NEUTRAL（各 1 叶 2–3 s）与 PLAY_TAUNT_11_RANDOM（6 叶）。 | voice evidence；VOI-12 | [数据]+[引擎] |
| AUD-83 | 语言层组织：根层 14 bank（语言无关：SFX、Taunts/Scenario/Campaign VO 以外的全部）含单位语音与界面音；英文层 18 bank 只含 Campaign_VO、Scenario_VO、Taunts 三类（Base_Taunts 105、Base_Scenario_VO 2,464、Base_Campaign_VO 315，及 DLC 同名系列）。英文层 Scenario_VO 355 个事件经 InputType 开关（AUD-51）。旧说法「单位语音在语言层」对英文层不成立；中文层本机不存在（旧 zh 10 包 22 bank 的事件数逐包相同，属同一组事件的语音替换）。**中文语音可用性未做任何取证。** | `sub/voice/REPORT.md` 三节；zh-events-summary.json | [数据]+[未证] |
| AUD-84 | 提示音触发侧（旧规范照录、本轮复核）：`sounds.json` 映射的提示音全部在 Base_SFX；对局事件分发函数按事件编号 1..169 分派，含 43 处声音调用（15 种键）；科技与升时代共用触发点，按条件在 `?tech_researched`/`?age_up` 间选键（`0x102ca6a94`）；胜负提示音按条件在 `?victory`/`?defeat` 间选键（`0x1032c0ee0`）；骂阵由格式化串拼名。7 处动态键中 3 处已还原、4 处未还原（AUD-25）。 | p1-voice VOI-09/10/11/12 | [引擎] |
| AUD-85 | 界面/通知类事件有 3 个落在音乐 bank：`civ_jingle`、`crusades`、`mercenaries`（都在 base_civilization_music 4dd01702）。其中 `civ_jingle` 即 `Play_Civilization_Jingle`（AUD-69）。 | p1-sfx SFX-20；sub/voice §二 VO-10 | [数据] |
| AUD-86 | 同一事件号在 `Base_SFX` 与 `Base_Music` 重复的 3 个（1916399979、2238515198、4259331272）中，后两个是音乐事件（总线暂停/恢复、播独立音乐声音）。 | sub/music §五；voice evidence | [数据] |

---

<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V06-C04](04-selection-rules.md) · 下一篇：[V06-C06](06-mix-dynamic-events.md)
<!-- r54:nav:end -->
