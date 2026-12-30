# R42-AUDIO 报告：音量曲线与总线图、三条多来源语音

日期：2026-12-28。目录：`playback/game-ui/work/r42/audio/`。基线：`playback/game-ui/public/`（R41 晋升后默认，未改动）。性质：内部文档（给 Lead、合并线与下一轮）。只读游戏安装与 `public/`；不改 `public/`、不碰 `.git`、不启动原版游戏。

## 一、结论

本轮把三条语音方向里能从游戏自带资源静态定下来的部分全部取齐了，没有把任何未证的东西写进正式版本，也没有提出需要默认开启的改动。

- **MUS-17（音量曲线）**：音乐音量曲线的指数段内点仍没有原版计算公式，页面继续拒绝计算内点，不引入近似。
- **MUS-20（五路音量到总线）**：五路音量各自作用在哪些总线上、哪些是线性哪些是指数，已逐条查清；初始化声音库里五路音量的初始值也直接读到了，全部是 100。页面目前对音效、人声、旁白三路只记录数值、不接总线增益，本轮建议维持不变（理由见第四节）。
- **VOI-04（三条多来源语音）**：三条语音共 12 个候选音频已全部从游戏资源解出，文件完整，且已逐条确认各自走哪条总线；把它们接成「随机选一个播放」属于新行为，本轮只交证据与接入方案，不改正式版本。

## 二、MUS-17：指数曲线内点的取证状态

| 项目 | 内容 |
|---|---|
| 需要的规则 | `music_volume` 曲线 0→−1 一段为 Exp1，百分比在两端点之间的取值需要原版内核的插值公式 |
| 现有实现 | `public/audio-music.js` 的 `evalRtpPoints` 对 Exp1 内点返回 `value:null, exact:false`；`audio-game-music.js` 的 `setRtpc` 对音乐内点返回 `applied:false, reason:'rtpc-curve-interior-unsupported'`，参数值照常记录 |
| 本轮尝试 | ① 网络公开资料：Audiokinetic 官方只给出曲线类型的枚举与名称，未公开计算公式（[AkEnums.h](https://www.audiokinetic.com/zh/public-library/2025.1.10_9233/?source=SDK&id=AkEnums.h#1)、[AkTypes.h](https://www.audiokinetic.com/zh/public-library/2023.1.19_8928/?source=SDK&id=AkTypes.h#2)）；② 开源解析器 wwiser 的渲染器用多项式近似 Exp1，属第三方仿真，不能作原版依据；③ 游戏主程序（89 MB arm64）按 wwiser 系数做浮点字节搜索，无命中；其中有 Wwise 2025.1.6 的源码路径字符串，但没有曲线函数符号 |
| 结论 | 仍为「未证」。维持拒绝内点，不用近似 |
| 后续取证 | 两条可走的路：运行期在原版程序里截获曲线求值结果（同一参数值下逐点取总线增益），或对主程序里处理初始化声音库曲线表的代码做定向反汇编 |

已证端点：0 → −1（经 dB_96_3 换算 −96.3 dB），100 → 0 dB，线性段按两点线性插值计算。

## 三、MUS-20：五路音量对应的总线曲线（新证据）

### 3.1 五路音量的全局参数初始值

从初始化声音库（`0x50c63a23`，v172）的参数表直接读出，五个音量参数的初始值都是 **100**：

| 通道 | 参数 ID | 初始值 |
|---|---|---|
| 总音量 global | 2115185289 | 100 |
| 音乐 music | 1006694123 | 100 |
| 音效 sound | 1564184899 | 100 |
| 人声 voice | 2295491857 | 100 |
| 旁白 narrator | 1170731527 | 100 |

结果文件：`results/init-rtpc-defaults.json`（脚本 `scripts/init_rtpc_defaults.py`）。此前页面把默认值取 100 是「取已证 0 dB 端点」的决定；现在有了资源出处，与该决定一致。

### 3.2 每条曲线挂在哪条总线上

从初始化声音库的 31 条总线逐条扫描，按参数 ID 匹配（结果 `results/volume-bus-channels.json`，由 `results/init-bus-graph.json` 导出）：

| 通道 | 作用的总线（父总线） | 曲线形状 | 静态偏移 |
|---|---|---|---|
| global | 3803692087 主总线（根） | 0→−1 线性，100→0 | 无 |
| music | 3991942870 音乐（主总线） | 0→−1 **Exp1**，100→0 线性 | 无 |
| music | 3356399930（30729851） | 0→−1 线性，100→0 | 无 |
| sound | 393239870 音效（主总线） | 0→−1 **Exp1**，100→0 线性 | 无 |
| sound | 1551306167 界面（主总线） | 0→**−0.999** **Exp1**，100→0 线性 | 无 |
| sound | 1223178058（30729851） | 0→−1 线性，100→0 | 无 |
| voice | 1534528548 人声（主总线） | 0→−1 **Exp1**，100→0 线性 | 无 |
| voice | 3569007248（30729851） | 0→−1 线性，100→0 | −5 dB |
| narrator | 930427193 旁白（主总线） | 0→−1 线性，100→0 | +5 dB |

要点：

1. **音效音量同时作用于音效总线与界面总线**，两处曲线终点不同（音效 −1，界面 −0.999），并且都要经过主总线的总音量。此前页面只认「音效一条曲线」是不完整的。
2. **人声音量作用于人声总线**，其父总线是主总线。
3. **旁白音量的曲线是线性的**，此前页面的统一判断（非全局参数一律不接图）对它过于保守；但旁白音量的接口目前没有播放对象接到它，接入与否见第四节。
4. 30729851 分支是主总线的直接子总线，它下面有三条子总线（1223178058、3356399930、3569007248），分别带音效、音乐、人声的线性曲线；其中 3569007248 另有 −5 dB 静态偏移，另两条没有静态偏移。这些曲线与主总线上的相应曲线级联。另在音效总线的其它子总线上有一处 +3 dB 静态偏移（1995723288），与规范 MUS-17 列出的静态偏移一致。

### 3.3 本轮不改正式版本的理由

- 页面里实际发声的只有音乐（走音乐链路的四段增益节点）和语音/界面提示音（`audio-voice.js`，直接接输出）。音乐链路已按 MUS-17 实现，本轮证据不改变它。
- 音效与人声的音量曲线都是 Exp1，内点不能算，能算的只有端点；在端点（100）时增益为 1，与现状相同。若只接端点，就是把「只记录」改成「两者等价」，没有可观察收益；若接内点，就必须先解决 MUS-17。
- 旁白音量曲线为线性，但页面没有接到旁白总线的播放对象（旁白音轨尚未实现，MUS-U 相关），现在给它挂一个无源增益节点只会增加空节点。
- 结论：本轮把五路映射与初始值作为证据交付，不改 `audio-game-music.js`、`audio-volume.js` 的现有行为；等 MUS-17 解决或旁白/音效播放落地时，按上表一次性接入。

## 四、VOI-04：三条多来源语音的候选与总线

规范 VOI-04 原文（`work/p1-spec/p1-voice/SPEC.md:63`）：名称映射表 53 项中 52 项可播，`button_mouseover` 只有事件壳。此前 manifest 把三条语音标为 `multi_source_unresolved`，页面遇到它们返回 `unresolved`，不发声。

### 4.1 依据（游戏资源，已证）

三条事件在根声音库 `Base.pck` 的第 0 号 bank（`0x0ddf6936`）里各指向一个「随机容器」（Wwise Random/Sequence Container）：

| 语音键 | 事件名 | 事件 ID | 容器 ID | 子项数 | 模式 | 循环次数 | 权重选项 |
|---|---|---|---|---|---|---|---|
| under_attack_conversion | Play_Monk_Attacking | 0x65ecb772 | 1803405 | 2 | Random / Normal | 1 | `_bIsUsingWeight=0`（不使用权重） |
| under_attack_animals | Play_Animal_Attack | 0x7d9a2865 | 796235772 | 4 | Random / Normal | 1 | 同上 |
| random_laugh | Play_Taunt_11_Random | 0x488fdce7 | 541720857 | 6 | Random / Normal | 1 | 同上 |

容器字段（XML 原文）：`eMode=0 [Random]`、`eRandomMode=0 [Normal]`、`_bIsUsingWeight=0`、`sLoopCount=1`、`bResetPlayListAtEachPlay=1`、`bIsContinuous=0`、`bIsGlobal=1`；`fTransitionTime=1000.0` 为容器层的默认值（本轮未解释其对单次播放的影响，记为边界）。容器下的子项以 `ulChildID` 列出，未列权重值；「不使用权重」即各子项等概率。

每个子项是一个独立的声音对象（CAkSound），各带一个媒体文件；12 个子项的媒体全部从 `Base.pck` 解出，转成 16 位 PCM WAV，放在 `cand/audio/voice/`，SHA-256 与字节数记录在 `results/voice-multi-decode.json`。逐文件复核通过（12/12）。

### 4.2 候选明细与所走总线

结果文件 `cand/audio/voice-multi-candidates.json`（由 `voice-multi-decode.json` 与 `voice-routing-all.json` 合并）：

| 语音键 | 候选数 | 声音对象 | 时长（秒） | 总线链 | 总线 |
|---|---|---|---|---|---|
| under_attack_conversion | 2 | 0x0eaccdb6、0x26cf1b77 | 2.668、2.649 | 容器→ActorMixer 633048523→3821354766→1551306167(界面)→3803692087(主) | **3821354766** |
| under_attack_animals | 4 | 0x091c2738、0x10ebfd5b、0x1a669232、0x311274a4 | 4.0（均） | 同上 | **3821354766** |
| random_laugh | 6 | 0x03098e0d、0x06539203、0x08959eaa、0x0b8f482d、0x2cf9eec0、0x3908f393 | 3.605～4.989 | 容器→ActorMixer 79931604→4290726932→1534528548(人声)→3803692087(主) | **4290726932** |

完整的总线回溯（53 个语音键、58 个声音对象、12728 个节点）在 `results/voice-routing-all.json`（脚本 `scripts/routing_all.py`）。其中：

- 界面总线下的三条子总线：3821354766（37 个对象，含本轮两条语音）、3349501151（9）、938147212（6，按钮）。
- 人声总线下的 4290726932（6 个对象，即 random_laugh 的六个候选）。
- 无候选键：button_mouseover（0 动作）、civ_jingle、crusades、mercenaries（其它 bank，见 manifest）。

### 4.3 建议的接入方式（候选，未改代码）

若下一轮要接，最小改动是：

1. `voice-manifest.json` 中三条语音的 `status` 保持现状，新增一个候选列表字段（由本目录 `voice-multi-candidates.json` 合并）；每条候选带 `wav`、`bus`、`soundObject`。
2. `audio-voice.js` 的 `VoiceAudio.play` 增加：遇到有多候选的条目时，按「等权、不重复直到用完」从候选中选一个（依据 `eRandomMode=Normal`、`_bIsUsingWeight=0`、`bResetPlayListAtEachPlay=1`）；首轮按随机选一项，取完一轮后再重置。
3. 播放节点按 `bus` 接到对应的总线增益；在 MUS-17 解决之前，总线增益为恒等（100 端点），因此这一步只记录、不影响发声。
4. 事件到容器的映射（哪个事件对应哪个容器）已在本次核对；`under_attack_conversion`、`under_attack_animals` 走界面子总线，`random_laugh` 走人声子总线，不应混用。

边界（未证，不写进正式实现）：随机容器在「Normal」模式下取子项的具体随机算法与种子（是否连续两次允许重复）未从游戏内核取证；容器 `fTransitionTime` 的作用尚未确认。因此即便接入，「选了哪一个」只能按等权概率分布描述，不能声称与某次原版播放逐次一致。

## 五、文件清单

| 文件 | 说明 |
|---|---|
| `results/init-bus-graph.json` | 初始化声音库 31 条总线的树、静态偏移、全部曲线（已有） |
| `results/init-rtpc-defaults.json` | **新**：五路音量参数初始值 |
| `results/volume-bus-channels.json` | **新**：五路音量→总线曲线映射 |
| `results/voice-multi-decode.json` | 12 个候选音频的解码与哈希（已有） |
| `results/voice-routing-all.json` | 53 键 58 个声音对象的完整总线链（已有） |
| `results/voice-routing.json` | 三条多来源语音的路由摘要（已有） |
| `cand/audio/voice/*.wav` | 12 个候选音频（已有） |
| `cand/audio/voice-multi-candidates.json` | **新**：候选表（音频、哈希、时长、总线） |
| `scripts/init_rtpc_defaults.py` | **新**：生成初始值结果 |
| `scripts/init_bus_graph.py`、`routing_all.py`、`routing_graph.py`、`probe_voice_multi.py`、`voice_build_multi.py` | 证据与解码脚本（已有） |

未改动：`public/` 全部文件；`server.mjs`；任何其它轮次目录。

## 六、自检

- 12 个候选音频逐个与解码结果比对 SHA-256，全部一致（12/12）。
- 五路音量的初始值全部读到，非空。
- 五路音量映射的曲线数与 `init-bus-graph.json` 中各总线 `curves` 逐条对应；`music` 两条、`sound` 三条、`voice` 两条、`narrator` 一条、`global` 一条。
- 本轮未运行浏览器测试：未改任何页面代码，无候选需要回归；既有门禁不受影响。
- 性能与内存：未改代码，无影响。
