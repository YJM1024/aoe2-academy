// W3-R22-HUD-COMPOSE: verify which R19 parts really load for each ?r19 value. Headless only.
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import { launchChrome } from './lib.mjs';
const WORK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const origin = process.env.W3_ORIGIN || 'http://127.0.0.1:54522';
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
const queries = process.argv[2] ? process.argv[2].split('|') : [null, 'none', 'all', 'rt', 'idle', 'btntop', 'btnbot'];
const probe = `(() => {
  const $ = s => document.querySelector(s);
  const all = s => [...document.querySelectorAll(s)];
  const nm = u => u ? String(u).split('/').pop() : null;
  const img = s => { const e = typeof s === 'string' ? $(s) : s; if (!e) return null; const r = e.getBoundingClientRect(); return { src: nm(e.currentSrc || e.src), abs: e.src, complete: e.complete, nat: e.naturalWidth, rect: [ +r.x.toFixed(2), +r.y.toFixed(2), +r.width.toFixed(2), +r.height.toFixed(2) ] }; };
  const css = s => { const e = typeof s === 'string' ? $(s) : s; if (!e) return null; const c = getComputedStyle(e); return { w: c.width, h: c.height, bg: c.backgroundImage === 'none' ? c.backgroundColor : 'gradient/img', border: c.borderTopWidth + ' ' + c.borderTopStyle + ' ' + c.borderTopColor, shadow: c.boxShadow, filter: c.filter, left: c.left, top: c.top, opacity: c.opacity }; };
  const btn = s => { const e = $(s); if (!e) return null; return { id: e.id || null, cls: e.className, ds: e.dataset ? (e.dataset.speed ?? null) : null, title: e.title || null, aria: e.getAttribute('aria-label'), box: css(e), img: e.querySelector('img') ? img(e.querySelector('img')) : null }; };
  const idleB = $('.hud-idle b'); const ic = getComputedStyle(idleB);
  const rtRows = all('.rt-row').map(r => { const a = r.querySelector('.rt-age'), c = r.querySelector('.rt-civ'), n = r.querySelector('.rt-num');
    return { k: r.dataset.k, top: r.style.top, age: a ? img(a).src : null, ageNat: a ? a.naturalWidth : null, ageRect: a ? img(a).rect : null, civ: c ? img(c).src : null, civNat: c ? c.naturalWidth : null, civRect: c ? img(c).rect : null, numBg: n ? getComputedStyle(n).backgroundColor : null, numRect: n ? img(n).rect : null, numShadow: n ? getComputedStyle(n).boxShadow : null }; });
  const st = window.__GAME_UI__ ? window.__GAME_UI__.api.getState() : null;
  return { href: location.href, r19: window.__R19__ || null, htmlClass: document.documentElement.className,
    preset: $('#stage')?.dataset.preset, seekbarDisplay: $('#seekbar') ? getComputedStyle($('#seekbar')).display : null,
    idle: { icon: img('.idle-ico'), iconTitle: $('.idle-ico')?.title, text: idleB?.textContent, font: [ic.fontFamily, ic.fontSize, ic.fontWeight, ic.color, ic.textShadow], box: css('.hud-idle'), title: $('.hud-idle')?.title },
    top: { prev: btn('#btn-prev'), next: btn('#btn-next') },
    bottom: ['#btn-restart', '#btn-play', '#btn-play-go', '.speed-btn[data-speed="1"]', '.speed-btn[data-speed="2"]', '.speed-btn[data-speed="8"]'].map(btn),
    allSpeedBtnLike: all('.rg-btn').map(b => ({ id: b.id, cls: b.className, ds: b.dataset.speed ?? null, title: b.title })).filter(b => /speed|play|restart|prev|next/.test(b.cls + ' ' + b.id)),
    speedGroup: all('#speed-group button').map(b => ({ ds: b.dataset.speed, text: b.textContent.trim(), on: b.classList.contains('on'), visible: b.offsetParent !== null, disp: getComputedStyle(b).display })),
    rtRows: rtRows, rtCount: rtRows.length, rtImageCount: all('#record-table img').length,
    recordTable: $('#record-table') ? { hidden: $('#record-table').hidden, rowsBox: (() => { const c = $('#record-rows'); if (!c) return null; const r = c.getBoundingClientRect(); return [+r.x.toFixed(1), +r.y.toFixed(1), +r.width.toFixed(1), +r.height.toFixed(1)]; })() } : null,
    badImages: all('img').filter(i => i.complete && i.naturalWidth === 0).map(i => nm(i.currentSrc || i.src)),
    missingUi: st ? st.missingUi : null, state: st ? { ready: st.ready, playing: st.playing, frame: st.frame, speed: st.speed, preset: st.preset, skin: st.skin, hudVisibility: st.hudVisibility, selectedId: st.selectedId } : null };
})()`;
const browser = await launchChrome();
const out = { origin, at: new Date().toISOString(), queries: [], shots: [] };
try {
  for (const q of queries) {
    const url = origin + '/' + (q === null ? '' : '?r19=' + q);
    const info = { q, url, consoleErrors: [], exceptions: [] };
    try {
      info.boot = await browser.open(url); await sleep(1200);
      // go to a frame where the record table is visible (hd-01 reference camera state)
      await browser.ev('window.__GAME_UI__.api.seekFrame(1425)'); await sleep(900);
      info.at1425 = await browser.ev(probe);
      // paused at 0 state (no seek)
      await browser.ev('window.__GAME_UI__.api.seekFrame(0)'); await sleep(500);
      info.at0 = await browser.ev(probe);
      if (q === null || q === 'none' || q === 'all') { const f = path.join(WORK, 'shots', 'probe-' + (q === null ? 'default' : q) + '.png'); await browser.shot(f); info.shot = f; }
    } catch (e) { info.error = String(e && e.stack || e); }
    info.exceptions = browser.exceptions.slice(); info.consoleErrors = browser.consoleMsgs.filter(m => m.type === 'error').slice();
    out.queries.push(info);
    console.log('done', q, info.error || '', 'rows', info.at1425?.rtCount, 'r19', JSON.stringify(info.at1425?.r19));
  }
} finally {
  out.allExceptions = browser.exceptions; out.allConsole = browser.consoleMsgs.filter(m => m.type === 'error').map(m => m.text);
  fs.writeFileSync(path.join(WORK, 'results', 'probe-parts.json'), JSON.stringify(out, null, 1));
  await browser.close();
}
