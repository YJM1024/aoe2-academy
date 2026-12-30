#!/usr/bin/env node
// Unit test for R40-AV candidate modules (pure functions + VolumeState with a fake music engine).
// Imports the candidate files from work/r40/audio-volume/tmp/snap-cand (snapshot of public + cand overlay).
import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath, pathToFileURL } from 'node:url';
const DIR = path.dirname(fileURLToPath(import.meta.url)); const ROOT = path.join(DIR, '..'); const SNAP = path.join(ROOT, 'tmp', 'snap-cand');
const out = []; const check = (name, ok, detail = '') => { out.push({ name, ok: !!ok, detail }); console.log((ok ? 'PASS ' : 'FAIL ') + name + (ok ? '' : '  [' + detail + ']')); };
const VM = await import(pathToFileURL(path.join(SNAP, 'audio-volume.js')).href);
const MU = await import(pathToFileURL(path.join(SNAP, 'audio-music.js')).href);
const GM = await import(pathToFileURL(path.join(SNAP, 'audio-game-music.js')).href);
const VO = await import(pathToFileURL(path.join(SNAP, 'audio-voice.js')).href);
check('module exports', typeof VM.VolumeState === 'function' && typeof VO.clickSoundFor === 'function' && typeof GM.GameMusicAudio === 'function');

// --- widgetui table loaded in a tiny global (Node has no window): emulate window.AUDIO_UI_SOUNDS ---
const uiSrc = fs.readFileSync(path.join(SNAP, 'audio-ui-sounds.js'), 'utf8');
const t = {}; new Function('window', uiSrc)(t); globalThis.AUDIO_UI_SOUNDS = t.AUDIO_UI_SOUNDS;
check('widgetui table counts', t.AUDIO_UI_SOUNDS.clickSoundRows === 284 && t.AUDIO_UI_SOUNDS.mouseoverSoundFieldOccurrences === 0 && t.AUDIO_UI_SOUNDS.clickSoundCounts['?button_gfx'] === 65, JSON.stringify(t.AUDIO_UI_SOUNDS.clickSoundCounts));
check('widgetui entry lookup', VO.uiWidgetEntry('commandpanel.json:PreviousChapter').clickSound === '?button_ui' && VO.uiWidgetEntry('screenoptions.json:AudioButton').clickSound === '?button_tab' && VO.uiWidgetEntry('commandpanel.json:ViewLock').clickSound === null && VO.uiWidgetEntry('nope.json:X') === null, '');
check('normalizeClickSound default/no sound', VO.normalizeClickSound(undefined, false).key === '?button_select' && VO.normalizeClickSound('no sound', true).silent === true && VO.normalizeClickSound('', true).silent === true, '');

function elFor(sel, dataset = {}, tag = 'BUTTON') { return { tagName: tag, dataset, _sel: [sel], matches(s) { return this._sel.includes(s); } }; }
const cs = (sel, ds, tag) => VO.clickSoundFor(elFor(sel, ds, tag));
check('play button -> ?button_ui (widgetui Pause)', cs('#btn-play').key === '?button_ui' && cs('#btn-play').widget === 'commandpanel.json:Pause', JSON.stringify(cs('#btn-play')));
check('speed-btn slow/normal/fast/faster all -> ?button_ui', ['slow', 'normal', 'fast', 'faster'].every((s) => { const e = { tagName: 'BUTTON', _sel: ['.speed-btn', '.speed-btn[data-slot="' + s + '"]'], dataset: { slot: s }, matches(x) { return x === '.speed-btn' || x === '.speed-btn[data-slot="' + s + '"]'; } }; return VO.clickSoundFor(e).key === '?button_ui'; }), '');
check('stat view -> ?button_ui', cs('#btn-statview').key === '?button_ui', JSON.stringify(cs('#btn-statview')));
check('checkbox rg-check -> base default ?button_select (widgetui CheckBox has no ClickSound)', cs('.rg-check', { check: 'viewlock' }).key === '?button_select' && cs('.rg-check', { check: 'demoloop' }).widget === 'commandpanel.json:DemoLoop', JSON.stringify(cs('.rg-check', { check: 'fogofwar' })));
check('stats tab -> ?button_tab', cs('.st-tab', { tab: '1' }).key === '?button_tab' && cs('.st-tab', { tab: '6' }).widget === 'screenachievements.json:ButtonTimelineTab', JSON.stringify(cs('.st-tab', { tab: '2' })));
check('stats footer -> base default ?button_select', cs('.st-btn', { st: 'back' }).key === '?button_select' && cs('.st-btn', { st: 'replay' }).widget === 'screenachievements.json:ButtonPlayAgain', JSON.stringify(cs('.st-btn', { st: 'back' })));
check('menu-open -> ?button_ui (menupanel Menu)', cs('#menu-open', {}, 'IMG').key === '?button_ui' && cs('#menu-open', {}, 'IMG').widget === 'menupanel.json:Menu', JSON.stringify(cs('#menu-open', {}, 'IMG')));
check('end buttons -> base default ?button_select', cs('#end-return').key === '?button_select' && cs('#end-leave').widget === 'dialogendgame.json:ButtonLeave', '');
check('restart confirm yes/no -> base default ?button_select', cs('#rc-yes').key === '?button_select' && cs('#rc-no').widget === 'dialogconfirmrestartreplay.json:ButtonNo', '');
check('mm-close -> base default ?button_select', cs('#mm-close').key === '?button_select', JSON.stringify(cs('#mm-close')));
check('unknown plain button -> default ?button_select; unknown non-button -> silent', VO.clickSoundFor(elFor('#whatever')).key === '?button_select' && VO.clickSoundFor(elFor('#whatever', {}, 'DIV')).silent === true, '');
check('data-click-sound override (no sound) -> silent', (() => { const e = elFor('#btn-play'); e.dataset.clickSound = 'no sound'; return VO.clickSoundFor(e).silent === true; })(), '');
check('missing widget ref -> source widgetui-missing', (() => { const e = { tagName: 'BUTTON', dataset: { uiWidget: 'nope.json:X' }, matches() { return false; } }; return VO.clickSoundValue(e).source === 'widgetui-missing'; })(), '');
check('button_gfx resolves through manifest (existing voice manifest)', (() => { const vm = JSON.parse(fs.readFileSync(path.join(SNAP, 'audio', 'voice-manifest.json'), 'utf8')); const r = VO.resolveSoundKey(vm, '?button_gfx'); return r.status === 'ok' && r.entry.key === 'button_gfx'; })(), '');
check('button_mouseover manifest = zero actions (VOI-04) -> silent', (() => { const vm = JSON.parse(fs.readFileSync(path.join(SNAP, 'audio', 'voice-manifest.json'), 'utf8')); const r = VO.resolveSoundKey(vm, '?button_mouseover'); return r.status === 'silent' && r.entry.key === 'button_mouseover'; })(), '');

// --- VolumeState with fake music engine + fake persistence ---
let saved = null; let calls = [];
const fakeApi = { setRtpc(ch, v) { calls.push([ch, v]); if (ch === 'music' && v > 0 && v < 100) return { applied: false, reason: 'rtpc-curve-interior-unsupported', rtpc: {} }; if (ch === 'global' || ch === 'music') return { applied: true, mix: { totalDb: -1 }, rtpc: {} }; return { applied: true, graph: false, reason: 'no-bus-graph-for-channel', rtpc: {} }; } };
const persist = { load: () => saved, save: (o) => { saved = JSON.parse(JSON.stringify(o)); } };
const vs = new VM.VolumeState({ musicApi: () => fakeApi, persist });
check('defaults: four options 100, five rtpc 100', vs.options.music === 100 && vs.options.sound === 100 && vs.options.voice === 100 && vs.options.narrator === 100 && vs.rtpc.global === 100 && vs.rtpc.music === 100, JSON.stringify(vs.options));
check('option ids {4,5,9,53}', VM.VOLUME_OPTION_IDS.music === 4 && VM.VOLUME_OPTION_IDS.sound === 5 && VM.VOLUME_OPTION_IDS.voice === 9 && VM.VOLUME_OPTION_IDS.narrator === 53, '');
check('slider names', VM.VOLUME_SLIDERS.music === 'MusicVolume' && VM.VOLUME_SLIDERS.sound === 'SoundVolume' && VM.VOLUME_SLIDERS.voice === 'VoiceVolumeSlider' && VM.VOLUME_SLIDERS.narrator === 'NarratorVolumeSlider', '');
calls = []; vs.applyOptions();
check('MUS-16 applyOptions calls four setters with option/100', calls.length === 4 && calls.map((c) => c[0]).join(',') === 'music,sound,voice,narrator' && calls.every((c) => c[1] === 100), JSON.stringify(calls));
calls = []; let r = vs.setSlider('MusicVolume', 0.45);
check('MUS-19 setSlider(0.45): option 45, internal 0.45, rtpc 45.0, rtpc id music', vs.options.music === 45 && r.internal === 0.45 && r.option === 45 && Math.abs(r.rtpcValue - 45) < 1e-9 && r.rtpcInt === 45 && r.rtpc === MU.VOLUME_RTPC.music.rtpc && Math.abs(calls[0][1] - 45) < 1e-9, JSON.stringify(r));
check('MUS-19 clamp: -2 -> 0, 9 -> 1 -> option 100', vs.setSlider('SoundVolume', -2).option === 0 && vs.setSlider('SoundVolume', 9).option === 100 && vs.options.sound === 100, '');
check('MUS-19 trunc 0.999 -> 99; 0.579 -> 57', (() => { const a = vs.setSlider('VoiceVolumeSlider', 0.999).option; const b = vs.setSlider('VoiceVolumeSlider', 0.579).option; return a === 99 && b === 57; })(), '');
check('readSlider option /100', Math.abs(vs.readSliderOption('music') - 0.45) < 1e-12 && vs.getOption('NarratorVolumeSlider') === 100, '');
calls = []; r = vs.setVolume('sound', 0.3);
check('sound setter: field 30, rtpc 30 (float), graph false (no SFX bus graph)', Math.abs(r.field - 30) < 1e-9 && Math.abs(r.rtpcValue - 30) < 1e-9 && r.rtpcInt === 30 && r.gain.applied === true && r.gain.graph === false, JSON.stringify(r));
r = vs.setVolume('global', 0.5);
check('global setter: 50 -> applied with mix', Math.abs(r.rtpcValue - 50) < 1e-9 && r.gain.applied === true && r.gain.db === -1, JSON.stringify(r));
r = vs.setVolume('music', 0.5);
check('music 50: RTPC recorded, gain refused (Exp1 interior unverified)', Math.abs(vs.rtpc.music - 50) < 1e-9 && r.gain.applied === false && r.gain.reason === 'rtpc-curve-interior-unsupported', JSON.stringify(r));
const vs2 = new VM.VolumeState({ musicApi: () => fakeApi, persist });
check('persist round-trip of option integers', vs2.options.music === 45 && vs2.options.sound === 100 && vs2.options.voice === 57 && vs2.options.narrator === 100, JSON.stringify(vs2.options));
check('resetToDefaults back to 100', vs2.resetToDefaults().music === 100 && vs2.options.narrator === 100, '');
const gm = new GM.GameMusicAudio({ enabled: false });
r = gm.setRtpc('sound', 25);
check('GameMusicAudio.setRtpc sound/voice/narrator accepted (no throw), graph false recorded', r.applied === true && r.graph === false && gm.rtpc.sound === 25, JSON.stringify(r));
r = gm.setRtpc('music', 40);
// R43: music interior values are now evaluated (Exp1 float32 + log dB scaling), so the gain chain applies them.
check('GameMusicAudio.setRtpc music 40: value recorded, gain APPLIED with graph (R43 Exp1 interior)', r.applied === true && r.graph === true && gm.rtpc.music === 40 && gm.rtpc.global === 100 && gm.state().mix.musicDb === MU.musicVolumeCurveDb(40), JSON.stringify(r));
gm.setRtpc('music', 100);
r = gm.setRtpc('global', 40);
check('GameMusicAudio.setRtpc global 40: applied + mix', r.applied === true && gm.rtpc.global === 40 && r.mix.ok === true, JSON.stringify(r));
r = gm.setRtpc('music', 60); check('music 60 applied with graph (R43); global 40 still applies', r.applied === true && r.graph === true && gm.graphRtpc.music === 60 && gm.graphRtpc.global === 40, JSON.stringify(gm.graphRtpc));
gm.rtpc.music = 100;
let threw = false; try { gm.setRtpc('nope', 1); } catch (e) { threw = true; }
check('unknown channel throws', threw, '');
const ok = out.every((c) => c.ok);
fs.mkdirSync(path.join(ROOT, 'results'), { recursive: true });
fs.writeFileSync(path.join(ROOT, 'results', 'unit-audio-r43.json'), JSON.stringify({ schema: 'r43-merge-audio-unit-r43/1', generatedAt: new Date().toISOString(), ok, pass: out.filter((c) => c.ok).length, total: out.length, checks: out }, null, 2));
console.log('UNIT', ok ? 'PASS' : 'FAIL', out.filter((c) => c.ok).length + '/' + out.length);
process.exit(ok ? 0 : 1);
