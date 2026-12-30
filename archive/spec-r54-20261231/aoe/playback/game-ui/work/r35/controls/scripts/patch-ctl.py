import json
b = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r35/controls/snap/app.js'
s = open(b, encoding='utf-8').read()
icon_map = open('/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r35/controls/scripts/ctl-icon-map.txt', encoding='utf-8').read().strip()

anchor1 = "// R28-C6: the selection card geometry/stat whitelist is reference-fitted (W3 §4-7); default OFF, ?selcard=1 restores it.\n"
assert s.count(anchor1) == 1
ins1 = """/* R33-CTL: evidence-only selection card candidate, opt-in via ?ctl=1 (default untouched, orthogonal to ?selcard=1).
   Rules cited from work/p1-spec/p1-controls/SPEC-FINAL.md (已证实 only):
   - CTL-02 ObjectName CentreLeft(58,44) 500x42 Font2/40 -> screen (292,919.5,250x21), cy 930; text = localized object name.
   - CTL-02 ObjectImage TopLeft(60,60) 120x120 -> screen (293,938,60x60); unit/building icon = widgetui ingame icon for the object
             (icons.datIcon of playback/assets/extracted/mapping/objects.json; DDS->PNG extracted originals, served under /assets/icons/).
   - CTL-02 ObjectHealth "%d/%d" with trunc(cur)/trunc(max); CentreLeft(55,225) 200x40 Font0/32 -> screen (290.5,1010.5,100x20), cy 1020.5, 16px.
   - CTL-02 HPBack TopLeft(60,182) 120x14 FlatColor (57,28,27) -> screen (293,999,60x7);
             HPProgress TopLeft(62,184) 116x10, visible only when max>0, progress = clamp(cur/max,0,1), FlatColor (1,0,0) -> (294,1000,58x5) #ff0000.
             HPLegacyBack additionally needs +0x148==1 which the replay row does not carry -> never drawn here.
   - CTL-03 ObjectOwnerNameCulture CentreRight(380,44) 800x40 Font2/40 Outlined -> screen right edge 853, cy 930; text = owning player's name
             (hud-players row p.n). ObjectOwnerStance has no data field -> not drawn.
   NOT drawn here (no data or unresolved): Charge bars (+0x44), HP-rate icons (+0x48), stance, stats rows (U-7), queue buttons (U-1),
   production Progress (+0xd0 not in the replay row; CA workDone/W needs game-data work units not carried by the row), age/stance text,
   resource IdleWorkers/AgeProgress (U-3), minimap pan (U-4/U-8). */
const CTL_CARD_MODE = new URLSearchParams(location.search).get('ctl') === '1';
const CTL_CARD_ICON = """ + icon_map + """;
const CTL_IMG = {};
function ctlImg(url) { let im = CTL_IMG[url]; if (!im) { im = new Image(); im.onload = () => { if (typeof drawHudText === 'function') drawHudText(); }; im.src = url; CTL_IMG[url] = im; } return im; }
function ctlSelectState(row, player) {
  if (!row) return null;
  const nm = (ST.names && ST.names.objects && ST.names.objects[String(row.m)] || {}).zh || '';
  const icon = CTL_CARD_ICON[String(row.m)] || null;
  // CTL-02: the health TEXT needs both numbers; the BARS additionally need max > 0. ctlHpState already encodes both.
  const hp = ctlHpState(row.hp, row.mh);
  const hpText = Number.isFinite(Number(row.hp)) && Number.isFinite(Number(row.mh)) ? `${Math.trunc(Number(row.hp))}/${Math.trunc(Number(row.mh))}` : '';
  return { name: nm, icon, owner: player && player.n ? String(player.n) : '', hpText, hpBar: hp.visible ? { progress: hp.progress } : null,
           bar: { x: 293, y: 999, w: 60, h: 7, back: 'rgb(57,28,27)' }, prog: { x: 294, y: 1000, w: 58, h: 5, fill: '#ff0000' },
           hpTextX: 290.5, hpTextCy: 1020.5, nameX: 292, nameCy: 930, ownerRight: 853, ownerCy: 930 };
}
function drawCtlSelectionCard(ctx) {
  if (!CTL_CARD_MODE || !ST.font) return;
  const r = findRow(ST.selectedId); if (!r) return;
  const pf = ST.players.frames[ST.frame]; const cur = (pf && pf.w && pf.w.currentPlayerId) || 1;
  const p = r.o ? playerOf(r.o) : null;
  const c = ctlSelectState(r, (p && p.k === cur) || !p ? p : p);
  if (!c) return;
  const ink = 'rgb(57,28,27)';
  ctx.save(); ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'high';
  if (c.icon) { const im = ctlImg(c.icon); if (im.complete && im.naturalWidth) ctx.drawImage(im, 293, 938, 60, 60); }
  if (c.name) stText(ctx, c.name, c.nameX, c.nameCy, 20, ink, { sx: 1.0, sy: 0.95, gain: 1, gamma: 0.62 });
  if (c.owner) stText(ctx, c.owner, c.ownerRight, c.ownerCy, 20, ink, { align: 'right', sx: 0.9, sy: 0.95, gain: 1, gamma: 0.62 });
  if (c.hpBar) {
    ctx.fillStyle = c.bar.back; ctx.fillRect(c.bar.x, c.bar.y, c.bar.w, c.bar.h);
    ctx.fillStyle = c.prog.fill; ctx.fillRect(c.prog.x, c.prog.y, Math.max(0, Math.round(c.prog.w * c.hpBar.progress)), c.prog.h);
  }
  if (c.hpText) stText(ctx, c.hpText, c.hpTextX, c.hpTextCy, 16, ink, { sx: 0.97, sy: 0.95, gain: 1, gamma: 0.62 });
  ctx.restore();
}
"""
s = s.replace(anchor1, ins1 + anchor1)

anchor2 = "  if (ST.selectedId === null && !ST.debug) drawRecordTable(ctx);\n  else if (ST.selectedId !== null && !ST.debug) drawSelectionCard(ctx);\n"
assert s.count(anchor2) == 1
rep2 = "  if (ST.selectedId === null && !ST.debug) drawRecordTable(ctx);\n  else if (ST.selectedId !== null && !ST.debug) { if (CTL_CARD_MODE) drawCtlSelectionCard(ctx); else drawSelectionCard(ctx); }\n"
s = s.replace(anchor2, rep2)

anchor3 = "  getControlRules() { /* R30-CTL CTL-02/05/06/07/10/11/12/13 */\n    return { queue: ctlQueueLayout(64),"
assert s.count(anchor3) == 1
rep3 = "  /* R33-CTL: evidence-only selection-card candidate state for the currently selected row (read-only; opt-in ?ctl=1 for drawing). */\n  getCtlSelectionState() { const r = ST.selectedId != null ? findRow(ST.selectedId) : null; const p = r && r.o ? playerOf(r.o) : null; return { mode: CTL_CARD_MODE ? 'ctl-candidate' : 'off', selectedId: ST.selectedId, state: ctlSelectState(r, p) }; },\n" + anchor3
s = s.replace(anchor3, rep3)
open(b, 'w', encoding='utf-8').write(s)
print('patched', len(s))
