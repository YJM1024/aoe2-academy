// W3-R19-HUD: headless interaction smoke for the candidate default path (no visible window).
// Usage: node scripts/smoke_r19.mjs   (origin via env W3FIX_ORIGIN, default http://127.0.0.1:54519)
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { launchLive } from './cdplib_fast.mjs';
const WORK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const origin = process.env.W3FIX_ORIGIN || 'http://127.0.0.1:54519';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const live = await launchLive(origin + '/');
const out = { origin, at: new Date().toISOString(), steps: [] };
const snap = async (label) => {
  const s = JSON.parse(await live.ev(`JSON.stringify((()=>{const st=window.__GAME_UI__.api.getState(); const src=(q)=>{const e=document.querySelector(q); return e? (e.currentSrc||e.src||'').split('/').pop(): null;};
    return {playing:st.playing, frame:st.frame, speed:st.speed, r19:window.__R19__,
      btnPrev:src('#btn-prev img'), btnNext:src('#btn-next img'), btnRestart:src('#btn-restart img'), playIcon:src('#play-icon'),
      btnPlayGo:src('#btn-play-go img'), s1:src('.speed-btn[data-speed="1"] img'), s2:src('.speed-btn[data-speed="2"] img'), s8:src('.speed-btn[data-speed="8"] img'),
      btnPlayRect:(()=>{const r=document.querySelector('#btn-play').getBoundingClientRect();return [r.x,r.y,r.width,r.height];})(),
      btnPrevRect:(()=>{const r=document.querySelector('#btn-prev').getBoundingClientRect();return [r.x,r.y,r.width,r.height];})(),
      rtRows:document.querySelectorAll('.rt-row').length, rtAge:src('.rt-row .rt-age'), rtCiv:src('.rt-row .rt-civ'),
      rtNumColors:[...document.querySelectorAll('.rt-row .rt-num')].map(e=>getComputedStyle(e).backgroundColor), rtNumRect:(()=>{const r=document.querySelector('.rt-row .rt-num').getBoundingClientRect();return [r.x,r.y,r.width,r.height];})(),
      rtAges:[...document.querySelectorAll('.rt-row .rt-age')].map(e=>(e.currentSrc||e.src).split('/').pop()), rtCivs:[...document.querySelectorAll('.rt-row .rt-civ')].map(e=>(e.currentSrc||e.src).split('/').pop()),
      idle:src('.idle-ico'), idleText:document.querySelector('.hud-idle b')?.textContent, idleFont:(()=>{const e=document.querySelector('.hud-idle b'); const c=getComputedStyle(e); return [c.fontFamily,c.fontSize,c.fontWeight,c.color];})(),
      seekSpeedButtons:[...document.querySelectorAll('#speed-group button')].map(b=>[b.dataset.speed,b.textContent.trim()]),
      titlePrev:document.querySelector('#btn-prev').title, titlePlayGo:document.querySelector('#btn-play-go')?.title};})())`));
  out.steps.push({ label, ...s }); return s;
};
try {
  await live.ev('(async()=>{ await window.__GAME_UI__.api.waitAssets(20000); return 1; })()', true); await sleep(600);
  await snap('initial');
  // 1) play via the prototype pause button (#btn-play): paused -> playing
  await live.ev("document.querySelector('#btn-play').click()"); await sleep(400);
  await snap('after #btn-play click');
  await live.ev("document.querySelector('#btn-play').click()"); await sleep(400);
  await snap('after #btn-play click again (pause)');
  // 2) play via the new explicit Play button (#btn-play-go, the reassigned former 0.5x slot)
  await live.ev("document.querySelector('#btn-play-go').click()"); await sleep(400);
  await snap('after #btn-play-go click (play)');
  // 3) speed 2 -> active art while playing
  await live.ev("document.querySelector('.speed-btn[data-speed=\"2\"]').click()"); await sleep(300);
  await snap('after speed 2x click while playing');
  await live.ev("document.querySelector('.speed-btn[data-speed=\"1\"]').click()"); await sleep(300);
  await snap('after speed 1x click while playing');
  // 4) restart
  await live.ev("document.querySelector('#btn-restart').click()"); await sleep(500);
  await snap('after #btn-restart click');
  // 5) prev/next step
  const f0 = out.steps[out.steps.length - 1].frame;
  await live.ev("document.querySelector('#btn-next').click()"); await sleep(300);
  const snext = await snap('after #btn-next click');
  await live.ev("document.querySelector('#btn-prev').click()"); await sleep(300);
  const sprev = await snap('after #btn-prev click');
  out.checks = { nextMoved: snext.frame > f0, prevReturned: sprev.frame === f0 };
  await live.shot(path.join(WORK, 'shots/r19c-paused-after-smoke.png'));
  // playing-state reference screenshot for the record
  await live.ev("document.querySelector('#btn-play-go').click()"); await sleep(500);
  await live.shot(path.join(WORK, 'shots/r19c-playing-after-smoke.png'));
  await snap('playing screenshot taken');
} catch (e) { out.error = String(e && e.stack || e); }
out.exceptions = live.exceptions; out.consoleErrors = live.consoleMsgs.filter((m) => m.type === 'error').map((m) => m.text);
fs.writeFileSync(path.join(WORK, 'results/r19-smoke.json'), JSON.stringify(out, null, 1));
await live.close();
console.log(JSON.stringify({ steps: out.steps.map((s) => [s.label, s.playing, s.frame, s.speed, s.playIcon, s.s1, s.s2, s.s8]), checks: out.checks, error: out.error || null }, null, 1));
process.exit(out.error ? 1 : 0);
