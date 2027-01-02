if(svLimited()&&(a==='find'||a==='lookup'||a==='desk'||a==='share'||a==='verify'||a?.startsWith('sv')))return svDenied();
if(a==='find')return find();
if(a==='lookup'){
 if(!svComposing&&!svJustEnded&&!e.isComposing){
  const form=Object.fromEntries(new FormData(el));
  find(form.term||'',form)
 }
 return
}
if(a==='svScope'){
 const form=Object.fromEntries(new FormData(bodyPanel.querySelector('form[data-a=lookup]')));
 find(form.term||'',{...form,scope:d.id,pending:true});
 reveal(bodyPanel.querySelector('[data-a=svScope][aria-pressed=true]'));return
}
if(a==='svFilter'||a==='svClear'){
 const form=Object.fromEntries(new FormData(bodyPanel.querySelector('form[data-a=lookup]')));
 const target=el.name;
 if(a==='svClear')find('',{scope:form.scope,build:form.build});
 else{
  find(form.term||'',{...form,pending:true});
  bodyPanel.querySelector('select[name="'+target+'"]')?.focus()
 }
 return
}
if(a==='svHit'){
 const hit=svTaskOpen()&&svIndex().find(row=>row[1]===d.id&&row[4]===d.build);
 if(!hit)return svDenied();
 go(hit[0],{build:hit[4],origin:null,...hit[7]});return
}
if(a==='svChapter'){
 const source=svReportAnchor();
 if(!source)return svDenied();
 // 只使本次原句定位失效，保留同一报告和第 03 章。单独的本人收藏不变。
 source.s={...source.s,sentence:null,claim:null,atom:null,instance:null,layer:null,stat:null,returnLostAnchor:true};
 source.focus=null;source.y=0;delete source.search;
 closeAllPanels();say('已清除本次原句位置。返回时请在原章重新选择。');return
}
if(a==='svIdentity'){
 if(mem.lock||restricted()||mem.blocked)return svDenied();
 const options={guest:{who:'访客乙',space:'空白'},owner:svOwner,blank:{who:svProfile().who,space:'空白'},demo:{who:svProfile().who,space:'公开'}};
 if(Trials.anonymous?.()){
  if(!['owner','guestPublic'].includes(d.id))return svDenied();
  options.guestPublic={who:'访客乙',space:'公开'}
 }
 if(!Object.hasOwn(options,d.id))return svDenied();
 resetScope('identity',homes[s.page[0]],{profile:options[d.id]});
 say('已刷新工作区，请重新选择。');return
}
if(a==='desk'){
 if(restricted()||mem.blocked)return svDenied();
 const records=svRecords();
 show('我的学院',svDesk(records));Object.assign(layers.at(-1),{svKind:'desk',records});return
}
if(a==='proofBookmark'&&layers.at(-1)?.svKind==='desk')layers.at(-1).bookmark=svDeskPosition();
if(a==='svContinue')return svContinue(d.id,el);
if(a==='svOutcome'){
 const n=Number(d.id),outcome=svTaskPersonal()&&svPersonalRound(n);
 if(!outcome||!(outcome.abandoned||outcome.revealed||outcome.count!=null))return svDenied();
 go('K04',{kRound:n,origin:null,build:'G1'});return
}
if(['share','svAudience','svView','svPreviewChange','svVisit','svRevoke','svConfirm'].includes(a)){
 if(!svTaskPersonal())return svDenied();
 if(a==='share')show('空间与共享',svShare());
 if(a==='svAudience')show('按接收者预览',svAudience());
 if(a==='svView'){
  const args=Object.fromEntries(new FormData(el));
  const area=$id('svPreview');
  area.innerHTML=args.end<='19:00:00'?'<p role="alert">截止须晚于开始时间。</p>':svProjection(args);
  area.tabIndex=-1;area.focus()
 }
 if(a==='svPreviewChange')$id('svPreview').textContent='已清除上次预览，请重新查看。';
 if(a==='svVisit')show('核验访问',svProjection({person:'b',at:'19:02:59',end:'19:03:00'},d.id));
 if(a==='svRevoke')svRevoke(d.id);
 if(a==='svConfirm')svConfirm(d.id);
 return
}
if(['verify','svRead','svExpand','svBrief','svRemove'].includes(a)){
 if(!svTaskOpen())return svDenied();
 if(a==='verify'){show('异议与复核',svVerify());layers.at(-1).svKind='verify';return}
 if(!Object.hasOwn(svEvidence,d.id)||mem.svRemoved?.[d.id]||(d.id==='B'&&!svTaskPersonal()))return svDenied();
 if(a==='svRead')svRead(d.id);
 if(a==='svExpand')show('原始依据',svStack('<h3>'+svEvidence[d.id][1]+'</h3><p>'+svReadSource(d.id)[3]+'</p>'+btn('改用摘要阅读','svBrief',{id:d.id})));
 if(a==='svBrief'||a==='svRemove'){
  const details=a==='svBrief';
  if(!details)mem.svRemoved={...mem.svRemoved,[d.id]:true};
  const title=details?svEvidence[d.id][0]:'异议与复核';
  const html=details?svDetail(d.id,true):svVerify();
  while(layers.length&&layers.at(-1).title!==title)layers.pop();
  if(!layers.length){
   // 从赛制页直达的字段没有上一级列表，保留底页上的原触发点。
   layers=[{title,html}];fill(layers[0])
  }
  else{
   const layer=layers.at(-1);layer.html=html;layer.scroll=0;
   fill(layer)
  }
  Object.assign(layers.at(-1),{svKind:details?'field':'verify',svBrief:details});
  $id(details?'svTitle':'svList').focus()
 }
 return
}
