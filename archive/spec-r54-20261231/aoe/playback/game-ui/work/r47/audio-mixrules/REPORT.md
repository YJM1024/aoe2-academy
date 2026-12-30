# R47-audio-mixrules 报告

## 一句话结论

三条混音规则已按原版 Wwise 初始化 bank（0x50c63a23）的数据做成候选实现，放在本目录 `cand/`，默认关闭（`?mixrules=1` 才启用），默认路径逐字节未变。旁白闪避与总线音量曲线的数据、公式、插值形状均已核实并做了单测与一次 headless Chrome 探针；Compressor / EQ / RoomVerb 等 FX 处理、Meter 运行期电平滑块没有可证的公式，未实现，如实标为未证。

## 一、三条规则的依据与实现位置

### R1 旁白总线闪避（已实现，有依据）

- 数据：旁白总线 930427193 的 `ducks` 表（init bank）：对 4 条目标总线各 −15 dB、淡出 500 ms、淡入 500 ms、曲线形状 3 = InvSCurve；源总线 `recoveryTimeMs` = 1000（CAkBus 的 Recovery Time，从信号结束到淡入开始）。
- 目标：3991942870（游戏音乐）、393239870（音效）、1551306167（界面）、30729851（音效主总线）；`targetProp = 0`（Volume 属性，dB 域）。
- 公式（`cand/audio-mixrules.js` 的 `duckFraction`）：信号段 [t0, t1] 内 w = InvSCurve((t−t0)/500)；t1 后保持 1 达 1000 ms，再用 500 ms 以 InvSCurve 从 1 回到 0；总 dB = −15 × w。多个源同时命中时线性叠加 dB（当前仅一个源）。
- 触发来源：闪避源是「旁白/语音总线的信号活跃」；本实现由 `createMixRules().duckOn/duckOff(930427193, t)` 记录，波动曲线读取 `duckDbNow(target)`；没有猜阈值或迟滞（bank 里没有阈值数据；触发条件标为未证，不启用自动判定）。
- 接线：`cand/audio-game-music.js` 的 `createGainChain` 在 `?mixrules=1` 下把每个音乐链总线增益置为完整 bank 状态（静态 BusVolume + 该总线的全部 BusVolume 曲线），并在 `GameMusicAudio._start` 后以 33 ms 周期刷新音乐总线 3991942870 的 duck 增益（`_startMixRulesTick/_stopMixRulesTick`）；`?mixrules` 关时上述代码路径都不执行。
- 边界：闪避曲线的插值域取 dB 域（Wwise Volume 属性的习惯用法，文档依据 Wwise 帮助「Recovery Time」）；这是按 Wwise 语义做的判断，不是 bank 字段直接给出的，列入未证项。

### R2 总线音量曲线 / Meter 驱动（部分实现）

- 数据：init bank 中 31 条总线、15 个 RTPC 初值（均 100 或 0）、9 组 Meter 球赛参数（`meterParams()`，含 BallisticParams fAttack/fHold/fRelease 与范围 −48 或 −96..0）；7 个 Meter 写入的参数（3731624733、4008182866、256615732、1895815726、2575552183、3453… 等，见 data 的 meterParams）驱动各总线曲线；音乐总线 3991942870 有 6 条曲线，子总线 1053990387 有 2 条。
- 已实现：`evalInterp`（Linear、Constant、Exp1、Exp3、Log3、Log1、InvSCurve；InvSCurve 用 float32 系数复刻 0x10112b72c 的反向 S 曲线）、`evalCurve`（按控制点逐段选形状）、`curveValueToDb` → `20·log10`（−1 → −96.3 dB）、`busCurvesDb(bus, rtpc)`（静态 BusVolume + 曲线 dB 之和）、`chainDb(leaf)`（沿父链累加）、`createMixRules` 运行期登记表（setRtpc / 每个音量通道的 RTPC id 写入）。
- 接线：`?mixrules=1` 时 `createGainChain` 用 `busCurvesDb` 计算每条链总线的 dB；`setRtpc('sound'|'voice'|'narrator')` 同步写入 bank RTPC id（我试过：sound 100→50 时叶总线 3821354766 经 1551306167 Exp1 曲线得 −8.5049 dB；voice 100→50 为 0 dB（该曲线的控制点在 100 处），global 100→50 为 −6.0206 dB）。
- 未实现（无证、不启用）：
  1) Meter 运行期电平测量与 BallisticParams 平滑：bank 只有参数块，没有可证的求值器；实现里只用 RTPC 当前值查曲线；
  2) Compressor 7077891 / EQ 6881283 / RoomVerb 7733251 等 FX 的音频处理：参数块未解析，未产生任何声音处理；
  3) 总线 Fader Volume（pID 0）对音乐子总线的作用：不在已核实的页面音量链路内，未加。

### R3 音效/界面静态增益（部分实现）

- 静态 BusVolume 已在数据里（`staticDb`），已计入 `busCurvesDb`；当前 init 值下 voice 叶总线三条链的初值增益均为 0 dB（只有初值 100 时曲线为 0 dB，所以初值听上去为 0 变化是数据本身的结果）。
- 界面/语音/音效声源到叶总线的归属表 `voiceBusByKey`（46 个键：6 个按钮键 → 938147212；9 个通知类 → 3349501151；其余 31 → 3821354766；7 个无归类的键在 `voiceBusExcluded` 中按各自说明保留）；`?mixrules=1` 时 `cand/audio-voice.js` 的 `VoiceAudio.play` 在叶子增益上乘 `10^(chainDb/20)`，记录 `mixDb`；无归类键不乘增益。
- 边界：音效的完整 Wwise 播放路径（事件到叶总线、包络、多个声源并发）未走 Wwise 引擎，只有上述叶总线静态/曲线增益；"全局音量"曲线也作用于所有叶链（经 3803692087 的 Linear 曲线）。

## 二、开关与回退

- 开关：URL 查询参数 `?mixrules=1`（也接受 true/on/yes/meter）；解析在 `cand/audio-mixrules.js` 的 `parseMixRulesFlag()`（导入时从 location.search 读取）。
- 默认关：`cand/audio-mixrules.js` 的 `mixRulesEnabled()` 为 false 时，`getMixRules()` 返回 null，`audio-game-music.js` 的 `applyRules` / `refreshDuck` / ticker、`audio-voice.js` 的乘法都不执行；默认路径与原 public 的差异仅为这些带条件的调用点，行为不变（单测 `flag off: music bus dB −8.5194 matches documented`）。
- 回退：不启用 `?mixrules=1` 即为原行为；文件层面把 `public/` 原文件覆盖回即可（cand 未改动 public）。
- 文件：`cand/audio-mixrules.js`（新模块）、`cand/audio-mixrules-data.js`（新数据）、`cand/audio-game-music.js`、`cand/audio-voice.js`；`cand/audio-music.js`、`cand/audio-music-data.js` 是 public 原样拷贝，仅为候选目录内可独立 import。

## 三、自测

| 项 | 命令 | 结果 |
|---|---|---|
| 纯函数单测（27 项：插值、曲线、dB、数据、闪避包络、标志解析） | `node scripts/test_mixrules.mjs` | PASS 27 |
| 离线模型数值（音乐链 4 组 RTPC、meter 扫描、静态项、闪避 125 ms 采样、未实现清单） | `node scripts/selftest_model.mjs` | 写入 `results/selftest-results.json` |
| 接线集成（flag off 与 documented 值一致；flag on 4 条链总线的 dB 等于 bank 状态；duck −15 dB 于 500 ms、保持至 1200 ms、2250 ms 为 −7.5 dB、3000 ms 归零；sound/voice/global RTPC 写入联动） | `node scripts/test_integration.mjs` | PASS integration |
| headless Chrome 真实 AudioContext（`--headless=new --autoplay-policy=no-user-gesture-required --virtual-time-budget=5000 --dump-dom`，静态 python http.server loopback）| 见 `scripts/browser_probe.mjs`（CDP 版；本次用时因 `work/r47/.chrome-lock` 被 `r47-highspeed-fix-wf` 占用，改用 python 静态服务 + dump-dom 手动跑 probe.html?mixrules=1） | flagOn=true、ctxState=running、形状 Log3(0.5)=0.875 / InvSCurve(0.5)=0.49999967 / Exp1(0.5)=0.375；链总线 dB [0, 0, −8.5194, 0]；duck 250/500/1200/2250/3000 ms = −7.5 / −15 / −15 / −7.5 / 0；`results/browser-probe.json`。注：该探针里 `uiAtSfx50` 一项量的是音乐总线，作废，以 Node 侧链计算为准。 |

未做的自测：真实页面整屏（默认 URL）的端到端听感/录音对照；用户未签章前不宣称听感通过。

## 四、性能与内存影响

- flag 关：`?mixrules` 查询参数解析一次；每个 voice 播放与音乐图创建各多一次 `mixRulesEnabled()` 布尔判断，无对象分配、无定时器。
- flag 开：每个 voice 播放一次 `chainDb`（纯数组遍历，微秒级）；音乐播放期间一个 33 ms 定时器刷新 1 个 GainNode 的 gain 值与 RTPC 查表；音乐图创建时对 4 条总线各算一次。无网络、无额外音频解码、无内存缓存增长。

## 五、是否建议默认

不建议现在默认。原因：R1 旁白闪避的触发条件（哪些声源算旁白信号、何时起止）尚无原版推导依据，本候选用外部调用 `duckOn/duckOff` 模拟；R2 的 Meter 运行期平滑与 FX 未实现。建议保留 `?mixrules=1` 作为实验开关，待旁白触发路径与 Meter 求值有原版依据后再单独评估默认开启。

## 六、未证/待补清单（供后续线）

1. 旁白信号的触发源与时长：需从引擎事件播放路径确定（哪种事件/哪个 voice bus 属旁白）。
2. Meter 电平测量与 BallisticParams 的时间常数在引擎中的求值（uGameParamID 的更新时机与平滑公式）。
3. Compressor（7077891）、EQ（6881283）、RoomVerb（7733251）参数块的语义与是否进入正式处理链。
4. 音乐子总线 1053990387 的两条曲线对应的 Meter 源及是否属实播路径。
5. 同一总线多条 源/目标 同时闪避的叠加方式（当前按 dB 相加假设）。
