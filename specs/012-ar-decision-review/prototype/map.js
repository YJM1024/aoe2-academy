// T017 · one local, synthetic teaching board. No storage or requests.
(() => {
  'use strict';
  const same = (a, b) => a && b && a[0] === b[0] && a[1] === b[1];
  const coord = cell => '(' + cell.join(',') + ')';
  const contains = (cells, cell) => cells.some(c => same(c, cell));
  const range = n => Array.from({length:n}, (_, i) => i);
  const clamp = (n, max) => Math.min(max, Math.max(n, 0));
  const status = {pass:'可试', fail:'失败', unknown:'未知'};
  const layerNames = {sites:'假设点', origin:'原局指令', path:'路线', area:'作用域', reachable:'按时可建'};
  const icons = {
    blocked: '<path fill="#11242b" d="M2 43 17 14l5 5L30 5l18 36-5 4-24 1z"/><path fill="#94aaa9" d="m4 40 13-23 6 13 7-22 15 31-16 3-16-3z"/><path fill="#405962" d="m17 17 6 14-5 7-3-9zm13-9 15 31-12-2-1-8-4-4zM13 39l8-12 1 5 6-7-3 12-4 5z"/><path fill="#e3e6d6" d="m30 8 5 11-5-3-3 5-2-3zm-13 9 4 8-4-2-5 3z"/><path fill="none" stroke="#263b41" d="m4 41 10-4 5 6 9-4 10 2 6-3"/>',
    jobs: '<path fill="#222e2d" stroke="#f8cc80" stroke-width="1.6" d="M25 3 47 25 25 47 3 25z"/><path fill="#72512b" d="M25 7 43 25 25 43 7 25z"/><path fill="none" stroke="#ffdf92" stroke-width="3.2" d="m16 17 17 17m-16 0 17-17"/><path fill="#ffe6aa" d="M14 24q0-11 10-10zm14-11q8 1 9 9l-6-2z"/><path fill="#ffdf92" d="m15 35 5-7 3 3-5 6zm17-5 3 3-2 2-3-3z"/>',
    crew: '<path fill="#391a20" stroke="#ffc4a5" stroke-width="1.2" d="M6 8 25 3l19 5-1 19q-2 10-18 20Q9 37 7 27z"/><path fill="#c04d44" d="m9 10 16-4 16 4-1 17q-1 7-15 16Q11 34 10 27z"/><path fill="#912f35" d="M25 6l16 4-1 17q-1 7-15 16z"/><path fill="#fff0ce" d="M13 23h2q1-8 7-9l1 6h4l1-6q6 1 7 9h2v2H13zm11-11h2v7h-2zm-5 15q0 7 6 9 6-2 6-9z"/>',
    flag: '<path fill="#ffe3a6" d="M9 45V6h3v39z"/><path fill="#f6705e" stroke="#ffe3a6" stroke-width="2" d="M11 8q8-4 15 0t15 0l-3 16q-7 4-14 0t-13 0z"/>',
    site: '<path fill="currentColor" d="M8 5h7v6h6V5h8v6h6V5h7v11l-5 5 3 22H10l3-22-5-5z"/><path stroke="#173435" stroke-width="2" d="M12 19h26"/>'
  };
  const symbol = (name, cls='') => '<svg aria-hidden="true" class="fm-icon '+cls+'" viewBox="0 0 50 50">'+icons[name]+'</svg>';

  // Decorative border engraving. All motifs are independent of the case data.
  function paper() {
    const lines = range(15).map(i => '<path transform="translate('+(-i*8)+' '+(-i*6)+')" d="M-10 275C104 277 129 222 118 163S186 61 239 89 407 183 456 58Q493-32 571-29"/>').join('');
    return '<svg class="fm-paper" aria-hidden="true" viewBox="0 0 900 700" preserveAspectRatio="none">'
      + '<defs><pattern id="fm-grain" width="71" height="79" patternUnits="userSpaceOnUse">'
      + '<path stroke="#c8f2d8" stroke-opacity=".09" d="M7 4h1m8 19h2m43 6h1M26 9h1M38 61h1m22 7h1M12 74h1m33-47h2M20 51h2"/>'
      + '<path stroke="#091f22" stroke-opacity=".2" d="M44 4h2M4 31h1m29 9h1m6-4h1M12 68h1M56 53h1M43 72h2M11 50h1"/></pattern>'
      + '<g id="fm-coast">'+lines+'</g></defs><path fill="url(#fm-grain)" d="M0 0H900V700H0z"/>'
      + '<g stroke="#aac9ad" stroke-opacity=".15" stroke-width="1.4" fill="none"><use href="#fm-coast"/>'
      + '<use href="#fm-coast" transform="translate(900 700) rotate(180)"/>'
      + '<use href="#fm-coast" transform="translate(0 700) scale(.66 -.76)"/>'
      + '<use href="#fm-coast" transform="translate(900 0) scale(-.72 .92)"/></g></svg>';
  }

  function mount(container, props) {
    const {grid,crew,selected,sites=[],origin,active,path=[],area=[],reachable=[],mode,onPick,onSelect,onView} = props;
    const [w,h] = grid.size;
    const inside = c => c && c.length === 2 && c.every(Number.isInteger) && c[0]>=0 && c[0]<w && c[1]>=0 && c[1]<h;
    const all = range(w*h).map(i=>[i%w,Math.floor(i/w)]);
    const review = mode === 'compare' || mode === 'move';
    const moving = mode === 'move';
    const saved = props.view || {};
    const view = {
      zoom:saved.zoom || 1, cx:saved.cx ?? w/2, cy:saved.cy ?? h/2,
      text:!!saved.text, cursor:inside(saved.cursor) ? saved.cursor : [0,0],
      layers:{sites:true, origin:true, path:true, area:true, reachable:true, ...saved.layers}
    };
    const vis = key => review && view.layers[key];
    const activeSite = review ? sites.find(s=>s.id === active) : null;
    const topSites = cell => vis('sites') ? sites.filter(s=>same(s.cell,cell)).sort((a,b)=>(b===activeSite)-(a===activeSite)) : [];
    const kind = cell => same(crew.cell,cell) ? 'crew' : contains(grid.blocked,cell) ? 'blocked' : contains(grid.jobs,cell) ? 'jobs' : null;
    const label = cell => ({crew:'工人起点',blocked:'阻挡',jobs:'作业点'})[kind(cell)] || '通行格';
    const name = site => site.id+' · '+(status[site.status]||'未知');
    const isPath = c => vis('path') && contains(path,c);
    const isArea = c => vis('area') && contains(area,c);
    const canBuild = c => vis('reachable') && contains(reachable,c);
    const isOrigin = c => vis('origin') && same(origin,c);
    function describe(c) {
      return [label(c)+' '+coord(c), same(c,selected) && '本人落点', isOrigin(c) && '原局指令',
        ...topSites(c).map(s=>'假设 '+name(s)), isPath(c) && '示意路线第 '+path.findIndex(v=>same(v,c))+' 步',
        isArea(c) && '作用域内', canBuild(c) && '按时可建'].filter(Boolean).join('，');
    }

    const root = document.createElement('div');
    root.className = 'field';
    container.replaceChildren(root);
    const find = sel => root.querySelector(sel);
    const cellEl = c => find('[data-cell="'+c+'"]');
    const save = () => onView?.({...view, layers:{...view.layers}, cursor:view.cursor.slice()});
    const announce = s => { find('.fm-live').textContent=s; };
    let panMode=false, drag=null;

    function marker(c) {
      const thing = kind(c);
      const here = topSites(c);
      const site = here[0];
      const current = site === activeSite;
      const pts = vis('path') && path.length>1 ? path.map(v=>[v[0]-c[0]+.5, v[1]-c[1]+.5].join(',')).join(' ') : '';
      const code = site ? String(site.id).replace(/[^0-9A-Za-z]/g,'') : '';
      const flag = isOrigin(c) ? symbol('flag','fm-flag') : '';
      const ghost = !site ? '' : '<span class="fm-site '+(current?'fm-current ':'')+(site.status==='pass'?'':site.status==='fail'?'fm-fail':'fm-unknown')+'">'
        +symbol('site','fm-tower')+'<b>'+code+'</b>'
        +(here.length>1?'<i>×'+here.length+'</i>':'')+'</span>';
      return '<span aria-hidden="true" class="fm-marks">'
        +(isArea(c)?'<span class="fm-area"></span>':'')
        +(isPath(c)&&pts?'<svg class="fm-path" viewBox="0 0 1 1"><polyline points="'+pts+'"/><circle cx=".5" cy=".5" r=".064"/></svg>':'')
        +(thing ? symbol(thing,'fm-'+thing) : '')
        +ghost+flag+(canBuild(c)?'<i class="fm-tick"></i>':'')
        +(same(c,selected)?'<span class="fm-choice"></span>':'')+'</span>';
    }
    function cellButton(c) {
      const text = describe(c);
      const site = topSites(c)[0];
      const picked = !!same(c,selected) || !!site && site===activeSite;
      const attrs = 'type="button" data-cell="'+c+'" tabindex="'+(same(view.cursor,c)?0:-1)+'"'
        +' aria-label="'+text+'"'+(picked?' aria-current="true"':'')
        +(moving && site && site===activeSite ? ' data-handle="true"':'');
      return '<button '+attrs+'>'+ (view.text?text:marker(c)) +'</button>';
    }
    function plot() {
      const xlabels = range(w).map(i=>'<span>'+i+'</span>').join('');
      const ylabels = range(h).map(i=>'<span>'+i+'</span>').join('');
      const board = range(h).map(y=>'<div role="row">'+range(w).map(x=>'<div role="gridcell">'+cellButton([x,y])+'</div>').join('')+'</div>').join('');
      return '<div class="fm-board"><span class="fm-axis" aria-hidden="true">x→<br>y↓</span>'
        +'<div class="fm-x" aria-hidden="true"><div>'+xlabels+'</div></div><div class="fm-y" aria-hidden="true"><div>'+ylabels+'</div></div>'
        +'<div class="field-frame"><div class="field-plane" role="grid" aria-label="红方教学格图，横向为 x，纵向为 y" aria-describedby="fm-help">'
        +paper()+board+'</div></div></div>';
    }
    function list() {
      const [ms,group] = props.originAt || [];
      const time = Number.isFinite(ms) ? String(Math.floor(ms/60000)).padStart(2,'0')+':'+String(Math.floor(ms/1000)%60).padStart(2,'0') : '';
      const order = origin && vis('origin') && time ? '原局指令取自 '+time+' 第 '+group+' 组 t.order。' : '';
      const why = review ? order+'假设及其路线、作用域与可建格按教学规则计算。' : '';
      return '<div class="fm-list"><p>主镜 · 红方 12:04 第 1 组，起点见 t.crew，地形见 t.grid。'+why+'</p>'
        +'<div class="fm-scroll" role="group" aria-label="按行列出全部地格" aria-describedby="fm-help">'+all.map(cellButton).join('')+'</div></div>';
    }
    const toggle = (key, text, pressed) => '<button type="button" data-map="'+key+'" aria-pressed="'+pressed+'">'+text+'</button>';
    function toolbar() {
      return '<div class="fm-top">'
        +(!view.text ? '<button type="button" data-map="out" aria-label="缩小">−</button><strong>'+view.zoom+'×</strong>'
          +'<button type="button" data-map="in" aria-label="放大">+</button><button type="button" data-map="reset">复位</button>'
          +toggle('pan','平移',panMode) : '<strong>坐标表</strong>')
        +toggle('text','文字版',view.text)+'</div>';
    }
    function legend() {
      const items = [['crew','工人起点'],['jobs','作业点'],['blocked','阻挡']];
      const base = items.map(([k,v])=>'<span>'+symbol(k)+v+'</span>').join('');
      const tools = Object.keys(layerNames).filter(k=>k!=='origin'||origin).map(k=>
        '<button type="button" data-layer="'+k+'" aria-pressed="'+vis(k)+'">'
        +(k==='origin'?symbol('flag'):'<i class="fm-key-'+k+'" aria-hidden="true"></i>')+layerNames[k]+'</button>').join('');
      return '<div class="fm-legend">'+base+(selected?'<span><i class="fm-sample" aria-hidden="true"></i>本人落点</span>':'')+'</div>'
        +(review ? '<div class="fm-layers" role="group" aria-label="图层显示">'+tools+'</div>' : '');
    }
    function render(focusSel) {
      cancelDrag();
      root.innerHTML=toolbar()+(view.text?list():plot())+legend()
        +'<div class="fm-readout" aria-hidden="true"></div><div class="fm-live sr-only" role="status"></div>'
        +'<p id="fm-help">方向键移焦，Home / End 到首末格，回车或空格'+(mode==='pick'?'选格':moving?'落下副本':review?'查看假设':'查格')+'。'
        +(view.text?'Esc 返回格图。':'拖图可平移，触屏先开「平移」。'+(moving && vis('sites')?'也可拖动当前编号，Esc 取消。':''))+'</p>';
      if (!view.text) camera();
      else {
        // Preserve the visible row on remount without scrolling the page.
        const box=find('.fm-scroll');
        box.scrollTop=Math.max(0,cellEl(view.cursor).getBoundingClientRect().top-box.getBoundingClientRect().top-box.clientHeight/2);
      }
      readout(null);
      if (focusSel) find(focusSel)?.focus({preventScroll:true});
    }


    // The world and both axes share the same transform. Hit-test in the clipped
    // viewport, including the left/top edge and excluding the right/bottom edge.
    function camera() {
      const {zoom,cx,cy} = view;
      root.style.setProperty('--fm-w',w);
      root.style.setProperty('--fm-h',h);
      root.style.setProperty('--fm-scale',zoom);
      root.style.setProperty('--fm-left', (50 - 100*cx*zoom/w)+'%');
      root.style.setProperty('--fm-top', (50 - 100*cy*zoom/h)+'%');
      root.classList.toggle('fm-pan',panMode);
      find('[data-map="out"]').setAttribute('aria-disabled',zoom===1);
      find('[data-map="in"]').setAttribute('aria-disabled',zoom===3);
      find('.fm-top strong').textContent=zoom+'×';
    }
    function toCell(e) {
      const frame = find('.field-frame').getBoundingClientRect();
      if (e.clientX<frame.left || e.clientY<frame.top || e.clientX>=frame.right || e.clientY>=frame.bottom) return null;
      const b = find('.field-plane').getBoundingClientRect();
      const c = [Math.floor((e.clientX-b.left)*w/b.width),Math.floor((e.clientY-b.top)*h/b.height)];
      return inside(c) ? c : null;
    }
    function readout(c) {
      let text = c ? describe(c) : '';
      if (!text && !view.text && panMode) text = '拖动画面平移，再按「平移」退出。';
      if (!text && moving) text = '移动副本 · 点格定位';
      if (!text && selected) text = describe(selected);
      if (!text && activeSite && vis('sites')) text = describe(activeSite.cell);
      if (!text) text = ({pick:'点格标记自己的落点',move:'点格移动副本',compare:'选择编号查看假设',read:'点格查看坐标'})[mode];
      find('.fm-readout').textContent = text;
    }
    function setCursor(c) {
      cellEl(view.cursor).tabIndex=-1;
      view.cursor=c;
      cellEl(c).tabIndex=0;
    }
    function within(c) {
      return Math.abs(c[0]+.5-view.cx) < w/(2*view.zoom) && Math.abs(c[1]+.5-view.cy) < h/(2*view.zoom);
    }
    function visibleCursor() {
      if (!within(view.cursor)) setCursor([Math.min(w-1,Math.floor(view.cx)),Math.min(h-1,Math.floor(view.cy))]);
    }
    function relocate(c) {
      if (!view.text && !within(c)) {
        view.cx = c[0]+.5;
        view.cy = c[1]+.5;
        camera();
      }
      setCursor(c);
      const button=cellEl(c);
      button.focus({preventScroll:true});
      button.scrollIntoView({block:'nearest',inline:'nearest'});
      save();
    }
    function choose(c) {
      if (!inside(c) || !root.isConnected) return;
      setCursor(c);
      readout(c);
      save();
      if (mode==='pick'||moving) onPick(c);
      else {
        const site=topSites(c)[0];
        if (site) onSelect(site.id);
        else announce(describe(c));
      }
    }
    function zoomBy(delta, anchor) {
      const before=view.zoom;
      view.zoom=clamp(before+delta-1,2)+1;
      if (anchor) {
        view.cx=clamp(anchor[0]+.5-(anchor[0]+.5-view.cx)*before/view.zoom,w);
        view.cy=clamp(anchor[1]+.5-(anchor[1]+.5-view.cy)*before/view.zoom,h);
      }
      camera();
      visibleCursor();
      save();
      announce('缩放 '+view.zoom+' 倍');
    }
    function tool(key) {
      cancelDrag();
      const focus='[data-map="'+key+'"]';
      if (key==='in' || key==='out') return zoomBy(key==='in'?1:-1);
      if (key==='reset') {
        Object.assign(view,{zoom:1, cx:w/2, cy:h/2});
        panMode=false;
        find('[data-map="pan"]').setAttribute('aria-pressed','false');
        camera();
        announce('恢复全图');
      }
      if (key==='pan') {
        panMode=!panMode;
        find(focus).setAttribute('aria-pressed',panMode);
        camera();
      }
      if (key==='text') {
        view.text=!view.text;
        panMode=false;
        if (!view.text) visibleCursor();
        render(focus);
      }
      readout(null);
      save();
    }
    root.addEventListener('click', e=>{
      const button=e.target.closest('button');
      if (!button || !root.contains(button)) return;
      const {map,layer,cell}=button.dataset;
      if (map) return tool(map);
      if (layer) {
        view.layers[layer]=!view.layers[layer];
        render('[data-layer="'+layer+'"]');
        save();
      }
      // Native keyboard / AT invocation and the text list. Pointer confirmation
      // on the map goes through the matching press and release below.
      if (cell && (e.detail===0 || view.text)) choose(cell.split(',').map(Number));
    });
    root.addEventListener('keydown', e=>{
      if (drag || e.altKey || e.metaKey || e.ctrlKey || e.isComposing) return;
      if (e.key==='Escape' && (view.text || panMode)) {
        e.preventDefault();
        e.stopPropagation();
        return tool(view.text?'text':'pan');
      }
      const c=e.target.dataset.cell;
      if (!c) return;
      const [x,y]=c.split(',').map(Number);
      const next={ArrowLeft:[x-1,y],ArrowRight:[x+1,y],ArrowUp:[x,y-1],ArrowDown:[x,y+1],Home:[0,0],End:[w-1,h-1]}[e.key];
      if (next) {
        e.preventDefault();
        if (inside(next)) relocate(next);
      }
      if (!view.text && ['+','=','-'].includes(e.key)) {
        e.preventDefault();
        zoomBy(e.key==='-'?-1:1,[x,y]);
      }
    });
    root.addEventListener('focusin',e=>{
      if (e.target.dataset.cell) readout(e.target.dataset.cell.split(',').map(Number));
    });
    root.addEventListener('pointerover',e=>{
      if (!drag && e.pointerType==='mouse' && matchMedia('(hover:hover)').matches && e.target.dataset.cell) readout(e.target.dataset.cell.split(',').map(Number));
    });
    root.addEventListener('pointerleave',()=>{if (!drag) readout(null);});
    root.addEventListener('wheel',e=>{
      if (view.text || drag || !e.shiftKey || e.ctrlKey || e.metaKey || !toCell(e)) return;
      e.preventDefault();
      const b=find('.field-plane').getBoundingClientRect();
      const anchor=[(e.clientX-b.left)*w/b.width-.5, (e.clientY-b.top)*h/b.height-.5];
      zoomBy(-Math.sign(e.deltaY || e.deltaX),anchor);
    },{passive:false});

    function finish() {
      const d=drag;
      drag=null;
      d.listeners.abort();
      d.removed.disconnect();
      if (d.frame.hasPointerCapture(d.id)) d.frame.releasePointerCapture(d.id);
      root.classList.remove('fm-dragging');
      find('.fm-preview')?.classList.remove('fm-preview');
      return d;
    }
    function cancelDrag() {
      if (!drag) return;
      const d=finish();
      if (!root.isConnected) return;
      if (d.pan) {
        view.cx=d.cx;
        view.cy=d.cy;
        camera();
      }
      readout(null);
    }
    function motion(e) {
      const d=drag;
      if (!d || d.id!==e.pointerId) return;
      const b = d.frame.getBoundingClientRect();
      if (!root.isConnected || b.width!==d.rect.width || b.height!==d.rect.height ||
          b.left!==d.rect.left || b.top!==d.rect.top) return cancelDrag();
      const dx=e.clientX-d.x, dy=e.clientY-d.y;
      if (!d.moved && Math.hypot(dx,dy)<5) return;
      d.moved=true;
      if (d.pan) {
        const k=b.width/w/view.zoom;
        view.cx=clamp(d.cx-dx/k,w);
        view.cy=clamp(d.cy-dy/k,h);
        camera();
        return;
      }
      const c=toCell(e);
      if (!d.handle || !c) return cancelDrag();
      root.classList.add('fm-dragging');
      find('.fm-preview')?.classList.remove('fm-preview');
      cellEl(c).classList.add('fm-preview');
      find('.fm-readout').textContent='未核 · '+coord(c);
    }
    function release(e) {
      if (!drag || drag.id!==e.pointerId) return;
      motion(e);
      if (!drag) return;
      const d=finish();
      if (d.pan && (d.moved || panMode)) {
        visibleCursor();
        save();
        readout(null);
        announce(view.cx===0||view.cx===w||view.cy===0||view.cy===h?'已到地图边界':'已平移');
        return;
      }
      const c=toCell(e);
      if (c && (same(d.cell,c) || (d.moved && d.handle))) choose(c);
    }
    root.addEventListener('pointerdown',e=>{
      const frame=e.target.closest('.field-frame');
      if (!frame || !e.isPrimary || e.button!==0 || drag) return;
      const cell=toCell(e);
      if (!cell && !panMode) return;
      const handle=!panMode && moving && vis('sites') && same(cell,activeSite?.cell);
      const pan=panMode || (!handle && e.pointerType==='mouse');
      const listeners=new AbortController();
      const opts={signal:listeners.signal,capture:true};
      const removed=new MutationObserver(()=>{if (!root.isConnected) cancelDrag();});
      removed.observe(document.body,{childList:true,subtree:true});
      drag={cell, handle,pan,frame,id:e.pointerId,x:e.clientX,y:e.clientY,rect:frame.getBoundingClientRect(),
        cx:view.cx,cy:view.cy,listeners,removed,moved:false};
      frame.setPointerCapture(e.pointerId);
      window.addEventListener('pointerdown',cancelDrag,opts);
      window.addEventListener('pointermove',motion,opts);
      window.addEventListener('pointerup',release,opts);
      window.addEventListener('pointercancel',cancelDrag,opts);
      frame.addEventListener('lostpointercapture',cancelDrag,opts);
      // A press moves focus from the prompt to the cell. Only focus leaving
      // the browsing context should cancel, not blur on one of its children.
      window.addEventListener('blur',cancelDrag,{signal:listeners.signal});
      window.addEventListener('keydown',k=>{
        if (k.key==='Enter' || k.key===' ') k.preventDefault();
        if (k.key==='Escape') {
          k.preventDefault();
          k.stopPropagation();
          cancelDrag();
        }
      },opts);
    });
    render();
  }
  window.Field = Object.freeze({mount});
})();
