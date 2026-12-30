# 接入建议（未应用 · sketch only）

> 状态：**仅提案，未写入任何生产文件**。任何一行落到 `playback/game-ui/public/` 之前都需要 owner 复核、测试与单独验收。
> 背景：默认路径目前没有 AudioContext 音频（见 `../REPORT` §4）；事件触发数据只有推断版；真实输出在本轮锁屏环境不可得。

## 0. 目标与边界

目标是把「静态候选链（B3a 已过）」推进到「可测量的实时播放」：每个事件触发 → 选一个候选 → 在**真实默认输出**上播 → 记录触发时刻、非静音起始、持续时间、onended。  
**不要**把这个提案或 fake/null sink 的实测当作 B1/B3b/B4a/B4b/B6 通过：B3b 还要求触发时刻真值，B6 还要人耳听感，B1/B4a 要求默认输出设备。

## 1. 需要改的三处（按依赖顺序）

### A. `public/audio-engine.js`：`playEvent(eventIdHex, opts)`（缺）

现状（实测）：`AudioEngine` 只有 `loadManifest` / `decodeUrl` / `playBuffer` / `stopAll` / `measurePlayback` / `contextInfo` / `dispose`（见 `playback/game-ui/public/audio-engine.js:73-164,226,415`）。没有「事件 id → 候选选择 → 起播 → trace」的方法。

建议新增（示意，字段名以实际 `audio-engine.js` 内部为准）：

```js
// proposed for public/audio-engine.js — NOT applied
// 选候选策略：MVP 先确定性 candidateIndex（或按 DAT weight 扩充）；每次调用必须记下 candidate_index。
async playEvent(eventIdHex, { gain = 0.6, candidateIndex = 0, when = 0 } = {}) {
  if (!this.manifest) throw new Error('manifest not loaded');
  const ev = this.manifest.events.find((e) => e.event_id_hex === eventIdHex);
  if (!ev || !ev.candidates || !ev.candidates.length) throw new Error('unknown/empty event ' + eventIdHex);
  const i = ((candidateIndex % ev.candidates.length) + ev.candidates.length) % ev.candidates.length;
  const cand = ev.candidates[i];
  const dec = await this.decodeUrl(cand.wav);                 // manifest candidate has `wav` (/audio/sfx/...)
  const buffer = dec.buffer ?? dec;
  const offset = 0;                                           // 或复用 loudestOffset 逻辑，起播偏移须随 trace 记录
  const trace = {
    event_id_hex: eventIdHex, media_id: cand.media_id,
    candidate_index: i, candidate_count: ev.candidates.length,
    offset_s: offset, gain,
    trigger_ctx_s: this.ctx.currentTime, trigger_wall_ms: performance.now(),
    device: this.contextInfo(),                               // 必须带 outputLatency/baseLatency
  };
  const handle = this.playBuffer(buffer, { offset, gain, when });
  return { handle, trace, buffer, media_id: cand.media_id };
}
```

配套（可放 `audio-engine.js` 或独立 probe）：每次 `playEvent` 用 **独立 AnalyserNode**（`smoothingTimeConstant=0`，`fftSize=1024`，48 kHz 下一个窗口 ≈ 21.3 ms）接在 SFX bus 上，8 ms 轮询；`firstNonSilent` = 第一个 `getFloatTimeDomainData` RMS > 1e-4 的 tick（相对 dispatch 的 ctx/wall 时刻分别记）；同时挂 `onended`。`trigger_ctx_s` 在 dispatch 当下取，`firstNonSilent` 的延迟包含分析窗填充 + 轮询粒度，门限应留 ≥ 1 窗 + 2 轮询（约 35–40 ms），本 demo 的 null-sink 观测为 8.8–18.8 ms wall。

### B. `public/app.js`：把触发接进 replay（缺）

现状（实测）：`app.js` 是**回放查看器**（3059 行）；`tick(now)`（约 1995–2022）按 `ST.timeline.frameTimes` 推进 `ST.frame` 并调用 `musicSync(now)`。音频只有 4 首 BGM 的 `<audio>` 预览：`new Audio()` 在 2708 行，`MUSIC_TRACKS` 2703 行附近，`musicSync` 2724 行，`setMusicEnabled` 2751 行。**默认路径没有 AudioContext、没有 SFX、没有事件分发**。

示意接入点（未应用）：

```js
// proposed for public/app.js — NOT applied
import AudioEngine from './audio-engine.js';
const audio = new AudioEngine();
let audioReady = false;
async function audioInit() { await audio.init(); await audio.loadManifest('/audio/manifest.json'); audioReady = true; }
const audioTrace = [];   // 或 POST 到证据服务；正式版由验收 harness 收集

function dispatchAudioForFrame(f) {
  if (!audioReady) return;
  const rows = (window.__AUDIO_TRIGGERS_BY_FRAME__ || {})[f] || []; // 见 C，按 frame 分桶
  for (const row of rows) {
    const hex = '0x' + (row.eventId >>> 0).toString(16).padStart(8, '0');
    audio.playEvent(hex, { gain: 0.6 }).then(({ trace }) => {
      audioTrace.push({ ...trace, frame: f, timeMs: row.timeMs, entityId: row.entityId,
                        trigger: row.trigger, spriteId: row.spriteId, activeFrame: row.activeFrame });
    }).catch((e) => audioTrace.push({ error: String(e), frame: f, row }));
  }
}

// tick() 内：替换 `if (f !== ST.frame) showFrame(f);` 为
//   if (f !== ST.frame) { const prev = ST.frame; showFrame(f);
//     for (let k = prev + 1; k <= f; k++) dispatchAudioForFrame(k); }
// 手动 stepBy(d) 时对目标帧也可选择是否分发；由触发语义决定（目前未定）。
// 注意：tick 会一次跨多帧（先前观察 rAF 66.7 ms vs 帧 50 ms），必须补发 prev+1..f，
// 不能只看当前帧；否则会漏事件，而且"触发时刻"会晚一帧以上。
```

### C. 触发数据：把离线推断行做成按 frame 的调度表（缺）

现状：`playback/audio/round2/evidence/state-audio-triggers.raw.json.gz`（约 106.9 MB 解压）含 419,313 条 slot 级行；字段 `frame,timeMs,entityId,masterId,ownerId,entityType,spriteId,pictName,trigger,slot,activeFrame,eventId,flags,soundNum`。`eventId` 是 uint32 十进制，需转 8 位十六进制（例：1893274449 = 0x70d91351）。`STATE-AUDIO-TRIGGERS.md` 明确：触发规则（mainSoundEvent 是否每次激活都播、soundList 是否每圈都播）是**推断而非引擎文档**；419,313 是「若规则成立」的候选。

- 加载策略：启动时一次性读入并 `frame → rows` 分桶（或预生成紧凑 JSON/二进制）；原始行有同帧重复（一个 sprite 同帧 16 个相同槽），**去重策略必须显式决定并写进证据**（按 `frame, entityId, spriteId, trigger, activeFrame, eventId, slot`？）。
- `window.__AUDIO_TRIGGERS_BY_FRAME__` 只是示意；正式实现可用模块/静态文件；**不要改动 `playback/audio/round2` 原始证据**。
- 关键：接入它只提高「分发/实际播放」证据；`trigger_time_verified` 仍是 **0/44**，除非另行证明触发时刻真值（参考录像对齐、独立触发真值或 owner 认可的判定）。

## 2. 建议的 trace 记录（对账/写报告用）

```json
{"event_id_hex":"0x70d91351","media_id":"0x0110e4aa","candidate_index":0,"candidate_count":10,
 "frame":123,"timeMs":4567.8,"entityId":9628,"trigger":"soundList_frame","spriteId":19537,"activeFrame":20,
 "trigger_ctx_s":12.34,"trigger_wall_ms":45678.9,"offset_s":0,"gain":0.6,
 "ticks":112,"nonSilentTicks":105,"rmsMax":0.068,"rmsMaxDbfs":-23.33,"peakMax":0.125,"peakDbfs":-18.04,
 "firstNonSilent":{"afterTriggerCtxMs":16.0,"afterTriggerWallMs":18.8},
 "onended":{"fired":true,"ctxElapsedMs":501.3,"wallElapsedMs":501.6},
 "device":{"sink":"default","fake_stream":false,"hardware_output":true,"sampleRate":48000,"outputLatency":null},
 "gate_valid":false}
```

`gate_valid` 只有在无 fake/null 标志、默认输出、`ctx` 与 wall 同步、且（若用于 B3b）触发真值已认可时才可为 true；fake/null-sink 的行必须 `gate_valid:false` 并带 `fake_stream:true`。

## 3. 接纳/证明顺序

1. 解锁 macOS → 无 fake 标志跑 `clock`（真实默认输出）：`clockFlowed=true` 才算硬件能拉流。
2. 同一真实输出跑 `playback`（手选 SFX 0x0110e4aa + BGM A）：`nonSilentTicks>0` 且 `onended`。
3. 全量：324 SFX 候选（B1），378 候选实时（B4b），4 BGM（B4a）。
4. 接 A/B/C 以上；按事件统计「已分发」「真实非静音」「触发时刻已验证」三列，**不要合成一个数**。
5. 人耳听感（B6）由能看到/能听的人完成，本实验不声明。

## 4. 本目录的验证 demo（已跑，但与生产无关）

`../scripts/trigger.html` + `../scripts/playback.html` 演示了上面的测量面（AnalyserNode 独立、触发前后 ctx/wall、firstNonSilent、onended、设备类别）；3 个**手选/定时器合成**触发在 null-sink 下全部非静音（见报告 §4.3），无触发默认输出对照 0/3。它只证明测量仪器可用，**不**证明游戏事件触发、**不**证明 44 规则、**不**证明可听。
