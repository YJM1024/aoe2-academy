// W3-R19-HUD: patient recapture of hd-16..18 (run1/tail had world sprites not yet settled under machine load).
// Waits for render counter to stay unchanged and for two consecutive screenshots to be byte-identical.
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto'; import { fileURLToPath } from 'node:url';
import { launchLive } from './cdplib_slow.mjs';
const WORK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const origin = process.env.W3FIX_ORIGIN || 'http://127.0.0.1:54519';
const tag = process.argv[3] || 'r19c';
const q = process.env.R19_QUERY || '';
const only = new Set((process.argv[2] || 'hd-16,hd-17,hd-18').split(','));
const specs = JSON.parse(fs.readFileSync(path.join(WORK, 'scripts/specs18.json'), 'utf8')).filter((s) => only.has(s.name));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha = (b) => crypto.createHash('sha256').update(b).digest('hex');
const OUT = path.join(WORK, 'shots', tag); fs.mkdirSync(OUT, { recursive: true });
const live = await launchLive(origin + '/' + q);
const info = { tag, query: '', origin, at: new Date().toISOString(), patient: true, out: [] };
try {
  await live.ev('(async()=>{ await window.__GAME_UI__.api.waitAssets(20000); return 1; })()', true); await sleep(700);
  for (const sp of specs) {
    await live.ev(`window.__GAME_UI__.api.seekFrame(${sp.frame})`); await sleep(250);
    await live.ev(`window.__GAME_UI__.api.setManualCamera(${sp.u},${sp.v},${sp.s})`); await sleep(1200);
    let prevHash = null, stableCount = 0, lastHash = null, nShots = 0;
    for (let i = 0; i < 30; i++) {
      const r = await live.ev("window.__GAME_UI__.api.getState().renders");
      const s = await live.shot();
      nShots++;
      const h = sha(s);
      if (h === prevHash && r === lastHash) stableCount++; else stableCount = 0;
      prevHash = h; lastHash = r;
      if (stableCount >= 2 && i >= 3) break;
      await sleep(700);
    }
    const file = path.join(OUT, `${tag}-${sp.name}.png`);
    const buf = await live.shot(file);
    info.out.push({ name: sp.name, frame: sp.frame, file: path.relative(WORK, file), sha256: sha(buf), renders: lastHash, stabilizedAfterShots: nShots });
    process.stderr.write(`patient shot ${tag} ${sp.name} after ${nShots} polls\n`);
  }
  info.exceptions = live.exceptions; info.consoleErrors = live.consoleMsgs.filter((m) => m.type === 'error');
} catch (e) { info.errors = [String(e && e.stack || e)]; } finally {
  fs.writeFileSync(path.join(WORK, 'results', `${tag}-patient.json`), JSON.stringify(info, null, 1));
  await live.close();
}
console.log(JSON.stringify(info.out.map((o) => [o.name, o.sha256.slice(0, 12), o.renders, o.stabilizedAfterShots])));
