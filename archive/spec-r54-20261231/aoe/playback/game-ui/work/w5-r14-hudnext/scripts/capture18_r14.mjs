// W5-R14: capture the 18 fixed reference cameras from the PRODUCTION game-ui server (:54420, read-only)
// for a given query, recording window.__HUD_NEXT__ / __HUD_FIX__ / DOM state / served asset hashes (adapted from R12 capture18_r12.mjs).
// Usage: node capture18_r12.mjs <tag> <query e.g. ""> <outRel e.g. shots/live18> [only ids comma]
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto'; import { fileURLToPath } from 'node:url';
import { launchLive } from './cdplib_fast.mjs';
const WORK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const tag = process.argv[2] || 'default';
const query = process.argv[3] || '';
const outRel = process.argv[4] || 'shots/live18';
const only = process.argv[5] ? new Set(process.argv[5].split(',')) : null;
const origin = process.env.R12_ORIGIN || 'http://127.0.0.1:54420';
const OUT = path.join(WORK, outRel); fs.mkdirSync(OUT, { recursive: true });
const specs = JSON.parse(fs.readFileSync(path.join(WORK, 'scripts/specs18.json'), 'utf8')).filter((s) => !only || only.has(s.name));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
async function served(url) { const b = Buffer.from(await (await fetch(url)).arrayBuffer()); return { sha256: crypto.createHash('sha256').update(b).digest('hex'), bytes: b.length }; }
const info = { tag, query, origin, url: origin + '/' + query, at: new Date().toISOString(), served: {}, out: [], errors: [] };
info.served.app = await served(origin + '/app.js');
info.served.css = await served(origin + '/app.css');
info.served.html = await served(origin + '/');
info.served.uiFonts = await served(origin + '/ui-fonts.js');
const live = await launchLive(origin + '/' + query);
info.bootMs = live.bootMs;
try {
  await live.ev('(async()=>{ await window.__GAME_UI__.api.waitAssets(20000); return 1; })()', true); await sleep(500);
  info.hudfix = JSON.parse(await live.ev("JSON.stringify(window.__HUD_FIX__ || null)"));
  info.hudfixDom = JSON.parse(await live.ev("JSON.stringify((()=>{ const t=document.getElementById('hudfix-top'), b=document.getElementById('hudfix-bottom'); const r=(e)=>e?{hidden:e.hidden,display:getComputedStyle(e).display,rect:(()=>{const q=e.getBoundingClientRect();return {x:Math.round(q.x),y:Math.round(q.y),w:Math.round(q.width),h:Math.round(q.height)}})()}:null; return {htmlClass:document.documentElement.className, top:r(t), bottom:r(b), scoreLeft:getComputedStyle(document.getElementById('score-panel')).left}; })())"));
  info.hudnext = JSON.parse(await live.ev("JSON.stringify(window.__HUD_NEXT__ || null)"));
  info.hudnextDom = JSON.parse(await live.ev("JSON.stringify((()=>{ const ids=['hudnext-mm-flare','hudnext-mm-stats','hudnext-mm-filter']; const imgs={}; for(const id of ids){const e=document.getElementById(id); imgs[id]=e?{exists:true,complete:e.complete,naturalWidth:e.naturalWidth,naturalHeight:e.naturalHeight,src:e.getAttribute('src'),rect:(()=>{const q=e.getBoundingClientRect();return {x:Math.round(q.x),y:Math.round(q.y),w:Math.round(q.width),h:Math.round(q.height)}})()}:{exists:false};} const btns=[...document.querySelectorAll('.mini-btn')]; return {htmlClass:document.documentElement.className, miniBtnCount:btns.length, miniBtnOpacities:btns.map(b=>getComputedStyle(b).opacity), imgs}; })())"));
  const st0 = JSON.parse(await live.ev("JSON.stringify((()=>{const s=window.__GAME_UI__.api.getState();return {preset:s.preset,debug:s.debug,frameCount:s.frameCount,errors:s.errors||null,rows:s.rows,hudnext:window.__HUD_NEXT__||null};})())"));
  info.initialState = st0;
  for (const sp of specs) {
    await live.ev(`window.__GAME_UI__.api.seekFrame(${sp.frame})`); await sleep(120);
    await live.ev(`window.__GAME_UI__.api.setManualCamera(${sp.u},${sp.v},${sp.s})`); await sleep(900);
    const st = JSON.parse(await live.ev("JSON.stringify((()=>{const s=window.__GAME_UI__.api.getState();return {frame:s.frame,dataFrame:s.dataFrame,renders:s.renders,errors:s.errors||null,cam:s.cam&&s.cam.cam,selectedId:s.selectedId,hudnext:window.__HUD_NEXT__||null};})())"));
    const file = path.join(OUT, `${tag}-${sp.name}.png`);
    await live.shot(file);
    info.out.push({ name: sp.name, frame: sp.frame, shotFrame: st.frame, dataFrame: st.dataFrame, file: path.relative(WORK, file), sha256: sha(file), renders: st.renders, errors: st.errors || null, selectedId: st.selectedId, cam: st.cam, hudnext: st.hudnext });
    process.stderr.write(`shot ${tag} ${sp.name} frame=${st.frame} err=${st.errors || 'null'}\n`);
  }
  info.exceptions = live.exceptions; info.consoleErrors = live.consoleMsgs.filter((m) => m.type === 'error');
  info.logErrors = live.logEntries.filter((m) => m.level === 'error');
  info.pageErrors = info.logErrors.length + live.exceptions.length;
} catch (e) {
  info.errors.push(String(e && e.stack || e));
  info.exceptions = live.exceptions;
} finally {
  fs.writeFileSync(path.join(WORK, 'results', `${tag}-capture18.json`), JSON.stringify(info, null, 1));
  await live.close();
}
console.log(JSON.stringify({ tag, query, bootMs: info.bootMs, n: info.out.length, errors: info.errors.length, pageErrors: info.pageErrors || 0, exceptions: (info.exceptions || []).length, hudfix: info.hudfix }, null, 1));
process.exit(info.errors.length ? 1 : 0);
