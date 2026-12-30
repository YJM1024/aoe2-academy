import fs from 'node:fs'; import path from 'node:path';
import { launchLive } from './cdplib.mjs';
const outDir='shots';
const live = await launchLive(process.env.W5_URL || 'http://127.0.0.1:54420/?stats=1');
const info={bootMs:live.bootMs};
try {
  info.fonts = await live.ev("JSON.stringify({loaded:window.UIFonts.isLoaded(),stats:window.UIFonts.stats(),stuif:window.__STUIF||null,missingHint:(window.__GAME_UI__.api.getStatsState().tab, Object.keys([[1,''], [2,'显示所有玩家的军事成就。'],[3,'显示所有玩家的经济成就。'],[4,'显示所有玩家的科技成就。'],[5,'显示所有玩家的社会成就。']]).map(k=>0))})");
  info.tabs=[];
  for (const tab of [1,2,3,4,5]) {
    const r = await live.ev(`(()=>{ const b=document.querySelector('#stats-hotspots button.st-tab[data-tab=\"${tab}\"]'); if(!b) return 'nobtn'; b.click(); return 'ok:'+window.__GAME_UI__.state.statsTab; })()`);
    await live.sleep(260);
    const st = await live.ev("JSON.stringify({tab:window.__GAME_UI__.state.statsTab,loaded:window.__GAME_UI__.state.statsLoaded,error:window.__GAME_UI__.state.statsError||null,drawMs:window.__GAME_UI__.state.statsDrawMs,draws:window.UIFonts.stats().draws,glyphs:window.UIFonts.stats().glyphsDrawn,err:window.__stuifErr||null})");
    await live.shot(path.join(outDir, `final-tab${tab}.png`));
    info.tabs.push({tab,click:r,state:JSON.parse(st)});
  }
  info.exceptions=live.exceptions.length; info.console=live.consoleMsgs.filter(m=>m.type==='error').length; info.log=live.logEntries.filter(m=>m.level==='error').map(m=>m.text.slice(0,160));
  console.log(JSON.stringify(info,null,1));
  fs.writeFileSync('tmp/final-live.json',JSON.stringify(info,null,1));
} finally { await live.close(); }
