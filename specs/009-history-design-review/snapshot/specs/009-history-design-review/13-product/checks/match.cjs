'use strict';
module.exports=async({p,fresh,check,mark,width,assert,button,act})=>{
 const q=sel=>p.locator(sel), read=async(sel='#main')=>(await q(sel).innerText()).trim(), inView=async(sel,str)=>(await read(sel)).includes(str);
 const press=name=>button(name).click(), pick=k=>q('#m-event').selectOption(k), pov=k=>q('#m-pov').selectOption(k);
 const open=async sel=>{const label=q(sel+' > summary');if(await q(sel).getAttribute('open')===null)await label.click()};
 const seen=async()=>[await read('.m-score time'),await read('#m-title'),await q('#m-event').inputValue(),await q('.m-spots [aria-pressed=true]').getAttribute('data-id')];
 const shot=name=>p.screenshot({path:'/private/tmp/aoe13-match-'+name+width+'.png'});

 // 13C 第二版。首屏与主动回查从真实选择开始；历史另走浏览器前后两向。
 await fresh('M04');
 await mark('AC103','前·先手选 F，再切到场，看首屏与入口');
 await q('.m-spots button[data-id="F"]').click();await pick('E08.arrive');
 await q('.m-score h1').click();await p.keyboard.press('Home');
 await p.waitForFunction(()=>window.scrollY===0);
 const geometry=await p.evaluate(()=>{
   const controls=[...document.querySelectorAll('.m-inspect>.m-data dd,.m-next button')];
   const records=controls.map(el=>{
     const r=el.getBoundingClientRect(),cx=(r.left+r.right)/2;
     const active=[r.top+2,r.bottom-2].every(y=>el.contains(document.elementFromPoint(cx,y)));
     return [el.textContent,Math.round(r.top),Math.ceil(r.bottom),active&&r.top>=0&&r.bottom<=innerHeight];
   });
   return [scrollY,innerHeight,records];
 });
 await mark('AC103','首屏位置与可见性，按上边和下边各取一点核遮挡',geometry);
 await shot('arrival');
 await check('AC103','首屏可读实到、两个参照和核对入口，未被顶底栏盖住',[geometry[0],...geometry[2].slice(0,4).map(row=>[row[0],row[3]])],[0,['26:22 · arrived',true],['26:00 · 晚 22 秒',true],['26:10 · 晚 12 秒',true],['核对条件',true]]);

 const keyButton=(key,id)=>q('button[data-key="'+key+'"][data-id="'+id+'"]');
 const currentHorse=async()=>q('[data-key=horse][aria-pressed=true]').getAttribute('data-id');
 const place=async()=>[await q('#m-event').inputValue(),await q('.m-spots [aria-pressed=true]').getAttribute('data-id'),await currentHorse(),await q('.fa-figure').count(),await q('#m-pov').inputValue()];
 const waitPage=async name=>p.waitForURL(url=>url.hash==='#'+name);
 const goHistory=async(to,forward=false)=>{if(forward)await p.goForward();else await p.goBack();await waitPage(to)};
 const selectAt=async(atom,spot,horse,missing=true)=>{
  await fresh('M04');await pick(atom);
  if(spot)await q('.m-spots button[data-id='+spot+']').click();
  await open('#m-objects');await keyButton('horse',horse).click();
  if(missing)await press('试撤连通资料');
 };

 // 第三版 R01。由赛后缩域与从未揭晓的本人入口均须保留观察目标。
 const lateData=async()=>q('#main').evaluate(el=>{
  const attr=[...el.querySelectorAll('[aria-label],[aria-valuetext],[title],[alt]')].map(e=>['aria-label','aria-valuetext','title','alt'].map(a=>e.getAttribute(a)||'').join(' '));
  return [...new Set((el.textContent+' '+attr.join(' ')).match(/25:10|25:34|25:36|25:40|26:22|26:10|E08\.|警戒差|骑兵秒|实启 25:40|实际启动/g)||[])];
 });
 const observer=async()=>[...await place(),await read('.m-score time'),await inView('.m-inspect','A 当时可知 · 截至 25:12'),await lateData()];
 for(const [domain,label] of [['W02','查路线'],['K02','核对条件'],['B02','试算出发'],['M05','查当时的选择']]){
  await fresh(domain);
  await check('AC024','R01 冷开 '+domain+' 不附观察者或原事件',[await act('observe').count(),await act('origin').count()],[0,0]);
  for(const [start,spot,horse,missing] of [['M04','W','11',true],['M01','G','9',false]]){
   const msg='R01 '+start+'→'+domain+' '+spot+' a'+horse;
   const expected=['E06.d',spot,horse,missing?0:1,'u','25:12',true,[]];
   await fresh(start);await mark('AC024',msg+' 前·本人查收报与成员');
   if(start==='M01'){await press('先看本人时限');await press('进入时刻工作台')}
   else{await pick('E06.d');await press('试撤连通资料');await pov('u')}
   await q('.m-spots button[data-id='+spot+']').click();
   await open('#m-objects');await keyButton('horse',horse).click();
   await check('AC024',msg+' 原镜头和本人截止',await observer(),expected);
   await press(label);await waitPage(domain);
   await check('AC024',msg+' 仅本人回查，无赛后或后轨',[await act('observe').innerText(),await act('origin').count(),await lateData()],['返回观察者',0,domain==='B02'?['25:40']:[]]);
   if(domain==='B02')await check('AC024',msg+' 25:40 只作练习标尺，默认拟启仍是 25:18',[await inView('#b-hint','练习范围 25:12 至 25:40'),await q('#b-time').inputValue(),await q('.b-observed').count()],[true,'25:18',0]);
   await act('observe').click();await waitPage('M04');
   await check('AC024',msg+' 主动回到首代、现场和原焦点',[...await observer(),await q('#m-event:focus').count(),await inView('.m-who','已选 a'+horse+' 首代'),await inView('.m-site','镜头 · '+spot)],[...expected,1,true,true]);
   await goHistory(domain);await goHistory('M04');
   await check('AC024',msg+' 浏览器退回保留原出站按钮',[...await observer(),await q(':focus').innerText()],[...expected,label]);
   await goHistory(domain,true);await goHistory('M04',true);
   await check('AC024',msg+' 浏览器前进回同席',await observer(),expected);
  }
 }
 await fresh('M01');await press('先看本人时限');await act('observe').click();await waitPage('M04');
 await check('AC024','R01 本人概览的初始观察点',await observer(),['E06.d','F','0',1,'u','25:12',true,[]]);
 await q('.m-spots button[data-id=S]').click();await open('#m-objects');await keyButton('horse','12').click();
 await press('查路线');await press('另试路线条件');await waitPage('W03');
 await check('AC024','R01 转到规则比较仍限本题',[await act('observe').count(),await lateData()],[1,[]]);
 await act('observe').click();await waitPage('M04');
 await check('AC024','R01 经 W02、W03 后原来处仍为南外路 a12',await observer(),['E06.d','S','12',1,'u','25:12',true,[]]);
 await press('试算出发');await press('G2 · 100');await press('沿用前提，只换距离');
 await check('AC024','R01 仅切试算距离，未给赛后读数',[await q('.b-observed').count(),await act('origin').count(),await q('[data-key=build][aria-pressed=true]').innerText()],[0,0,'G2 · 100']);
 await act('observe').click();await waitPage('M04');
 await check('AC024','R01 G2 试算后回 G1 原席和原镜头',[...await observer(),await inView('body','FG-01 · G1')],['E06.d','S','12',1,'u','25:12',true,[],true]);
 await pov('other');await q('.m-spots button[data-id=G]').click();
 await press('查路线');await act('observe').click();await waitPage('M04');
 await check('AC024','R01 无收报依据只留镜头，不生事件或成员',[await q('#m-pov:focus').count(),await q('#m-pov').inputValue(),await q('.m-spots [aria-pressed=true]').getAttribute('data-id'),await q('#m-event,#m-objects').count(),await lateData()],[1,'other','G',0,[]]);
 await pov('b');await pick('E07.commit');await q('.m-spots button[data-id=W]').click();
 await q('#primary-nav [data-id=K]').click();await press('回到观察者选择');await waitPage('M04');
 await check('AC024','R01 B 受限跳转退回派令，不误选同刻选择或 A 的四骑',[await q('#m-pov').inputValue(),await q('#m-event').inputValue(),await q('.m-spots [aria-pressed=true]').getAttribute('data-id'),await q('#m-objects').count(),await lateData()],['b','E07.commit','W',0,[]]);
 await fresh('M04');
 await check('AC024','R01 独立冷开工作台不续本人或缺图状态',await place(),['E06.d','F','0',1,'post']);


 // 第三版 R03。三种成员集经原事件、知识与同局分析往返。以三项分母和可见原窗核验。
 const rates=()=>q('.st-rates strong').allInnerTexts(),windows=()=>q('.st-records .st-row button').allInnerTexts();
 const choose=async ids=>{
  for(const id of ids)await press('勾选 '+id);
  await press('预览研究样本');await press('确认冻结并比较');await waitPage('M07');
 };
 const allRates=['4/6','3/5','3/6'];
 for(const [ids,expected] of [[['FG-03'],['0/1','0/1','1/1']],[['FG-01','FG-03'],['0/2','0/2','1/2']],[['FG-01','FG-03','FG-04'],['1/3','1/3','1/2']]]){
  const only=ids.length===1,msg='R03 '+ids.join('＋'),summary='所选 '+ids.join('、')+' · 03 改近路';
  const sameStudy=async label=>check('AC050',msg+' '+label,[await rates(),await windows(),await inView('.st-research',summary),await button('按局').getAttribute('aria-pressed'),await button('只看反例').getAttribute('aria-pressed')],[expected,ids.map(id=>id+'/A'),true,'true',String(only)]);
  const sameKnowledge=async label=>check('AC050',msg+' '+label,[await rates(),await inView('.st-knowledge',summary)],[expected,true]);
  await fresh('M01');await mark('AC050',msg+' 前·仅选本批，改证近路，按局核算');
  await choose(ids);await press('03 改近路');await press('按局');if(only)await press('只看反例');
  await sameStudy('原始批次、路径、反例过滤和原窗');
  if(only){
   await press('去图谱查分母');await q('#k-node-2').click();await press('查外路规则');await press('另试路线条件');await press('核时限与反例');
   await sameKnowledge('经图谱、外路、规则比较到知识');
   await press('查看跨局研究');await sameStudy('主动回到单选反例');
   await press('去图谱查分母');await q('#k-node-1').click();await press('定位收报 25:12');await waitPage('M04');
   await check('AC050',msg+' 原席收报和焦点',[...await place(),await q('#m-event:focus').count()],['E06.d','F','0',1,'post',1]);
  }else{
   await press('FG-01/A');await check('AC050',msg+' 01 原窗只读本次材料',[await inView('#main',summary),await inView('#main','1540000 毫秒')],[true,true]);
   await press('回查原局实启');await check('AC050',msg+' 同局启动及原镜头',[...await place(),await q('#m-event:focus').count()],['E08.start','W','0',1,'post',1]);
  }
  await press('核对条件');await waitPage('K02');await sameKnowledge('回查原局后核对条件');
  for(const [label,at,spot] of [['定位实启 25:40','E08.start','W'],['定位到齐 26:22','E08.arrive','G']]){
   await press(label);await waitPage('M04');
   await check('AC050',msg+' '+label+' 保留真实事件',[...await place(),await q('#m-event:focus').count()],[at,spot,'0',1,'post',1]);
   await press('核对条件');await waitPage('K02');await sameKnowledge(label+' 回原批');
   await goHistory('M04');await check('AC050',msg+' '+label+' 后退还原事件与焦点',[await q('#m-event').inputValue(),await q(':focus').innerText()],[at,'核对条件']);
   await goHistory('K02',true);await sameKnowledge(label+' 前进仍按原批');
  }
  await press('查看跨局研究');await sameStudy('知识页主动回查研究');
  await goHistory('K02');await act('origin').click();await waitPage('M04');await press('跨局研究');
  await sameStudy('回到齐原事件后由比赛菜单回查研究');

  if(ids.length===2){
   await goHistory('M04');await press('查原件字段');
   await check('AC050',msg+' 到齐原字段、原窗及标题',[await inView('.mr-source-title','E08.arrive'),await inView('.mr-value','1582000 毫秒'),await inView('.mr-origin','F411.1')],[true,true,true]);
   await press('查 L1 · 执行进度');await waitPage('M05');await press('跨局研究');
   await sameStudy('到齐原字段进入分层再返研究');
   await press('双方概览');await press('26:22');await waitPage('M04');await press('查关联原句');await waitPage('M06');
   await check('AC050',msg+' 同局报告定位原句',await inView('.mr-claim-title','F411.1'),true);
   await press('跨局研究');await sameStudy('经概览、原事件到同局报告再返研究');
   await press('比赛库');await choose(['FG-01']);
   await check('AC050',msg+' 显式重筛为单选 01',[await rates(),await windows(),await button('03 改近路').count()],[['0/1','0/1','0/1'],['FG-01/A'],0]);
  }else if(only){
   await goHistory('M04');await pov('u');await press('核对条件');await waitPage('K02');
   await check('AC050',msg+' 受限本人不显原批与其他局', [await q('.st-rates').count(),await inView('#main','FG-03'),await lateData()],[0,false,[]]);
   await act('observe').click();await waitPage('M04');await pov('post');await press('跨局研究');
   await check('AC050',msg+' 重新切赛后为独立获准集',[await rates(),(await windows()).length], [allRates,7]);
  }else{
   await press('时刻工作台');await press('另看转兵回放');await waitPage('M04');
   await check('AC050',msg+' 独立转兵回放不附渡口分母',[await q('.st-rates').count(),await inView('#main',summary)],[0,false]);
   await goHistory('M04');await press('跨局研究');await sameStudy('浏览器返回先前可读的同一工作台再回原批');
  }
 }
 await fresh('M04');await pick('E08.start');await press('核对条件');
 await check('AC050','R03 独立冷开实启不沿用上次局组',await rates(),allRates);

 for(const [domain,label] of [['B02','试算出发'],['K02','核对条件'],['W02','查路线']]){
  for(const [atom,spot,horse,missing] of [['E08.arrive','F','10',true],['E08.accept','W','12',true],['E08.start','S','9',false]]){
   const msg=domain+' '+atom+' '+spot+' a'+horse, wanted=[atom,spot,horse,missing?0:1,'post'];
   await mark('AC024','前·原点复位 '+msg);
   await selectAt(atom,spot,horse,missing);
   await check('AC024','选点、业务材料与成员 '+msg,await place(),wanted);
   await press(label);await waitPage(domain);
   await check('AC024','出站仍以原时刻为来处 '+msg,(await act('origin').innerText()).includes(atom==='E08.arrive'?'26:22':'25:40'),true);
   await act('origin').click();await waitPage('M04');
   await check('AC024','主动回原事件和焦点 '+msg,[...await place(),await q('#m-event:focus').count(),await inView('.m-who','已选 a'+horse+' 首代')],[...wanted,1,true]);
   await goHistory(domain);await goHistory('M04');
   await check('AC024','历史退回原镜头、缺件和出站控件 '+msg,[...await place(),await q(':focus').innerText()],[...wanted,label]);
   await goHistory(domain,true);await goHistory('M04',true);
   await check('AC024','浏览器前进仍为同项 '+msg,await place(),wanted);
   if(missing){
    await press('恢复路线示意');
    await check('AC024','明确恢复才得图 '+msg,await place(),[atom,spot,horse,1,'post']);
    await goHistory(domain);await goHistory('M04');
    await check('AC024','重新绑定后历史不倒退旧供给 '+msg,await place(),[atom,spot,horse,1,'post']);
   }
  }
 }

 const cut=async key=>{
  await act('access').filter({visible:true}).first().click();
  await press('核对凭据'); await press(key==='receipt'?'撤回本席收报':'撤回 G1 外路规则');
 };
 const restorePoint=async key=>{
  await press(key==='receipt'?'取得新送达和新批准':'取得同域规则和新批准');
  await press('重算并重开原位置');
 };
 for(const [kind,code] of [['receipt','AC045'],['rule','AC046']]){
  for(const [atom,spot,horse,time] of [['E06.a:due','S','11','26:00'],['E08.start','W','9','25:40'],['E08.arrive','W','12','26:22']]){
   const label=kind+' · '+atom+' / '+spot+' / a'+horse;
   await mark(code,'前·改变证据后重建原事件 '+label);
   await selectAt(atom,spot,horse);
   await press('核对条件');await waitPage('K02');await press('试算出发');await waitPage('B02');
   await cut(kind);
   if(kind==='receipt'){await press('时限讲解');await press('另提缺证题')}
   await press('原局事件');await waitPage('M04');
   await check(code,'撤证期间仅保留独立获准项 '+label,await q('#pr-origin dd').allInnerTexts(),[time+' · '+atom,spot==='W'?'西坡':'南外路','a'+horse+' · 首代','连通资料缺失，保留文字事件']);
   await restorePoint(kind);
   await check(code,'获准重开仍定位原子与成员，不偷补图 '+label,[...await place(),await q('#m-event:focus').count()],[atom,spot,horse,0,'post',1]);
  }
 }
 await fresh('K02'); await mark('AC046','前·独立冷开无原局定位，撤证后重选');
 await cut('rule');await press('原局事件');
 await check('AC046','无原点不允许自动落到到场',[await inView('#main','请重选记录'),await q('#pr-origin').count()],[true,0]);
 await restorePoint('rule');
 await check('AC046','补规则后仍须明确选择',[await read('#main h1'),await q('#m-event').count()],['请重新选择原事件',0]);
 await press('25:40 回防令受理');
 await check('AC046','重选后可查确切同刻项',[await q('#m-event').inputValue(),await inView('.m-data','accepted')],['E08.accept',true]);

 for(const [suffix,claim,expected] of [
    ['event','F103.6','本局无赛事裁定'],['resign','F103.2','A · 认输信号'],
    ['last','F103.1','第 1680 秒 · 末次观测'],['sequence','F103.4','末读 → A 认输 → 局内结束'],
    ['end','F103.5','B 胜 · 28:00']]){
   const atom='E11.'+suffix;
   await fresh('M03');await press('结算');await mark('AC023','前·主动切换结算原子 '+atom);
   await keyButton('atom',atom).click();await press('查这项原证');
   await check('AC023','精确原证 '+atom,[await inView('.mr-source-title',atom),await inView('.mr-origin',claim)],[true,true]);
   await press('回双方概览');await press('查看分层依据');
   await check('AC023','同字段分析 '+atom,[await inView('.mr-example-id',claim),await read('.mr-conclusion')],[true,expected]);
   await press('回双方概览');await press('读复盘报告');
   await check('AC023','同字段原句 '+atom,await inView('.mr-claim-title',claim),true);
   await press('回双方概览');
   await check('AC023','同字段主动返回 '+atom,await keyButton('atom',atom).getAttribute('aria-pressed'),'true');
   if(suffix==='event'){
    await press('移除结束记录');await press('查看分层依据');
    await check('AC023','局内结束已撤，赛事适用性独立',[await read('.mr-conclusion'),await inView('.mr-gap','时长待核')],['本局无赛事裁定',true]);
    await press('恢复结算并重配');await press('回双方概览');
    await check('AC023','恢复独立结束后仍选赛事而非胜方',[await keyButton('atom',atom).getAttribute('aria-pressed'),await inView('.m-compare','B 胜')],['true',true]);
   }
 }

 await fresh('M04');
 await mark('AC024','前·双汊渡口事件桌',await seen());
 await shot('table');
 const track=q('[data-a="mRail"]'), bounds=await track.boundingBox();
 await track.click({position:{x:(1534-1420)/(1582-1420)*bounds.width,y:bounds.height/2}});
 if(await q('dialog[open]').count())await press('25:34　渡口已被控制');
 await check('AC024','按事件钟点时间轴，邻近项选择控制事件',[...await seen(),await inView('.fa-figure','路线示意 · 非实测位置'),await inView('.fa-figure','近路封锁')],['25:34','渡口已被控制','E07.block','F',true,true]);
 await mark('AC024','前·反选西坡与原代四骑');
 await q('.fa-hit[data-id="W"]').click();
 await open('#m-objects');
 await press('a9');
 await check('AC024','对象只读本刻，原事件不跳未来',[...await seen(),await read('.m-object-state'),await inView('#m-objects','抵达')],['25:34','渡口已被控制','E07.block','W','a9 · 首代 · 25:34 · 西坡 W 可调，原岗替班未证。',false]);
 await press('试换同号下一代');
 await check('AC024','换代停止跟随',await inView('.m-object-state','停止跟随'),true);
 await press('回原代核对');
 await check('AC024','回原代仍在同刻',await inView('.m-object-state','首代 · 25:34'),true);
 await mark('AC024','前·重新选地点，切断连通材料');
 await q('.m-spots [data-id=F]').click();
 await press('试撤连通资料');
 await check('AC024','事件表保留末点，示意停用',[await q('.fa-figure').count(),await q('.m-sequence button[aria-pressed=true]').getAttribute('data-id'),await inView('.m-scene','最后选中点')],[0,'E07.block',true]);
 await q('.m-sequence [data-id="E07.receipt"]').click();
 await press('恢复路线示意');
 await check('AC024','文字选中后恢复同一刻与镜头',[...await seen(),await q('.fa-hit[data-id=F].fa-selected').count()],['25:36','封路确认送达','E07.receipt','F',1]);

 await fresh('M04');
 await mark('AC025','前·赛后全图对照');
 await pick('E07.block');
 await check('AC025','全图 25:34 近路已断',await inView('.fa-figure','近路封锁'),true);
 await pov('u');
 await check('AC025','A 25:34 未确认，重建视角后没有后轨残留',[await read('.m-score time'),await read('#m-title'),await inView('.fa-figure','近路封锁'),/25:36|25:10|26:22/.test(await q('#main').textContent())],['25:34','通行状态待核',false,false]);
 await mark('AC025','前·独立查 25:36 收报');
 await pov('post');await pick('E07.receipt');await pov('u');
 await check('AC025','A 后收到封路确认',[...await seen(),await inView('.m-comment','已过 18 秒'),await inView('.fa-figure','近路封锁')],['25:36','封路确认送达','E07.receipt','F',true,true]);
 await mark('AC025','前·查 B 分兵与同刻派令');
 await pov('b');
 await check('AC025','只查 B 的侦察与两种用途',[...await seen(),await inView('.m-comment','不能两用'),/26:00|25:12|25:18|25:36/.test(await q('#main').textContent())],['24:56','护卫还是分兵','E07.free','F',true,false]);
 await press('下一事件');
 await check('AC025','派令另查，仍无 A 私人期限',[await read('#m-title'),await inView('#main','26:00')],['派三骑去渡口',false]);
 await mark('AC025','前·A 的首次可动');
 await pov('u'); await press('查看依据');
 await check('AC025','仅取先序、送达、释放、目标与路线；无原观察或时间年龄',[await inView('#pbody','1560 − 42 − 1512 ＝ 6 秒'),/25:10|25:34|25:36|25:40|26:22|年龄|警戒差/.test(await q('#pbody').textContent())],[true,false]);
 await p.keyboard.press('Escape');await pov('post');
 await check('AC025','另切全图才见后轨',await q('#m-event option[value="E08.arrive"]').count(),1);

 await fresh('M04');await mark('AC034','前·从整队到场反查');
 await pick('E08.arrive');await q('.m-spots [data-id=F]').click();
 await open('#m-reference');await open('#m-march');
 await check('AC034','手选渡口，实到仍在 G 内侧，与两项参照逐一核对',[...await seen(),await inView('.m-who','G 东门'),await inView('#m-reference','1582 − 1560 ＝ 22 秒'),await inView('#m-reference','1582 − 1570 ＝ 12 秒'),await inView('#m-march','没有中途坐标')],['26:22','四骑抵达东门内侧','E08.arrive','F',true,true,true,true]);

 for(const [k,v] of [['order','① 下令 · issued'],['accept','② 受理 · accepted'],['start','③ 实启 · started']]){
  const key='E08.'+k;
  await mark('AC034','前·查 '+key);
  await q('#m-march [data-id="'+key+'"]').click();
  await check('AC034','同刻四骑同根登记 '+key,[await read('.m-score time'),await q('#m-event').inputValue(),await inView('.m-data',v)],['25:40',key,true]);
 }
 await mark('AC034','前·独立移除破口记录');
 await pick('E08.arrive');await open('#m-remove');await press('移除破口记录');
 await check('AC034','撤破口，保留交接差，清除旧比较、旧事件和差值',[await inView('.m-data','晚 22 秒'),await inView('.m-data','缺破口记录'),await inView('#main','晚 12 秒'),await q('#m-event option[value="E09.breach"]').count()],[true,true,false,0]);
 await press('恢复破口记录');
 await check('AC034','恢复原件后才可比较',await inView('.m-data','晚 12 秒'),true);
 await pick('E09.attack');await press('移除控制轨');
 await check('AC034','撤控制轨只保留接触',[await inView('.m-comment','130 秒'),await inView('#main','重合时长待核'),await inView('.fa-figure','近路封锁')],[true,true,false]);
 await press('恢复控制轨');
 await check('AC034','恢复独立控制窗',await inView('#main','重合 20 秒'),true);

 const route=()=>new URL(p.url()).hash;
 const back=async page=>{await p.goBack();await p.waitForURL('**#'+page)};
 const field=id=>q('[data-a="mrField"][data-id="'+id+'"]');
 const rows=async()=>q('.m-compare div').evaluateAll(list=>list.map(row=>[...row.children].map(c=>c.innerText)));
 const tab=()=>q('[data-key="stat"][aria-pressed=true]').getAttribute('data-id');
 await fresh('M03');
 await mark('AC021','前·共同窗口与无可比记录');
 await press('木材账');
 await check('AC021','A 木收、付、预留，B 无覆盖不算差',await rows(),[
 ['同局对照','● A 法兰克','◆ B 不列颠'],['期初 / 期末','120 / 180 木','未给'],['入账','140 ＋ 160 木','未给'],['支出','100 ＋ 140 木','未给'],['库存净变','+60 木','不可判'],['预留后可用','20 木','不可判']]);
 await press('设施与人口');
 await check('AC021','忙、闲、阻、满人口各自计量',(await rows()).slice(1).map(x=>x[1]),['240 / 300 设施秒','80%','50 设施秒','30 秒','10 设施秒']);
 await press('试删 10 秒反馈');
 await check('AC021','撤反馈只改覆盖，受阻未知',[(await rows())[1][1],(await rows())[5][1],await inView('#main','不能说明提效')],['240 / 290 设施秒','待核',true]);
 await press('补齐反馈');
 await check('AC021','恢复覆盖及阻塞',(await rows()).slice(1).map(x=>x[1]),['240 / 300 设施秒','80%','50 设施秒','30 秒','10 设施秒']);
 for(const from of ['木材账','设施与人口']){
  for(const id of ['E03.wood','E03.a3','E03.a4']){
   for(const dest of ['M05','M06']){
    await fresh('M03');await press(from);
    const before=from==='木材账'?'wood':'job',beforeAtom=before==='wood'?'E03.reserve':'E03.a3',to=id==='E03.wood'?'wood':'job';
    const claim=to==='wood'?'F502.2':'F503.7';
    const label=from+' → '+id+' → '+dest;
    await mark('AC021','前·'+label,await tab());
    await press('查这项原证');
    await check('AC021',label+' 原来处',[route(),await field(beforeAtom).getAttribute('aria-pressed'),await inView('.mr-source-title',beforeAtom)],['#M04','true',true]);
    await field(id).click();
    await check('AC021',label+' 主动重选后字段',[await field(id).getAttribute('aria-pressed'),await inView('.mr-source-title',id)],['true',true]);

    await press(dest==='M05'?'查该项分析':'查该项报告');
    const zone=dest==='M05'?'.mr-example':'.mr-reading';
    const evidence=dest==='M05'?(to==='wood'?'可另用 20 木':'240/300 设施秒'):(to==='wood'?'只余 20 木':'利用率为 80%');
    await check('AC021',label+' 字段、层章、子句、实值',[route(),await inView(zone,dest==='M05'?'M3':'第 05 章'),await inView(zone,id),await inView(zone,claim),await inView(zone,evidence)],['#'+dest,true,true,true,true]);
    await press('回双方概览');
    await check('AC021',label+' 按主动选择返概览',[route(),await tab(),await inView('.m-compare',to==='wood'?'20 木':'240 / 300'),await q('[data-key=atom][aria-pressed=true]').getAttribute('data-id')],['#M03',to,true,id]);
    await back(dest);await back('M04');
    await check('AC021',label+' 退回已改的原证',[await field(id).getAttribute('aria-pressed'),await inView('.mr-source-title',id)],['true',true]);
    await back('M03');
    await check('AC021',label+' 浏览器退回原来处',[await tab(),await q(':focus').innerText()],[before,'查这项原证']);
   }
  }
 }

 const missingEnd=async(label,location)=>{
   const doc=await read();
   await check('AC023',label,[route(),doc.includes('胜负待核'),doc.includes('时长待核')||doc.includes('结束时间')&&doc.includes('待核'),/28:00|B 胜|玩家二获胜|认输 · 负/.test(doc)],['#'+location,true,true,false]);
 };
 for(const how of ['移除结束记录','移除整份结算']){
  await fresh('M03');await press('结算');
  await mark('AC023','前·'+how,await rows());
  await check('AC023','原有结算与末次读数的顺序',[await inView('#main','B 胜'),await inView('#main','28:00'),await inView('#main','末读 → A 认输 → 局内结束')],[true,true,true]);
  await press('查看分层依据');
  await check('AC023','原 M7 独立结果',[await inView('.mr-example','M7'),await read('.mr-conclusion')],[true,'B 胜 · 28:00']);
  await press('读第 01 章原句');
  await check('AC023','第 01 章原结算子句',[await inView('#mr-claim-title','F103.5'),await inView('.mr-reading','玩家二获胜')],[true,true]);
  await press(how);
  await missingEnd('原地撤证 '+how,'M06');
  await back('M05');
  await missingEnd('退至 M7 '+how,'M05');
  await back('M03');
  await missingEnd('退至旧结算页 '+how,'M03');
  await check('AC023','独立认输按覆盖状态分别保留或撤销',await inView('.m-compare','认输'),how==='移除结束记录');
  await press('双方进程');
  await check('AC023','独立时代仍可读',await inView('.m-compare','09:40'),true);
  await press('结算');
  await press('读复盘报告');
  await missingEnd('概览主动再查报告 '+how,'M06');
  await press('回双方概览');await missingEnd('主动返概览仍待核 '+how,'M03');
  await press('恢复结算并重配');
  await check('AC023','重新配对后恢复',[await inView('.m-compare','B 胜'),await inView('.m-compare','28:00')],[true,true]);
  await press('读复盘报告');
  await check('AC023','恢复后重查同版原句',[await inView('.mr-reading','玩家二获胜'),await inView('.mr-body','28:00')],[true,true]);
 }

 await fresh('M04');
 await mark('AC024','前·键入时刻，先试缺证，再选同刻次序');
 await open('#m-time');
 await q('#m-clock').fill('25:41'); await press('查这个时刻');
 await check('AC024','时间空洞保留输入与原点',[await q('#m-clock').inputValue(),await q('#m-event').inputValue(),await inView('#m-clock-error','没有可用的同刻记录')],['25:41','E06.d',true]);
 await q('#m-clock').fill('25:40');await press('查这个时刻');
 await check('AC024','同刻三项须选明，不自动碰邻点',await q('dialog[open] [data-a=mPick]').evaluateAll(es=>es.map(e=>e.dataset.id)),['E08.order','E08.accept','E08.start']);
 await q('dialog[open] [data-id="E08.accept"]').click();
 await check('AC024','实落受理而非同刻实启',await seen(),['25:40','回防令受理','E08.accept','W']);
 await press('查该项分析');
 await check('AC024','同一受理事件到 L1',[route(),await inView('.mr-example-id','L1'),await inView('.mr-example','E08.accept'),await read('.mr-conclusion')],['#M05',true,true,'25:40 · 受理']);
 await back('M04');await check('AC024','返回受理子项',await seen(),['25:40','回防令受理','E08.accept','W']);
 await fresh('M01');
 await mark('AC025','前·从未揭晓的本人入口独立查 L3，赛后再到原句');
 await press('先看本人时限');await press('进入时刻工作台');await press('查当时的选择');
 await check('AC025','限本人 25:12 的选择不含观察时刻和后轨',[route(),await inView('#main','6 秒'),await inView('#main','25:54'),/25:10|25:34|25:36|25:40|26:22/.test(await q('#main').textContent())],['#M05',true,true,false]);
 await press('申请赛后核对');await pick('E08.arrive');await press('查关联原句');
 await check('AC025','赛后明确申请，原句与到场事件准确对应',[route(),await inView('.mr-claim-title','F411.1'),await inView('.mr-reading','26:22'),await inView('.mr-reading','E08.arrive')],['#M06',true,true,true]);
 await back('M04');
 await check('AC025','返回时刻与席位未漂移',[...await seen(),await q('#m-pov').inputValue()],['26:22','四骑抵达东门内侧','E08.arrive','G','post']);

 await fresh('M03');
 await mark('AC023','前·已打开的原件遭整份撤回');
 await press('结算');await press('查这项原证');
 await check('AC023','独立原子 1680000 毫秒',[await inView('.mr-source-title','E11.end'),await inView('.mr-value','1680000')],[true,true]);
 await press('查该项分析');await press('移除整份结算');await back('M04');
 await check('AC023','旧原件不返回标题、旧字段、旧值或补造结算',[await read('#main h1'),await q('[data-a=mrField]').count(),/E11|28:00|1680000|B 胜/.test(await read())],['当前原件不可用',0,false]);
 await press('恢复结算并重配');
 await check('AC023','在原件明确取回，同版字段与数值复位',[await inView('.mr-source-title','E11.end'),await inView('.mr-value','1680000')],[true,true]);
 await fresh('M04');await mark('AC034','前·核同刻先后');
 await pick('E08.order');await open('#m-objects');
 await check('AC034','查命令时对象已知列表不提前含受理或实启',await q('#m-objects [data-a=mPick]').evaluateAll(es=>es.map(e=>e.dataset.id)),['E08.order']);
 await pick('E08.accept');
 await check('AC034','查受理本刻，受理后才有实启',await q('#m-objects [data-a=mPick]').evaluateAll(es=>es.map(e=>e.dataset.id)),['E08.order','E08.accept']);

 for(const [name,tabId,claim,value] of [['木材账','wood','F502.2','可另用 20 木'],['设施与人口','job','F503.7','240/300 设施秒 · 80%'],['停采','labor','F507.2','历时 30 秒 · 60 工人秒'],['满人口','pop','F504.2','满人口 30 秒 · 受阻 10 设施秒']]){
  await fresh('M03');await mark('AC021','前·直达 M3 '+name);
  await press(name);await press('查看分层依据');
  await check('AC021','直达 '+name+' 的原分析',[route(),await inView('.mr-example-id',claim),await read('.mr-conclusion')],['#M05',true,value]);
  await press('回双方概览');
  await check('AC021','直返概览的原统计项 '+name,[route(),await tab()],['#M03',tabId]);
 }
 await fresh('M03');await press('结算');await mark('AC023','前·从概览直接移除结束记录');
 await press('移除结束记录');await missingEnd('原概览撤记录','M03');
 await press('查看分层依据');await missingEnd('缺件后再进 M7','M05');
 await press('回双方概览');await missingEnd('缺件 M7 主动返概览','M03');
 await press('读复盘报告');await missingEnd('缺件概览再进原报告','M06');
 await press('恢复结算并重配');
 await check('AC023','报告明确恢复后胜方与结束可查',[await inView('.mr-reading','玩家二获胜'),await inView('.mr-body','28:00')],[true,true]);

 // 第八版 R4。按同一个 FG-01/A/1 核计划、首报、原观察与到场。镜头单独切换。
 const r4Text=async(sel,yes,forbidden)=>{
  const words=await q(sel).textContent();
  return [yes.filter(x=>!words.includes(x)),forbidden.filter(x=>words.includes(x))];
 };
 const r4Basic=['E06.a','东门内侧','E06.b','E06.c','E06.d/receipt','25:12','先于同刻决定','1560 − 42 − 1512 ＝ 6 秒'];
 const r4Late=['25:10','1510000','＝ 2000 毫秒','18 秒','三骑向渡口','25:40','26:22','晚 12 秒','晚 22 秒'];
 await fresh('M01');await press('先看本人时限');await press('进入时刻工作台');
 await mark('AC025','R4 本人首次可动，时限和观察分开核');
 await press('查看依据');
 await check('AC025','R4 首报有先序，时限依据不含近路、消息正文、观察或后轨',await r4Text('.m-proof',r4Basic,r4Late),[[],[]]);
 await p.keyboard.press('Escape');await press('查当时的选择');
 await check('AC025','R4 M05 本人时限只取四项，预测不当实到',await r4Text('#main',[...r4Basic,'25:54'],r4Late),[[],[]]);
 await press('申请赛后核对');await pick('E06.seen');await press('查看依据');
 await check('AC025','R4 E06.seen 另查观察原时刻，不沿用首报和时限',await r4Text('.m-proof',['25:10','1510000 毫秒','E06.d/observation','另题审计'],['1560 − 42','送达有效']),[[],[]]);
 await p.keyboard.press('Escape');await pick('E06.a');await press('查看依据');
 await check('AC034','R4 计划字段只见交接点，不由计划凭空补实到',await r4Text('.m-proof',['E06.a','C1.plan','1488000 毫秒','东门内侧G/inside','26:00','FG-01/A/1'],['proof-arrival','1582000','晚 22 秒']),[[],[]]);
 await p.keyboard.press('Escape');await pick('E08.arrive');
 await open('#m-objects');await keyButton('horse','11').click();

 for(const [spot,label] of [['S','南外路'],['F','渡口']]){
  await q('.m-spots button[data-id='+spot+']').click();await mark('AC034','R4 切镜头 '+spot+' 核同一到场原件');
  await press('查看依据');
  const receipt=['26:22','E08.arrive','C3.arrival','proof-arrival','E08/arrival','G/inside','东门内侧','1582000 毫秒','FG-01/A/1','a9～a12 首代','a11 首代','C1.plan','晚 22 秒','晚 12 秒','1582000 − 1540000 ＝ 42000 毫秒','84 单位 ÷ 每秒 2 单位 ＝ 42 秒','C2.move','E08.journey','无法判断是否经过渡口'];
  await check('AC034','R4 '+spot+' 只改变观察位置，实到和两项 42 秒各核原证',
   [await r4Text('.m-proof',receipt,['抵达渡口','实到渡口','到齐渡口']),await read('.m-proof dt:text-is("手选镜头") + dd'),await read('.m-proof dt:text-is("事件区域") + dd')],[[[],[]],label,'东门内侧 · G/inside']);
  await p.keyboard.press('Escape');
  await check('AC034','R4 '+spot+' 关窗后仍选成员与实际到场',await place(),['E08.arrive',spot,'11',1,'post']);
 }
 await open('#m-remove');await press('移除破口记录');await press('查看依据');
 await check('AC034','R4 查原件时破口记录已撤，只读交接差',await r4Text('.m-proof',['晚 22 秒','缺破口记录','E08/arrival'],['晚 12 秒','1570 ＝','26:10']),[[],[]]);
 await p.keyboard.press('Escape');await press('恢复破口记录');
 await check('AC034','R4 重取记录后两差均可查',[await place(),await inView('.m-inspect','晚 12 秒'),await inView('.m-inspect','晚 22 秒')],[['E08.arrive','F','11',1,'post'],true,true]);


 await mark('AC034','R4 到场原件与比较各自授权');
 await press('核查证据范围');
 const r4Check=async(label,yes,no)=>check('AC034','R4 '+label,await r4Text('#pr-evidence',yes,no),[[],[]]);
 const facts=['E08.arrive','26:22','东门内侧 G/inside','实隔 42 秒'];
 const planDelta='晚交接 22 秒',breakDelta='晚破口 12 秒';
 await r4Check('保留渡口观察点，实到在 G 内侧',[...facts,'渡口','仅为手选场景',planDelta,breakDelta],['实到渡口']);
 await press('撤交接比较');await r4Check('单撤交接比较保留破口差',[...facts,breakDelta,'C1.plan'],[planDelta]);
 await press('撤破口比较');await r4Check('再撤破口比较仍有到场原证',facts,[planDelta,breakDelta]);
 await press('恢复交接比较');await r4Check('独恢复交接只回一差',[...facts,planDelta],[breakDelta]);
 await press('恢复破口比较');await r4Check('两权恢复重算两差',[...facts,planDelta,breakDelta],[]);
 await press('原件误标渡口');
 const missingArrival=['26:22',planDelta,breakDelta,'实隔 42 秒','proof-arrival'];
 await check('AC034','R4 错址隔离且禁止以手选点替代',await inView('#main','到场原件已隔离'),true);
 await r4Check('错址保留独立实启与交接计划',['C1.plan','25:40'],missingArrival);
 await press('送交复核');await press('核准更正');
 await r4Check('核准尚未重签不复活两差',['C1.plan','25:40'],missingArrival);
 await press('重签并重算');await r4Check('重签后回到齐原证',[...facts,planDelta,breakDelta],[]);

};
