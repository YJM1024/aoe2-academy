   if(key==='proofTrack'&&mem.b.post&&Object.hasOwn(bsTracks,v)){
    mem.b.bsAfter=v;
    return patch({},'从本版记录重取。');
   }
   if(key==='bsReplay'&&mem.b.bsReplay){
    mem.b.bsReplay=v;return patch({},v==='same'?'仍须有效裁定。':'绑定冲突，冻结。');
   }
   if(key==='first'||key==='second'){
    const x=bsTable();
    if(x[key]===v)return say('同一裁定，比分与余池保持。');
    if(key==='second'&&(!x.valid||x.stale))return say('先重核首局和后继。');
    if(key==='first'){
     // 重开可重复收件。完整核回原绑定才解除冲突，待裁、重开本身都不更改绑定。
     if(v==='void')mem.b.bsReplay??='same';
     if(['loss','win'].includes(v)){
      if(mem.b.bsReplay&&mem.b.bsReplay!=='same')return say('重开绑定冲突，不能计分。');
      delete mem.b.bsReplay;
     }
    }
    // 即使中间发生待裁或重开，也要记住第二局已有裁定。
    // 先停止其计分，等首局生效并显式复核后继，方可开放第二局。
    const hadSecond=x.two||!!mem.b.series?.hadSecond;
    const first=key==='first'?v:x.first,second=key==='second'?v:'pending';
    const stale=key==='first'&&hadSecond&&['win','loss'].includes(first);
    mem.b.series={first,second,stale,hadSecond:hadSecond||second!=='pending'};
    bsReset();
    return patch({bsRole:'乙'},'按裁定重算，已清本轮确认。');
   }
   if(key==='revise'){
    const x=bsTable();
    if(!x.active||x.two||x.first!=='loss'||bsJointFrozen()||bsUnverified()||!bsJointHome()||(mem.b.bsNeedsSigning&&v!=='read'))return say('旧操作失效。');
    if(mem.b.revise!==(v==='read'))bsReset();
    mem.b.revise=v==='read';
    return patch({},mem.b.revise?'另存后逐人复述。':'已切回赛前预案。');
   }
   if(key==='bsUnfit'||key==='bsNoBase'){
    if(!bsArenaOpen()||bsJointFrozen()||(!bsUnverified()&&!bsJointPassed()))return say('请重新核准。');
    if(mem.b[key]!==(v==='no')){
     mem.b[key]=v==='no';mem.b.bsNeedsSigning=true;mem.b.ack=[];bsJointReset();
    }
    return patch({},'重核本版占用和逐人确认。');
   }
   if(['side','pick','seat'].includes(key)&&s.page==='B01'){
    return patch({[key]:v,bsPreview:null,bsOpened:null},'已更新，请重核试排。');
   }
   if(key==='bsRole')return patch({bsRole:v,bsEdit:false},'已按本人条件重取。');
   if(key==='bsSent')return patch({bsSent:v,...(v==='sent'?{}:{bsMsg:'empty'})},'已切换独立发信题设。');
   if(key==='bsMsg'&&s.bsSent&&s.bsSent!=='sent'&&['ok','late','same','first','last'].includes(v))return say('当前题设未发，不能安排实收。先在甲的练习条件中补回发信。');

