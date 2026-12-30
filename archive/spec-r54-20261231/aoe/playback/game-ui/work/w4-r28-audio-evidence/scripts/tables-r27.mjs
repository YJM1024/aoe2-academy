// W4-R27: turn evidence/r27-numbers.json into markdown tables for the report (evidence/r27-tables.md).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(HERE, '..');
const P = process.env.W4_EV_PREFIX || 'r27-';
const N = JSON.parse(fs.readFileSync(path.join(WORK, 'evidence', P + 'numbers.json'), 'utf8'));
const f = (v, d = 2) => v == null ? '—' : (typeof v === 'number' ? (Math.round(v * 100) / 100).toFixed(d) : String(v));
const L = [];
L.push('| act | URL | mode | loadState | ctx | running 样本 | playing∩running | RMS均值 dBFS | RMS min..max | signal样本 | audio请求（plan/sfx/web/js） | 旧<audio> |');
L.push('|---|---|---|---|---|---|---|---|---|---|---|---|');
for (const [k, v] of Object.entries(N.acts)) {
  if (v.error) { L.push(`| ${k} | ERROR ${v.error} | | | | | | | | | | |`); continue; }
  const m = v.music || {};
  L.push(`| ${k} | \`${(v.url || '').replace(/^http:\/\/127\.0\.0\.1/, '')}\` | ${v.rt?.mode ?? '—'} | ${v.rt?.loadState ?? '—'} | ${v.rt?.ctx?.state ?? '—'} | ${v.runningSamples} | ${v.playingRunningSamples} | ${f(v.rmsPlayingRunning.meanDbfs)} | ${f(v.rmsPlayingRunning.minDbfs)}..${f(v.rmsPlayingRunning.maxDbfs)} | ${v.rmsPlayingRunning.signalSamples} | ${v.reqByKind.plan}/${v.reqByKind.sfx}/${v.reqByKind.audioWeb}/${v.reqByKind.engineJs} | ${m.src ? (m.src + ' plays=' + m.plays + ' paused=' + m.paused + ' t=' + m.currentTime) : '—'} |`);
}
L.push('');
L.push('| act | AudioContext created/resumed | stats (kept/scheduled/throttled/droppedLate/droppedVoiceCap) | maxVoicesSeen | bgm | musicKeys.realtime |');
L.push('|---|---|---|---|---|---|');
for (const [k, v] of Object.entries(N.acts)) {
  if (v.error) continue;
  const s = v.rt?.stats || {};
  L.push(`| ${k} | ${v.ac ? v.ac.created : 0}/${v.ac ? v.ac.resumed : 0} | ${s.kept ?? '—'}/${s.scheduled ?? '—'}/${s.throttled ?? '—'}/${s.droppedLate ?? '—'}/${s.droppedVoiceCap ?? '—'} | ${v.rt?.maxVoicesSeen ?? '—'} | ${v.rt?.bgm ? JSON.stringify(v.rt.bgm) : '—'} | ${v.musicKeys.includes('realtime') ? 'yes' : 'no'} |`);
}
L.push('');
L.push('A6 BGM tracks (promote default):');
L.push('');
L.push('| track | frame | playing∩running | RMS均值 | min..max | signal | bgm tracks seen | maxActive | droppedLate/cap/throttled | kept/scheduled | maxVoicesSeen |');
L.push('|---|---|---|---|---|---|---|---|---|---|---|');
for (const [id, v] of Object.entries(N.A6)) {
  const s = v.rtEnd?.stats || {};
  L.push(`| ${id} | ${v.frame} | ${v.playingRunningSamples} | ${f(v.rmsPlayingRunning.meanDbfs)} | ${f(v.rmsPlayingRunning.minDbfs)}..${f(v.rmsPlayingRunning.maxDbfs)} | ${v.rmsPlayingRunning.signalSamples} | ${v.bgmTracksSeenWhilePlaying.join(',')} | ${v.maxActiveVoicesPlaying} | ${s.droppedLate}/${s.droppedVoiceCap}/${s.throttled} | ${s.kept}/${s.scheduled} | ${v.rtEnd?.maxVoicesSeen} |`);
}
L.push('');
L.push('A8 lazy vs eager boot:');
L.push('');
L.push('| boot | mode | loadState | bgmLoadMode | load.ms | sfx loaded/bytes | bgm loaded/bytes | /audio/sfx req | /audio-web req | readyMs | waitLoadMs |');
L.push('|---|---|---|---|---|---|---|---|---|---|---|');
for (const [k, v] of Object.entries(N.A8)) {
  const ld = v.load || {};
  L.push(`| ${k} | ${v.mode} | ${v.loadState} | ${v.bgmLoadMode} | ${f(ld.ms, 0)} | ${ld.sfx ? ld.sfx.loaded + '/' + ld.sfx.bytes : '—'} | ${ld.bgm ? ld.bgm.loaded + '/' + ld.bgm.bytes : '—'} | ${v.reqSfx} | ${v.reqAudioWeb} | ${v.readyMs} | ${v.waitLoadMs} |`);
}
fs.writeFileSync(path.join(WORK, 'evidence', P + 'tables.md'), L.join('\n') + '\n');
console.log('wrote evidence/' + P + 'tables.md');
