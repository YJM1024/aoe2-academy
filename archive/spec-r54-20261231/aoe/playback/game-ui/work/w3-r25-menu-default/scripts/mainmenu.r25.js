/* ============================================================================================
 * w3-r25-menu-default — in-game main menu overlay, REBASED onto R24 and ENABLED BY DEFAULT.
 *   default (no query): entrance bound (top-right icon + Esc), menu stays CLOSED at boot; assets and
 *                       glyph pages are loaded lazily on first open (no default-path work added).
 *   ?mainmenu=0       : full kill switch — icon stays a pointer-events:none decoration, Esc ignored.
 *   ?mainmenu=1       : explicit force-on (same as default; kept for old trial URLs).
 * Candidate for playback/game-ui/public (work/w3-r25-menu-default; NOT merged into production here).
 * Rebased from R19 w3-mainmenu-trial (work/w3-r19-menus/src/mainmenu.snippet.js) with no geometry change.
 * --------------------------------------------------------------------------------------------
 * Reconstructed from:
 *   - engine UI definition  widgetui/dialogingamemenu.json  (DialogIngameMenu: Background 950x720
 *     material PoppupBackground_3; Title Label PointSize 50 TextColor rgb(57,28,27); TitleDecoration
 *     800x107 material BackgroundDecorationTitle; ButtonClose 56x56 with HotKey 27=Escape)
 *   - original art fetched from the installed game (widgetui/textures):
 *       backgrounds/popup_menu_bg_portrait.png      -> /mainmenu/popup_bg.png
 *       menu/decoration/header_ornaments.png        -> /mainmenu/header_ornaments.png
 *       menu/buttons/close_iron_4k_{normal,hover,active}.png -> /mainmenu/close_*.png
 *       menu/buttons/button_red_4k_{normal,hover,active}.png -> /mainmenu/button_*.png
 *       textures/ingame/.../CAIconGold.png (existing stats-assets copy) -> /mainmenu/caicon.png
 *   - screenshots playback/reference/supplement/game/03-final-main-menu.png (ref03) and
 *     playback/reference/game/19-pause-mainmenu-world509s.png (ref19). Geometry below is a first
 *     pixel fit to those 1920x1080 captures (see engine-spec/W3-MAINMENU-TRIAL-2026-12-22.md).
 * Button rows are drawn on one canvas (original atlas textures + UIFonts MSDF stText); transparent
 * DOM <button>s over each rect carry click/hover/focus semantics. Only 统计 and the approximated
 * 重新开始 have a real effect; the remaining entries are honest no-backend notes (no fake backend).
 * ========================================================================================== */
// R25: enabled unless explicitly disabled (?mainmenu=0). Only the entrance is armed at boot; the menu itself is hidden.
const MM_ENABLED = (() => { try { return new URLSearchParams(location.search).get('mainmenu') !== '0'; } catch (e) { return true; } })();
const MM = {
  loaded: false, loading: null, fontReady: false, fontPromise: null, drawMs: 0, img: {},
  focus: 0, hover: -1, active: -1, prevPlaying: false, noteTimer: 0,
  // [x, y, w, h] fitted on ref03 (1920x1080 logical pixels)
  panel: [723.3, 340.0, 472.1, 399.0], // edge-fit: left 753->746, right 1154->1172, top 355->350, bottom 719->724
  header: [763.0, 358.9, 393.3, 52.2],
  title: { text: '主菜单', cx: 959.5, cy: 385.0, bucket: 25.5, color: 'rgb(50,22,21)' }, // ref ink 19px tall / med rgb(62,33,31)
  close: [1127, 370, 29, 28],
  btn: { x: 835.7, y0: 414.8, w: 248.9, h: 35.4, pitch: 42.43 },
  // keyboard-selection frame measured on ref03 button 1: rgb(245,236,228) bbox [831,411,257,42] (3px stroke)
  outline: { color: 'rgb(245,236,228)', dx: -4.7, dy: -3.8, dw: 8.3, dh: 6.2, t: 3 },
  label: { cx: 959.8, bucket: 21.2, color: 'rgb(250,220,196)' }, // ref labels 14-15px tall, bright med rgb(236,204,176)
  ca: [1049, 556, 22, 21],
  // tooltip strip measured on ref19 (restart hover): 1px orange top rule rgb(254,152,1), near-black body,
  // white text ink bbox x5..258 y839..861 -> left aligned at x=5, vertical centre 850.5
  tooltip: { x: 0, y: 832, w: 501, h: 42, line: 'rgb(254,152,1)', fill: 'rgba(2,2,1,0.97)', textX: 5, textCy: 850.5, bucket: 28, color: 'rgb(255,255,255)' },
  dim: 'rgba(0,0,0,0.792)', // ref03/ref02 world ratio 0.208 -> alpha .792
};
const MM_ITEMS = [
  { act: 'exit', label: '退出当前游戏', help: '点击退出当前游戏。' },
  { act: 'stats', label: '统计', help: '点击查看本局统计。' },
  { act: 'load', label: '加载游戏', help: '点击加载已保存的游戏。' },
  { act: 'ca', label: '使用 CA 旁观', help: '点击使用 CA 旁观。' },
  { act: 'options', label: '选项', help: '点击打开选项菜单。' },
  { act: 'restart', label: '重新开始', help: '点击重新开始当前的游戏。' }, // help text verbatim from ref19
  { act: 'cancel', label: '取消', help: '点击取消并关闭主菜单。' },
];
const MM_ASSETS = { bg: 'popup_bg.png', header: 'header_ornaments.png', closeNormal: 'close_normal.png', closeHover: 'close_hover.png', closeActive: 'close_active.png', btnNormal: 'button_normal.png', btnHover: 'button_hover.png', btnActive: 'button_active.png', ca: 'caicon.png' };
function mmItemRect(i) { return { x: MM.btn.x, y: MM.btn.y0 + i * MM.btn.pitch, w: MM.btn.w, h: MM.btn.h }; }
function mmCharset() { return MM.title.text + MM_ITEMS.map((it) => it.label).join('') + MM_ITEMS.map((it) => it.help).join(''); }
function mmState() {
  const T = ST; const el = $('#mainmenu');
  return { open: !!T.mmOpen, enabled: MM_ENABLED, visible: !!(el && !el.hidden), focus: MM.focus, hover: MM.hover, active: MM.active, prevPlaying: MM.prevPlaying, loaded: MM.loaded, fonts: !!(window.UIFonts && window.UIFonts.isLoaded()), fontReady: MM.fontReady, drawMs: Math.round(MM.drawMs * 10) / 10, note: (() => { const n = $('#mm-note'); return n && !n.hidden ? n.textContent : ''; })(), items: MM_ITEMS.map((it) => ({ act: it.act, label: it.label, help: it.help })), rects: MM_ITEMS.map((_, i) => mmItemRect(i)), closeRect: MM.close, panel: MM.panel };
}
function mmLoad() {
  if (MM.loaded) return Promise.resolve();
  if (MM.loading) return MM.loading;
  MM.loading = Promise.all(Object.keys(MM_ASSETS).map((k) => new Promise((res, rej) => { const im = new Image(); im.onload = () => { MM.img[k] = im; res(); }; im.onerror = () => rej(new Error('mainmenu asset failed: ' + MM_ASSETS[k])); im.src = '/mainmenu/' + MM_ASSETS[k]; })))
    .then(() => { MM.loaded = true; }).catch((e) => { MM.loading = null; console.warn('[mainmenu] asset load failed', e); throw e; });
  return MM.loading;
}
function mmEnsureFonts() {
  if (MM.fontReady) return Promise.resolve();
  if (MM.fontPromise) return MM.fontPromise;
  MM.fontPromise = (async () => {
    try {
      // The app's boot sets window.__uiFontsReady = UIFonts.load(...) later in init(); wait for it, then ensure only our glyph pages.
      // R25: never call ensure() before load() has resolved (R19 L1: startup prefetch raced boot and warned once); an
      // unknown UIFonts keeps the existing stText fallback, and a failed attempt clears fontPromise so the next open retries.
      let tries = 0; while (!window.__uiFontsReady && tries++ < 600) await new Promise((r) => setTimeout(r, 50));
      if (window.__uiFontsReady) await window.__uiFontsReady;
      const U = window.UIFonts;
      if (!U || !U.isLoaded()) return;
      await U.ensure(mmCharset());
      MM.fontReady = true;
    } catch (e) { console.warn('[mainmenu] UIFonts ensure failed (will retry on open)', e); MM.fontPromise = null; }
  })();
  return MM.fontPromise;
}
function mmNote(msg) {
  const n = $('#mm-note'); if (!n) { toast(msg); return; }
  n.textContent = msg; n.hidden = false; clearTimeout(MM.noteTimer);
  MM.noteTimer = setTimeout(() => { n.hidden = true; }, 3200);
}
function mmDraw() {
  const cv = $('#mmcanvas'); if (!cv) return;
  const ctx = cv.getContext('2d'); const t0 = performance.now();
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, 1920, 1080);
  ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'high';
  ctx.fillStyle = MM.dim; ctx.fillRect(0, 0, 1920, 1080);
  if (!MM.loaded) { MM.drawMs = performance.now() - t0; return; }
  ctx.drawImage(MM.img.bg, ...MM.panel);
  ctx.drawImage(MM.img.header, ...MM.header);
  const U = window.UIFonts; const prev = stUiFontsActive;
  stUiFontsActive = !!(U && U.isLoaded() && (!window.__STUIF || window.__STUIF.on !== false));
  try {
    stText(ctx, MM.title.text, MM.title.cx, MM.title.cy, MM.title.bucket, MM.title.color, { k: 'title', align: 'center' });
    const cIm = MM.active === 'close' ? MM.img.closeActive : (MM.hover === 'close' ? MM.img.closeHover : MM.img.closeNormal);
    ctx.drawImage(cIm, ...MM.close);
    for (let i = 0; i < MM_ITEMS.length; i++) {
      const r = mmItemRect(i); const hot = (MM.hover === i || MM.focus === i || MM.active === i);
      const im = MM.active === i ? MM.img.btnActive : (hot ? MM.img.btnHover : MM.img.btnNormal);
      ctx.drawImage(im, r.x, r.y, r.w, r.h);
      if (MM.active === i) { ctx.fillStyle = 'rgba(0,0,0,0.16)'; ctx.fillRect(r.x + 2, r.y + 2, r.w - 4, r.h - 4); }
      stText(ctx, MM_ITEMS[i].label, MM.label.cx, r.y + r.h / 2, MM.label.bucket, MM.label.color, { k: 'title', align: 'center' });
      if (MM_ITEMS[i].act === 'ca') ctx.drawImage(MM.img.ca, ...MM.ca);
      if (MM.focus === i) {
        const o = MM.outline; const ox = r.x + o.dx, oy = r.y + o.dy, ow = r.w + o.dw, oh = r.h + o.dh, t = o.t;
        ctx.fillStyle = o.color;
        ctx.fillRect(ox, oy, ow, t); ctx.fillRect(ox, oy + oh - t, ow, t);
        ctx.fillRect(ox, oy + t, t, oh - 2 * t); ctx.fillRect(ox + ow - t, oy + t, t, oh - 2 * t);
      }
    }
    if (MM.hover >= 0 && MM.hover !== 'close' && MM_ITEMS[MM.hover]) {
      const tt = MM.tooltip;
      ctx.fillStyle = tt.fill; ctx.fillRect(tt.x, tt.y + 1, tt.w, tt.h - 1);
      ctx.fillStyle = tt.line; ctx.fillRect(tt.x, tt.y, tt.w, 1);
      stText(ctx, MM_ITEMS[MM.hover].help, tt.textX, tt.textCy, tt.bucket, tt.color, { k: 'title' });
    }
  } finally { stUiFontsActive = prev; }
  ST.mmDrawMs = performance.now() - t0; MM.drawMs = ST.mmDrawMs;
}
function mmSetFocus(i) { MM.hover = -1; MM.focus = (i + MM_ITEMS.length) % MM_ITEMS.length; if (ST.mmOpen) mmDraw(); }
function mmSetHover(i) { if (!ST.mmOpen || MM.hover === i) return; MM.hover = i; if (i >= 0) MM.focus = -1; mmDraw(); }
function mmClose(resume = true) {
  if (!ST.mmOpen) return mmState();
  ST.mmOpen = false; MM.hover = -1; MM.active = -1; MM.focus = 0;
  const el = $('#mainmenu'); if (el) el.hidden = true;
  const n = $('#mm-note'); if (n) n.hidden = true;
  const was = MM.prevPlaying; MM.prevPlaying = false;
  if (resume && was) setPlaying(true);
  if (typeof updateHUD === 'function') updateHUD(); if (typeof requestRender === 'function') requestRender();
  return mmState();
}
async function openMainMenu() {
  if (!MM_ENABLED) return mmState();
  if (ST.mmOpen) return mmState();
  if (ST.statsOpen) closeStats();
  if (ST.endOpen) closeEndPrompt();
  ST.mmOpen = true; MM.focus = 0; MM.hover = -1; MM.active = -1;
  MM.prevPlaying = !!ST.playing;
  if (ST.playing) setPlaying(false);
  const el = $('#mainmenu'); if (el) el.hidden = false;
  const n = $('#mm-note'); if (n) n.hidden = true;
  mmPaintHitAreas();
  try { await mmLoad(); await mmEnsureFonts(); } catch (e) { mmNote('主菜单素材载入失败：' + (e && e.message || e)); }
  if (ST.mmOpen) { mmDraw(); requestAnimationFrame(() => { if (ST.mmOpen) mmDraw(); }); }
  return mmState();
}
function mmShowStats() {
  mmClose(false);
  return openStats((ST.statsTab && ST.statsTab >= 1) ? ST.statsTab : 1).catch((e) => { console.warn('[mainmenu] openStats failed', e); });
}
function mmRestart() {
  // Safe approximation ONLY: reuse the existing replay reset (#btn-restart -> setPlaying(false); showFrame(0)).
  // It does NOT recreate the game session like the native in-game "重新开始"; labelled as an approximation in the note/toast.
  mmClose(false); setPlaying(false); showFrame(0);
  toast('离线原型近似：“重新开始”= 回到首帧并暂停（非游戏原生重开）');
}
function mmActivate(i) {
  if (!MM_ENABLED) return; // disabled only with ?mainmenu=0: the debug API cannot open stats/restart then
  const it = MM_ITEMS[i]; if (!it) return;
  if (it.act === 'cancel') { mmClose(true); return; }
  if (it.act === 'stats') { mmShowStats(); return; }
  if (it.act === 'restart') { mmRestart(); return; }
  // No backend exists in this offline viewer: be explicit, never pretend success.
  MM.active = i; if (ST.mmOpen) mmDraw();
  setTimeout(() => { MM.active = -1; if (ST.mmOpen) mmDraw(); }, 140);
  mmNote('离线回放原型：“' + it.label + '”需要游戏后端，未实现该动作。');
}
function mmKeydown(e) {
  const k = e.key;
  if (k === 'Escape') { e.preventDefault(); mmClose(true); return; }
  if (k === 'ArrowDown' || k === 'ArrowUp' || k === 'Tab') { e.preventDefault(); const dir = (k === 'ArrowUp' || (k === 'Tab' && e.shiftKey)) ? -1 : 1; mmSetFocus((MM.focus < 0 ? (dir > 0 ? -1 : 0) : MM.focus) + dir); return; }
  if (k === 'Enter' || k === ' ') { e.preventDefault(); if (MM.focus >= 0) mmActivate(MM.focus); return; }
  if (k === 'ArrowLeft' || k === 'ArrowRight' || k === 'Home' || k === 'End' || k === 'PageUp' || k === 'PageDown' || k === 'r' || k === 'R') e.preventDefault(); // swallow playback shortcuts while the menu is open
}
function mmPaintHitAreas() {
  const host = $('#mm-items'); if (!host) return;
  if (!host.children.length) {
    for (let i = 0; i < MM_ITEMS.length; i++) {
      const b = document.createElement('button'); b.type = 'button'; b.className = 'mm-hit mm-item'; b.dataset.act = MM_ITEMS[i].act; b.tabIndex = -1;
      b.setAttribute('aria-label', MM_ITEMS[i].label + '（' + MM_ITEMS[i].help + '）');
      b.addEventListener('click', (e) => { e.preventDefault(); mmActivate(i); });
      b.addEventListener('mousemove', () => mmSetHover(i)); // pointer motion only: keyboard focus stays when the mouse just happens to rest on a row
      b.addEventListener('mouseleave', () => { if (MM.hover === i) mmSetHover(-1); });
      host.appendChild(b);
    }
  }
  for (let i = 0; i < MM_ITEMS.length; i++) { const r = mmItemRect(i), b = host.children[i]; b.style.left = r.x + 'px'; b.style.top = r.y + 'px'; b.style.width = r.w + 'px'; b.style.height = r.h + 'px'; }
}
function mmBind() {
  if (!MM_ENABLED) return; // ?mainmenu=0 kill switch: no listener, no style change; icon keeps the R24 decoration (pointer-events:none).
  // R25: arm the existing R24 decoration icon as the entrance. Only this 32x32 box (scaled with #stage) becomes
  // hit-testable; the rest of the HUD and the map canvas are untouched. Bind first, then expose the pointer style.
  const icon = $('#menu-open'); if (icon) { icon.addEventListener('click', () => { if (ST.mmOpen) mmClose(true); else openMainMenu(); }); icon.style.pointerEvents = 'auto'; icon.style.cursor = 'pointer'; icon.title = '主菜单（Esc）'; }
  const cl = $('#mm-close'); if (cl) { cl.addEventListener('click', () => mmClose(true)); cl.addEventListener('mouseenter', () => { MM.hover = 'close'; if (ST.mmOpen) mmDraw(); }); cl.addEventListener('mouseleave', () => { if (MM.hover === 'close') { MM.hover = -1; if (ST.mmOpen) mmDraw(); } }); }
  mmPaintHitAreas();
  // R25: NO boot-time prefetch. Assets (/mainmenu/*) and glyph pages are requested only by the first open (openMainMenu
  // awaits mmLoad + mmEnsureFonts), so the default boot network/console/first-frame path is unchanged from R24.
}
mmBind();
