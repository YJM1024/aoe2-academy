'use strict';
// 负责人以真实拖动独立回查原历史义务 13H010。前后状态分别取可见正文。
module.exports=async ({p,fresh,mark,check,button,width})=>{
  const ac='AC036',head=p.locator('main h1'),range=p.locator('#b-range');
  const stamp=async()=>[await p.locator('#b-time').inputValue(),await head.innerText()];
  await fresh('B02');
  await mark(ac,'手动改拟启前，读压线时刻',await stamp());
  await check(ac,'含等仍有资格',await stamp(),['25:18','压线到达']);
  await range.scrollIntoViewIfNeeded();
  await range.evaluate(el=>el.scrollIntoView({block:'center',behavior:'instant'}));
  const box=await range.boundingBox();
  const y=box.y+box.height/2,start=box.x+box.width*6/28;
  // 从受控滑轨 25:18 移到右端，再由实际按钮应用。
  await p.mouse.move(start,y);
  await p.mouse.down();
  await p.mouse.move(box.x+box.width-1,y,{steps:16});
  await p.mouse.up();
  await check(ac,'拖至最晚档只预览',[...await stamp(),await range.inputValue()],['25:40','压线到达','1540']);
  await p.locator('[data-a="bExact"] button[type=submit]').click();
  await check(ac,'应用后晚于最晚拟启 22 秒',await stamp(),['25:40','拟启超 22 秒']);
  await button('恢复原始条件').click();
  await check(ac,'复位与原片无关',await stamp(),['25:18','压线到达']);
  // V01 逐一用同局赛后十九个时间锚点作来处。原文、可访问名称及可复查时点分开读。
  const anchors='E04.first E04.order E05.destroy E06.a E07.scout E07.free E07.commit E06.seen E06.d E06.b E07.block E07.receipt E08.order E08.accept E08.start E09.attack E06.a:due E09.breach E08.arrive'.split(' ');
  const main=p.locator('#main'),event=p.locator('#m-event');
  for(const [id,option] of [['AC045','撤回本席收报'],['AC046','撤回 G1 外路规则']]){
    for(const key of anchors){
      await fresh('M04');
      if(key===anchors[0])await check(id,'V01 本局原可选项',await event.locator('option').evaluateAll(es=>es.map(e=>e.value)),anchors);
      await event.selectOption(key);
      await mark(id,'V01 原选择 '+key,await event.inputValue());
      await p.locator('[data-a="access"]').filter({visible:true}).first().click();
      await button('核对凭据').click();
      await button(option).click();
      const body=await main.innerText(),semantic=await main.ariaSnapshot();
      const anchor=await p.locator('#pr-origin dd').first().allInnerTexts();
      await check(id,'V01 '+key+' 不露旧时限',[body.includes('25:18'),semantic.includes('25:18')],[false,false]);
      if(key==='E06.b')await check(id,'V01 仍可辨原始估时且不能宣称可重查计算定位',
        [body.includes('42 秒'),body.includes('原位置可重查'),anchor.some(t=>t.includes('25:18'))],[true,false,false]);
      if(key==='E08.arrive')await check(id,'V01 到场仍可独立复算',
        [anchor,body.match(/22 秒|12 秒/g)],[['26:22 · E08.arrive'],[(1582-1560)+' 秒',(1582-1570)+' 秒']]);
      if(key==='E06.a:due')await check(id,'V01 保留原定目标时点',anchor,['26:00 · E06.a:due']);
      if(key==='E06.d'&&id==='AC045')await check(id,'V01 撤收报后不带原收报定位',anchor,[]);
    }
  }
  // J01 临时查旁题仍属本次研究，按时间顺序和反序经过多页签。
  const go=async (...labels)=>{for(const label of labels)await button(label).click()};
  const rates=()=>main.locator('.st-rates strong').allInnerTexts();
  const other=['更名与增删','单位谱系','补丁生效范围'];
  for(const mode of ['03 改近路','03 路径未知']){
    const chosen=mode==='03 改近路',expect=chosen?['0/1','0/1','1/1']:['不可算','不可算','1/1'];
    await fresh('M01');
    await go('勾选 FG-03','预览研究样本','确认冻结并比较',mode,'按局');
    if(chosen)await go('只看反例');
    const snapshot=async()=>[await rates(),await main.locator('.st-records .st-row button').allInnerTexts(),
         (await main.locator('.st-research button[aria-pressed="true"]').allInnerTexts()).sort()];
    const base=await snapshot(),key='J01 '+mode+' · ';
    await check('AC050',key+'仅冻结03',base,[expect,['FG-03/A'],[mode,'按局',...(chosen?['只看反例']:[])].sort()]);
    await go('对照知识判断','比较两版规则','查看构建差异');
    await mark('AC050',key+'离开本页前查看另一组问题');
    await go(...(chosen?other:other.slice().reverse()),'外路条件','查 G1 路线','另试路线条件','核时限与反例');
    await check('AC050',key+'同批返回K02',await rates(),expect);
    await go('展开跨局研究');
    await check('AC050',key+'原样本与条件未变',await snapshot(),base);
    await p.goBack();await p.waitForURL(u=>u.hash==='#K02');
    await check('AC050',key+'退回同批',await rates(),expect);
    await p.goForward();await p.waitForURL(u=>u.hash==='#M07');
    await check('AC050',key+'前进仍为原样本',await snapshot(),base);
    await fresh('M07');
    await check('AC048',key+'独立打开另取全体',await rates(),['4/6','3/5','3/6']);
  }
  // P01 比赛库原始材料和研究用的改路各自求值；从同一界面取真实字段。
  const nav=name=>p.locator('.m-nav').getByRole('button',{name,exact:true}).click();
  const pick=async id=>{
    if(id===5)await go('下一页');
    await p.locator('.st-match').filter({hasText:'FG-0'+id}).getByRole('button',{name:'核对原窗',exact:true}).click();
    await p.waitForURL(u=>u.hash==='#M04');
  };
  const rawCases=[[3,['FG-03/A','命令根 m4','1518000 毫秒 · 外路','1560000 毫秒']],
         [2,['FG-02/B','命令根 m3','1758000 毫秒 · 外路','1803000 毫秒']],
         [5,['FG-05/A','命令根 m6','1540000 毫秒 · 近路','1558000 毫秒']]];
  for(const step of ['独立基线','已改路','未确认']){
    for(const [id,terms] of rawCases){
      await fresh('M01');
      if(step!=='独立基线'){
        await go('勾选 FG-03','预览研究样本');
        if(step==='已改路')await go('确认冻结并比较','03 改近路','按局','只看反例');
        await nav('比赛库');
      }
      await mark('AC049','P01 '+step+' 比赛库另查 0'+id);
      await pick(id);
      const exact=async()=>{const text=await main.innerText();return terms.filter(t=>text.includes(t))};
      await check('AC049','P01 '+step+' 原窗 0'+id,await exact(),terms);
      await p.goBack();await p.waitForURL(u=>u.hash==='#M01');
      await p.goForward();await p.waitForURL(u=>u.hash==='#M04');
      await check('AC049','P01 '+step+' 前进回原窗 0'+id,await exact(),terms);
      if(step==='已改路'){
        await p.goBack();await p.waitForURL(u=>u.hash==='#M01');
        await p.goBack();await p.waitForURL(u=>u.hash==='#M07');
        await check('AC050','P01 回原研究，另查不改成员 0'+id,[await rates(),await main.locator('.st-records .st-row button').allInnerTexts()],[['0/1','0/1','1/1'],['FG-03/A']]);
        await go('FG-03/A');
        await check('AC050','P01 本批假设未改写 0'+id,(await main.innerText()).includes('1518000 毫秒 · 近路'),true);
      }
    }
  }
  // 两个原退件与跨模块入口。必须读到原行和下一次关闭，不能只验路由。
  for(const [base,entry,target] of [['W01','knowledge','K01'],['W04','report','M06'],['B01','report','M06']]){
    const open=p.locator('#app [data-a="access"]'),label='R5 '+base+' → '+entry;
    await fresh(base);
    if(base==='W01'){
      await p.locator('#w-ver').selectOption('G2');
      await p.locator('#w-q').fill('斥候');
      await button('查询').click();
      await check('AC101',label+' 指定底页与构建',(await p.locator('#w-computed').innerText()).includes('UnitType/u2@1'),true);
    }
    await open.click();await p.locator('#pbody [data-a="desk"]').click();
    const loc=p.locator('#panel [data-a="svContinue"][data-id="'+entry+'"]');
    const line=await loc.innerText();
    await mark('AC101',label+' 从我的学院原行出发',line);
    await p.locator('#svNote').fill('键盘操作离开时清除');
    await loc.focus();await p.keyboard.press('Enter');
    await p.waitForURL(u=>u.hash==='#'+target);
    await check('AC101',label+' 目标原文',(await p.locator('#main').innerText()).includes(entry==='knowledge'?'25:18':'F303'),true);
    await p.goBack();await p.waitForURL(u=>u.hash==='#'+base);
    await p.locator('#panel[open] [data-a="svContinue"][data-id="'+entry+'"]:focus').waitFor();
    await check('AC101',label+' 重返本人原行并聚焦',[
        await p.locator('#panel[open] #ptitle').innerText(),await loc.innerText(),
        await p.locator('#panel :focus').getAttribute('data-id'),await p.locator('#svNote').inputValue()
    ],['我的学院',line,entry,'']);
    const details=loc.locator('xpath=ancestor::*[contains(concat(" ",normalize-space(@class)," ")," sv-row ")][1]').locator('details');
    await check('AC101',label+' 键盘返回同槽展开且详情可读',
      [await details.getAttribute('id'),await details.evaluate(d=>d.open),await details.locator('p').isVisible(),
       (await details.locator('p').innerText()).includes(entry==='knowledge'?'K3 · 外路启动窗口':'第 03 章 F303')],
      ['svAt-'+entry,true,true,true]);
    await p.keyboard.press('Escape');await p.locator('#panel').waitFor({state:'hidden'});
    await check('AC101',label+' 再关闭才回底页及工具按钮',
       [new URL(p.url()).hash, await open.evaluate(e=>e===document.activeElement)],['#'+base,true]);
    if(base==='W01')await check('AC101',label+' 原构建和检索均保留',
       [await p.locator('#w-ver').inputValue(),await p.locator('#w-q').inputValue()],['G2','斥候']);
  }
  // 本轮 R5。每一趟都从新底页开始，实际读本人详情、按钮、焦点环及底页，单趟裁决。
  const specs=[
    ['knowledge','K01','继续读外路启动窗口','K3 · 外路启动窗口',['外路启动窗口','25:18']],
    ['report','M06','续读报告','第 03 章 F303',['F303','续投令']],
    ['exercise','K04','继续复习','本人的 X06-AB · 题三',['题三 · 已见，只复习','149 秒']],
    ['plan','B01','重开赛前计划','赛前计划 P@1',['计划 P@1','SER-3@1','SET@1']],
    ['branch','B01','重开渡口分支','独立预置版 1 · FG-01',['预置版 1','25:22','西坡 2 倍']]
  ];
  const el=x=>p.locator(x),seen=()=>el('#panel details[id^=svAt-][open]').evaluateAll(xs=>xs.map(e=>e.id.slice(5)).sort());
  const waitPaint=()=>p.evaluate(async()=>{await document.fonts.ready;await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r())))});
  for(const [id,dest,action,body,terms] of specs)for(const mode of ['直达','只开本人','只开他行']){
    const tag='S02 单次 '+id+' '+mode+' ';
    await fresh('W01');await el('#w-ver').selectOption('G2');await el('#w-q').fill('斥候');await button('查询').click();
    const access=el('#app [data-a=access]'),row=el('#panel [data-a=svContinue][data-id="'+id+'"]');
    const source=async()=>[await el('#w-ver').inputValue(),await el('#w-q').inputValue(),(await el('#w-computed').innerText()).includes('UnitType/u2@1')];
    await check('AC101',tag+'原资料',await source(),['G2','斥候',true]);
    await access.click();await el('#pbody [data-a=desk]').click();await el('#svNote').fill('本次检查的临时私注');
    const opened=mode==='直达'?[]:mode==='只开本人'?[id]:[id==='report'?'knowledge':'report'];
    for(const k of opened)await el('#svAt-'+k+' summary').click();
    await check('AC101',tag+'前态',[await row.innerText(),await seen(),(await el('#svNote').inputValue()).length>0],[action,opened,true]);
    await row.click();await p.waitForURL(u=>u.hash==='#'+dest);
    const target=await el('#main').innerText();
    await check('AC101',tag+'目标',[new URL(p.url()).hash,terms.filter(v=>target.includes(v))],['#'+dest,terms]);
    if(id==='exercise'){
      const f=el('form[data-a=kSubmit]');
      for(const v of ['A140','B146','A','B'])await f.locator('input[value="'+v+'"]').check();
      await f.locator('[name=choice]').selectOption({index:1});
      for(const [k,v] of Object.entries({reason:'原行退回演练',check:'核反馈和送达',defer:'后移第二线',exit:'未核则停',confidence:'81'}))await f.locator('[name='+k+']').fill(v);
      await f.locator('[type=submit]').click();await el('[data-a=kConfirm]').click();await el('[data-a=kReveal]').click();
      await check('AC101',tag+'揭晓',(await el('#main').innerText()).includes('本人原答'),true);
    }
    await p.goBack();await p.waitForURL(u=>u.hash==='#W01');await el('#panel[open]').waitFor();await waitPaint();
    const actual=await row.evaluate((e,text)=>{
      const r=e.closest('.sv-row'),d=r.querySelector('details'),v=d.querySelector('p'),m=e.closest('dialog'),hdr=m.querySelector('.panel-head');
      const box=e.getBoundingClientRect(),rb=r.getBoundingClientRect(),mb=m.getBoundingClientRect(),hb=hdr.getBoundingClientRect();
      const css=getComputedStyle(e),outline=parseFloat(css.outlineWidth),pad=outline+parseFloat(css.outlineOffset);
      const top=Math.max(0,hb.bottom,mb.top+m.clientTop),bottom=Math.min(innerHeight,mb.top+m.clientTop+m.clientHeight);
      const left=Math.max(0,mb.left+m.clientLeft),right=Math.min(innerWidth,mb.left+m.clientLeft+m.clientWidth);
      const complete=(b,f)=>b.left-f>=left&&b.right+f<=right&&b.top-f>=top&&b.bottom+f<=bottom;
      const hit=document.elementFromPoint((box.left+box.right)/2,(box.top+box.bottom)/2)?.closest('button');
      return {desk:m.querySelector('#ptitle').innerText,action:e.innerText,row:e.dataset.id,slot:d.id,expanded:d.open,
        detail:v.checkVisibility({visibilityProperty:true,opacityProperty:true})&&v.innerText.includes(text),
        active:document.activeElement===e,inside:complete(box,0),hit:hit===e,
        ring:outline>0&&css.outlineStyle!=='none'&&css.outlineColor!=='transparent'&&css.outlineColor!=='rgba(0, 0, 0, 0)'&&complete(box,pad),
        frame:rb.height<=bottom-top?complete(rb,0):complete(r.querySelector('strong').getBoundingClientRect(),0),
        note:m.querySelector('#svNote').value}
    },body);
    await check('AC101',tag+'本行展开及焦点',[actual,await seen(),await source()],
      [{desk:'我的学院',action,row:id,slot:'svAt-'+id,expanded:true,detail:true,active:true,inside:true,hit:true,ring:true,frame:true,note:''},
        [...new Set(opened.concat(id))].sort(),['G2','斥候',true]]);
    await p.keyboard.press('Escape');await el('#panel').waitFor({state:'hidden'});
    await check('AC101',tag+'关闭仍在底页',[new URL(p.url()).hash,await access.evaluate(e=>e===document.activeElement),await source()],['#W01',true,['G2','斥候',true]]);
  }
  await rotatedReturn({p,fresh,width,check,mark});
};
// 009 T104 新反例。只沿公开控件，不读应用内部变量。
async function rotatedReturn({p,fresh,width,check,mark}){
  const settle=()=>p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r()))));
  const dims=async(w,h)=>{await p.setViewportSize({width:w,height:h});await settle()};
  const l=s=>p.locator(s),access=l('#app [data-a="access"]');
  const measured=[];
  const inspect=async(id,tag)=>{
    await settle();
    const b=l('#panel [data-a=svContinue][data-id='+id+']');
    const result=await b.evaluate(e=>{
      const line=e.closest('.sv-row'),title=line.querySelector('strong'),d=line.querySelector('details'),panel=e.closest('dialog');
      const box=panel.getBoundingClientRect(),header=panel.querySelector('.panel-head').getBoundingClientRect();
      const top=Math.max(0,header.bottom,box.top+panel.clientTop),end=Math.min(innerHeight,box.top+panel.clientTop+panel.clientHeight),rect=e.getBoundingClientRect();
      const range=document.createRange();range.selectNodeContents(title);
      const ink=[...range.getClientRects()].filter(r=>r.height&&r.width);
      const within=(r,pad)=>r.top-pad>=top&&r.bottom+pad<=end&&r.left-pad>=Math.max(0,box.left+panel.clientLeft)&&r.right+pad<=Math.min(innerWidth,box.left+panel.clientLeft+panel.clientWidth);
      const clear=(r,el)=>[r.top+1,(r.top+r.bottom)/2,r.bottom-1].every(y=>el.contains(document.elementFromPoint((r.left+r.right)/2,y)));
      const row=line.getBoundingClientRect();
      const res=[line.dataset.slot,d.open,d.querySelector('p').getClientRects().length>0,e===document.activeElement,within(rect,4),clear(rect,e),
        ink.length>0&&ink.every(r=>within(r,0)&&clear(r,title)),row.height>end-top||within(row,0),getComputedStyle(title).fontSize,document.getElementById('svNote').value];
      return {res,view:[innerWidth,innerHeight],debug:[top,end,...ink.map(r=>[r.top,r.bottom]),rect.top-4,rect.bottom+4,row.height]};
    });
    measured.push([id,result.view,result.debug]);
    await check('AC101','R7 横竖屏大字 '+tag,[id,result.view,result.res],[id,tag.endsWith("844")?[844,390]:id==="knowledge"&&tag.includes("初次")&&width===1440?[1440,900]:[390,844],[id,true,true,true,true,true,true,true,'17.5px','']])
  };
  const launch=async(id,page)=>{
    await l('#panel [data-a=svContinue][data-id='+id+']').click();
    await p.waitForURL(u=>u.hash==='#'+page);await p.goBack();
    await p.waitForURL(u=>u.hash==='#W01');await l('#panel[open]').waitFor();await settle()
  };
  await fresh('W01');
  await access.click();await l('#panel [data-a=pref][data-id=large]').click();await p.keyboard.press('Escape');
  await l('#panel').waitFor({state:'hidden'});
  await l('#w-ver').selectOption('G2');await l('#w-q').fill('斥候');await p.getByRole('button',{name:'查询',exact:true}).click();
  await access.click();await l('#pbody [data-a=desk]').click();
  for(const [id,page] of [['knowledge','K01'],['report','M06'],['plan','B01'],['branch','B01']]){
    await launch(id,page);
    await inspect(id,id+' 初次返回');
    for(const [w,h] of [[844,390],[390,844]]){
      await dims(w,h);await inspect(id,id+' '+w)
    }
  }
  await p.keyboard.press('Escape');await l('#panel').waitFor({state:'hidden'});
  await check('AC101','R7 横竖屏大字 保留底页',[new URL(p.url()).hash,await l('#w-ver').inputValue(),await l('#w-q').inputValue(),await access.evaluate(e=>e===document.activeElement)],['#W01','G2','斥候',true]);
  await mark('AC101','R7 本人四行十二次排版边界原数',measured);
  await dims(width,width===390?844:900);
};
