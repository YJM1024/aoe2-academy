  if(a.startsWith('bt')){
   if(!svPersonal()||s.pov!=='post'||mem.blocked||mem.b.post||!['B03','B04'].includes(s.page))return;
   const key=d.key,v=d.id??el.value;
   if(s.mode==='series'&&s.page==='B03'){
    const blocked=btSeriesBlock();
    if(blocked)return patch({},blocked);
    const y=btSeriesData();
    if(bsJointFrozen())return say('本版已冻结。');
    if(a==='btSet'&&['east','home','exitPlan','window'].includes(key)){
     if(y[key]!==v){
      y[key]=v;
      if(key==='home'&&v==='lost')mem.b.bsNeedsSigning=true;
      btDropApproval();
     }
     return patch({},btSeriesBlock()||btSeriesErrors(y)[0]||'分工可行，须重新核准。');
    }
    if(a==='btApproveSeries'&&bsJointEligible()&&!btSeriesErrors(y).length&&!bsJointReady()){
     btDropApproval();y.approved=true;y.approvalEpoch=bsJointEpoch();
     return patch({},'三人占用已核准，回局间逐人复述。','bt-joint');
    }
    return;
   }
   if(s.mode!=='team')return;
   const x=btGet(),stage=x.stage,card=s.page==='B04',captain=x.actor==='甲',locked=btLocked(x);
   if(s.btVersion!=null&&s.btVersion!==x.version)return say('原案已停用。');
   const note=(text,step=stage)=>{
    x.events.push(x.actor+' · '+text);x.stage=step;
    patch({},text,'bt-state');
   };
   const recalc=()=>{
    const c=btCheck(x);
    return s.btTab==='exit'?c.escape+'。'+c.sync:c.why[0]||'单派西线条件齐，需逐人确认。';
   };
   function revise(changes,extra='',focus=''){
    if(locked)return;
    if(Object.hasOwn(changes,'free')&&!Object.hasOwn(changes,'signal')&&x.follow)changes.signal=changes.free;
    const touched=x.mine||stage!=='draft';
    if(touched){
     x.events.push(x.actor+' · 条件变化，原确认和邀请已停用。');
     (mem.b.teamArchive??=[]).push(btCaptureRow(x));
     x.version++;x.events=[];x.mine=false;x.stage='draft';x.receipt='early';
    }
    Object.assign(x,changes);
    patch(touched?{btVersion:x.version}:{},(touched?'已撤原确认，需重新签收。':'')+extra+recalc(),focus);
   }
   if(a==='btSync'&&!locked){
    x.follow=!x.follow;
    if(x.follow&&x.signal!==x.free)return revise({signal:x.free},'已按首可撤改点同步。');
    return patch({},x.follow?'已选择同步调整。':'已固定，两个时刻可独立调整。');
   }
   if(a==='btDiscard'&&!locked){delete x.freeDraft;return patch({},'已恢复已核时刻。','bt-ms')}
   if(a==='btDirty'||a==='btApply'||a==='btStep'){
    const input=$id('bt-ms'),err=$id('bt-error');
    if(!input||!err||locked)return;
    const edit=message=>{
     const out=$id('bt-margin');
     // 编辑时撤掉旧结论，但保留它占用的高度，避免下方输入框和提交键突然上移。
     if(!out.style.minHeight)out.style.minHeight=out.getBoundingClientRect().height+'px';
     x.freeDraft=input.value;
     out.textContent='时刻尚未应用，暂停接力确认。';
     out.classList.add('warn');
     input.setAttribute('aria-invalid',message?'true':'false');
     err.textContent=message||'请应用时刻或恢复已核时刻。';
     reveal(input,!!message);
    };
    if(a==='btDirty')return edit('');
    const match=/^(\d{2})(?:\.(\d{1,3}))?$/.exec(input.value.trim());
    let time=match?1000*Number(match[1])+Number((match[2]||'').padEnd(3,'0')):NaN;
    if(a==='btStep')time+=Number(d.id);
    if(!Number.isInteger(time)||time<20000||time>30000)return edit('请输入 20～30 秒，最多三位小数。');
    delete x.freeDraft;
    if(time===x.free)return patch({},'沿用本版时刻。','bt-ms');
    return revise({free:time},'',a==='btApply'?'bt-ms':'');
   }
   if(a==='btSet'){
    if(key==='tab'&&Object.hasOwn(btTabs,v)){
     const heading=btTabs[v];
     return patch({btTab:v},heading+'。',el.closest('[data-roving]')?'':'bt-pane');
    }
    if(key==='actor'&&Object.hasOwn(btRoles,v)){
     x.actor=v;
     return patch({},'现在演练'+btRoles[v]+'的操作。');
    }
    if(['cash','voucher','legal','floor','teamFloor','credit'].includes(key)){
     x[key]=v;patch({});return say($id(['floor','teamFloor','credit'].includes(key)?'bt-gain':'bt-payment')?.innerText);
    }
    if(locked)return;
    if(key==='receipt'&&captain&&['accept','check'].includes(stage)){
     x.receipt=v;x.stage='accept';
     return patch({},'实收条件已变，甲须重新核回执。');
    }
    if(key==='free'||key==='signal'){
     const {signal,release,syncValue}=btClockLists(x),choices=key==='signal'?signal:release;
     if(!Object.hasOwn(choices,v))return patch({},'时刻选项已变，请重选。');
     if(key==='free')delete x.freeDraft;
     else x.follow=Number(v)===syncValue;
     return Number(v)===x[key]?patch({},recalc()):revise({[key]:Number(v)});
    }
    if(!Object.hasOwn(teamDefault,key))return;
    if(key==='duplicate'){
     x.duplicate=v;
     return patch({},'按同一承诺号去重，占用不变。');
    }
    if(String(x[key])!==v)return revise({[key]:v});
    return;
   }
   if(a==='btReset'&&!locked)return revise({...teamDefault,freeDraft:null,follow:false},'已恢复双派。');
   const available=btCheck(x);
   if(a==='btMine'&&stage==='draft'&&captain&&!available.why.length){
    x.mine=true;return note('甲已核对并确认本人任务。');
   }
   if(a==='btUndoMine'&&stage==='draft'&&captain){x.mine=false;return note('甲撤回本人确认。')}
   if(a==='btInvite'&&stage==='draft'&&captain&&x.mine&&!available.why.length)return note('甲请求乙接手，待乙本人答复。','invite');
   if(a==='btAccept'&&stage==='invite'&&!captain&&x.mine&&!available.why.length)return note('乙已接受，演练 +18 发出同意。','accept');
   if(a==='btReceive'&&stage==='accept'&&captain&&!available.why.length)return note(available.arrive,'check');
   if(a==='btCommit'&&stage==='check'&&captain&&x.mine&&!available.why.length&&!available.badReceipt){
    return note('联合核准甲乙任务，同时预留四骑，未冻结。','approved');
   }
   if(a==='btCopy'&&card&&stage==='approved'&&!x.copyBy.includes(x.actor)){
    x.copyBy.push(x.actor);return note(x.actor+'已复述个人触发、接替和退出。');
   }
   if(a==='btFreeze'&&card&&captain&&stage==='approved'&&x.copyBy.length===2&&!available.why.length&&!available.badReceipt)
    return note('本版已冻结，实际接管须另核。','frozen');
   if(a==='btSpend'&&captain&&['approved','frozen'].includes(stage)&&!x.spent){
    x.spent=true;return note('独立木账实付 10，同时解同笔 10 预留。');
   }
   function stop(reason){
    x.reason=reason;x.hadHold=['approved','frozen'].includes(stage);x.mine=false;
    return note(reason+'。本版和依赖卡已停用。','cancel');
   }
   if(a==='btTimeout'&&captain&&stage==='invite')return stop('超时无回复');
   if(a==='btDecline'&&!captain&&stage==='invite')return stop('乙已拒绝');
   const mayCancel=stage!=='draft'&&stage!=='cancel'&&(captain||stage!=='invite');
   if(a==='btAsk'&&mayCancel)return show(captain?'撤销这份接力计划？':'撤回本人的接手同意？',
    '<p>本版和依赖卡会立即停用。已支出不退回，实际释放后才能另派。</p>'+
    bar(btn('保留计划','close'),btn(captain?'确认撤案':'确认撤回','btStop',{},'primary')));
   if(a==='btStop'&&mayCancel)return stop(captain?'甲已撤案':'乙已撤回同意');
   if(stage==='cancel'){
    if(a==='btCheckStop'&&captain)return patch({},'已取原停用回执，未重复释放。','bt-state');
    if(a==='btRepeatStop'&&!captain&&x.hadHold&&!x.repeat){x.repeat=true;return note('乙已复述取消，未确认实际释放。')}
    if(a==='btRelease'&&captain&&x.repeat&&!x.release){x.release=true;return note('已查四骑实际释放。')}
    if(a==='btRoute'&&captain&&x.release&&!x.route){x.route=true;return note('已重核转场可达，可另约。')}
    if(a==='btRenew'&&captain&&(!x.hadHold||x.route)){
     (mem.b.teamArchive??=[]).push(btCaptureRow(x));
     mem.b.teamBook={...btNew(x.version+1),dispatch:'west'};
     return patch({btVersion:x.version+1,btTab:'sign'},'独立新案，不继承原签收。','bt-state');
    }
   }
   return;
  }
