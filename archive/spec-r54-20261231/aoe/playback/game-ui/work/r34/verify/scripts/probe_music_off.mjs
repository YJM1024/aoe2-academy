// r34 music-switch spot check: default -> setMusicEnabled(false) -> setMusicEnabled(true) -> ?gamemusic=0
import fs from 'node:fs';
import path from 'node:path';
import { snapshotDir, makeReport, createHarness, sleep, GATE } from './r30_lib.mjs';
const snap = snapshotDir('snap');
const report = makeReport('aoe-r34-music-switch/1', snap);
const H = createHarness(report, { snap, minFree: Number(process.env.R30_MIN_FREE || 200) });
const pick = (s) => s && ({ enabled: s.enabled, phase: s.phase, playing: s.playing, unlocked: s.unlocked, starts: s.starts, ctxState: s.ctxState, loopEndS: s.loopEndS, bufferDurationS: s.bufferDurationS, error: s.error });
try {
  await H.start(); await H.goto(H.origin + '/', 'load');
  const st0 = pick(await H.ev('window.__R33_MUSIC__.state()'));
  const off = pick(await H.ev('window.__GAME_UI__.api.setMusicEnabled(false)'));
  await sleep(400);
  const off2 = pick(await H.ev('window.__R33_MUSIC__.state()'));
  const on = pick(await H.ev('window.__GAME_UI__.api.setMusicEnabled(true)'));
  await sleep(400);
  const on2 = pick(await H.ev('window.__R33_MUSIC__.state()'));
  await H.goto(H.origin + '/?gamemusic=0', 'load');
  await H.ev('window.dispatchEvent(new KeyboardEvent("keydown",{key:"Shift"}))');
  await sleep(300);
  const gm0 = pick(await H.ev('window.__R33_MUSIC__.state()'));
  const res = { st0, off, off2, on, on2, gm0 };
  fs.writeFileSync(path.join(GATE, 'results', 'music-switch.json'), JSON.stringify(res, null, 2));
  console.log(JSON.stringify(res));
} catch (e) { console.error('FATAL', e && e.stack || e); process.exitCode = 1; }
try { await H.close(); } catch (_) {}
process.exit(process.exitCode || 0);
