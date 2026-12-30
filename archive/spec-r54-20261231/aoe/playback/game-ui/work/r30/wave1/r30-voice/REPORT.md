# R30 界面提示音与语音（VOI）报告

> 2026-12-26 21:30（CST）· 轨道 `r30-voice`（父 `lead`，树 `tree-6ea798a7a5b603dd`）· 第二波第一轮。
> 改动只落在 `playback/game-ui/work/r30/wave1/r30-voice/snap/`；`playback/game-ui/public/` 未改；未启动 Chrome/GPU；未删除任何工作区文件，未提交 git。

## 1. 结论

网页回放器第一次真正能按原版的声音规则发出界面提示音了：点击回放控制条、速度按钮、统计页标签与按钮、主菜单、结束提示按钮时，页面会播放从游戏自带声音库解出的原始采样，而不再是一点声音都没有。规范中界面按钮音、提示音名称解析、按钮字段缺省值这几条（VOI-01、02、04、05、06、07）已按原版程序与数据落实，46 个游戏自带提示音已完整转为页面可直接播放的文件，其余 7 个按其原版状态如实标为「不发声」或「尚未解析」。

有两件事没有证据，因此**没有做**：一是原版「选中单位语音」与「训练完成语音」的触发时机（原版程序中的调用点尚未定位，现有规范明确为未解），本轮只交付了单位到声音事件的对照表，不接入播放；二是旁白（Narrator）的播放规则与事件名称，全部规范中只有音量滑块这一处痕迹，没有内容可接。

## 2. 交付物（均在 `playback/game-ui/work/r30/wave1/r30-voice/snap/`）

| 文件 | 作用 |
|---|---|
| `audio-voice.js`（新增） | 纯模块：声音键解析（VOI-01/02）、控件点击音字段归一化（VOI-05/06）、Web Audio 播放器 `VoiceAudio`、全局点击监听 `installVoiceUI`，调试接口 `window.__VOICE__`。不改 `app.js`。 |
| `audio/voice-manifest.json`（新增） | 53 条声音键表：键 → 事件名 → 事件编号 → 候选音源 → 解码结果（路径、采样率、声道、时长、字节数、sha256、WEM 哈希）。 |
| `audio/voice/*.wav`（新增，46 个） | 从根 `wwise/Base.pck` 第 0 号 bank 的嵌入 WEM 直接解出的 46 个提示音/按钮音。无重绘、无合成、无增益改动（Web Audio 声道增益 1.0）。 |
| `audio/unit-voice.json`（新增） | DAT 中 1166 个单位行的选中音事件编号与 808 个训练音事件编号对照（106 / 71 个不同事件）。**只是对照表，不触发播放**（见 §4）。 |
| `index.html`（+2 行） | 在 `app.js` 之后加 `<script type="module" src="/audio-voice.js">`，模块自行安装点击监听。一行注释。 |
| `../tools/voice_build.py`、`../tools/wem2wav.cjs` | 构建脚本：读游戏数据生成清单并解码。可重复运行。 |
| `../tools/test_voice.mjs`、`../tools/test_voice_player.mjs` | 自测：分别 224 与 13 条断言，均通过。 |

`snap/app.js`、`app.css`、`audio-engine.js`、`audio-test.html`、`ui-fonts.js`、`audio/manifest.json`、`audio/sfx/` 与基线逐字节一致（`diff` 确认）。

### 声音键解析（VOI-01/02）

`resolveSoundKey(manifest, ref)`：
- `?key` → 在 `sounds.json` 的 `sound_list` 找事件名（`button_tab` → `Play_Button_Paper`），再对事件名做小写 FNV-1 32 位哈希得事件编号；例 `Play_Button_Select` → `0x7946f0c9`。
- `?key` 不在表中 → 按原名当事件名（规范 VOI-05 备注里按钮类构造路径写入的 `?play_button_select` 即走此回退，哈希后与 `button_select` 同一事件）；本模块对 `?` 前缀的回退做法是：去掉 `?` 后按同一哈希规则找已知事件；仍找不到返回 `unknown_key`。
- 不以 `?` 开头 → 直接当事件名哈希。
- 事件存在但动作数为 0 → `silent`（`button_mouseover`）。
- 事件存在但音源不唯一或无 → `unresolved` / `not_in_root_bank`，不猜、不播。

### 按钮点击音（VOI-05/06/07）

`clickSoundFor(button)` 按控件对应的原版界面 JSON 取值：
- 回放控制条 `.rg-btn`（上一帧、下一帧、重播、播放/暂停、四档速度）→ `?button_ui`（commandpanel.json ReplayButtons 的 PreviousChapter/NextChapter/Restart/Pause/Slow/Normal/Fast/Faster 均写 `?button_ui`）。
- 原型附加的进度条速度按钮、统计入口按钮、菜单图标 → 按角色对应到同一用途的原版控件，同样 `?button_ui`（这是原型控件的角色映射，不是原版直接数据，报告如实注明）。
- 统计页标签 `.st-tab` → `?button_tab`（screenachievements.json 的 Button*Tab）；统计页页脚 `.st-btn` → `?button_select`（页脚按钮 JSON 未写 ClickSound，走基类缺省）。
- 主菜单条目 `.mm-item`、关闭 `.mm-close`、结束提示 `.end-btn` → `?button_select`（dialogingamemenu.json / dialogendgame.json 未写 ClickSound，走缺省）。
- 任意按钮可通过 `data-click-sound="…"` 属性显式指定（等同界面 JSON 的 ClickSound 字段）；值为 `no sound` 或空串 → 静音。
- 未命中规则的原生 `<button>` → 基类缺省 `?button_select`；非按钮元素不发声。被禁用（`disabled` 或 `aria-disabled="true"`）的按钮不发声。
- 悬停不发声：全部 133 个界面 JSON 无处写 `MouseoverSound`，其缺省事件 `Play_Button_Mouseover` 动作数为 0。

点击监听挂在整个文档的捕获阶段，因此即便某个按钮自己的处理函数调用了 `stopPropagation`，声音也不会被吞掉。

### 播放（VOI-03/04 与 CONTINUATION 1.1）

- Web Audio：首次手势（`pointerdown`/`keydown`）时才创建或恢复音频上下文；预取只在网络层，不创建上下文，所以不违反浏览器自动播放限制。
- 每次派发成功后在所属通道计数加一，播放结束回调减一；`isChannelBusy(channel)` 对应原版查询 `0x102b07cbc`。通道号只做记账：按钮 8、通知 9、主提示 7、骂阵 11。
- **没有**加入全局并发上限、优先级或节流——规范明确原版不存在这些规则。
- 声道增益固定 1.0；不应用音乐/音效/语音音量设置，因为现有页面的音量设置本身也没有接（`r30-sfx`/`r30-music` 的范围），这里不另造一套。
- 派发返回记录而非抛错：`playing / silent / unresolved / not_in_root_bank / unknown_key / audio-unavailable / decode-failed`，可在 `window.__VOICE__.audio.log` 查看最近 200 条。

### 对局提示音

本轮不猜对局事件的触发时机：原型里没有原版的事件编号→提示音分派（VOI-09 的 169 项事件跳转表只还原了声音键这一侧），也没有实时产生的提示事件。因此提示音（`?notification`、`?error`、`?under_attack_town`、`?victory`、`?defeat`、`?age_up` 等 46 个中的其余）以**显式接口**提供：

```js
window.__VOICE__.play('?victory', { channel: 9 });   // 或 '?under_attack'、'?notification'…
```

通道 9 为通知、7 为主提示（CONTINUATION 1.1）。原版中「科技完成在 `?tech_researched` 与 `?age_up` 间二选一」「胜负在 `?victory`/`?defeat` 间二选一」等条件分支已核实（VOI-10、11），但条件寄存器的语义未解，接口要求调用方给出明确键，不在本模块里按猜测的条件自选。

## 3. 校验记录

| 项 | 结果 |
|---|---|
| `node --check snap/audio-voice.js` | 通过 |
| `node tools/test_voice.mjs` | 224 条断言通过：53 个事件编号逐一与该条目的名称哈希一致；46 个 WAV 的 RIFF 头、字节数与清单一致；`?` 查表、`?` 回退、裸事件名、静音、多音源不猜、他 bank；规则表对假 DOM 控件的映射与覆盖 |
| `node tools/test_voice_player.mjs` | 13 条断言通过：假 AudioContext 下的派发、解码、通道在播计数增减、多通道同时在播无全局上限、静音/未解析不播 |
| `node tools/test_voice_install.mjs` | 通过：模块加载即自动安装；文档捕获阶段的点击把回放控制按钮派发为按钮音（通道 8）；禁用、`aria-disabled` 与非按钮元素不发声；`pointerdown`/`keydown` 时才创建上下文 |
| 46 个 WAV 电平抽查 | 全部非静音（峰值 483–32735）；格式 16 位 PCM，采样率 22050/44100/48000，单/双声道保持原样 |
| 未做 | 浏览器实听与页面实点（按任务约束不启动 Chrome）；用户听感未签章 |

## 4. 未做与开放项

1. **选中/训练单位语音的触发时机未解。** 规范（THIRD.md §4）指出 13 个使用变体抽取器的函数均无直接调用者，选中音触发点尚未在原版可执行文件中定位。`audio/unit-voice.json` 只给出「单位行 → 事件编号」的对照（1166 行选中、808 行训练），没有播放调用；等 `lead` 或后续轨道确认触发规则后再接。
2. **单位语音的变体抽取**归 `r30-sfx`（`audio-sfx.js` 的 `selectVariant`）；本模块不重复实现，也不调用。该模块的数据只覆盖 44 个对局状态事件，单位表需另行提供。
3. **7 个未解/不可播的键**：`button_mouseover`（事件壳、0 动作，静音）；`civ_jingle`、`crusades`、`mercenaries` 不在根第 0 号 bank（在其他 bank，加载条件未核）；`under_attack_conversion`（2 个候选）、`under_attack_animals`（4 个候选）、`random_laugh`（6 个候选）音源不唯一，而 Wwise 选择/随机容器的分支规则尚未解析，不猜测。
4. **`?` 不在表中时的最终回退去向**，规范原文为「尚未追到该分支的最终返回值」；本模块采用可验证的名称哈希回退（可被 VOI-05 备注的 `?play_button_select` 一例印证），其余未知键报 `unknown_key` 不发声。
5. **旁白（Narrator）**：全规范只有音量滑块与 `narrator_volume` 这一处痕迹，没有旁白事件的名称、触发时机或语音包数据；本机安装也没有中文语言层（`wwise/zh/` 缺失）。未实现，需在 Windows 安装取中文语音包并另行分析。
6. **对局事件与提示音的自动对应（VOI-09 的 169 项分派）** 只有声音键一侧，事件编号→语义未逐条还原；本模块提供接口，不自动触发。
7. **音量设置**：未接 `MusicVolume/SoundVolume/VoiceVolumeSlider/NarratorVolumeSlider` 与四个音量总线；属于音乐/设置轨范围。

## 5. 给集成的提示

- 只需把 `r30-voice/snap/` 里新增的 `audio-voice.js`、`audio/voice-manifest.json`、`audio/unit-voice.json`、`audio/voice/` 和 `index.html` 的那两行并入目标树即可；`app.js` 与其它文件没有改。
- 若目标树已有自己的 `index.html`，把 `<script type="module" src="/audio-voice.js"></script>` 放在 `/app.js` 之后、`</body>` 之前即可。
- 调试：`window.__VOICE__.play('?button_ui')`、`window.__VOICE__.clickSoundFor(document.querySelector('#btn-play'))`、`window.__VOICE__.audio.log`。
- 模块用 `import.meta.url` 解析 `./audio/voice-manifest.json`，要求 `audio-voice.js` 与 `audio/` 目录在同一层（与 `app.js` 同级）。
- 若集成方需要手动接入而不是自动安装：`import { installVoiceUI } from './audio-voice.js'; installVoiceUI({ manifestUrl })`，返回值即 `window.__VOICE__` 同款对象；模块在浏览器中加载时会自动调用一次 `installVoiceUI()`。
