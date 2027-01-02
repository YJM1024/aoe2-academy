'use strict';
// 比对原题 13A2 §2 配色与线宽。判据独立于原型，置换只在离线观察副本中执行。
const id='AC104';
const ink={S:['#135849','#116657'], F:['#74542d','#93723c']};
const navy='#0b1522', sand='#f5f0d7', paper='#fefffd';
function luminance(hex){
  const l=hex.slice(1).match(/../g).map(x=>parseInt(x,16)/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4);
  return l[0]*.2126+l[1]*.7152+l[2]*.0722;
}
function ratio(first,second){
  const a=luminance(first),b=luminance(second);
  return +((Math.max(a,b)+.05)/(Math.min(a,b)+.05)).toFixed(3);
}
function accepts(item,pad){
  const [text,line]=ink[item.id];
  return item.title===text&&item.sample===line&&item.pane===pad&&item.marker===line&&
    ratio(item.title,pad)>=4.5&&ratio(item.sample,pad)>=3;
}
function observedKey(el){
  const st=q=>getComputedStyle(el.querySelector(q)), n=st('.rk-name'), l=st('.rk-line');
  const south=el.classList.contains('rk-S');
  const hex=rgb=>rgb.startsWith('rgb(')?'#'+rgb.match(/\d+/g).map(x=>Number(x).toString(16).padStart(2,'0')).join(''):rgb;
  const text=el.querySelector('.rk-name').innerText;
  return {
    id:south?'S':'F',name:text.replace(/\s/g,''),status:el.querySelector('.rk-status')?.innerText,
    title:hex(n.color),sample:hex(l.stroke),pane:hex(getComputedStyle(el).backgroundColor),
    marker:hex(south?st('.rk-box').borderColor:st('.rk-triangle').fill),
    size:parseFloat(n.fontSize),height:Math.round(parseFloat(n.lineHeight)*10)/10,weight:n.fontWeight,
    sampleWidth:parseFloat(l.strokeWidth),sampleCount:el.querySelector('.rk-line path').getAttribute('d').split('M').length-1,
    stamp:!!el.querySelector(south?'.rk-box':'.rk-triangle path'),
    cross:el.querySelector('.rk-cross')?hex(st('.rk-cross').stroke):null,
    state:el.querySelector('.rk-status')?hex(st('.rk-status').color):null,
    stateSize:el.querySelector('.rk-status')?parseFloat(st('.rk-status').fontSize):null
  };
}
module.exports=async({p,fresh,width,check,mark,assert,button})=>{
  const shot=async(label,loc=p)=>loc.screenshot({path:'/private/tmp/aoe13-visual-'+width+'-'+label+'.png'});
  const target=key=>p.locator('.m-spots button[data-id="'+key+'"]');
  const pin=key=>p.locator('.fa-hit.fa-'+key);
  const figure=p.locator('.fa-figure');
  const graph=key=>figure.locator('.route-key.rk-'+key);
  const inspect=async(el,pad,label,large=false)=>{
    const item=await el.evaluate(observedKey);
    await mark(id,label+' · 实读',item);
    await check(id,label+' · 文字、线路、签色和衬底',accepts(item,pad),true);
    const {name,size,height,weight,sampleWidth,stamp}=item;
    await check(id,label+' · 名称、字号行高字重、色样笔画及形状',[name,size,height,weight,sampleWidth,stamp],
      [item.id==='F'?'近路':'S南外路',large?22.5:18,large?32.5:26,'600',item.id==='F'?4:2,true]);
    if(item.status){
      await check(id,label+' · 状态字号与对比度合格', [item.stateSize>=(large?20:16),ratio(item.state,pad)>=4.5],[true,true]);
    }
    await mark(id,label+' · 标题与色样实测对比度',[ratio(item.title,pad),ratio(item.sample,pad)]);
    return item;
  };
  const line=async(k,cut=false)=>{
    const road=figure.locator('.ferry-art .fa-line.rk-'+k+':visible').first();
    const data=await road.evaluate(el=>Array.from(el.children,node=>{
      const style=getComputedStyle(node);
      return [style.stroke,parseFloat(style.strokeWidth),style.vectorEffect,(node.getAttribute('d').match(/M/g)||[]).length];
    }));
    const rgb=hex=>'rgb('+hex.slice(1).match(/../g).map(h=>parseInt(h,16)).join(', ')+')';
    const tracks=k==='S'?[[navy,12],[sand,10],[ink.S[1],6],[sand,2]]:[[navy,10],[sand,8],[ink.F[1],4]];
    await check(id,k+' · 路段轮廓、浅衬、线型、断点和不缩放笔画',data,tracks.map(([col,w])=>[rgb(col),w,'non-scaling-stroke',cut?2:1]));
  };
  const visible=async()=>{
    const parts=await figure.locator('.fa-hit,.fa-label,.fa-caption').evaluateAll(nodes=>nodes.map(el=>{
      const {left,top,right,bottom,width,height}=el.getBoundingClientRect();
      const front=document.elementFromPoint(left+width/2,top+height/2);
      return {name:el.className,left,top,right,bottom,width,height,topmost:front===el||el.contains(front)};
    }));
    const failures=[];
    for(const [i,item] of parts.entries()){
      if(item.name!=='fa-caption'&&(item.width<44||item.height<44))failures.push('触控尺寸'+item.name);
      if(!item.topmost)failures.push('遮挡'+item.name);
      for(const other of parts.slice(i+1)){
        if(item.left<other.right&&item.right>other.left&&item.top<other.bottom&&item.bottom>other.top)failures.push('覆盖'+item.name+' / '+other.name);
      }
    }
    await check(id,'四点与两路线热区可见、无交叠、触控区均至少 44 像素',[parts.length,failures],[7,[]]);
  };
  const selected=async k=>{
    await check(id,'地图与文字同选 '+k,
      [await pin(k).evaluate(n=>n.classList.contains('fa-selected')),await target(k).getAttribute('aria-pressed'),
        await p.locator('.m-spots [aria-pressed=true]').count()],[true,'true',1]);
  };
  await fresh('M04');
  await mark(id,'打开 FG-01 渡口时刻，核实原始路线、席位与同刻钟');
  await shot('home');
  await shot('map',figure);
  await visible();
  const f=await inspect(graph('F'),sand,'近路');
  const s=await inspect(graph('S'),sand,'外路');
  await check(id,'原图两条线路，近路未核不报秒数',[f.sampleCount,f.status,s.sampleCount,s.status],[1,'全程通行待核',2,'通畅时 42 秒']);
  await line('F');await line('S');
  for(const [obs,other] of [[f,s],[s,f]]){
    const mods=[{title:'#ffffff',pane:navy},{title:other.title,sample:other.sample},{sample:other.sample},{title:other.title},
      {sample:'#a44d37'},{sample:'none'},{pane:navy},{marker:'none'}];
    await check(id,obs.id+' · 翻转白字、换整组、换单色、红线冒充、图例失色、夜蓝直压、签失色，最后原样复核',
      [...mods.map(m=>accepts({...obs,...m},sand)),accepts(obs,sand)],[false,false,false,false,false,false,false,false,true]);
    await mark(id,'原色直压夜蓝对比度',ratio(obs.title,navy));
  }
  await mark(id,'点图上 S，随后按文字按钮切 W 和 G');
  await pin('S').click();await selected('S');
  await target('W').press('Enter');await selected('W');
  await target('G').press('Space');await selected('G');
  await graph('F').click();await selected('F');
  await check(id,'选择不改变近路标志',await graph('F').evaluate(observedKey),f);
  await mark(id,'按事件刻度选赛后 25:34，检查封口');
  const event=p.locator('#m-event');
  const options=await event.locator('option').allTextContents();
  const choose=async(time)=>{const index=options.findIndex(t=>t.includes(time));assert(index>=0,time+' 事件');await event.selectOption({index})};
  await choose('25:34');
  const stop=await inspect(graph('F'),sand,'近路封锁');
  await line('F',true);
  await check(id,'封锁保留赭色身份，断口、叉及警示字共现',
    [stop.status,stop.state,stop.cross,stop.sampleCount,await pin('F').locator('.fa-sign>span svg').isVisible()],
    ['近路封锁','#933d2e','#a44d37',2,true]);
  const mapBox=await figure.boundingBox();
  await p.mouse.move(8,Math.floor(p.viewportSize().height/2));
  await p.mouse.wheel(0,Math.round(mapBox.y+mapBox.height/2-p.viewportSize().height*.43));
  await shot('closed',figure);
  await mark(id,'强制颜色下看断路并反选双线南外路');
  await p.emulateMedia({forcedColors:'active',reducedMotion:'reduce'});
  await shot('mono',figure);
  await check(id,'去色保留近路三角、叉口、明文、南外路方签及两条笔画',
    [await graph('F').locator('.rk-triangle').isVisible(),await graph('F').locator('.rk-cross').isVisible(),
      (await graph('F').evaluate(observedKey)).status,await graph('S').locator('.rk-box').innerText(),(await graph('S').evaluate(observedKey)).sampleCount],
    [true,true,'近路封锁','S',2]);
  await graph('S').click();await selected('S');
  await p.emulateMedia({forcedColors:'none',reducedMotion:'no-preference'});
  await choose('25:12');
  await check(id,'回原时刻清除阻断和断口',await graph('F').evaluate(observedKey),f);
  await line('F');
  const pref=async(...ids)=>{
    await p.locator('.tools [data-a=access]').click();
    for(const key of ids)await p.locator('#panel [data-a=pref][data-id="'+key+'"]').click();
    await p.keyboard.press('Escape');
  };
  await mark(id,'选择南外路，开大字并叠加紧凑偏好');
  await graph('S').click();await selected('S');
  await pref('large','compact');
  await selected('S');
  await shot('large',figure);
  await visible();
  for(const k of ['F','S']) await inspect(graph(k),sand,'大字 '+k,true);
  await mark(id,'文字优先应保留同一选择和事件里的图例');
  await pref('list');
  await check(id,'地图隐去，S 仍选中，文字表可读',[await figure.isVisible(),await target('S').getAttribute('aria-pressed'),
    await p.locator('.m-route-pair').isVisible()],[false,'true',true]);
  for(const k of ['F','S']) await inspect(p.locator('.m-route-pair .rk-'+k),sand,'深区文字版 '+k,true);
  await shot('typed',p.locator('.m-route-pair'));
  await pref('list','large','compact');
  await selected('S');await line('F');await line('S');
  await fresh('B02');
  await mark(id,'查战情室两条假设的浅色图签');
  await shot('paper',p.locator('.b-keys'));
  for(const k of ['F','S'])await inspect(p.locator('.b-keys .rk-'+k),paper,'浅区文字版 '+k);
  await mark(id,'切到西坡两倍镜头，再回全图，原图标示与路线粗细一致');
  const camera=p.locator('.b-camera .ferry-art');
  await button('西坡 2 倍').click();
  await check(id,'示意关系图西坡镜头、标签与当前点',[await camera.getAttribute('viewBox'),await figure.locator('.fa-caption').innerText(),
    await figure.locator('.fa-W.fa-selected').isVisible()],['0 82 460 200','路线示意 · 非实测位置 · 西坡 ×2',true]);
  await line('F');await line('S');
  await shot('west',figure);
  await button('全图').click();
  await check(id,'恢复原图及四个位置',[await camera.getAttribute('viewBox'),await figure.locator('.fa-hit').count()],['0 0 920 400',4]);
  await fresh('K02');
  await mark(id,'知识图谱时限试算，两条路按同一图例');
  for(const k of ['F','S'])await inspect(p.locator('.k-paper .route-key.rk-'+k),paper,'K02 '+k);
  await fresh('W03');
  await mark(id,'游戏 Wiki 先核外路，再改为近路，逐项更换通行条件');
  await button('路线与交接').click();
  const right=k=>p.locator('#w-route-right .route-key.rk-'+k);
  await inspect(right('S'),paper,'W03 外路');
  await p.locator('#w-road').selectOption('near');
  for(const [pass,expected] of [['clear','通畅时 18 秒'],['closed','近路封锁'],['unknown','全程通行待核']]){
    await p.locator('#w-pass').selectOption(pass);
    await button('应用路线').click();
    const key=await inspect(right('F'),paper,'W03 '+expected);
    await check(id,'近路通行状态只改变行程及阻断标志',[key.status,key.cross,key.sampleCount],
      [expected,pass==='closed'?'#a44d37':null,pass==='closed'?2:1]);
  }
  // C10。实测首次选择后的可见位置，截屏前不调用滚动、聚焦或截图定位。
  const rootSize=p.viewportSize();
  const stability=()=>p.evaluate(()=>new Promise(ready=>requestAnimationFrame(()=>requestAnimationFrame(()=>ready(null)))));
  const place=el=>{
    const b=el.getBoundingClientRect();
    const h=document.elementFromPoint((b.left+b.right)/2,(b.top+b.bottom)/2);
    const nav=document.querySelector('nav.bottom');
    const cutoff=nav&&getComputedStyle(nav).position==='fixed'?nav.getBoundingClientRect().top:innerHeight;
    return {label:el.innerText,top:Math.floor(b.top),bottom:Math.ceil(b.bottom),cutoff,scrollY,
      intact:b.left>=0&&b.right<=innerWidth&&b.top>=0&&b.bottom<=cutoff&&!!h&&(h===el||el.contains(h))};
  };
  await fresh('M04');
  await mark('AC103','C10 手选渡口 F，再选东门实到事件');
  await pin('F').click();
  await choose('26:22');await stability();
  const readouts=await Promise.all([p.locator('#m-title'),p.locator('.m-inspect>.m-data dd').nth(1),
    p.locator('.m-inspect>.m-data dd').nth(2),button('核对条件')].map(n=>n.evaluate(place)));
  await mark('AC103','C10 实到标题、相对交接与破口差、核对入口实际边界',readouts);
  await shot('arrival');
  await check('AC103','结果属于东门，镜头仍在渡口，两个差值逐一对应',
    [await target('F').getAttribute('aria-pressed'),await p.locator('.m-score time').innerText(),
      ...readouts.map(r=>r.label.replace(/\s+/g,''))],['true','26:22','四骑抵达东门内侧','26:00·晚22秒','26:10·晚12秒','核对条件']);
  await check('AC103','实到结论与入口均可见，按文档绝对位置也全部落在首屏',
    readouts.map(r=>r.intact&&r.top+r.scrollY>=0&&r.bottom+r.scrollY<=r.cutoff),[true,true,true,true]);
  if(width===320){
    await mark('AC103','极窄档点选画布会使浏览器自动滚动，另回页首复验');
    await p.locator('#toast').waitFor({state:'hidden',timeout:30000});
    const travel=await p.evaluate(()=>window.scrollY);
    await p.mouse.move(8,100);await p.mouse.wheel(0,-travel);
    await p.waitForFunction(()=>window.scrollY===0);await stability();
    await shot('arrival-start');
    const topRead=await Promise.all([p.locator('#m-title'),p.locator('.m-inspect>.m-data dd').nth(1),
      p.locator('.m-inspect>.m-data dd').nth(2),button('核对条件')].map(n=>n.evaluate(place)));
    await mark('AC103','极窄档实读页首',topRead);
    await check('AC103','页首静止时四项无遮挡',topRead.map(r=>[r.intact,r.scrollY]),Array.from({length:4},()=>[true,0]));
  }
  if(width===1440||width===390){
    await check('AC103','同屏完整可见且无需滚动',readouts.map(r=>[r.intact,r.scrollY]),Array.from({length:4},()=>[true,0]));
  }
  const entryBox=await button('核对条件').boundingBox();
  await mark('AC103','按首屏按钮下缘内 5 像素点按，不能由定位器先代滚到中心',entryBox);
  await p.mouse.click(entryBox.x+entryBox.width/2,entryBox.y+entryBox.height-5);
  await stability();
  const timing=await p.locator('#main').innerText();
  await check('AC103','实际落在原时限问题，保留首动、最迟与余量',
    [new URL(p.url()).hash,timing.includes('25:12'),timing.includes('25:18'),await p.locator('#k-margin').innerText()],
    ['#K02',true,true,'+6 秒']);
  if(width===390||width===1440){
    await fresh('M04');
    const resize=async(w,h=w<760?844:900)=>{
      await p.setViewportSize({width:w,height:h});await stability();
    };
    const navState=()=>p.evaluate(()=>{
      const a=document.activeElement,list=document.querySelectorAll('nav[aria-label="一级导航"]');
      const n=a.closest('nav'),b=a.getBoundingClientRect();
      return [list.length,n?.id||'',n?a.innerText.trim():a.tagName,!!n&&getComputedStyle(n).position==='fixed',
        !!n&&n.contains(document.elementFromPoint(b.left+b.width/2,b.top+b.height/2))];
    });
    const keys=async k=>{await p.keyboard.press(k);await stability()};
    await mark('AC105','C10 四项阅读偏好下，跳到正文后直接进入主导航并保持焦点');
    await pref('large','compact','motion','list');
    await p.locator('#panel').waitFor({state:'hidden'});
    for(let i=0;i<10&&!await p.locator('.skip[data-a=skip]:focus').count();i++)await keys('Shift+Tab');
    await check('AC105','从资料逆序退回页首跳转',await p.locator('.skip[data-a=skip]:focus').count(),1);
    await keys('Tab');
    await check('AC105','跳转后先到标志',await p.locator('.mast .brand:focus').count(),1);
    for(const name of ['比赛中心','游戏 Wiki','知识图谱','战情室']){
      await keys('Tab');
      await check('AC105','唯一可见一级导航 · '+name,await navState(),[1,'primary-nav',name,width<760,true]);
      await resize(width===390?1440:390);
      await check('AC105','换宽同入口焦点 · '+name,await navState(),[1,'primary-nav',name,width>=760,true]);
      await resize(width);
      await check('AC105','恢复原屏同入口焦点 · '+name,await navState(),[1,'primary-nav',name,width<760,true]);
    }
    await shot('nav');
    await fresh('M04');
    await mark('AC105','C10 查找 FG-01，跨 959 与 960 观测再次收窄与放宽');
    await p.locator('.tools .find').click();
    const query=p.locator('#term');
    await query.fill('FG-01');await query.press('Enter');
    await p.locator('#svResults').getByText('双汊渡口',{exact:true}).waitFor();
    const panelCheck=async w=>{
      const dock=w>=960;
      const q=await p.locator('#panel').evaluate(el=>{
        const b=el.getBoundingClientRect(),app=document.querySelector('#app').getBoundingClientRect();
        const input=document.querySelector('#term'),field=input.getBoundingClientRect();
        return {modal:el.matches(':modal'),left:Math.round(b.left),right:Math.round(b.right),width:Math.round(b.width),
          content:Math.round(app.right),inputHeight:field.height,focus:document.activeElement===input,term:input.value,
          text:document.querySelector('#svResults').innerText.includes('双汊渡口'),
          live:input===document.elementFromPoint(field.left+field.width/2,field.top+field.height/2),
          overflow:[document.documentElement,el].filter(n=>n.scrollWidth>n.clientWidth+1).length};
      });
      await mark('AC105','实读面板与背景边界',q);
      await check('AC105',w+' 同项焦点、检索结果和背景分合',
        [q.modal,q.width,q.right,q.content,q.inputHeight>=44&&q.inputHeight<=60,q.focus,q.term,q.text,q.live,q.overflow],
        [!dock,dock?(w>=1200?352:304):w,w,dock?w-(w>=1200?352:304):w,true,true,'FG-01',true,true,0]);
      await shot('search-'+w);
    };
    await stability();
    await panelCheck(width);
    for(const w of width===390?[1440,960,959,390,1440]:[390,959,960,1440]){
      await resize(w);await panelCheck(w);
    }
    await pin('W').click();
    await selected('W');
    await check('AC105','并排时直接切西坡，原检索和结果仍可读',
      [await query.inputValue(),await p.locator('#svResults').innerText().then(t=>t.includes('双汊渡口')),
        await p.locator('.m-site').innerText().then(t=>t.includes('西坡'))],['FG-01',true,true]);
    await shot('open-west');
    await keys('Escape');await p.locator('#panel').waitFor({state:'hidden'});
    await check('AC105','收起检索回可用地图，恢复主工作面宽度和新选择',
      [await p.locator('#app').evaluate(e=>e.getBoundingClientRect().width),await target('W').getAttribute('aria-pressed')],[1440,'true']);
    await p.setViewportSize(rootSize);await stability();
  }
  if(width===390||width===1440){
    // R5、R6。用鼠标直接续读或由私注 Shift+Tab 到分支，两次都不预先打开本人行。
    const opened=()=>p.locator('#panel .sv-row details[open]').evaluateAll(ds=>ds.map(d=>d.id));
    for(const [mode,key,title,action,dest,detail] of [
      ['pointer','knowledge','外路启动窗口','继续读外路启动窗口','#K01','K3 · 外路启动窗口'],
      ['key','branch','渡口回援 · 预置分支','重开渡口分支','#B01','独立预置版 1 · FG-01']
    ]){
      const row=p.locator('#panel button[data-a=svContinue][data-id="'+key+'"]');
      const note=p.locator('#svNote'), tag='返回标识 · '+mode+' · ';
      await fresh('W01');
      await p.locator('#w-ver').selectOption('G2');
      await p.locator('#w-q').fill('斥候');await button('查询').click();
      await p.locator('#app [data-a=access]').click();
      await p.locator('#pbody [data-a=desk]').click();
      if(mode==='key')await p.locator('#svAt-knowledge summary').click();
      await note.fill('视觉分项临时内容');
      const retained=mode==='key'?['svAt-knowledge']:[];
      await check('AC101',tag+'本人行未预开',[await opened(),await row.innerText()],[retained,action]);
      if(mode==='key'){
        await p.keyboard.press('Shift+Tab');
        await check('AC101',tag+'从私注逆序到分支',await row.evaluate(e=>document.activeElement===e),true);
        await p.keyboard.press('Enter');
      }else await row.click();
      await p.waitForURL(u=>u.hash===dest);
      await p.goBack();await p.waitForURL(u=>u.hash==='#W01');
      await p.locator('#panel[open]').waitFor();
      await stability();
      const style=await row.evaluate((e,detail)=>{
        const panel=e.closest('dialog'),slot=e.closest('.sv-row'),p=slot.querySelector('details p');
        const r=e.getBoundingClientRect(),box=panel.getBoundingClientRect(),block=slot.getBoundingClientRect();
        const l=box.left+panel.clientLeft,t=box.top+panel.clientTop;
        const distance=b=>[b.left-Math.max(0,l),b.top-Math.max(0,t,panel.querySelector('.panel-head').getBoundingClientRect().bottom),
          Math.min(innerWidth,l+panel.clientWidth)-b.right,Math.min(innerHeight,t+panel.clientHeight)-b.bottom];
        const s=getComputedStyle(e);
        return {name:slot.querySelector('strong').innerText,action:e.innerText,active:document.activeElement===e,
          detail:p.checkVisibility({visibilityProperty:true,opacityProperty:true})&&p.innerText.includes(detail),
          hit:document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)===e,
          ring:[s.outlineStyle,s.outlineWidth,s.outlineOffset,s.outlineColor,s.boxShadow],
          edges:distance(r),frame:distance(block)};
      },detail);
      await shot('ring-'+mode);
      await mark('AC101',tag+'原按钮样式与左、上、右、下净距',style);
      await check('AC101',tag+'本人详情与原按钮均可读，私注已清',
        [style.name,style.action,style.active,style.hit,style.detail,await opened(),await note.inputValue()],
        [title,action,true,true,true,[...retained,'svAt-'+key],'']);
      await check('AC101',tag+'焦点环外沿 4 像素与完整一行均在视区内',
        [style.ring,ratio('#006457',paper)>=3,Math.min(...style.edges)>=4,Math.min(...style.frame)>=0],
        [['solid','2px','2px','rgb(0, 100, 87)','rgb(254, 255, 253) 0px 0px 0px 2px'],true,true,true]);
      await p.keyboard.press('Tab');await stability();
      await check('AC101',tag+'移焦不残留焦点环',
        await row.evaluate(e=>[e===document.activeElement,getComputedStyle(e).outlineStyle]),[false,'none']);
      await p.keyboard.press('Escape');
      await p.locator('#panel').waitFor({state:'hidden'});
      await check('AC101',tag+'关闭回到原资料',
        [await p.locator('#app [data-a=access]:focus').count(),await p.locator('#w-ver').inputValue(),await p.locator('#w-q').inputValue()],
        [1,'G2','斥候']);
    }
  }
};
