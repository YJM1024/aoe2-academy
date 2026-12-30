# r52a-flow 报告：声音子系统整体流程与引擎侧架构（静态取证）

对象：AoE2 DE macOS arm64 原版可执行文件（`Age Of Empires II.app/Contents/MacOS/Age Of Empires II`，VA − 0x100000000 = 文件偏移），配合父线提取的 18 个 pck / 32 个 bank XML。
方法：capstone 反汇编 + 字符串/表交叉引用 + 父线 `results/*.json`。只做静态取证；未启动游戏、未改 public、未删文件。
证据目录：`logs/fn_*.txt`（逐函数反汇编）、`logs/funcs_wwise_range.json`（WwiseManager 区间 253 个函数起址）、`logs/strings_wwise_range.txt`（该区间引用的 199 条字符串）、`logs/table_game_wwise_methods.txt`（工程侧 Wwise 方法名表 1147 行）、`logs/table_sdk_methods.txt`（AkSoundEngine SDK 方法名表 688 行）、`logs/bnk_names_in_0b180.txt`。结构化证据：`results/evidence-flow.json`。

## 一、结论摘要

1. 引擎的声音部分是一个 **Wwise 2025.1.6 运行时 + 一层游戏自有的 WwiseManager 外壳**。WwiseManager 是单例（全局指针 `0x10569cd38`，对象 `0x41e0` 字节），不存静态表，全部由构造函数分配；其函数共 253 个，集中在 `0x102aff138–0x102b0efb4`（`logs/funcs_wwise_range.json` 给出全部起址）。
2. **完整生命周期已经接起来**：App 启动设置序列 → `0x102f67840`（记忆管理器→流式管理器→流式设备→声音引擎→空间音频→默认监听器→文件包→声音库→声音映射→游戏对象注册→初始事件组→事件/音乐管理器→五路音量）→ 进入对局后**每帧游戏更新末尾**由 `0x102b07cdc` 调 `0x102b04034` 更新监听器位置并 `0x10115b288` 提交渲染；退出时按逆序拆除。
3. **事件通路已闭合到 SDK 队列**：游戏代码把「声音名 / 事件名 / 事件 id」三种形式统一转成 Wwise 事件哈希，经 `0x10115eb98`（按 id）/`0x103d27788`（按名）→ `0x103d273a8`（`AkSoundEngine::PostEvent`）→ `0x101187ffc` 的 CAkMessage 队列交给 Wwise 线程；RTPC（音量）、Switch（文明）走同一个 CAkMessage 队列（消息号分别是 5 和由 `0x10115c830` 承担的那一路）。**游戏侧没有任何自研 DSP 混音**，混音、滤波、衰减、循环全部由 Wwise 引擎和 bank 数据决定。
4. **五路音量的 RTPC 名已全部反查到字面量**：`global_volume`(0x7e132a89)、`music_volume`(0x3c00eeeb)、`sfx_volume`(0x5d3b9143)、`vo_volume`(0x88d26d11)、`narrator_volume`(0x45c7f207)，算法是 FNV-1 小写化（`0x10115958c`：size=1，prime=0x01000193，basis=0x811c9dc5，大写字母先 +0x20）。**此前「voice_volume 对不上」的悬案已闭合：游戏内名叫 `vo_volume`。**
5. 声音映射表（`sounds.json`）有 53 个 `key → name` 项；`LoadSoundMappings` 解析成内存 map；游戏逻辑只按「key（语义名）」触发，由 map 找到 `name`（`Play_<语义>` 形式的 Wwise 事件名）再交给 PostEvent。
6. 音乐侧有一套独立于事件的**播放列表状态机**（`WwiseMusicPlaylistBase` / `WwiseMusicPlaylist` / `WwiseMusicPlaylistMenu`，RTTI 名在 `0x10461ce20/39/52`）。它按随机轮换从候选中选曲、拼 Wwise 事件名调 `0x102b04e54/0x102b04f90`；播放状态由回调 `WWiseWatchPlaylist` 托管。有两个并行实现（`BRITON-CIV` / `EGYPTIAN-CIV` 两个构造器），对应新旧两代文明语音/音乐配置。

## 二、子系统入口与生命周期（VA 级）

### 2.1 启动（一次性）

- `0x102f505dc`（App 设置序列）日志顺序："Setting up palettes"→`0x102f6739c`→"Setting up shapes"→`0x102cb01e8`→"Setting up sound system"→`0x102f67840`→"Setting up screen resolution"（`0x102f67840` 是声音系统整套初始化入口）。
- `0x102f67840` 内部严格按序调用（`logs/fn_102f67840.txt`）：
  1. `0x102b01f60`（取 WwiseManager 单例）→ `0x102b01f80 InitSoundSystem`
  2. `0x102b032fc LoadSoundBanks`
  3. `0x102b07038 LoadSoundMappings`（读 `sounds.json`）
  4. `0x102b03d3c RegisterGameObjects`
  5. `0x102b056c4(0x1ff, 0)`（初始事件组）
  6. `0x102b04154`（重建事件管理器 `[obj+0xb0]`、音乐管理器 `[obj+0xb8]`）
  7. 五路音量：`0x102b08044`(SFX)、`0x102b07dd4`(Music)、`0x102b07ea4`(Voice)、`0x102b07f74`(Narrator)、`0x102ac3738`(master 一系的收尾；master 本体在 `0x102b07d04`)
- `0x102b01e5c Init WwiseManager`：日志 "Initializing Wwise Manager"；若 `0x10569cd38` 为空则分配 `0x41e0` 字节并调 `0x102b01830` ctor；随后把 `0x10569cff8` 起 `0x1000` 字节的引用计数表清零。调用者 `0x10286bc40`（后被 `0x103cfa3e4` 调，属保存/读取玩家档案的流程）；对应释放 `0x102b01efc` ← `0x10286c780`。

### 2.2 `0x102b01f80 InitSoundSystem`（记忆→流→引擎→空间音频→包）

日志与对应 Wwise SDK 调用一一对应（`logs/fn_102b01f80_init_sound_system.txt`）：

| 阶段 | 日志 | 代表调用 |
|---|---|---|
| 记忆管理器 | "Initializing sound system..." → "Memory manager initialized" | `0x1010f5420` / `0x1010f4f6c` |
| 流式管理器 | "Streaming manager initialized" | `0x1012d7bc8` / `0x1012d7b44` |
| 流式设备 | "Streaming device initialized" | `0x1012d7bcc` / `0x1028406a8` |
| 音频基准路径 | "Audio base path set" | `0x102b00368` |
| 声音引擎 | "Sound engine initialized" | `0x10115a710` / `0x10115b284` / `0x10115a450` |
| 空间音频 | "Spatial audio component initialized" | `0x1012a0b7c` |
| 默认监听器 | "Default listener object registered" | `0x1011616cc`（id=0）|
| 文件包 | `0x102b02500 LoadFilePackages` | 见下 |
| 完成 | "Sound system initialized" | — |

失败路径日志原名保留：三个 "… initialization failed"、"Sound engine initialization faild"（原文拼写）、"Spatial audio component initialization failed"。

- **LoadFilePackages 0x102b02500**：日志 "Loading %s file packages..."；对每个包拼 `%d.pck`、`%s.%s`、`%s%c%s`（语言子目录 + 包名），`key="`（包内 `.txt` 的名字表读法）、"File package %s not loaded! Code %d"；结束 "%s file packages loaded"。语言缺省落在 "Default"（`0x1040b513d`）。
- **LoadSoundBanks 0x102b032fc**：日志 "Loading sound banks..." → `0x102b03404 LoadBankList`（逐 bank 调 `AkSoundEngine::LoadBank`；日志 "Loaded sound bank %s" / "Failed to load sound bank %s! Code %d"）→ `0x102b03640 SetLanguage` → "Sound banks loaded" → "Audio language set" / "Failed to set audio language "。
- **SetLanguage 0x102b03640**："Setting language to Simplified Chinese"（简体中文固定直选，字符串 0x10418bf5f）、"Setting language to current Steam language %s (%i)"、"Setting language to English" 兜底、失败 "Language %s (%i) failed, attempting fallback" 多级回退；语言切换通过 `CAkFilePackageLowLevelIO<CAkDefaultIOHookDeferred,CAkDiskPackage>::LanguageChangeHandler`（符号 `0x102b09f00`，是 demangled 表里唯一命中的 WwiseManager 区符号）完成。
- 自带 wash：`0x102b032fc` 前会检查 `0x101158e8c` 引擎就绪；失败日志 "No language was set, all fallbacks failed"。

### 2.3 `0x102b03d3c RegisterGameObjects`

日志 "Registering game objects..." / "Game objects registered"。先注册 11 个固定游戏对象 id，顺序 `1,2,3,4,5,6,7,8,9,0xb,0xa`（注意 0xb 在 0xa 之前）；随后用 Switch Group `0xd6c13b27` 设置文明初值：读 `[0x1047df010]`→`0x1028ebf54(0x94)` 得 0..2，>2 用表 `0x10461cde8` 之外的常量；`0x10115c830(0xd6c13b27, 值, 2)`。`0x10461cde8 = [0x668bceb1, 0x53a854ca, 0x53a854ca]`。

### 2.4 事件/音乐管理器创建与切换

- `0x102b04154`：释放旧 `[obj+0xb0]`（0xe0 字节，事件管理器）与 `[obj+0xb8]`（0xd0 字节，音乐管理器）；若 `0x102f2296c(obj+0x600)==2` 则用 `0x103203f18`（ctor 里设字符串 `"BRITON-CIV"`，vtable `0x1049fc0fc0`）+ `0x103203f98`（9 元素数组 `0x104d37360`），否则用 `0x103208bc8`（字符串 `"EGYPTIAN-CIV"`，vtable `0x1049fd0d0`）+ `0x103208c48`（数组 `0x104d374c0`）；再 `tail 0x102b03f14`。
- `0x102b03f14(w1, w2)`：把 `[obj+0xa8]=w1, [obj+0xac]=w2`；w1==8 时走特例；否则对事件管理器调 `vtable[+0x18](w1)` 选播放/事件模式；成功后 `vtable[+0x20](0)` 与 `0x102b0debc`；若 `[obj+0xa0]` 是首次则 `0x10115eb98([obj+0xc0],1,0,0,0,0,0,0)` 发一次事件。**调用者很多**（`0x1032c0e80, 0x1032f00bc, 0x1032f2ad8, 0x103524cd0 …`），都在 gameplay/UI 模块，是「切换当前播放列表/事件组」的统一入口。
- `0x102b04034 UpdateListenerPosition`：先 `0x101158e8c`（引擎就绪）且 `[0x105708280]` 相机对象非空 → `0x102ca1d48(相机, &x, &y)` 取镜头坐标 → `0x102ca1954` 取朝向角 → 乘全局缩放 `0x104d34e0` → `0x1028d084c`/`0x1028d0b8c`/`0x1028d0b2c` 构造旋转/平移矩阵（含 `-30.0f/角度` 的除法，即**俯仰角/朝向处理**）→ 摊成结构体 → `0x10115b484(0xc, struct, 3)` → `0x10115b488`：检查 `0x105669918==1`，分配 0x3c+head 的消息对象，写 `w0=0xc`（监听器 id/数量）、`[+8..0x28]` 位置朝向矩阵、`[+0x38]=3`，`mov w0,#7; bl 0x101187ffc` 投递 **CAkMessage 类型 7**（Wwise `SetListenerPosition`/`SetMultiplePositions` 系列）。SDK 名表中对应 `SetPosition`、`SetMultiplePositions`、`SetListenerSpatialization` 等；精确到哪一条仍待逐指令对齐（见未证项）。
- **每帧触发点**：`0x102f5d814`（GamePC 更新，0xe90 字节，内含存档日志）末尾调 `0x102b01f60`（getter）后 `bl 0x102b07cdc`；`0x102b07cdc` 判断 `[obj+0x88]==1` 才调 `0x102b04034`，随后 `tail 0x10115b288`（`AkSoundEngine::RenderAudio`，检查就绪否则返回 0x66）。另有 `0x102d899ac`、`0x103710350`、`0x10373c104` 三处也调 `0x102b07cdc`（菜单/大厅界面路径）。

### 2.5 拆除

- `0x102b02dcc TermSoundSystem`：日志 "Terminating sound system..." → `0x102b0d880`×2 → `0x10115eb98` → `0x102b02fbc UnloadFilePackages`（"Unloading file packages..."→"File packages unloaded"）→ `0x10115ad48` → "Sound engine terminated" → `0x1012d82e8/0x1028406fc/0x1010f53ac` → "Sound system terminated"/"Streaming device and manager terminated"/"Memory manager terminated"。
- `0x102b01efc Term WwiseManager`（"Terminating Wwise Manager"→`0x102b019e0` dtor → `0x103dc2c68` 释放 → 清 `0x10569cd38`）。`0x102b039e0` 卸载 bank（"Unloading sound banks..."）。

## 三、事件与音量通路

### 3.1 三种投递入口（全部汇到 Wwise PostEvent）

| 入口 | VA | 输入 | 去向 |
|---|---|---|---|
| 按事件 id | `0x102b04914` | 事件 id | 查 mod（`.wem`/`.wav`；缺失日志 "Audio mod file not found: %s"）→ `0x1011e82c8`/`0x10115eb98` → `0x103d273a8 PostEvent`（日志 "Audio event id #0x%x, game object id=%lx track=%c"） |
| 按事件名 | `0x102b0784c` | 事件名 + 对象 | 日志 "Audio event name '%s', game object id=%lx track=%c"；`0x103d27788` 重算 FNV-1 → `0x103d273a8`；成功后 `0x10569cff8[obj]++`；另 `0x102b07aec` 是 w2=0 的简化封装 |
| 按语义 key（`sounds.json`） | `0x102b0580c`（0x1340 字节大函数） | 语义 / 声音名 | 拼 `"Play_%s"`（6 处，0x102b05a8c/05bd4/05fa8/06080/06354/06498）→ `0x10115958c` FNV-1 → 栈上的字符串/哈希对象 → `0x1028a3cd4` 构造 → `0x102b04e54`（mod 文件 `.wem`/`.wav` 存在性查）→ `0x102b04f90`（在外部来源表 `[obj+0x118]` 里查同名项）→ `0x102b06b4c`/`0x102b06ca8`/`0x102b0aa3c` 等 hash 容器查找 → 最终调 PostEvent 或 `0x10115958c` 哈希后的 `0x1011e82c8` |
| 外部来源事件 | `0x102b07994`（`0x102b07af8` 尾跳） | external id | 日志 "Audio external event id #0x%x, game object id=%lx track=%c" |

- `0x103d273a8` 是 `AkSoundEngine::PostEvent` 的实现：先 `0x10116a2a0` 做 delphi/边界检查，参数约定 `x0` 名/ID、`x1` 游戏对象 id、`x2` flags、`x3` 回调、`x4` cookie、`x5…` 附加参数。`0x103d27788` 是「按名字」变体（先算 FNV-1）。`0x10115eb98` 是薄封装（`b 0x103d273a8` 一类的转发）。
- `0x10115c830(eventID, x1, size)` 与 `0x10115c300(SetRTPCValue)` 共用 `0x101187ffc` 的 CAkMessage 队列（`0x101187ffc` 的调用者约 30 个，覆盖 SDK 全部 Post/Set 家族）。RTPC 消息号 5。`0x10115b488`（监听器）消息号 7。
- `0x102b056c4(w1 位掩码, w2)`：按位派发 7 个固定事件号 `0x26,0x11,0x12,0x20,0x22,0x13,0x10`（bit0..bit7），bit8 调 `0x102c9edb4`（界面/相机相关）；每条都转 `0x102b0580c` 按名发事件。即「一组环境/界面音事件」的批量触发。

### 3.2 五路音量（指令级证实）

| 函数 | 日志 | RTPC 字面名 | hash | 存字段 |
|---|---|---|---|---|
| `0x102b08044` | "SFX volume set to %f" | `sfx_volume` | 0x5d3b9143 | `[obj+0x9c]` |
| `0x102b07dd4` | "Music volume set to %f" | `music_volume` | 0x3c00eeeb | `[obj+0x90]` |
| `0x102b07ea4` | "Voice volume set to %f" | `vo_volume` | 0x88d26d11 | `[obj+0x94]` |
| `0x102b07f74` | 复用 "Voice volume set to %f" | `narrator_volume` | 0x45c7f207 | `[obj+0x98]` |
| `0x102b07d04` | "Master volume set to %f" | `global_volume` | 0x7e132a89 | — |

统一形式（已逐指令核对）：setter 内部先把入参 `s0` 乘 `100.0f`（`0x42c80000`，`fmul s0, s0, s1`），结果存 `[obj+0x8c/+0x90/+0x94/+0x98/+0x9c]`，再把**乘完的**值经 `0x1011591f8(hash, -1, 0, 4, 0)` 发 `SetRTPCValue`；`0x102f67840` 的调用端则先取设置整数 `scvtf → fdiv 100.0f` 再传进来（SFX 设置 id 5、Music id 4、Voice id 9、Narrator id 0x35）。**两端相消，RTPC 实际收到的就是设置界面上的 0..100 原值**（如 100 就发 100，映射由 bank 曲线 100→0 dB、0→−1 完成）。真实实现在 `0x10115c300`（检查 `0x105669918==1`，否则返回 0x66；消息号 5）。**bank 侧**（兄弟线 r52a-mix 已核）：五条 RTPC 曲线挂在对应总线上——global→Master、music→music 总线、sfx→sfx 与 ui、vo→vo、narrator→narration，全部 Exp1 0→−1 / 100→0。**这条闭环说明游戏侧只写这 5 个 0..100 的数值，曲线形状和 dB 换算完全在 bank 里。**

- `0x102b07b2c`：取系统/音频设备采样率、声道数，算 `min(48000/采样率, 88000/…)` 存全局 `0x104d34e0+0x4e0`；被 `0x102f55610` 调用（设备切换时）。这个值就是监听器更新里乘的缩放因子。
- `0x102b07cbc`：`0x10569cff8 + id*4` 的引用计数 > 0 判断（`IsGameObjectPlaying`）。

## 四、音乐播放列表（WwiseMusicPlaylist 系列）

- 类层次（RTTI 名 `0x10461ce20` Base、`0x10461ce39` Menu、`0x10461ce52` Playlist）。vtable：Base `0x1049d4418` 后承接、Menu `0x1049d4438`、另一组 `0x1049d4460` 区（`0x102b0e834`…`0x102b0e9a8`）。
- 字段（ctor `0x102b0d8e4`/`0x102b0da8c` 清零后写）：`[+8]` 整型（游戏对象/事件 id）、`[+0x10]=5`、`[+0xc0]` 当前索引、`[+0xc8]` 随机分母、`[+0x38]=0x32aaaba7`、`[+0x74]=0x3cb0b1bb`（两个编译期常量 hash）、`[+0xa8..0xb0]` 候选数组（24 字节/项）、`[+0xc8]` 附近存 `"GAIA"` 字符串对象。
- `0x102b0e048 Play(w1)`：检查候选数组长度 > w1 且 `[+0xc0] != w1`；对数组第 w1 项用 `0x1029a37a4`（字符串构造）、`0x10299c9e0`（赋值）、`0x10299ca9c`（字面量）拼出事件名字符串对象；调 `0x102b04e54`（mod 文件查存在）与 `0x102b04f90`（外部来源查）→ 查不到时继续，找到则 `0x102b0debc` 启动并记 `[+0xc0]=w1`。返回值是「是否成功选中了非空候选」。
- `0x102b0e358 UpdateSequence(事件id)`：先 `0x103d27ec4(事件id)` 查事件信息（`0x1056698a0` 引擎对象 + hash 桶查找），若取到的 `[info+8]` 不大于本对象的 `[+0x10]` 且索引合法，则用 `0x102864728(&'UpdateSequence', 0xd1)` 取一个随机数，对候选数取模后 `+1`，构造并投递 **事件 `0xedf036d6` / 0x16af6493**（`0x103d2784c` 按 id 的 PostEvent），随后 `0x102b04e54`/`0x102b04f90` 查结果、`0x103d2784c` 再投一个带 `0x9edaaf2a` 的事件。**这是「按 Wwise 事件 id 随机换曲」的序列更新**。
- `0x102b0debc EnsureStarted`：`0x103d27cc8(1, 0, 0, 0, 0)` 注册回调，回调字符串 **`"WWiseWatchPlaylist"`**（`0x102866d1c`），把 `[+0x18]` 与 `[+0x28]`（shared_ptr 引用）与事件信息交换；配合 `0x102b0e910`（类型擦除的 shared_ptr 取指针）和 `0x102b0e89c`（watch 成员轮询）完成「播放结束→下一个」。
- `0x102b0e7a0/0x102b0e7e8/0x102b0e734` 是析构（Base/Playlist dtor）；`0x102b0e83c/0x102b0e870/0x102b0e884/0x102b0e888/0x102b0e970` 是类型擦除小工具（返回 typeinfo 或 shared_ptr 空）。
- `0x102b0b180`（9736 字节）构造「战役/DLC bank 名 + 文明语音 bank 名」注册表：12 个战役 bnk 名（Palermo/Prague/Porto/Plymouth/Philadelphia/Paphos_Scenario_Music/Peru/Providence_Scenario_Music/Paris/Portland/Paphos_Scenario_VO/Providence_Scenario_VO）、50 多个 `"<CIV>-CIV"` 字符串（BRITON…至 LAC-VIET，分两批：前批 0x102b0b78c 起、后批 0x102b0c778 起，后者是初代文明：EGYPTIAN/GREEK/BABYLONIAN/ASSYRIAN/MINOAN/HITTITE/PHOENICIAN/SUMERIAN/SHANG/YAMATO/CHOSON/ROMAN/CARTHAGIAN/PALMYRAN/MACEDONIAN/LAC-VIET）。这解释了 `0x102b04154` 里两个构造器分别用 BRITON-CIV 与 EGYPTIAN-CIV 作代表名——即新旧两代文明语音库的两套播放列表实现。

## 五、数据面（与父线交叉核对）

- **18 个 pck / 32 个 bank**（`results/pck-banks.json`）：语言无关层 `Base.1.pck`（空）、`Base.pck`（5 bank）、`DLC1/DLC2/DLC3/DLC4/DLC7/DLCParis` 各 1、`Pompeii.pck` 3；语言层 `en/Base.pck` 3、`en/DLC1..DLCParis` 各 2、`en/Pompeii.pck` 3。`en/Base.1.pck` 空。安装目录 `AgeOfEmpires2Data/wwise/` 下只有 `Base/DLC1/DLC2/DLC3/DLC4/DLC7/DLCParis/Pompeii` + `en/` 子目录（无 zh）。
- **对象总数**（README-banks）：8241 事件、18220 Sound、3276 RanSeq、385 SwitchCntr、532 ActorMixer、143 MusicSegment、140 MusicTrack、107 Stinger、17 MusicRanSeqCntr、3 MusicSwitchCntr、7 DialogueEvent、11 LayerCntr、41 ConversionTable、31 Bus、12 FxShareSet、1 FxCustom、1 AuxBus、13 Attenuation、3 AudioDevice；bank 版本 172，Wwise 2025.1.6。
- **bank 名表**：`0x1049d3e38` 12 项 (Base, DLC1, DLC2, DLC3, Pompeii, DLC4, DLCVV, DLC6, DLC7, DLCProvidence, DLCParis, DLCPortland)；对应 id 表 `0x10461cb4c = [1,4,5,6,7,8,13,14,15,17,16,18]`。`DLCVV/DLC6/DLCProvidence/DLCPortland` 本机未安装，`0x102ef7b38(id)==0` 时跳过。
- **声音映射**：`AgeOfEmpires2Data/resources/_common/dat/sounds.json`，53 个 `{key,name}`（如 button_select→Play_Button_Select、civ_jingle→Play_Civilization_Jingle、age_up→Play_Age_Up、under_attack…）。`0x102b07038` 用 `0x1028413e4/0x1028440fc/0x102841a5c`（JSON 解析）读 `sounds.json` 的 `sound_list` 数组，逐项取 `key`/`name`，先补 `.wem` 后缀判定（`0x102841dc0`）再插入哈希表；结束调 `0x102b0a014`（map 构造）。
- **外部来源表**：`[obj+0x118]`（`0x102b04f90` 查），`WWISE_EXTERNALS` 字符串在 `0x104177a77`，引用点在 StoragePoint 初始化表（`0x10289f450`、`0x1028a1820`）——是数据驱动资源清单里的键名，不是 Wwise 回调。
- **RTPC 曲线 ID 与对象树**：父/兄弟线已给全量（31 bus、12 FX、13 衰减表、RTPC 60 处）。

## 六、一局回放→声音的完整流程（归纳）

1. App 启动 → 设置序列 → `0x102f67840` 完成 Wwise 初始化、bank 加载、`sounds.json` 装载、11 个对象注册、默认事件组与五路音量写入 RTPC。
2. 进入对局/菜单加载：`0x102cb328c`（玩家档案与科技树加载）里再次调 `0x102b07038`、`0x102b056c4`、`0x102b04154` 重建事件/音乐上下文；文明切换走 Switch `0xd6c13b27`（值由 `0x10461cde8` 表决定）与播放列表 `0x102b03f14`。
3. 对局推进：游戏逻辑（单位、建筑、界面、事件系统）通过「语义 key」调 `0x102b0580c`（拼 `Play_%s` 后查哈希表），或直接调 `0x102b04914`（事件 id）；音乐由 `0x102b0e048/0x102b0e358` 选曲并投 `0xedf036d6/0x16af6493/0x9edaaf2a` 等事件；界面音由 `0x102b056c4` 的位掩码批量派发。全部进入 `0x103d273a8 PostEvent` → CAkMessage 队列。
4. 每帧末尾 `0x102f5d814` → `0x102b07cdc` → `0x102b04034` 用相机坐标/朝向 + 设备缩放因子更新监听器 → `0x10115b288 RenderAudio`。Wwise 在自己的线程里按 bank 的 Sound/RanSeq/SwitchCntr/Bus/FX/RTPC/Attenuation 数据完成定位、衰减、混音与输出。
5. 不进行游戏或退出：`0x102b02dcc`、`0x102b039e0`、`0x102b01efc` 逆序拆除。

## 七、未证边界（后续可静态补）

1. `0x102b0e048 Play` 的候选字符串是「拼接还是取自表」、以及 24 字节项结构各字段名（`+0` 是字符串指针已证）未完全解析；`0x102b0e358` 投的 `0xedf036d6`/`0x16af6493`/`0x9edaaf2a` 在已提取的 32 个 bank 中未找到——可能属于未安装的战役 bank，或这些常量是「播放列表内部通知事件」由运行时注册（待查 `0x1011e82c8` 动态注册路径与 4 个未安装 DLC bank）。
2. `0x102b03f14` 的 w1 模式枚举（0..8 及各分支语义）、`0x1028ebf54(0x94)` 三态的含义未反推到调用点。
3. `0x102b04034`→`0x10115b484(0xc, struct, 3)` 具体对应 SDK 的哪一条（`SetMultiplePositions` / `SetListenerPosition` / `SetListeners`）需对照 `logs/table_sdk_methods.txt` 的参数签名逐条匹配。
4. `0x102b056c4` 的 7 个固定事件 id（0x10..0x26）对应的 Wwise 事件名需要在 bank 里按 id 反查（当前 `events-actions.json` 没有这些小 id，说明它们也是运行时/未安装 bank 的事件，或 `0x102b0580c` 的 w1 是「语义索引」而非事件 id，需继续核对 `0x102b0580c` 里 `0x102b00d94` 的实际语义——该函数 0x6b4 字节，内部调用 0x10115958c 做 FNV）。
5. （已闭合）五路音量各自存字段：master `+0x8c`、music `+0x90`、voice `+0x94`、narrator `+0x98`、sfx `+0x9c`；setter 乘 100、调用端除 100 两端相消。
6. `0x102b0b180` 里 50+ 文明字符串与语音 bank 的绑定键只在内存里构造，未反推它被谁消费（应接 `CivilizationSwitchE`/`ChangeMusicPlaylistE` 一族）。
7. 回放（录像）模式对声音有没有额外开关（如「仅 UI 音」「静音单位语音」）未在 flow 线覆盖，属状态/时间线与设置项的交叉。

## 八、完整性核对（函数清单）

- WwiseManager 区间 `0x102aff138–0x102b0efb4`：**253 个函数**，全部列在 `logs/funcs_wwise_range.json`（含大小）。其中核心 60 余个已逐条读或分类：init/term、file package、bank load、language、game object、listener、event post（id/name/external）、五路音量、mapping 装载、mod 文件查找、pck 解析（`0x102b09a3c` 1220 字节）、wav/wem 名解析（`0x102b0946c` `%u.wem`）、worker 线程（`0x102aff138…`，`AK::Worker-%d`）。
- 工程侧 Wwise 方法名表 `logs/table_game_wwise_methods.txt`（1147 行）与 SDK 名表 `logs/table_sdk_methods.txt`（688 行）可作「名字→职责」索引：`UpdateListenerPositionEv`、`SetSFXVolumeEf`、`MusicVolumeEv`、`VoiceVolumeEv`、`SetNarratorVolumeEf`、`SetMasterVolumeEf`、`LoadSoundBanksE`、`LoadSoundMappingsEv`、`RegisterGameObjsEv`、`ChangeMusicPlaylistE(PlaylistType)`、`ResetMusicPlaylistsEv`、`TerminateMusicPlaylistsEv`、`StopAllEventsEy`、`IsGameObjectPlayingEy`、`PostExternalEventE…`、`SetLanguageE…`、`CivilizationSwitchE`、`InputTypeSwitchE…` 等。
- 非 WwiseManager 区的声音相关：`CSoundEffect`（RTTI `0x1042ac14b`，另一套轻量音效壳，非 Wwise）、`CFeralVCPAudioManager`（RTTI `0x1042b89d5/9fe`，VCP 语音聊天，非对局音）、平台 sink `AkAVAudioEngineSink`（Wwise Apple 后端）；混音/DSP 全在 Wwise 二进制体（`AkMeterFX.cpp`、`AkVBAP.cpp`、`AkSink.cpp` 等字符串路径已列）。

## 九、给父线的交叉引用要点

- 五路音量「100 → RTPC」是一条指令级完整链：设置值/100 → RTPC 的 0..100 域 → bank 曲线换算 dB；**不要在复刻侧再乘一次 dB 系数**。
- `vo_volume` 就是 **Voice 音量**（不是 voice_volume），`global_volume` 是 Master。
- 启动顺序的严格性：InitSoundSystem → LoadSoundBanks → LoadSoundMappings → RegisterGameObjects → 初始事件组 → 事件/音乐管理器 → 五路音量，顺序在 `0x102f67840` 指令里固定。
- `sounds.json` 是 key→`Play_<X>` 事件名映射（53 项），游戏逻辑用 key；这条与旧规范 p1-sfx 一致。
- 监听器每帧更新用相机位置 + 朝向 + 设备缩放因子；俯仰角上下文中有 `-30.0f / 角度` 的除法，供 r52 画面/音频交叉核对镜头朝向的语义。
