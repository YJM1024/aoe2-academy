# R43-AUDIO-EXP1 报告：把 Exp1 曲线与原始 dB 换算接入候选（未改正式版本）

日期：2026-12-28 10:45–11:25（Asia/Shanghai）。工作目录：`playback/game-ui/work/r43/audio-exp1/`。
依据：`work/r42/audio-evidence/REPORT.md`（静态反汇编 + float32 回放样例 `results/exp1-engine-samples.json`）。
候选：`cand/` 内三个改过的模块（其余六个 `audio-*.js` 与 `public/` 逐字节相同）。**未改 `public/`，未启动游戏，未 git 提交。**

## 1. 结论

**候选已完成，单元测试 72/72 通过，候选快照上的三项浏览器门禁全部通过（冒烟 36/36、音频冒烟 27/27、开关矩阵 18/18）。**

候选把「音乐等总线的 Exp1 曲线内点按原版 float32 公式求值」「曲线值到分贝按原版对数换算」两件事接入了音量链路，音量滑块中间档位从此真正作用于 Web Audio 增益，不再是「记录参数、增益停在端点」。默认 100/100 的有效增益与上一轮逐字段相同（状态容器 −2 dB，总线与主控各 0 dB），因此对现有默认听感没有引入变化，改动只影响此前被拒绝的中间值。正式的 `public/` 仍保持 R42 状态（三个文件哈希与开工时一致），候选交由合并线走合并门禁后决定晋升。

## 2. 候选内容与依据

改动文件与哈希（sha256）：

| 文件 | 候选 sha256 | 字节 | public 基线 sha256 |
|---|---|---|---|
| `cand/audio-music.js` | `7f28509e9866c3427ee658752ffba6deb4ccd62a8801061353c2fc3cf97309f8` | 16073 | `4cc450e93cae468749a3421dd8b75565d216041c7411ecdfaa64b7d339707c1e` |
| `cand/audio-game-music.js` | `82b0f20ed14edb54e9483550c8ae579a2d16c236d1aeff52aa53ad3b4ee0cdd3` | 23454 | `d9be66b7172c37a46f0853d77548f542fc8645eb086afb55e2c0b700618c95b4` |
| `cand/audio-volume.js` | `599f8baf82ddbd82e84a3259f41e5857266c84bfa2850c9be964dd450751371d` | 10781 | `7673b6de3ee000fcd4734f2ed301f369283b953169ef29ce35f8000683dc041a` |

完整差异：`results/cand-vs-public.diff`（222 行：audio-music 76 改动行、audio-game-music 27、audio-volume 11）。未改文件：`audio-engine.js`、`audio-music-data.js`、`audio-sfx-events.js`、`audio-sfx.js`、`audio-ui-sounds.js`、`audio-voice.js`（`cmp` 逐字节相同）。

### 2.1 `audio-music.js`（唯一有逻辑改动的文件；其余两个只改注释）

1. **曲线值→分贝（eScaling=2，原版 0x10112b580–0x10112b608）**：`db96_3ToDb(v)` 由 `v*96.3` 改为原版对数：`v<0 → 20*log10(1+v)`，`v>0 → −20*log10(1−v)`，`v=0 → 0`，`v=−1` 保留 −96.3；非有限数抛 TypeError，超出 [−1,1] 抛 RangeError。函数名保留（兼容既有调用方），新增语义别名 `curveValueToDb`（同步加入 `MUSIC_API` 导出）。
2. **Exp1 内点求值（原版 0x101136414–0x101136574 / 0x10112b44c–0x10112b7b8）**：`evalRtpPoints` 的 Exp1 分支用 `Math.fround` 逐步复现 float32 语义：`k=f32(1/f32(x1−x0))`，`t=f32(k*f32(x−x0))`，`d=f32(0.5*f32(y1−y0))`，`s=f32(f32(t*t)+t)`，`y=f32(f32(s*d)+y0)`；即 `y = y0 + 0.5*t*(t+1)*(y1−y0)`。Linear、Constant 分支逻辑不变；Log1/Log3/Exp3 内点仍返回 `{value:null, exact:false}`（未证形状，不近似）。
3. **scaling 字段检查不一刀切**：`musicVolumeCurveDb` 与 `globalVolumeDb` 取到曲线后先判 `curve.scaling !== 'dB'` 才回 null，不再假设所有曲线都是同一种 scaling。检查 `audio-music-data.js`：全部 9 条曲线 `scaling` 均为 `"dB"`（数据文件未改，仅核实）。
4. 头部注释更新为 R42-AUDIO-EVIDENCE 口径（未证边界、−1 端点保留原因、Math.log10 双精度与程序多项式的差异）。

### 2.2 `audio-game-music.js` 与 `audio-volume.js`

逻辑未改（`setRtpc`、`mixGains`、`VolumeState`、默认 100/100 全部原样）。因 `musicVolumeCurveDb` 不再对 Exp1 内点返回 null，`setRtpc('music', <中间值>)` 自然变为 `applied:true, graph:true`，`VolumeState.setSlider('MusicVolume', 0.x)` 的 gain 里 `applied:true, graph:true, db=mix.totalDb`。仅把注释里「Exp1 内点被拒绝」的过时描述改为现状。

## 3. 数值核对（`scripts/unit_exp1.mjs`，结果 `results/unit-exp1.json`；`results/db-table.txt`）

- **单元测试 72/72 PASS**（`node scripts/unit_exp1.mjs --snap cand`；同一脚本在 `tmp/snap-cand` 上语义相同）。
- 音乐/音效/人声总线的 Exp1 内点（10/25/50/75/90%）与证据表 `dB_exact` 差 ≤ 4.44e-16；程序快速对数多项式 `dB_engine_poly` 与精确值差最大 0.0067 dB（UI 10%），远低于 0.02 dB 门槛；float32 y 与证据 `raw_y` 逐位相等（`evalRtpPoints` 输出与 Python 回放的 float32 值比较）。

| RTPC % | y（float32） | 新 dB（=证据 exact） | 程序多项式 dB | 旧实现 dB |
|---|---|---|---|---|
| 0 | −1 | −96.3（端点保留） | — | −96.3 |
| 10 | −0.945 | −25.192745 | −25.198565 | null（拒绝） |
| 25 | −0.84375 | −16.123599 | −16.123659 | null |
| 50 | −0.625 | −8.519375 | −8.520519 | null |
| 75 | −0.34375 | −3.658614 | −3.658773 | null |
| 90 | −0.145 | −1.360678 | −1.365190 | null |
| 100 | 0 | 0 | 0 | 0 |

- UI 总线（`ui_1551306167`：0→−0.999 Exp1，100→0 Linear）：10/25/50/75/90/100% 与证据差 ≤ 0.02 dB；**0% 给 y=−0.999 → −60.0000 dB**（UI 端点不是 −1，无 −96.3 保护逻辑，与证据 −60.0001 一致）；90% 的 y 因证据 JSON 以 float64 打印 float32 值，差 3.03e-7（属打印精度，不是公式误差）。
- **global 主控（Linear → dB 换算）**：10%→−20.0，25%→−12.0412，50%→−6.0206，75%→−2.4988，90%→−0.9151，100%→0，0%→−96.3。旧实现 `v*96.3` 给 50%→−48.15，新实现回到原版对数换算 −6.0206。
- **端点不变**：music/global 0% 均 −96.3，100% 均 0；Linear 5 点、Constant 3 点旧新逐值相同；Log1/Log3/Exp3 内点仍 null。
- **默认 100/100 等价**：`mixGains({music:100,global:100})` 的 totalDb(−2)、amp(0.7943282347)、buses 与基线逐字段相同；Web Audio gain 值 = 10^(−2/20) 相同；实例 `state().mix` 与 `state().rtpc` 与基线 JSON 相同。
- **引擎联动**：`setRtpc('music',45)` → applied:true graph:true，musicDb = −9.728990735626413（= curve(45)），totalDb = −11.728990735626413；`global 50` → masterDb −6.020599913279624；回 100 → musicDb 0；sound/voice/narrator 仍为 graph:false / `no-bus-graph-for-channel`（不改）；101 仍 RangeError。
- **VolumeState 联动**：music 0.45 → option 45，gain.applied true / graph true / db = mix.totalDb；25% → −18.1236；10/50/75/90/100% 均在证据 exact ±0.02（含 −2 dB 状态容器）内；0% → option 0，db −98.3；`applyOptions` 默认 100 → db −2；sound/voice/narrator 仍无 graph。
- 模块导出与版本常量保留（`MUSIC_API`、`GAME_MUSIC_VERSION`、`AUDIO_VOLUME_VERSION`）。

## 4. 浏览器门禁（候选快照 `tmp/snap-cand`）

快照 = `public/` 全量副本（`cp -cR`）覆盖三个候选文件；`diff -rq` 确认与 public 只差这三个文件；快照内三文件哈希与 `cand/` 相同。门禁脚本复制自 `work/r42/gate/scripts/`，`r40_av_smoke.mjs` 已按新行为改三处断言（schema、112/114/117、156/161 行）；其余脚本未动。逐次日志见 `logs/`，汇总 `logs/r43-exp1-chain-final.log`。

| 门禁 | 要求 | 结果 | 时间 | 结果 JSON / 日志 |
|---|---|---|---|---|
| r39 冒烟（真鼠标/真键盘） | 36 项 | **36/36 PASS**，0 异常 0 控制台错误 0 日志错误 0 HTTP 错误 0 网络失败 | 11:17:48–11:18:38 | `results/r43-exp1-smoke.json` / `logs/r43-exp1-smoke.log` |
| 音频浏览器冒烟（改后断言） | 27 项 | **27/27 PASS**（第二次运行）；0 异常 0 控制台错误 0 日志错误 0 HTTP 错误 | 11:21:51–11:22:14 | `results/r43-exp1-av.json` / `logs/r43-exp1-av2.log` |
| 开关/回退矩阵 | 18 项 | **18/18 PASS**，`RESULT ok=true` | 11:19:08–11:20:57 | `results/r43-exp1-flags.json` / `logs/r43-exp1-flags.log` |
| 单元测试 | — | **72/72 PASS** | 11:12 | `results/unit-exp1.json` |

**第一次音频冒烟 26/27 的失败原因（测试自身的断言，不是实现）**：我用 CDP 点滑块 45% 处，canvas 像素取整后实际落到 option 44、RTPC 44.77401129943503，`musicDb = −9.786268754197696`，与 `musicVolumeCurveDb(44.774…)` 逐位相等；而新写的断言把范围写死为 `−9 < musicDb < −8`（按 45% 的 −9.73 dB 估算），所以该点被误判失败。已把断言改为「musicDb 等于该 RTPC 处曲线值（≤1e-12）」并加宽范围到 [−10.5, −8.5]，重跑 27/27。首轮失败记录保留于 `logs/r43-exp1-av.log` 与 `logs/r43-exp1-chain-final.log`，本次结果 JSON 为第二次通过的那次（overwrite，未保留失败 JSON 的单独副本；其测量值见本节与 chain-final 日志）。

浏览器实测关键测量（`results/r43-exp1-av.json`）：点击音乐滑块 → option 44、slider 文本 "44%"、num 44、RTPC 44.77401129943503；`gain.music = {applied:true, graph:true, db:−11.786268754197696}`；`getMusicState().mix.musicDb = −9.786268754197696`、`masterDb = 0`。`global 50` 后 `musicDb = −0.1308348194125381`（RTPC 99）、`masterDb = −6.020599913279624`。状态 `volumeInitial` / `afterReload` / `confirm` 等与 r42 默认一致（默认 100）。

## 5. 已证与未证边界

已证（静态依据 + 本机回放 + 本机单元/浏览器测试）：
- 公式来自 r42 的主程序反汇编与 float32 回放（macOS 版主程序），音乐/音效/人声/UI 四条总线共用同一求值器。
- 本候选的所有数值与联动行为如上（单元 72 项 + 浏览器 27 项）。

未证 / 有意保留：
- −1 端点的 −96.3 dB 来自 R30 旧结论，r42 反汇编**未定位** `v==−1` 的专门保护；本候选按要求保留该端点行为，未用对数在 0 处发散的结果取代。
- 实现用双精度 `Math.log10`，与原版快速 float32 多项式最大差约 0.0067 dB（≤0.02 dB 门槛）；若未来要逐位一致需复刻同一多项式（两个系数 0x3f943d3b / 0xbf943d3b），本轮未做。
- Log1/Log3/Exp3 内点、`scaling` 其它枚举值、音乐状态切换/环境声等未覆盖，维持拒绝或未实现。
- 只做静态与浏览器本地测试，未在运行中的原版游戏里截获 RTPC 求值；未启动游戏。
- 未在真实 Windows 版主程序上核对；两端 Wwise 版本一致的前提来自 r42，未重新验证。
- `audio-music-data.js` 的 9 条曲线均为 dB 已由脚本核对；未对所有未来数据做保护性覆盖验证。

## 6. 文件清单

- `cand/`：9 个 audio-*.js，三个有改动（见 §2 哈希），六个逐字节同 public。
- `scripts/unit_exp1.mjs`：单元测试（72 项）；`scripts/r39_smoke.mjs`、`scripts/r40_av_smoke.mjs`（r43 适配）、`scripts/probe_merge_flags.mjs`、`scripts/specs18.json`、`scripts/r30_lib.mjs`、`scripts/transport.mjs`、`scripts/waitrun.sh`：复制自 r42 gate；`scripts/run_gates.sh`、`scripts/run_av2.sh`：本轮门禁链脚本。
- `results/unit-exp1.json`、`results/r43-exp1-{smoke,av,flags}.json`、`results/cand-vs-public.diff`、`results/db-table.txt`、`results/merge-flags.json`（探针原输出，同 flags json）。
- `logs/`：`r43-exp1-chain.log`、`r43-exp1-chain-final.log`、`r43-exp1-smoke.log`、`r43-exp1-av.log`、`r43-exp1-av2.log`、`r43-exp1-flags.log`、`run_gates.out`、`run_av2.nohup`、`run_av2.out`、`syntax-check.log`、`chrome-r30-stderr.log`。
- `shots/`：冒烟末帧、音频冒烟末帧、14 张开关图（46 MB，保留作证据）。
- `REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`。
- 未留：`tmp/`（快照 277 MB + 测试 Chrome profile 195 MB，已清理，见 CLEANUP-LOG）。
