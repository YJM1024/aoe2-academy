/* 帝国学院 · 009 · 13C1 */
/* 原创图标与 FG-01 关系示意。没有外部图形资源。 */
(() => {
  'use strict';
  const paths = {
    match:'M3 6.5 12 3l9 3.5v10L12 21l-9-4.5zM3 6.5 12 11l9-4.5M12 11v10M7.5 4.8l9 4.1',
    book:'M12 6C8.8 3.9 5.6 3.5 2 4v15c3.6-.5 6.8-.1 10 2 3.2-2.1 6.4-2.5 10-2V4c-3.6-.5-6.8-.1-10 2Zm0 0v15M5.5 8l3 .7M15.5 8.7l3-.7',
    graph:'M12 9v4m-6 2v-2h12v2M9 3h6v6H9zM3 15h6v6H3zM15 15h6v6h-6z',
    flag:'M5 22V3c5-3 8 4 15 1l-2.5 5 2.5 5c-6.5 3-10-4-15-1',
    back:'M20 12H4m7-7-7 7 7 7',arrow:'M4 12h16m-7-7 7 7-7 7',next:'m9 5 7 7-7 7',down:'m5 9 7 7 7-7',
    search:'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0Zm-2 5 6 6',
    close:'m5 5 14 14M19 5 5 19',clock:'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0ZM12 6v6l4 2',
    pin:'M19 9c0 5-7 12-7 12S5 14 5 9a7 7 0 1 1 14 0Zm-4.5 0a2.5 2.5 0 1 1-5 0 2.5 2.5 0 1 1 5 0Z',
    target:'M20 12a8 8 0 1 1-16 0 8 8 0 1 1 16 0ZM12 2v4m0 12v4M2 12h4m12 0h4M14 12a2 2 0 1 1-4 0 2 2 0 1 1 4 0Z',
    info:'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0ZM11 11h1v5m-1.5 0h3M12 7.5v.1',
    eye:'M2 12Q12-3 22 12 12 27 2 12Zm13.5 0a3.5 3.5 0 1 1-7 0 3.5 3.5 0 1 1 7 0Z',
    layers:'M2 7 12 2l10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5',
    map:'M3 5 9 3l6 3 6-2v15l-6 2-6-3-6 2zM9 3v15M15 6v15',
    check:'m4 12 5 5L20 6',
    settings:'M3 7h4m5 0h9M3 17h9m5 0h4M12 7a2.5 2.5 0 1 1-5 0 2.5 2.5 0 1 1 5 0Zm5 10a2.5 2.5 0 1 1-5 0 2.5 2.5 0 1 1 5 0Z',
    alert:'M10.5 4Q12 1.5 13.5 4l8.2 14.4Q23 21 20 21H4q-3 0-1.7-2.6zM12 9v4m0 3.5v.1',
    swap:'M3 7h17l-4-4m5 14H4l4 4',reset:'M4 10a8.5 8.5 0 1 1 .8 6M4 4v6h6',
    source:'M5 3h10l4 4v14H5zM14 3v5h5M9 12h6m-6 4h4',
    plus:'M4 12h16M12 4v16',minus:'M4 12h16',
    lock:'M5 10h14v11H5zM8 10V7a4 4 0 0 1 8 0v3m-4 4v3'
  };
  const half='<path d="M3 5h5v4h4V5h3v8Q10 14 10 20v3l-7-3zM3 23l12 5v3L3 26z"/>';
  window.icon=(name,size=20)=>{
    const n=Number.isFinite(+size)?Math.max(1,+size):20;
    const mark=name==='academy';
    const body=mark?half+'<g transform="translate(32 0) scale(-1 1)">'+half+'</g>':
      `<path fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="${Object.hasOwn(paths,name)?paths[name]:paths.info}"/>`;
    return `<svg aria-hidden="true" focusable="false" class="ic" width="${n}" height="${n}" viewBox="0 0 ${mark?'32 32':'24 24'}" fill="currentColor">${body}</svg>`;
  };

  let instance=0;
  const sequence=(n,draw)=>Array.from({length:n},(_,i)=>draw(i)).join('');
  const west='M135 182 C179 153 223 111 265 132 S312 172 338 174 L538 136 C575 130 594 97 648 133 Q727 174 779 191';
  const south='M135 182 C180 189 194 237 256 250 S343 292 395 304 Q451 321 506 320 C561 319 597 243 657 249 Q734 256 779 191';
  const water='M232 -12 Q249 12 261 52 T311 119 C351 150 349 186 369 214 S425 238 451 260 Q475 282 529 270 C566 261 598 234 575 203 S539 163 555 138 C571 108 515 86 505 51 Q496 14 531 -12Z';
  function landscape(){
    // Repeating details are generated in a fixed order, stable across selections.
    let seed=639;
    const random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
    const int=n=>Math.floor(random()*n);
    const line=(d,color,w,extra='')=>`<path d="${d}" fill="none" stroke="${color}" stroke-width="${w}" ${extra}/>`;
    const use=(id,x,y,k=1)=>`<use href="#FA_${id}" transform="translate(${x} ${y}) scale(${k})"/>`;
    const rock=(x,y,k)=>use('rock',x,y,k);
    const grove=(x,y,w,h,n,scale=1)=>{
      const wood=Array.from({length:n},()=>[x+int(w),y+int(h),int(3),scale*(.55+.68*random())]);
      return wood.sort((a,b)=>a[1]-b[1]).map(([cx,cy,t,k])=>use('fir'+t,cx,cy,k.toFixed(2))).join('');
    };
    const defs=`<defs>
      <linearGradient id="FA_land" x2=".2" y2="1">
        <stop stop-color="#48594c"/><stop offset=".4" stop-color="#83915e"/><stop offset=".72" stop-color="#647850"/><stop offset="1" stop-color="#424f40"/>
      </linearGradient>
      <linearGradient id="FA_sea" x2=".6" y2="1">
        <stop stop-color="#24444b"/><stop offset=".42" stop-color="#367277"/><stop offset=".76" stop-color="#2a5b67"/><stop offset="1" stop-color="#548d82"/>
      </linearGradient>
      <radialGradient id="FA_edge" r=".7"><stop offset=".56" stop-color="#061b21" stop-opacity="0"/><stop offset="1" stop-color="#071727" stop-opacity=".6"/></radialGradient>
      <pattern id="FA_brick" width="20" height="12" patternUnits="userSpaceOnUse"><path d="M0 0h20M0 6h20M0 0v6m10 0v6" fill="none" stroke="#30291d" opacity=".28"/></pattern>
      <clipPath id="FA_river"><path d="${water}"/></clipPath>
      <g id="FA_rock"><path d="M-13 0l7-8 10-3 9 5 5 7-17 5Z" fill="#454d43"/>
      <path d="M-13 0l7-8 10-3 9 5-13 5Z" fill="#b2b399"/><path d="m-13 0 13-1 1 7Z" fill="#79806b"/></g>
      ${[['#263f39','#3f6349','#77935c'],['#27483d','#57764b','#99aa64'],['#163a39','#346051','#588868']].map(([base,mid,tip],i)=>`<g id="FA_fir${i}">
        <path d="M-13 1 8-4 31 2 9 7Z" fill="#142f25" opacity=".35"/>
        <path fill="#453726" d="M-2-14h4V2h-4Z"/>
        <path d="M0-46 10-26 6-27 13-13 9-14 17-5 0-1-15-6-8-14-13-14-6-26-9-25Z" fill="${base}"/>
        <path d="M0-46 6-27 2-29 7-17 3-19 7-8-3-5-15-6-8-14-13-14-6-26-9-25Z" fill="${mid}"/>
        <path d="M0-46-1-32-9-25ZM-6-26-2-22-13-14ZM-7-15-4-12-15-6Z" fill="${tip}"/>
        <path d="m-13-14 12-5 12 5-11-2Z" fill="${base}"/>
      </g>`).join('')}
    </defs>`;
    const ground=`<path fill="url(#FA_land)" d="M0 0h920v400H0z"/>
      <path d="M0 0H920V64L771 79 658 46 605 79 551 68 390 95 195 48 108 69 0 105Z" fill="#364d43"/>
      <path d="M0 63 138 26 205 49 268 45 303 108 219 88 136 118 77 98 0 132Z" fill="#63764f"/>
      <path d="M0 219 99 189 171 204 246 192 298 215 254 243 179 234 142 266 0 300Z" fill="#434f3e"/>
      <path d="M0 141 77 115 167 128 247 112 302 164 296 200 256 220 177 212 134 238 47 228 0 251Z" fill="#95a06b"/>
      <path d="M0 250 47 228 134 238 177 212 256 220 296 200" fill="none" stroke="#c4bd85" stroke-width="3"/>
      <path d="M607 253 708 305 756 300 804 267 920 277V400H508L582 309Z" fill="#48594c"/>
      <path d="M689 280 767 284 813 249 920 244V400L876 374 753 351 661 311Z" fill="#687c53"/>
      <path d="M577 177 605 149 693 151 754 185 716 217 643 238Z" fill="#9b9d66" opacity=".62"/>
      <path d="M0 400v-61l98-39 87-13 140 35 86 55 152 23Z" fill="#63764c"/>
      ${sequence(5,i=>line(`M-8 ${119+i*14}q60-32 130-18t120-6`,'#e7db9c',1,'opacity=".34"'))}
      ${sequence(4,i=>line(`M530 ${385+i*13}q40 0 103-61t171-38`,'#d3c484',1,'opacity=".3"'))}
      <g opacity=".28">${sequence(490,()=>`<path d="M${int(920)} ${int(400)}l${int(11)+3} -${int(4)} 6 2-10 2Z" fill="${['#d7c889','#c4da9e','#2b473b','#374233'][int(4)]}"/>`)}</g>
      <g opacity=".6">${sequence(94,()=>`<path d="M${int(920)} ${int(400)}l-3-5 5 3 1-6 2 6 4-3-3 5Z" fill="#455835"/>`)}</g>`;
    const river=`${line(water,'#485542',31)}${line(water,'#9b9564',22)}${line(water,'#d1be85',12)}
      <path d="${water}" fill="url(#FA_sea)"/>
      <g clip-path="url(#FA_river)">
        ${line(water,'#a6c9a0',29,'opacity=".22"') +
          line(water,'#bee9c9',11,'opacity=".32"') +
          line(water,'#e4f8d4',3,'opacity=".6"')}
        ${sequence(160,()=>`<path d="M${220+int(358)} ${int(272)}q5 -3 12 0t${6+int(17)} -1" stroke="${int(5)?'#b2e2cb':'#1c4143'}" stroke-width="${1+int(2)}" fill="none" opacity=".${1+int(5)}"/>`)}
        <path d="M356 16q85 33 95 81m-67-65q80 46 89 73m-40 86q20 58 92 59m-92-41q23 51 85 47" stroke="#8ac6b7" stroke-width="2" opacity=".4" fill="none"/>
        <path d="M390 107q-32-23-56-27t-65 0M526 183q52 18 45 35t-90 2" stroke="#183b40" stroke-width="9" opacity=".2" fill="none"/>
      </g>
      <path d="M377 62 410 44 445 49 482 71 458 91 398 80Z" fill="#46786a" stroke="#81b19a" stroke-width="7"/>
      <path d="M377 59 410 40 448 45 482 68 455 80 400 75Z" fill="#858e5e" stroke="#c6b481" stroke-width="4"/>
      ${grove(399,49,43,17,6,.88)}
      ${[[264,92,.8],[277,98,.5],[306,113,.65],[394,245,.7],[424,250,.47],[550,146,.72],[573,211,.8],[568,207,.35],[380,195,.5],[462,73,.64],[503,40,.66]].map(a=>rock(...a)).join('')}`;
    const flora=grove(-18,6,239,81,51)+grove(-4,77,70,66,14)+grove(181,42,75,34,10,.9)+
      grove(536,0,193,76,41)+grove(579,80,34,21,4,.8)+grove(748,0,180,36,26,.9)+
      grove(-20,269,161,125,42,1.22)+grove(165,315,118,103,20,1.17)+
      grove(276,332,67,71,9)+grove(834,295,94,122,22,1.27)+grove(685,339,147,87,30,1.28)+
      grove(337,384,75,37,11)+grove(585,367,103,56,11,1.05);
    const road=[west,south].map(d=>line(d,'#484532',24,'opacity=".36"')+line(d,'#96835c',20)+line(d,'#d2b887',16)+line(d,'#e6d1a1',12,'stroke-dasharray="5 11" opacity=".44"'));
    const bridge=`<g transform="matrix(1 -.19 .63 1 338 174)">
      <path d="M-5 23H201V40H-5Z" fill="#172d2c" opacity=".45"/>
      <path d="M-6 13H206V24H-6Z" fill="#614a38"/>
      <path d="M-4-17H204V17H-4Z" fill="#583c2a"/>
      ${sequence(26,i=>`<path d="M${8*i-4} -16h7v32h-7Z" fill="${['#b48d60','#cea36f','#dfbb84','#c59868'][int(4)]}"/>`)}
      <path d="M-4-16H204M-4 16H204" fill="none" stroke="#e0be89" stroke-width="3"/>
      ${sequence(6,i=>`<g transform="translate(${i*40} 0)">
        <path d="M0-15v-14M0 16v-14m0 16v17" fill="none" stroke="#5a3d2c" stroke-width="6"/>
        <path d="M-2-28h6M-2 2h6" stroke="#e5bd83" stroke-width="3"/>
      </g>`)}
      <path d="M0-26H200M0 5H200" stroke="#644a37" stroke-width="3"/>
      <path d="M0-27H200M0 4H200" stroke="#ecd4a5" stroke-width="1"/>
    </g>`;
    const tower=(x,y,height,w)=>`<g transform="translate(${x} ${y})">
      <path d="M-${w} 0v-${height}l${w} 10v${height}Z" fill="#cbb890"/>
      <path d="M${w} 0v-${height}l-${w} 10v${height}Z" fill="#736f61"/>
      <path d="M-${w} 0v-${height}h${w*2}v${height}L0 10Z" fill="url(#FA_brick)"/>
      <path d="M-${w} -12 0 -2 ${w} -12" fill="none" stroke="#514d41" stroke-width="3" opacity=".5"/>
      ${sequence(2,i=>`<path d="M-10 -${25+i*20}v9M10 -${25+i*20}v9" stroke="#383625" stroke-width="3"/>`)}
      <g transform="translate(0 -${height})">
        <path d="M-26 -4 0 9 26-4V6L0 19-26 6Z" fill="#625a4b"/>
        <path d="M-26 -4 0 -17 26 -4 0 9Z" fill="#ddccab"/>
        <path d="M-19 -4 0 -13 19 -4 0 5Z" fill="#7b6b56"/>
        ${[-1,1].map(side=>`<g transform="scale(${side} 1)">
          ${sequence(3,i=>`<path d="M${i*9} ${i*-4.5+9}v-8l7-3.5v8Z" fill="${side===1?'#95866e':'#e5cda2'}" stroke="#695d4f" stroke-width=".7"/>`)}
          ${sequence(2,i=>`<path d="M${i*9} ${i*4.5-17}v-5l7 3.5v5Z" fill="#b19c78" stroke="#6a5945" stroke-width=".7"/>`)}
        </g>`).join('')}
      </g>
    </g>`;
    const wall=(x,y,n)=>`<g transform="matrix(1 .5 0 1 ${x} ${y})">
      <path d="M0 0v-40h${16*n}v40Z" fill="#b5aa89"/>
      <path d="M0 0v-40h${16*n}v40Z" fill="url(#FA_brick)"/>
      <path d="M0 -40l12-11h${16*n}l-12 11Z" fill="#796d58"/>
      <path d="M0 -38h${16*n}" stroke="#e1c496" stroke-width="4"/>
      ${sequence(n,i=>`<path d="M${i*16} -40v-10h9v10" fill="#dbccaa" stroke="#8c7e63"/>`)}
    </g>`;
    const castle=`<path d="M604 94 790 0H920V256Z" fill="#787754"/>
      <path d="M636 94 790 17 941 88 776 172Z" fill="#a59b76"/>
      ${grove(786,29,145,46,15)}
      ${[[715,77],[777,59],[834,89],[885,145],[811,141]].map(([x,y])=>`<g transform="translate(${x} ${y})">
        <path d="M-31-20 1-6V17L-31 1Z" fill="#d4c8a3"/><path d="M1-6 36-22V0L1 17Z" fill="#786953"/>
        <path d="M-36-23 2-43 41-24 1-3Z" fill="#704832"/>
        <path d="M-36-23-16-40 20-22 1-3Z" fill="#c77d51"/>
        <path d="M-16-40 20-22 41-24 2-43Z" fill="#a7593d"/>
        <path d="M-13-6v14M12-7v9m12-16v9" stroke="#493d33" stroke-width="5"/>
      </g>`).join('')}
      <path fill="#3c402d" opacity=".5" d="M607 99 585 106 706 168 759 207 920 281V240Z"/>
      ${wall(610,104,9)}${tower(610,104,62,21)}${wall(751,174,12)}
      <g transform="matrix(1 .5 0 1 781 189)">
        <path d="M-32 0v-69h64V0Z" fill="#c7b799"/>
        <path d="M-32 0v-69h64V0Z" fill="url(#FA_brick)"/>
        <path d="M-30-62h60M-30-56h60" stroke="#7e6851" stroke-width="3"/>
        <path d="M-17 0v-26Q-16-38 0-47 16-38 17-26V0Z" fill="#302f27" stroke="#f1dbab" stroke-width="5"/>
        <path d="M-11-32h22m-18-4v14M0-40v16m7-12v14" stroke="#80725b" stroke-width="3"/>
      </g>
      ${tower(746,172,78,23)}${tower(817,207,83,23)}${tower(914,255,63,21)}
      <path d="M746 90V35M817 119V63" stroke="#563e2c" stroke-width="3"/>
      <path d="M746 36q19 5 33 0l-6 9 6 5q-22 6-33 0ZM817 64q19 5 33 0l-6 9 6 5q-22 6-33 0Z" fill="#e9d4a5"/>
    `;
    // 草甸的小尺度明暗与河面反光仅作地形纹理，不增加任何时间、兵种或观测点。
    const foldedBank=(x,y,k,flip)=>`<g transform="translate(${x} ${y}) scale(${k*flip} ${k})">
      <path d="M-42 1 -24-9 -8-10 -3-16 14-15 20-8 42-4 33 3 15 5 8 10 -16 8Z" fill="#283a33" opacity=".43"/>
      <path d="M-40-3 -25-16 -8-21 16-16 32-7 24 3 -9 5Z" fill="#505947"/>
      <path d="M-40-3 -25-16 -8-21 16-16 24-12 -9-8Z" fill="#b6b997"/>
      <path d="M-40-3 -9-8 -9 5Z" fill="#848b68"/>
      <path d="M7-1 16-5 29-5 40 2 21 8Z" fill="#414b3f"/>
      <path d="M7-1 16-5 29-5 34-2 18 3Z" fill="#a0a480"/>
      <path d="M9 5 4-4 9-1 8-11 15-2 19-5 16 5Z" fill="#788d53"/>
    </g>`;
    const relief=foldedBank(45,217,1,1)+foldedBank(93,228,.43,-1)+foldedBank(261,206,.52,-1)+
      foldedBank(670,314,.78,-1)+foldedBank(854,302,.73,1)+foldedBank(267,277,.53,1)+
      [[64,178],[224,106],[194,215],[621,209],[759,301],[845,328],[330,315]].map(([x,y])=>
        `<g transform="translate(${x} ${y})">${sequence(16,()=>`<path d="M${int(66)-30} ${int(21)-10} l-5-6 5 3 2-7 1 7 4-3-2 6Z" fill="${['#efe1a2','#627345','#364b39'][int(3)]}" opacity=".66"/>`)}</g>`).join('')+
      `<g clip-path="url(#FA_river)">${sequence(28,()=>`<path d="M${302+int(171)} ${int(234)}h13m-6 3h22" stroke="#bceacd" fill="none" stroke-linecap="round" stroke-width="1.6" opacity=".48"/>`)}</g>`;
    return {near:road[0]+bridge,outer:road[1],base:[defs,ground,river,relief,flora,'<!--roads-->',castle,'<path d="M0 0h920v400H0z" fill="url(#FA_edge)"/>'].join('')};
  }
  const scenery=landscape();
  // 同一份路线键用于观看、事件表、规则、讲解和分支。条件由调用方按授权给出。
  function routeKey(which, condition=''){
    if(!['F','S'].includes(which)) return '';
    const southRoad=which==='S';
    const status=String(condition).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
    const blocked=!southRoad && /封锁|封闭|阻断/.test(status);
    const dash=southRoad?'M0 5H30M0 9H30':blocked?'M0 7H8M22 7H30':'M0 7H30';
    const mark=southRoad?'<span class="rk-box">S</span>':'<svg class="rk-triangle" width="22" height="22" viewBox="0 0 22 22" aria-hidden="true"><path d="M11 2 21 20H1Z"/></svg>';
    return `<span class="route-key rk-${which}${blocked?' rk-stop':''}"><span class="rk-name">${mark}<svg class="rk-line" aria-hidden="true" width="30" height="14" viewBox="0 0 30 14"><path d="${dash}"/>${blocked?'<path class="rk-cross" d="m10 2 10 10M20 2 10 12"/>':''}</svg>${southRoad?'南外路':'近路'}</span>${status?'<span class="rk-status">'+status+'</span>':''}</span>`;
  }
  window.routeKey=routeKey;
  const brokenWest=west.replace('L538 136','L389 164 M487 146 L538 136');
  const brokenSmall=west.replace('L538 136','M538 136');
  const nearTriangle='<svg class="fa-triangle" aria-hidden="true" viewBox="0 0 44 44"><path d="M22 3 42 40H2Z" stroke="#0b1522" stroke-width="5" stroke-linejoin="round"/><path d="M22 3 42 40H2Z" stroke="var(--rk-line)" stroke-width="2" fill="var(--rk-mat)" stroke-linejoin="round"/></svg>';
  const routeLine=(k,d)=>{
    const outer=k==='S',w=outer?6:4;
    const layer=(part,width)=>`<path class="fa-${part}" d="${d}" vector-effect="non-scaling-stroke" stroke-width="${width}"/>`;
    return `<g class="fa-line rk-${k}" fill="none">${layer('edge',w+6)+layer('mat',w+4)+layer('way',w)+(outer?layer('mat',2):'')}</g>`;
  };
  window.ferryArt=(opts={})=>{
    const {route,at,pov,build='G1',hideOuter,hideNear}=opts;
    const zoomed=opts.static&&route==='W'&&opts.zoom===2;
    const blocked=opts.blocked??(Number.isFinite(at)&&at<1590&&((pov==='post'&&at>=1534)||(pov==='u'&&at>=1536)));
    const clear=opts.clear===true;
    const near=blocked?'近路封锁':clear?'假设全程通畅 · 18 秒':'全程通行待核';
    const outer=opts.showRule===false?'耗时待核':build==='G2'?'通畅时 50 秒':build==='G1'?'通畅时 42 秒':'耗时待核';
    const action=k=>opts.static?'':` data-a="mSpot" data-id="${k}"`;
    const selected=k=>route===k?' fa-selected':'';
    // 指针与下方唯一一组键盘入口同选。地图上的点仅代表区域，绝不表示行军轨迹。
    const pin=(k,name,symbol=k)=>`<span class="fa-hit fa-${k}${selected(k)}"${action(k)} aria-hidden="true"><span class="fa-sign">${k==='F'?nearTriangle:''}<span>${symbol}</span></span><span class="fa-tag">${name}</span></span>`;
    const key=(k,condition)=>`<span class="fa-label fa-key-${k}${selected(k)}"${action(k)}>${routeKey(k,condition)}</span>`;
    const sceneryLayers=scenery.base.replace('<!--roads-->',(hideNear?'':scenery.near)+(hideOuter?'':scenery.outer));
    return `<div class="fa-figure" data-graphic>
      <div class="fa-view${zoomed?' fa-west':''}">
        <svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false" class="ferry-art" viewBox="${zoomed?'0 82 460 200':'0 0 920 400'}" width="920" height="400">
          ${sceneryLayers.replaceAll('FA_','ferry'+(++instance)+'_')}
          ${hideOuter?'':routeLine('S',south)}
          ${hideNear?'':blocked?`<g class="fa-gap-big">${routeLine('F',brokenWest)}</g><g class="fa-gap-small">${routeLine('F',brokenSmall)}</g>`:routeLine('F',west)}
        </svg>
        ${pin('W','起点 · 西坡')}${zoomed?'':pin('G','东门 · 终点')}
        ${zoomed||hideNear?'':pin('F','渡口',blocked?'<svg width="16" height="16" viewBox="0 0 20 20"><path d="M2 2 18 18M18 2 2 18" fill="none" stroke="currentColor" stroke-width="4"/></svg>':clear?'F':'?')}
        ${zoomed||hideOuter?'':pin('S','南外路')}
      </div>
      <span class="fa-caption">路线示意 · 非实测位置${zoomed?' · 西坡 ×2':'<span class="fa-direction">西坡 W → 东门 G</span>'}</span>
      <div class="fa-legend">
        ${hideNear?'':key('F',near)}
        ${hideOuter?'':key('S',outer)}
      </div>
    </div>`;
  };
})();
