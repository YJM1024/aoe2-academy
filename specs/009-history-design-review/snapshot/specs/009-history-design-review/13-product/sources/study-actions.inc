 case 'mSource':studySource(Number(d.id));break;
 case 'mFind':{
  mem.m.libraryRev=(mem.m.libraryRev||0)+1;
  const data=new FormData(el);
  patch({query:String(data.get('q')||'').trim(),filter:data.get('build'),pg:0,pick:null,picked:[],excluded:[]},'已更新筛选','match-list');break;
 }
 case 'mClearBuild':
 case 'mClear':mem.m.libraryRev=(mem.m.libraryRev||0)+1;patch({query:a==='mClear'?'':s.query,filter:'all',pg:0,pick:null,picked:[],excluded:[]},'已更新条件','match-list');break;
 case 'mPage':{
  if(!currentTicket(d.token))return say('范围已更新，请重新选择。');
  const {count,pg,allSelected}=libraryPage(s),next=+d.id;
  if(next<0||next*4>=count||Math.abs(next-pg)!==1)break;
  mem.m.libraryRev=(mem.m.libraryRev||0)+1;
  patch({pg:next,picked:[],pick:allSelected?'all':null},'第 '+(next+1)+' 页','match-list');
  break;
 }
 case 'mPickRow':{
  if(!currentTicket(d.token))return say('范围已更新，请重新选择。');
  const {rows,picked,allSelected,ids}=libraryPage(s),id=+d.id;
  if(!rows.includes(id))break;
  if(allSelected){
   const excluded=ids.filter(i=>i===id?picked.includes(i):!picked.includes(i));
   patch({excluded},'已选 '+(ids.length-excluded.length)+' 局');
   break;
  }
  const keep=rows.filter(i=>i===id?!picked.includes(i):picked.includes(i));
  patch({picked:keep,pick:'page'},'仅勾选本页 '+keep.length+' 局');
  break;
 }
 case 'mBatch':{
  if(!currentTicket(d.token))return say('范围已更新，请重新选择。');
  const {rows,count}=libraryPage(s);
  patch({picked:d.id==='page'?rows:[],pick:d.id,excluded:[]},d.id==='clear'?'已取消选择':d.id==='page'?'仅勾选本页 '+rows.length+' 局':'已选全部 '+count+' 局');break;
 }
 case 'mPreview':{
  if(!currentTicket(d.token))return say('范围已更新，请重新选择。');
  const {picked,allSelected,query,filter,pg}=libraryPage(s);
  const scope=allSelected?s.excluded?.length?'partial':picked.length===sourceIds().length?'all':'result':'page';
  if(picked.length){
   const draft=ferryBatch({ids:picked,omitted:allSelected?s.excluded||[]:[],query,filter:filter==='all'?'全部构建':filter,scope,pg,preview:true});
   go('M07',{studyTrail:rememberFerry(draft),origin:null});
  }
  break;
 }
 case 'mFreezeStudy':{
  const b=batchFor(s);
  if(!b?.preview)return say('请重新选择获准材料。');
  go('M07',{studyTrail:rememberFerry({...b,preview:false})});break;
 }
 case 'mStudyUnit':
 case 'mStudyFilter':
 case 'mStudyAll':
 case 'mStudyPath':
 case 'mResetStudy':{
  const b=batchFor(s);
  if(!validFerry(b))return say('当前内容不可用');
  if(a==='mStudyUnit')b.unit=d.id;
  if(a==='mStudyFilter')b.counter=!b.counter;
  if(a==='mStudyAll')b.counter=false;
  if(a==='mStudyPath')b.path=d.id;
  if(a==='mResetStudy')Object.assign(b,{path:'original',counter:false,unit:'window'});
  if(validFerry(b))patch({studyTrail:rememberFerry(b)},a==='mStudyPath'||a==='mResetStudy'?'已按本批获准材料重新计算':'已切换视图，分母不变');
  break;
 }
 case 'mMembers':Trials.studyAct(a,d);break;
 case 'mAskRevoke':if(svPersonal()&&!mem.hide5)show('撤去 FG-05 许可？',note('停止当前批次并清除旧页，重新打开比赛库。')+bar(btn('取消','close'),btn('确认撤权','shrink')));break;
 case 'mSlot':patch({slot:Number(d.id)},'已切换局位');break;
 case 'mDraft':patch({draft:d.id},'已重核实际出场及禁选规则');break;
 case 'mVisitFreeze':{
  const {rev}=visits();
  if(svPersonal()&&s.study==='SER-3'&&Number(d.rev)===rev){mem.m.frozenVisits=rev;patch({},'已重新核对席位和样本，确认第 '+rev+' 批');}
  break;
 }
 case 'mVisitAsk':if(svPersonal()&&s.study==='SER-3'&&visits().rev===1)show('撤去首局样本？',note('撤去 v1 后停止使用旧批和引用，需另核剩余成员。')+bar(btn('取消','close'),btn('确认撤样','mVisitDrop')));break;
 case 'mVisitDrop':
  if(svPersonal()&&s.study==='SER-3'&&visits().rev===1){
   closePanel();mem.m.visitsRev=2;mem.m.frozenVisits=null;
   patch({},'请按当前可见范围重新确认样本');
  }
  break;
