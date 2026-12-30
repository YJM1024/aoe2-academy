# 音频三线逻辑一致性静态审计（music / sfx / voice）

- 审计员：r38-logic-audit/la-audio（只读静态，未启动浏览器/游戏，未改 `playback/game-ui/public/` 任何文件）。
- 口径：以「当前默认启动、无 URL 开关」为准；默认开写 ALIGNED/PARTIAL，仅显式开关后生效写 OPTIN，规范未解写 UNPROVEN，缺失写 ABSENT，部分写 PARTIAL，默认行为与规范相反或默认启用了规范标为无依据/拟合项写 CONFLICT。
- 结果：**CONFLICT 0 条**；PARTIAL 40、ABSENT 13、UNPROVEN 11、ALIGNED 8；合计 72 行。

## 1. 范围

| 线 | 规范 | 编号 | 行数 |
|---|---|---|---|
| 配乐与混音 music | `work/p1-spec/p1-music/SPEC-FINAL.md` | MUS-01..13、15..20（终版无 MUS-14 正文；旧 `SPEC.md:17` 的 MUS-14 注记已并入 MUS-U-01，仍列一行 UNPROVEN） | 20 |
| 声音触发与音效 sfx | `work/p1-spec/p1-sfx/SPEC.md`（01..20）+ `CONTINUATION.md`（21..28）+ `THIRD.md`（29..31）+ `VARIANT-ARBITRATION.md` | SFX-01..31；THIRD 头部称 29..33，32/33 无正文，各列一行 UNPROVEN | 33 |
| 语音与界面提示音 voice | `work/p1-spec/p1-voice/SPEC.md`（含 §9 终版）、`THIRD.md`、`CONTINUATION.md` | VOI-01..19 | 19 |

## 2. 被测版本哈希（实测 `shasum -a 256`）

| 文件 | sha256 |
|---|---|
| `public/app.js` | b4812c6d6bc71f0c67b65bca46e5cfedc2c2e38e36f5e74330a93776a39659bd（与基准前缀 b4812c6d6bc71f0c 一致，4387 行） |
| `public/index.html` | d4cf14ca4a59bcc517c39114319f2b1533ac3b6f5a9cfc3bfa8d855ec6b79cd7 |
| `public/audio-music.js` | 4cc450e93cae468749a3421dd8b75565d216041c7411ecdfaa64b7d339707c1e |
| `public/audio-game-music.js` | 2ed40c3e112fc2a358d777449f65aba2abac66b4e7342193140ad88ef35b6f63 |
| `public/audio-sfx.js` | 886d0f0249dec2fa764dcc9c8963c0a81581b5446875cd31e669dac3d3997117 |
| `public/audio-voice.js` | 088d3b4b614290f03e447ac0a813e5c2f99130726747fd877f8f1e3c5b501b48 |
| `public/audio-music-data.js` | 18ef0ae85dbf2071246ebf204aac29de99adf79bd61cca6b1dfd881bafc92044（1782 行） |
| `public/audio-engine.js` | 209c5500d76f1cbe6ac8502a2a5b6f2db698f9e847318aa1afe9fa85e87ba7b1 |
| `public/audio/event-variants.json` | e6a81770fe2a900668f935e6d401614e0a3a5bd90bac1ce7e1c9e23e40385910 |
| `public/audio/voice-manifest.json` | c4de3adb6dacbe92e9cc84948222eaf98c0a98c5dc4bbcec9d754da256c1c6c8 |
| `public/audio/unit-voice.json` | b5ea08f9e7e708fd13b26afc2f9b1bee4b333ee397756a82eb0d210144e6b53d |

另：`public/audio-sfx-events.js` 不存在（`ls` 确认）；R37-SFX 通知音候选只在 `work/r37/sfx/cand/audio-sfx-events.js`，未晋升、未进入默认页面（`index.html:179-183` 只加载 audio-music / audio-sfx / audio-voice / audio-game-music / app）。`work/r38/sfx-notif/` 只有 tools/snap 等中间物，无 REPORT、无已并入 public 的文件。

## 3. 分类计数

| 线 | ALIGNED | PARTIAL | ABSENT | UNPROVEN | CONFLICT | OPTIN |
|---|---|---|---|---|---|---|
| MUS（20） | 2（MUS-03、MUS-07） | 13 | 2（MUS-10、MUS-16） | 3（MUS-09、MUS-11、MUS-14） | 0 | 0 |
| SFX（33） | 3（SFX-01、SFX-02、SFX-30） | 18 | 5（SFX-09、10、24、26、27） | 7（SFX-11、13、16、18、25、32、33） | 0 | 0 |
| VOI（19） | 3（VOI-01、02、06） | 9 | 6（VOI-08、09、10、11、12、13） | 1（VOI-18） | 0 | 0 |
| 合计（72） | 8 | 40 | 13 | 11 | 0 | 0 |

计数核对：8+40+13+11=72。

## 4. 结论（逐条核实，不转述）

### 4.1 配乐 music（默认实际在放什么）

- **默认确实在放 map 单段长曲循环**：`app.js:3897-3902` 读 `?music` 与 `?gamemusic`，`ST.musicEnabled = !musicOff(musicParam) && !musicOff(q.get('gamemusic'))`，两者缺省均为 true；`index.html:182` 加载 `audio-game-music.js`，其 :434 自动 `installGameMusic()`；`audio-game-music.js:303-313` `source.loop=true, loopStart=0, loopEnd=段长 117.2519 s`。⇒ MUS-03 ALIGNED。
- **musicState 驱动条件**：`app.js:3765-3777` 的 `musicApi()/musicState()/setMusicEnabled()` 是薄封装；`musicSync()` 是空函数（:3767），`setPlaying`（:2815/2818）暂停/播/跳转只调空函数；暂停/跳转不改配乐状态、也不会进入 win/lose。`:3768-3772` 在模块未载时也把 state 写死为 `'map'`；`audio-game-music.js:364-366` 的 state() 永远返回 `state: MAP_STATE, stateVerified:true`。⇒ 「回放是否自动进入 map 状态」= 启动即视为 map 且不动；无任何状态切换器（不是只有播放/暂停切换，而是根本没有切换）。
- **8 个状态只有数据/查表，没有实现**：`audio-music.js:49-56` 存 8 个已验证 key 与 `UNNAMED_STATE_KEY=0x85ddac18`（`stateKeyForName('unknown')` 返 null，:58-62）；`audio-music-data.js:15-1331` 有 9 个状态数据（实测 children 数 map1/win5/lose3/lobby19/frontend2/unknown2/history1/no1/credits1，root 类型与 SPEC 一致）；但 `audio-game-music.js` 只读 map（:63 `stateInfo(MAP_STATE)`、:70）。`stateKeyForName(stateForMusicSwitchKey)` 无调用。⇒ MUS-01/02 PARTIAL。
- **MUS-04 转场**：数据 6 条齐（`audio-music-data.js:1332-1447`，实测长度 6，含 offsetMs ±1000、NextBar、EntryMarker、SameTime）；`audio-music.js:81-104` 有 `transitionRule()/fadeWindow()` 但 `app.js` 与 `audio-game-music.js` 均无调用（grep 0）；无淡入淡出调度。⇒ PARTIAL。
- **总线/曲线**：MUS-07 ALIGNED（`audio-game-music.js:130-166` input→4 个 GainNode（busChain 4 个 id）→destination；busChain `audio-music.js:107-111`）。MUS-17 PARTIAL：四总线静态 0 dB 与 dB_96_3（`audio-music.js:119` v*96.3）一致；global_volume 线性可算；music_volume 只取端点、Exp1 内点返 null 拒绝（`audio-music.js:131-159`，`audio-game-music.js:101-126` `ok:false 'rtpc-curve-interior-unsupported'`）；music 总线 6 条曲线中只实现 music_volume，5 条 Sc_ 旁白压低曲线未实现（`audio-music-data.js:1454-1659` 数据有）；主总线 MaxNumInstances 曲线缺（数据 master 仅 1 条）。
- **音量选项未接入**：`app.js` 无 `setOptionValue`/`setRtpc` 调用（grep 0）；`mainmenu/options/options.js`（661 行）无音量处理，Audio 页四滑杆只是画出来（:552-575 `getVal`/`slider()`，onClick :605-620 只改本地 `OS.values`，且 Audio 页项目无 `observed` 值，点击直接 `setNote('离线原型…未修改')`）；`app.js:4317-4318` 只暴露 `getMusicState()/setMusicEnabled()`，未暴露 `setRtpc/setOptionValue`。`audio-music.js:168-205` 的 OPTION_IDS/SLIDERS/VOLUME_RTPC/readSlider/writeSlider/volumeToRtpc/volumeWrites 与规范一致，`audio-game-music.js:347-351` `setOptionValue(channel,optionInt)` 走 readSlider→volumeToRtpc→setRtpc，但仅 API，无界面调用。⇒ MUS-16 ABSENT、MUS-18/19/20 PARTIAL。
- **默认 RTPC 取 100/100（0 dB 端点）是决策不是规范值**：`audio-game-music.js:49-53` 注释自述「native DEFAULT slider values are not known statically. Decision: both proven curve ENDPOINTS」；规范 MUS-20 写「参数值在运行时由玩家设置决定，静态侧只有结构与初值」，默认存值属规范 §4 第 5 项待运行期抓取（MUS-U-05 部分），目前不构成 CONFLICT，但**默认值无原版依据，需在最终验收前用运行期结果核对**。
- **MUS-08/09/11/12/13**：`audio-music.js:207-214` attenuationInfo 只返硬编码摘要（无 8 条曲线数据、无求值）；MUS-09 规范自标待验证且实现未施加 3D；MUS-11 统计项规范未解；MUS-12 数据齐（`audio-music-data.js:1762-1774` 9 个外部源事件 + missingTarget 4214459320），`audio-music.js:231` 可判，但无外部源媒体、无事件播放；MUS-13 数据里只有 base_music/base_civilization_music 两个文字名（其余 4 库名未出现）。
- **SFX-19、MUS-06**：`audio-music.js:223-229` trackEventAt（1..11 夹取、越界回退 `overflowFallback=1326021924`）数据一致，但默认无调用。

### 4.2 音效 sfx（纯规则模块，默认路径不播音效）

- **SFX 规则模块默认不播放**：`audio-sfx.js:27-33` 头注释「the module never schedules sounds by itself. The default in-game SFX behaviour stays 'no auto playback'」；`:345-358` `installSfxApi` 只暴露 `__R30_SFX__` 纯 API；`:361` 自动安装不播声。`app.js` 里没有任何 `__R30_SFX__` 引用（grep 0）。⇒ SFX-10/11 等触发相关项 ABSENT/UNPROVEN（见下）。
- **SFX-21..24 / SFX-29 / SFX-31 的代码质量**：`selectVariant`（`audio-sfx.js:196-244`）逐条按仲裁版实现：`rand15&0x7fff`、`roll=rand15%total`、`w9` 标志位仅在 `(w9&1)===0` 时重读 `itemFlag`（否则置 1）、`sum` 跨组不清零（group 后 general 共用）、命中 `item.flagByte===0` 返 code2（回退）、末态 `w9&1` 偶→2 奇→1；`templateForFlags`（:53-70）`(flags&0xa)===0` → plain 0x62d4b3ec/0x7eee6ca3，否则 0xc56602c8/0xd6736941；`Rng15`（:81-121）为 16 字状态机；`resolveEvent`（:247-300）含 wrapper gate `eventId===soundNum` 静默；`itemFlag` 默认 1（数据表无该字节，`audio-sfx.js:170-176` 注释：spec 记录「全 1 参与」）。这些属「实现存在但默认无调用者」，按 SCHEMA 写 PARTIAL（规则算法已实现，默认路径不生效）。
- **数据表与仲裁冲突但未影响默认行为**：`audio/event-variants.json` 的 `rule.note` 仍写「item +0x70 字节在指令中作为过滤（ldrb w9,[x21,#0x70]; tbz w9,#0 → skip），语义未定：可能为启用标志」——与 2026-12-26 仲裁（`VARIANT-ARBITRATION.md` §3：不得当作「偶则跳过」）相反；这是**数据文档注释不一致**，代码默认 flag=1 不跳过。应在下一轮修数据 note。
- **event-variants.json 实测**：44 事件、46 sound_num 槽、152 候选、`raw_triggers` 求和 419,313、civ_lists 全空（全部 civId=-1）→ 与 SFX-31 一致；`missing_sound_ids:[-1]`。
- **SFX-30 的「不作为」一致**：`app.js:3757-3764` 注释明说「SFX / unit voice / ambience stay interface-only: their trigger timing is not proven (p1-sfx SFX-11, MUS-U-03, MUS-U-06)」；`audio-sfx.js:337-342 UNRESOLVED` 列出未解清单；默认未用状态差分补触发。⇒ SFX-30 ALIGNED（不实现未证规则）。
- **SFX-09（CA flags 逐位）、SFX-10（触发来源字段读取）、SFX-24（多候选循环共用 RNG）、SFX-26（白名单）、SFX-27（触发入口）、SFX-19（轨道表）、SFX-20**：无实现/只清单标注，见 TSV。
- **SFX-32/33**：`THIRD.md` 头部称 SFX-29..33，正文只有 29、30、31；32/33 全文 grep 0 命中，各列 UNPROVEN「规范未解」。

### 4.3 语音与界面提示音 voice（**按钮 ClickSound 已默认接通**，与 r30 摘要「默认没有事件驱动播放」相反）

- **界面按钮音默认已接通**：`index.html:181` 以 module 加载 `/audio-voice.js`，`audio-voice.js:326` 自动 `installVoiceUI()`；`:293-323` 注册 document `click` 捕获监听（`closest('button, #menu-open')`，disabled / `aria-disabled="true"` 跳过）→ `clickSoundFor(t)` → `audio.play(cs.key, {channel: CHANNEL.buttons})`；`VoiceAudio.play`（:225-270）真建 `AudioBufferSourceNode`+`GainNode` 接 `ctx.destination` 播放（gain 默认 1）；`pointerdown/keydown` 捕获 → `audio.arm()`。prefetch 在加载时拉 `?button_select/?button_ui/?button_tab` 三 wav。
- **按「无 URL 开关」口径**，点击音是默认行为（没有 query 开关）；`?button_ui` 也不需要开关：`CLICK_SOUND_RULES`（:115-137）把 `#replay-chrome .rg-btn`（播放/暂停/速度/章节按钮）、`#speed-group button`、`#btnStats`、`#menu-open` 映射到 `?button_ui`，`.st-tab`→`?button_tab`，`.st-btn/.mm-item/#mm-close/.end-btn`→`?button_select`，其余 `<button>` 走基类缺省 `?button_select`。
- **键覆盖**：`voice-manifest.json` 53 条，实测 decoded 46、no_action 1（`button_mouseover`，正确不播）、other_bank 3（`civ_jingle/crusades/mercenaries`）、multi_source_unresolved 3（`under_attack_conversion/under_attack_animals/random_laugh`）；`button_ui/tab/select/gfx/soft` 全部 decoded。`resolveSoundKey`（:74-112）对 `?key` 先查 sound_list（via sound_list），缺表用 `fnv1Lower` 原串（fallback_name_hash），非 `?` 直接 hash（direct_event_name）。`no sound`/空 → silent（:45-52, 140-146）。⇒ VOI-01/02/06 ALIGNED。
- **与规范有差距处（PARTIAL）**：① 控件→键不是读 `widgetui/*.json` 的 `ClickSound` 字段，而是 `audio-voice.js:115-137` 的 9 条角色近似规则（自注释 "Prototype-only controls ... role-mapped"），且只用 3 种键、**缺 `?button_gfx`**；`index.html` 21 个 `<button>` 中 `.rg-check` 4 个（index.html:87-90）不在规则表、落入基类缺省 `?button_select`（原版 ReplayButtons 的 checkboxes 实际键应为 `?button_ui`，需与 widgetui 定义逐控件核）。② `MouseoverSound` 只有常量（`audio-voice.js:19` `MOUSEOVER_DEFAULT` 全文仅 1 处引用），无悬停逻辑（原版数据层也从未写该字段，但缺省存在，规范 VOI-05/07 只说明未用）。③ `button_mouseover` 在清单中为 no_action（正确），但 `installVoiceUI` 的 onClick 只覆盖 click，无 mouseover。④ 单位语音：`audio/unit-voice.json` 只是事件索引（schema r30-unit-voice/1，`status: event-index only ... not playback schedule`；unitSelection 1166 行、unitTrain 808 行），无音频、无变体、无触发；`audio-voice.js` 不读它（grep 0）。⑤ VOI-16 数据与规范统计不符：实测去重后选中 106 种事件、训练 71 种（规范 108/73）；贸易车三行（CARTF/TCART/TCARTF）选中与训练均为 `0xb9a440cb`，数据中无规范的 `0xbcd28b9f`（选中）/`0x38f68419`（训练）。⑥ VOI-03 只有根 Base.pck 层，无语言包（`zh/` 本机无）；VOI-04 可播数 46≠52（3 条 multi_source_unresolved 未解）。
- **VOI-08..13 提示音触发（ABSENT）**：`audio-voice.js` 不按事件编号分派、不拼 `?tech_researched/?age_up`、`?victory/?defeat`、不播 `Play_Taunt_*`、不处理 CA 的 9 类通知；`app.js` 也无任何声音事件调用。voice-manifest 虽含 `error/notification/tribute/age_up/tech_researched/victory/defeat` 等 decoded WAV，但**没有任何默认触发**。
- **VOI-15/17/18/19**：只有单位事件索引（无变体、无文明展开、无 63 文明）；变体抽取只在 `audio-sfx.js`（非 voice 路径），且单位语音无调用者；VOI-18 是统计项，未核（UNPROVEN）。

## 5. CONFLICT 清单

无。逐项核查后没有发现「默认行为与规范明确相反」或「默认启用了规范标为无依据/拟合/不得启用」的东西：未证的对局 SFX 触发未启用（正确）；未用 CA 的 MT19937/2D 3D 分支；默认的 100/100 RTPC 是两条**已证曲线端点**（0 dB），不是自拟合常数，但属「原版默认存值未知下的决策」，已在 §4.1 注明须运行期核对，故不记 CONFLICT。

## 6. 重点 PARTIAL / ABSENT 清单（按严重度）

| # | rule_id | 状态 | 一句话 | 依据（文件:行号） |
|---|---|---|---|---|
| 1 | MUS-01/MUS-02 | PARTIAL | 只有 map 在放；win/lose/frontend 等 8 状态只有数据和查表函数，无切换机制，musicState 恒为 'map' | `audio-game-music.js:63,364-366`；`audio-music.js:49-70,242-284`；`app.js:3767-3777` |
| 2 | MUS-04 | PARTIAL | 6 条转场只有数据和 transitionRule/fadeWindow 纯函数，默认从无调用、无淡入淡出 | `audio-music-data.js:1332-1447`；`audio-music.js:81-104` |
| 3 | MUS-16 | ABSENT | 选项→音量的统一应用/默认读取全无；app.js 无 setOptionValue/setRtpc 调用；options Audio 页只是离线原型（音频四滑杆无 observed 值，点了提示未修改） | `app.js:4317-4318`；`mainmenu/options/options.js:552-575,605-620` |
| 4 | MUS-18/19/20 | PARTIAL | 只有 OPTION_IDS/滑块纯函数与 global/music 两个 RTPC 的 GainNode；sfx/voice/narrator 三通道无节点、无写回链路；music_volume Exp1 内点直接拒绝 | `audio-music.js:131-205`；`audio-game-music.js:329-351`；`audio-music.js:168-172` |
| 5 | MUS-17 | PARTIAL | 6 条 music 总线曲线只实现 music_volume，5 条 Sc_ 旁白压低曲线未实现；默认 RTPC 100/100 是决策非规范默认值 | `audio-music-data.js:1454-1659`；`audio-game-music.js:49-53,101-126` |
| 6 | MUS-08 | PARTIAL | 全局衰减表只有硬编码 8 曲线摘要，无曲线数据/求值 | `audio-music.js:207-214` |
| 7 | SFX-10 / SFX-11 / SFX-12 | ABSENT/UNPROVEN/PARTIAL | 44 事件 152 候选数据在，`selectVariant` 规则代码在，但默认路径无任何 Event 读取或播放；无 mainSoundEvent/soundList 读取；回放 419,313 槽只是静态聚合 | `audio-sfx.js:27-33,196-244,345-361`；`app.js:3757-3764`；`audio/event-variants.json`（raw_triggers 求和 419313） |
| 8 | SFX-09 / SFX-24 / SFX-26 / SFX-27 | ABSENT | CA flags 逐位分支、多候选共用 RNG 循环、白名单分类器、实体触发入口与 flag 置位与 3D 衰减全部无实现 | `audio-sfx.js:13-25` 仅注释；无对应函数（grep） |
| 9 | VOI-08..13 | ABSENT | 提示音触发全无：无事件编号分派、无 ?age_up/?tech_researched、无 ?victory/?defeat、无骂阵/CA 通知音；WAV 在清单里但无调用 | `audio-voice.js:293-323` 只 click；`app.js` 无声音调用 |
| 10 | VOI-15/16 | PARTIAL | unit-voice.json 只是事件索引（无音频/变体/触发）；与规范统计不符：选中 106 种、训练 71 种（规范 108/73），贸易车三行事件 0xb9a440cb（规范列 0xbcd28b9f / 0x38f68419） | `audio/unit-voice.json`；实测 node 去重 |
| 11 | SFX-03 / VOI-05 / VOI-07 | PARTIAL | 控件→ClickSound 用 9 条角色近似规则、缺 ?button_gfx；21 个 button 中 rg-check 4 个落入 ?button_select 缺省；MouseoverSound 只常量无悬停 | `audio-voice.js:19,115-137`；`index.html:87-90` |
| 12 | VOI-04 | PARTIAL | 53 键可播 46（规范 52）；3 条 multi_source_unresolved（under_attack_conversion/under_attack_animals/random_laugh）本应可播未解 | `audio/voice-manifest.json`（status 统计） |
| 13 | SFX-31 | PARTIAL | event-variants.json 的 rule.note 仍写「+0x70 过滤位、偶则跳过」，与仲裁/规范终版相反；代码 itemFlag 默认 1 不跳过（正确）；表无播放接入 | `audio/event-variants.json` rule.note；`audio-sfx.js:170-176` |

## 7. 未核对说明

- **未启动浏览器/游戏**（任务禁止），所有「默认在放/默认接通」判断来自静态代码路径；未做实际发声听感验证，未验证 `audio/music` 文件存在以外的媒体可用性。
- **未核对**：`audio/music/*.flac` 34 个文件内容与 `audio-music-data.js` 的 sourceId/时长逐一映射（只看过 r33 报告与目录）；`public/audio/voice/*.wav` 的 sha256 与清单 `wavSha256` 未逐个比对；未运行 `audio-voice.js` 的 `VoiceAudio.play` 分支到实际 AudioBuffer 解码成功（仅静态读代码）。
- **规范未解项照写 UNPROVEN**：MUS-09（3D 定位位）、MUS-11（两库同号容器加载取舍 MUS-U-07）、MUS-14（旧编号，终版并入 MUS-U-01）、SFX-11（触发条件状态差分非本体规则）、SFX-13（节流/并发未解，SFX-18）、SFX-16（参考录音无归因）、SFX-18、SFX-25（985 事件表未携带，无法核）、SFX-32/33（无正文）、VOI-18（DAT 统计未核）。
- **旧摘要与实测相反处**：r30 摘要「SFX/VOICE 模块默认没有事件驱动播放」对 SFX 成立（纯规则），对 VOICE 不成立（`audio-voice.js:326` 自动安装 + document click 捕获 → 真播放）；但 VOICE 的播放仅限**界面按钮点击**，对局通知/单位语音仍未接。
- `audio-engine.js` 仍只被 `audio-test.html:84` 引用（grep 确认），主页面未接。
