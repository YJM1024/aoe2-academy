# r30-menus working notes (internal)

Scope: edit only `snap/` under this directory. No public edits, no git, no browser. Report at `REPORT.md`.

## Verified facts
- snap/app.js 3438 lines. MM_ENABLED via ?mainmenu=1 (MEN-06 conflict: native default enabled, F10 default key; Esc is close hotkey). MM_ITEMS static 7 at app.js:3176-3184 with approximated help strings.
- Native strings (work/p1-spec/p1-menus/evidence/strings-zh-menus.tsv): 300156 点击关闭此弹出窗口。 300157 点击退出当前的游戏。 300158 点击放弃当前的游戏 300160 点击加载另一局游戏。 300162 点击打开选项菜单。 300163 点击重新开始当前的游戏。 300164 点击查看本局游戏的统计。 19353 使用 CA 旁观.
- Visibility (r2/MENU-VISIBILITY.md §2.2): rebuild predicate. Always: Quit(0), Options(7), Cancel(10). Stats(2) iff w22_0 = obj+0x88!=0 || A+0x89!=0 || f_1033888d4()!=0. Load(5) iff w25 (complex: f_102ca2854, global+0xd98 bit, obj+0x24==0). Restart(9) iff B91==0 && w21==0 where B91=(A+0x91!=0), w21=(obj+0x24==1). CA independent control, condition unknown. Field semantics undetermined → replay truth table not proven; default must reproduce observed 7.
- Restart confirm (MEN-09): dialogconfirmrestartreplay: background PoppupBackground_1 1280x720 design → 640x360 @1920 (centered 640,360 → x=640,y=360); text 12100 「从头开始？」; buttons 是(4003, Enter), 否(4004, Esc), ButtonRedNormal, font 42 design → 21px.
- End prompt (MEN-14): engine self-drawn, string 9016 「游戏回放已完成。」, draw item endgame_text, font size related param 5. Current END_TITLE text already 9016. Status approximate; not formal basis.
- Stats social column (MEN-19 revision): first column getter reads attr 12 when mode==1 else 34; never 36. statistics json columns: society: wonders-or-castle-column 12/34, castles 34 (non-mode-1), relicsCaptured 13, relicGold 27, maxVillagers 5, survived 22. GETTERS military 0,41,1,42,10,3; eco 37,38,39,40,28; tribute 44/32; tech explored 7, researchCount 17, pct formula.
- Research pct engine formula: trunc(100*N/C), C=0x103228ee0; data-verified C=B-6, B counts research states {1,2,3} with buildObjId>0 and civ prereq; values in hud-extra.json players.k.tech.researchPct already 59/72/70/73/25/38/56/55.
- hud-extra.json (playback/game-ui/data/): players.k = {team,name,age[],ageUps[],mil{kills,lost,razed,buildingsLost,converted,maxArmy},eco{food,wood,stone,gold,trade,tributeSent,tributeRecv},tech{age[],explored,researchCount,researchPct},soc{wonders:0,castles,...}} ; soc.wonders = VPM[36] (candidate, no instruction support); soc.castles = VPM34. vpmIndex map included. No attr 12 / mode field in hud-extra.
- app.js statsDetailCells(tab) at ~2590: tab5 first push soc.wonders; uses ST.extra.players[String(k)]. stDetailCache.
- Stats footer ST_FOOTER first label 返回回放 (deliberate replay wording; SPEC.md MEN-16 says native 返回主菜单 — note in REPORT). drawStatsFooter, buildStatsHotspots; closeStats on back; others toast 离线原型：该按钮暂未接入.
- Keyboard: window keydown at ~2227: mmOpen→mmKeydown; statsOpen→Esc close; endOpen handlers; MM_ENABLED Esc→openMainMenu (MEN-06 conflict; Esc native is close hotkey while F10 is MENU default). No S key for stats.
- API at app.js ~3380-3438: window.__GAME_UI__.api includes openMainMenu/closeMainMenu/toggleMainMenu/getMainMenuState/mainMenuAct/mainMenuHover/mainMenuFocus/openStats/closeStats/setStatsTab/getStatsState/getEndState/openEndPrompt/closeEndPrompt/getTimeline.
- Audio engine snap/audio-engine.js exists. audio-test.html exists.
- index.html: #stats-screen (canvas#statscanvas? + #stats-hotspots), #end-screen (canvas#endcanvas, .end-btn buttons, #end-note), #mainmenu (#mmcanvas, #mm-close, #mm-items, #mm-note). CSS line 196-203 end-screen; #stage.end-open hides others; #stats-hotspots button transparent; #mainmenu .mm-hit etc.
- Assets available in snap: mainmenu/{button_active,hover,normal,caicon,close_*,header_ornaments,popup_bg}.png; public paths /data/end/, /end-assets/buttons/ButtonRedNormal.png|Hover.png, /stats-assets/... are served by server outside snap (do not rely on public edits).
- Options spec: screenoptions-controls.json at work/p1-spec/p1-menus/r2/ (keys meta,summary,chrome[22],pages[5] each tab/tabZh/xamlFile/columns/xamlColumns/xamlControls/jsonOnlyNames). 122 items, 71 with rectDesign/rect1920. Original design space 3840x2160 → ×0.5 for 1920x1080. Tabs x=525,975,1425,1875,2325 w500 h180 → ×.5. Confirm(555,1860) Cancel(1105,1860) Reset(1655,1860) 500x70. Title (1725,243,400x64). Five tabs 界面/图像/音频/游戏/热键. MEN-10: main menu options → dialogsimplesettingsmenu (big button 选项 → full options screen; 取消 returns; close 关闭). Full options screen not implemented in snap.

## Decisions taken (all default-to-original / minimal honest)
(记录到 REPORT)

## Remaining steps
1. Edit app.js: verbatim help strings; conditional visibility; restart confirm; social col attr12/34; S hotkey; F10 menu key (native default) while keeping Esc close inside menu; maybe default-enable menu (remove ?mainmenu=1 gate) per MEN-06 — risk changing boot default; report.
2. REPORT.md.
