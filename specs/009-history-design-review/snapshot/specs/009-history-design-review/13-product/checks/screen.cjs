'use strict';
// 009 r1 · 13C1 八版 · AC103、104，兼测 AC105 的 C10 与 R07 反例。仅测当前装配的可见界面。数字依据见 13A2 §§1–4、trial-result、13B3 分类与角色。
const pages = ['M01','M02','M03','M04','M05','M06','M07','W01','W02','W03','W04','K01','K02','K03','K04','K05','B01','B02','B03','B04'];
const homes = ['M01','W01','K01','B01'];
const names = {M:'比赛中心',W:'游戏 Wiki',K:'知识图谱',B:'战情室'};
const sizes = [[1440,900],[1024,768],[768,1024],[390,844],[320,640],[844,390],
  ...[759,760,959,960,1199,1200].map(w=>[w,820])];
function observe() {
  const visible = n => n?.getClientRects().length && getComputedStyle(n).visibility==='visible' &&
    !n.closest('.sr-only,.skip:not(:focus)') && n.checkVisibility({checkOpacity:true});
  const list = (q,src=document) => [...src.querySelectorAll(q)].filter(visible);
  const words = n => (n?.innerText || n?.getAttribute('aria-label') || n?.id || '').trim().replace(/\s+/g,' ');
  const box = n => n.getBoundingClientRect();
  const identify = n => n.tagName+(n.id?'#'+n.id:'')+' '+words(n).slice(0,24);
  const viewport = [innerWidth,innerHeight], main = document.querySelector('#main'), style = getComputedStyle(main);
  const links = list('nav a[data-a=home]'), nav = links[0]?.closest('nav');
  const top = list('.context')[0], bottom = list('nav.bottom')[0];
  const bounds = n => n ? [getComputedStyle(n).position,Math.round(box(n).top),Math.ceil(box(n).height)] : null;
  const controls = list('button,input:not([type=hidden]),textarea,select,a[href],summary,[role=button],.fa-hit[data-a],.fa-label[data-a]');
  const short = [], outside = [], clip = [];
  for (const n of controls) {
    const r = box(n);
    if (Math.min(r.width,r.height)<43.99) short.push([identify(n),+r.width.toFixed(1),+r.height.toFixed(1)]);
    if (r.left < -.5 || r.right > innerWidth+.5) outside.push(identify(n));
  }
  for (const n of list('#app *,dialog[open] *')) {
    if (!(n instanceof HTMLElement) || n.matches('input,select,textarea,option') || !words(n)) continue;
    if (!n.clientWidth || !n.clientHeight) continue;
    const cs=getComputedStyle(n);
    if (n.scrollWidth>n.clientWidth+1 && cs.overflowX!=='visible' ||
        n.scrollHeight>n.clientHeight+1 && /hidden|clip/.test(cs.overflowY)) {
      clip.push([identify(n), n.scrollWidth-n.clientWidth, n.scrollHeight-n.clientHeight]);
    }
  }
  // 不借整页宽度掩盖局部裁字，逐段检查正文、限定词和标签实际排字边界。
  const reader=document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const range=document.createRange();
  for(let node=reader.nextNode();node;node=reader.nextNode()){
    const n=node.parentElement;
    if(!node.nodeValue.trim()||!(n instanceof HTMLElement)||n.closest('option,script,style,textarea,select,.sr-only')||!visible(n))continue;
    range.selectNodeContents(node);
    const r=range.getBoundingClientRect();
    if(!r.width || !r.height) continue;
    if(r.left < -1 || r.right > innerWidth+1) outside.push(['文本',identify(n),r.left,r.right]);
  }
  const tail = list('button,a[href],input,select,textarea,summary',main).at(-1);
  const end = tail && box(tail), footer=bounds(bottom), header=bounds(top);
  const safeBottom = footer?.[0]==='fixed' ? footer[1] : innerHeight;
  // .fa-hit 为触摸副本，窄图按 13A2 允许把名称移到底部。图标和地点身份、
  // 图下四个等价实名按钮分别核对，不能把热区旁重复文案的省略当成入口消失。
  const signatures=n=>n.matches('.fa-hit') ? n.dataset.id+'·'+words(n.querySelector('.fa-sign')) :
    n.getAttribute('aria-label')||words(n).replace(/\s/g,'').slice(0,72);
  const tasks=controls.filter(n=>main.contains(n)&&!n.closest('.w-index,.m-widectl'))
    .map(n=>[n.tagName,n.id,signatures(n),n.disabled?'禁用':''].join('|')).sort();
  const mOrder=['.m-score','#m-event','#m-title','.m-scene'].map(q=>list(q)[0]).filter(Boolean)
    .map(n=>Math.round(box(n).top));
  return {
    tasks,mOrder,places:list('.m-spots button').map(n=>words(n).replace(/\s/g,'')),
    viewport, route:location.hash, demo:words(list('.demo')[0]), theme:words(list('.ctx')[0]),
    title:words(list('h1,h2',main)[0]), body:words(main).slice(0,100),
    nav:links.map(words), active:links.filter(n=>n.getAttribute('aria-current')==='page').map(words),
    navAt:nav?.className, navWidth:links.map(n=>Math.round(box(n).width)), header, footer,
    pad:[parseFloat(style.paddingLeft),parseFloat(style.paddingRight)],
    range:document.documentElement.scrollWidth, hits:controls.length, minHit:Math.min(...controls.flatMap(n=>[box(n).width,box(n).height])),
    tail:tail?identify(tail):null, clearance:end?Math.floor(safeBottom+document.documentElement.scrollHeight-innerHeight-scrollY-end.bottom):null,
    short, outside, clip
  };
}

// 允许按来处省略无关的局、时刻或角色。每页须同时有材料/任务提示、标题、访问范围。
const material={
  M01:/比赛库.*R-FERRY/,M02:/系列.*SER-3/,M03:/概览.*FG-01.*G1/,M04:/FG-01.*G1/,M05:/分层.*FG-01.*G1/,M06:/报告.*FG-01.*G1/,M07:/研究.*R-FERRY/,
  W01:/资料.*G1/,W02:/实体.*G1/,W03:/比较.*G1/,W04:/G1.*G2/,
  K01:/知识图谱/,K02:/渡口.*G1/,K03:/开局.*模板/,K04:/X06-AB.*149.*冻结/,K05:/X06-AB.*149.*冻结/,
  B01:/战情室.*个人/,B02:/FG-01.*G1.*试算 G1/,B03:/战情室.*团队/,B04:/战情室.*局间/
};
function reject(row,id,w,h) {
  const {viewport,route,demo,theme,title,body,nav,active,navAt,navWidth,header,footer,pad,range,hits,tail,clearance,short,outside,clip}=row;
  const inset=w<360?12:w<760?16:w<960?20:w<1200?24:32;
  const fails=[];
  if (route!=='#'+id || viewport[0]!==w || viewport[1]!==h) fails.push('页面或 CSS 视口错误');
  if (demo!=='合成演示'||!theme||!title||!body||!material[id].test(theme)) fails.push('材料或标题缺失');
  if (!/教甲.*教学 W/.test(theme)||!theme.includes(['K04','K05'].includes(id)?'限本轮题面':'获准教学')) fails.push('权限不明');
  if (id==='M04' && !(/G1/.test(theme)&&/25:12/.test(theme)&&/赛后/.test(theme))) fails.push('冷开时点与视角');
  if (nav.join('/')!==Object.values(names).join('/')||active.join('/')!==names[id[0]]) fails.push('导航或当前模块');
  if (!navAt?.includes(w<760?'bottom':'top') || w<760 && (Math.min(...navWidth)<80||Math.max(...navWidth)-Math.min(...navWidth)>1||footer?.[2]<56)) fails.push('导航位置或宽高');
  if (!header||h<600&&/sticky|fixed/.test(header[0])||footer?.[0]==='fixed'&&footer[2]>h/3) fails.push('粘连栏');
  if (!hits || !tail || clearance<8) fails.push('底栏遮挡或无操作');
  if (range!==w || pad.some(n=>n!==inset)) fails.push('页面宽度或边距');
  if (short.length || outside.length || clip.length) fails.push({short,outside,clip});
  return fails;
}

module.exports = async ({p,fresh,check,mark,width,height,assert,button,act})=>{
  // H2 · 视口尺寸更新可能早于导航移位和焦点校正。跨过连续两帧再取样，不轮询目标值。
  const settle=async()=>p.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))));
  const resize = async (width,height)=>{
    await p.setViewportSize({width,height});
    await settle();
  };
  const first='AC103', second='AC104';
  const failed=[];
  // 单个场景失败仍可测下一个冷开场景，整套照常退回。所有错误保留原始断言。
  async function scenario(name,work) {
    try {await work()}
    catch(err){
      failed.push(name);
      console.error(name,await p.evaluate(()=>[innerWidth,innerHeight,location.hash,document.activeElement?.tagName,document.activeElement?.dataset?.a]).catch(()=>null),err.stack?.slice(0,850));
    }
    finally{await resize(width,height)}
  }
  if (width===1440) await scenario('128 组布局',async()=>{
    const rows=[],bad=[],standard=new Map();
    const topics=['渡口与整队','海岸地图 · G1','研究排程 · G1','单次命中 · G1','谱系与变更'];
    for (const [i,[w,h]] of sizes.entries()){
      await resize(w,h);
      for (const id of i<5?pages:homes){
        await mark(first,'前 · 冷开 '+id+' · '+w+'×'+h);
        try{await fresh(id)}catch(e){console.error('冷开失败',id,w,p.url());throw e}
        const r=await p.evaluate(observe);
        rows.push(r);
        const errors=reject(r,id,w,h);
        if (id==='M04' && r.places.join('/')!=='W西坡/F渡口/S南外路/G东门') errors.push(['等价文字地点不全',r.places]);
        if (id==='M04' && w<960 && (r.mOrder.length!==4 || !r.mOrder.every((y,j,a)=>!j||y>a[j-1]))) errors.push(['窄屏主钟、选择、结果、图表次序',r.mOrder]);
        if (w===1440)standard.set(id,r);
        const base=standard.get(id);
        if (JSON.stringify(base.tasks)!==JSON.stringify(r.tasks)) errors.push(['同页业务控件差异',
          base.tasks.filter(t=>!r.tasks.includes(t)),r.tasks.filter(t=>!base.tasks.includes(t))]);
        if (r.theme!==base.theme || r.title!==base.title) errors.push('标题或权限随宽度改变');
        if (errors.length)bad.push([id,w,errors,r.theme,r.navAt,r.navWidth,r.footer]);
        await mark(first,'后 · 材料与范围、文序、触控、栏位、末项、裁切实读',r);
        if (id.startsWith('W')){
          if (w<1200){
            const entry=p.locator('#w-mobile summary');
            await mark(first,'前 · 窄版打开专题目录');
            await entry.tap({timeout:3000});
          }
          const contents=p.locator('.w-index button:visible');
          const menu=await contents.allInnerTexts();
          const size=await contents.evaluateAll(ns=>ns.map(n=>{const r=n.getBoundingClientRect();return Math.min(r.width,r.height)}));
          await mark(first,'专题入口与对应控件最短边',{menu,size});
          if (JSON.stringify(menu)!==JSON.stringify(topics)||Math.min(...size)<44) bad.push([id,w,'专题目录',menu,size]);
        }
      }
    }
    await check(first,'20 页五档加四首页七档，按页面及实读宽高独立计数',
      [rows.length,new Set(rows.map(r=>[r.route,...r.viewport].join('/'))).size],[128,128]);
    if (bad.length) console.error('版面异常',JSON.stringify(bad.filter(([id,w])=>w===320||!bad.find(([other,x])=>other===id&&x===320))).slice(0,5000));
    await check(first,'逐页逐尺寸与预期比对，异常须为空',bad,[]);
  });

  const main=p.locator('#main'), keys=key=>p.keyboard.press(key);
  const text=async n=>(await n.innerText()).replace(/\s+/g,' ').trim();
  const geometry=async (label,id=second)=>{
    const r=await p.evaluate(observe);
    await mark(id,label+' · 当前版面与末项',r);
    const bad={short:r.short,outside:r.outside,clip:r.clip,overflow:r.range-r.viewport[0],covered:r.clearance<8};
    await check(id,label+' · 靶宽高、换行与底部余量',bad,{short:[],outside:[],clip:[],overflow:0,covered:false});
    return r;
  };
  const tabTo=async (locator,reverse=false)=>{
    await locator.waitFor({state:'visible',timeout:1800});
    const path=[];
    for(let i=0;i<120;i++){
      if (await locator.evaluate(t=>t===document.activeElement)) return;
      await keys(reverse?'Shift+Tab':'Tab');
      path.push(await p.evaluate(()=>document.activeElement.id||document.activeElement.getAttribute('aria-label')||document.activeElement.textContent.trim().slice(0,18)));
    }
    throw Error('Tab 不可达 '+locator+'，最后十项 '+path.slice(-10).join('/'));
  };
  const focus=async (locator,name,id=second)=>{
    const f=await locator.evaluate(n=>{
      const r=n.getBoundingClientRect();
      const hit=(x,y)=>n.contains(document.elementFromPoint(x,y));
      const points=[r.top+3,(r.top+r.bottom)/2,r.bottom-3];
      const cs=getComputedStyle(n);
      return {target:n===document.activeElement,shown:points.every(y=>hit((r.left+r.right)/2,y)),
        ring:n.matches(':focus-visible')&&cs.outlineStyle!=='none'&&parseFloat(cs.outlineWidth)>=2,
        rect:[r.left,r.top,r.width,r.height],label:n.getAttribute('aria-label')||n.innerText.slice(0,40)};
    });
    await mark(id,name+' · 焦点边界与命中',f);
    await check(id,name+' · 键盘焦点、上下沿和中心可见、有外环',[f.target,f.shown,f.ring],[true,true,true]);
  };
  async function keyboard(locator,name,key='Enter'){
    await tabTo(locator);
    await focus(locator,name);
    await keys(key);
  }
  const tap=async locator=>{
    const r=await locator.boundingBox();
    assert.ok(r&&r.width>=44&&r.height>=44,'触控区至少 44×44 '+locator+' '+JSON.stringify(r));
    await locator.tap({timeout:2500});
  };
  const fragment=async (where,expect,label,id=second)=>{
    const body=await text(where);
    const matches=expect.map(pattern=>body.match(pattern)?.[0]??null);
    await mark(id,label+' · 读到的原句或字段',matches);
    await check(id,label,matches.map(x=>x!=null),expect.map(()=>true));
  };
  const selected=()=>p.locator('.m-spots button[aria-pressed=true]').getAttribute('data-id');
  const site=key=>p.locator('.m-spots button[data-id="'+key+'"]');
  const pin=key=>p.locator('.fa-hit[data-id="'+key+'"]');
  const event=p.locator('#m-event');
  const access=p.locator('header [data-a=access]'), pref=id=>p.locator('#panel [data-a=pref][data-id="'+id+'"]');
  const panel = p.locator('#panel[open]');
  const toggle=async (name,yes=true)=>{
    await mark(second,'前 · '+(yes?'开启':'关闭')+name);
    await keyboard(pref(name),'偏好 '+name,'Space');
    await check(second,name+' 的开关及焦点',[await pref(name).getAttribute('aria-pressed'),
        await pref(name).evaluate(n=>n===document.activeElement)],[String(yes),true]);
    await focus(pref(name),'偏好切换后 '+name);
  };
  const revealPrefs=async ()=>{
    await tabTo(access,true);await focus(access,'打开阅读偏好');await keys('Enter');
    await panel.waitFor({state:'visible'});
  };
  const closePrefs=async ()=>{
    await keys('Escape');await panel.waitFor({state:'hidden'});await focus(access,'还回阅读入口');
  };
  const arrival=p.locator('#m-sequence [data-id="E08.arrive"]');
  const atDoor=async (camera,id=second)=>{
    await check(id,'选中末条实到，保持已手选观察点 '+camera,[await event.inputValue(),await selected()],['E08.arrive',camera]);
    await fragment(p.locator('.m-who'),[/G\s*东门/],'到场事件地点仍为东门 G',id);
    await fragment(p.locator('.m-score'),[/26:22/],'游戏主钟同步',id);
  };

  await scenario('图文与触控键盘',async()=>{
    await fresh('M04');
    await mark(second,'前 · 25:12 基线，先图上点东门、渡口，再从等价单选组走首尾');
    await check(second,'浏览器触控模拟开启',await p.evaluate(()=>navigator.maxTouchPoints>0),true);
    await fragment(p.locator('.m-score'),[/●|圆/,/◆|菱/,/\bA\b/,/\bB\b/,/25:12/],'席位文字、形状、游戏钟');
    for(const to of ['G','F']){
      await tap(pin(to));
      await check(second,'图上点按，文字列、选中轮廓共同更新 '+to,
        [await selected(),await pin(to).evaluate(n=>n.classList.contains('fa-selected'))],[to,true]);
      await fragment(p.locator('.m-score'),[/25:12/],'地点不改所选时刻');
    }
    await tabTo(site('F'));
    for(const [key,id] of [['Home','W'],['End','G'],['ArrowLeft','S'],['ArrowRight','G']]){
      await keys(key); await focus(site(id),key+' 移至 '+id);
      await check(second,key+' 只移候选不改渡口',await selected(),'F');
    }
    await keys('Enter');await focus(site('G'),'键盘选东门');
    await check(second,'键盘选中与点按一致',[await selected(),await pin('G').evaluate(n=>n.classList.contains('fa-selected'))],['G',true]);
    await keys('Home');await keys('ArrowRight');await keys('Space');
    await focus(site('F'),'空格回渡口');await check(second,'回渡口后图与列同步',[await selected(),await pin('F').evaluate(n=>n.classList.contains('fa-selected'))],['F',true]);
    await tabTo(event);await focus(event,'事件列');
    await keyboard(p.locator('#m-sequence summary'),'展开事件');
    await keyboard(arrival,'键盘末条到场');
    await atDoor('F');
    await fragment(main,[/26:22/,/22\s*秒/,/12\s*秒/],'实到对两条核准基准');
    await tap(p.locator('#m-sequence [data-id="E08.start"]'));
    await check(second,'点按切回实启',[await event.inputValue(),await selected()],['E08.start','F']);
    await fragment(p.locator('.m-who'),[/W\s*西坡/],'实启地点为西坡');
    await tap(arrival);await atDoor('F');
    await tap(pin('F'));
    await check(second,'手选 F，不改东门实到事件',[await event.inputValue(),await selected()],['E08.arrive','F']);
    await geometry('选中渡口与到场');
  });

  const metrics = ()=>p.evaluate(()=>{
    const css=(selector)=>getComputedStyle(document.querySelector(selector));
    return {
      root:parseFloat(css('html').fontSize), label:parseFloat(css('[data-a=pref][data-id=large]').fontSize),
      gap:parseFloat(css('#pbody .bar').columnGap),
      prose:parseFloat(css('#pbody p').fontSize)
    };
  });
  const motion=async(label)=>{
    const active=await p.evaluate(()=>[...document.querySelectorAll('#app button,#app select,#panel button')].filter(n=>n.getClientRects().length).flatMap(n=>{
      const s=getComputedStyle(n);
      return [s.transitionDuration,s.animationDuration].some(ds=>ds.split(',').some(v=>parseFloat(v)>0))?[n.innerText.slice(0,20)]:[];
    }));
    await check(second,label,active,[]);
  };
  let narrowLayout;
  await scenario('阅读偏好与缩放重排',async()=>{
    await fresh('M04');
    await mark(first,'前 · 选定西坡后缩窄，切换文字，再回到原尺寸和选择');
    await tap(site('W'));
    await check(first,'选中西坡',await selected(),'W');
    await revealPrefs();
    const normal=await metrics();
    await toggle('compact');
    const tight=await metrics();
    await toggle('large');
    const large=await metrics();
    await mark(second,'尺寸实读 · 常规、紧凑、紧凑叠加大字',{normal,tight,large});
    await check(second,'紧凑只减留白，叠加大字后回常规留白，根、界面、段落各放大 125%',
      [tight.gap<normal.gap,tight.prose,tight.label,large.gap,large.root,large.label,large.prose],
      [true,normal.prose,normal.label,normal.gap,normal.root*1.25,normal.label*1.25,normal.prose*1.25]);
    await toggle('motion');await motion('主动减少动态，无过渡动画');
    await toggle('list');await geometry('大字偏好面板');
    await closePrefs();
    await check(first,'文字优先自动展开逐项事件和保持选择',
      [await p.locator('#m-sequence[open]').isVisible(),await selected()],[true,'W']);
    await resize(320,640);
    narrowLayout=await geometry('320 大字、紧凑、低动、文字',first);
    await check(first,'重排仍选西坡',await selected(),'W');
    await tabTo(event);await focus(event,'缩窄后事件选择',first);
    await keyboard(arrival,'大字逐项到场');
    await focus(event,'事件变更仍在表单',first);
    await fragment(p.locator('#m-sequence [aria-pressed=true]'),[/26:22/],'列表和事件列共同选中最后时刻',first);
    await resize(width,height);
    await focus(event,'回原视口保留焦点',first);
    await atDoor('W',first);
    await revealPrefs();
    for(const name of ['list','large','compact','motion'])await toggle(name,false);
    await closePrefs();
    await check(first,'退出文字后地图还原手选位置',[await selected(),await pin('W').evaluate(n=>n.classList.contains('fa-selected'))],['W',true]);
    await p.emulateMedia({reducedMotion:'reduce'});
    try {await motion('系统偏好减少动态同样生效')} finally {await p.emulateMedia({reducedMotion:null})}
  });

  // 浏览器视觉视口按 2 倍放大。同样数量的物理像素另以 DPR 2 测文字重排，
  // 分开记证，不借 pinch 缩放冒充浏览器菜单、操作系统字号或真机。
  await scenario('200% 放大',async()=>{
    await fresh('M04');
    const cdp=await p.context().newCDPSession(p);
    const read=()=>p.evaluate(()=>[innerWidth,innerHeight,devicePixelRatio,visualViewport.scale,Math.round(visualViewport.width),Math.round(visualViewport.height)]);
    const [w,h]=width===1440?[720,450]:[320,640];
    try {
      await mark(second,'前 · 放大前布局、设备比、视觉视口',await read());
      await cdp.send('Emulation.setPageScaleFactor',{pageScaleFactor:2});
      await settle();
      await check(second,'视觉视口实际放大 200%，保留布局宽高',await read(),[width,height,1,2,width/2,height/2]);
      await fragment(p.locator('.m-score'),[/25:12/],'放大时当前时钟');
      await cdp.send('Emulation.resetPageScaleFactor');
      await resize(w,h); // 保持 Playwright 记录的布局一致，退出时才会发出真实恢复请求
      await cdp.send('Emulation.setDeviceMetricsOverride',{width:w,height:h,deviceScaleFactor:2,mobile:false});
      await settle();
      await check(second,'另测 '+w*2+'×'+h*2+' 像素画布 200% 等效重排',await read(),[w,h,2,1,w,h]);
      await geometry('200% 等效重排');
      await keyboard(p.locator('#m-sequence summary'),'两倍视图逐项展开');
      const firstItem=p.locator('#m-sequence button').first();
      await keyboard(firstItem,'首项选择');
      await check(second,'首项选择落在原记录',await text(p.locator('.m-score time')),'23:40');
      await keyboard(arrival,'末项选择');
      await focus(event,'两倍视图末项焦点');
      await atDoor('G');
      await geometry('200% 等效重排的末项与图例');
    } finally {
      await cdp.send('Emulation.resetPageScaleFactor');
      await cdp.send('Emulation.clearDeviceMetricsOverride');
      await cdp.detach();
      await resize(width,height);
    }
    await check(second,'恢复浏览器视口',[...(await read()),await event.inputValue()],[width,height,1,1,width,height,'E08.arrive']);
  });

  await scenario('路线对比与查证',async()=>{
    await fresh('W03');
    await mark(second,'前 · 比较中只换右侧构建，查 G2 的独立定义');
    await tabTo(p.locator('#w-topic-tech'));await keys('End');await focus(p.locator('#w-topic-route'),'键盘移到路线');
    await keys('Enter');
    const build=p.locator('#w-routebuild'), pass=p.locator('#w-pass'), right=p.locator('#w-route-right');
    const apply=button('应用路线'), proof=button('查看依据 · 右侧行程');
    await tabTo(build);await focus(build,'右侧构建');await p.keyboard.type('g2');
    await check(second,'键盘查找右侧 G2',await build.inputValue(),'G2');
    await keyboard(apply,'键盘提交路线对比');
    await fragment(right,[/G2/,/100 距离单位/,/50 秒/,/50000 毫秒/,/仅查 G2/],'独立取 G2，100×1000÷2＝50000');
    const basis=[/\/layouts\/G2\/outer_u/,/rules@1/,/100 距离单位/];
    await keyboard(proof,'键盘开右侧依据');await fragment(panel,basis,'查资料路径和单位');
    await keys('Escape');await focus(proof,'回右侧原行');
    await tap(proof);await fragment(panel,basis,'点按同一依据');
    await tap(button('回原字段'));
    await check(second,'点按关闭回同一行',await proof.evaluate(n=>document.activeElement===n),true);
    await build.selectOption('G1');await pass.selectOption('unknown');await tap(apply);
    await fragment(right,[/通行未知/,/无确定行程/],'缺通行条件，右列不给行程');
    await check(second,'未知不写作零或套用 42 秒',/\d+\s*(毫秒|秒)/.test(await text(right)),false);
    await pass.selectOption('clear');await p.locator('#w-start').selectOption('1518000');await tap(apply);
    await fragment(right,[/G1/,/84 距离单位/,/42000 毫秒/,/压线 · 余 0 毫秒/,/26:00/],'重取通行，余量等于零');
    await geometry('对比后的左右结果');
    const typeSizes=()=>p.evaluate(()=>['.w-article p','#w-route-right strong','#w-route-right .rk-name'].map(sel=>
        parseFloat(getComputedStyle(document.querySelector(sel)).fontSize)));
    const sizes=await typeSizes();
    await revealPrefs();await toggle('large');await closePrefs();
    await check(second,'规则正文、结果和路线名均随大字放大 125%',await typeSizes(),sizes.map(v=>v*1.25));
    await fragment(right,[/G1/,/压线 · 余 0 毫秒/],'大字切换后保留 G1 压线结果');
    await geometry('W03 大字后的条件和结果');
  });

  await scenario('关系方向与原证',async()=>{
    await fresh('K01');
    await mark(second,'前 · 同一主体与客体，按角色区分关系');
    await keyboard(button('在示例中查'),'示例问题');
    const columns=()=>p.locator('#k-plot').evaluate(n=>getComputedStyle(n).gridTemplateColumns.split(' ').length);
    await check(second,'宽版三列，窄版单列',await columns(),width<760?1:3);
    const edge=p.locator('#k-edge-limit');
    await keyboard(edge,'键盘读限制关系');
    const expected=[/R@1\s*→\s*P03\.2@1/,/限制\s*·\s*出/,/分类\s*·\s*Relation\/limit@1/,/G1 教学域/,/证据 0 份/];
    await fragment(panel,expected,'方向、角色、修订与作用范围');
    await keys('Escape');await focus(edge,'关系依据关闭回原边');
    if(width>=760) await tap(button('切换列表'));
    await check(second,'文字列表保持选中且不并入讲授',
      [await columns(),await edge.getAttribute('aria-pressed'),await p.locator('#k-edge-teach').getAttribute('aria-pressed')],
      [1,'true','false']);
    await fragment(p.locator('.k-foot'),[/选中.*→ 限制 →/],'列表保留箭头和关系词');
    await p.emulateMedia({forcedColors:'active'});
    try{
      await check(second,'强制颜色实际生效',await p.evaluate(()=>matchMedia('(forced-colors: active)').matches),true);
      await tap(edge);await fragment(panel,expected,'去色后点按同一关系与键盘一致');
      await geometry('强制颜色下的关系依据');
      await keys('Escape');
      await check(second,'返回同一条限制',await edge.evaluate(n=>document.activeElement===n),true);
    } finally {await p.emulateMedia({forcedColors:null})}
  });

  await scenario('战情室拟启边界',async()=>{
    await fresh('B02');
    const start=p.locator('#b-time'), result=main.locator('h1').first();
    await mark(second,'前 · G1 交接含等，1560000 − 84000÷2 ＝ 1518000 毫秒',await text(result));
    await tap(button('25:18'));
    await check(second,'25:18 基线压线到达',await text(result),'压线到达');
    await tabTo(start);await focus(start,'毫秒输入');
    await keys('ControlOrMeta+a');await p.keyboard.type('25:18.001');
    await check(second,'提交前不抢改结论',await text(result),'压线到达');
    await keys('Enter');
    await check(second,'键盘提交晚一毫秒即翻转',await text(result),'拟启超 1 毫秒');
    await focus(start,'提交定位仍在拟启输入');
    await geometry('毫秒翻转后');
    await tap(button('前移 1 毫秒'));
    await check(second,'精确步进回到含端截止',await text(result),'压线到达');
    await tap(button('后移 1 毫秒'));
    await check(second,'点按等价于键盘输入',await text(result),'拟启超 1 毫秒');
    await keyboard(button('25:18'),'键盘还原');
    await check(second,'时间和结果一并还原',[await start.inputValue(),await text(result)],['25:18','压线到达']);
  });

  // C10 · 首轮专业复审的三项反例。所有读数取自同一文档的重排和输入。
  const third='AC105';
  async function liveResize(w,h,prefix=''){
    await resize(w,h);
    await check(third,prefix+'实际 CSS 视口',await p.evaluate(()=>[innerWidth,innerHeight]),[w,h]);
  }
  const locationKey=()=>new URL(p.url()).hash;
  await scenario('C10.1 手选渡口、东门实到首屏',async()=>{
    await fresh('M04');
    await mark(first,'C10.1 前 · 手选渡口 F，再选赛后东门 G 实到');
    await tap(pin('F'));await event.selectOption('E08.arrive');
    await atDoor('F',first);
    // 回到页首只使用滚轮。测量期间不再点击、聚焦或滚至断言目标。
    await p.mouse.move(5,Math.floor(height/2));
    await p.mouse.wheel(0,-20000);await p.waitForFunction(()=>scrollY===0);await settle();
    const action=button('核对条件');
    const facts=p.locator('.m-inspect .m-data > div dd');
    const rect=n=>n.evaluate(t=>{
      const r=t.getBoundingClientRect();
      const bottom=document.querySelector('nav.bottom');
      const edge=bottom&&getComputedStyle(bottom).position==='fixed'?bottom.getBoundingClientRect().top:innerHeight;
      const inside=r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=edge;
      const seen=[r.left+2,(r.left+r.right)/2,r.right-2].every(x=>[r.top+2,r.bottom-2].every(y=>t.contains(document.elementFromPoint(x,y))));
      return {value:t.innerText.trim().replace(/\s+/g,' '),bounds:[r.left,r.top,r.right,r.bottom],edge,inside,seen};
    });
    const targets=await Promise.all([p.locator('.m-score time'),facts.nth(0),facts.nth(1),facts.nth(2),action].map(rect));
    await mark(first,'C10.1 主钟、到场、两项差值与入口的实际边界',targets);
    await check(first,'C10.1 页首原件与独立时间差 1582−1560、1582−1570',
      [await p.evaluate(()=>scrollY),...targets.map(t=>t.value)],
      [0,'26:22','26:22 · arrived','26:00 · 晚 22 秒','26:10 · 晚 12 秒','核对条件']);
    await check(first,'C10.1 全部落在首屏可用高度内，左右上下沿实际命中',targets.map(t=>t.inside&&t.seen),[true,true,true,true,true]);
    await tap(action);
    await check(first,'C10.1 首屏入口可去 G1 查条件',[locationKey(),/渡口.*G1/.test(await text(p.locator('.ctx')))],['#K02',true]);
    await p.goBack();await p.waitForURL('**#M04');await atDoor('F',first);
  });
  const skip=p.locator('.skip[data-a=skip]');
  const homeLink=k=>p.locator('nav a[data-a=home][data-id="'+k+'"]');
  async function fourPrefs(){
    await revealPrefs();
    for(const opt of ['large','compact','motion','list']) await toggle(opt);
    await closePrefs();
  }
  await scenario('C10 · 320 四偏好、强制颜色、两倍等效重排',async()=>{
    await fresh('M04');
    await mark(second,'C10 前 · 四项偏好后，320×640 使用强制色与 DPR 2');
    await fourPrefs();
    const cdp=await p.context().newCDPSession(p);
    try{
      await p.emulateMedia({forcedColors:'active',reducedMotion:'reduce'});
      await resize(320,640);
      await cdp.send('Emulation.setDeviceMetricsOverride',{width:320,height:640,deviceScaleFactor:2,mobile:false});
      await settle();
      await check(second,'C10 叠加后的视觉环境和文字表',
        await p.evaluate(()=>[innerWidth,innerHeight,devicePixelRatio,matchMedia('(forced-colors: active)').matches,
          getComputedStyle(document.documentElement).fontSize,document.querySelector('#m-sequence').open]),
        [320,640,2,true,'20px',true]);
      await motion('C10 叠加后仍然低动');
      await keyboard(arrival,'叠加视图选 26:22');
      await focus(event,'叠加视图回到同一个事件框');
      await atDoor('G');
      await geometry('C10 叠加后的到场结果、文字表和触控区');
    } finally {
      await cdp.send('Emulation.clearDeviceMetricsOverride');await cdp.detach();
      await p.emulateMedia({forcedColors:null,reducedMotion:null});await resize(width,height);
    }
  });
  await scenario('C10.2 页首四模块键序、跨断点还焦',async()=>{
    await fresh('M04');
    await mark(first,'C10.2 前 · 四项偏好同时启用，逐次从跳到正文只按 Tab');
    await fourPrefs();
    const ids=Object.keys(names);
    for(const [i,route] of ['M04',...homes].entries()){
      await check(first,'C10.2 当前页与四偏好下的主入口顺序 '+route,
        [locationKey(),await p.locator('nav a[data-a=home]').allInnerTexts().then(rows=>rows.map(x=>x.replace(/\s+/g,' ').trim()))],
        ['#'+route,Object.values(names)]);
      await tabTo(skip,true);
      await focus(skip,route+' 跳到正文',third);
      await keys('Tab');await focus(p.locator('.mast .brand'),route+' 第 1 键为品牌',third);
      for(const [j,id] of ids.entries()){
        await keys('Tab');await focus(homeLink(id),route+' 第 '+(j+2)+' 键为 '+names[id],third);
        if(i===0&&j===0||i>0&&i-1===j){
          const opposite=width===390?[1440,900]:[390,844];
          const stops=i===0?[opposite,[759,820],[760,820],[959,820],[960,820],[1199,820],[1200,820],[width,height]]:[opposite,[width,height]];
          for(const [w,h] of stops){
            await mark(third,'C10.2 前 · 焦点在 '+names[id]+'，重排至 '+w);
            await liveResize(w,h);
            await focus(homeLink(id),'C10.2 同个模块链接还焦 '+names[id],third);
            await check(first,'C10.2 主导航唯一、当前页不漂移',
              [await p.locator('nav a[data-a=home]').count(),await p.locator('nav a[data-a=home][aria-current=page]').getAttribute('data-id'),locationKey()],
              [4,route[0],'#'+route]);
          }
        }
      }
      if(i<homes.length){
        await tabTo(homeLink(ids[i]),true);await keys('Enter');await p.waitForURL('**#'+homes[i]);
        await revealPrefs();
        await check(third,'C10.2 转入 '+homes[i]+' 后四项偏好仍开',
          await panel.locator('[data-a=pref][aria-pressed=true]').count(),4);
        await closePrefs();
      }
    }
  });
  await scenario('C10.2 低高度时随文导航',async()=>{
    await fresh('M04');
    await mark(third,'C10.2 前 · 高度小于 600 时切换到随文底栏');
    await liveResize(390,420);
    const jump=p.locator('[data-a=skipNav]');
    await tabTo(skip,true);await keys('Tab');await focus(jump,'跳到模块紧随跳到正文',third);
    await keys('Enter');await settle();
    await focus(homeLink('M'),'随文导航入口可键盘直达',third);
    await check(first,'C10.2 矮屏导航不固定',await homeLink('M').evaluate(n=>getComputedStyle(n.closest('nav')).position),'static');
    await keys('Tab');await focus(homeLink('W'),'随文导航第二项',third);
    await liveResize(390,844);await focus(homeLink('W'),'恢复固定底栏仍在第二项',third);
    await liveResize(1440,900);await focus(homeLink('W'),'再转顶部仍能看清第二项',third);
    await keys('Enter');await p.waitForURL('**#W01');
    await check(first,'C10.2 直接打开游戏 Wiki',/资料索引.*G1/.test(await text(p.locator('.ctx'))),true);
  });
  await scenario('C10.3 搜索跨断点与背景可用性',async()=>{
    await fresh('M04');
    await mark(third,'C10.3 前 · 背景为渡口 F。键盘检索 FG-01，改变宽度不关层');
    const find=p.locator('header [data-a=find]'), term=p.locator('#term');
    await tabTo(find,true);await keys('Enter');await focus(term,'搜索输入',third);
    await p.keyboard.type('FG-01');await keys('Enter');
    const query=async (w,draft)=>{
      await panel.waitFor({state:'visible'});
      const info=await panel.evaluate(n=>{
        const r=n.getBoundingClientRect(),app=document.querySelector('#app').getBoundingClientRect();
        return {bounds:[r.left,r.top,r.width,r.height],end:app.right,modal:n.matches(':modal'),dock:n.classList.contains('docked'),
          sideBySide:r.left>=app.right-1&&r.right<=innerWidth+1&&r.width>=280};
      });
      const actual=[await term.inputValue(),await text(p.locator('#svApplied')),await text(p.locator('#svResults'))];
      await mark(third,'C10.3 已用条件、草稿、查询结果与面板位置',{info,actual});
      const dock=w>=960;
      await check(third,'C10.3 搜索切换层型且保留草稿和原结果',
        [info.modal,info.dock,info.sideBySide,actual[0],/比赛中心.*G1.*标准.*中文.*全部类别.*“FG-01”/.test(actual[1]),/双汊渡口.*Ferry-1/.test(actual[2])],
        [!dock,dock,dock,draft,true,true]);
      await focus(term,'C10.3 重排后查询焦点 '+w,third);
    };
    await query(width,'FG-01');
    await check(third,'C10.3 初始手头地点',await selected(),'F');
    if (width===390){
      // 模态下真实点按本来通往比赛库的品牌位置。避免把视口外坐标算成遮挡。
      const brand=await p.locator('.mast .brand').boundingBox();
      const pt=[brand.x+8,brand.y+8];
      await check(third,'C10.3 背景测试点落在视口中的遮罩上',await p.evaluate(([x,y])=>
        x>0&&x<innerWidth&&y>0&&y<innerHeight&&document.elementFromPoint(x,y)===document.querySelector('#panel'),pt),true);
      await p.touchscreen.tap(...pt);
      await check(third,'C10.3 遮罩下点按不跳比赛库、搜索结果仍在',
        [locationKey(),await panel.isVisible(),await term.inputValue()],['#M04',true,'FG-01']);
      await tabTo(term);
      await liveResize(1440,900);await query(1440,'FG-01');
    }
    await tap(site('W'));
    await check(third,'C10.3 扩至宽屏后不按 Esc 直接点西坡',[await selected(),await panel.isVisible(),await term.isVisible()?await term.inputValue():null],['W',true,'FG-01']);
    await tap(site('F'));await tabTo(term);await focus(term,'回到查询框',third);
    // 输入草稿，核对未提交的内容不能冒充生效条件。
    await keys('ControlOrMeta+a');await p.keyboard.type('E05.destroy');
    for(const [w,h] of [[960,820],[959,820],[390,844],[1440,900]]){
      await liveResize(w,h);await query(w,'E05.destroy');
      if(w<960){
        const blocked=await site('W').evaluate(n=>{
          const r=n.getBoundingClientRect();
          return !n.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2));
        });
        await check(third,'C10.3 遮挡时西坡不是可点击目标',[blocked,await selected()],[true,'F']);
      }
    }
    await tap(site('W'));
    await check(third,'C10.3 无需 Esc 可直接点按背景西坡',
      [await selected(),await panel.isVisible(),await term.inputValue(),await event.inputValue()],['W',true,'E05.destroy','E06.d']);
    await fragment(p.locator('#svApplied'),[/“FG-01”/],'C10.3 改地点后仍为上次已执行查询',third);
    await tabTo(term);await keys('Enter');
    await fragment(p.locator('#svApplied'),[/“E05\.destroy”/],'C10.3 显式提交后条件才变化',third);
    await fragment(p.locator('#svResults'),[/24:24/,/E05\.destroy/],'C10.3 新查询命中原件',third);
  });
  await scenario('C10.3 K01 跨断点层内撤权和后退',async()=>{
    await fresh('K01');
    await mark(third,'C10.3 前 · 在知识图谱打开时限原始依据，经另一尺寸撤权');
    await revealPrefs();
    const enter=async(action,expected)=>{
      const control=panel.locator('[data-a="'+action+'"]');
      await tabTo(control);await focus(control,'进入 '+action,third);
      await keys('Enter');await check(third,'C10.3 读到 '+expected,await text(p.locator('#ptitle')),expected);
    };
    await enter('verify','异议与复核');await enter('svRead','时限的适用范围');await enter('svExpand','原始依据');
    await fragment(panel,[/42 秒/],'C10.3 确认时限原件',third);
    await liveResize(width===390?1440:390,width===390?900:844);
    await fragment(panel,[/42 秒/],'C10.3 切换层型不换原件',third);
    await enter('access','资料范围与设置');
    const expire=panel.locator('[data-a=expire]');
    await tabTo(expire);await focus(expire,'触发层内撤权',third);await keys('Enter');
    const clean=async label=>{
      const tree=await p.locator('body').ariaSnapshot();
      await mark(third,label+' · 当前语义树',tree);
      await check(third,label+' · 只留合法标题和公开入口，撤旧层和播报',
        [await text(p.locator(':focus')),await main.locator('button').allInnerTexts(),await panel.isVisible(),
         await p.locator('#pbody').textContent(),await p.locator('#toast').textContent(),
         /原始依据|时限的适用范围|42 秒|资料范围与设置|教甲|知识图谱|渡口/.test(tree)],
        ['当前内容不可用',['重新进入公开示例'],false,'','',false]);
    };
    await clean('C10.3 撤权后');
    await p.goBack();await settle();await clean('C10.3 再后退');
    await keys('Tab');await focus(button('重新进入公开示例'),'公开入口',third);
  });

  // 第三版 R07。先真实按键抵达，再切 CSS 视口。断点后的读数之前禁止重新定位焦点。
  const r07=(name,actual,expected)=>check(third,'R07 '+name,actual,expected);
  const r07Resize=(w,h)=>liveResize(w,h,'R07 ');
  const r07note=(name,actual)=>mark(third,'R07 '+name,actual);
  const topTitle=main.locator('h1').first(), wide=act('mWide'), moduleJump=act('skipNav');
  const readNotice=()=>p.locator('#toast').evaluate(n=>{
    const r=n.getBoundingClientRect();
    return {message:n.innerText.trim(),visible:n.checkVisibility({checkOpacity:true,checkVisibilityCSS:true})&&
      r.width>0&&r.height>0&&r.left>=0&&r.top>=0&&r.right<=innerWidth&&r.bottom<=innerHeight,
      live:n.getAttribute('aria-live'),box:[r.left,r.top,r.right,r.bottom]};
  });
  const focusState=()=>p.evaluate(()=>{
    const n=document.activeElement,b=n.getBoundingClientRect();
    return {role:n.tagName,name:n.tagName==='BODY'?'':(n.getAttribute('aria-label')||n.innerText||'').trim().slice(0,60),
      slot:n.id||n.dataset.a||'',view:[innerWidth,innerHeight],box:[b.left,b.top,b.right,b.bottom],scroll:scrollY};
  });
  async function keyboardAt(t,label,reverse=false){
    await tabTo(t,reverse);await settle();
    await focus(t,'R07 '+label,third);
  }
  async function moveFocus(label,src,to,w,h,expected){
    await focus(src,'R07 '+label+' 变化前',third);
    await r07note(label+' 前 · '+w+'×'+h,await focusState());
    await r07Resize(w,h);
    const state=await focusState(),notice=await readNotice();
    await r07note(label+' 后 · 未按键或补焦',{state,notice});
    await r07(label+' 原控件消失且位置变化提示可见、可播报',
      [await src.isVisible(),state.role!=='BODY',notice.visible,notice.live,expected.test(notice.message)],
      [false,true,true,'polite',true]);
    await focus(to,'R07 '+label+' 立即转到指定落点',third);
    // 提示层不接收指针事件。元素命中之外，还要排除提示文字盖住真实焦点的情况。
    const [left,top,right,bottom]=state.box,[x,y,x2,y2]=notice.box;
    await r07(label+' 位置提示与焦点矩形不重叠',left<x2&&right>x&&top<y2&&bottom>y,false);
  }
  const movedTitle=/^布局已变.*标题/;
  const movedHome=/^布局已变.*比赛中心/;
  const localTitle=p.locator('.m-inspect h2').first(), horse=p.locator('#m-objects > summary');
  async function m04State(note){
    await r07(note+' 没有换局或覆盖手选观察点',
      [locationKey(),await event.inputValue(),await text(p.locator('.m-score time')),await selected()],
      ['#M04','E08.arrive','26:22','F']);
  }
  for(const folded of [false,true]){
    const label=folded?'展开检查器':'收起检查器';
    await scenario('R07 '+label+' 消失与反向复位',async()=>{
      await fresh('M04');await r07Resize(960,820);
      if(folded){
        await tap(site('F'));await event.selectOption('E08.arrive');
        await keyboardAt(wide,'先收起检查器',true);await keys('Enter');
        await m04State('先收起');
      }
      await keyboardAt(wide,'宽 960 聚焦 '+label);
      await r07('检查按钮确为 '+label,await text(wide),label);
      await moveFocus(label+' 960→959',wide,topTitle,959,820,movedTitle);
      await r07('窄屏主标题属于当前局',await text(topTitle),'双汊渡口');
      if(folded)await m04State('缩至 959');
      await r07Resize(960,820);
      await focus(topTitle,'R07 959→960 保持当前主标题',third);
      await keys('Tab');await focus(p.locator('#m-pov'),'R07 从主标题继续到观察视角',third);
      await keys('Tab');await focus(wide,'R07 再次到达 '+label,third);
      await keys('Enter');await settle();
      await r07('恢复尺寸后 Enter 确实切换检查器和可见明细',
        [await text(wide),await horse.isVisible(),locationKey()],
        [folded?'收起检查器':'展开检查器',folded,'#M04']);
      if(folded)await m04State('恢复后再展开');
    });
  }
  await scenario('R07 收起检查器后由窄返宽',async()=>{
    await fresh('M04');await r07Resize(960,820);
    await tap(site('F'));await event.selectOption('E08.arrive');
    await keyboardAt(wide,'实到详情收起',true);await keys('Enter');
    await r07('宽屏已收起，原对象查证隐藏',await horse.isVisible(),false);
    await r07Resize(959,820);
    await keyboardAt(horse,'窄版恢复四骑详情入口');
    await moveFocus('收起后四骑明细 959→960',horse,localTitle,960,820,movedTitle);
    await m04State('再次拉宽');
    await r07('落在同一到场事实标题',/四骑.*东门/.test(await text(localTitle)),true);
    await r07Resize(959,820);await focus(localTitle,'R07 回窄版仍在到场标题',third);
    await keyboardAt(horse,'返回后可查四骑');await keys('Enter');
    await fragment(p.locator('.m-object-state'),[/首代/,/26:22/,/东门/],'R07 重新展开同代到场记录',third);
  });
  for(const viaWidth of [false,true]){
    const label=viaWidth?'宽 759→760':'高 599→600';
    const base=viaWidth?[759,599]:[390,599],changed=viaWidth?[760,599]:[390,600];
    await scenario('R07 跳到模块消失 '+label,async()=>{
      await fresh('M04');await r07Resize(...base);
      await keyboardAt(moduleJump,'随文导航的跳到模块',true);
      await r07('消失前为随文底栏',await homeLink('M').evaluate(n=>getComputedStyle(n.closest('nav')).position),'static');
      await moveFocus('跳到模块 '+label,moduleJump,homeLink('M'),...changed,movedHome);
      await r07('只转移焦点，不擅自切页或改选', [locationKey(),await event.inputValue()],['#M04','E06.d']);
      await r07Resize(...base);
      await focus(homeLink('M'),'R07 逆向回随文底栏仍在比赛中心',third);
      await r07('跳到模块再次出现，当前位置保持唯一',
        [await moduleJump.isVisible(),await p.locator('nav a[data-a=home]').count()],[true,4]);
      await keys('Enter');await p.waitForURL('**#M01');
      await r07('恢复后 Enter 进入比赛库',[locationKey(),/比赛库/.test(await text(main))],['#M01',true]);
    });
  }
  for(const graphBack of [false,true]){
    const label=graphBack?'返回所选节点':'切换列表';
    await scenario('R07 图谱 '+label+' 消失',async()=>{
      await fresh('K01');await r07Resize(959,820);
      await keyboardAt(button('在示例中查'),'从真实示例进入 K01');await keys('Enter');
      const entry=button(label),dest=graphBack?p.locator('#k-inspect h2'):topTitle;
      const original=await text(dest);
      await keyboardAt(entry,'知识图谱 '+label);
      await moveFocus('知识图谱 '+label+' 959→960',entry,dest,960,820,movedTitle);
      await r07('同一个问题及原选中节点保持', [await text(dest),await p.locator('#k-node-0').getAttribute('aria-pressed')],[original,'true']);
      await r07Resize(959,820);await focus(dest,'R07 返回 959 不抢回原触发焦点',third);
      await keyboardAt(entry,'重新可用的 '+label);await keys('Enter');await settle();
      if(graphBack)await focus(p.locator('#k-node-0'),'R07 返回原选中节点仍可用',third);
      else await r07('列表开关恢复后按键生效',[await button('切换关系图').isVisible(),
        await p.locator('#k-plot').evaluate(n=>getComputedStyle(n).gridTemplateColumns.split(' ').length)],[true,1]);
    });
  }
  await scenario('R07 未失效控件不抢焦点',async()=>{
    await fresh('M04');await r07Resize(959,820);
    await keyboardAt(event,'当前事件不受检查器折叠影响');
    for(const [w,h] of [[960,820],[959,820],[390,600],[390,599],[390,600],[width,height]]){
      await r07Resize(w,h);
      await focus(event,'R07 '+w+'×'+h+' 原事件框仍可见',third);
      await r07('未消失时不改焦点和事件、不误报回退',[await event.inputValue(),await p.locator('#toast').isVisible()],['E06.d',false]);
    }
  });

  // H2 · 原第 396 行有过两次旧顶栏残留。原场景与本次冷开互查，连续往返不补焦点。
  await scenario('H2 四种偏好下的连续重排',async()=>{
    await fresh('M04');
    await mark(first,'H2 前 · 选西坡，紧凑、大字、低动、文字叠加，连续十二次缩窄再返回');
    await tap(site('W'));await revealPrefs();
    for(const name of ['compact','large','motion','list'])await toggle(name);
    await closePrefs();await settle();
    const initial=await p.evaluate(observe);
    const layout=({navAt,navWidth,header,mOrder,footer,clearance})=>({navAt,navWidth,header,mOrder,footer,clearance});
    for(let i=1;i<=12;i++){
      for(const [w,h,reference] of [[320,640,narrowLayout],[width,height,initial]]){
        await resize(w,h);
        const row=await p.evaluate(observe);
        const current=await access.evaluate(n=>[n===document.activeElement,
          document.querySelector('#m-sequence').open,document.querySelector('.m-spots button[aria-pressed=true]').dataset.id]);
        const label='H2 第 '+i+' 次 · '+w+'×'+h;
        await check(first,label+' · 导航、可见任务、偏好与焦点',
          [reject(row,'M04',w,h),row.footer?.[0]??null,current],
          [[],w<760?'fixed':null,[true,true,'W']]);
        await check(first,label+' · 导航位置与宽度、标题栏、正文坐标、底栏及余量',layout(row),layout(reference));
        assert.deepStrictEqual(row,reference,label+' 完整版面与任务不一致');
      }
    }
  });

  assert.deepStrictEqual(failed,[],'有场景退回 '+failed.join('、'));
};

