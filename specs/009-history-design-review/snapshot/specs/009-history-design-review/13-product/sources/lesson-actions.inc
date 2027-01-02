case 'kRole':{
 if(p!=='K05'||round.abandoned||!Object.hasOwn(roles,id)||id===kSeat(s))return;
 if(kSeat(s)==='screen'&&id!=='host')return;
 mem.k[p]={...round,draft:null,seat:id};
 // 换席先清旧域历史、弹层和未交草稿，不复用原焦点和已选查询。
 dismiss();clearHistory();
 s={...base(p),kRound:round.round,kRole:id};
 paint();say(roles[id]);break}
case 'kDraft':{
 if(!el.form||el.form.dataset.a!=='kSubmit'||!kCanWrite(p,round,el.form.dataset.id))return;
 const draft=kRead(el.form),issue=round.draft?.issue;
 if(issue){
  if(kRules[issue[0]](draft))draft.issue=issue;
  else kIssue(el.form,null);
 }
 mem.k[p]={...round,draft};
 break}
case 'kSubmit':{
 if(!kCanWrite(p,round,id))return say('本轮不可重复交卷');
 const answer=kRead(el),failure=kError(answer);
 if(failure){
  mem.k[p]={...round,draft:{...answer,issue:failure}};
  kIssue(el,failure);return;
 }
 kIssue(el,null);
 mem.k[p]={...round,draft:answer};
 show('确认锁答？','<p>'+kLabel(p,round.round)+' · '+(roles[id]||'本人')+'。确认后不可改写'+(p==='K05'?'，同时确认本房':'')+'。</p>'+kAnswer(answer)+'<div class="bar">'+btn('继续编辑','close')+btn('确认锁答','kConfirm',{id,round:round.round},'primary')+'</div>');
 break}
case 'kConfirm':{
 const answer=round.draft;
 if(!kCanWrite(p,round,id)||Number(d.round)!==round.round||!answer||answer.role!==id||kError(answer))return;
 const receipt=kReceipt(p,id,round.round);
 const original={...answer,receipt,confidence:Number(answer.confidence)};
 mem.k[p]={...round,answers:{...round.answers,[id]:original},draft:null};
 patch({},'本次答案已锁定','k-lesson');break}
case 'kReveal':{
 if(!kCurrentTask(p)||round.revealed||round.abandoned)return;
 if(p==='K05'){
  if(kSeat(s)!=='host')return;
  if(!round.answers.a||!round.answers.b)return show('仍在等待确认',kProgress(round)+'<p>不得提前揭晓。请两房本人交卷并确认。</p>');
  if(round.noGrant)return show('共同讲评暂不可用','<p>尚缺全员许可。请重新核验后再揭晓。</p>');
  show('确认统一揭晓？',kProgress(round)+'<p>'+kLabel(p,round.round)+' · 全员和主持许可已核。向两房及投屏开放公共讲评。</p><div class="bar">'+btn('取消','close')+btn('确认统一揭晓','kPublish',{round:round.round},'primary')+'</div>');
 }else if(p==='K04'&&round.answers.self){
  mem.k[p]={...round,revealed:true};mem.lock='';
  patch({},'本题已揭晓','k-lesson');
 }
 break}
case 'kPublish':{
 if(!kCurrentTask('K05')||p!=='K05'||kSeat(s)!=='host'||Number(d.round)!==round.round||round.revealed||round.abandoned||round.noGrant||!round.answers.a||!round.answers.b)return;
 mem.k[p]={...round,revealed:true};mem.lock='';
 patch({},'本轮已统一揭晓','k-lesson');break}
case 'kGrant':{
 if(p!=='K05'||kSeat(s)!=='host'||!kCurrentTask(p)||round.abandoned||round.revealed)return;
 mem.k[p]={...round,noGrant:!round.noGrant};patch({},round.noGrant?'已逐人重核授权，请重新申请统一揭晓':'已暂停共同讲评');break}
case 'kQuit':{
 const text=kEndText(p);
 if(text)show(p==='K05'?'放弃本轮？':'放弃本次？',text+'<div class="bar">'+btn('取消','close')+btn('确认放弃','kEnd',{round:round.round})+'</div>');
 break}
case 'kEnd':{
 if(Number(d.round)===round.round&&Trials.lessonEnd(p))patch({},'本轮已结束','main');
 break}
case 'kAgain':{
 if(kWaiting()||mem.lock||!lockPage(p)||(!round.abandoned&&!round.revealed)||(p==='K05'&&!round.abandoned&&kSeat(s)!=='host')||(s.kRound&&s.kRound!==round.round))return;
 const past=mem.k.past??={};(past[p]??=[]).push({round:round.round,count:kCount(round),abandoned:!!round.abandoned});
 mem.k[p]={round:round.round+1,answers:{},revealed:false};
 go(p,{kRound:round.round+1,kRole:p==='K05'?'host':'self'});break}
case 'kNovel':
 if(p==='K04'&&round.revealed&&!mem.lock&&!kWaiting())show('迁移未测','<p>本题已见，只作复习。同源剪辑、改名、旧号看过或同系列另一局都不能充作独立新题。</p><p>本次没有合格异局，分母为空。等待补题，重核本人跨库曝光、独立系列、同档难度、实际操作与延迟复测。能说对理由不能证明亲自做到，不据此晋级。</p>'+btn('继续复习','close'));
 break;
case 'kLessonCompare':
 if(p==='K04'&&round.revealed&&!mem.lock&&!kWaiting()&&['remote','equal'].includes(id)){
  mem.k[p]={...round,compare:id};patch({});
 }
 break;
case 'kRevision':{
 if(p!=='K04'||!round.revealed||mem.lock||kWaiting()||el.form?.dataset.a!=='kRevise')return;
 const edit={message:el.value};
 if(round.edit?.issue){
  if(edit.message.trim())kIssue(el.form,null);
  else edit.issue=round.edit.issue;
 }
 mem.k[p]={...round,edit};break}
case 'kRevise':{
 if(p!=='K04'||!round.revealed||mem.lock||kWaiting())return;
 const note=new FormData(el).get('message');
 if(!note?.trim()){
  const edit={message:note,issue:['message','先写下你的订正']};
  mem.k[p]={...round,edit};
  kIssue(el,edit.issue);return;
 }
 mem.k[p]={...round,note,edit:null};patch({},'订正已另存，首答未变');break}
