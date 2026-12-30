#!/usr/bin/env node
// R14 alias probe: real live :54420 (read-only), one fresh headless Chrome, sequential navigations.
// Documents __HUD_NEXT__ / __HUD_FIX__ and minimap DOM for every documented query token.
import fs from 'node:fs';
import { launchLive } from './cdplib_fast.mjs';
const origin = 'http://127.0.0.1:54420/';
const tokens = ['', '0', 'off', 'legacy', 'none', 'OFF', 'Legacy', '1', 'on', 'minimap', 'all', 'bogus', 'false', 'true'];
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const live = await launchLive(origin + '?hudnext=probe-boot');
const out = { schema: 'aoe-w5-r14-hudnext-alias-probe/1', generatedAt: new Date().toISOString(), origin, tokens: [], probeBoot: null };
const snap = async () => JSON.parse(await live.ev(`JSON.stringify({
  hudnext: window.__HUD_NEXT__ || null, hudfix: window.__HUD_FIX__ || null,
  miniBtn: [...document.querySelectorAll('#stage .mini-btn')].map(e => ({id:e.id, cls:e.className, op:getComputedStyle(e).opacity, nw:e.naturalWidth||0})),
  extraImgs: [...document.querySelectorAll('img.hudnext-mini')].map(e => ({id:e.id, src:e.getAttribute('src'), op:getComputedStyle(e).opacity, nw:e.naturalWidth||0, complete:e.complete})),
  htmlClass: document.documentElement.className
})`));
out.probeBoot = await snap();
for (const tok of tokens) {
  const url = tok === '' ? origin : origin + '?hudnext=' + encodeURIComponent(tok);
  const t0 = Date.now();
  await live.S('Page.navigate', { url });
  let ready = false; let st = null;
  while (Date.now() - t0 < 60000) {
    await sleep(300);
    try {
      st = JSON.parse(await live.ev(`JSON.stringify({r:!!(window.__GAME_UI__ && window.__GAME_UI__.state && window.__GAME_UI__.state.ready === true), hudnext: window.__HUD_NEXT__ || null, hidden: document.visibilityState})`));
      if (st.r && st.hudnext !== null) { ready = true; break; }
    } catch (e) {}
  }
  await sleep(700);
  const s = await snap();
  out.tokens.push({ token: tok, url: locationUrl(tok), ready, bootMs: Date.now() - t0, ...s, exceptions: [...live.exceptions], logEntries: [...live.logEntries], consoleMsgs: live.consoleMsgs.filter(m => m.type === 'error').map(m => m.text) });
  console.log('CASE', JSON.stringify(tok), 'ready', ready, 'hudnext', JSON.stringify(s.hudnext), 'imgs', s.extraImgs.length, 'miniBtn', s.miniBtn.map(b => b.id + ':' + b.op).join(','));
}
function locationUrl(tok) { return tok === '' ? origin : origin + '?hudnext=' + encodeURIComponent(tok); }
out.errorsDuringProbe = { exceptions: [...live.exceptions], logEntries: [...live.logEntries], consoleErrors: live.consoleMsgs.filter(m => m.type === 'error') };
fs.writeFileSync('results/hudnext-alias-probe.json', JSON.stringify(out, null, 1));
await live.close();
console.log('wrote results/hudnext-alias-probe.json exceptions', out.errorsDuringProbe.exceptions.length, 'logEntries', out.errorsDuringProbe.logEntries.length);
