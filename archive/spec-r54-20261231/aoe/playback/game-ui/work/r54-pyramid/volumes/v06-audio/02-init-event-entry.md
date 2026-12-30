<!-- r54:nav:start -->
# P07 §2–§3 初始化、生命周期与事件投递入口

> r54 金字塔篇文件 · **V06-C02** · 所属卷：[V06　声音：配乐、音效、语音与混音](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L1900–L1935（36 行） |
| 原文字节 | 10,229 |
| 本篇原文 sha256 | `7826d830db10436eb4f6f5c90263bc75f91f340e9ee652e6fc6f0b18f57d4fda` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V06-C01](01-overview-flow.md) · 下一篇：[V06-C03](03-soundbank-data.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L1900　2. 阶段一：初始化、生命周期与全局对象
- L1921　3. 阶段二：事件投递入口与命名

<!-- r54:nav:end -->
<!-- r54:src:start -->
### 2. 阶段一：初始化、生命周期与全局对象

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

### 3. 阶段二：事件投递入口与命名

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

<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V06-C01](01-overview-flow.md) · 下一篇：[V06-C03](03-soundbank-data.md)
<!-- r54:nav:end -->
