/* 天梯索引按获准原局去重，另选的赛程和练习不混入。 */
const fg=i=>'FG-'+pad(i);
const sourceIds=()=>[1,2,3,4,5,6,7,8,9].filter(i=>!mem.hide5||i!==5);
// Ferry-1-omit5 在浏览器只交中性展示键。
const ferryKey=()=>!svPersonal()?'公开教学':mem.hide5?'重查批 B':mem.m.recovered?'Ferry-1-recover':'Ferry-1';
const material=i=>['','双方记录与报告','两个独立任务','交接原窗','缺到达反馈','交接原窗','缺启动轨','构建不同','交接目标待核','余 38 秒，需 42 秒'][i];
const sampleSize=ids=>ids.length+Number(ids.includes(1));
const ecCompare=()=>jump('对照六局转兵','M07',{econ:'EC',ecGame:'EC-01'});
const resetGrant=()=>!svPersonal()?'':mem.hide5?btn('重新授权并查库','reopenList'):btn('撤去 FG-05 许可','mAskRevoke');
function libraryPage(st){
 const query=st.query||'',filter=st.filter||'all';
 const ids=sourceIds().filter(i=>(filter==='all'||filter===(i===7?'G2':'G1'))&&`${fg(i)} 双汊渡口 ${material(i)}`.toLowerCase().includes(query.toLowerCase()));
 const count=ids.length,pg=Math.max(0,Math.min(st.pg||0,Math.ceil(count/4)-1)),rows=ids.slice(pg*4,pg*4+4);
 const allSelected=st.pick==='all',picked=allSelected?ids.filter(i=>!st.excluded?.includes(i)):rows.filter(i=>st.picked?.includes(i));
 return {query,filter,ids,count,pg,rows,allSelected,picked};
}
// 同一校验用于续页、全选与迟到列表。仅保留不含局号、检索词和行值的代次标记。
const libraryTicket=()=>generation+'-'+idx+'-'+(mem.m.libraryRev||0);
const currentTicket=token=>token===libraryTicket()&&s.page==='M01'&&!s.study&&!mem.lock;
Trials.studyPending=()=>{
 if(s.page!=='M01'||s.study||mem.lock)return null;
 const token=libraryTicket();
 return ()=>currentTicket(token)?'查询仍有效。':'旧游标和全选已失效，迟到结果已丢弃。';
};
function library(st){
 if(mem.lock)return Trials.lessonView(st);
 if(st.study==='SER-3')return visitingView(st,true);
 const {query,filter,ids,count,pg,rows,allSelected,picked}=libraryPage(st),read=pg*4+rows.length;
 const token=libraryTicket();
 const form=`<form class="m-search bar st-search" data-a="mFind"><label>局号或词<input type="search" name="q" maxlength="64" value="${esc(query)}" placeholder="例如 FG-02"></label><label>构建<select name="build">${opts({all:'全部',G1:'G1',G2:'G2'},filter)}</select></label><button type="submit" class="primary">${icon('search',18)}查询</button>${btn('清空','mClear')}</form>`;
 const items=all(rows,i=>`<article class="m-result st-match"><div><strong>${fg(i)}　双汊渡口</strong><span>${i===7?'G2':'G1'} · 1 对 1 · ${material(i)}</span></div>
 ${bar(i===1?jump('打开概览','M03')+jump('先看本人时限','M03',{at:1512,pov:'u',limit:1512,origin:1512,spot:'F'}):i<7?libraryClip('核对原窗',fg(i)+'/'+(i===2?'B':'A')):'',btn('入组依据','mSource',{id:i},'quiet'),`<button type="button" data-a="mPickRow" data-token="${token}" data-id="${i}" aria-label="勾选 ${fg(i)}" aria-pressed="${picked.includes(i)}">${picked.includes(i)?'✓ 已选':'勾选'}</button>`)}
 </article>`);
 return top('比赛库','天梯练习 · R-FERRY · 合成',jump('查看系列赛','M02'))+form+`<div class="m-cols st-library"><section>
 <h2 id="match-list" tabindex="-1">${count} 局 · ${sampleSize(ids)} 份素材</h2>
 <p class="m-note">${ferryKey()} · ${filter==='all'?'全部构建':filter}${query?' · '+esc(query):''} · 局号升序</p>
 ${count?`<p class="st-page-count">本页 ${rows.length} 局 · 已读至第 ${read} 局 · 未读 ${count-read} · 目标待核 ${Number(ids.includes(8))} 局</p>
 ${items}${bar(pg?btn('上一页','mPage',{id:pg-1,token}):'',`<span>第 ${pg+1} / ${Math.ceil(count/4)} 页</span>`,read<count?btn('下一页','mPage',{id:pg+1,token}):'')}
 <div class="st-select">${bar(btn('勾选本页','mBatch',{id:'page',token}),btn('全选本次结果','mBatch',{id:'all',token}),picked.length?btn('取消选择','mBatch',{id:'clear',token}):'')}
 <p class="st-picked">${allSelected?(picked.length===count?'全部结果':'跨页选择'):'仅本页'} · 已选 ${picked.length} 局${picked.length?'　'+picked.map(fg).join('、'):''}</p>
 ${picked.length?btn('预览研究样本','mPreview',{token},'primary'):note('选好成员再核对入组条件。换页清除本页勾选。')}</div>`:
 `<p>当前条件无匹配。可改局号或构建后查询。</p>${filter!=='all'?btn('去掉构建条件','mClearBuild'):''}`}
 </section><aside class="m-panel"><h2>独立练习</h2>${note('另读合成片段，不计入检索局数。')}
 ${bar(jump('双线任务','M04',{clip:'X06-AB',origin:null}),jump('经济转兵','M05',{econ:'EC',ecTask:'E2'}),jump('多轮施压','M05',{econ:'EC',ecTask:'W1'}),jump('第二座靶场','M03',{econ:'EC',ecGame:'EC-01'}),ecCompare())}
 ${chapter('sources','素材如何去重',note('先核来源局号、参赛方和独立事件锚。V01、V01b 是同局两个视角，合计一局。仅有原窗的材料不能接成完整回放。'))}
 ${svPersonal()?chapter('permission','样本可见范围',note('许可变化将清除旧选择与历史，按获准范围重新取数。')+resetGrant()):''}</aside></div>`;
}
function studySource(i){
 if(!sourceIds().includes(i))return say('当前内容不可用');
 const src=i===1?'V01、V01b · 同局两份':'V'+pad(i);
 show(fg(i)+' · 入组表',info([['原件',src],['来源','ladder/'+pad(i)+' · g'+pad(i)],['构建',i===7?'G2':'G1'],['条件',material(i)],['资格',i<7?'符合 · '+(i===2?'两窗':'一窗'):i===8?'待核':'排除'],['材料范围',i===1?'教学事实与解释可查':i<7?'仅有该局信号窗':'仅有入组依据']]));
}
/* 赛制和实际席位随来处传递。到场记录与预选相互独立。 */
const seriesArgs=st=>({study:'SER-3',slot:[1,2,3].includes(+st.slot)?+st.slot:1,seat:'乙',opponent:'来访队',rules:'SET@1',mode:'series',origin:null});
const visitingRows=[
 ['v1','系列 X','同侧合流'],['v2','系列 X','同侧合流'],['v3','系列 Y','转向另一侧已有目标'],['v4','系列 Y','同侧合流'],
 ['v5','排除','阵容不同'],['v6','排除','位置不可比'],['v7','资格待核','首次接触画面缺失']
];
function visits(){
 // 撤样是同窗来源事实，只有本域重新核对后才允许引用现批。不能从历史帧恢复旧确认。
 const rev=mem.m.visitsRev||1;
 const catalog=visitingRows.filter(([id])=>rev===1||id!=='v1');
 const members=catalog.filter(([,name])=>name.startsWith('系列'));
 const frozen=mem.m.frozenVisits===rev;
 return {catalog,members,frozen,rev};
}
Trials.visiting=()=>{
 if(!svPersonal())return {frozen:false,rev:null,rows:[],rate:'不可用'};
 const {members,frozen,rev}=visits();
 return {frozen,rev,rows:frozen?members.map(([id])=>id):[],rate:frozen?members.filter(x=>x[2]==='同侧合流').length+'/'+members.length:'待确认'};
};
function visitingView(st,list=false){
 if(!svPersonal())return note('当前内容不可用。');
 const {catalog,members,frozen,rev}=visits(),arg=seriesArgs(st);
 return top(list?'赛事资料 · 来访队':'第一股来兵之后，另一股往哪走？','SER-3@1 · SET@1 · 合成',jump('回查系列赛','M02',arg))+
 `<div class="m-cols"><section><h2>第 ${arg.slot} 局 · 队长乙 · 甲乙丙 对 来访队</h2>
 ${note('按原赛前截止取同构建、同图类、相近档位的三人禁输送对局。只看甲同侧首次前压、机动队能选两路的机会。')}
 <p>候选 ${catalog.length} 局 · 两系列 ${members.length} 次机会 · 排除 2 局 · 待核 1 局</p>
 ${info(catalog.map(([id,name,observed])=>[id+' · '+name,name.startsWith('系列')&&!frozen?'两路可选':observed]))}
 ${note('每局只取一次。没有首次画面不能判为未合流。两系列内各局可能相关。')}</section>
 <aside class="m-panel"><h2>${frozen?'确认批 '+rev+' · 同侧合流 '+Trials.visiting().rate:'待确认 · 第 '+rev+' 批'}</h2>
 ${list?jump('按本次对阵研究','M07',arg,'primary'):frozen?note('v3 已有另一侧目标。看到第一股来兵时，不能断言另一股也会来。')+jump('带回赛前预案','B01',arg,'primary'):note('核对本次可比成员后再看观察结果。原批未确认时不交给预案。')+btn('确认本批样本','mVisitFreeze',{rev},'primary')}
 ${!list&&rev===1?btn('撤去首局样本','mVisitAsk'):''}
 </aside></div>`;
}
function draftDifference(st){
 const draft=st.draft||'r1';
 const entries={
 r1:[['已核身份','R 组 uR · 不与 Q 组同名 U 合并'],['R1 → R2','林地被禁，只剩开阔。个人已用 A，只能用 B'],['侧翼投入','60 → 140 木，仍有替代'],['前局观察','720 秒收到早压，早于 1000 秒选择。缺反向对照']],
 v1:[['换人重查','R 组 vR · R1 已用 B'],['R2 文明','只有 A 可选。沿用 B 冲突，停止比较']],
 r2:[['R 组 uR','允许重复。R2、R3 均可选 A 或 B'],['转慢信号','1720 秒收到，早于 2000 秒选择'],['R2 → R3','140 → 100 木，首付晚 20000 毫秒'],['Q 组 uQ','Q1 未转慢，Q2 仍减 40 木且首付晚 20000 毫秒。不能唯一归因']],
 gap:[['R2 缺件','不能跨过缺局比较 R1 和 R3'],['Q 组 uQ','独立保留减 40 木，首付晚 20000 毫秒']]
 };
 return chapter('draft','另看资格赛 · 哪些变化是被迫的？',note('Series-1 · 合成独立对照，不能套用本场禁选。')+
 bar(...Object.entries({r1:'个人禁重 · uR',v1:'换人 · vR',r2:'允许重复 · R 与 Q',gap:'撤去 R2'}).map(([id,name])=>studyToggle('mDraft',id,name,draft)))+
 info(entries[draft]));
}
function series(st){
 const arg=seriesArgs(st);
 if(mem.b.post)return top('第二局 · 竞技场','SER-3@1 · SET@1 · 赛后独立授权')+
 info([['我方','甲乙丙 · 队长乙'],['首图','阿拉伯 · 我方负'],['第二局','竞技场 · 原卡 P@2 · 已复述']])+
 jump('复核第二局执行','B04',{...arg,slot:2},'primary');
 if(!svPersonal())return top('三局两胜 · 公开规则','合成赛制')+
  note('三人固定，禁输送。首图阿拉伯，第二局去败方主场。无效重开沿用原图、原人和原文明。')+draftDifference(st);
 const {first,second,stale,replay,valid,two,draw,score,remain,next:home,last:away}=Trials.seriesStatus();
 const firstResult=valid?(first==='win'?'我方胜':'我方负'):['switch','map'].includes(replay)?'重开绑定冲突':replay==='same'?'原绑定一致 · 待正式裁定':first==='void'?'无效重开':'待裁定';
 const squads={阿拉伯:'不列颠、法兰克、玛雅',竞技场:'埃塞俄比亚、条顿、葡萄牙',四湖:'意大利、立陶宛、日本'};
 const row=['阿拉伯',stale?'待复核':valid?home:'未定',draw?away:'未定'][arg.slot-1];
 const visit=Trials.visiting();
 return top('甲乙丙 对 来访队','SER-3@1 · SET@1 · 三局两胜',jump('核对局间调整','B04',arg,'primary'))+
 `<div class="m-cols"><section class="stack">
 ${bar(...[1,2,3].map(n=>studyToggle('mSlot',n,'第 '+n+' 局',arg.slot)))}
 <h2>第 ${arg.slot} 局 · ${row} · 队长乙</h2>
 ${info([['当前比分',score],['第一局 · 阿拉伯',firstResult],['第二局',stale?'改判后待复核':valid?home+' · '+(two?(second==='win'?'我方胜':'我方负'):'下一局'):'等待首局生效'],['第三局',draw?away+' · 下一局':two?'系列结束':valid&&!stale?'打平再开':'未定'],['己方文明',remain+' 个未消耗']])}
 ${note('三人固定，禁输送。首图固定，第二局去败方主场。无效重开沿用原图、原人和原文明。')}
 ${chapter('ban','回查禁选与赛前分配',note('我方禁海岛，对方禁游牧。我方主场竞技场，对方四湖。对方划去我方蒙古，我方划去对方立陶宛。')+info(Object.entries(squads))+note('按甲、乙、丙预分配。预案不计实际出场。'))}
 ${draftDifference(st)}
 </section><aside class="m-panel"><h2>先核对手，再改计划</h2>${note('资料限本系列赛前。局间须另核乙与上场队员的许可。教练无权介入。')}
 ${note(visit.frozen?'已确认第 '+visit.rev+' 批 · 同侧合流 '+visit.rate+'。另有转向例。':'尚无可引用批次。先核同席、阵容与禁输送赛制。')}
 ${bar(jump('按对阵查比赛库','M01',arg),jump('查看来访队样本','M07',arg),jump('打开赛前计划','B01',arg))}
 </aside></div>`;
}
