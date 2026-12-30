<!-- r54:nav:start -->
# P07 §8–§9 混音路由与动态事件

> r54 金字塔篇文件 · **V06-C06** · 所属卷：[V06　声音：配乐、音效、语音与混音](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L2012–L2048（37 行） |
| 原文字节 | 12,499 |
| 本篇原文 sha256 | `53ed97891b6f4ce7d905a8600c0fb96164c5065cf9da5c770fd7a54818c843fd` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V06-C05](05-music-voice-ui.md) · 下一篇：[V06-C07](07-completeness-legacy.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L2012　8. 阶段七：混音路由、音量、空间与效果
- L2036　9. 阶段八：动态事件、回放可推导量与时间

<!-- r54:nav:end -->
<!-- r54:src:start -->
### 8. 阶段七：混音路由、音量、空间与效果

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

### 9. 阶段八：动态事件、回放可推导量与时间

| 编号 | 规则 | 依据 | 等级 |
|---|---|---|---|
| AUD-120 | 回放中「哪些声音在状态上可触发」可由回放状态直接得到的量：每个 Sprite 的 mainSoundEvent、soundList 帧位与当前动画帧、每个存活对象的 sound_event 字段（三字段）、实体位置与朝向、玩家文明、时间。短录像 9,487 帧统计出 44 个事件号（§5 AUD-48）。这回答「哪些事件可触发、事件号是什么、变体表是什么」，不回答「什么帧真的触发了」。 | p1-sfx SFX-14/31；sub/sfx §3.4 | [数据]+[未证] |
| AUD-121 | 对局内音效的触发取决于引擎内部状态机，不完全是回放可推导量：回放文件本身不含「谁在何时调用了触发入口」。旧规范已证：实体声音入口 `0x1034ce5a4` 与选择器 `0x10320cd7c` 全文本无 BL 调用者（AUD-46）；已知的是观察者/回调式结构。**「动画帧到点即播」不得写为规则。** | p1-sfx SFX-15/30；sub/sfx §五 | [未证] |
| AUD-122 | 节流/并发：事件级 instanceLimit、cooldownTime 全 0；节点级 maxInstances（AUD-35）由 Wwise 执行；DAT `cache_time` 全 300000、`play_delay` 全 0 是否被消费未证；CA 参考的「仅当前选中玩家」「MT19937」「GlobalSoundLimit」等不是原版本体依据（随机源已证自制 RNG，AUD-41）。 | sub/sfx §3.5；p1-sfx SFX-18 | [数据]+[未证] |
| AUD-123 | 原文与参考录音：现有参考录音不能支撑逐事件归因（44 事件中 23 个的候选「出现过」，命中率 30.9% 与随机平移 31.5% 同量级）。仅可作听感参考，不得作为规则依据。 | p1-sfx SFX-16 | [数据] |
| AUD-124 | 回放模式对声音有无额外开关（如「仅界面音」「静音单位语音」）未在 flow 线覆盖；属设置项与状态/时间线的交叉。 | sub/flow §七第 7 条 | [未证] |
| AUD-125 | 用户音量与设置保存：选项对象来自全局 `0x1047df000+0x10` 第一字段；读 `0x1028ebf54`/写 `0x1028ebfec`；滑杆回调在二进制无直接调用者（经表分派）；设置文件当前值未取证。 | p1-music MUS-18/19；sub/mix §七 | [引擎]+[未证] |

---

<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V06-C05](05-music-voice-ui.md) · 下一篇：[V06-C07](07-completeness-legacy.md)
<!-- r54:nav:end -->
