# 音频（音乐 / 音效 / 语音）与事件时间线：现状、硬缺口、获取途径、验收

> 只读调研笔记，2026-12-20。范围：`playback/audio/round2/`（README、AUDIO-1TO1-LEDGER、RPC-SOUND-CAPABILITY、STATE-AUDIO-TRIGGERS、MUSIC-CANDIDATES、VERIFICATION-PATHS、analysis 三份报告）、`playback/game-ui/`（§10.19 music、app.js MUSIC_TRACKS）、`playback/reference/`（含 `audio-supplement`）、`replay-format/schema/state_schema.json`、`capture-short/short-extra-fast/decoded`。
> 本次**未启动游戏或 Capture Age**，未改任何文件（仅本文件）；Windows 侧只做了一次只读 `ssh aoe-win` 存在性检查（dir/Test-Path），未运行任何程序；未碰 `.git`。

## 0. 一句话结论

- **能播的只有「4 首配乐预览」**；音效**没有任何一条**达到「实际播放」证据级。
- **全部世界时间对齐均为近似**：参考录音对音乐内容序是可信的（4 段、约 0.1s 音频时钟），但 world↔audio 初始对齐线性 rms **10,177 ms**、最大 27,909 ms；播放器还按 0.72–0.97× **变速重采样**。
- **逐事件音效归因 0/44 被证实**：23/44 只是「候选声音在录音某处出现过」，命中率与随机对照同量级（30.9% vs 31.5%）。
- 交付口径必须保持 `PREVIEW / PARTIAL — NOT 1:1 ACCEPTED`。

## 1. 已有资产与证据（哪些能放 / 哪些只是近似）

| 资产 | 规模 / 证据 | 现在能播放？ | 性质 |
|---|---|---|---|
| 参考录音（正常速回放 + 默认 Render loopback） | 派生 full 720.772 s，48 kHz/2ch/PCM16，138,388,288 B；原始 part1 738.0 s + part2 490.0 s（重叠互相关 0.999999），派生 = 去重拼接；整体 RMS −27.32 dBFS，0 削波 | 本机有 WAV，可播 | **QA 参考**，单次采集；非「从素材重建的 1:1 音轨」，有 62.568 s 原始缺口与未知起点 |
| 4 段配乐 WAV（`round2/web/`） | A 35.3 s / B 282.0 s / C 247.742 s / D 149.672 s（合计 720.7 s），PCM16 48k/2ch；A/D 人工裁剪 + 20 ms 淡出 | **能**（已接 game-ui，默认开，`?music=0` 可关） | PREVIEW：仅音乐；A/D 截断，world→file 变速；无淡入淡出/交叉淡化 |
| 23 个样本 WAV（`work/samples_wem/`、`samples/`） | 30.5 MiB；3 个旧音乐样本、旁白、若干单位/建筑候选 | 文件可播 | 样本，不是事件播放证据；未被触发层使用 |
| 324 个候选音效模板（解码为 16k 单声道） | 44 个 state-trigger 事件 → 378 引用 / 324 不同 WEM，全解码 | **当前不可**：中间件已移 trash，本机未留存 | 一次性分析件；需重新从 Windows PCK 解码 |
| 音乐静态池 | 1,444 个立体声流式 WEM，106,976.5 s（29.72 h）：Base.1 680、Base 228、DLC 根 388、Pompeii 148；630+73+8+… 事件映射 | 需解码（Windows 侧有 vgmstream，本机无 PCK/解码器） | 离线素材，可清点可播放但未全量解码 |
| 运行时 state 触发（B1） | short-extra-fast 9,487 帧；20,883 Sprite 中 5,663 有非空 SoundEvent；**52,649 条去重触发 / 44 事件**（419,313 slot 行；main 27,776 + soundList 391,537）；2 唯一、42 多候选；覆盖 89.2% 帧 | 否（无播放实现，cue 带 `played: null`） | 「状态推断的触发时机」，不是引擎实际播放日志 |
| cue 索引 `cue-index/cues.v1.json` | 57,730 cue：damage 52,720（91.322%，timing_only）、训练候选集 3,565（6.175%）、名称 1,445（2.503%）；唯一事件→WEM 15 条（全 = master 125 僧侣训练 → `0xf81d0f86`，3.002 s） | 否 | 只有 1 个事件有唯一绑定且**未动态验证**（对应样本 pbirth.wav） |
| 参考录音音效匹配 | 324 模板全局时移匹配：121/324 最大分 ≥0.20；**23/44 事件**有候选 ≥0.20（candidate_presence_only）；16 弱存在；5 无候选匹配 | 分析结论 | 只证明「候选声音在录音出现过」，非触发命中 |
| 语音 / 环境 / UI 声 | 无任何运行时或录音归因；en/zh 单声道语音未计入；`Play_*` 名称 53 个未映射 | 否 | 硬缺口 |

- 四首曲目（audio 时钟，相对参考 WAV 样本 0）：**A** `0x2cd9895e` 46.001 s（bank `0x4dd01702` index2）audio 6.0→约 41.3 s，**只播 35.3/46 s 被切/淡出**；**B** `0x0f1dfb66` 282.0 s（`0x61a7d0be` index4）41.3→323.3 s，尾部 311–313 s 起淡出/近静音；**C** `0x095726ac` 247.74 s（同 bank）323.3→571.1 s；**D** `0x35d9fe5d` 252.005 s（同 bank）571.1→720.772 s（只录到前 149.7 s，参考结束时仍在播）。B→C、C→D 恰等于曲目时长（41.3+282.0、323.3+247.74）→ 切换由播放列表/曲长驱动；**A 为何在 35.3 s 被切、0–6.0 s 是什么，未知**（0–6 s 仅做过 Base.1/DLC/Pompeii 前缀扫描，未全曲深扫；Base.pck 228 流做了全曲深扫）。
- 语音：只有 2 个 state 唯一事件的样本（farmer seedA、僧侣 attackA）等属于单位语音类，但无一句按「说话内容/说话者」归因；旁白/播报/嘲讽 115 条 chat cue 中仅 30 条有 `Play_Taunt_11_Random` 名称线索，无 WEM 绑定。
- 环境/UI：无 state 触发、无 DAT/运行时证据；DAT `wwise_damage_sound_id` 全 0，运行时 `damageSoundEvent` 空 → damage 52,720 条全部无身份。

## 2. 音乐：为什么只是近似、误差量级、缺什么信号

**三层时钟，精度逐层崩塌：**

1. **录音样本 ↔ world**（最致命）：参考轨来自 2026-12-19 一次正常速回放（`--speed normal`，world 124…773,272 ms，9,487 帧，wall 701.7 s，`average_acceleration_ratio 1.10177`、13.519 fps、skipped 1,816）——**游戏「正常速」也不是墙钟 1:1**。对齐以「首条 Frames 消息接收时刻 = 录音首样本」为假设（**非声学标记**，recorder 首样本可能晚至 ~0.5 s）。线性拟合：speed_factor 1.083672、slope 1083.67 ms/s、**rms_residual 10,177.354 ms、max 27,908.771 ms**；局部速度中位 **1.4353**（p10 0.2688、p90 144.23）——帧消息成簇到达，接收时间不是播放时间。
2. **录音样本 ↔ audio 时间线**：16000 Hz 分析、music chroma 20 s 块 / 4 s 步长 / 0.1 s 网格 → 音乐起止精度约 ±0.1 s；逐曲波形 lag 恒定为 A −0.01、B +0.02、C +0.02、D −0.04 s。分块拼接：C 的 10 s 块跨 part1/part2 接点（约 368.6 s），已核。原始 part1 少 62.568 s 采样（738.0 s 记录 vs 应 800.568 s）；由于派生首样本来自 part1[6,653,179:]，缺口若在派生区间**只可能落在 0–6.0 s**（最多 6 s），>56.5 s 必在 sample 0 之前（主菜单/加载/回放前）。「音频秒 ≈ world 秒」在 B/C/D 段内大体成立（残差秒级），但**起点偏移按线性模型绝对值不可信**（±10 s 级）。
3. **world ↔ file 的播放器映射**：`world_to_file_s_per_s` = A 0.717745、B 0.873677、C 0.971674、D 0.93533（world 773 s → audio 720.772 s）。**rate ≠ 1 意味着预览是变速重采样，不是实时 1:1 回放**；分段起点 A 13,702.7 ms、B 62,884.5、C 385,658.1、D 640,622.1（linear 推算，置信度标 `approximate`）。换曲硬切无交叉淡化，同一轨 drift >0.05 s 且（>1.5 s 未校正或 >0.75 s）才 seek；D 到末帧后继续播 25.6 s 尾巴（未实测）。`world<13,702.7 ms` 判无音乐。

**要精确，缺的信号：**
- 已知短音 **声学标记**（回放前/后各播一个已知 WAV + `time.time_ns()`）→ 去掉「首样本=首帧消息」假设，实测录音器延迟与采样时钟漂移（预期标记点 <10 ms）。
- **逐帧发射时间戳**（现只有接收时间 `ts_utc/ts_unix_nano/t_ms`，成簇）或每帧对应的音频锚点；更多无争议锚点。
- **音乐状态/事件日志**：哪个 Music Switch/Playlist、A 被切原因、0–6 s 内容（需深扫全部 1,444 候选）、参考结束后是否还有曲目。
- **Wwise 级 PostEvent/Music 日志**（见 §3 B2），或至少游戏内音乐 tick/game object 信息。
- 完整无缺样录音（≥2 个重叠 recorder；从回放前开始录到末帧后）。
- 额外候选核验：0–6 s 对应的 Base.1/DLC/Pompeii 全曲深扫目前未做；53 个 `Play_*` 名称未映射。

## 3. 音效逐事件归因为何做不到，known options 的条件与权限

**为什么做不到（证据链断在「触发→事件→WEM→实际播放」四段）：**
- 现有触发只是**状态字段差分推断**（mainSoundEvent 在 sprite 新激活时、soundList frame 命中），不是 `PostEvent` 调用；`Frame.event` 只有 8 分支（damage、traindone、researchdone、combatnotificationsound、markettransaction、playerchat、tribute、monkconversion），**没有选择/移动/攻击/UI/音乐/环境**；`Command.move` 0 条。主表 selected 10,561 / command 7,559 / move 6,880 等只是 master 定义计数，缺逐帧触发规则。
- 事件→WEM 是**多对多**：44 个触发事件对应 324 个候选；只有 2 个事件候选唯一，其余 3–39 个；Wwise 内部 random container / switch / probability 的选择无日志；同一 WEM 被多事件共享；触发密集且声音叠加，混音中模板互相掩盖（`0x7f04111a` 单事件 10,845 命中、`0x70d91351` 94,160 slot）。
- 波形匹配**是存在性检验，不是归因**：324 模板中仅 121 个曾达到 ≥0.20；23/44 事件「候选在场」；**唯一候选 0/2 被确认**（`0x08e5b924`→`0x1558fa1b` 全局最高 0.12、局部 0/12；`0xe56615fb`→`0x3b92da70` 局部最高 0.023）。对 495 个去重触发做命中窗测试：宽阈值 30.9%、严格 7.5%，随机时间对照 31.5% / 7.9%——**同量级**。500 次圆周平移置换只有 3/44 名义 p<0.05（0xc2e97a8d p=.046、0xdbe7d932 p=.028、0x675ae12e p=.008），Bonferroni 0.05/44≈0.0011 **无一通过**；只能算弱线索。14 个候选锚点 lag 中位 +0.035 s、绝对中位 0.25 s、11/14 ≤±0.6 s、极值 −1.75/+0.55 s，但属「离预测最近」筛选、非随机对照不显著（p 0.25–0.73），不能当证实对齐。

| 方案 | 作法与前置条件 | 权限 / 成本 | 能拿到什么 | 不能证明什么 |
|---|---|---|---|---|
| **B2 PostEvent hook** | 游戏进程内截 `AK::SoundEngine::PostEvent`（或 Wwise release 日志）：需**启动游戏** + 注入（Frida / x64dbg / 自建 DLL / Wwise 日志）；静态线索：`AoE2DE_s.exe` 含 `PostEvent` 6 处、`SetRTPCValue` 6、`RegisterGameObj` 3、`Wwise` 26，**无 `AkSoundEngine*.dll`（疑静态链接）**；`CadeRemote`/`cade_api.rpc` 无声音方法 | 用户单独明确批准（当前未批）；侵入式，有崩溃/反作弊/封号风险；建议先静态 xref 定位再决定 | 实际 `PostEvent` 调用（事件 id、gameObject、wall_ns）；文档称可带到随机/switch 分支与音乐切换 | 直接 hook 只到事件级，随机容器内**具体哪条 WEM** 可能还需更深 hook/回调；给不了音量/3D/混音；非必需时不要先做 |
| **带声学标记重录**（最推荐低风险） | 正常速回放（约 10–12 min）+ 默认 Render loopback；回放前/后各播已知短 WAV（如 `round1 samples/building-towncenter-select.wav`）并记 `time.time_ns()`；新 capture 的 messages/frames 做逐帧拟合；关其它程序、两路重叠 recorder 从头到尾防丢样 | 需用户批准启动游戏/回放 + 打开 Render loopback 录音（不碰麦克风）；不改游戏 | 消掉起点假设与实测录音延迟/漂移，标记点误差预期 <10 ms；world↔audio 残差可压到 ≤1 帧(50–100 ms)；重测音乐切换 world 时刻 | 仍**不能**证明随机/switch 分支或某次触发选了哪条 WEM |
| **声波匹配 / 指纹**（离线） | 解码模板 + 参考轨，归一化互相关/谱指纹/chroma，滑窗 ±0.5 s；需模板与参考（本机目前缺模板中间件与 numpy） | 纯离线，无需权限；要重解码 | 候选「是否出现」、排序、弱时间线索；可做事件级存在性筛查 | 不能在多候选/共享模板/叠加混音里定「哪条 WEM 由哪次触发播放」；阈值对随机对照敏感，必须带置换/阴性对照 |
| **扩 B1 状态离线** | 现有 gostate/gocade 解码既有 capture；补扫 `Task.gather/depositSoundEvent`，把 master selected/command/move/created/construction/death 模板（107/94/70/72/25/3 事件）加上逐帧触发规则；查 `Frame.command` 字面量（decoded 只存计数） | 离线，无需启动游戏；需用户允许运行 gostate/gocade（此前进程有限制） | 更多触发时机/事件候选（命令、选择、建造、移动），仍 `played:null` | 非实际播放；无法补随机/音乐状态；move 命令 0 条 |
| **Wwise 日志 / 其它** | 未验证 release log 是否编译进来；静态补 53 个 `Play_*`→HIRC 映射（FNV-1/1a 对 9,443 HIRC 0 命中） | 离线；前者属运行时 | 名称→事件映射（若找到） | 名称仍未证实播放 |

## 4. RPC / 状态里「已有可用但未抽取」的字段

| 字段 | 位置 | 现状 | 可做什么 / 边界 |
|---|---|---|---|
| `Task.gatherSoundEvent`、`depositSoundEvent` | state schema 模型 49（schema 观测到 SoundEvent 类型） | **B1 未扫描** | 离线可补：「村民采集/交储」事件模板；是否在短回放非空未知 |
| `openCloseSoundEvent` | MasterBuildingEntity(21) | B1 列了 8 个字段，表里 0 条 | 已扫为空；可确认 `construction`/`openClose` 语义 |
| `SoundEvent.flags` | SoundEvent(37) `{eventId, flags, soundNum}` | 已随行导出但**无语义结论** | 可能含 3D/随机/循环类标志，值得静态对照；未证实 |
| `soundNum` | 同上 | 已导出，40 个不同值（另有 −1） | 同事件多 soundNum 是否变体/多段待查 |
| `soundList` 实际槽位数 | SoundList(38) | schema 只列 3 槽（frame0–2/event0–2），运行时 B1 读出 15,597 槽、最多同帧 16 个相同槽 | 说明可变长；循环/重复语义未验 |
| master `*SoundEvent` 定义 | MasterEntity(16) 等 | B1 统计了「定义出现次数」：selected 1,257 去重/107 事件、command 887/94、move 808/70、created 814/72、construction 313/25、death 4/3、damage 0 | 是事件模板，不是触发时刻；逐帧触发条件未解 |
| `Frame.command` | RPC `Frame` | decoded/frames.jsonl 只存 `commands` 的**整数计数**（首帧 173）；字面量需解码。仅核过 `Command.move` 0 条 | 若含攻击/移动/选择指令，可离线补触发；非音频字段 |
| `Frame.event` | RPC | 8 个分支（见 §3），无声音事件；cue 已全部解析 | 补不了任何音效触发 |
| `Frame.metrics` / `reversepatch` / `skippedtimesteps` | RPC | 已解码但未用于音频 | 可帮助时钟/卡帧分析，不含声音 |
| `messages.jsonl` 的 `ts_utc`/`ts_unix_nano`/`t_ms` | capture | 只用于首帧与线性锚点 | 接收时间成簇是误差根源；改善对齐要换信号源而非重复用 |
| `Oracle`（13 条）/`Info` | RPC | 无音频字段 | 无 |
| **不存在的字段** | 全 51 模型 + proto | 无 volume、RTPC、3D 位置/pan/pitch、随机 seed、播放列表/switch/音乐状态、播放队列、事件回调 | 这些只能靠运行时日志/hook；proto 里唯一 Sound 标识是 `Event.CombatNotificationSound` |

## 5. 哪些能离线做 / 只用 Windows 文件 / 必须运行时

**A. Mac 纯离线（不需要游戏，不需要 Windows）**
- 读账本、cue 索引（`cue-index/reader.py`，stdlib）、app 音乐预览（4 WAV 已有）；用 Python stdlib 做读取/统计。
- 本机限制（实测）：**无任何 `.pck`、无 ffmpeg/ffprobe/vgmstream、python3 无 numpy/scipy/soundfile/librosa**；只有 `gostate.exe`（Windows PE），`state-extract` 只有 Go 源码。要新增离线波形分析需装依赖（numpy 等），或走 Windows 侧。
- 可做但需先补素材/依赖：用已解码证据做报告、排序、阈值/对照复核；设计验收脚本。

**B. 只用 Windows 文件 / 既有 capture（不启动游戏、不打开 Capture Age）**
- 已确认可只读访问：`ssh aoe-win`（BatchMode 公钥，`handoff/MAC-TO-WINDOWS-SSH.md`）可读 `E:\Steam\steamapps\common\AoE2DE\wwise\*.pck`（`Base.pck` 存在；顶层 9 个 pck 匹配）、`gostate.exe`、`vgmstream-cli.exe`、`short-extra-fast/messages.jsonl`；`state-extract/bin/*.exe` 不存在（需在 Windows 用 Go 构建，源码在 `round2/state-extract/main.go`）。
- 可做：解码任意 PCK/WEM 音频；**全量 1,444 候选全曲深扫**（尤其 0–6 s）；补扫 `Task.gather/depositSoundEvent` 与 master 模板；重解码 324 模板成可复现资产；复核 `Short` 声音清单；无游戏运行的纯静态 HIRC/字符串分析（`Play_*` 名称、flags 语义）。
- 注意：运行 `gostate.exe`/`vgmstream-cli.exe` 属「运行既有工具读文件」，不启动游戏；此前用户对 gocade/gostate 进程有限制，需明确许可。写盘只发生在 Windows 临时/工作目录，不涉及本笔记。

**C. 必须运行时（启动游戏；均在 Windows，需用户明确批准）**
- **B2 PostEvent hook / Wwise 日志**：唯一能给出「实际播放了哪个事件」的路径；需调试/注入权限，当前未批。
- **带声学标记重录 + 新 capture**：获得可校准的时间锚点；需正常速回放、打开 Render loopback、录音；不碰麦克风。已有一次正常速参考录音（`audio-supplement`），但有起点假设、62.568 s 缺口、单次采集；重录可补。
- **选择/移动/攻击/UI 点击/音乐状态**：RPC 与 state 都不含这些，必须运行时采集（前录音含 13 条 Oracle 等仍无 UI 信息）。
- 权限边界：启动游戏/回放、Render loopback 录音、装依赖/ffmpeg、虚拟声卡、运行 gostate/gocade 离线提取、B2 均需用户批准；不碰麦克风、不改游戏文件/注册表/服务。当前参考录音合规：版权属权利人，仅本机内部验收/参考，不公开/再分发/商用。

## 6. 1:1 音频验收建议指标 + 现有参考够不够

**建议验收契约（分层，逐层给证据级）：**
1. **事件级列表（必须）**：每条 = `{world_ms, frame, trigger 来源, event_id, game_object/master, chosen WEM/media_id, 证据级 A/B/C}`；A=实际播放日志（B2），B=音频实证（标记+波形），C=仅状态推断。**A 级覆盖 44/44 state-trigger 事件**才可称 1:1；C 级只能标 hypothesis。重复/叠加/随机分支必须显式列出（概率/候选），不得静默取一条。
2. **时间误差容限**：声学标记点（样本级）误差 **<10 ms**；world↔audio 映射在首/末帧与标记点残差 **≤1 帧（约 50–100 ms，按 gocade 帧率口径）**；音乐切换点 ≤100 ms（0.1 s 分析网格），SFX 起点 ≤1 帧；全程单调、无负漂移；任何超限区间必须列出而非外推。当前线性 rms 10.2 s **不达标**（差两个数量级）。
3. **波形/指纹**：音乐用全曲 chroma/谱指纹（20 s 块、z≥5 之类阈值需对照校准）+ 全曲归一化相关（wave lag 作为一致性检查）；音效用解码模板的最大归一化互相关 + **阴性对照**（时间平移置换/随机窗口），报告命中率 vs 对照、p 值经多重比较校正；单候选事件要求局部与全局同时显著，不能只报「候选在场」。现 0.472 最高分、23/44 存在性**不足以**支撑触发归因。
4. **配乐连续性**：4 段顺序与时长完整（A/B/C/D 起止、淡入淡出与切点）、**无缝**（无重叠/无静默洞/无爆音；切点处短时能量与波形），A 的 35.3 s 截断需解释或复现；0–6 s、参考结束后、参考未覆盖的尾部明确标 `unknown`；循环/播放列表行为实测。
5. **覆盖与报告**：世界时间 0→末帧（773,272 ms）逐帧有音频或显式 `unknown`；44 事件逐条结论（observed/not_observed/unknown）；录音无缺样证明（≥2 标记+首末帧覆盖、采样计数闭合）；给出版本化 manifest（素材哈希、WEM 偏移/时长、参数、脚本、结果）。
6. **不通过项**：把候选存在性、名称候选、DAT 频率线索、近似 world 时间、单次录音拼接当「已验收 1:1」；把参考录音直接当交付音轨（版权 + 不确定性）；用 `played:null` 的 cue 驱动「已播放」UI。

**现有参考录音够不够？**
- **够**：4 首音乐身份/顺序/时长与「参考里确实在播」；A 被切、D 淡出的现象；23/44 事件候选在场与 324 模板存在性；阴性对照和分块拼接校验；作为后续重录的对照基线。
- **不够**：world 对齐（rms 10.2 s、候选锚点非显著）；逐事件归因（命中率≈随机、2 个唯一 0/2）；0–6 s 未识别；1,444 候选只扫了前 20 s（Base.pck 0x0e5d6876 未确认；Base.1/DLC/Pompeii 未全曲深扫）；原始缺 62.568 s；起点晚 ≤0.5 s 未消；仅一次 normal 回放（平均 1.10177×，非墙钟 1:1）；verify 3 fail（info_response_vs_manifest、baseline_info_values、capture_config_consistency）且 decode 被拒；324 模板/中间件在 Mac 未保留，需要重解码；无语音/环境/UI 通道。
- **结论**：参考录音只能作 QA 参考，**不可作为「从素材重建」的 1:1 交付**；要签 1:1，最低额外实验是「带声学标记的正常速重录 + 重做对照」（A+B1 路线），逐事件归因则另需 B2 批准。

## 7. 关键文件索引

- 账本/结论：`playback/audio/round2/README.md`、`AUDIO-1TO1-LEDGER.md`、`MUSIC-CANDIDATES.md`、`RPC-SOUND-CAPABILITY.md`、`STATE-AUDIO-TRIGGERS.md`、`VERIFICATION-PATHS.md`、`analysis/REFERENCE-AUDIO-ANALYSIS.md`、`analysis/FOLLOWUP-AUDIO-RESEARCH.md`、`analysis/AUDIO-SCHEDULE.md`、`analysis/audio-schedule-draft.json`、`analysis/evidence/`（17 文件，1.7 MB）。
- 索引/数据：`playback/audio/round2/cue-index/{FORMAT.md,cues.v1.json,reader.py}`；`STATE-AUDIO-TRIGGERS.md` 的 B1 输出（`state-audio-triggers.json` 530,233 B，raw gz 1,372,311 B）。
- 网页预览：`playback/game-ui/public/app.js:2018–2072`（MUSIC_TRACKS/musicTrackAt/musicFileTime/sync）、`playback/game-ui/README.md §10.19`、`playback/audio/round2/web/manifest.json`。
- 参考录音：`playback/reference/audio-supplement/`（README、wav/reference-normal-20261219-1106-full.wav + reference-meta.json、derived/、evidence/、capture/ref-normal-20261219-1106/、scripts/）、`playback/reference/README.md`、`playback/reference/work/`（capture 早期尝试，无音频）。
- 环境事实：本机 `capture-short/short-extra-fast/{messages.jsonl,chunks/,decoded/}` 与 `playback/reference/audio-supplement/capture/ref-normal-…/` 均为 9,487 帧、同 world 范围（124–773,272 ms）；`state_schema.json` 51 模型；`handoff/MAC-TO-WINDOWS-SSH.md`。
