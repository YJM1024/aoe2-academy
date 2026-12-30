# 音乐·音效·语音与界面提示 · 逻辑一致性核对（R39 基线重定位）

- 口径：以当前正式默认（无 URL 开关）为准；ALIGNED/PARTIAL 默认生效，OPTIN 仅显式开关，ABSENT 缺失，CONFLICT 默认与规范相反或启用拟合项，UNPROVEN 规范未解/静态不可判。
- 方法：只读静态核对；未改 `public/`，未启动浏览器或游戏。
- 规则来源：`work/p1-spec/p1-music/`、`work/p1-spec/p1-sfx/`、`work/p1-spec/p1-voice/`。

## 统计

| 一致 | 部分 | 未实现 | 冲突 | 未证 | 仅开关 | 合计 |
|---:|---:|---:|---:|---:|---:|---:|
| 8 | 43 | 10 | 0 | 11 | 0 | 72 |

## 未实现（10 条）

| 编号 | 规范陈述 | 实现位置 | 差距/未解 |
|---|---|---|---|
| MUS-10 | 文明选择界面音：另有普通开关容器 888132654（开关组 Civilization，默认 RANDOM，64 候选），由 Play_Civilization_Jingle 触发，不属对局配乐 | 未找到 | 未实现该容器；规范注明不属对局配乐 |
| MUS-16 | 统一应用函数 0x102f6739c 依次读四个选项 ÷100 后调用四个音量设置函数；滑杆写回与设置生效两条路径写同一全局参数 | 未找到 | 统一应用与选项读取均无默认调用；音量不可在界面调节 |
| SFX-09 | CA flags 逐位（1=3D 带角度、2=静态 2D、4=文明切换、8=跳过入口检查）+ 距离门/线性音量（CA 参考，本体逐位未解） | 未找到 | CA 参考口径未实现；本体语义未解，不得据 CA 补 |
| SFX-10 | 对局音效两类触发来源：Sprite.mainSoundEvent 与 soundList.frame0..2→eventN；对象 sound_event 字段 | 未找到 | 无触发来源读取；无播放 |
| SFX-24 | 变体抽取与多候选循环共用同一个全局 RNG | 未找到 | 无调用；无多候选循环实现 |
| SFX-26 | 事件号白名单分类器 0x102b0516c；44 个短录像事件全返回 0 | 未找到 | 白名单未实现（且 44 事件均不命中） |
| SFX-27 | 实体触发入口 0x1034ce5a4 流程与局部 flag 置位（'F' 置 bit0、白名单置 bit2、w20!=0 置 bit3） | 未找到 | 未实现（触发入口本身无调用点，规范未证） |
| VOI-08 | 全程序 100 处按键发声调用，93 固定键（24 种），7 动态键 | 未找到 | 未实现（对局提示音触发全无） |
| VOI-11 | 胜负提示音按条件在 ?victory 与 ?defeat 间选键 | 未找到 | 未实现（条件字段语义未确认） |
| VOI-12 | 骂阵与随机笑声由格式化串 Play_%sTaunt_%02d 拼出；en 包 105 个骂阵事件 | 未找到 | 未实现（%s 前缀含义未解；无中文语音层） |

## 部分实现（43 条）

| 编号 | 规范陈述 | 实现位置 | 差距/未解 |
|---|---|---|---|
| MUS-01 | 音乐由名为 music 的开关组按状态选曲：九个状态分支，状态名取 FNV-1 小写；八个可确认 key，第九个为未反查名的状态常量 | public/audio-music.js:39-70;public/audio-music-data.js:15-1331;public/audio-game-music.js:45,62-98 | 只实现了 map 的选曲；其余 8 状态只有数据与查表函数，无任何切换调用 |
| MUS-02 | 每个状态一个播放列表：map 连续顺序 1 段；win 步进随机 5 段；lose 3 段；lobby 连续随机+洗牌 19 段；frontend 与未知状态 2 段；History/NO/CREDITS 各 1 段 | public/audio-music-data.js:15-1331;public/audio-music.js:242-284;public/audio-game-music.js:62-98 | 非 map 状态不可播；pickPlaylistItems 等权才可算，权重不等返回 null |
| MUS-04 | 六条转场：默认 2000ms 线性、源 +1000/目标 −1000；frontend→map、未知→map 源 3000/目标 2000 对齐下一小节；map→frontend 2000/2000；map→map 0m | public/audio-music.js:81-104;public/audio-music-data.js:1332-1447 | 转场只有数据与查表，默认路径不执行任何转场 |
| MUS-05 | base_music 8 个事件：4 个直接对状态容器播放/恢复/停止/暂停，另 4 个指向独立声音与随机容器 | public/audio-music-data.js:1712-1745;public/audio-music.js:216-221 | 事件表仅数据；无事件驱动。恢复/暂停对象与总线同号未解（MUS-U-04） |
| MUS-06 | 本体常量表 0x10461cdf4 11 项事件号（7、8 同号），索引夹到 1..11，越界回落 0x4f097d24；表性质与触发时机未证实 | public/audio-music.js:223-229;public/audio-music-data.js:1746-1761 | 规范语义未证（MUS-U）；代码只做查表，无触发 |
| MUS-08 | 全局衰减表 340447432：8 条两点线性曲线；参数曲线值域与纵轴换算未在本体找到验证点 | public/audio-music.js:207-214 | 仅元数据常量，无衰减表数据与换算；对局配乐默认不施加衰减 |
| MUS-12 | 11 项轨道表的 10 个不同事件全在 Base_SFX；9 个是外部源（无音频数据）、1 个目标缺失；要发声须另取运行期数据 | public/audio-music-data.js:1762-1774;public/audio-music.js:231-234 | 数据登记完整但无外部源数据；未作为发声依据（正确），也无事件可播 |
| MUS-13 | bank 名 FNV-1 反查：61a7d0be=base_music、4dd01702=base_civilization_music、50c63a23=init、0ddf6936=base_sfx、1dfb86e3= | public/audio-music-data.js:10,19,729 | 仅覆盖 2/6 个名字，其余未在实现数据出现 |
| MUS-15 | 播放列表语义：Loop 0=无限、1=一次；根 Loop 均 0、叶段 1；Continuous 整组播、Step 每次一个；Shuffle 播完前不重复；AvoidRepeat 为间隔数 | public/audio-music.js:242-284;public/audio-music-data.js:726-793 | 仅 map 一段循环语义落地；洗牌/避免重复/步进只有辅助函数（非等权返回 null） |
| MUS-17 | 音乐链静态 BusVolume 均 0 dB；global_volume 0→−1、100→0 线性；音乐总线 6 条曲线（music_volume 0→−1 Exp1、100→0）eScaling dB_96_3 | public/audio-game-music.js:101-166;public/audio-music.js:119-166;public/audio-music-data.js:1454-1659 | 默认 music=100/global=100 → 0 dB 端点；内点拒绝；音效分支/旁白曲线未实现 |
| MUS-18 | 音频选项按编号存取：4=音乐、5=音效、9=人声、53=旁白；读取/写入函数地址见规范；界面定义 Audio 页四个 Slider | public/audio-music.js:168-172;public/audio-music-data.js:1660-1708;public/mainmenu/options/options.js:552-575 | 选项编号数据在，存取与生效路径全无；页面滑杆为离线原型 |
| MUS-19 | 滑杆存值 0–100 整数；读取 ÷100 夹 [0,1]；写入夹 [0,1]→×100→整数→夹 [0,100]→写回选项→立即调对应音量设置函数 | public/audio-music.js:175-198;public/audio-game-music.js:347-351 | 纯函数与单通道 API 存在，默认无滑杆写回链路 |
| MUS-20 | 五个音量设置函数（总/音乐/音效/人声/旁白）按 0–1 ×100 写 Wwise 全局参数 | public/audio-game-music.js:329-351,416-422;public/audio-music.js:200-205;public/audio-music-data.js:1660-1708 | 五设置中只有 2 路有实际增益节点；其余仅数据 |
| SFX-03 | 界面控件 ClickSound 引用写法 ?<键名>；no sound 表示静音 | public/audio-voice.js:45-52,115-138;public/index.html:79-171 | 控件映射是原型角色映射；未读 widgetui 定义；button_gfx 未映射 |
| SFX-04 | Wwise 声音库结构足以把事件解析到唯一模板（Base_SFX 15164 对象、53 界面事件 50 可播） | public/audio/voice-manifest.json;public/audio/voice/*.wav | 7/53 非可播；multi_source_unresolved 3 条为未解（可播事件却缺候选） |
| SFX-05 | DAT sound_list 930 张变体表，每表给出文件名、权重、文明（total_probability 全 100、play_delay 0、cache_time 300000） | public/audio/event-variants.json;public/audio-sfx.js:127-165,196-244 | 只载 44 事件 46 表，不是 930 张；无 play_delay/cache_time 字段 |
| SFX-06 | 变体按权重抽取、优先匹配文明、两轮回落（CA 参考，后被 SFX-21/23 修订） | public/audio-sfx.js:196-244 | CA 口径已被修订；文明分组语义未证；默认无播放 |
| SFX-07 | 本体与 CA 共用模板事件与外部源（CA 0x62d4b3ec/0x5c267470；本体常量 0x461cc24、0x461cc7c） | public/audio-sfx.js:53-64 | 仅常量，无外部源加载/PostEvent 投递 |
| SFX-08 | SoundEvent 三字段：eventId(u32)、flags(u8)、soundNum(i32) | public/audio-sfx.js:247-300;public/audio/event-variants.json | 纯函数支持；无回放状态读取 |
| SFX-12 | 一次触发只选一个变体，不在同一时刻把候选集全播 | public/audio-sfx.js:196-244 | 算法在（纯函数）；默认无播放路径 |
| SFX-14 | 可由回放状态直接得到的量：每个 Sprite 的 mainSoundEvent/soundList 帧位、对象 sound_event、位置朝向、文明、时间 | public/audio/event-variants.json | 未接回放状态；只有静态事件聚合表 |
| SFX-15 | 依赖玩家/界面操作的声音：选中音、界面点击音、城镇钟、胜负通知；CA 四类可限「仅当前选中玩家」（CA 参考） | public/audio-voice.js:293-322;public/index.html:179-183 | 仅界面点击与四类事件提示；选中音/城镇钟/胜负/聊天等未实现 |
| SFX-17 | 随机数来源与调用时机（CA 用 MT19937 全局流；本体未解） | public/audio-sfx.js:81-121 | 种子/重置未解；无默认调用 |
| SFX-19 | 11 项「轨道→Wwise 事件」表语义未定（0x10461cdf4，索引夹 1..11，越界 0x4f097d24） | public/audio-music.js:223-229;public/audio-music-data.js:1746-1761 | 仅查表函数；语义未解（SFX-19） |
| SFX-20 | 界面/通知类事件中 civ_jingle、crusades、mercenaries 落在音乐 bank 0x4dd01702 | public/audio/voice-manifest.json | 只做清单标注，无播放 |
| SFX-21 | 变体抽取 0x10320cbb0：一次 rand15 % total_probability；先组后通用、累计不清零；roll<累计和命中；+0x70 不跳过；flag0→回退 | public/audio-sfx.js:196-244 | 算法一致但无默认调用（无播放） |
| SFX-22 | 模板按 (flags & 0xa)：0→0x62d4b3ec/0x7eee6ca3；非 0→0xc56602c8/0xd6736941（语义未定） | public/audio-sfx.js:53-70 | 仅规则函数；语义未定、无调用 |
| SFX-23 | 本体自研 16 字 RNG 0x102864728，每调用返回 15 位（非 MT19937） | public/audio-sfx.js:81-121 | 无种子；无默认调用 |
| SFX-28 | 回放可推导量清单与不可推导量（触发时刻、节流并发、RNG 种子、视野/2D、对象字段、soundNum=-1 回退） | public/audio-sfx.js:331-342 | 边界文档一致；无触发实现 |
| SFX-29 | 两比特开关=结构+0x10 的 flags 字；bit1 无置位者；0x5c267470 非选择器产物（对象选中音字段默认事件号）；flags 与状态字段是否等价未证 | public/audio-sfx.js:13-25,53-70 | 等价性未证；无默认调用 |
| SFX-31 | 回放可推导量可执行数据表 data/event-variants.json（44 事件、46 槽、152 候选；rand15%total，roll<累计和；两轮不中失败） | public/audio/event-variants.json;public/audio-sfx.js:318-328,331-336 | 数据 rule.note 与仲裁冲突（应改）；表未接入播放 |
| VOI-03 | 界面/提示音事件集中在根 Base.pck 第 0 号 bank；语言语音另在语言层 | public/audio/voice-manifest.json;public/audio/unit-voice.json;public/audio/voice/*.wav | 单位语音（语言层）无媒体、无播放 |
| VOI-04 | 53 键 52 可播、button_mouseover 仅事件壳（动作数 0） | public/audio/voice-manifest.json | 3 条 multi_source_unresolved 本应可播却未解，可播数 46≠52 |
| VOI-05 | 控件基类 ClickSound/MouseoverSound 两字段，缺省 ?button_select / ?button_mouseover | public/audio-voice.js:18-20,45-52,135-146 | 悬停字段/悬停音未实现（虽数据层未写 MouseoverSound） |
| VOI-07 | 实际界面数据只用 5 种 ClickSound（?button_ui 117、?button_tab 73、?button_gfx 65、?button_select 22、no sound 7）；MouseoverSo | public/audio-voice.js:115-138 | 缺 ?button_gfx 这一种值的映射；控件是角色近似映射 |
| VOI-09 | 对局事件分发函数 0x102ca3c24 按事件编号 1..169，含 43 处发声（15 种键） | public/audio-sfx-events.js:37-90;public/index.html:181 | 仅两类事件；43 处发声未接全；进贡收发角色语义未证 |
| VOI-10 | 科技与升时代共用触发点：按条件在 ?tech_researched 与 ?age_up 间选键 | public/audio-sfx-events.js:37-61 | 仅前向播放且事件来自日志增量；其余科技类提示未接；数值标识语义待证 |
| VOI-13 | CA 参考的事件→声音分支：聊天/骂阵、战报通知、转化、训练完成、科技完成、奇观三态、间谍、世界结束、城镇警钟 | public/audio-sfx-events.js:48-61;public/index.html:181 | CA 所列十余分支仅 3-4 支有实现；触发仅前向播放 |
| VOI-14 | 单位受伤/死亡语音字段几乎全为 0（dying 190 行 3 事件、damage 全 0） | public/audio/unit-voice.json | 未按数据建模（无 dying/damage 索引）；可播性待证 |
| VOI-15 | 单位语音由 DAT 单位行字段指向声音条目，条目内是变体列表（wwise_selection/train/dying/damage_sound_id；条目含 probability/civilization） | public/audio/unit-voice.json;public/audio-sfx.js:196-244 | 只有事件索引；无变体、无媒体、无触发 |
| VOI-16 | 选中 108 种事件、训练 73 种；109 种中仅贸易车事件（0xbcd28b9f 选中 / 0x38f68419 训练）只在 Pompeii.pck | public/audio/unit-voice.json;public/audio/voice-manifest.json | 与规范统计不符（106/71 vs 108/73；贸易车事件号不同）；未在清单覆盖 |
| VOI-17 | CA 的两轮文明过滤 + 百分比加权 + MT19937 变体抽取（CA 参考；已被 THIRD/仲裁修订） | public/audio-sfx.js:196-244 | 单位语音无变体抽取；默认无播放 |
| VOI-19 | 同一声音声明在 63 个文明行重复展开；读取 DAT 须按文明展开，不能只取 civs[0] | public/audio/unit-voice.json | 未按文明展开；无文明维度 |

## 未证（规范未解或静态不可判）（11 条）

| 编号 | 规范陈述 | 实现位置 | 差距/未解 |
|---|---|---|---|
| MUS-09 | 两个音乐声音对象 565628648、595136707 定位位为 3（启用 3D），全局仅一张衰减表；是否使用未证 | 未找到 | 规范未解；按规范不得自造定位/衰减 |
| MUS-11 | 数据规模：base_music 197 对象（含 1 状态容器）、base_civilization_music 458 对象、init 31 总线等；两库同号状态容器加载取舍未解 | public/audio-music-data.js:15-1331 | 规范未解（MUS-U-07）；统计项无实现要求 |
| MUS-14 | 旧编号：状态切换函数与状态常量表（0x103203fd0/0x103208c80）无直接调用者，调用点与时机未找到 | 未找到 | spec 终版已并入未解项 MUS-U-01；无切换实现 |
| SFX-11 | 短录像 44 事件号、419,313 槽、去重 52,649；触发条件只是状态差分推断，非本体规则 | public/audio/event-variants.json;public/audio-sfx.js:337-342 | 规范未解（触发时刻）；数据仅在表中备查 |
| SFX-13 | 同一事件号可在不同动画帧重复触发；无显式限频字段；缓存/节流未解 | 未找到 | 规范未解；实现未引入自造限流 |
| SFX-16 | 现有参考录音不能支撑逐事件归因（44 事件无一通过多重比较） | 未找到 | 非实现规则；规范未解 |
| SFX-18 | 节流与并发限制在游戏本体中未定位（cache_time 全 300000、play_at_update_count 未解析） | 未找到 | 规范未解；无播放故无限流 |
| SFX-25 | 本机 Base.pck 985 条 Event：0x62d4b3ec、0x5c267470、0xc56602c8 在表，0xd6736941 不在 | 未找到 | 无事件表数据可核；非行为规则 |
| SFX-32 | 规范未解：THIRD.md 头部称新增 SFX-29..33，但正文仅 29、30、31 有定义，32/33 无正文 | 未找到 | spec 未定义，无法核对 |
| SFX-33 | 规范未解：同上，THIRD.md 声称的 29..33 中 33 无正文定义 | 未找到 | 空编号，无规则可核 |
| VOI-18 | 930 条声音条目 total_probability 全 100、play_delay 全 0、cache_time 全 300000；2258 组中 69 组权重和≠100；空条目 491 | 未找到 | 规范数据统计，未核对（非实现行为） |

## 零风险（一致）清单（8 条）

MUS-03、MUS-07、SFX-01、SFX-02、SFX-30、VOI-01、VOI-02、VOI-06

## 本轮改判说明（R38 → R39 正式默认 `b666a33d`）

- **SFX-15 → PARTIAL**：界面按钮点击音已默认接通；R38 接入 audio-sfx-events.js（index.html:181）：升时代/科技完成/他方通知/进贡提示音默认开（?notifsfx=0 可关），限前向播放推进。
- **VOI-09 → PARTIAL**：R38-SFX-EVENTS：默认接入事件 100（科技/升时代/通知）与事件 7（进贡）两类分流，其余 1..169 事件未接；分发基于 ST.logs 增量而非引擎事件表。
- **VOI-10 → PARTIAL**：audio-sfx-events.js isAgeTech(101..103) 按引擎谓词在 ?age_up 与 ?tech_researched 间选键（ch7），默认开；非本地玩家走 ?notification(ch9)。
- **VOI-13 → PARTIAL**：默认已触发：升时代/科技完成（本地）、他方科技通知、进贡；聊天/骂阵/转化/训练完成/奇观/间谍/世界结束/警钟未实现。

全部 351 条逐行台账见 `tracks/*.tsv`；汇总见 `results/ledger-summary.md`、`FINDINGS.md`；主报告见 `LOGIC-ACCEPTANCE-R39.md`。
