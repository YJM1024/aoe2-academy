# 原版游戏逻辑规范 · 声音分册（R52 全量静态提取汇总稿）

> 日期：2026-12-29（CST）｜范围：整条声音链（初始化 → 事件 → 选择 → 播放 → 混音 → 输出）｜方法：只读静态分析
> 对象：AoE2 DE macOS arm64 原版主程序（`Age Of Empires II.app/Contents/MacOS/Age Of Empires II`，VA − 0x100000000 = 文件偏移）与安装目录 Wwise 数据（`AgeOfEmpires2Data/wwise/` 下 18 个 pck、32 个 bank，bank 版本 172）
> 边界：未启动原版游戏或 Capture Age，未改 `public/`，未删正式文件，未提交 git。全部结论来自程序、着色器之外的资源数据（bank / DAT / sounds.json / 界面定义）与可执行文件指令。

## 0. 本文件的性质与读法

本分册是《原版游戏逻辑规范》的声音卷，回答一个问题：**原版游戏在什么条件下，把哪一个声音、以什么参数、经哪条通路送到输出，最终怎样被选择、混合与衰减。** 它不描述复刻的现状，也不以实现方便为准；实现必须以本册的规则为唯一依据，规则之外的东西不得进入正式版本。

结构自顶向下：§1 给出一条回放从打开到发声的完整流程（各阶段、顺序、输入输出、数据来源）；§2–§9 逐阶段给规则，每条规则有编号、结论、引擎依据（函数偏移 / 数据字段 / 显式条件）与边界；§10 是全量枚举的完整性核对；§11 是与旧规范全部条目的对照；§12 是未闭合项与后续获取路径；§13 是子线报告与证据文件指针。

证据等级记号（全文统一）：

- **[引擎]**：可执行文件指令、常量表、字符串字面量直接读出。
- **[数据]**：安装包内 bank / DAT / sounds.json / 界面定义直接读出。
- **[公开语义]**：Wwise 公开文档给出的格式与枚举语义，不是本机取证；用于解释字段含义，不单独作为「原版为此」的依据。
- **[未证]**：静态未闭合；如实标注，不以猜测补全。

规则编号 `AUD-nn` 按阶段连续排列，与旧编号（MUS / SFX / VOI）的对照见 §11。

---

## 1. 整体流程：一局回放从启动到发声

1. **启动与初始化**（§2）。应用设置序列调用 `0x102f67840`：取 WwiseManager 单例 → `InitSoundSystem`（内存、流式、引擎、空间音频、默认监听器、文件包）→ 加载声音库 → 载入 `sounds.json` → 注册游戏对象 → 发默认事件组 → 重建事件/音乐管理器 → 五路初始音量写入 RTPC。
2. **事件进入系统**（§3）。游戏逻辑通过四种入口之一投递：按事件号 `0x102b04914`、按事件名 `0x102b0784c`（小写 FNV-1）、按语义键 `0x102b0580c`（`sounds.json` 查名，再拼 `Play_<名>`）、外部来源事件 `0x102b07994`。全部汇到 `AkSoundEngine::PostEvent`（`0x103d273a8`）进入 CAkMessage 队列，交给 Wwise 线程异步消费。**游戏侧没有任何自研混音或 DSP。**
3. **事件在库中展开**（§4）。Wwise 里一个事件 = `CAkEvent{instanceLimit, cooldownTime, actions[]}` → 动作（Play / Stop / Pause / Resume / 嵌套 PlayEvent / SetState / SetAkProp）→ 目标节点（Sound、RanSeqCntr 随机序列容器、SwitchCntr 开关容器、ActorMixer 分组、LayerCntr、音乐段）。
4. **游戏本体的变体选择**（§5）。对来自 DAT `sound_list` 的单位/对象音效，游戏先用自有 RNG 抽一个变体条目（先文明组、再通用组），再按 sound entry 的 flags 二选一套「模板事件」把自己的外部源挂到库里的占位声音上，最后投递模板事件。**这是游戏逻辑里唯一一段会自己「选哪个声音」的代码。**
5. **Wwise 运行时执行**（§4、§6）。按 bank 数据完成容器选择（RanSeq 的权重/序列、Switch 的分支）、循环、过渡、实例上限与虚拟化；配乐走独立的状态切换容器与播放列表（§6）。
6. **归属总线并混音**（§8）。每个节点的输出经 `OverrideBusId` 或沿父链落到某条总线，再逐级汇总到 Master → System 设备；沿途叠加静态总线音量、五路 RTPC 曲线、旁白闪避、FX 共享集（均衡、压缩、混响、电平表）。
7. **定位与衰减**（§8.6）。只有少数启用了 3D 的节点按听者位置与衰减表计算；**全库 18,220 个声音里只有 15 个开 3D，且全是外部源占位声音；语言层没有 3D 声音。**
8. **每帧推进**（§2、§8）。对局更新末尾 `0x102f5d814` → `0x102b07cdc`：当 `[obj+0x88]==1` 时用镜头坐标与朝向更新监听器 → `RenderAudio` 提交给音频线程。

---

## 2. 阶段一：初始化、生命周期与全局对象

| 编号 | 规则 | 依据 | 等级 |
|---|---|---|---|
| AUD-01 | 声音子系统 = 内嵌的 Wwise 2025.1.6 运行时 + 一层游戏自有的 WwiseManager 外壳。WwiseManager 是单例（全局指针 `0x10569cd38`，对象 `0x41e0` 字节，构造函数 `0x102b01830`），函数集中在 `0x102aff138–0x102b0efb4`，共 253 个。 | sub/flow `logs/funcs_wwise_range.json`；`0x102b01e5c` Init WwiseManager 日志 "Initializing Wwise Manager" | [引擎] |
| AUD-02 | 启动总入口 `0x102f67840`（App 设置序列 `0x102f505dc` 在 "Setting up sound system" 日志后调用），内部严格按序：`0x102b01f60`（取单例）→ `0x102b01f80 InitSoundSystem` → `0x102b032fc LoadSoundBanks` → `0x102b07038 LoadSoundMappings` → `0x102b03d3c RegisterGameObjects` → `0x102b056c4(0x1ff, 0)` 初始事件组 → `0x102b04154` 重建事件/音乐管理器 → 五路音量（SFX、Music、Voice、Narrator、Master）。顺序固定在指令里，不可换。 | `logs/fn_102f67840.txt` | [引擎] |
| AUD-03 | `InitSoundSystem`（`0x102b01f80`）的阶段与顺序：内存管理器 → 流式管理器 → 流式设备 → 音频基准路径 → 声音引擎初始化 → 空间音频组件 → 注册默认监听器（id=0，`0x1011616cc`）→ 加载文件包 `0x102b02500` → "Sound system initialized"。失败路径保留原文日志。 | `logs/fn_102b01f80_init_sound_system.txt` | [引擎] |
| AUD-04 | 文件包按语言拼接加载（`%d.pck`、`%s%c%s` 等），缺省语言名 "Default"。声音库加载 `0x102b03404` 对列表逐个 `AkSoundEngine::LoadBank`，随后 `SetLanguage`。bank 名单有两张表：名表 `0x1049d3e38`（12 项：Base、DLC1、DLC2、DLC3、Pompeii、DLC4、DLCVV、DLC6、DLC7、DLCProvidence、DLCParis、DLCPortland）与 id 表 `0x10461cb4c`（`[1,4,5,6,7,8,13,14,15,17,16,18]`）；未安装的 DLCVV/DLC6/DLCProvidence/DLCPortland 被跳过（`0x102ef7b38(id)==0`）。本机实际存在 8 个语言无关包 + `en/` 语言层 = 18 pck / 32 bank。 | flow §2.2；`results/pck-banks.json`；README-banks.md | [引擎]+[数据] |
| AUD-05 | 语言选择 `0x102b03640`：日志 "Setting language to Simplified Chinese"（简体中文固定直选，字面量 `0x10418bf5f`）→ 当前 Steam 语言 → English 兜底，逐级回退；经 `CAkFilePackageLowLevelIO<…>::LanguageChangeHandler`（符号 `0x102b09f00`）切换。本机安装没有 `wwise/zh/` 目录，语言层只有 `en/`（18 bank：Base_Taunts、Base_Scenario_VO、Base_Campaign_VO 及 DLC 同名系列）。其余 14 个 bank 为语言无关根层。 | flow §2.2；voice REPORT §三 | [引擎]+[数据] |
| AUD-06 | 声音映射装载 `0x102b07038`：读 `AgeOfEmpires2Data/resources/_common/dat/sounds.json` 的 `sound_list` 数组，逐项取 `key` 与 `name`，先补 `.wem` 扩展名判定，再插入哈希表，结束调 `0x102b0a014`。全表 53 项。 | flow §5；`sub/voice/evidence/sounds-json-53.json` | [引擎]+[数据] |
| AUD-07 | 游戏对象注册 `0x102b03d3c`：先注册 11 个固定对象 id，顺序 `1,2,3,4,5,6,7,8,9,0xb,0xa`（注意 0xb 先于 0xa）；随后用 Switch 组 `0xd6c13b27` 设初值：读选项 `0x94`（`0x1028ebf54`）得 0..2，查常量表 `0x10461cde8 = [0x668bceb1, 0x53a854ca, 0x53a854ca]`，调 `0x10115c830(组, 值, 2)`。**三个常量经 FNV-1 核对分别是 Controller、Keyboard、Keyboard；`0xd6c13b27 = FNV1("InputType")`——这是输入方式开关的初值，不是文明。**（更正 sub/flow 报告「设文明初值」的措辞。） | flow §2.3；FNV-1 反查（本稿复算） | [引擎] |
| AUD-08 | 初始事件组 `0x102b056c4(w1 位掩码, w2)`：按位派发 7 个固定事件号（bit0..bit6 → `0x26,0x11,0x12,0x20,0x22,0x13,0x10`），bit8 调 `0x102c9edb4`（界面/相机相关）；每个都转 `0x102b0580c` 按名发事件。这 7 个号不经 sounds.json，属「一组环境/界面事件」的批量触发。 | flow §3.1；`0x102b056c4` 反汇编 | [引擎] |
| AUD-09 | 事件/音乐管理器 `0x102b04154`：释放旧的事件管理器（`[obj+0xb0]`，0xe0 字节）与音乐管理器（`[obj+0xb8]`，0xd0 字节）；按 `0x102f2296c(obj+0x600)==2` 选两套实现之一：`0x103203f18`（构造字符串 "BRITON-CIV"，vtable `0x1049fc0fc0`，候选数组 `0x104d37360`）或 `0x103208bc8`（"EGYPTIAN-CIV"，vtable `0x1049fd0d0`，数组 `0x104d374c0`）；然后 `0x102b03f14`。`0x102b0b180` 另有 12 个战役 bank 名与 50 多个 `<CIV>-CIV` 文明语音名表。 | flow §2.4、§4；`0x102b0b180` 反汇编 | [引擎] |
| AUD-10 | 每帧触发点：`0x102f5d814`（GamePC 更新）末尾 → `0x102b01f60` → `0x102b07cdc`；后者在 `[obj+0x88]==1` 时调 `0x102b04034` 更新监听器，随后 `0x10115b288`（`AkSoundEngine::RenderAudio`）；引擎未就绪时返回 `0x66`。菜单/大厅路径另有 `0x102d899ac`、`0x103710350`、`0x10373c104` 三处也调 `0x102b07cdc`。 | flow §2.4；`0x102b07cdc` 反汇编 | [引擎] |
| AUD-11 | 拆除逆序：`0x102b02dcc TermSoundSystem`（日志 "Terminating sound system..." → "Unloading file packages..." → "Sound engine terminated" → "Sound system terminated"）；`0x102b039e0` 卸载 bank；`0x102b01efc Term WwiseManager`（dtor → 释放 → 清全局指针）。 | flow §2.5 | [引擎] |
| AUD-12 | 对象级在播计数：`0x102b0784c` 按名 PostEvent 成功后把 `0x10569cff8[obj]++`；结束回调 `0x103d27cc8(1,0,0,0,0)` 注册的 "WWiseWatchPlaylist" 等减回来；`0x102b07cbc`（`[0x10569cff8+id*4]>0`）即 IsGameObjectPlaying。引用计数表 `0x10569cff8` 起 `0x1000` 字节在 Init 时清零。 | flow §2.4、§3.1 | [引擎] |
| AUD-13 | 混音、滤波、衰减、循环、实例上限全部由 Wwise 引擎与 bank 数据决定；游戏侧只写参数（RTPC 值与 Switch 值）和投递事件，不存在自研 DSP。 | flow §一第 3 条；全段函数清单 | [引擎] |
| AUD-14 | 声音系统的范围（完整性）：游戏可执行文件内与声音相关的非 Wwise 外壳还有 `CSoundEffect`（轻量音效壳，非 Wwise）、`CFeralVCPAudioManager`（语音聊天，不进对局音）、平台 sink `AkAVAudioEngineSink`；WwiseManager 区间 253 个函数已在 `sub/flow/logs/funcs_wwise_range.json` 全量列出。 | flow §八 | [引擎] |

---

## 3. 阶段二：事件投递入口与命名

| 编号 | 规则 | 依据 | 等级 |
|---|---|---|---|
| AUD-20 | 事件名 → 事件号用 32 位 FNV-1（小写、先乘后异或）：`h=2166136261; h=h*16777619 mod 2^32; h^=byte`，先把大写字母 +0x20（`0x10115958c`，size=1、prime=0x01000193、basis=0x811c9dc5）。173 个已知事件名 173/173 命中；sounds.json 53 键 53/53 命中。RTPC 名与组名同法：`global_volume 0x7e132a89`、`music_volume 0x3c00eeeb`、`sfx_volume 0x5d3b9143`、`vo_volume 0x88d26d11`、`narrator_volume 0x45c7f207`、`InputType 0xd6c13b27`、`Civilization 0x75e0e36a`。 | `results/event-name-hits.json`；sub/flow §三；本稿复算 | [引擎]+[数据] |
| AUD-21 | 四种投递入口，全部汇到 `0x103d273a8` PostEvent：① 按事件号 `0x102b04914`（先查 mod 文件 `.wem`/`.wav`，日志 "Audio mod file not found: %s"，日志 "Audio event id #0x%x, game object id=%lx track=%c"）；② 按事件名 `0x102b0784c`（日志 "Audio event name '%s', …"，FNV-1 后走 `0x103d27788`，成功后引用计数 +1；`0x102b07aec` 是其 w2=0 简化封装）；③ 按语义键 `0x102b0580c`（0x1340 字节大函数，6 处拼 `"Play_%s"`，再 FNV-1，经 `0x1028a3cd4` → `0x102b04e54` mod 文件判定 → `0x102b04f90` 外部来源表 → 哈希容器查找 → PostEvent）；④ 外部来源事件 `0x102b07994`（日志 "Audio external event id #0x%x…"，`0x102b07af8` 是 w3=0 尾跳）。 | flow §3.1 | [引擎] |
| AUD-22 | 语义键以 `?` 开头时查 `sounds.json` 表、不带 `?` 的串直接当事件名；查到后拼 `Play_<映射名>` 再哈希。查不到时的回退路径旧线未完全追到。 | p1-voice VOI-01/02；flow §三 | [引擎] |
| AUD-23 | `sounds.json` 53 键逐项在 32 个 bank 中核对：52 个在 `Base_SFX` 恰有 1 个 Play 动作；`button_mouseover`（0xa1f2ebdc）是 0 动作的事件壳，不可播。8 个键的 `name` 与 bank 内事件原名字母大小写不同（FNV 先小写化，ID 不受影响）。同一事件号在 `Base_SFX` 与 `Base_Music` 各出现 1 次、共 3 个号重复（1916399979、2238515198、4259331272），目标相同。 | `sub/voice/evidence/sounds-json-53.json`、`voice-events.json` | [数据] |
| AUD-24 | 界面控件：基类给 `ClickSound` / `MouseoverSound` 两个字符串字段，缺省 `?button_select` / `?button_mouseover`；`no sound` 或空值判为不发声。136 个 `widgetui/*.json` 中 39 个含 `ClickSound` 共 284 处，只用 5 种值（`?button_ui` 117、`?button_tab` 73、`?button_gfx` 65、`?button_select` 22、`no sound` 7）；`MouseoverSound` 从未写入。按钮类初始化直接写 `?play_button_soft`/`?play_button_select`（不在 sounds.json，按 AUD-22 去 `?` 当事件名）。 | p1-voice VOI-03/05/06/07；sub/voice §二 | [引擎]+[数据] |
| AUD-25 | 全程序 100 处「按键发声」调用：93 处固定键（24 种）、7 处动态键。对局事件分发函数按事件编号 1..169 分派，内含 43 处声音调用（15 种键）。7 处动态键已还原 3 处（科技/升时代、胜负、骂阵，见 AUD-84），其余 4 处（`0x10339a20c`、`0x1033d7bd4`、`0x1033ea3bc`、`0x1034d0e4c`）未还原。 | p1-voice VOI-08/09；`all-sound-trigger-sites.tsv` | [引擎] |
| AUD-26 | 低层队列：`0x10115c830(eventID, value, size)`（SetSwitch 一类，事件 `0xedf036d6`="music" 即走它）与 `0x10115c300`（SetRTPCValue）共入 `0x101187ffc` 的 CAkMessage 队列；RTPC 消息号 5、监听器消息号 7。`0x10115eb98` 是按 id 的 PostEvent 薄封装。引擎未就绪（`0x105669918!=1`）返回 0x66。 | flow §3.1、§3.2；r50 §1.3 | [引擎] |
| AUD-27 | 按名/按 id 的事件投递都带「玩家匹配」与对象 id，日志记录 track 字符；投递本身不做任何音效选择（选择在 §4、§5）。 | flow §3.1 | [引擎] |

---

## 4. 阶段三：声音库数据面（全量枚举）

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

## 5. 阶段四：游戏本体的选择规则（变体抽取、随机源、标志、白名单）

这一阶段是「游戏逻辑自己决定播哪个声音」的唯一一段代码，逐指令已证。

| 编号 | 规则 | 依据 | 等级 |
|---|---|---|---|
| AUD-40 | 变体抽取核心 `0x10320cbb0`（入口 `0x10320cd7c`）输入「变体表对象 + 上下文（文明）号」，流程：① 调 RNG 得 15 位 `rand15`；② `roll = rand15 % total_probability`（表头 s16，本机 930 张表全为 100，有符号取模）；③ **第一轮**按文明号取文明专属子表（表头 `+0x28` 起 0x20 字节/组的组表，元素 0x78 字节），遍历累加每项 `percent`（+0x18 s16），`roll < 累计` 命中；④ 未命中则**第二轮**遍历通用列表，**不重置累计和**继续累加、`roll < 累计` 命中；⑤ 命中后若项 `+0x70` 字节==0 → 返回 2（走旧表兜底），==1 → 返回 0 并拷贝项（resource/sound id 在 +0x24，名字等 +0x28..+0x40）；⑥ 两轮不中：奇数→1（停止不播），偶数→2（兜底）。**不得把权重和归一化**：累加的是每项原值、除数是表头。 | `0x10320cbb0` 反汇编（p1-sfx SFX-21；sub/sfx §3.2） | [引擎] |
| AUD-41 | 随机源是游戏自制 RNG `0x102864728`，不是 MT19937：入参指向状态对象（全局 `0x105707000+0xf98`）；`[x0+0x18]` 调用计数 +1；`[x0+0x64]` 是 0..15 的环索引，从 16 字状态数组（`x0+0x24` 起）取 4 个字做移位/异或组合写回两处，返回 `and w20, w9, #0x7fff`（15 位 0..32767）。全程序 240 处调用，不专属于声音；同源也用于「按名随机轮换」（`0x102b0e438`）。**种子/初值写入 code 未定位；是否随回放重置未证。** | `0x102864728` 反汇编（p1-sfx SFX-23/24；sub/sfx §3.2） | [引擎]+[未证] |
| AUD-42 | 变体表数据（DAT `sound_list`，经 `dat-sounds.tsv` 复核）：全表 930 行；有变体项的 439 张、共 5,210 项；352 张各项和 == 表头 100、87 张不等（所以只能按 `roll<累计` 走、不能按比例归一）；文明字段 -1（通用）1,144 项、64 种文明取值（1..63）；`play_delay` 全 0、`cache_time` 全 300000、`total_probability` 全 100。`cache_time`/`play_delay` 是否被消费未证。 | `playback/audio/evidence/dat-sounds.tsv`；sub/sfx §3.2 | [数据] |
| AUD-43 | sound entry 的 flags 字（结构 `+0x10`，32 位；状态里是 u8，两者是否逐位等价未证）：bit0（0x1）= 调用对象类型 `'F'`（0x46）；bit2（0x4）= 事件号在白名单 `0x102b0516c`；bit3（0x8）= 调用方传入非 0；**bit1（0x2）在全文段找不到置位点**。调用方 `0x1030be1a8`/`0x10340e648` 等用 `(flags&6)==2` 判定走 UI/2D 通道（`0x102b07af8(…,7,0)`）。 | p1-sfx SFX-29 / THIRD §1；`0x1034ce5a4`、`0x103399f4c` 等 | [引擎]+[未证] |
| AUD-44 | 模板选择 `0x10320cd7c` 读同一 flags 字：`tst w9,#0xa`（bit1 与 bit3）→ 置位选 0xc56602c8 / source 0xd6736941，清零选 0x62d4b3ec / source 0x7eee6ca3；结果写回输出结构（w9=模板事件号、w10/w9=source id、项 id），交 `0x102b07994` 外源投递。由于 bit1 无置位者，实际只有 bit3 这一路能把模板切到 2D 路。 | p1-sfx SFX-22/29；sub/sfx §2.4 | [引擎] |
| AUD-45 | 白名单 `0x102b0516c`：输入事件号返回 0/1 的树状二分判定（常量上/下界表，`0xb0516c–0xb0528c`），被 17 处游戏逻辑调用，模式是「返回非 0 就置 flag 0x4」。短录像的 44 个事件号全部返回 0。 | p1-sfx SFX-26；`/tmp/sfx-probe-classify.asm`（子线留档） | [引擎] |
| AUD-46 | 实体触发入口 `0x1034ce5a4`（函数名按行为命名，**未获调用点证实**）：w1 = 玩家/作者 id（-1 不限，非 -1 时先比对玩家状态，不等返回 0）；从全局表取对象；`0x102b04e50` FNV-1 → `0x10320cf18` 构造 sound entry；读对象类型字节，==`0x46`('F') 走 `0x1034ce760`（置 bit0；白名单非 0 置 bit2；w20 非 0 置 bit3），否则走 `0x102b0ee90` 构造参数、事件 `0x4f097d24`（或 `0x50097eb7`）→ `0x102b04914`。**该函数与 `0x10320cd7c` 都没有直接 BL 调用者、无 8 字节指针**；已知的调用者是观察者/回调式结构（`0x1030be19c`、`0x1030d92b8`、`0x10340e63c`、`0x102940c50/d50/dc0`、`0x10292fb28`、`0x1032d1e88`），同一类 sound entry 的另一组使用者。**触发时机未证，不得写成「动画帧到点即播」。** | p1-sfx SFX-27/30；sub/sfx §3.3 | [引擎]+[未证] |
| AUD-47 | 投递通道：`0x102b07af8` 是 `0x102b07994` 的跳板（w3=0）；`(flags&6)==2` 的调用方走 UI/2D 通道 7。哪些 flags 组合走 3D 定位、哪些走 2D —— 从选择器看是 bit3 决定模板（3D 占位 vs 2D 占位，AUD-36），但入口到选择器之间的 flags 传递链未完全闭合。 | p1-sfx THIRD §1；sub/sfx §2.4 | [引擎]+[未证] |
| AUD-48 | 事件触发来源（数据面）：图形级 `Sprite.mainSoundEvent`（`wwise_sound_id`）与 `Sprite.soundList.frame0/1/2 → event0/1/2`（动画帧位至多 3 个）；对象（DAT）`sound_event` 字段（selected / created / damage / death / command / move / gather / deposit / construction / openClose …），每个为三字段 `SoundEvent{eventId u32, flags u8, soundNum i32}`。短录像 9,487 帧统计：44 个事件号、419,313 条原始槽位、52,649 条去重（25 个仅 soundList、11 个仅 mainSoundEvent、6 个两者皆有、2 个对象字段），flags 全为 1。**这些字段只能说明「状态上可触发」，真正调用入口的时机未证。** | p1-sfx SFX-10/11/14/31；sub/sfx §3.4 | [数据]+[未证] |
| AUD-49 | 变体文件名（DAT sound_list 项的 filename 去 `.wav`）→ 外部源实例（`sourceID`）：直接算 FNV-1（小写、带/不带 .wav 各 4,416 个）对 36 个外源 sourceID 命中 0 → **不是哈希映射**，是运行时按名字查表/命名对象，机制未证。 | sub/sfx §2.4 | [未证] |
| AUD-50 | 文明 Switch（组 `1977672554` = FNV1("Civilization")）：Base_SFX 有 40 个用该组的 SwitchCntr（64 个开关值、默认 229411992=britons），经 Play 可达，其中 7 个是 DAT 的选中/训练声音事件（如 349416654、594398359、813167782）→ **单位选中语音按文明切换变体**；Base_Civilization_Music 的 `Play_Civilization_Jingle` 也走该组。全库 41 个用该组的容器（40 + 1 jingle）。 | `sub/voice/evidence/switch-containers.json`、`switch-group-reach.json`、`unit-voice-map.json` | [数据] |
| AUD-51 | InputType Switch（组 `0xd6c13b27` = FNV1("InputType")）：在 `en_Base__fc7a7907`（Base_Scenario_VO）有 342 个 SwitchCntr，3 个开关值：Keyboard 1403540682、Controller 1720438449、第三值 639509795 未命名；默认 Keyboard 174 个、Controller 168 个。该 bank 2,464 个事件中 355 个经 Play 可达此开关，2,109 个直连。Base_SFX 无输入类型开关（只有文明组 40 个 + 组 0 一个）；Pompeii_SFX 有 1 个组 812013758。 | `sub/voice/evidence/switch-*.json`；本稿 FNV 复算（0xd6c13b27=InputType） | [数据] |
| AUD-52 | 引擎的「通道」是用途编号 1..11，每条通道有一个在播计数：派发成功 +1、结束回调 −1；查询接口 `IsChannelPlaying` 只供界面刷新使用，**不是限流或优先级**。 | p1-sfx 旧 CONTINUATION §1（指令级）；本轮未重验 | [引擎] |
| AUD-53 | 通道默认事件表 `0x10461cdf4`（11 项 u32，索引夹到 1..11，越界回落到 `0x4f097d24`）存 11 个事件号（第 7、8 项相同）。逐个查 32 个 bank：10 个存在（0x7239f16b、0xf9296ba5、0x66903231、0xfde03cc8、0x979aaec、0xee8a8dbc、0xa1ef52dc、0x4f097d24、0xfc40521 等）；1 个 `0xfb338bb8` 在 Base_SFX 有 1 个 Play 指向 RanSeq 容器但 0 声音叶（idExt=123289202 不在任何 bank）；越界值 `0x4f0d7d24` 不在任何 bank。**该表的触发时机与语义未证。** | `sub/voice/evidence/channel-default-event-table.json`；p1-music MUS-06 | [数据]+[未证] |
| AUD-54 | 语义键入口 `0x102b0580c` 的拼名方式是给传入的语义键加 `Play_` 前缀（6 处 `Play_%s`），拼好后的完整事件名即 `sounds.json` 的 `name` 值（如 `button_select` → `Play_Button_Select`）；表中 name 已含 `Play_` 前缀是拼接结果的存法。 | flow §3.1；`0x102b0580c`；`sounds-json-53.json` | [引擎]+[数据] |
| AUD-56 | 开关组名与键：Init STMG 登记的 4 个 Switch 组 = ambience 85412153、812013758（未反查名）、1977672554="Civilization"、2568714709（未反查名）；InputType `0xd6c13b27` 由代码常量出现（AUD-07）而不在 STMG 表里。组名都用 FNV-1 小写；未反查出的组名不得臆测。 | `results/init-mix-graph.json` STMG；本稿 FNV 复算 | [数据]+[未证] |


## 6. 阶段五：配乐（音乐状态机、播放列表、转场）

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

## 7. 阶段六：语音、骂阵与界面提示音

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

## 8. 阶段七：混音路由、音量、空间与效果

| 编号 | 规则 | 依据 | 等级 |
|---|---|---|---|
| AUD-100 | 总线树（Init bank 全量，31 条 CAkBus + 1 条 AuxBus）：Master `3803692087`（=FNV1("master audio bus")，输出设备 3859886410 System）下有 6 条一级总线：campaign `30729851`（3 子）、sfx `393239870`（6 子，其中 ambience `85412153` 再下 3）、narration `930427193`（0 子）、vo `1534528548`（4 子）、ui `1551306167`（6 子）、music `3991942870`（1 子 `2222654536`，再下 3 子，其中 `2940432316` 为 MaxNumInstances=1 的独奏总线）；另 AuxBus `4238406678`（父 Master，挂 RoomVerb FX 0，静态 BusVolume −4 dB、MakeUpGain −4 dB）。 | sub/mix §2.1；`results/init-full.json` | [数据] |
| AUD-101 | 静态总线音量（BusVolume pID 4）：只有 7 条总线带偏移：3569007248 −5 dB、2246154654 +6、2426741784 +6、3569408380 −3、1995723288 +3、756999812 +3、2206709695 +3；narration 930427193 的静态属性写的是 pID 0（Volume）+5 dB（不是 pID 4）；其余总线只有 CenterPercent 100。 | sub/mix §2.2 | [数据] |
| AUD-102 | 总线 RTPC（init 全量 53 条：49 挂总线 + 2 AuxBus + 2 EQ）：48 条挂 BusVolume（pID 4）、1 条挂 MaxNumInstances。五路音量映射：global `2115185289` → Master，Linear 0→−1、100→0；music `1006694123` → 3991942870 Exp1 0→−1、100→0（另有 →3356399930 Linear）；sound `1564184899` → 393239870 Exp1 + 1223178058 Linear，→ ui 1551306167 Exp1 + 1223178058 Linear；voice `2295491857` → 1534528548 Exp1 + 3569007248 Linear；narrator `1170731527` → 930427193 Linear。AuxBus 4238406678 另有 voice 与 sfx 两条 RTPC（0→−1 Exp1、100→0）。曲线缩放 eScaling=dB_96_3（−1↔−96.3 dB），累积方式 Additive。 | sub/mix §2.3；init-full.json | [数据] |
| AUD-103 | 其他总线曲线：`2575552183`（−96→0 Constant、0→−0.9999841 Linear，静音/淡出）挂 14 条总线（含 vo 子总线与 ambience 子树）；`3453843113` Constant 段 −25→−1 挂 music；`3282942556`（MaxNumInstances 53）Constant 1→1 到 500→500 挂 Master。Meter 类 RTPC（3731624733 等）也在各总线。音乐总线 3991942870 共 6 条：3453843113、1006694123、1075166330、3731624733、4008182866、1702039148（其中后四条为 Meter/Sc_ 类，旁白克制曲线 0→−0.29..−0.94 或 −1）。 | sub/mix §2.3；sub/music §六 | [数据] |
| AUD-104 | 旁白闪避：narration 总线 930427193 的 ducks 表 4 条目标，均 DuckVolume −15 dB、FadeOut 500 ms、FadeIn 500 ms、eFadeCurve 3（InvSCurve）、TargetProp 0：music 3991942870、sfx 393239870、ui 1551306167、campaign 30729851。源总线 recoveryTimeMs 1000，fMaxDuckVolume −96（AuxBus −96.3）。**触发来源（哪种信号算「旁白活跃」、起止时刻）未证**；bank 里没有阈值/迟滞数据。 | sub/mix §2.4；r47 R1 | [数据]+[未证] |
| AUD-105 | 五路玩家音量（指令级闭环）：选项 4=音乐、5=音效、9=人声、53=旁白（按编号存取，`AO_MusicVolume` 字符串无引用）；滑杆存 0–100 整数；读回调 ÷100 夹 [0,1]；写回调 0–1 → ×100 → 截断 → 夹 0..100 → 写选项 → 立即 tail 调对应音量设置函数（音乐 `0x102b07dd4`、音效 `0x102b08044`、人声 `0x102b07ea4`、旁白 `0x102b07f74`）；另有统一应用函数 `0x102f6739c` 依次读四个选项 ÷100 后调四个设置函数。设置函数把入参 ×100 存对象字段（master +0x8c、music +0x90、voice +0x94、narrator +0x98、sfx +0x9c），再以 **×100 后的值** 发 `0x1011591f8(RTPC hash, −1, 0, 4, 0)`（SetRTPCValue，消息号 5）。**调用端 ÷100 与设置端 ×100 相消：RTPC 实际收到的是界面 0..100 的原值**；映射由 bank 曲线完成（100→0 dB、0→−1）。**不得在复刻侧再乘一次 dB 系数。** | flow §3.2；p1-music MUS-16/18/19/20 | [引擎] |
| AUD-106 | 选项描述符（`0x1046132e0`，每条 16 字节：选项号、首字段、下限、上限）：选项 4 为 (4, 250, 0, 500)；5、9、53 为 (5,100,0,100)、(9,100,0,100)、(53,100,0,100)。选项写入入口 `0x1028ebfec` 把值夹到描述符上下限。**首字段 250 是否为默认值未证**：若某处按首字段把选项 4 初始化为 250，滑杆回调 ÷100 后恒为 1.0；静态未找到该初始化路径，不能据此断言原版音乐默认 50%。 | sub/mix §七第 7 条 | [数据]+[未证] |
| AUD-107 | 旁白/语音/音效的 Flash 与 Sc_ 曲线：音乐总线 5 条 Sc_ 旁白压低曲线、ambience 85412153 自有一条 Sc_Campaigns 曲线；旁白与音乐曲线是否联动未证。 | p1-music MUS-17；sub/mix §2.3 | [数据]+[未证] |
| AUD-108 | FX 共享集 12 个（Init）：RoomVerb 1（48620415，挂 AuxBus 4238406678，decay 6 s、HF damp 5.05、diffusion 100、room size 100、predelay 100、reverb −37 dB、dry −96.3、ER −18、LFE −96.3；另含 voice/sfx 两条 BusVolume RTPC）；Parametric EQ 1（1531465071，挂总线 3356399930：3 段 100 Hz 高通 12 dB/oct、1500 Hz 峰 Q0.5 0 dB、3500 Hz 峰 Q10 0 dB，输出 0 dB；两条 RTPC 绑 3703330106，ParamID 303/203，(0,0)(−48,−0.4988) Linear）；Compressor 1（2652646462，挂 3569007248、3569408380；5 float −28, 3, 0.1, 0.1, 3 + 3 布尔；无 RTPC）；Meter 9 个。 | sub/mix §三；r49 §4；init-fx-static.json | [数据]+[未证] |
| AUD-109 | 9 个 Meter 共享集各绑一条总线与一个游戏参数（uGameParamID）：1562825682→30729851；3824137899→3569007248；1332396139→2426741784；3552257263→3569408380；4270912791→4290726932；553160187→756999812/2206709695/3349501151/3821354766（四总线共用）；203100604→938147212；1782908757→2142855746；721991581→2940432316。参数：attack .1 / hold .25 / release .25 或 .5，min −48 max 0。 | sub/mix §三；r49 §3 | [数据] |
| AUD-110 | Meter 弹道（Wwise 内嵌代码 `0x1010f71a0`，逐指令转写）：`dt = samples / counter`；上升（current < input）时 `current = min(input, current + 10·dt/attack)`（attack==0 直接到 input）；下降/保持分支做 8 槽历史与 hold 衰减，`current = max(value, current − 10·dt/release)`；`1/9` 常量与历史扫描决定 subStep 回填。**counter 的初值/重置点未定位（候选为采样率，未证）**；如何从总线缓冲取每通道电平（RMS/peak）未证；DSP 输出层的算法未闭合。 | r49 §3、§5 | [引擎]+[未证] |
| AUD-111 | 动态范围与全局设置（Init STMG）：FilterBehavior 0（Additive）、VolumeThreshold −50、maxNumVoices 50、maxNumDangerousVirtVoices 50、HSFEmphasis 0。State 组默认过渡 3000 ms（85412153）/1000 ms（268529915）；Switch 组 85412153、812013758、1977672554、2568714709 均 rtpcID 0、无 transition 记录。RTPCRamping 18 个默认值全 rampType 0。AuxBus 发送：Base 205 个节点 + Pompeii 157 个节点 UserAuxSendVolume0 = −9 dB（其余 hasAux=1 节点未写显式发送，走默认）。 | sub/mix §二、§四 | [数据] |
| AUD-112 | 节点定位属性：e3DPositionType 声源节点 12,779 个 Emitter；1 个 RanSeq（307053960，music 子树）为 ListenerWithAutomation（uBitsPositioning=67、uBits3d=74，3D 自动化 fX/fY/fZ Range 各 20、路径 20 顶点、每段 5000 ms）。bHasListenerRelativeRouting=1 的节点 Base 50（ActorMixer 33、Sound 12、RanSeq 5）/ Pompeii 14（其中 12 条 3D 记录）；AttenuationID（pID 75）属性只挂在容器/ActorMixer 上，Sound 上没有；Base 41 处引用分布：174285205×20、456373050×11、722337885×3、930387827×2、159455825×2、673356553×1、934608579×2。全库所有节点 ePannerType=DirectSpeakerAssignment；无 OutputBusVolume 写入。 | sub/mix §2.5；sub/voice VO-16 | [数据] |
| AUD-113 | 全库启用 3D 的节点：CAkMusicSegment 91、CAkActorMixer 80、CAkBus 31、CAkSound 15、CAkRanSeqCntr 9、CAkMusicSwitchCntr 3、CAkAuxBus 1。SFX 侧：Sound 15（Base_SFX 12 + Base_Music 2 + Pompeii_Music 1，去重 12 个互异 sourceID）**全是 EXTERNAL_SOURCE**；RanSeq 9（Base_SFX 5 + Pompeii_SFX 4）。**所有语言层声音 0 个 3D → 选中/训练/旁白/骂阵一律 2D，不随镜头衰减。** 对局音效几乎全是 2D。 | sub/sfx §4.1；sub/voice VO-16；sound-positioning.json | [数据] |
| AUD-114 | 衰减表 13 张、8 个 ID：全局 ENVS 引用 340447432（只出现在 Init 的 EnvSettingsChunk，8 条曲线：VolumeDry 0 dB→−1 为 0→100、AuxSend 0→100；bIsConeEnabled=0、bIsHeightSpreadEnabled=1），**没有任何 SFX 节点引用它**；SFX 节点引用其余 7 个 ID 共 51 处（见 AUD-112）。半径/最大距离：200（159455825、174285205、456373050、673356553、722337885、934608579）、250（930387827）。SFX 衰减典型曲线：`(0,0) → (30,0)` 平坦、之后对数/指数到 `(200,−1)`；另有低通（0→75/100）与 Spread（0→75/100）曲线。**24 个 curveToUse 槽各自对应的曲线类型（VolumeDry/AuxGameDef/…）并非 bank 自带槽名，未证**，正式规则只取实际点名与告警值。 | sub/mix §五；sub/sfx §4.2 | [数据]+[未证] |
| AUD-115 | 3D 运行期求值：听者位置每帧由镜头坐标与朝向乘以全局缩放 `0x104d34e0` 经矩阵构造后 `0x10115b484/0x10115b488` 投递消息号 7（`SetListenerPosition` 系列），`0x104d34e0+0x4e0` 是 `min(48000/采样率, 88000/…)`（`0x102b07b2c`，设备切换时更新）。**哪些节点实际使用 3D、位置由谁传入、4 个 float 参数（`0x102b0ee90` 写入 3D 参数 kind=3）各是位置/朝向/距离中的哪几个 —— 未证。** | flow §2.4；sub/sfx §4.3 | [引擎]+[未证] |
| AUD-116 | 音频设备与输出（Init）：3 个 AudioDevice：530303819 Communication、2317455096 No Output、3859886410 System（Master 的输出设备；12 字节参数块含义未证）。插件 8 个：Parametric EQ、Compressor、RoomVerb、Meter、System、Communication、No Output、Wwise Audio Input。平台标记 "Phoenix"。ENVS 默认引用 340447432。**输出采样率未在 bank 或二进制常量中出现**，属硬件/运行期环境。 | sub/mix §四 | [数据]+[未证] |

---

## 9. 阶段八：动态事件、回放可推导量与时间

| 编号 | 规则 | 依据 | 等级 |
|---|---|---|---|
| AUD-120 | 回放中「哪些声音在状态上可触发」可由回放状态直接得到的量：每个 Sprite 的 mainSoundEvent、soundList 帧位与当前动画帧、每个存活对象的 sound_event 字段（三字段）、实体位置与朝向、玩家文明、时间。短录像 9,487 帧统计出 44 个事件号（§5 AUD-48）。这回答「哪些事件可触发、事件号是什么、变体表是什么」，不回答「什么帧真的触发了」。 | p1-sfx SFX-14/31；sub/sfx §3.4 | [数据]+[未证] |
| AUD-121 | 对局内音效的触发取决于引擎内部状态机，不完全是回放可推导量：回放文件本身不含「谁在何时调用了触发入口」。旧规范已证：实体声音入口 `0x1034ce5a4` 与选择器 `0x10320cd7c` 全文本无 BL 调用者（AUD-46）；已知的是观察者/回调式结构。**「动画帧到点即播」不得写为规则。** | p1-sfx SFX-15/30；sub/sfx §五 | [未证] |
| AUD-122 | 节流/并发：事件级 instanceLimit、cooldownTime 全 0；节点级 maxInstances（AUD-35）由 Wwise 执行；DAT `cache_time` 全 300000、`play_delay` 全 0 是否被消费未证；CA 参考的「仅当前选中玩家」「MT19937」「GlobalSoundLimit」等不是原版本体依据（随机源已证自制 RNG，AUD-41）。 | sub/sfx §3.5；p1-sfx SFX-18 | [数据]+[未证] |
| AUD-123 | 原文与参考录音：现有参考录音不能支撑逐事件归因（44 事件中 23 个的候选「出现过」，命中率 30.9% 与随机平移 31.5% 同量级）。仅可作听感参考，不得作为规则依据。 | p1-sfx SFX-16 | [数据] |
| AUD-124 | 回放模式对声音有无额外开关（如「仅界面音」「静音单位语音」）未在 flow 线覆盖；属设置项与状态/时间线的交叉。 | sub/flow §七第 7 条 | [未证] |
| AUD-125 | 用户音量与设置保存：选项对象来自全局 `0x1047df000+0x10` 第一字段；读 `0x1028ebf54`/写 `0x1028ebfec`；滑杆回调在二进制无直接调用者（经表分派）；设置文件当前值未取证。 | p1-music MUS-18/19；sub/mix §七 | [引擎]+[未证] |

---

## 10. 完整性核对（全量枚举，逐项对账）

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

## 11. 与旧规范全量条目的对照

### 11.1 旧 MUS（p1-music/SPEC-FINAL.md + CONTINUATION.md）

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

### 11.2 旧 SFX（p1-sfx/SPEC.md、CONTINUATION.md SFX-21..28、THIRD.md SFX-29..33）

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

### 11.3 旧 VOI（p1-voice/SPEC.md）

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

### 11.4 旧 p1-state 与声音相关的条目

p1-state 四份文档（SPEC-FINAL / CONTINUATION / THIRD / FOURTH）全文未含声音、音乐、音频规则条目；声音卷不含状态/时间线的其它规则，二者只在「每帧更新末尾提交渲染」「回放结束是否进结果屏」两处相交（AUD-10、AUD-70）。

---

## 12. 未闭合项清单（静态边界与后续获取路径）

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

## 13. 子线报告与证据文件指针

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
