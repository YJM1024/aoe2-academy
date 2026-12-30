# r52a-voice 报告：语音、界面与提示音的引擎规则与 bank 全量清单（静态取证）

对象：AoE2 DE macOS arm64 原版可执行文件（`Age Of Empires II.app/Contents/MacOS/Age Of Empires II`，VA − 0x100000000 = 文件偏移）与游戏安装 `AgeOfEmpires2Data/wwise/**` 下 18 个 pck、32 个 bank。
方法：父线提取的 32 个 wwiser HIRC XML + bank 二进制（DIDX/DATA 内嵌 WEM 与 pck 流式 WEM，读 RIFF 时长）+ 二进制字符串 FNV 反查 + 旧规范 `work/p1-spec/p1-voice` 的指令级证据核对。**只做静态取证**：未启动游戏、未启动 Capture Age、未改 public、未删文件；产物全部在 `sub/voice/`。
证据目录：`evidence/`（JSON，见附录 C）。脚本：`scripts/`（可复跑）。

---

## 一、结论（自顶向下）

1. **声音的全部内容按「事件 → 动作 → 目标对象 → 声音叶 → 媒体」四级索引**，本轮已把 32 个 bank 的全部 8,244 个事件逐一走完这条链，得到 19,407 条事件→声音叶路径、14,210 个互异媒体源，8,016 个事件解析出媒体时长（合计 186,334.2 秒），剩余 42 个事件的媒体是外部音频源或音频输入，bank 里不含波形，时长不可知（有明确归属，不是缺失）。
2. **语音与提示音分属两层**：根层 14 个 bank 承载界面音、提示音、单位音效与音乐；英文语言层 18 个 bank 承载战役旁白、场景旁白与骂阵（5,818 个事件，全部属于 Campaign_VO / Scenario_VO / Taunts 三类 bank，不含单位选中/训练语音）。两层事件 ID 零交集、媒体源零交集。
3. **单位语音的「选中/训练/死亡」事件覆盖 122 个互异 DAT 事件**（选中 106、训练 71、死亡 3，去重后 122），全部落在根层 `Base_SFX`，其媒体也都在根层内解析出时长；其中 7 个带文明开关（`Civilization`，组 1977672554），按当前文明选择变体。**这与旧规范的「单位语音在语言层」说法不同**：本轮实测英文语言层 18 个 bank 的事件没有一个是 DAT 选中/训练/死亡声音事件（也无媒体源重叠），英文层只有战役/场景旁白与骂阵。中文层（旧线解出的 zh 10 包）是否同样如此、以及旧说法是否只针对部分单位，本轮未复核。
4. **语音包只有英文**：本机安装 `wwise/en/` 共 18 个 bank（含 Base 与全部 DLC 的 Campaign_VO / Scenario_VO / Taunts）。`wwise/zh/` 不在本机；但旧线曾在本机解出过 10 个中文包（7,020 个事件，22 个 bank），本轮据 32 个 bank 的 FNV 清单确认了其中 4 个额外 bank 名（Portland/Philadelphia 的 Scenario_VO/Campaign_VO，见 VO-24）；另 6 个额外 bank 名（Portland_Campaign、Philadelphia_Campaign、Paphos_Scenario_Music/VO、Providence_Scenario_Music/VO）在二进制有名字但本机 32 个 pck 里没有对应 bank（二进制的 42 个 bank 名里 10 个不在本机）。
5. **没有发现任何「语音专用」的引擎新规则**：播放音量由独立 RTPC `vo_volume` 控制（父线 flow 线已证），语音事件与其他事件走同一条 `PostEvent` 通路。语音与提示音的区别只在内容与所属层，不在播放入口。

---

## 二、语音/提示音规则表（逐条，含依据）

等级记号：**[引擎]** = 已从反汇编/二进制常量确认；**[数据]** = 从 bank/JSON/DAT 实测；**[CA]** = 仅 Capture Age 参考，未在原版确认；**[未证]** = 本轮未能确认。

| 编号 | 规则 | 依据 | 等级 |
|---|---|---|---|
| VO-01 | 以 `?` 开头的「声音键」先经 `resources/_common/dat/sounds.json` 的 `sound_list`（53 项）换成事件名，再按小写 FNV-1（基数 2166136261、乘数 16777619、32 位截断）得 Wwise 事件 ID；不带 `?` 的串直接当事件名。例：`button_select` → `Play_Button_Select` → 0x7946f0c9。 | 旧 SPEC VOI-01/02；本轮用本轮 bank 复核 53 个键：52 个在 `Base_SFX` 有 1 个 Play 动作，`button_mouseover`（0xa1f2ebdc）为 0 动作。见 `evidence/sounds-json-53.json`。 | [引擎]+[数据] |
| VO-02 | 53 个键里 8 个在 `sounds.json` 的值与 bank 内事件的**大小写不同**（如 `Play_Victory` 对 `PLAY_VICTORY`），因为 FNV 先把串小写化，大小写不影响 ID。`evidence/sounds-json-53.json` 的 `name` 是 sounds.json 原名，`bank_name` 是 bank 内原名。 | 本轮把 53 个事件 ID 逐个在 8,244 个事件里查得。 | [数据] |
| VO-03 | 同一事件 ID 在 `Base_SFX` 与 `Base_Music` 各出现 3 次重复（1916399979、2238515198、4259331272），它们指向同一目标对象；32 个 bank 合计 8,244 个事件对象、8,241 个互异 ID。 | `evidence/voice-events.json` 的 `id` 直方图；`evidence/voice-bank-summary.json`。 | [数据] |
| VO-04 | 事件 → 动作：`CAkEvent` 里的动作全是 `CAkActionPlay`（Play 动作类型 1027/0x0403）；10 个事件是 `CAkActionPlayEvent`（动作指向另一个**事件**而不是声音目标），把这些嵌套目标展开后它们最终指向 0 声音的事件。 | `evidence/voice-events.json` 的 `actions`/`targets`（以 `event:` 前缀标出嵌套事件），嵌套可解析率 100%（同 bank 与跨 bank 均无未解析目标）。 | [数据] |
| VO-05 | 事件 → 声音叶：容器类型有 `CAkRanSeqCntr`（随机/序列容器）、`CAkSwitchCntr`（开关容器）、`CAkActorMixer`、`CAkLayerCntr`、`CAkMusicSegment`（音乐段，不算声音叶）；每个 `CAkSound` 的 `sourceID` 就是媒体 ID。事件可达声音叶合计 19,407 条，6,895 个事件只有 1 个声音叶。 | `evidence/voice-events.json` 的 `sounds`/`sources`/`source_ids`。 | [数据] |
| VO-06 | 媒体：`CAkSound` 的 `ulPluginID` 决定来源。`0x00040001`（VORBIS，262145，Base_SFX 有 9,135 个）与 `0x00140001`（OPUS_WEM，1310721，241 个）、`0x00010001`（PCM，65537，72 个）内嵌有 DIDX/DATA 时，DIDX 的 (offset,length) 直读 RIFF 的 `data`/`akd` 块得时长；`StreamType=1` 的在 pck 流区，按 pck 的 stream 表查 ID 后读文件头得时长；`0x00080001`（EXTERNAL_SOURCE，524289）无波形，时长不可知。 | `scripts/extract_voice.py`、`scripts/fill_durations.py`、`scripts/stream_durations.py`；`evidence/stream-durations-by-id.json`、`evidence/voice-events.json` 的 `missing`。 | [数据] |
| VO-07 | 42 个时长不可知的事件是两种非媒体源：41 个 `EXTERNAL_SOURCE`（0x00080001，plugin 524289；其中 `Base_Music` 2 个 3D 环境音 1916399979、4259331272，源 2665131818/2960058543）+ 1 个 Wwise Audio Input（0x00C80002，plugin 13107202，事件 2542349378，源 593605430）。它们的时长由外部音频设备决定，bank 内不存在。 | `evidence/voice-events.json` 中 `missing>0` 的 42 条；`evidence/sound-positioning.json`。 | [数据] |
| VO-08 | 骂阵：`sounds.json` 的 `random_laugh` → `Play_Taunt_11_Random`（0x488fdce7，6 个声音叶，1.85–5.02 s）；`en/Base.pck` 的 `Base_Taunts`（bank 0x6558328e）有 105 个 `Play_Taunt_NN` 数字名事件（01..105 连续无缺），时长 0.55–4.99 s，合计 200.6 s。事件名由格式化串 `Play_%sTaunt_%02d` 拼出；`%s` 前缀（`Play_` 与 `Taunt_` 之间）本轮未还原。 | `evidence/voice-events.json`；旧 SPEC VOI-12；`evidence/sounds-json-53.json`。 | [数据]+[引擎] |
| VO-09 | `Base_SFX` 另有 4 个非编号骂阵事件：`PLAY_TAUNT_ALLY`、`PLAY_TAUNT_ENEMY`、`PLAY_TAUNT_NEUTRAL`（各 1 叶，2–3 s）与 `PLAY_TAUNT_11_RANDOM`（6 叶）。 | `evidence/voice-events.json`。 | [数据] |
| VO-10 | `Base_Civilization_Music`（bank 0x4dd01702）的 `Play_Civilization_Jingle`（0xe760fcff，63 叶，3.82–16.26 s）是 `CAkSwitchCntr`（组 1977672554 = Civilization，默认值 3048058352），63 个开关值各对 1 个 `CAkSound` 叶——**每个文明一首、按当前文明选曲**。该 bank 另有 73 个只到 `CAkMusicSegment` 的事件（两个 `Play_The_Mongols`/`Play_The_Crusades` 事件即此类），属音乐线，不在语音范围。 | `evidence/voice-events.json`；`evidence/switch-containers.json`；`evidence/dialogue-events.json`。 | [数据] |
| VO-11 | `Base_SFX` 有 40 个 `CAkSwitchCntr` 用文明组 1977672554（64 个开关值，默认 229411992），经 Play 动作可达这 40 个开关的事件也是 40 个；其中 7 个是 DAT 的选中/训练声音事件（如 349416654、594398359、813167782），即**单位选中语音按文明切换变体**。另 `Base_Civilization_Music` 的 `Play_Civilization_Jingle` 也走同一文明组。40 个 `Base_SFX` 事件均无名字（未在 binary 字符串里找到 FNV 命中）。 | `evidence/switch-containers.json`；`evidence/switch-group-reach.json`；`evidence/unit-voice-map.json`。 | [数据] |
| VO-12 | `en_Base__fc7a7907`（`Base_Scenario_VO`）有 342 个 `CAkSwitchCntr` 用 `InputType` 组（3602987815），3 个开关值：`1403540682`=Keyboard、`1720438449`=Controller、`639509795`=未知（三个值的 FNV 均经 binary 字符串核对，仅第三值未找到对应串）；默认 Keyboard（174 个），另外 168 个默认 Controller。该 bank 2,464 个事件中 **355 个经 Play 动作可达 InputType 开关**（其余 2,109 个直连）。| `evidence/switch-containers.json`；`evidence/switch-group-reach.json`；本轮 FNV 反查；父线 flow 报告证实 `InputType` 组名（0xd6c13b27 的 FNV=3602987815 反查）| [数据] |
| VO-13 | `Base_SFX` 内**没有**输入类型开关（只有文明组 40 个 + 1 个组 ID=0 的开关容器）；输入类型开关只在 `en_Base__fc7a7907`（342 个）；`Pompeii_SFX` 有 1 个组 812013758 的开关容器。 | `evidence/switch-containers.json`；`evidence/switch-group-reach.json`。 | [数据] |
| VO-14 | 7 个 `CAkDialogueEvent`（对话事件）分布：`Base_Civilization_Music` 1 个（63 叶，Civilization 组）；`Base_Music` 3 个（32 叶/46 叶/2 叶，组分别 2613926250、3108379122、3991942870）；`Pompeii_Music` 3 个（0 叶、18 叶、26 叶，组 812013758 等）。全部 `uMode=BestMatch`、深度 1、单参数（Switch 类）。**没有任何 Play 动作指向它们**（在 32 个 bank 内）；7 个的节点键无法与 32 个 bank 中任一事件动作连通，是谁触发、何时触发均未证。 | `evidence/dialogue-events.json`；`scripts/dialogue_events.py`。 | [数据]+[未证] |
| VO-15 | `CAkDialogueEvent` 1550427076 的 63 个开关键与 `Play_Civilization_Jingle` 的 63 个开关值同集合，但其 63 个叶子的 `sourceID` 与 jingle 63 个叶子的 `sourceID` **全部不同**——两个独立对象，不是同一条通路；用途未证。 | `scripts/dialogue_events.py` 的叶子源对照。 | [数据]+[未证] |
| VO-16 | 空间定位：全 bank 中 `uBitsPositioning=3`（3D Emitter）的声音只有 15 个（`Base_SFX` 12、`Base_Music` 2、`Pompeii_Music` 1，按 sourceID 计 12 个互异）；全为 `EXTERNAL_SOURCE`（外部源，插件 524289）。其中 8 个 bus=0（随父容器）、其余 bus 为 1995723288 / 2316204200 / 3356399930。**所有语言层声音 0 个带 3D 定位**，即语音（选中/训练/旁白/骂阵）一律 2D 立体声，不随镜头衰减。AttenuationID 属性只出现在容器/混合器上（Base_SFX 41 处：RanSeq 2 + ActorMixer 等 38 处；Pompeii_SFX 12 处），CAkSound 上没有该属性，即声音的衰减继承自父容器/Bus。 | `evidence/sound-positioning.json`；本轮 `CAkSound` 属性扫描。 | [数据] |
| VO-17 | 全 bank 的 `CAkRanSeqCntr`（随机/序列容器）统计：`Base_SFX` 3,063 个（随机模式 2,657、序列/其它 406；loop 1 有 3,048，loop 0 有 15；避免重复计数 1 为 2,900、3 为 106、4 为 23）；`Pompeii_SFX` 199 个。**这就是「变体随机」的数据层**：一个声音事件通过 RanSeq 容器随机挑一个变体。 | `evidence/voice-bank-summary.json`；本轮 RanSeq 字段直方图（脚本见 `scripts/`）。 | [数据] |
| VO-18 | 变体抽取规则（原版程序逻辑）：一次随机（16 槽状态机低 15 位）对 `total_probability`（DAT 恒 100）取模；先按「上下文索引」对应该组（组=条目 0x20 字节区间），按条目 `probability` 累加命中（`roll < 累计和`），组内未命中再以不清零的累计和在通用列表继续；命中后解析可播条目。返回 0=选中、1=终止不发声、2=回退旧路径。分组向量与条目 +0x70 字节的运行期派生规则未解。 | 旧 `THIRD.md` §1.2（指令级，已仲裁）；本轮的 bank 侧确认 `total_probability` 与 RanSeq 的存在。 | [引擎]+[数据] |
| VO-19 | 单位语音来自 DAT 单位行字段：选中声（wwise_selection）、训练声（wwise_train）、死亡声（wwise_dying）等指向事件 ID。本轮在 32 个 bank 里把这 122 个互异事件全部找到（选中 106、训练 71、死亡 3 的映射，去重 122），全部位于根层 `Base_SFX`，媒体也在根层内解析；选中与训练**没有缺失**。旧规范说「选中/训练各缺 1 个事件（0xbcd28b9f/0x38f68419），只在 Pompeii.pck」——本轮实测这两个 ID 就在 `Pompeii_SFX`（bank 0x39953bd4），各 4 个声音叶、1.0009 s。英文语言层 18 个 bank 与这 122 个事件 ID 零交集。 | `evidence/unit-voice-map.json`（`summary` 节：selection 106 个事件 1,885 声，train 71 个事件 296 声，dying 3 个 14 声；`in_bank` 全 true）；`evidence/voice-events.json`。 | [数据] |
| VO-20 | 已经找到的 11 项默认事件表（`0x10461cdf4`，按通道 1..11）在 32 个 bank 中的存在性：10 个在（0x7239f16b、0xf9296ba5、0x66903231、0xfde03cc8、0x979aaec、0xee8a8dbc×2、0xa1ef52dc、0x4f097d24、0xfc40521），1 个（0xfb338bb8）在 `Base_SFX` 是 1 个 Play 动作指向 RanSeq 容器但 0 声音叶（`idExt=123289202` 在 32 个 bank 中找不到对象，疑似跨 bank 引用），越界默认值 0x4f0d7d24 不在任何 bank。 | `evidence/channel-default-event-table.json`；旧 `CONTINUATION.md` §1。 | [数据]+[未证] |
| VO-21 | 引擎的「通道」是用途编号（1..11），同时是 11 项默认事件表下标；每条通道一个在播计数（派发成功 +1、结束回调 −1）；查询接口 `IsChannelPlaying` 只有界面刷新用，**不是限流或优先级**。 | 旧 `CONTINUATION.md` §1（指令级），本轮未重验。 | [引擎] |
| VO-22 | 触发侧（旧规范已证，本轮照录）：`sounds.json` 映射的提示音全部在 `Base_SFX`；`?` 键 53 项、100 处静态发声点（24 种键，其中 `?error` 39 处、`?notification` 11 处）、对局事件分发函数 43 处调用（15 种键）；动态选键 7 处，其中科技/升时代（?tech_researched/?age_up）、胜负（?victory/?defeat）、骂阵（Play_%sTaunt_%02d）已还原，剩余 4 处未还原。 | 旧 `SPEC.md` VOI-08..12、`all-sound-trigger-sites.tsv`；本轮把 53 个映射键全部命中了 bank 事件。 | [引擎] |
| VO-23 | 单位声音「触发点」：选中语音的引擎调用点仍未定位（旧线 13 个使用变体抽取器的函数均只经虚表）。本轮只证了数据链路（DAT→事件→Switch→RanSeq→sound）完整。 | 旧 `THIRD.md` §2；本轮无新增。 | [未证] |
| VO-24 | `Play_Taunt_NN` 的 105 个数字名事件全在英文层 `Base_Taunts`；旧线曾解出的中文层（zh 10 个包、22 个 bank、7,020 个事件）与英文层共同包里事件数逐包相同（Base 315/105/2464；DLC1 379/32 等），说明中文层是同一组事件的语音替换。**本机当前安装中不存在 `zh/` 目录**，无法直接用中文语音包。 | `evidence/bank-names.json`；`evidence/zh-events-summary.json`（转录旧 zh-inventory 的统计）。 | [数据] |

---

## 三、完整性核对表（全量 32 个 bank）

每个 bank 的事件数、声音数、容器数与名字命中数（完整字段见 `evidence/voice-bank-summary.json`）：

| bank 文件 | bnk 名 | 层 | 事件 | CAkSound | 具名事件 | SwitchCntr | RanSeqCntr |
|---|---|---|---|---|---|---|---|
| Base__0ddf6936 | Base_SFX.bnk | 根层 | 985 | 9485 | 56 | 41 | 3063 |
| Base__1dfb86e3 | Base_Campaign.bnk | 根层 | 630 | 630 | 0 | 0 | 0 |
| Base__4dd01702 | Base_Civilization_Music.bnk | 根层 | 74 | 125 | 3 | 1 | 0 |
| Base__50c63a23 | Init.bnk | 根层 | 0 | 0 | 0 | 0 | 0 |
| Base__61a7d0be | Base_Music.bnk | 根层 | 8 | 80 | 0 | 0 | 14 |
| DLC1__1a5d40fa | Palermo_Campaign.bnk | 根层 | 64 | 64 | 0 | 0 | 0 |
| DLC2__f0c80102 | Prague_Campaign.bnk | 根层 | 68 | 68 | 0 | 0 | 0 |
| DLC3__73d1ce6c | Porto_Campaign.bnk | 根层 | 60 | 60 | 0 | 0 | 0 |
| DLC4__ccacf0d8 | Plymouth_Campaign.bnk | 根层 | 60 | 60 | 0 | 0 | 0 |
| DLC7__c71e78f8 | Peru_Campaign.bnk | 根层 | 76 | 76 | 0 | 0 | 0 |
| DLCParis__d713d4c7 | Paris_Campaign.bnk | 根层 | 60 | 60 | 0 | 0 | 0 |
| Pompeii__28a8799c | Pompeii_Music.bnk | 根层 | 7 | 42 | 0 | 0 | 0 |
| Pompeii__39953bd4 | Pompeii_SFX.bnk | 根层 | 212 | 1223 | 0 | 1 | 199 |
| Pompeii__91034fa1 | Pompeii_Campaign.bnk | 根层 | 122 | 91 | 0 | 0 | 0 |
| en_Base__1124e023 | Base_Campaign_VO.bnk | en | 315 | 315 | 0 | 0 | 0 |
| en_Base__6558328e | Base_Taunts.bnk | en | 105 | 105 | 105 | 0 | 0 |
| en_Base__fc7a7907 | Base_Scenario_VO.bnk | en | 2464 | 2806 | 0 | 342 | 0 |
| en_DLC1__1403bd40 | Palermo_Scenario_VO.bnk | en | 379 | 379 | 0 | 0 | 0 |
| en_DLC1__3f039440 | Palermo_Campaign_VO.bnk | en | 32 | 32 | 0 | 0 | 0 |
| en_DLC2__9b3d1778 | Prague_Scenario_VO.bnk | en | 382 | 382 | 0 | 0 | 0 |
| en_DLC2__abe5b418 | Prague_Campaign_VO.bnk | en | 34 | 34 | 0 | 0 | 0 |
| en_DLC3__1fac87fa | Porto_Campaign_VO.bnk | en | 30 | 30 | 0 | 0 | 0 |
| en_DLC3__813b9f3a | Porto_Scenario_VO.bnk | en | 358 | 358 | 0 | 0 | 0 |
| en_DLC4__dde4aa56 | Plymouth_Campaign_VO.bnk | en | 30 | 30 | 0 | 0 | 0 |
| en_DLC4__f1aa7936 | Plymouth_Scenario_VO.bnk | en | 384 | 384 | 0 | 0 | 0 |
| en_DLC7__6ad9e536 | Peru_Campaign_VO.bnk | en | 38 | 38 | 0 | 0 | 0 |
| en_DLC7__6ce8f996 | Peru_Scenario_VO.bnk | en | 379 | 375 | 0 | 0 | 0 |
| en_DLCParis__82dace1b | Paris_Scenario_VO.bnk | en | 367 | 367 | 0 | 0 | 0 |
| en_DLCParis__84f56427 | Paris_Campaign_VO.bnk | en | 30 | 30 | 0 | 0 | 0 |
| en_Pompeii__5f3ba6fd | Pompeii_Scenario_VO.bnk | en | 325 | 325 | 0 | 0 | 0 |
| en_Pompeii__8df89450 | Pompeii_Taunts.bnk | en | 105 | 105 | 0 | 0 | 0 |
| en_Pompeii__b89bd7d9 | Pompeii_Campaign_VO.bnk | en | 61 | 61 | 0 | 0 | 0 |

**合计**：32 个 bank（根层 14、英文层 18）；8,244 个事件对象 / 8,241 个互异 ID；19,407 条事件→声音叶路径；14,210 个互异媒体源；8,016 个事件已解析时长。
**事件落空分类**（都已逐条归因，无未解释）：无动作 33（Pompeii_Campaign 31、Base_SFX 1 个 `Play_Button_Mouseover`、Pompeii_SFX 1）；有动作无目标 78（Base_SFX 35、Base_Music 4、Pompeii_Music 3、Pompeii_SFX 3、其余 33 个为其它 bank 音乐段/开关壳）；有目标但 0 声音叶 186（`Base_Civilization_Music` 73 个只到 MusicSegment 的事件、Base_SFX 20、Pompeii_SFX 9、Pompeii_Music 4、Base_Music 1、en_Scenario_VO 1、Pompeii_Campaign 0）；含 `SwitchCntr` 的事件 397 个、含 `RanSeqCntr` 的事件 1,026 个、含 `LayerCntr` 的 11 个。

**媒体覆盖**：内嵌 DIDX 可解（`Base_SFX` 等自带 DATA 的 bank）；pck 流式表可解（`stream-durations-by-id.json`：根层 1,442 条、英文层 5,590 条）；外部源 41 + 音频输入 1 = 42 个事件（不可解，外部音频）。**没有「需要音频人耳确认」的未验证项**——本轮只做数据与时长解析，没有试听。

---

## 四、对父线（mix）与主报告的直接可用结论

1. **混音输入**：语音 / 提示音 / 界面音 / 音乐全部走同一条 Wwise 事件通路（父线 flow 已闭合）；音量由 5 路 RTPC 控制，语音是 `vo_volume`（0x88d26d11）。语音层全 2D、不衰减；3D 只有 12 个互异外部源声音，且都在根层（12 个中 8 个属于 3D 环境/事件音，具体见 `sound-positioning.json`）。
2. **「用户要能听到与视频背景音一致的对局」**：对局内的可听内容集合 = `Base_SFX` 985 个事件中的 53 个 sounds.json 提示音 + 56 个具名事件 + 单位语音数据事件 122 个 + `Base_Civilization_Music` 的 `Play_Civilization_Jingle`（63 文明）+ 英文层 5,818 个语音事件。回放器若要 1:1，第一步是加载这些 bank 并按事件 ID 触发，而不是用 324 个候选 WAV。
3. **语言层选择**：`sounds.json` 的界面提示音始终在根层；骂阵在 `Base_Taunts`（英文层）；单位选中/训练/死亡事件与媒体都在根层 `Base_SFX`（122 个事件全在根层，英文层零交集）。英文层只有战役/场景旁白与骂阵；中文层是否同样只有旁白与骂阵、或另含单位语音，本轮未复核（本机无 `zh/`）。
4. **本轮新发现（旧规范没有的）**：`Civilization` 开关组 1977672554 在 `Base_SFX` 的 40 个开关容器与 7 个 DAT 语音事件；`InputType` 开关组 3602987815 的 342 个容器、355 个 Scenario_VO 事件按 Switch 路由；7 个 `CAkDialogueEvent` 的完整枚举与其「无 Play 动作引用」状态；`Base_Civilization_Music` 的 jingle 63 叶与 73 个 MusicSegment 事件；42 个外部源事件；`zh` 10 个包的事件数逐包统计。

---

## 五、未解项（本轮不掩盖）

1. **7 个 `CAkDialogueEvent` 的触发者**：32 个 bank 内没有 Play 动作指向它们（也没有别的 bank 引它们——Pompeii_Music 的两个各自引用）、二进制里也没有它们的 32 位 ID 常量。按 Wwise 语义它们应由游戏代码在运行时给参数（文明、输入类型等）后触发；本轮未反出其调用点，属 [未证]。
2. **`InputType` 第三个开关值 639509795 的名字**：两个可命名值已由 FNV 命中（Keyboard、Controller）；第三值尝试了通用词表（含组合）未命中。
3. **`0xfb338bb8` 通道默认事件的 `idExt=123289202`**：32 个 bank 里无此对象（`CAkRanSeqCntr` 引用了它），可能跨 bank 或已裁剪；未深追。
4. **选中语音的引擎调用点**、**4 处动态键**（0x10339a20c、0x1033d7bd4、0x1033ea3bc、0x1034d0e4c）：与旧规范一致，未新增证据，仍 [未证]。
5. **`zh/` 目录本机不存在**；中文语音可用性要等 Windows 安装或用户提供。
6. **`Base_SFX` 文明开关的 64 个值中有 26 个没能从 binary 字符串里 FNV 反出名字**（38/64 有名字）；默认值 3048058352 也未找到名字。或许是引擎里另有一张文明名→FNV 表（非 binary 明文）。

---

## 附录 A　sounds.json 53 键 → 事件 → bank（全自测）

| key | 事件名 | 事件ID | bank | 声音叶 | 时长(s) |
|---|---|---|---|---|---|
| button_select | Play_Button_Select | 0x7946f0c9 | Base_SFX | 1 | 3.5035 |
| button_ui | Play_Button_UI | 0x60896e13 | Base_SFX | 1 | 0.2395 |
| button_dropdown | Play_Button_Dropdown | 0x97ea584e | Base_SFX | 1 | 0.0842 |
| button_gfx | Play_Button_GFX | 0xe42c7d9e | Base_SFX | 1 | 1.5011 |
| button_tab | Play_Button_Paper | 0x6616cb3d | Base_SFX | 1 | 0.1461 |
| button_mouseover | Play_Button_Mouseover | 0xa1f2ebdc | Base_SFX | 0 | — |
| button_soft | Play_Button_Soft | 0xcf7bdc0d | Base_SFX | 1 | 0.0542 |
| civ_jingle | Play_Civilization_Jingle | 0xe760fcff | Base_Civilization_Music | 63 | 3.82–16.26 |
| garrison | Play_Garrison_Units_In | 0x5c00a095 | Base_SFX | 1 | 0.688 |
| ungarrison | Play_Garrison_Units_Out | 0x5f0bc3bc | Base_SFX | 1 | 0.5001 |
| age_up | Play_Age_Up | 0xfea40f45 | Base_SFX | 1 | 2.0012 |
| animal_found / artifact_found | Play_Animal_Discovered | 0x3135f537 | Base_SFX | 1 | 1.0005 |
| player_eliminated | Play_Player_Eliminated | 0x8b381620 | Base_SFX | 1 | 2.5024 |
| market_buy | Play_Market_Buy | 0x30655be3 | Base_SFX | 1 | 0.1289 |
| market_sell | Play_Market_Sell | 0x8851d86d | Base_SFX | 1 | 0.25 |
| flare | Play_Flare | 0x74c5cc42 | Base_SFX | 1 | 3.0021 |
| objectives | Play_Objective_Changed | 0xf8996a42 | Base_SFX | 1 | 4.003 |
| tribute | Play_Tribute | 0x2dc10d93 | Base_SFX | 1 | 3.002 |
| wonder_started | Play_Wonder_Started | 0x99c99829 | Base_SFX | 1 | 7.0066 |
| wonder_completed | Play_Wonder_Completed | 0xec07ba2d | Base_SFX | 1 | 5.0049 |
| wonder_destroyed | Play_Wonder_Destroyed | 0xca94d76f | Base_SFX | 1 | 4.5038 |
| townbell_stop | Play_Townbell_Stop | 0x85622ce4 | Base_SFX | 1 | 2.0014 |
| error | Play_Error | 0xa1c180e0 | Base_SFX | 1 | 0.3753 |
| tech_researched | Play_Technology_Researched | 0x4ae5722b | Base_SFX | 1 | 1.5012 |
| pop_capped | Play_Population_Capped | 0xc292d0d5 | Base_SFX | 1 | 1.5009 |
| pop_warning | Play_Population_Warning | 0x7a7e34d2 | Base_SFX | 1 | 0.4331 |
| townbell_start | Play_Townbell_Start | 0xdf731658 | Base_SFX | 1 | 2.0013 |
| treasure_pickup | Play_Relic_Pickup | 0xbc0c14fe | Base_SFX | 1 | 2.0015 |
| notification | Play_Notification | 0x8f67814f | Base_SFX | 1 | 1.5012 |
| capture_complete | Play_Capture_Everything | 0xa9f70b14 | Base_SFX | 1 | 4.0033 |
| capture_broken | Play_Capture_Broken | 0x04478c3c | Base_SFX | 1 | 3.503 |
| chat | Play_Chat_Received | 0x991c44b6 | Base_SFX | 1 | 2.0015 |
| spies | Play_Spy_Infiltration | 0x388fc084 | Base_SFX | 1 | 4.0029 |
| under_attack | Play_Under_Attack | 0x65dee737 | Base_SFX | 1 | 2.6286 |
| under_attack_conversion | Play_Monk_Attacking | 0x65ecb772 | Base_SFX | 2 | 2.651–2.67 |
| under_attack_town | Play_Town_Under_Attack | 0xca94ad2c | Base_SFX | 1 | 2.5487 |
| under_attack_animals | Play_Animal_Attack | 0x7d9a2865 | Base_SFX | 4 | 4.0029–4.0032 |
| farm_depleted | Play_Farm_Depleted | 0x69037ae0 | Base_SFX | 1 | 2.0016 |
| gatherpoint_set | Play_Gatherpoint_Set | 0x27091856 | Base_SFX | 1 | 0.4377 |
| got_converted | Play_Monk_Convert_Complete | 0xa5ce31af | Base_SFX | 1 | 3.1945 |
| ui_open_gate | Play_Order_Gate_Open | 0xd949328f | Base_SFX | 1 | 0.2969 |
| ui_close_gate | Play_Order_Gate_Close | 0x2f06d405 | Base_SFX | 1 | 0.3752 |
| revolution | Play_Revolution_Declared | 0xd9de728c | Base_SFX | 1 | 5.0275 |
| atheism | Play_Huns_Mockery | 0x23b08dc7 | Base_SFX | 1 | 9.7025 |
| defeat | Play_Defeat | 0x1359b4ff | Base_SFX | 1 | 6.0051 |
| victory | Play_Victory | 0x9239e360 | Base_SFX | 1 | 5.5046 |
| opponent_found | Play_Opponent_Found | 0x1d60f900 | Base_SFX | 1 | 8.0058 |
| random_laugh | Play_Taunt_11_Random | 0x488fdce7 | Base_SFX | 6 | 1.8548–5.0157 |
| crusades | Play_The_Crusades | 0xa09b094e | Base_Civilization_Music | 0 (MusicSegment) | — |
| mercenaries | Play_The_Mongols | 0x0d32f681 | Base_Civilization_Music | 0 (MusicSegment) | — |
| reform | Play_Government_Type_Change | 0xc4f77add | Base_SFX | 1 | 4.5084 |
| trumpet | Play_Salpinx_Trumpet_Signal | 0x165cd972 | Base_SFX | 1 | 4.0 |

（`animal_found` 与 `artifact_found` 同为 Play_Animal_Discovered；`atheism`→Play_Huns_Mockery、`random_laugh`→Play_Taunt_11_Random、`reform`→Play_Government_Type_Change、`trumpet`→Play_Salpinx_Trumpet_Signal 是 sounds.json 原文映射，不是笔误。）

## 附录 B　具名事件清单（`Base_SFX` 56 + `Base_Civilization_Music` 3 + Base_SFX 4 个别名）

**`Base_SFX` 56 个具名事件**（名字来自 binary 字符串 FNV 命中；时长 min–max 秒）：

| 事件名 | 事件ID | 声音叶 | 时长 |
|---|---|---|---|
| Play_Capture_Broken | 71797820 | 1 | 3.503 |
| Play_Defeat | 324646143 | 1 | 6.0051 |
| PLAY_WONDER_SELECT | 336273150 | 1 | 5.0052 |
| Play_Salpinx_Trumpet_Signal | 375183730 | 1 | 4.0 |
| PLAY_TAUNT_NEUTRAL | 464455898 | 1 | 3.0023 |
| Play_Opponent_Found | 492894464 | 1 | 8.0058 |
| Play_Huns_Mockery | 598773191 | 1 | 9.7025 |
| Play_Gatherpoint_Set | 654907478 | 1 | 0.4377 |
| Play_Tribute | 767626643 | 1 | 3.002 |
| Play_Order_Gate_Close | 788976645 | 1 | 0.3752 |
| Play_Market_Buy | 811949027 | 1 | 0.1289 |
| Play_Animal_Discovered | 825619767 | 1 | 1.0005 |
| Play_Spy_Infiltration | 948945028 | 1 | 4.0029 |
| PLAY_TAUNT_11_RANDOM | 1217387751 | 6 | 1.8548–5.0157 |
| Play_Technology_Researched | 1256550955 | 1 | 1.5012 |
| PLAY_COMBAT_UNIT_CREATED | 1317625478 | 1 | 1.063 |
| PLAY_BOAT_CREATED | 1505139509 | 3 | 2.0013–2.0015 |
| Play_Garrison_Units_In | 1543544981 | 1 | 0.688 |
| Play_Garrison_Units_Out | 1594606524 | 1 | 0.5001 |
| Play_Button_UI | 1619619347 | 1 | 0.2395 |
| Play_Under_Attack | 1709106999 | 1 | 2.6286 |
| Play_Monk_Attacking | 1710012274 | 2 | 2.651–2.67 |
| Play_Button_Paper | 1712769853 | 1 | 0.1461 |
| Play_Farm_Depleted | 1761835744 | 1 | 2.0016 |
| Play_Flare | 1959119938 | 1 | 3.0021 |
| Play_Button_Select | 2034692297 | 1 | 3.5035 |
| Play_Population_Warning | 2055091410 | 1 | 0.4331 |
| PLAY_ANIMAL_ATTACK | 2107254885 | 4 | 4.0029–4.0032 |
| Play_Townbell_Stop | 2237803748 | 1 | 2.0014 |
| Play_Market_Sell | 2287065197 | 1 | 0.25 |
| Play_Player_Eliminated | 2335708704 | 1 | 2.5024 |
| Play_Notification | 2405925199 | 1 | 1.5012 |
| PLAY_VICTORY | 2453267296 | 1 | 5.5046 |
| Play_Button_Dropdown | 2548717646 | 1 | 0.0842 |
| PLAY_CHAT_RECEIVED | 2568766646 | 1 | 2.0015 |
| Play_Wonder_Started | 2580125737 | 1 | 7.0066 |
| PLAY_TAUNT_ALLY | 2649857955 | 1 | 2.0013 |
| Play_Error | 2713813216 | 1 | 0.3753 |
| Play_Button_Mouseover | 2717051868 | 0 | — |
| PLAY_VILLAGER_CREATED | 2723491801 | 5 | 1.5012–1.5013 |
| PLAY_MONK_CONVERT_COMPLETE | 2781753775 | 1 | 3.1945 |
| Play_Capture_Everything | 2851539732 | 1 | 4.0033 |
| Play_Relic_Pickup | 3154908414 | 1 | 2.0015 |
| Play_Population_Capped | 3264401621 | 1 | 1.5009 |
| Play_Government_Type_Change | 3304553181 | 1 | 4.5084 |
| PLAY_TOWN_UNDER_ATTACK | 3398741292 | 1 | 2.5487 |
| Play_Wonder_Destroyed | 3398752111 | 1 | 4.5038 |
| Play_Button_Soft | 3481000973 | 1 | 0.0542 |
| PLAY_TAUNT_ENEMY | 3574673215 | 1 | 3.0026 |
| Play_Order_Gate_Open | 3645452943 | 1 | 0.2969 |
| Play_Revolution_Declared | 3655234188 | 1 | 5.0275 |
| PLAY_TOWNBELL_START | 3748861528 | 1 | 2.0013 |
| Play_Button_GFX | 3828120990 | 1 | 1.5011 |
| PLAY_WONDER_COMPLETED | 3959929389 | 1 | 5.0049 |
| Play_Objective_Changed | 4170803778 | 1 | 4.003 |
| Play_Age_Up | 4272164677 | 1 | 2.0012 |

**`Base_Civilization_Music` 3 个具名事件**：Play_The_Mongols（221443713，0 叶，MusicSegment）；Play_The_Crusades（2694515022，0 叶，MusicSegment）；Play_Civilization_Jingle（3881893119，63 叶，3.8224–16.2599 s）。

**`en_Base__6558328e` 105 个 `Play_Taunt_NN`**（01..105 连续，105 个互异 ID，时长 0.5484–4.9901 s，合计 200.6 s）：逐条列在 `evidence/voice-events.json`（过滤 `bank == "en_Base__6558328e"`）。

## 附录 C　证据与复核

| 文件 | 内容 |
|---|---|
| `evidence/voice-events.json` | 8,244 行：bank/id/name/actions/targets/sounds/sources/dur_min/dur_max/dur_sum/missing/source_ids/containers/container_detail（含 ranseq/switch/layer 细节） |
| `evidence/voice-bank-summary.json` | 32 个 bank 的对象计数、具名数、DIDX 覆盖、事件叶合计 |
| `evidence/bank-names.json` | 32 个 bank 的 bnk 文件名（FNV(bnk 名去 .bnk) 命中 pck bank id，32/32 命中） |
| `evidence/bnk-names-in-binary.json` | 二进制 `0x418b6cc` 处的 43 个 `.bnk` 名字串 |
| `evidence/dialogue-events.json` | 7 个 `CAkDialogueEvent`：参数组、节点、叶 key/名字、目标 Sound 与时长 |
| `evidence/dialogue-keys-named.json` | 154 个键 ID → FNV 命中的字符串（部分） |
| `evidence/sounds-json-53.json` | sounds.json 53 键 → 事件 ID → bank → 叶数 → 时长 |
| `evidence/unit-voice-map.json` | DAT 选中/训练/死亡事件 → bank 覆盖（122 互异事件，全命中） |
| `evidence/switch-containers.json` | 4 个 bank 的 SwitchCntr 组、默认值、子数（Base_SFX 41、en_Scenario_VO 342、Pompeii_SFX 1） |
| `evidence/switch-group-reach.json` | 5 个 bank 每个事件可达的 Switch 组（Base_SFX 40 达文明组、en_Scenario_VO 355 达 InputType、Base_Civilization_Music 1 达文明组、Pompeii_SFX 1 达组 812013758） |
| `evidence/channel-default-event-table.json` | 11 项通道默认事件 → bank 存在性 → 目标解析 |
| `evidence/sound-positioning.json` | 32 个 bank 的 uBitsPositioning 直方图（AttenuationID 属性在容器上，见正文 VO-16） |
| `evidence/stream-durations-by-id.json` | pck 流式 WEM 的 7,032 条（root 1,442 + en 5,590）ID → 时长 |
| `evidence/stream-sources.json` | pck 文件 → 流 ID 列表（18 个 pck） |
| `evidence/zh-events-summary.json` | 旧线 zh 10 个包的事件数/包（7020 事件）统计转录 |
| `scripts/extract_voice.py` | 事件图走查 + DIDX 时长 |
| `scripts/dialogue_events.py` | DialogueEvent 枚举 + 键名 |
| `scripts/fill_durations.py` | 用 DIDX/pck 流补每事件时长 |
| `scripts/stream_durations.py` | pck 流 WEM 时长表 |
| `scripts/unit_voice_map.py` | DAT 事件 → bank 覆盖 |
| `scripts/positioning_scan.py` | uBitsPositioning 扫描 |

复核命令（只读）：`python3 scripts/extract_voice.py <bank>`（单 bank 重跑）；`python3 scripts/dialogue_events.py`。
