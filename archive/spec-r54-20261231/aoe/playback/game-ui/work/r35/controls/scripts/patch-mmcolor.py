import io
p = 'snap/app.js'
s = open(p, encoding='utf-8').read()
anchor = "function drawMinimap() {\n  const cv = $('#minimap'); if (!cv || !terrain) return;\n"
assert s.count(anchor) == 1
ins = """/* R35-CTL: candidate minimap player-dot colours read from the game's own widgetui/UIColors.json
   ColorTables.<colour>.MiniMap column (extracted: playback/ui/logs/ui-colors.json, colour order Blue,Red,Green,
   Yellow,Aqua,Purple,Grey,Orange,White = hud-players p.c 0..8). Data-level evidence only: no disassembly call-site
   showing the minimap draw reads this column has been found yet, so the candidate is opt-in via ?mmcolor=1 and the
   default keeps the reference-sampled pastel PCOL. Everything else in the rollback path stays byte-identical. */
const MM_PCOL_UI = ['#0000ff', '#fe0000', '#00ff00', '#ffff01', '#00ffe1', '#ff00ff', '#434343', '#ff8201', '#ffffff'];
const MMCOLOR_MODE = new URLSearchParams(location.search).get('mmcolor') === '1';
function mmOwnerColor(owner) {
  if (!MMCOLOR_MODE) return colorOfOwner(owner);
  const p = owner ? playerOf(owner) : null;
  const c = p ? p.c : (owner ? owner - 1 : 8);
  return MM_PCOL_UI[c] || MM_PCOL_UI[8];
}

"""
s = s.replace(anchor, ins + anchor)
old = "      const col = r.o === 0 ? (r.t === 10 || r.t === 30 ? '#7f8a52' : 'rgba(200,190,160,.5)') : colorOfOwner(r.o);"
assert s.count(old) == 1
s = s.replace(old, "      const col = r.o === 0 ? (r.t === 10 || r.t === 30 ? '#7f8a52' : 'rgba(200,190,160,.5)') : mmOwnerColor(r.o);")
# read-only api for self-test
ad = "  getControlRules() { /* R30-CTL CTL-02/05/06/07/10/11/12/13 */"
assert s.count(ad) == 1
s = s.replace(ad, "  /* R35-CTL: read-only minimap colour state for the candidate probe. */\n  getMinimapColorState() { return { mode: MMCOLOR_MODE ? 'uicolors' : 'off', data: MM_PCOL_UI.slice(), canvas: (() => { const cv = $('#minimap'); return cv ? { w: cv.width, h: cv.height } : null; })() }; },\n" + ad)
open(p, 'w', encoding='utf-8').write(s)
print('patched')
