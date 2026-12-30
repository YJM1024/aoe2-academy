# r33-audio · 对局配乐接入与对局音效评估（REPORT）

日期：2026-12-27（CST）· 子任务：r33-audio（父 lead）· 写入范围：仅 `playback/game-ui/work/r33/audio/`；未改 `public/`，未删文件，未提交 git，未启动原版游戏。

## 1. 结论

1. 回放页的对局配乐由**原版对局（map）状态的那一条长曲**接管：单一 118.154 s 的曲目（游戏资源库中的同一条媒体，已存在于 `public/audio/music/0x31d0f452.flac`，48 kHz 立体声 16 bit、实测 5,671,385 样本 =118.153854 s），按规范每遍只播到 117.2519 s（尾部 0.9019 s 裁剪，SPEC-FINAL MUS-03）后回到开头循环；`map` 状态列表只有这一段（MUS-02/03/15）。旧的「四段 WAV 按世界时间拟合切换」预览已从默认路径移除，不再可选。
2. 默认开启（与旧预览默认关相反）；`?gamemusic=0` 或 `?music=0` 可整段回退关闭（不触发媒体下载、不创建音频节点）。浏览器自动播放策略下：页面加载即预取并解码该曲目，但**任何用户手势之前不放声**（AudioContext 保持 suspended）；首次 pointerdown/keydown 后恢复上下文并开始循环。
3. 增益链按已证规范搭建：状态容器静态 Volume −2 dB（bank 61a7d0be 对象 440528055，直接读取），随后沿 busChain 1053990387 → 2222654536 → 3991942870（music）→ 3803692087（master）四段总线（静态 0 dB，MUS-17），末段接输出。RTPC 取已证曲线的**端点**：music_volume=100 → 0 dB，global_volume=100 → 0 dB（MUS-17/20）。music_volume 曲线的 Exp1 内点公式未被规范证实，因此 `setRtpc('music', 非端点)` 被**拒绝**（`rtpc-curve-interior-unsupported`），不做任何近似；global_volume 的 0→−96.3 dB 线性段可算（实测总增益 98.3 dB，即 −2 状态 + −96.3 master）。这两个 RTPC 的默认值在原版设置里未有静态证据：决策为取两条曲线已证的 0 dB 端点（与旧路径的有效电平相同，不编造衰减常数），记录于此。
4. 对局内 44 个音效事件：**默认不接入**。`p1-sfx` 规范明言触发时机（动画帧/激活 → 事件）未在游戏本体定位（SFX-11「CA/前几轮的状态差分推断不算本体规则」）；`work/r33/sfx-events` 为空；9 个曲目表事件为外部源且无媒体（MUS-U-03），环境声是否叠加未证（MUS-U-06）。按规范「无引擎依据不进正式版」，不把推断当触发排期。界面点击音仍由既有 `audio-voice.js` 负责（与本次并行未改动）；单位语音/环境声同样不接。
5. 浏览器自动测（真实 Chrome 无头 + 私有服务器）：默认路径无控制台错误、无异常、无 404；手势前 AudioContext=suspended、未解码完前 playing=false；CDP 真实鼠标事件后 ctx=running、一次启动循环（starts=1）、loop=true、loopEnd=117.2519 s、bufferDuration=118.1539 s；`?gamemusic=0` / `?music=0` 下不创建上下文音频图、不改变 playing；媒体请求 MIME 为 `audio/flac`、HTTP 200。此外 OfflineAudioContext 确定性渲染验证了循环回绕：渲染 118.15 s，在 loopEnd+0.05..0.85 s 区间内输出与「缓冲区头部 × 10^(−2/20)」的逐样本最大误差 1.26e−8（满幅 1），rms 比 0.9973。

注意：无头 Chrome 的实时 AudioContext 时钟不前进（`currentTime` 恒为 baseLatency，实测与 --autoplay-policy/--mute-audio 无关），因此无法在该环境断言「已听到声音」；听感与实时钟推进需在真实设备人工确认，本交付只证明节点已建、已连接并已 start、无错误。系统音量、设备输出未测。

## 2. 改动清单（均只在 snap/ 内）

| 文件 | 改动 |
|---|---|
| `snap/audio-game-music.js`（新增） | 对局配乐引擎：读取规则数据 `audio-music.js` 的 map 段/源/循环、增益链、预取解码、手势解锁、循环播放、RTPC 端点、禁用开关；浏览器自动安装 `window.__R33_MUSIC__`。无自动播放在无手势时发动。 |
| `snap/app.js` | 删除旧 t90 四段预览块（MUSIC_TRACKS/musicSync 旧实现等，约 5.5 KB）；换为 `musicState()/setMusicEnabled()/musicSync()` 桥（`api.getMusicState()` 与 `api.setMusicEnabled()` 保留可用，返回新引擎状态）；查询开关改为默认开、仅 `?gamemusic=0|false|off|no` 或 `?music=0|…` 关闭。其他逻辑未动（diff 只有 2 个 hunk + 1 个 query 块）。 |
| `snap/index.html` | 增加 `<script type="module" src="/audio-game-music.js">`（1 行）。 |
| 其余文件 | 与 public 逐字节相同（sha256 清单见 `sha256/`，变更对照见 `diff/`）。 |

私有验证服务器 `private-server-r33-audio.mjs`：仅把 public→snap、data 仍读生产 data，并在静态白名单加入 `/audio-game-music.js`（1 行），用于本地复核；**进入生产 `public/` 需 lead 合并（随后还要在 `playback/game-ui/server.mjs` 白名单加入 `/audio-game-music.js`，否则生产服务器不提供该模块）**。未修改生产服务器。

回退：运行时 `?gamemusic=0` 或 `api.setMusicEnabled(false)`；代码级回退是恢复 `public/app.js` 与 `public/index.html` 基线并删掉新增模块文件（本工作区未删除任何基线文件；旧四段 WAV 及 `/audio-web/` 路由保持原样未删，只是默认路径不再使用）。

## 3. 规则 → 实现对应

| 规则 | 实现位置 | 依据 |
|---|---|---|
| MUS-01/02/03/15：map 状态一段长曲，循环 | 引擎 `mapSegment()` 从 `audio-music.js` 读状态树（不是硬编码）；root loop 0、child loop 1、Continuous、段 312391628、轨 54760090、源 835777618、媒体 `0x31d0f452.flac`、段长 117.251916… s、媒体 118.153854… s、尾裁 0.9019375 s。`AudioBufferSourceNode.loop=true, loopStart=0, loopEnd=段长`。 | 规范 §1.1；data 来自 bank `0x61a7d0be` |
| 状态容器静态 Volume −2 dB | `createGainChain()` 的输入 GainNode：10^(−2/20)=0.794328… | bank `0x61a7d0be` 对象 440528055 的 NodeBaseParams pID 0（Volume）−2.0（本次重查 XML 确认）；`audio-music-data.js` 的 `staticVolumeDb` |
| MUS-07/17 总线链 4 段、静态 0 dB | 输入 → 1053990387 → 2222654536 → 3991942870 → 3803692087 → destination | 规范 §1.2；init bank 总线 BusVolume 100（=0 dB）重查 |
| music_volume/global_volume 曲线 | 端点 100→0 dB；global 0→−1（−96.3 dB）；music 内点拒绝 | 规范 MUS-17、MUS-20；dB_96_3 换算用 dB 定义 20·log10 |
| MUS-16/18/19/20 选项值→内部值→RTPC | `GameMusicAudio.setOptionValue(channel, 选项整数)` 用 `readSlider` → `volumeToRtpc` → `setRtpc` | 规范 §1.3；`audio-music.js` 的纯函数 |
| 旧四段近似替换 | 旧块删除；`?music=1` 不再启用旧预览（仍可按默认开启新引擎；要关用 0 值） | 规范 §6「网页四段 WAV 近似映射必须替换」 |

## 4. 证据与自测

- 纯 Node 自测 `tests/selftest.mjs`（12 项全过，结果 `results/selftest.log`；含一个假 AudioContext 的生命周期测试：未解锁不建 source、解锁后恰建 1 个循环 source 且 loopEnd 正确、上下文 statechange 再触发不重复建、禁用时停止、再启用新建第 2 个）：段/源/媒体对应、循环标志、段长=媒体−尾裁、静态 −2 dB 与四总线 0 dB、端点增益、global 0 → −98.3 dB、music 内点拒绝、选项值换算、dB 定义、FLAC STREAMINFO 实测 5,671,385 样本/48 kHz/2ch/16 bit、资产在位。Node 环境模块无副作用（Import 不会建 AudioContext）。
- 浏览器验证 `tests/capture_browser.mjs`（结果 `results/browser-verify.json`、`logs/capture-browser.out`）跑四组：默认（含手势前后 + transport pause + RTPC 内点/端点）、`?gamemusic=0`、`?music=0`、OfflineAudioContext 回绕。运行使用真实 Google Chrome 无头模式新配置、`--autoplay-policy=document-user-activation-required`，私有服务器 `--port 0` 127.0.0.1。
- 手势前：`enabled=true, phase=ready-waiting-gesture, ctxState=suspended, playing=false, bufferDurationS=118.153854…, userActivation.hasBeenActive=false`。手势后：`phase=playing, ctxState=running, unlocked=true, starts=1, loop=true, loopEndS=117.251916…, mix.totalDb=−2`。
- 对局暂停（viewer transport pause）不改变配乐：仍 playing=true。这是有记录的决定，不是疏漏：原版是否在对局暂停时停配乐未有静态证据（MUS-U-01 覆盖状态切换时机），网页暂停是检视工具行为；若日后取得证据再改。
- 未测/不能证：真实扬声器听感、实时钟推进（无头 Chrome 的 currentTime 不动）、原版窗口与网页的音量对照（需运行期实验）；已确认的只有结构、数值、节点状态与渲染输出。

## 5. 未解与限制（如实登记，不进正式声称）

1. MUS-U-01 状态切换时机：不实现 win/lose 等切换（页面始终处于 map 状态）；不实现转场（map→map 0 ms 用不到）。运行期音频路由到真实进出状态未证。
2. MUS-U-03：曲目事件表的 9 个外部源无媒体；本引擎用的是状态播放列表的 `map` 段媒体（存在且时长核对一致），它不等于那 11 项事件表音频。外部源装载仍待运行期取证。
3. MUS-U-06 环境声未接；MUS-U-04/U-07 未涉及。
4. MUS-09 3D 定位：两个音乐声音对象的定位位未证实生效，本实现不施加任何 3D 距离衰减。
5. 44 个对局音效触发时机未由游戏本体证实（p1-sfx SFX-11/27/33 等），因此不接默认；事件→变体表→权重抽取的纯规则模块（audio-sfx.js）保持现状（不被页面自动调用）。
6. 默认 RTPC=100/100 是决策（取已证端点，未编造默认设置），不是声称原版默认设置值为 100；options 界面的音乐滑杆→引擎联动尚未接（现有 options UI 为独立模块；引擎已提供 `setOptionValue/setRtpc` 供后续接入）。
7. 暂停/继续、首手势后 `ctx.resume()` 的竞态：代码对 ctx statechange 再次触发 maybeStart，确保仅一个 source（`_source` 守卫）；多次 getMusicState 不重建图。
8. 无头浏览器实时钟不前进导致 `elapsedS` 恒 0；这是测量环境限制，已用 OfflineAudioContext 对回绕做确定性证明。

## 6. 目录

- `snap/` 候选静态文件全量（441 基线 + 1 新模块 = 442 文件，276 MB）。
- `diff/`（app.js/index.html/新增模块的 unified diff 与 changed-files）、`sha256/`（public 基线 441 与快照 442 的 sha256）。
- `private-server-r33-audio.mjs`（本地验证用）、`tests/selftest.mjs`、`tests/capture_browser.mjs`。
- `results/selftest.log`、`results/browser-verify.json`、`logs/`。
- 合并建议：lead 将 `snap/audio-game-music.js`、`snap/app.js`、`snap/index.html` 三步落进 `public/`，并在生产 `server.mjs` 的静态白名单加 `/audio-game-music.js` 一项（1 行）；其余未变。
