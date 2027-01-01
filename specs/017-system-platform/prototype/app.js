(() => {
  'use strict';
  const by = id => document.getElementById(id);
  const main = by('main'), rail = by('rail'), nav = by('nav'), feedback = by('feedback');
  const compact = matchMedia('(max-width: 919px)');
  const keys = ['overview','data','jobs','models','access','monitor','capacity','release'];
  const names = ['系统总览','数据','任务','模型','权限','监控','容量成本','发布恢复'];
  const label = id => names[keys.indexOf(id)];
  const glyphs = {
    overview:'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
    data:'M4 6a8 3 0 1 0 16 0a8 3 0 1 0-16 0M4 6v12a8 3 0 1 0 16 0V6M4 12a8 3 0 1 0 16 0',
    jobs:'M9 5h11v16H4V5h3M9 3h6v4H9zM8 12l1 1 2-2m3 1h2M8 17l1 1 2-2m3 1h2',
    models:'M12 2l9 5v10l-9 5-9-5V7zm0 0v10m0 0L3 7m9 5 9-5m-9 5v10M7.5 4.5l9 5v5.2',
    access:'M12 2c3 2 6 3 9 3v6c0 5-4 9-9 11-5-2-9-6-9-11V5c3 0 6-1 9-3zm-4 9 3 3 5-5',
    monitor:'M2 12h5l3-8 4 16 3-8h5M4 5h1m14 14h1',
    capacity:'M4 20h16M5 16v-6h3v6m3 0V4h3v12m3 0v-4h3v4',
    release:'M5 6a8.5 8.5 0 1 1-1 11M4 2v5h5m3 0v6l4 2',
    angle:'M9 5l7 7-7 7', arrow:'M4 12h16m-6-6 6 6-6 6',
    clock:'M12 3a9 9 0 1 0 .01 0M12 7v5l4 2',
    check:'M4 12l5 5L20 6', alert:'M12 3l10 18H2zM12 10v4m0 3v.2',
    info:'M12 3a9 9 0 1 0 .01 0M12 11v6m0-10v.1',
    note:'M4 4h16v16H4zM8 9h8m-8 5h5',
    list:'M7 6h14M7 12h14M7 18h14M3 6h.1M3 12h.1M3 18h.1',
    play:'M7 4v16l12-8z', cross:'M6 6l12 12M6 18 18 6'
  };
  function el(tag, cls, text) {
    const node=document.createElement(tag);
    if (cls) node.className=cls;
    if (text != null) node.textContent=text;
    return node;
  }
  function svg(tag, attrs={}, text) {
    const n=document.createElementNS('http://www.w3.org/2000/svg',tag);
    for(const [key,value] of Object.entries(attrs)) n.setAttribute(key,value);
    if(text!=null)n.textContent=text;
    return n;
  }
  function icon(name, size=19) {
    const g=svg('svg',{width:size,height:size,viewBox:'0 0 24 24','aria-hidden':'true',class:'icon',fill:'none',stroke:'currentColor','stroke-width':1.75,'stroke-linejoin':'round','stroke-linecap':'round'});
    g.append(svg('path',{d:glyphs[name] || glyphs.note}));
    return g;
  }
  function anchor(id, cls, text) {
    const a=el('a',cls,text);
    a.href='#'+id;
    return a;
  }
  function button(text, cls) {
    const b=el('button',cls,text);
    b.type='button';
    return b;
  }
  function more(target,text) {
    const a=anchor(target,'more',text);
    a.append(icon('arrow',16));
    return a;
  }
  function tone(t) {
    return ['good','warn','bad'].includes(t)?t:'neutral';
  }

  // The central keep is an original vector illustration. The surrounding links
  // take their values from the same projection as the accessible status table.
  function keep() {
    const g=svg('svg',{class:'keep',viewBox:'0 0 260 260','aria-hidden':'true'});
    g.innerHTML='<defs><linearGradient id="face" x2="0" y2="1"><stop stop-color="#427b85"/><stop offset="1" stop-color="#1b4456"/></linearGradient>'+
      '<linearGradient id="side" x2="0" y2="1"><stop stop-color="#295561"/><stop offset="1" stop-color="#132b3e"/></linearGradient>'+
      '<linearGradient id="stone" x2=".4" y2="1"><stop stop-color="#a5e0d0"/><stop offset="1" stop-color="#60abac"/></linearGradient>'+
      '<linearGradient id="light" x2="0" y2="1"><stop stop-color="#6cf1c9"/><stop offset="1" stop-color="#439c9b" stop-opacity=".1"/></linearGradient>'+
      '<g id="tower" stroke="#6baeb0" stroke-width=".8" stroke-linejoin="round"><path fill="url(#face)" d="M-17-6 0 2v50L-17 44Z"/>'+
      '<path fill="url(#side)" d="M0 2 17-6v50L0 52Z"/><path d="M-17 35 0 43l17-8M-17 31 0 39l17-8M-17 2 0 10l17-8" fill="none" stroke="#559199"/>'+
      '<path d="M-11 10v9m5-6v9m12-9v9m5-12v9" stroke="#102f42" stroke-width="2.7"/>'+
      '<path fill="#29606e" d="M-20-16 0-6l20-10v11L0 5l-20-10Z"/>'+
      '<path fill="url(#stone)" d="M-20-16 0-26l20 10L0-6Z"/><path fill="#193b50" d="M-13-16 0-22l13 6L0-10Z"/>'+
      '<path d="M-16-17v4m7 0v4m9 0v5m9-9v4m7-8v4" stroke="#183949" stroke-width="4"/></g></defs>'+
      '<g fill="none" stroke="#386677" stroke-width=".9"><path stroke-dasharray="4 5" d="M5 178 130 112l125 66-125 66Z"/>'+
      '<path d="M2 191 130 125l128 66M130 246v9M30 134l99-52 99 52"/></g>'+
      '<path fill="#102c3d" stroke="#448892" d="M19 169 130 115l111 54v13l-111 55-111-55Z"/>'+
      '<path fill="#275967" stroke="#68a4a1" d="M19 169 130 115l111 54-111 55Z"/>'+
      '<path fill="#173b4b" stroke="#6fc6b8" stroke-width=".8" d="M30 169 130 120l100 49-100 49Z"/>'+
      '<g fill="none" stroke="#437880" stroke-width=".7"><path d="M48 160l100 49M68 150l100 49M88 140l100 49M108 130l100 49M48 178l100-49M68 188l100-49M88 198l100-49M108 208l100-49"/></g>'+
      '<path d="M73 132v-26l57-28 57 28v26" stroke="#70aba8" fill="#39606b"/>'+
      '<path d="M130 36V5" stroke="#90d3c2" stroke-width="1.6"/><path fill="#76ebc6" d="M131 6c12-6 18 4 33 0l-6 7 6 6c-12 5-17-5-33 0Z"/>'+
      '<path fill="url(#face)" stroke="#8fc2bd" d="M103 70 130 83v55l-27-12Z"/>'+
      '<path fill="url(#side)" stroke="#75b2b5" d="M130 83l27-13v56l-27 12Z"/>'+
      '<path fill="url(#stone)" d="m99 69 31-40 31 40-31 16Z"/><path fill="#367987" d="m130 29 31 40-31 16Z"/>'+
      '<path d="M98 69 130 85l32-16M103 76l27 14 27-14" fill="none" stroke="#a6e5cf" stroke-width="1.4"/>'+
      '<path d="M112 88v14m9-10v14m18-14v14m9-18v14" stroke="#123041" stroke-width="4"/>'+
      '<use href="#tower" x="71" y="107"/><use href="#tower" x="189" y="107"/>'+
      '<path fill="url(#face)" stroke="#78b1ad" d="M70 118l60 30v47l-60-30Z"/>'+
      '<path fill="url(#side)" stroke="#5b8c97" d="M130 148l60-30v47l-60 30Z"/>'+
      '<path fill="#76bdb4" d="m70 118 7-4 53 26 53-26 7 4-60 30Z"/>'+
      '<path d="M70 128l60 30 60-30M70 155l60 30 60-30" fill="none" stroke="#699c9e"/>'+
      '<path d="M84 121v9m12-3v9m12-3v9m44-9v9m12-15v9m12-15v9" stroke="#20465c" stroke-width="6"/>'+
      '<use href="#tower" x="130" y="141"/>'+
      '<path fill="#112b3b" stroke="#76bcb3" d="M121 190v-20q9-17 18 0v20l-9 5Z"/>'+
      '<path fill="url(#light)" d="m124 192 6 3 6-3v-20q-6-14-12 0Z"/>'+
      '<path fill="#68d3b7" opacity=".8" d="m124 192 6 3 6-3 27 12-12 6Z"/>'+
      '<path fill="none" stroke="#83ddc1" stroke-width="1.6" d="M19 178v4l18 9m204-13v4l-18 9M108 226l22 11 22-11"/>';
    return g;
  }
  if (!window.Sim20) {
    main.textContent='未找到本地演练数据。请保留同目录的 sim.js 后重新打开。';
    return;
  }
  let state=Sim20.read(), view='', draft=null, expanded=new Set(), menuOpen=false;
  const navItems=new Map();
  for (const [i,k] of keys.entries()) {
    if(i===1 || i===5)nav.append(el('div','group',i===1?'数据与执行':'运维管理'));
    const a=anchor(k,'nav-link');
    a.append(icon(k,20),el('span','',names[i]));
    navItems.set(k,a);
    nav.append(a);
  }
  function setMenu(open, restore=true) {
    menuOpen=open && compact.matches;
    rail.classList.toggle('open',menuOpen);
    rail.inert=compact.matches && !menuOpen;
    by('surface').inert=menuOpen;
    by('shade').hidden=!menuOpen;
    by('menu').setAttribute('aria-expanded',String(menuOpen));
    document.body.classList.toggle('menu-open',menuOpen);
    if (menuOpen) {
      rail.setAttribute('role','dialog');
      rail.setAttribute('aria-modal','true');
      navItems.get(view).focus();
    } else {
      rail.removeAttribute('role');
      rail.removeAttribute('aria-modal');
      if (restore && compact.matches) by('menu').focus();
    }
  }
  by('menu').onclick=()=>setMenu(true);
  by('closeNav').onclick=by('shade').onclick=()=>setMenu(false);
  by('skip').onclick=e=>{e.preventDefault();main.focus();};
  compact.addEventListener('change',()=>setMenu(false,false));
  document.addEventListener('keydown',e=>{
    if (!menuOpen) return;
    if(e.key==='Escape'){e.preventDefault();setMenu(false);}
    if(e.key==='Tab') {
      const range=[by('closeNav'),...navItems.values()];
      const i=range.indexOf(document.activeElement);
      if(i===-1 || (e.shiftKey && i===0) || (!e.shiftKey && i===range.length-1)) {
        e.preventDefault();
        range[e.shiftKey?range.length-1:0].focus();
      }
    }
  });
  function metrics(items, cls='') {
    const list=el('dl','metrics '+cls);
    items.forEach((m,i)=>{
      const cell=el('div','measure '+tone(m.tone));
      const dt=el('dt','',m.label);
      const dd=el('dd',m.value.length>10?'long-value':'',m.value);
      if(view==='overview' && cls==='top') {
        dt.prepend(icon(['access','jobs','models','monitor'][i],17));
        const count=m.value.match(/^(\d+)\s*\/\s*(\d+)$/);
        if(count && Number(count[2])<=10) {
          const meter=el('span','mini');
          meter.setAttribute('aria-hidden','true');
          for(let j=0;j<Number(count[2]);j++)meter.append(el('i',j<Number(count[1])?'filled':''));
          dd.append(meter);
        }
      }
      cell.append(dt,dd);
      if (m.detail)cell.append(el('dd','detail',m.detail));
      list.append(cell);
    });
    return list;
  }
  function table(t) {
    const grid=el('table','evidence');
    if(t.caption) grid.append(el('caption','',t.caption));
    const head=grid.createTHead().insertRow();
    t.columns.forEach(c=>{
      const th=el('th','',c);th.scope='col';head.append(th);
    });
    const body=grid.createTBody();
    for(const cells of t.rows) {
      const tr=body.insertRow();
      cells.forEach((text,i)=>{
        const td=el(i?'td':'th');
        if (!i) td.scope='row';
        const key=el('span','cell-key',t.columns[i]);
        key.setAttribute('aria-hidden','true');
        td.append(key, el('span','cell-data',text));
        tr.append(td);
      });
    }
    if(!t.rows.length){
      const cell=body.insertRow().insertCell();
      cell.colSpan=t.columns.length;
      cell.textContent='本轮暂无记录';
    }
    return grid;
  }
  function shell(s, cls='') {
    const block=el('section','panel '+cls);
    block.dataset.section=s.id;
    const title=el('h2','',s.title);
    title.id='sec-'+s.id;
    title.tabIndex=-1;
    block.setAttribute('aria-labelledby',title.id);
    block.append(title);
    return block;
  }
  function board(s) {
    const pane=shell(s,'board');
    const diag=el('div','diagram');
    const cluster=el('div','castle');
    cluster.append(keep());
    const list=s.metrics || s.table.rows.map(row=>({label:row[0],value:row[1],detail:row[2]}));
    const data=new Map(s.links.map((l,i)=>[l.view,list[i]]));
    const cables=svg('svg',{class:'cables',viewBox:'0 0 600 280',preserveAspectRatio:'none','aria-hidden':'true'});
    for(const [j,group] of [['data','access','release'],['jobs','models','monitor','capacity']].entries()){
      const wing=el('div','wing wing-'+j);
      group.forEach((id,i)=>{
        const m=data.get(id);
        const link=anchor(id,'station '+tone(m.tone));
        const info=el('span','point');
        info.append(el('span','name',m.label),el('strong','',m.value));
        const pict=el('span','badge');
        pict.append(icon(id,19));
        link.append(pict,info,icon('angle',15));
        const desc=m.detail || '';
        link.title=desc;
        link.setAttribute('aria-label',[m.label,m.value,desc].join('，'));
        wing.append(link);
        const y=(i+.5)*280/group.length, end=162+(i-(group.length-1)/2)*21;
        const pivot=207+(group.length-Math.abs(group.length-1-i*2))*5;
        const line=svg('g',{transform:j?'translate(600,0) scale(-1,1)':'translate(0,0)'});
        line.append(svg('path',{d:'M159 '+y+' H'+pivot+' L260 '+end+' H287',fill:'none',stroke:'#437480','stroke-width':1.5}));
        line.append(svg('circle',{cx:pivot,cy:y,r:3.1,class:tone(m.tone)}));
        cables.append(line);
      });
      diag.append(wing);
    }
    diag.prepend(cables,cluster);
    pane.append(diag);
    const details=el('details','equivalent');
    const summary=el('summary','');
    summary.append(icon('list',17),document.createTextNode('查看状态表'));
    details.open=expanded.has(s.id);
    details.ontoggle=()=>{if(details.isConnected)details.open?expanded.add(s.id):expanded.delete(s.id);};
    details.append(summary,table(s.table));
    pane.append(details);
    return pane;
  }
  function guide(s) {
    const block=shell(s,'guide');
    const guides=[
      ['data','复盘与授权','进入录像后逐层返回，撤销许可并重查。'],
      ['models','超时与核账','模拟发出后失联，在任务页接管，再核对原账。'],
      ['release','发布与恢复','让缺少索引的发布失败，补齐后再试。']
    ];
    const steps=el('ol','guides');
    guides.forEach(([id,title,text],i)=>{
      const row=el('li'), a=anchor(id,'step');
      const detail=el('span','guide-text');
      detail.append(el('strong','',title),el('span','',text));
      a.append(el('span','ordinal','0'+(i+1)),detail,icon('arrow',17));
      row.append(a);steps.append(row);
    });
    block.append(steps);
    if(s.note) {
      const note=el('details','fine');
      note.append(el('summary','','操作说明'),el('p','',s.note));
      block.append(note);
    }
    return block;
  }
  function route(s) {
    const ol=el('ol','route');
    ol.setAttribute('aria-label','回程路径');
    s.path.forEach((name,i)=>{
      const li=el('li',i===s.index?'now':i<s.index?'past':'');
      if(i===s.index)li.setAttribute('aria-current','step');
      const number=el('span','step-n');
      if(i<s.index)number.append(icon('check',13));
      else number.textContent=String(i+1);
      li.append(number,el('span','',name));
      ol.append(li);
    });
    return ol;
  }
  function curve(points) {
    const fig=el('figure','curve');
    fig.append(el('figcaption','','导入积压 · 件'));
    const plot=svg('svg',{viewBox:'0 0 360 164',width:'100%',role:'img','aria-label':'时刻与积压。'+points.map(p=>p.seconds+' 秒时 '+p.queue+' 件').join('，')});
    const max=Math.ceil(Math.max(...points.map(p=>p.queue),1));
    const start=max>=1000?64:42;
    const x=t=>start+t*(338-start)/900,y=n=>124-n*106/max;
    const fmt=v=>String(Number(v.toFixed(4)));
    [0,max/2,max].forEach(n=>{
      plot.append(svg('path',{d:'M'+start+' '+y(n)+'H338',stroke:'#cedcdd','stroke-dasharray':'4 3'}));
      plot.append(svg('text',{x:start-6,y:y(n)+4,'text-anchor':'end'},fmt(n)));
    });
    for(const t of [0,300,600,900]) {
      plot.append(svg('text',{x:x(t),y:148,'text-anchor':'middle'},t+'s'));
      if(t===300)plot.append(svg('line',{x1:x(t),x2:x(t),y1:12,y2:124,stroke:'#849a9c','stroke-dasharray':'4 3'}));
    }
    const line=points.map(p=>x(p.seconds)+','+y(p.queue)).join(' ');
    plot.append(svg('polygon',{points:start+',124 '+line+' '+x(points.at(-1).seconds)+',124',fill:'#d9f4eb'}));
    plot.append(svg('polyline',{points:line,fill:'none',stroke:'#006457','stroke-width':2.5}));
    for(const p of points)plot.append(svg('circle',{cx:x(p.seconds),cy:y(p.queue),r:3.5,fill:'#006457'}));
    fig.append(plot,el('p','note',points.map(p=>fmt(p.seconds)+' 秒 · '+fmt(p.queue)+' 件').join('　')));
    return fig;
  }
  function actions(actions) {
    const box=el('div','actions');
    let primary=false;
    for(const a of actions) {
      const act=el('div','option');
      const heavy=!primary&&!a.disabledReason&&!a.secondary;
      const b=button(a.label,'action '+tone(a.tone)+(heavy?' primary':''));
      if(heavy)primary=true;
      b.dataset.action=a.id;
      b.disabled=!!a.disabledReason;
      if(a.id==='capacity.apply')b.type='submit';
      act.append(b);
      if(b.disabled) {
        const desc=el('span','why',a.disabledReason);
        desc.id='why-'+a.id;
        b.setAttribute('aria-describedby',desc.id);
        act.append(desc);
      }
      box.append(act);
    }
    return box;
  }
  function formOf(s) {
    const f=el('form','form');
    f.noValidate=true;
    const fields=el('div','fields');
    for(const field of s.fields) {
      const l=el('label','field');
      const wrap=el('span','input-wrap');
      const control=el(field.type==='select'?'select':'input');
      if(field.type==='select') {
        for(const opt of field.options) control.add(new Option(opt.label,opt.value));
      } else {
        control.type='text';
        control.inputMode='numeric';
        control.autocomplete='off';
        control.spellcheck=false;
        control.readOnly=!!field.readOnly;
      }
      control.dataset.field=field.id;
      control.name=field.id;
      control.value=draft?.[field.id] ?? field.value;
      wrap.append(control);
      if(field.unit)wrap.append(el('span','unit',field.unit));
      l.append(el('span','field-head',field.label),wrap);
      fields.append(l);
    }
    const hint=el('p','dirty');
    f.append(fields,hint,actions(s.actions));
    function describe() {
      const needsLoad=f.elements.profile.value!==s.fields.find(field=>field.id==='profile').value;
      f.querySelector('[data-action="capacity.load"]').classList.toggle('primary',needsLoad);
      f.querySelector('[data-action="capacity.apply"]').classList.toggle('primary',!needsLoad);
      hint.textContent=draft?'草稿未应用，结果仍为上次有效值。载入档位会替换草稿。':'载入档位会替换当前参数。';
      hint.classList.toggle('pending',!!draft);
    }
    describe();
    f.oninput=f.onchange=()=>{
      for(const item of f.querySelectorAll('[aria-invalid]')) {
        item.removeAttribute('aria-invalid');
        item.removeAttribute('aria-errormessage');
      }
      draft=Object.fromEntries(new FormData(f));describe();
      feedback.replaceChildren();feedback.dataset.code='';
    };
    f.onsubmit=e=>{e.preventDefault();run('capacity.apply');};
    return f;
  }
  function section(s) {
    if(s.id==='overview.map')return board(s);
    if(s.id==='overview.guide')return guide(s);
    const block=shell(s);
    if(s.metrics?.length)block.append(metrics(s.metrics,'sub'));
    if(s.path)block.append(route(s));
    if(s.note)block.append(el('p','note',s.note));
    if(s.fields)block.append(formOf(s));
    else if(s.actions?.length)block.append(actions(s.actions));
    if(s.curve?.length)block.append(curve(s.curve));
    if(s.table)block.append(table(s.table));
    if(s.links?.length) {
      const links=el('div','jumps');
      for(const l of s.links)links.append(more(l.view,l.label));
      block.append(links);
    }
    return block;
  }
  function events() {
    const block=el('aside','panel journal');
    const heading=el('div','row');
    const title=el('h2','','本轮记录');
    title.prepend(icon('clock',20));
    heading.append(title, more('monitor','查看监控'));
    block.append(heading);
    if (!state.events.length) {
      block.append(el('p','note','完成一次操作后，可在这里核对结果。'));
      return block;
    }
    const log=el('ol','timeline');
    for(const e of state.events.slice(-5).reverse()){
      const li=el('li','entry '+tone(e.tone));
      const name=el('div','row');
      name.append(anchor(e.view,'event-view',label(e.view)),el('span','seq','№ '+e.n));
      li.append(name,el('p','',e.message),el('code','',e.code));
      log.append(li);
    }
    block.append(log);
    return block;
  }
  function budget(ms) {
    const numbers=ms.slice(1).map(m=>Number(m.value.split(' ')[0]));
    if(numbers.length!==3 || numbers.some(x=>!Number.isFinite(x)||x<0) || numbers.reduce((a,b)=>a+b,0)!==600) return;
    const panel=el('div','panel balance');
    panel.append(el('h2','','M1 预算分布'));
    const plot=svg('svg',{viewBox:'0 0 270 16',width:'100%','aria-hidden':'true'});
    let left=0;
    numbers.forEach((value,i)=>{
      const w=270*value/600;
      plot.append(svg('rect',{x:left,y:0,width:w,height:16,fill:['#bf7623','#455f79','#007963'][i]}));
      left+=w;
    });
    panel.append(plot);
    ms.slice(1).forEach((m,i)=>{
      const r=el('div','budget-row seg'+i);
      r.append(el('span','',m.label),el('strong','',m.value));
      panel.append(r);
    });
    return panel;
  }
  function render() {
    const v=state.views[view];
    document.title=v.title+' · 帝国学院';
    main.dataset.view=view;
    main.dataset.revision=state.revision;
    by('where').textContent=label(view);
    for(const [id,a] of navItems) {
      if(id===view)a.setAttribute('aria-current','page');
      else a.removeAttribute('aria-current');
    }
    const title=el('div','intro');
    const heading=el('h1','',v.title);
    heading.tabIndex=-1;
    title.append(heading,el('p','',v.lead));
    const grid=el('div','work');
    const stack=el('div','stack');
    const aside=el('div','side');
    const summary=metrics(v.metrics,'top');
    for(const s of v.sections) {
      const part=section(s);
      if(s.id==='overview.guide') aside.append(part);
      else stack.append(part);
    }
    if(view==='models'||view==='jobs') {
      const money=budget(state.views.models.metrics);
      if(money)aside.append(money);
    }
    if(view!=='overview' && view!=='monitor')aside.append(events());
    grid.append(stack);
    if(aside.children.length)grid.append(aside);
    else grid.classList.add('single');
    main.replaceChildren(title,summary,grid);
    if(view==='overview')main.append(events());
  }
  function clearFocusInfo() {
    feedback.replaceChildren();
    feedback.dataset.code='';
    feedback.className='';
  }
  function inform(success,code,message) {
    feedback.className=success?'ok':'error';
    feedback.dataset.code=code;
    const close=button('','dismiss');
    close.setAttribute('aria-label','关闭提示');
    close.append(icon('cross'));
    close.onclick=()=>{
      clearFocusInfo();
      main.focus({preventScroll:true});
    };
    feedback.replaceChildren(icon(success?'check':'alert',19),el('span','',message),close);
  }
  function go(force=false) {
    const target=location.hash.substring(1);
    const dest=keys.includes(target)?target:'overview';
    if(dest===view&&!force)return;
    if(menuOpen)setMenu(false,false);
    view=dest;
    clearFocusInfo();
    state=Sim20.read();
    render();
    window.scrollTo(0,0);
    main.querySelector('h1').focus({preventScroll:true});
  }
  function reset() {
    main.replaceChildren();
    clearFocusInfo();
    expanded.clear();
    draft=null;
    Sim20.reset();
    history.replaceState(null,'','#overview');
    go(true);
    inform(true,'reset','本轮已重置，参数和状态已恢复初值。');
  }
  function run(id) {
    if(id==='reset'){reset();return;}
    const s=state.views[view].sections.find(s=>s.actions?.some(a=>a.id===id));
    const a=s?.actions.find(a=>a.id===id);
    if(!a||a.disabledReason)return;
    let payload=a.params??{};
    if(s.fields) {
      const values=Object.fromEntries(new FormData(main.querySelector('form')));
      payload=id==='capacity.load'?{profile:values.profile}:values;
    }
    const was=main.querySelector('[data-action="'+id+'"]');
    const y=was?.getBoundingClientRect().top;
    clearFocusInfo();
    if(id.startsWith('access.'))main.replaceChildren();
    const result=Sim20.dispatch(id,payload);
    state=result.state;
    if(result.ok&&s.fields)draft=null;
    render();
    inform(result.ok,result.code,result.message);
    const root=main.querySelector('[data-section="'+s.id+'"]');
    const again=root?.querySelector('[data-action="'+id+'"]');
    let target=again && !again.disabled ? again : root?.querySelector('.primary') || root?.querySelector('button:not(:disabled),a');
    if(s.fields && !result.ok && s.fields.some(field=>field.id===result.code)) {
      target=root.querySelector('[data-field="'+result.code+'"]');
      target.setAttribute('aria-invalid','true');
      target.setAttribute('aria-errormessage','feedback');
    }
    if(!target)target=root?.querySelector('h2')||main;
    if(y!=null && again && window.scrollY>0)window.scrollBy(0,again.getBoundingClientRect().top-y);
    target.focus({preventScroll:true});
    const r=target.getBoundingClientRect();
    if(r.top<feedback.getBoundingClientRect().bottom+6 || r.bottom>innerHeight-6)target.scrollIntoView({block:'center'});
  }
  document.addEventListener('click',e=>{
    const b=e.target.closest('button[data-action]');
    if(b && !b.disabled && b.type!=='submit') {run(b.dataset.action);return;}
    const a=e.target.closest('a[href^="#"]');
    if(!a||!keys.includes(a.hash.substring(1))||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
    e.preventDefault();
    if(location.hash!==a.hash)history.pushState(null,'',a.hash);
    go(true);
  });
  window.addEventListener('hashchange',()=>go());
  window.addEventListener('pageshow',e=>{if(e.persisted)reset();});
  setMenu(false,false);
  go(true);
})();
