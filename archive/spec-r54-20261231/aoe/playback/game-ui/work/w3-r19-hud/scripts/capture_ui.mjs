// W3-HUD-FIX-R11: capture the 18 static reference cameras from the isolated game-ui copy (temp port 54511).
// Usage: node capture_ui.mjs <tag> <query e.g. "?hudfix=1"> <outdir relative to workdir> [only ids comma]
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto'; import { fileURLToPath } from 'node:url';
import { launchLive } from './cdplib_fast.mjs';
const WORK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const ROOT = '/Users/yangjunmin/dsh-workspaces/aoe';
const tag = process.argv[2] || 'base'; const query = process.argv[3] || ''; const outRel = process.argv[4] || ('shots/' + tag); const only = process.argv[5] ? new Set(process.argv[5].split(',')) : null;
const origin = process.env.W3FIX_ORIGIN || 'http://127.0.0.1:54512';
const OUT = path.join(WORK, outRel); fs.mkdirSync(OUT, { recursive: true });
const specs = JSON.parse(fs.readFileSync(path.join(WORK, 'scripts/specs18.json'), 'utf8')).filter((s) => !only || only.has(s.name));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const live = await launchLive(origin + '/' + query);
const info = { tag, query, origin, url: origin + '/' + query, at: new Date().toISOString(), bootMs: live.bootMs,
  served: { app: sha(path.join(WORK, 'copy/public/app.js')), css: sha(path.join(WORK, 'copy/public/app.css')), html: sha(path.join(WORK, 'copy/public/index.html')) },
  out: [], errors: [] };
try {
  await live.ev('(async()=>{ await window.__GAME_UI__.api.waitAssets(20000); return 1; })()', true); await sleep(500);
  info.hudnext = await live.ev("JSON.stringify(window.__HUD_NEXT__ || null)");
  for (const sp of specs) {
    await live.ev(`window.__GAME_UI__.api.seekFrame(${sp.frame})`); await sleep(120);
    await live.ev(`window.__GAME_UI__.api.setManualCamera(${sp.u},${sp.v},${sp.s})`); await sleep(900);
    const st = JSON.parse(await live.ev("JSON.stringify((()=>{const s=window.__GAME_UI__.api.getState();return {renders:s.renders,errors:s.errors,cam:s.cam&&s.cam.cam,selectedId:s.selectedId};})())"));
    const file = path.join(OUT, `${tag}-${sp.name}.png`);
    await live.shot(file);
    info.out.push({ name: sp.name, frame: sp.frame, file: path.relative(WORK, file), sha256: sha(file), renders: st.renders, errors: st.errors || null, selectedId: st.selectedId, cam: st.cam });
    process.stderr.write(`shot ${tag} ${sp.name}\n`);
  }
  info.exceptions = live.exceptions; info.consoleErrors = live.consoleMsgs.filter((m) => m.type === 'error');
  info.logErrors = live.logEntries.filter((m) => m.level === 'error');
  info.pageErrors = live.logEntries.filter((m) => m.level === 'error').length + live.exceptions.length;
} catch (e) {
  info.errors.push(String(e && e.stack || e));
  info.exceptions = live.exceptions;
} finally {
  fs.writeFileSync(path.join(WORK, 'results', `${tag}-capture.json`), JSON.stringify(info, null, 1));
  await live.close();
}
console.log(JSON.stringify({ tag, query, bootMs: info.bootMs, n: info.out.length, errors: info.errors.length, pageErrors: info.pageErrors || 0, exceptions: (info.exceptions || []).length, hudnext: info.hudnext }, null, 1));
process.exit(info.errors.length ? 1 : 0);
