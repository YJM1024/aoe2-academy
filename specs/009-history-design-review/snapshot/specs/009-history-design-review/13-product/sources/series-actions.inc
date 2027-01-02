  if(a==='bSearch')return patch({bTerm:document.getElementById('b-term').value.trim()},'已检索本窗口可用存档。','b-term');
  if(a==='bClear')return patch({bTerm:''},'已清除检索条件。','b-term');
  if(a==='bSource'&&d.id==='one')return show('计划依据 · 陌生对手','<p>备战册 A1 · 假设已有熟练马厩开局，不使用对手画像。操作负荷来自独立的 6 秒插入窗练习。</p>');
  if(a==='bsManual'||a==='bsFold')return patch({bsManual:a==='bsManual'},a==='bsManual'?'先定木料和人口。':'已收起。');
  if(a==='bsTry')return go('B02',{mode:'solo',wood:String(s.bsWood||100),pop:String(s.bsPop||9),cap:10,slots:1,root:'manual',origin:null});
  if(['bsPrepare','bsSave','bsOpen'].includes(a)){
   const v=bsVisits(),stamp=v.frozen?'v'+v.rev+':'+v.rate:'own',draft=mem.b.bsDraft;
   if(a==='bsPrepare')return patch({bsPreview:stamp},'预案已检查。');
   if(a==='bsOpen'&&draft?.stamp===stamp)return patch({...draft.fields,bsOpened:draft.n,bsPreview:stamp},'按原选择重开。');
   if(a==='bsSave'&&s.bsPreview===stamp){
    const n=(draft?.n||0)+1;
    mem.b.bsDraft={stamp,n,fields:{seat:s.seat||'乙',side:s.side||'right',pick:s.pick||'hold'}};
    return patch({bsOpened:n},'已保存本窗口草案。');
   }
   return patch({bsPreview:null,bsOpened:null},'材料有变，请重核。');
  }
  if(a==='bsClearStale'&&bsTable().valid&&mem.b.series?.stale){
   mem.b.series={first:mem.b.series.first,second:'pending',stale:false,hadSecond:false};
   return patch({},'已重核后继，第二局仍未结算。');
  }
  if(a==='bsClock'&&Number(d.id)>(mem.b.bsClock||0)){
   mem.b.bsClock=Number(d.id);return patch({},'已按赛务时刻刷新。');
  }
  if(a==='bsRev'&&bsArenaOpen()&&!bsUnverified()&&bsJointHome()&&mem.b.revise&&!mem.b.bsStored){
   mem.b.bsStored=true;return patch({},'修订草案已保存，请核对三人占用。');
  }
  if(a==='bAck'||a==='bsFreeze'){
   if(!bsJointEligible()||bsJointFrozen()||!bsJointPassed()||mem.b.bsUnfit||mem.b.bsNoBase)return say('请先重核房间、保底和占用。');
   const list=mem.b.ack||[];
   if(a==='bsFreeze'){
    if(!Object.keys(bsSeats).every(w=>list.includes(w)))return say('尚缺本人确认。');
    mem.b.bsFrozen=true;mem.b.bsNeedsSigning=false;return patch({},'已冻结本版。');
   }
   if(d.id!==(s.bsRole||'乙'))return say('只能确认本人任务。');
   mem.b.ack=list.includes(d.id)?list.filter(w=>w!==d.id):[...list,d.id];
   return patch({},'本人确认 '+mem.b.ack.length+' / 3');
  }
  if(a==='bsEdit')return patch({bsEdit:!s.bsEdit},s.bsEdit?'仅按本人可见材料演练。':'选择练习条件。');
  if(a==='bsLate'&&bsJointEligible()&&bsJointPassed()&&!bsJointFrozen()&&d.id===(s.bsRole||'乙')){
   const sent=generation,seat=d.id;
   // 服务先报开赛，再到达旧版本人确认。重用正常确认的授权检查。
   queueMicrotask(()=>{
    if(sent!==generation||mem.blocked||!bsJointEligible())return say('晚到回复已丢弃。');
    act('bAck',{id:seat});
   });
   return resetScope('game','B04',{closedReason:'early'});
  }

