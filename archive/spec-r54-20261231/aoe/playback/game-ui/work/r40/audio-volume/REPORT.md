# R40-AV 声音线：音量设置链路与界面点击音（候选报告）

> 2026-12-28 · 工作目录 `playback/game-ui/work/r40/audio-volume/` · 状态：**候选，未晋升**（未改 `public/`，未提交/推送，未启动原版游戏或 Capture Age）
> 规则编号出自 `work/p1-spec/p1-music/SPEC-FINAL.md`（MUS-16/17/18/19/20/08）、`work/p1-spec/p1-sfx/SPEC.md`（SFX-03/07）、`work/p1-spec/p1-voice/SPEC.md`（VOI-04/05/06/07）。

## 0. 结论

补上两条此前只有数据、没有生效路径的声音规则，候选在默认页面上真实鼠标操作可复现：

1. **玩家音量（MUS-16、18、19、20）**：选项“音频”页的四个音量滑杆现在可调（此前点击被“离线原型”拦截），值写入选项整数 0–100，读取 ÷100，写回后立即调用对应音量设置函数，把 0–100 的值写入 Wwise 全局参数；页面启动与按“确认”时执行统一应用（四项一起设）。五个通道里的 总音量、音乐音量 接到现有 Web Audio 增益链（总音量线性曲线可直接求值；音乐音量曲线的内点 Exp1 仍未证实，增益链拒绝但参数值照写）；音效、人声、旁白三通道没有总线图，只记录参数值与字段。
2. **界面点击音（SFX-03、VOI-05/06/07）**：点击音不再由角色规则表硬编码，改为读**随游戏安装的 widgetui 定义**（由脚本从 132 个 JSON 生成 `audio-ui-sounds.js`：284 处 ClickSound，`?button_ui` 117 / `?button_tab` 73 / `?button_gfx` 65 / `?button_select` 22 / `no sound` 7；MouseoverSound 0 处）。每个网页控件绑定到它对应的原版控件名，值来自 widgetui 字段；字段缺失取基类缺省 `?button_select`，`no sound` 静音。选项页是画布，页签/底部按钮的点击音由 `playWidget` 直接按 screenoptions.json 的控件名播放。悬停音未加（数据层从未写该字段，默认悬停事件本身空动作，VOI-04/07）。

自测：单元 37/37；候选浏览器冒烟 27/27（真实鼠标点击、选项画布滑杆点击、刷新后持久化）；R39 既有冒烟回归 36/36。**听感未判定**（按规则由用户确认）。

## 1. 规则 → 实现 → 依据

### 1.1 音量选项与生效（MUS-16/18/19/20）

| 规则 | 候选实现（文件:行） | 原版依据 |
|---|---|---|
| MUS-18 选项编号 4/5/9/53、四个滑杆名 | `cand/audio-volume.js:22-30`（`VOLUME_OPTION_IDS`/`VOLUME_SLIDERS` 取自 `audio-music.js` 的 `OPTION_IDS`/`SLIDERS`，后者来自 `audio-music-data.js` 的 `MUSIC_SPEC.volume`）；`cand/mainmenu/options/options.js:49-58,605-660` | p1-music SPEC-FINAL §1.3 MUS-18；evidence/r3-volume-path.json `option_ids`、`screenoptions_sliders` |
| MUS-19 滑杆读：整数 ÷100 夹 [0,1] | `cand/audio-volume.js:82-89` `getOption`/`readSliderOption` → `readSlider` | MUS-19 读回调 `0x103b106b0` 等，THIRD.md 25 行 |
| MUS-19 滑杆写：夹 [0,1]→×100→截断→写选项→立即调音量设置函数 | `cand/audio-volume.js:91-106` `setSlider`（`writeSlider` 截断整数，随后 `setVolume(ch, v)` 传 0..1 浮点）；选项页点击 `options.js:634-641` `setAudioSlider`；API `app.js:4863-4868` | MUS-19 写回调 `0x103b106fc` 等；`catch write: clamp*100 -> int clamp[0,100] -> set option -> tail call setter(0..1)`（THIRD.md 26 行） |
| MUS-20 五个音量设置函数：入参 0..1 → ×100 存对象字段 → 写 Wwise 全局参数 | `cand/audio-volume.js:108-141` `setVolume`：`fields[ch]=v*100`，`volumeWrites(ch,v)` 给出 Wwise 参数 id/名，立即 `musicApi.setRtpc(ch, value)`；`cand/audio-game-music.js:322-368` `setRtpc` 接受全部五通道（原来只接受 global/music，其余抛错），把值写入 `this.rtpc` | MUS-20 五个设置函数 `0x102b07d04/7dd4/8044/7ea4/7f74`；THIRD.md 34-40 行；参数 id 表 |
| MUS-16 统一应用：依次读四个选项 ÷100 调四个设置函数 | `cand/audio-volume.js:143-148` `applyOptions`；页面加载 `installAudioVolume` 行 199-201 调一次；选项“确认”`options.js:656` 再调一次 | MUS-16 函数 `0x102f6739c`（调用者 `0x102f5062c`/`0x102f67114`） |
| MUS-17 总音量曲线（主总线 global_volume 0→−1、100→0 线性；dB_96_3） | 沿用现有 `audio-game-music.js` 的 `mixGains`（全局 0..100 可精确求值）；候选 `setRtpc` 现在对 global 也按 0..100 浮点写 `this.rtpc` 并更新 `graphRtpc`，音乐增益 miss 时不污染已生效的增益对 | `audio-music-data.js` buses 3803692087/3991942870；MUS-17 |
| MUS-17 音乐曲线内点（Exp1） | **未实现求值**：参数值写入 `this.rtpc.music` 并记录日志；`mixGains` 返回 unsupported，增益保持上一次可支持值（`graphRtpc` 不动），返回值 `applied:false, reason:'rtpc-curve-interior-unsupported'` | MUS-17 原文“Exp1 内点 kernel 公式未验证”（audio-music.js:127 注释） |
| MUS-08 全局衰减表 | 未实现（与原状一致；规范只有 8 条曲线的元数据，无点数据与换算） | MUS-08 |

### 1.2 界面点击音读 widgetui（SFX-03、VOI-05/06/07）

| 规则 | 候选实现 | 原版依据 |
|---|---|---|
| ClickSound 值来自控件 JSON 字段 `?<键名>` | `scripts/gen_ui_sounds.py` 从游戏安装目录 `AgeOfEmpires2Data/widgetui/*.json` 只读提取 → `cand/audio-ui-sounds.js`（`window.AUDIO_UI_SOUNDS`，132 解析文件、284 处 ClickSound、367 个可点击类控件条目）；`cand/audio-voice.js:187-205` `clickSoundValue` 先看 `data-click-sound`，再按 `WIDGET_CONTROLS` 找原版控件名并查表 | SFX-03、VOI-07（取值分布 117/73/65/22/7） |
| 每个网页控件绑定到原版控件 | `cand/audio-voice.js:125-150` `WIDGET_CONTROLS`：回放栏按钮→commandpanel（PreviousChapter/NextChapter/Restart/Pause/Slow/Normal/Fast/Faster）、统计切换→ButtonSwitchStatView、四个复选→ViewLock/FogOfWar/AllVisible/DemoLoop（JSON 无 ClickSound → 缺省）、菜单图标→menupanel Menu、统计页签→screenachievements Button*Tab、统计页脚→同文件 ButtonMainMenu/PlayAgain/NextLevel/SpectateCA/ToMap/Rematch（无字段→缺省）、主菜单关闭→dialogingamemenu ButtonClose、结束框→dialogendgame ButtonClose/ButtonLeave、重开确认→dialogconfirmrestartreplay ButtonYes/ButtonNo；`#speed-group button`/`#btnStats` 是原型控件，仍按角色映射到 Normal/ButtonSwitchStatView（注释标 role-mapped） | 由 `widgetui-clicksound-rows.json`（本目录，284 行全量）逐条核对 |
| 字段缺失默认 `?button_select`；`no sound`/空静音 | `cand/audio-voice.js:187-205`：查表 `null` → `normalizeClickSound(undefined,true? no)` → present=true 但 value undefined → normalize 返回 key=CLICK_DEFAULT；`no sound` → silent | VOI-05/06 |
| MouseoverSound 默认 `?button_mouseover`；数据从未写该字段 | **未加悬停音**：数据 0 处，且缺省事件 0xa1f2ebdc 动作数 0（VOI-04）；`audio-voice.js` 注释说明。冒烟确认悬停 #btn-prev 日志为空 | VOI-04/05/07 |
| `?button_gfx` 缺失 → 补上 | widgetui 表包含全部 65 处；`audio-voice.js` 预取/arm 列表加 `?button_gfx`；manifest 中 `button_gfx` 为 decoded（Play_Button_GFX 0xe42c7d9e）；单元测试 `resolveSoundKey(vm,'?button_gfx')` = ok | VOI-07 反例边界；voice-manifest.json |
| 点击监听：真实按钮、非 disabled/aria-disabled，捕获阶段 | 沿用 `installVoiceUI`（未改），映射函数换成 widgetui 表 | VOI-05/06 |
| 选项画布页签/底部按钮的点击音 | `options.js:605-621` `optClickSound`：页签→screenoptions.json InterfaceButton/GraphicsButton/AudioButton/ButtonGame/ButtonHotkeys（`?button_tab`），底部→ButtonConfirm/ButtonCancel/ButtonReset/ButtonRunBenchmark（无字段→缺省）；经 `window.__VOICE__.playWidget(file,name)`（`audio-voice.js:381-390`） | screenoptions.json 实查（见 widgetui-clicksound-rows.json）；footer 按钮 ButtonConfirm 等无 ClickSound |

### 1.3 其它改动

- `cand/audio-game-music.js:183-190` 音频对象 `this.rtpc` 扩为五通道（sound/voice/narrator 初始 100）；`setRtpc` 未知通道仍抛错；范围 0..100 校验；`graphRtpc` 单独记录增益链实际生效的一对（global/music）。
- `cand/app.js:4863-4868` 新增 API：`getAudioVolumeState`、`setAudioVolumeSlider`、`setAudioVolumeChannel`、`applyAudioVolumeOptions`（只读状态+显式调用；不改任何默认渲染）。
- `cand/mainmenu/options/options.js:47-58` `audioSliderVal` 让 Audio 页四个滑杆读数来自 `AudioVolume.sliderState`（选项整数 + `N%` 文本 + 位置）；`state().values.Audio` 现在也返回（原来只有 Graphics）。滑杆不再被 `!it.observed` 拦截。
- `cand/audio-volume.js` 新增：`VolumeState`（选项整数、五通道字段/RTPC 值、增益结果、日志≤200）、持久化到 localStorage（`aoe2de-web-options-v1`，决策：原版选项文件是桌面文件，浏览器用同整数存储模拟重开选项页）；`resetToDefaults` 回到 100（已证 0 dB 端点，决策与 `DEFAULT_RTPC` 一致）。
- `cand/index.html:185,188`：加载 `/audio-ui-sounds.js`（经典脚本，先于 audio-voice）与 `/audio-volume.js`（模块，位于 audio-game-music 之后、app.js 之前）。
- `cand/audio-ui-sounds.js` 生成器 `scripts/gen_ui_sounds.py` 可重复执行（只读游戏目录）。

## 2. 自测结果（全部可复现）

环境：Node `/Users/yangjunmin/.local/opt/node-v26.13.1-darwin-arm64/bin/node`；Chrome headless 经 `scripts/r30_lib.mjs`（复用 r39/merge/scripts，一次一个实例，`R30_MIN_FREE=200`）；候选快照 `tmp/snap-cand`（= public 快照 + `cand/` 覆盖，脚本 `cp -cR snap/. tmp/snap-cand/ && cp -R cand/. tmp/snap-cand/`）。

1. **语法**：`node --check` 通过 `cand/audio-volume.js`、`audio-game-music.js`、`audio-voice.js`、`app.js`、`mainmenu/options/options.js`（audio-ui-sounds.js 由单元测试 new Function 解析通过）。
2. **单元测试** `scripts/unit.mjs` → `results/unit.json`：**37/37 PASS**。覆盖：widgetui 表计数（284 行、mouseover 0、gfx 65）；DOM→原版控件→ClickSound 键（#btn-play→?button_ui/Pause、#btn-statview、.rg-check→缺省、.st-tab→?button_tab、.st-btn→缺省、#menu-open→menupanel.json:Menu、结束/重开/关闭→缺省）；data-click-sound 覆盖；widgetui-missing；button_gfx 可解析、button_mouseover silent；VolumeState 默认 100/100、id 4/5/9/53、滑杆名；MUS-16 applyOptions 四 setter 顺序与入参；MUS-19 setSlider(0.45)→option 45、rtpcValue 45、rtpc id；夹取（−2→0、9→100）；截断（0.999→99、0.579→57）；sound 0.3→field 30、graph:false；global 0.5→applied、dB −1；music 0.5→RTPC 记录、gain applied:false；持久化往返；reset；GameMusicAudio.setRtpc 五通道（sound 25 graph:false；music 40 记录而 gain 拒绝；global 40 applied+mix；未知通道抛错）；music 60 拒绝后 graphRtpc 不动、global 40 仍生效。
3. **候选浏览器冒烟** `scripts/r40_av_smoke.mjs --snap tmp/snap-cand` → `results/r40-av-smoke-cand.json`：**27/27 PASS**。要点：
   - 默认加载 ready、native、帧 0/9487；模块装好（AudioVolume/__VOICE__/__R33_MUSIC__/表 284/0）。
   - 真实鼠标：#btn-prev → `?button_ui`（manifest name Play_Button_UI 0x60896e13，channel 8，duration 0.239 s，ctx running）；#btn-play 两次 2×`?button_ui`；#btn-statview → `?button_ui` 打开统计；统计页签 data-tab=2 → `?button_tab`；统计页脚返回 → `?button_select`。
   - 打开选项 Audio 页：四个音量滑杆显示 100%。真实鼠标点音乐滑杆约 45% → option 44、滑块文本 44%、RTPC music 44、增益链拒绝内点（applied:false, rtpc-curve-interior-unsupported），music engine `rtpc.music` 与之一致、`mix.musicDb` 仍 0；点声音滑杆约 30% → option 29、sfx_volume RTPC 29、graph:false。API setAudioVolumeSlider voice 0.7→70(vo_volume)、narrator 0.2→20(narrator_volume)；>1→100、0.999→99。
   - 选项画布页签（Graphics）真实点击 → `?button_tab` 并切页；底部“确认”真实点击 → `?button_select`、关闭、四项重新应用（music 99、sound 29、voice 70、narrator 20）；日志含 slider / set-volume / apply-options。刷新 → localStorage 恢复 99/29/70/20。global 0.5 → 主总线 RTPC 50、增益 applied、dB −50.15（含 state −2 dB 与 master −48.15 dB）；music 99 参数在、增益 musicDb 0（保持端点）。
   - 悬停 #btn-prev 无任何声音日志；DOM→widgetui 映射抽样（#btn-prev、.rg-check→commandpanel.json:ViewLock、#menu-open→menupanel.json:Menu）；全程无异常/console.error/网络失败。
4. **R39 既有冒烟回归** `scripts/r39_smoke.mjs --snap tmp/snap-cand` → `results/r40-r39smoke-cand.json`：**36/36 PASS**（默认加载、布局/字体、键盘步进、1× 播放、默认只 1×、?speedfit=1 速度槽、默认主菜单关闭/F10 开合、?mainmenu=0、?debug=1、无异常网络失败）。说明本次改动没有破坏现有默认行为。

备忘（测试口径）：真实点击画布滑杆的落点受 CDP 整数像素取整影响（期望 45% 实落 44.77%），故断言用“option = trunc(internal*100)、RTPC 值 ∈ [option, option+1)”的区间/一致性关系，不硬编码 45。

## 3. 决策（自行定断，供审阅）

1. **默认音量 = 100**：静态证据里没有新档案的默认选项整数；按既有 `DEFAULT_RTPC` 的决定取已证 0 dB 端点 100，不造衰减。
2. **音乐曲线内点仍不近似**：滑杆值写入 Wwise 参数（MUS-20 的行为：先存字段再写参数），但 Web Audio 增益链对 Exp1 内点保持上一可支持值并报告 `applied:false`；不拟合曲线。
3. **音效/人声/旁白无总线图**：只记录字段与参数值（graph:false），不新建总线、不造增益；页面上尚无 SFX/人声播放链路（规范 SFX-11 未证触发时机）。
4. **选项页滑杆落点直接入 `setSlider`**：没有把画布滑杆建成 DOM `<input>`；音量为画布页内的拖点，按内部 0..1 传写回调。点击音对画布页签/底部按钮用 `playWidget` 按 widgetui 控件名播放；滑杆本身无 ClickSound 字段，不发音。
5. **持久化用 localStorage**：原版选项是桌面文件；浏览器无桌面文件，用同整数（0..100）的 JSON 存储，使刷新/重开页面行为一致；不改任何原生配置。
6. **`?speed-group button`、`#btnStats` 原型控件**：没有对应原版控件名，保留角色映射（Normal / ButtonSwitchStatView），标 role-mapped；其余真实控件全部走 widgetui 表。
7. **保留 `data-click-sound`**：原 `audio-voice.js` 已有此钩子，候选保留并优先于 widgetui（供测试/特例），last is explicit attr.

## 4. 未证边界（未实现/未声明通过）

- **音乐音量曲线内点（Exp1）**：未求值；滑杆中间值只写参数，增益不变（直到回到 0 或 100 端点）。若需 1:1 听感，需从原版 Wwise 运行时（或 Wwise SDK 源码/官方文档公式+参考实现）取得 Exp1 插值并把公式落进 `audio-music.js` 后再放开。
- **听感**：未做真实听感判断；仅逻辑与数据链路、真实点击派发、Audit Hard checks。未启动原版游戏。
- **音效/人声/旁白总线的曲线与增益**：规范只有五个音量设置函数写参数；没有这三条总线的曲线数据（`audio-music-data.js` 只有 music 链 + master），因此没有增益实现；`sfx_volume` 等参数的写入值可在状态里查到（0..100）。
- **选项页其它控件**（Interface/Graphics/Game 的滑杆与复选）仍为离线原型；本次只改 Audio 四个音量滑杆。
- **鼠标悬停音**：原版数据从不写 MouseoverSound，默认事件 0 动作；未实现悬停发声是正确的数据边界，但引擎是否有其它悬停路径仍未解（VOI-04/07 未解）。
- **`?button_gfx` 在页面上的实际使用**：该键只在战役选择/挑战页出现（widgetui 实查），回放页没有对应控件，所以只补齐数据表与预取、单元验证可播；页面上没有可点击的 ?button_gfx 控件。
- **画布滑杆落点精度**：CDP 整数坐标导致 44.77% 而非 45%；内部换算与真实 callback 一致，不涉及实现近似。
- **声音输出设备/音量**：浏览器音频路由与平台混音未作为本次结论（Web Audio 层只验证到增益计算/派发/状态）。

## 5. 文件清单

- 候选 `cand/`（7 个文件，覆盖 public 同路径；哈希见 `cand.sha256`）：`app.js`、`audio-game-music.js`、`audio-voice.js`、`audio-volume.js`（新）、`audio-ui-sounds.js`（新，生成）、`index.html`、`mainmenu/options/options.js`。
- 脚本 `scripts/`：`gen_ui_sounds.py`、`unit.mjs`、`r40_av_smoke.mjs`、`r39_smoke.mjs`、`r30_lib.mjs`、`transport.mjs`。
- 结果 `results/`：`unit.json`、`r40-av-smoke-cand.json`、`r40-r39smoke-cand.json`；`diff/` 逐文件 diff；`widgetui-clicksound-rows.json`（284 行全量采样）。
- 快照 `snap/`（public 副本）、测试镜像 `tmp/snap-cand`（可重建）；截图 `shots/`；日志 `logs/`。

## 6. 清理

收工清理（见 `work/r40/CLEANUP-LOG.md` 追加行）：删除 `tmp/chrome-r30`（Chrome profile/缓存）与 `tmp/snap-cand`（277 MB 硬链接副本），保留 `cand/`、`snap/`、`scripts/`、`results/`、`diff/`、`shots/`、`logs/`、`REPORT.md`、`widgetui-clicksound-rows.json`。无 /tmp 临时文件产生。public/ 未改。
