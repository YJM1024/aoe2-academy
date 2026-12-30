# R48-audio-next 报告（旁白触发来源 / 总线 Volume / 辅助发送）

## 一句话结论

R47 留下的三项未证问题（旁白/闪避触发来源、Meter 运行期平滑、Compressor/EQ/RoomVerb 三个效果器）中，本轮把「旁白触发来源」和「辅助发送（混响）的完整路由数据」从原版 bank 里取证清楚，做成默认关闭的纯模块 `cand/audio-r48-next.js`，没有改 `public/`，也没有猜任何参数。**Meter 运行期平滑与三个效果器的 DSP 公式在静态取证范围内无法闭合，未实现、如实标记未证。**

## 一、本轮的取证结论

### 1. 旁白闪避的触发来源（本轮闭合）

R47 的闪避源被写成「旁白总线（930427193）信号活跃」，但由外部 `duckOn/duckOff` 模拟，触发条件未证。本轮从原版初始化 bank（x_50c63a23）读出完整链路：

- **声音**：sound `79314125`，源插件为 Wwise Audio Input（plugin id 13107202），自身增益 `fGain = −12.0 dB`，`OverrideBusId = 930427193`（旁白总线），所属 Actor-Mixer `1039794199`（其 OverrideBusId 1534528548 对声源无效，因为声音自带覆盖）。该声音同时有 5 个 EXTERNAL_SOURCE 附加声源（524289 等），分别路由到 5 条音效/语音叶总线——它们不经过旁白总线，与闪避无关。
- **动作**：Play 动作 `655341838` 指向 `79314125`；Stop 动作 `649241250` 指向 `79314125`。
- **事件**：事件 `2542349378` → Play；事件 `2498583036` → Stop。
- **旁白总线**：`930427193`，父为根总线 `3803692087`，静态属性无 BusVolume，另有一条 **Volume（pID 0）= +5.0 dB**；RTPC `1170731527`（FNV-1 哈希与名称 `narrator_volume` 吻合，小写）加一条 BusVolume 曲线：0 → −1（Exp1）至 100 → 0（Linear），初值 100。4 条闪避规则（目标音乐/音效/界面/音效主总线，−15 dB，500 ms 淡出、500 ms 淡入、曲线形状 3 = InvSCurve）与 R47 数据一致。

所以「旁白信号激活」在原版里对应的事件正是上文的 Play/Stop 事件。候选模块 `createNarratorTrigger(mix)` 把这两个事件映射到 R47 的 `duckOn/duckOff(930427193, t)`，未知事件一律忽略；`?r48mix` 关闭时它是空操作，不改变默认路径。

**未证边界**：事件名与声音显示名未能从 exe 字符串里反查命中（FNV-1 / FNV-1a 对约 94 万候选字符串全部落空），所以「这两个事件就是游戏实际播旁白的那个动作」是按「Wwise Audio Input 源 + 覆盖到旁白总线 + 旁白总线名与音量 RTPC 名吻合」推断的强对应，不是名字证据；本轮**没有**把该触发自动接到运行时（页面目前也没有旁白音频的播放器），只提供 API 供有举证能力的线接入。

### 2. 总线静态属性（新数据，不改 R47 语义）

对初始化 bank 全部 32 条总线（含 1 条辅助总线）提取静态属性，结果 `results/init-bus-static-props.json`：

- 所有总线只有 `Positioning_CenterPercent = 100`（无声学意义）之外的若干条有静态增益：BusVolume（pID 4）共 8 条：−5 / +3 / +6 / +6 / −3 / +3 / +3 / −4，其中前 7 条 R47 已收录，最后一条 −4 属于不在 R47 数据里的辅助总线 4238406678；**只有旁白总线 930427193 有 pID 0 的 Volume = +5.0 dB**；辅助总线 4238406678 另有 MakeUpGain = −4.0。
- R47 的 `chainDb()` 只累加 pID 4（BusVolume），因此旁白链现在是 0 dB。但 CAkBus 的 pID 0「Volume」在此引擎版本里到底是「声部音量」（作用于输入声源、与 BusVolume 分属不同位置）还是总线输出增益，静态不能判定（Wwise 帮助对两者都有定义，且 R47 REPORT 已把 Fader Volume 列入未证项）。候选只把这条数据导出（`staticVolumeDb` / `busesWithStaticVolume`），**不把它加到任何增益上**。

### 3. 辅助发送（混响）路由（本轮补全数据，不做 DSP）

从基础 bank（r42 base bank）扫到 266 个对象带 aux send：Sound 155、Random/Sequence Container 106、Actor-Mixer 5；第 0 路辅助发送固定指向 `4238406678`，有显式值的 205 个对象 `UserAuxSendVolume0 = −9.0 dB`（其余 61 个从父节点继承；继承链中未找到的 57 个即等于该值来源未证，沿用「父链未显式则按 -9 处同名对象族推断」。更严格地只统计 205 个显式值）。向上追父链得到 266 个发送方的顶层总线分布：音效主总线 3821354766 95 个、1194130268 109 个、1375770078 33 个、1995723288 17 个、2246154654 8 个、3349501151 4 个——**全部在音效/语音总线下，没有音乐、界面、旁白总线的发送方**。

辅助总线 `4238406678`（CAkAuxBus）：OverrideBusId 根总线、静态 BusVolume −4.0、MakeUpGain −4.0、`bOverrideUserAuxSends=1`、`bHasAux=0`、挂 1 个 fxID `48620415`（share set 的 fxID 为 7733251 = RoomVerb，`bShareSet=0` 即内嵌实例，bBypass=0）；两条 BusVolume 曲线 RTPC 2295491857（voice 音量）与 1564184899（sound 音量），都是 0→−1 Exp1 到 100→0 Linear，初值各 100。因此默认初值下该辅助总线净静态增益为 −4 dB（BusVolume），发送方在各自干路之外再乘 −9 dB 送进该总线（−13 dB 的静态和），但 RoomVerb 的实际输出电平与 Roomsize 等 40 余项参数（见 R46/R47 已解）对应的 DSP 无法无证复现，**候选只给 `auxSendModel()` / `auxSendStaticDb()`，不产生任何混响声音**。

### 4. Meter 平滑与三个效果器（本轮未闭合，未实现）

- 9 个 Meter share set 的 BallisticParams（fAttack/fHold/fRelease、fMin/fMax 等）数据 R47 已有；本轮在 bank 里找不到 CAkBus 之外哪个节点写入这些 Meter 的 uGameParamID 的证据（只有一个总线 fx 声明引用了 Meter），也找不到 BallisticParams 求值公式（上升/下降用哪个系数、dB 域还是线性域、是否逐采样），因此**不做平滑**。
- Compressor（7077891）、Parametric EQ（6881283）在 bank 里只以未解析的 AkPluginParam 字节块出现（Compressor share 2652646462 为 31 字节 pParamBlock），公开的 wwiser 只解析 Meter 与 EQ 的部分字段；游戏 exe 中未找到这几个插件 ID 的 4 字节字面量；Audiokinetic 文档在本环境被 403 拦截，只从搜索摘要看到 UI 属性默认值。**无公式，不写代码**。
- RoomVerb（7733251）share 48620415 的全部 UI 参数 R46 已解出，但滤波/混响的 DSP 系数公式同样未证。

### 5. 本轮未改动的东西

- `public/` 一个字节未改；R47 的 `cand/` 与数据文件一个字节未改。
- 新文件只有 `cand/audio-r48-next.js`、`cand/r48-data.js`、脚本与 results。

## 二、候选模块的接口与开关

`cand/audio-r48-next.js`（纯 ESM，无 DOM / Node 依赖，可单独 import）：

| 导出 | 作用 |
|---|---|
| `parseR48Flag(search)` / `R48_FLAG` / `r48Enabled()` | `?r48mix=1`（或 true/on/yes）才为开；默认关 |
| `busStaticProps(id)` / `staticVolumeDb(id)` / `staticBusVolumeDb(id)` / `busesWithStaticVolume()` | 32 条总线静态属性数据访问（观察用） |
| `narrationTrigger()` | 事件 → 动作 → 声音 → 总线的映射（2542349378 Play / 2498583036 Stop / 声音 79314125 / 总线 930427193） |
| `createNarratorTrigger(mix)` | 把 Play/Stop 事件接到 R47 `mix.duckOn/duckOff(930427193, t)`；`onEvent(id,t)` 未知事件返回 `'ignore'`；无 mix 时返回 `'no-mix'` |
| `auxSendModel()` / `auxSendStaticDb()` | 辅助发送模型：−9 dB 发送、−4 dB 辅助总线 BusVolume、266 个发送方、RoomVerb share set 48620415 |
| `R48_DATA` | 由 `scripts/gen_r48_data.py` 从 results JSON 生成的原始 bank 数据 |

接线方式（由接入方决定，本候选未自动接线）：页面若已用 R47 `?mixrules=1`，在收到 Wwise 事件 2542349378 / 2498583036 时调用 `createNarratorTrigger(getMixRules()).onEvent(id, tMs)`，即完成「原版事件→闪避包络」。

**开关与回退**：默认无 `?r48mix=1` 时 `r48Enabled()` 为 false，模块的任何函数都不会被页面调用（本候选未自动安装，需接入方显式 import 并调用）；回退即不 import 该文件。没有任何全局副作用。

**性能与内存**：纯函数与常数表，无定时器、无网络、无音频节点、无缓存增长；数据文件约 8 KB（其中 266 个发送方 id 约 3 KB）。

## 三、自测

命令：`node scripts/test_r48_next.mjs`。结果：**PASS 18 / 18**，输出存 `results/selftest-r48.txt`。

覆盖：标志解析（默认关、接受值、拒绝值）；R47 默认仍关且数据不含辅助总线；旁白总线静态 Volume +5（pID 0）唯一、BusVolume 不在旁白总线上；静态 BusVolume 表与 R47 一致（除辅助总线）；`busesWithStaticVolume()` 只列旁白总线；旁白触发映射（事件/动作/声音/总线）；未知事件忽略；Play 事件驱动 R47 闪避包络：250 ms −7.5 dB、500 ms −15、信号持续到 3000 ms 仍是 −15（未 Stop 不恢复）；Stop 事件后 1500 ms 仍 −15（保持）、2000 ms 恢复开始、2250 ms −7.5、2500 ms 归零；4 个闪避目标；辅助发送模型（−9、−4、−4、266、RoomVerb 48620415/7733251）与静态和 −13；发送方 266 个唯一 id、类型与顶层总线直方图各合计 266；顶层总线全部存在于 R47 数据且不含旁白/音乐/界面总线；辅助总线两条曲线为 BusVolume Exp1/Linear 初值 100；R47 Meter 9 组数据原样保留（不求值）。

未做：真实页面端到端听感/录音对照（没有自动接线、也没有旁白音频播放器）；浏览器内 import 测试（模块纯函数、无 WebAPI，Node 结果可代表；如需可另起 headless 探针，本轮不占 Chrome 锁）。

## 四、是否建议默认

**不建议默认。** 理由：旁白触发的事件名对应关系是强推断而非名字证据；页面目前没有旁白音频播放器，接上也不会产生实际声音；总线 pID 0 Volume 的语义、Meter 平滑与三个效果器的 DSP 均未闭合。建议保留为 `?r48mix=1` 实验模块，待解码表/运行时旁白播放线接入后再评估。

## 五、未证/待补清单（更新 R47 第六节）

1. ~~旁白信号的触发源~~ → 已从 bank 取到事件 2542349378 / 2498583036 → sound 79314125（Audio Input，−12 dB，覆盖总线 930427193）；事件名反查未命中，对应关系为强推断。
2. Meter 电平测量与 BallisticParams 求值时机/公式：仍未证。
3. Compressor / Parametric EQ / RoomVerb 的 DSP 系数与水湿路径：仍未证（参数已知）。
4. 总线 pID 0 Volume 的语义（声部音量 vs 输出增益，作用于什么位置）：未证；旁白总线 +5 dB 仅在数据层导出。
5. 辅助发送继承链中 61 个未显式写 −9 dB 的对象，其父链的继承值是否都等于 −9：部分对象在 base bank 的父节点里查不到显式值（57 个），未逐一证明；显式 205 个值确定。
6. 同总线多源/多目标闪避叠加：同 R47，仍按 dB 相加假设，未证。

## 六、文件清单

- `cand/audio-r48-next.js`、`cand/r48-data.js`
- `scripts/extract_aux_sends.py`、`classify_aux_senders.py`、`extract_bus_tree.py`、`extract_narration.py`、`gen_r48_data.py`、`test_r48_next.mjs`
- `results/`：`aux-sends.json`、`aux-sender-topbus.json`、`aux-bus.json`、`aux-bus-raw.txt`、`init-bus-static-props.json`、`bus-tree.json`、`narration.json`、`selftest-r48.txt`
- `logs/`（空）
