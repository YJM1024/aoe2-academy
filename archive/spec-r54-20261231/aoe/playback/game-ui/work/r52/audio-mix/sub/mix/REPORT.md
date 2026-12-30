# r52a-mix 报告：混音规则全量静态提取（初始化 bank + 3 个总线/衰减数据 bank）

对象：AoE2 DE macOS arm64 原版安装包内 Wwise bank（`banks_xml/*.xml`，wwiser 2025 解析，bank 版本 172）。
只做静态取证；未启动游戏、未改 public、未删任何文件。

## 一、结论摘要

1. 初始化 bank `Base__50c63a23.xml` 的混音图已全量提取：31 条总线（CAkBus）、1 条辅助总线（CAkAuxBus）、12 个 FX 共享集、3 个 AudioDevice、1 条初始化衰减表、8 个插件类型、全局音频设置（STMG）、环境衰减默认引用（ENVS → 340447432）。
2. 三条语言无关 bank（Base__0ddf6936、Pompeii__39953bd4）与初始化 bank 一共给出 13 张衰减表（7 个 ID，Pompeii 与 Base 有 5 张同 ID 同值重复），并给出 7 条挂在对象节点上的 RTPC（音乐/环境类 RanSeq 容器，ParamID=0 Volume）。
3. 每条总线、每个 FX 共享集、每张衰减表的**原始字段**都在 `results/init-full.json`、`results/attenuations.json`、`results/evidence-mix.json`；本文只列规则性结论与**未证项**。
4. 与已经落地的三条混音规则（r47/audio-mixrules）无矛盾：音量五通道 RTPC ID、旁白闪避表、Meter 9 个共享集参数均一致复核过。

## 二、总线树与静态增益

### 2.1 总线结构（完整 31+1）

根 `3803692087`（Master，输出设备 3859886410 System）之下 6 条一级总线和 1 条辅助总线：
- `30729851` campaign（下 3 条）
- `393239870` sfx（下 6 条，其中 `85412153` ambience 再下 3 条）
- `930427193` narration（下 0）
- `1534528548` vo（下 4 条）
- `1551306167` ui（下 6 条）
- `3991942870` music（下 1 条 `2222654536`，再下 3 条，其中 `2940432316` 为 MaxNumInstances=1 的独奏总线）
- AuxBus `4238406678`：父级 Master（`3803692087`），挂 RoomVerb（FX 索引 0）。**所有**发送给它的是 205 个 Base 节点 + 157 个 Pompeii 节点的 UserAuxSendVolume0 = −9 dB（其余 266/183 个 hasAux=1 的节点没有显式发送音量，走默认）。

每条总线的字段：`staticProps`（pID→值）、`parent`、`fx`（索引/共享集/旁路）、`ducks`、`recoveryTimeMs`、`fMaxDuckVolume`、`rtpcs`、`u16MaxNumInstance`、`uChannelConfig`、`hdr`、`behavior`、`positioning`、`auxParams`、`stateChunk`。`stateChunk` 全为空；`stateProps/groups` 无数据。

### 2.2 静态音量（BusVolume pID 4）

只有 7 条总线带静态 BusVolume：`3569007248` −5 dB、`2246154654` +6 dB、`2426741784` +6 dB、`3569408380` −3 dB、`1995723288` +3 dB、`756999812` +3 dB、`2206709695` +3 dB。AuxBus 静态 BusVolume −4 dB、MakeUpGain −4 dB。**杂项**：`930427193` narration 的静态属性是 pID 0（Volume，+5 dB），不是 pID 4；其余总线只有 CenterPercent 100。

### 2.3 总线 RTPC（48 条曲线，全部挂在 BusVolume pID 4 上，另 1 条挂 MaxNumInstances）

- 五通道音量映射（全部已在 r42/r43/r47 证实，本轮从 bank 再核对）：
  - global `2115185289` → 3803692087 Linear 0→−1, 100→0
  - music `1006694123` → 3991942870 Exp1 0→−1, 100→0；另 → 3356399930 Linear
  - sound `1564184899` → 393239870 Exp1（0→−1, 100→0）+ 1223178058 Linear；→ 1551306167 Exp1（0→−1, 100→0）+ 1223178058 Linear
  - voice `2295491857` → 1534528548 Exp1 + 3569007248 Linear
  - narrator `1170731527` → 930427193 Linear
- AuxBus 4238406678：RTPC 2295491857（voice）和 1564184899（sfx），两者都 ParamID 4，Additive，dB，2 点 (0,−1,Exp1)(100,0,Linear)。即旁白总线不影响 AuxBus。
- 静音/淡出类 RTPC：`2575552183` 曲线 (−96→0 Constant, 0→−0.9999841 Linear) 挂在 14 条总线（含 vo 子总线与 ambience 子树）；`3453843113` 的 Constant 段 −25→−1 挂在 music。
- `3282942556`（MaxNumInstances=53）曲线 Constant 1→1 到 500→500，挂 Master。
- 其余各总线的全部曲线在 `results/evidence-mix.json` 的 `buses[].rtpcs` 原样保留（每条带 RTPCID、参数 ID、累积方式、缩放、点数、每点 From/To/Interp）。

### 2.4 旁白闪避

`930427193` 的 `ducks`：4 条目标 `3991942870`（music）、`393239870`（sfx）、`1551306167`（ui）、`30729851`（campaign），均是 DuckVolume −15 dB、FadeOut 500 ms、FadeIn 500 ms、eFadeCurve 3（InvSCurve）、TargetProp 0；`recoveryTimeMs` 1000，`fMaxDuckVolume` −96（AuxBus 为 −96.3）。与 r47 实现一致。

### 2.5 节点级定位/衰减属性（新证据）

- `e3DPositionType`：声源节点 12779 个为 Emitter，1 个（`307053960`，CAkRanSeqCntr，属 music 子树）为 `ListenerWithAutomation`；该节点带 `uBitsPositioning=67`（覆盖父级、ListenerRelative、DirectSpeakerAssignment）、`uBits3d=74`（PositionAndOrientation、bEnableAttenuation=1、bIsLooping=1）、3D 自动化 fXRange/fYRange/fZRange 各 20，路径 20 个顶点、每段 5000 ms。
- `bHasListenerRelativeRouting=1` 的节点 Base 50 个（ActorMixer 33、Sound 12、RanSeq 5）、Pompeii 14 个（其中 12 条 3D 记录）；这些节点带 AttenuationID（pID 75）属性，Base 41 处引用分布：174285205×20、456373050×11、722337885×3、930387827×2、159455825×2、673356553×1、934608579×2。
- 所有节点共有 `ePannerType=DirectSpeakerAssignment`；`bEnableAttenuation` 在 3D 节点上为 1；无 OutputBusVolume 属性写入 bank。
- 统计文件 `results/positioning-stats.json`、`results/positioning-bits-stats.json`。

## 三、FX 共享集（12 个）

| 共享集 | 类型 | 挂载总线 | 关键参数（字段名未全证） |
|---|---|---|---|
| 48620415 | RoomVerb 7733251 | AuxBus 4238406678 | decay 6 s、HF damp 5.05、diffusion 100、stereo 50、room size 100、pre-delay 100、reverb level −37、dry level −96.3、ER −18、12 units、LFE −96.3；tk RTPC：2295491857/1564184899 两曲线 (0,−1,Exp1)(100,0) 控 ParamID 4（BusVolume） |
| 1531465071 | Parametric EQ 6881283 | 3356399930 | 3 段（100 Hz 高通 12dB/oct、1500 Hz 峰 0dB Q0.5、3500 Hz 峰 0dB Q10），输出 0 dB；2 条 RTPC：RTPCID 3703330106 → ParamID 303/203，(0,0)(−48,−0.4988) |
| 2652646462 | Compressor 7077891 | 3569007248、3569408380 | 5 floats −28, 3, 0.1, 0.1, 3 + 3 布尔；无 RTPC；字段名未证 |
| 9 个 | Meter 8454147 | 见下表 | attack .1 / hold .25 / release .25 或 .5，min −48 max 0；每集绑一个 game 参数（uGameParamID），r49 已把 9 个 Meter → RTPC 的映射证出 |
| 其余 0 个 | — | — | 12 = RoomVerb 1 + EQ 1 + Compressor 1 + Meter 9 |

Meter 挂载：1562825682→30729851；3824137899→3569007248；1332396139→2426741784；3552257263→3569408380；4270912791→4290726932；553160187→756999812/2206709695/3349501151/3821354766（四总线共用一集）；203100604→938147212；1782908757→2142855746；721991581→2940432316。

## 四、插件类型、设备、全局设置

- 插件表 8 个：Parametric EQ、Compressor、RoomVerb、Meter、System（11403271）、Communication（11534343，汇流 sink）、No Output（11862023）、Wwise Audio Input（13107202）。
- 3 个 AudioDevice：`530303819` Communication、`2317455096` No Output（空参）、`3859886410` System（12 字节参数块，含义未证）；Master 总线输出设备 = `3859886410`。
- STMG：FilterBehavior 0（Additive）、VolumeThreshold −50、maxNumVoices 50、maxNumDangerousVirtVoices 50、HSFEmphasis 0。
- StateGroup：85412153 默认过渡 3000 ms；268529915 为 1000 ms；SwitchGroup：85412153、812013758、1977672554（Civilization）、2568714709，全部 rtpcID 0，无 transition 记录。
- RTPCRamping 18 个默认值已录（见 evidence-mix 的 globalSettings）；全部 rampType 0、无自动斜坡。
- 平台标记 `Phoenix`；ENVS（环境衰减）默认引用 340447432。

## 五、衰减曲线（13 张表、7 个 ID）

- wwiser 解析：v172 为 24 个 `curveToUse` 槽 + `NumCurves` + 曲线（eScaling u8 + u16 点数）。13 张表全部 `bIsConeEnabled=0`、`bIsHeightSpreadEnabled=1`。
- 初始化表 `340447432`：8 条曲线，四对「VolumeDry dB 0→0 到 100→−1」「AuxSend 0→100 量程 0→0/100」，槽 0–7 依次指向，槽 8–23 为 −1。
- 内容表（Base 7 张，Pompeii 重复 5 张）每张 1–3 条曲线：c0 距离音量（dB，0 起 30 m 平坦后下降，在最大距离处 −1 = −96.3 dB）、c1 低通（0→75 或 100，线性/常数）、c2 扩散 Spread（0→75/100）；`curveToUse` 槽 0 与 1 同指 c0，槽 3→c1，槽 4→c2，槽 8–23 全为 −2。934608579 只有 1 条曲线（槽 0/1/2 同指）。
- 半径/最大距离：159455825=200、174285205=200、456373050=200、673356553=200、722337885=200、930387827=250、934608579=200。
- **未证**：24 槽各自对应的曲线类型（VolumeDry/AuxGameDef/AuxUserDef/LPF/HPF/HighShelf/Spread/Focus/…）是从 Wwise SDK 文档得到的候选顺序，游戏 bank 本身不携带槽名；槽 1 与槽 0 同指 c0、槽 8 起全为 −2 的含义（推测 −2 = 用工程默认）未从 bank 证实。**不得把这些解读当正式规范**，需注明为候选；正式规则只取「绕单位里的实际点名 + 实测映射」。

## 六、五通道音量与界面控件（与本轮 mix 相关的既有结论复核）

- 五通道 RTPC ID 与 FNV-1 名称映射：global 0x7e132a89、music 0x3c00eeeb、sfx 0x5d3b9143、vo 0x88d26d11、narrator 0x45c7f207；对应 5 条 RTPC（2115185289/1006694123/1564184899/2295491857/1170731527）。setter 零点地址与字段偏移见 evidence-mix 的 namesProven 注释（music +0x90、voice +0x94、narrator +0x98、sfx +0x9c、global +0x8c；均 ×100 存整型后调 0x1011591f8(rtpc, −1, 0, 4, 0)）。
- 界面滑杆：music/sfx/voice/narrator 读取 option 4/5/9/53 的整型、÷100、夹 [0,1]；写回时夹到 [0,1]、×100、截断取整、夹 [0,100]，再写 option 并调对应 setter。描述符表字节：music(4,250,0,500)、sfx(5,100,0,100)、voice(9,100,0,100)、narrator(53,100,0,100)。**未决**：music 描述符默认 250、上限 500，但滑杆回调 ÷100 后夹到 0..1 —— 250/100=2.5→夹 1.0，与「默认 50%」不符；需在 p1-music 已有证据里确认 music 选项是否存储为 0..500 的双倍刻度（若按 250 读则滑杆恒为满值）。本轮未找到直接解释，列为待证项。

## 七、未证/缺失项（必须随报告一起交付）

1. 24 槽 curveToUse 的槽名映射（见第五节）；−2 含义。
2. Compressor 参数块字段名（只知 5 float + 3 bool 的布局与值）；System 设备 12 字节参数块含义；Wwise Audio Input 插件（79314125，fGain −12 dB，动态旁白闪避触发对象）的运行时行为。
3. 3D 定位的运行期求值：原版是否按距离/听者位置实际调用了 Wwise SetPosition / AttenuationScalingFactor，本轮只拿到 bank 里的定位属性与路径，二进制里未定位到对应函数名（只找到 `WwiseSound*::SetPositionEfff` 等方法 RTTI 字符串、`GetListenerPosition`、`SetGameObjectAuxSendValues`、`GameObjectOutputBusVolume` 等 SDK 符号）。3D 自动化节点在录像回放中是否会被触发、由什么事件启动，未证。
4. 输出采样率未在 bank 或二进制常量中出现（无 48000/44100 float，无 PreferredSampleRate/AVAudioSession 字符串），无法从静态数据确定，属硬件/运行时环境。
5. 小数点音量的最终 dB 域：第 0 条曲线末点 −1 map 到 −96.3 dB 是沿用 r43/r47 的旧证据（`0x10112b72c` 附近 InvSCurve 与 dB 转换），本轮未重放该反汇编。
6. Meter 运行期 ballistics（r49 已转写状态机）与 FX DSP 求值本轮未做（不在本线范围）。
7. **已复核（2026-12-29，只读）：music 描述符「250/500」与滑杆回调的 0–100 刻度不构成矛盾，但仍不能证明滑杆默认值为 50%。**
   - 重新确认描述符记录的归属与布局：描述符表位于 `0x1046132e0`，每条 16 字节；构造函数 `0x1028f056c` 逐条复制进 20 字节结构（记录 16 字节 + 存在标志字节）。按查找函数 `0x1028f1658` 与选项读取函数 `0x1028ec36c` 的取值偏移，记录四个字段依次是「选项编号、首字段、下限、上限」。选项 4 的记录确为 (4, 250, 0, 500)，选项 5/9/53 为 (5,100,0,100)、(9,100,0,100)、(53,100,0,100)。250 与 500 确实属于音乐滑杆对应的选项 4，不是别的参数。
   - 但滑杆回调本身（音乐读 `0x103b106b0`、写 `0x103b106fc`；音效 `0x103b105d8`/`0x103b10624`）完全按 p1-music 的结论工作：读为「原始选项值 ÷ 100，夹 [0,1]」，写为「夹 [0,1] → ×100 → 截断 → 夹 [0,100] → 写选项 → 调音量设置函数」。选项写入入口 `0x1028ebfec` 会把写入值夹到描述符的「下限..上限」区间，因此选项 4 允许存 0..500；读取入口 `0x1028ebf54` 读原始值后再由滑杆回调 ÷100。若当前存值为 250，滑杆确实会显示满值（2.5 被夹到 1.0）。
   - 描述符首字段（250）是否就是「默认值」、以及游戏启动时是否用它初始化选项，本轮没有在静态代码中找到读取该字段的路径，**未证**；p1-music 的 `SPEC-FINAL.md` 也写明默认值未取（「静态已知范围 0–100、默认值未取」）。因此这条线索只能说明「若某个地方按描述符首字段把选项 4 初始化为 250，则与滑杆刻度不一致」，不能据此断言原版音乐默认音量是 50%，也不能改写滑杆回调的 ÷100 / 0–100 结论。
   - 与 p1-music 证据的一致性：一致（选项 4/5/9/53 的 0–100 整数 ↔ 0–1 浮点、写回后设音量；`r3-volume-path.json` 的 `slider_callbacks` 与 `unresolved` 条「滑杆回调无直接指针、经表分派」）；描述符表是滑杆调用链之外的选项元数据（范围与可能的初值），其首字段语义仍列为待证项。

## 八、文件清单

- `results/evidence-mix.json`（115 KB，汇总：buses/auxBus/treeByParent/fxShareSets/devices/plugins/globalSettings/envSettings/platform/attenuationTables/objectRtpcs/positioningStats/namesProven）
- `results/init-full.json`（初始化 bank 全量解析：bus/aux/fx/device/attenuation）
- `results/attenuations.json`（13 张衰减表、127 点）
- `results/object-rtpcs.json`（7 条对象 RTPC：Base 4 + Pompeii 3）
- `results/positioning-stats.json`、`results/positioning-bits-stats.json`
- `scripts/extract_init.py`、`scripts/extract_atten.py`
- 本报告 `REPORT.md`

## 九、完整性与核对

| 检查 | 数值 | 结论 |
|---|---|---|
| init bank CAkBus | 31 | 全部计入 buses |
| init bank CAkAuxBus | 1 | auxBus |
| init bank CAkFxShareSet | 12 | fxShareSets（Meter 9 + RoomVerb + Compressor + EQ） |
| init bank CAkAudioDevice | 3 | devices |
| init bank CAkAttenuation | 1 | attenuationTables 首张 |
| 全部 CAkAttenuation | 13 | 1 + 7 + 5 |
| init RTPC 对象 | 53 | 49 总线 + 2 AuxBus + 2 EQ 共享集 |
| 对象 RTPC（RanSeq） | 7 | Base 4 + Pompeii 3，见 object-rtpcs.json |
| 图形点总数 | 254 | 108（init）+ 127（衰减）+ 5（MusicTrack 淡出，Base__61a7d0be）+ 其他在别线 |
| 总线树覆盖 | 31+1 | 见 2.1 |
| 插件类型 | 8 | 4 个带 pParamBlock 或已知，4 个无参数 |
| StateGroup/SwitchGroup | 2 / 4 | 均无 transition 规则 |

### 自测（静态）

- `extract_init.py` 重新运行成功，计数与 HIRC 清单一致（31/1/12/3/1）。
- `evidence-mix.json` JSON 校验通过（`json.load` 成功），每条总线带 depth（0..3）。
- 对 13 张衰减表做 `NumCurves == len(curves)` 逐张核对：通过；curveToUse 非负值均 < NumCurves：通过。
- 与 r47/audio-mixrules 的已实现值核对：音乐总线 6 条 RTPC、旁白 ducks 4 条、Meter 共享集 9 个 → 一致。
