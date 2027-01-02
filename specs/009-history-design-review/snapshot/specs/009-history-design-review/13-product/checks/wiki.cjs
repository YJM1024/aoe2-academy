'use strict';
module.exports=async({p,fresh,check,mark,width,assert,button,act})=>{
 const l=q=>p.locator(q),sel=(id,val)=>l('#w-'+id).selectOption(String(val)),fill=(id,val)=>l('#w-'+id).fill(String(val));
 const read=q=>l(q).innerText(),click=t=>button(t).click(),focus=()=>p.evaluate(()=>document.activeElement?.innerText?.trim());
 const back=async hash=>{await click('返回上页');await p.waitForURL('**#'+hash)};
 const main='.w-article',right='#w-computed',route='#w-route-right',group='#w-group';
 let id;
 async function init(key,label,hash){id=key;if(hash)await fresh(hash);await mark(id,label,await read('main h1'))}
 async function has(label,q,...parts){
  const t=await read(q);
  await check(id,label,parts.map(k=>t.includes(k)?k:null),parts);
 }
 async function lacks(label,q,...parts){
  const t=await read(q);
  await check(id,label,parts.filter(k=>t.includes(k)),[]);
 }
 const applyRoute=()=>click('应用路线');
 const apply=()=>click('应用条件');
 const applyHit=()=>click('应用攻击');
 const runLinked=async()=>{
  await init('AC038','从赛后东门到场保留渡口镜头','M04');
  await l('#m-event').selectOption('E08.arrive');
  await l('button[data-a="mSpot"][data-id="F"]').click();
  await has('在原时刻查两处参照','.m-inspect','E08.arrive','26:22','晚 22 秒','晚 12 秒');
  await click('查路线');
  await has('路线原字段',main,'原局 G1 · 26:22','84 距离单位','42000 毫秒');
  await click('另试路线条件');
  await init('AC036','保持收报仅改拟启，未应用时先撤旧右值');
  for(const [v,result,arrival] of [['1518000','压线 · 余 0 毫秒','1560000'],['1518001','晚 1 毫秒','1560001'],['1522000','晚 4000 毫秒','1564000']]){
   await sel('start',v);
   await check(id,'未应用不显示旧计算',await l(right).isVisible(),false);
   await applyRoute();
   await has('应用拟启 '+v,route,'初始余量 ＋6000 毫秒',result);
   if(v!=='1518000'){
    await lacks('只认截至 26:00 的通行',route,'预计到达');
    await l('#w-open').check();await applyRoute();
    await has('另假设续通后可估',route,arrival+' 毫秒');
    await l('#w-open').uncheck();await applyRoute();
    await lacks('撤续通同时撤预计',route,'预计到达');
   }else await has('等时计入',route,arrival+' 毫秒');
  }
  await sel('start','1518000');await sel('rec','late');await applyRoute();
  await has('晚收报翻转且早于可动的拟启无效',route,'初始已迟 4000 毫秒','原拟启 25:18 失效');
  await sel('rec','now');await sel('start','1522000');await applyRoute();
  await init('AC038','查阅与采用分开核验');
  await sel('routebuild','G2');await applyRoute();
  await has('独立右端',route,'100 距离单位','50 秒','仅查 G2 定义');
  await lacks('浏览不带原局条件',route,'首可动','最迟','拟启');
  await l('#w-borrow').check();await applyRoute();
  const expected=['仅替换外路距离','最迟 25:10','初始已迟 2000 毫秒','拟启 25:22 · 晚 12000 毫秒'];
  await has('明确沿用四骑同速、原可动、截止与通行',route,...expected);
  await lacks('未证延续不估到达',route,'预计到达');
  for(const [name,page,values] of [['核原局路线','W02',['原局 G1 · 26:22','42 秒','84 距离单位']],['核原局时限','W03',['原局 G1 · 26:22','42 秒','最迟 25:18']]]){
   await click(name);
   await has(name,main,...values);
   await lacks(name+' 未带入 G2',main,'50 秒','最迟 25:10');
   await back('W03');
   await l('#w-borrow:checked').waitFor();
   await has('回退重验 G2 及拟启',route,...expected);
   await check(id,'恢复触发控件 '+page,await focus(),name);
  }
  await l('#w-unpairedRoute').check();await applyRoute();
  await has('撤配对后独立 G2 仍可读',route,'外路未配对','100 距离单位','50 秒');
  await lacks('撤配对后右侧时限停用',route,'最迟','初始已迟','预计到达');
  await has('独立左侧仍核 G1','.w-pair > div:first-child','初始余量 ＋6000 毫秒');
  await l('#w-unpairedRoute').uncheck();await l('#w-borrow').check();await applyRoute();
  await has('重取对应后重新明确比较',route,...expected);
  await sel('routebuild','G1');await applyRoute();
  await has('重选 G1 重新核算',route,'42 秒','最迟 25:18','初始余量 ＋6000 毫秒','拟启 25:22 · 晚 4000 毫秒');
  await act('origin').click();await has('原事件仍为到齐','.m-inspect','26:22','E08.arrive');
  await check(id,'原局渡口镜头与到场时刻',await l('button[data-a=mSpot][data-id=F]').getAttribute('aria-pressed'),'true');
 };
 await runLinked();
 if(width===768||width===1024)return;
 await init('AC065','未给构建的同名词与主动消歧','W01');
 await sel('ver','');await fill('q','斥候');await click('查询');
 await has('未选构建保留输入',main,'先选择要查的构建');
 await check(id,'输入未丢',await l('#w-q').inputValue(),'斥候');
 await sel('ver','G2');await click('查询');
 await has('不限类型查两项',right,'共 2 条','侦察科技','先遣','Technology/t1@1','UnitType/u2@1','旧称「斥候」');
 await act('wOpen').filter({hasText:'u2'}).click();
 await has('选单位仅给本义',main,'先遣 · 单位','UnitType/u2@1','侦察单位');
 await back('W01');
 await sel('kind','Technology');await click('查询');
 await has('限科技仍待点选',right,'共 1 条','Technology/t1@1');await lacks('去同名单位',right,'UnitType/u2@1');
 await act('wOpen').click();await has('选科技核原码',main,'斥候 · 科技','Technology/t1@1','侦察科技');
 await back('W01');await fill('q','空查');await click('查询');
 await has('同构建无命中',right,'G2','当前条件没有命中');
 await fill('q','t1');await click('取消编辑');
 await check(id,'撤编辑不放宽检索',await l('#w-q').inputValue(),'空查');
 await click('清空检索');await has('恢复本构建目录',right,'G2','共 4 条');
 await fill('q','t1');await click('查询');await has('原码查回',right,'Technology/t1@1','共 1 条');
 await init('AC004','另选 G1 按外圈查时长，比较后回原词条');
 await sel('ver','G1');await fill('q','外圈');await click('查询');
 await has('命中有据别名',right,'外路','GameRule/outer1@1','别名「外圈」');
 await act('wOpen').click();
 await has('正文与定位',main,'42000 毫秒','外圈','行 13');
 await click('另试路线条件');
 for(const [v,t] of [['unknown','通行未知'],['closed','封闭 · 不适用'],['clear','42 秒']]){
  await sel('pass',v);await applyRoute();await has('改通行 '+v,route,t);
  if(v!=='clear')await lacks('旧值已撤',route,'42 秒','预计到达');
 }
 await sel('road','near');await applyRoute();await has('假设近路通畅',route,'36 距离单位','18 秒');
 await sel('road','outer');await applyRoute();await click('查看构建差异');
 await has('两端重查，配对后才比较',main,'84 距离单位','100 距离单位','增加 16','多用 8 秒');
 await l('#w-unpaired').check();await has('撤配对并保留两侧',main,'84 距离单位','100 距离单位','未配对');await lacks('无差',main,'增加 16');
 await l('#w-unpaired').uncheck();await has('恢复对应证',main,'增加 16');
 await click('查 G2 路线');await has('右端无借例',main,'50 秒','没有可看的片段');await lacks('无异版',main,'lead 第 2 代');
 await back('W04');await back('W03');await back('W02');
 await l('#w-filterCase').check();
 await has('实战查空保留规则',main,'42000 毫秒','没有可看的片段');
 await l('#w-filterCase').uncheck();await click('查看 lead 第 2 代 · 25:12');
 await has('单独登记案例','main','G1','seat1','map1','lead 第 2 代','observed','1512000 ms');
 await check(id,'时刻截止同窗',((await read('main')).match(/1512000 ms/g)||[]).length,2);
 await lacks('不连同名对象或赛后窗','main','a9','26:22');
 await back('W02');await has('回原词条原字段和位置',main,'外圈','duration','不限类型','code,ref','行 13','42000 毫秒');
 await check(id,'焦点回实例按钮',await focus(),'查看 lead 第 2 代 · 25:12');
 await back('W01');await check(id,'还原检索条件',await l('#w-q').inputValue(),'外圈');
 await init('AC066','海岸同名模板与独立木材配置');
 await fill('q','海岸');await click('查询');await act('wOpen').filter({hasText:'coast1'}).click();
 await has('标准双人小图',main,'A-grid','随机','80×80 格','100 食');
 await sel('profile','w');await has('同包宽图',main,'96×80 格','160 食');
 await sel('profile','c');await has('自定义双人',main,'72×72 格','0 食');
 await click('切到 B-grid 固定模板');await has('同名换包',main,'B-grid','固定','88×88 格','120 食');await lacks('撤旧尺寸',main,'72×72 格');
 await back('W02');
 await has('恢复原包和默认依据',main,'72×72 格','100 木','同版默认 /defaultWood');
 await sel('wood','100');await has('同签名独立来源',main,'100 木','显式输入 wood','签名与有据默认相同');
 await l('#w-noWood').check();await has('撤默认不连带显式值',main,'100 木','显式输入 wood');
 await sel('wood','0');await has('显式零',main,'0 木','签名独立');
 await sel('wood','default');await has('默认无证待核',main,'默认值待核');await lacks('不补零',main,'0 木');
 await l('#w-noWood').uncheck();await click('查看依据 · 初始木材');
 await has('补同版配置后查回原件','#pbody','/cfg','/defaultWood','木材 100');
 await click('回原字段');
 await init('AC069','科技共用先修与槽占用','W03');
 const left=await read('.w-pair > div:first-child');
 await has('双槽基线',right,'42 秒','余 3000 毫秒','A · 槽 1 · 0～12000','B · 槽 1 · 12000～32000','C · 槽 2 · 12000～42000','余 0 食 0 金');
 await sel('slot','1');
 await check(id,'草稿撤出旧右列，左列不动',[await l(right).isVisible(),await read('.w-pair > div:first-child')],[false,left]);
 await apply();await has('单槽不可并行',right,'62 秒','晚 17000 毫秒','C · 槽 1 · 32000～62000');
 await l('#w-done').check();await apply();await has('A 已生效不重复扣费',right,'50 秒','晚 5000 毫秒','余 40 食 0 金','B · 槽 1 · 0～20000');await lacks('不重排 A',right,'A · 槽');
 await sel('slot','2');await apply();await has('恢复双槽，依旧跳过 A',right,'30 秒','余 40 食 0 金');
 await l('#w-done').uncheck();await click('取消编辑');await has('恢复上次已确认值',right,'30 秒','A 已生效');
 await click('重置为左列');await has('重取初始双槽',right,'42 秒','C · 槽 2 · 12000～42000');
 for(const [ms,end,verdict] of [[30000,'50 秒','晚 5000'],[25000,'45 秒','恰好达标'],[25001,'45.001 秒','晚 1 毫秒']]){
  await fill('free',ms);await apply();await has('延迟槽二至 '+ms,right,end,verdict,'C · 槽 1 · 12000～42000','B · 槽 2 · '+ms);
 }
 await init('AC070','乙单独 D 与文明缺失');
 await click('重置为左列');await sel('civ','b');await apply();
 await has('乙原额不足',right,'缺 40 金','B 与 C 互斥','独立 D');
 await fill('gold',100);await apply();await has('乙按时',right,'45 秒','恰好达标','余 90 食 0 金','D · 槽 1 · 0～45000');
 await fill('deadline',44999);await apply();await has('缩短一毫秒',right,'晚 1 毫秒');
 await click('重置为左列');await sel('civ','?');await apply();await has('文明未证',right,'文明待核');await lacks('不代选',right,'禁用','可达标');
 await click('重置为左列');await has('恢复甲',right,'42 秒','余 3000 毫秒');
 await check(id,'独立左列全程未变',await read('.w-pair > div:first-child'),left);
 await init('AC072','逐项切换目标、结算时点与生效证');
 await click('单位与建筑');
 for(const [dest,pair] of [['building',[13,16]],['unit',[7,10]]]){
  await sel('target',dest);
  for(const [i,h] of ['4999','5000'].entries()){
   await sel('hit',h);await applyHit();
   const val=Math.floor((Math.max(0,8+2*i-3)+(dest==='building'?6-2:0))*3/2);
   assert.equal(val,pair[i]);
   await has('独算 '+dest+' · '+h,right,h+' 毫秒','＝'+val+' hp');
  }
 }
 await l('#w-noTime').check();await applyHit();await has('清生效点',right,'生效时点待核');await lacks('撤相依值',right,'10 hp');
 await l('#w-noTime').uncheck();await sel('target','building');await l('#w-unordered').check();await applyHit();
 await has('同刻先后未证',right,'13 或 16 hp','同刻顺序未知');
 await l('#w-unordered').uncheck();await applyHit();await click('查看依据 · 右侧单弹');
 await has('靶楼原始通道','#pbody','armorBuilding','order','tech','5000 毫秒生效');
 await click('回原字段');await click('查升级原条');await click('查看依据 · 升级生效');
 await has('升级依据返回实体','#pbody','stats-upgrade','加 2 hp','5000 毫秒');
 await click('回原字段');await back('W03');await has('重查当前修订右侧值',right,'16 hp');
 await init('AC012','由左 G1 旧图发起显示勘误','W04');
 await click('核 G1 单弹旧显示');await has('保留独立旧图和当前计算',main,'显示修订 1','左侧旧值 · 13 hp','16 hp');
 await act('wErratum').click();
 await has('校对侧别、实得和可见依据','#pbody','UnitType/archer@1','BuildingType/target@1','attack / armorBuilding / order / tech','请求 5000','误取 4999','实得 13 hp','步长 1 hp');
 await l('#panel [name=steps]').fill('左侧建筑，先读 4999 后读 5000');
 await p.keyboard.press('Escape');await has('未保存先确认','#pbody','尚未提交');
 await click('继续编辑');await click('预览勘误');
 await has('本人草稿复算、影响和未提报状态','#pbody','实得 13 hp · 预期 16 hp','左侧建筑，先读 4999 后读 5000','⌊(5＋4)×3/2⌋＝13 hp','⌊(7＋4)×3/2⌋＝16 hp','本人读到这次旧显示的比较栏','尚未提交');
 await click('取消预览，回原字段');
 await check(id,'退出全部勘误层，焦点回旧字段',[await l('#panel').isVisible(),await focus()],[false,'左侧旧值 · 13 hp']);
 await lacks('无回执与草稿残留',main,'左侧建筑，先读','已受理');
 await act('wErratum').click();await has('重开校验当前值','#pbody','当前修订核验值 16 hp');
 await click('放弃草稿');await click('重新核对当前修订');
 await has('重读未改历史',main,'左侧旧值 · 13 hp','当前修订 · 16 hp','旧图仍保留');
 await init('AC073','独立谱系两册，按组回查生命','W04');
 await click('单位谱系');await has('同域延续',group,'a 40 hp','a2 42 hp','增加 2 hp');
 for(const [k,n] of [['a',40],['a2',42]]){
  await click('查 '+k+' · '+n+' hp');await click('查看依据 · 生命');await has('成员 '+k+' 原值','#pbody','/hp/'+k,n+' hp');
  await click('回原字段');await back('W04');
 }
 await sel('line','noa');await has('撤配对',group,'未配对','40 hp','42 hp');await lacks('停差',group,'增加 2 hp');
 await sel('line','full');await has('补关系再比',group,'增加 2 hp');
 await click('下一组');await has('独立拆分',group,'b · 50 hp','陆支 b1','海支 b2');
 await check(id,'翻至 B 组自动定位左侧对象',await focus(),'b · 50 hp，选择分支');
 const pos=await p.evaluate(()=>Math.round(scrollY));
 await p.keyboard.press('Enter');await click('取消选支');
 await check(id,'取消回 b 50 及滚动行',[await focus(),await p.evaluate(()=>Math.round(scrollY))],['b · 50 hp，选择分支',pos]);
 for(const [k,n,label] of [['b1',30,'陆支 b1'],['b2',22,'海支 b2']]){
  await act('wSplit').click();await click(label);await has('只取所选支',group,'查 '+k+' · '+n+' hp');
  await lacks('不加总或差分',group,'52 hp','28 hp');
  await click('查 '+k+' · '+n+' hp');await has('回查 '+k,main,'UnitType/'+k+'@1',n+' hp');await back('W04');
 }
 await l('#w-focusB').check();await has('焦点取整组',group,'b · 50 hp','陆支 b1','海支 b2');await has('只此一组',main,'第 1 / 1 页');
 await l('#w-focusB').uncheck();await click('下一组');await click('查 cd · 25 hp');
 await has('合并后继',main,'cd · 单位生命','25 hp');
 for(const [k,n] of [['c',12],['d',16]]){
  await click('查 '+k+' · '+n+' hp');await click('查看依据 · 生命');await has('前身 '+k,'#pbody','/hp/'+k,n+' hp');
  await click('回原字段');await back('W02');await l('button[data-a=goto]').filter({hasText:'查 c · 12 hp'}).waitFor();
 }
 await back('W04');await has('保留原组',group,'C · 合并');await lacks('前身不求和',group,'28 hp');
 await l('#w-omitMerge').check();await has('缺海支停止完整合并',group,'合并关系待核');await lacks('缺海支不挂合并回查',group,'查 cd · 25 hp');
 await click('补丁生效范围');await has('撤合并无权改变补丁边界','#w-release','适用乙版');
 await click('单位谱系');await l('#w-omitMerge').uncheck();await has('补齐移交后重核',group,'C · 合并','查 cd · 25 hp');
 await sel('line','deny');await has('模拟目录失权',main,'当前内容不可用');await lacks('无侧别、数量及旧生命',main,'25 hp','G1','右侧','谱右');
 await click('以新许可重开独立目录');await has('重查首组',group,'增加 2 hp');
 await mark(id,'单独核补丁生效时刻，不能以合并前身代证');
 await click('补丁生效范围');await has('原局版本断点保留',main,'中间补丁未证','2026-12-29 UTC');
 const window='#w-release';
 const fingerprint=async version=>{
  const value='教学|同域|'+version+'|1|standard';
  await has(version+'版启用构建指纹','#pbody',value,require('node:crypto').createHash('sha256').update(value).digest('hex'));
 };
 await sel('stampChoice','37799');await has('切换前一秒',window,'适用甲版','[10:00, 10:30)');
 await click('查看依据 · 甲版生效');await has('旧端原证','#pbody','生效表第 1 行','[10:00, 10:30) UTC');await fingerprint('甲');await click('回原字段');
 await sel('stampChoice','37800');await has('边界读取',window,'适用乙版','[10:30, 11:00)');
 await l('#w-omitPatch').check();await has('缺补丁停投',window,'当前时刻缺补丁生效证','不退回甲');
 await lacks('不能借旧证继续',window,'适用甲版','适用乙版');
 await l('#w-omitPatch').uncheck();await has('补证后从断点恢复',window,'适用乙版');
 await click('查看依据 · 乙版生效');await has('恢复后原证','#pbody','生效表第 2 行','[10:30, 11:00) UTC','启用回执');await fingerprint('乙');await click('回原字段');
 await sel('stampChoice','39600');await has('失效时刻不含末端',window,'超出演练覆盖时段');

 await mark(id,'同一设备切换访客，只查公开教材');
 const access=()=>l('#app [data-a=access]').click();
 await access();await click('切换到访客乙');await act('svIdentity').filter({hasText:'合成示例'}).click();
 await click('构建变化');await lacks('访客无编辑错例',main,'核 G1 单弹旧显示');
 await click('单位谱系');await has('私册不可见',main,'当前内容不可用');await lacks('不泄露端点',main,'40 hp','42 hp','pedigree-book-L');
 await access();await click('切回教甲');await click('构建变化');await click('单位谱系');
 await has('教甲重新选取资料',group,'a 40 hp','a2 42 hp','增加 2 hp');


 // 第二版复验。跨页与前进后退均只以原型可见结果为据。
 const history=async(dir,to)=>{await (dir==='前进'?p.goForward():p.goBack());await p.waitForURL('**#'+to);await p.locator('#main h1').waitFor()};
 const prior=to=>history('后退',to),forward=to=>history('前进',to);
 const one=async (label,id,value)=>check('AC004',label,await l('#w-'+id).isChecked(),value);
 const identity=async()=>[await l('#w-rec').inputValue(),await l('#w-release').inputValue(),await l('#w-order').inputValue(),await l('#w-prep').inputValue(),await l('#w-start').inputValue()];
 await init('AC004','C05 正向。W01 外圈，W03 明确换距后，W04 撤配对再回到旧比较','W01');
 await click('外圈 · G1');await act('wOpen').click();await click('另试路线条件');
 await sel('routebuild','G2');await l('#w-borrow').check();await applyRoute();
 await has('换距受证',route,'最迟 25:10','初始已迟 2000 毫秒');
 await click('查看构建差异');await l('#w-unpaired').check();await has('撤配对',main,'未配对');
 await back('W03');
 await has('旧视图保留独立右端',route,'外路未配对','100 距离单位','50 秒');
 await lacks('历史不代授比较许可',route,'最迟 25:10','初始已迟','拟启');
 await lacks('停出站推演和比较',main,'带此假设去推演','查 G2 时限条件');
 await check(id,'带入已清，等待重新核实',await l('#w-borrow').isDisabled(),true);
 await forward('W04');await lacks('浏览器前进不复位',main,'增加 16','多用 8 秒');
 await prior('W03');await one('回原比较仍标失配','unpairedRoute',true);
 await click('构建变化');await has('主动重开仍停用',main,'未配对','84 距离单位','100 距离单位');
 await l('#w-unpaired').uncheck();await has('W04 补配对后重读',main,'增加 16','多用 8 秒');
 await prior('W03');await one('补证后旧假设仍需确认','borrow',false);
 await lacks('新许可不代确认旧假设',route,'最迟 25:10');
 await l('#w-borrow').check();await applyRoute();await has('显式重算',route,'初始已迟 2000 毫秒');
 await mark(id,'C05 反向。旧版推演和知识页入站后在资料页撤配对');
 await click('带此假设去推演');await has('进入 B02','main','G2','已迟 2 秒');
 await click('查 G2 条件');await click('确认沿用条件');await has('进入 K02','main','已迟 2 秒');
 await click('比较两版规则');await l('#w-unpairedRoute').check();await applyRoute();
 await has('W03 反向撤配对',route,'外路未配对');
 await back('K02');await has('K02 仅可独立查阅','main','两版外路未配对');
 await lacks('K02 旧比较已停','main','已迟 2 秒','确认沿用条件');
 await prior('B02');await has('B02 停旧分支','main','外路对应依据待补');await lacks('无个人推算','main','已迟 2 秒','最迟启动');
 await forward('K02');await forward('W03');await click('查看构建差异');await one('W04 新进入携当前事实','unpaired',true);
 await lacks('两端可见，差量停用',main,'增加 16','多用 8 秒');await click('查 G2 路线');await click('另试路线条件');
 await one('新题初始化也不沿用旧权','unpairedRoute',true);await lacks('读 50 秒不自动试算',route,'25:10');
 await l('#w-unpairedRoute').uncheck();await applyRoute();await back('W02');await prior('W04');
 await has('反向补证后复查版差',main,'增加 16','多用 8 秒');
 await prior('W03');await prior('K02');await has('新代须 K02 重新确认','main','重新确认');
 await prior('B02');await has('新代须 B02 重新确认','main','重新确认');
 await init('AC065','撤更名原文，旧称路径失效，保留独立规范名与科技','W01');
 await click('斥候 · G2');await act('wOpen').filter({hasText:'先遣'}).click();
 await click('查更名与生命变化');await has('更名对照有效',main,'增加 5 hp');
 await l('#w-noRename').check();await has('撤原文保留端点',main,'未配对','u1 · 30 hp','u2 · 35 hp');
 await back('W02');await has('旧称详情已过期',main,'原入口已失效');await lacks('旧命中不供定位',main,'UnitType/u2@1','旧称「斥候」');
 await prior('W01');await has('回未限类型仅余科技',right,'Technology/t1@1','共 1 条');await lacks('无旧称命中',right,'UnitType/u2@1');
 await forward('W02');await has('浏览器前进也未复活',main,'原入口已失效');
 await forward('W04');await lacks('历史比较不可用',main,'增加 5 hp');
 await prior('W02');await click('重查原检索');await has('主动重查只给 t1',right,'Technology/t1@1','共 1 条');
 await fill('q','先遣');await click('查询');await act('wOpen').click();await has('有权规范名可重选',main,'UnitType/u2@1');
 await lacks('规范名不附无据别名',main,'旧称「斥候」');await click('查更名与生命变化');
 await has('重新查询不偷补原文',main,'生命差待核');await lacks('无差量',main,'增加 5 hp');
 await l('#w-noRename').uncheck();await has('重核原文后可比',main,'增加 5 hp');
 await click('资料索引');await click('斥候 · G2');await has('新检索重取两条',right,'共 2 条','先遣','侦察科技');
 await init('AC073','查左册 a 后另开目录失权，再从历史和主动入口核对','W04');
 await click('单位谱系');await click('查 a · 40 hp');await click('构建变化');await click('单位谱系');await sel('line','deny');
 const shut=async text=>{
  await has(text,main,'当前内容不可用');
  await lacks('无旧组、侧别、生命或关系',main,'谱左','谱右','40 hp','42 hp','增加 2','组关系','pedigree-book');
 };
 await back('W02');await shut('原成员拒读');await prior('W04');await shut('退两页仍无目录许可');
 await forward('W02');await shut('前进也不能开旧成员');await forward('W04');await shut('前进复核目录');
 await click('以新许可重开独立目录');await has('新许可落在首组',group,'增加 2 hp');
 await prior('W02');await shut('旧成员代次不兼容');await prior('W04');await shut('旧目录须重选');
 await click('重新选择独立目录');await click('查 a · 40 hp');await has('新许可下重新选取',main,'40 hp','谱左');
 await back('W04');await click('下一组');await click('下一组');await click('查 cd · 25 hp');await has('合并基线',main,'查 c · 12 hp','查 d · 16 hp');
 await prior('W04');await l('#w-omitMerge').check();await forward('W02');
 await has('撤海支，旧 cd 生命独立可查',main,'25 hp','合并关系待核');
 await lacks('浏览器前进无完整前身',main,'查 c · 12 hp','查 d · 16 hp','分别核前身');
 await click('构建变化');await click('单位谱系');await click('下一组');await click('下一组');
 await has('新开同组仍缺移交',group,'合并关系待核');await l('#w-omitMerge').uncheck();
 await click('查 cd · 25 hp');await has('新选后重查完整前身',main,'查 c · 12 hp','查 d · 16 hp');
 await init('AC066','两份独立配置的默认撤补，同包主动和历史重开','W01');
 await fill('q','海岸');await click('查询');await act('wOpen').filter({hasText:'coast1'}).click();await l('#w-noWood').check();
 await has('A 无默认',main,'A-grid 独立配置练习','默认值待核');
 await click('切到 B-grid 固定模板');await has('B 默认独立',main,'B-grid 独立配置练习','100 木','/defaultWood');
 await click('切到 A-grid 随机模板');await has('主动切回 A 不补证',main,'A-grid 独立配置练习','默认值待核');
 await prior('W02');await l('#w-noWood').check();await has('撤 B 默认',main,'B-grid 独立配置练习','默认值待核');
 await forward('W02');await l('#w-noWood').uncheck();await has('只补 A',main,'A-grid 独立配置练习','100 木');await prior('W02');
 await has('B 依旧待核',main,'B-grid 独立配置练习','默认值待核');await prior('W02');await has('首个 A 也已复核',main,'100 木');
 await init('AC038','C06 只缺送达，G2 以其余已知下界排除交接','W03');
 await click('路线与交接');await sel('routebuild','G2');await l('#w-borrow').check();await sel('rec','missing');await applyRoute();
 await has('G2 确定迟到但首可动和精确余量待核',route,'最迟 25:10','至少迟 2000 毫秒','缺收报依据','精确余量待核');
 await lacks('不写精确起点和预计',route,'首可动 25:12','预计到达','初始已迟');
 await click('带缺项核对时限');await has('B02 继承缺口和排除','main','外路必迟','至少迟 2 秒','缺送达');await back('W03');
 await sel('routebuild','G1');await sel('prep','6000');await applyRoute();await has('额外准备 6000，等号仍待核',route,'最迟 25:12','机会待核','精确余量待核');
 await lacks('无独立否决',route,'排除按期交接','预计到达');
 await sel('prep','6001');await applyRoute();await has('多 1 毫秒即有否决',route,'最迟 25:11.999','至少迟 1 毫秒','精确余量待核');
 await sel('prep','0');await sel('release','beyond');await applyRoute();await has('送达缺、释放 25:41',route,'至少迟 23000 毫秒','可证下界 25:41','缺收报');
 await sel('rec','late');await sel('release','missing');await applyRoute();await has('变体 · 收报 25:22、释放缺',route,'至少迟 4000 毫秒','可证下界 25:22','缺释放');
 await sel('release','now');await sel('start','1522000');await sel('routebuild','G2');await l('#w-borrow').check();await applyRoute();
 await has('补证后精确首动',route,'首可动 25:22','初始已迟 12000 毫秒');
 await click('带此假设去推演');await has('W03 到 B02','main','最早可动 25:22','已迟 12 秒');
 await click('查 G2 条件');await has('K02 确认之前先展示拟沿用条件','#k-inherit','25:22 / 25:12','额外准备','0 毫秒');
 await click('确认沿用条件');await has('K02 同案计算','main','首可动 25:22','已迟 12 秒');
 await click('比较两版规则');await check(id,'K02 到 W03 保留五项，仍需显式应用',await identity(),['late','now','known','0','1522000']);
 await lacks('先独立查 G2',route,'最迟 25:10');await l('#w-borrow').check();await applyRoute();
 await has('主动复核保留 25:22',route,'最迟 25:10','首可动 25:22','初始已迟 12000 毫秒');
 await click('查 G2 时限条件');await has('由资料回 K02 沿用条件需再确认','#k-inherit','25:22 / 25:12');
 await click('确认沿用条件');await click('查外路');await click('另试路线条件');
 await check(id,'经 W02 同样传递条件',await identity(),['late','now','known','0','1522000']);
 await init('AC069','复审另算甲 A 已生效，第二槽在尾段内释放','W03');
 await l('#w-done').check();await fill('free',15999);await fill('deadline',35998);await apply();
 await has('第一槽先排 C，独立算 max(30000,15999+20000)',right,'35.999 秒','晚 1 毫秒','C · 槽 1 · 0～30000','B · 槽 2 · 15999～35999');
 await fill('deadline',35999);await apply();await has('多 1 毫秒即压线',right,'恰好达标');
 await init('AC070','复审另算乙替代路线只缺 1 金');
 await click('重置为左列');await sel('civ','b');await fill('gold',99);await apply();await has('乙独立 D',right,'缺 1 金','独立 D');
 await init('AC072','复审另算建筑额外攻击降到 4，同刻撤序');
 await click('单位与建筑');await sel('extra','4');await sel('hit','5000');await l('#w-unordered').check();await applyHit();
 await has('基础通道 5 或 7，建筑额外 2，再乘 1.5',right,'同刻顺序未知','10 或 13 hp');
 await init('AC073','撤目录、换人、重进教学空间后不可自动取得原许可','W04');
 await click('单位谱系');await sel('line','deny');await shut('先证停用');
 await access();await click('切换到访客乙');await act('svIdentity').filter({hasText:'合成示例'}).click();
 await click('构建变化');await click('单位谱系');await shut('访客不获私册');
 await check(id,'访客无权自授新许可',await act('wReopen').count(),0);
 await access();await click('切回教甲');await click('构建变化');await click('单位谱系');
 await shut('身份恢复仍需重取许可');await click('以新许可重开独立目录');await has('明确重取后新开',group,'a 40 hp','增加 2 hp');


 // 三题分别保留已应用条件与尚未提交的编辑，旧配对以当前可用性重查。
 const reset=()=>click('重置为左列'),tech=()=>click('文明与科技'),hit=()=>click('单位与建筑'),road=()=>click('路线与交接');
 const live=async(...keys)=>Promise.all(keys.map(k=>l('#w-'+k).inputValue()));
 const flags=async(...keys)=>Promise.all(keys.map(k=>l('#w-'+k).isChecked()));
 const entry=async()=>[await identity(),await live('routebuild','road','pass'),await flags('borrow','open')];
 const edited=async()=>[await l(right).isVisible(),await l('#w-draft').isVisible()];
 await init('AC069','R08 先改科技槽和 G2 路线，重置单弹只恢复当前列','W03');
 await has('R08 三题重置范围可见',main,'各题分别保留输入','重置只恢复当前题的右列');
 await sel('slot','1');await apply();
 await road();await sel('routebuild','G2');await l('#w-borrow').check();await sel('prep','6001');await sel('start','1522000');await applyRoute();
 const expRoute=[['now','now','known','6001','1522000'],['G2','outer','clear'],[true,false]];
 await check(id,'R08 G2 独立条件',await entry(),expRoute);
 await hit();await sel('target','unit');await sel('hit','5000');await applyHit();await has('R08 重置前单弹',right,'5000 毫秒','＝10 hp');
 await reset();await check(id,'R08 单弹恢复左列输入',await live('target','hit','extra'),['building','4999','6']);
 await has('R08 单弹恢复左列值',right,'4999 毫秒','＝13 hp');
 await tech();await check(id,'R08 单槽控件仍显示 1',await live('slot'),['1']);
 await has('R08 单槽仍按排程重读',right,'62 秒','晚 17000 毫秒','C · 槽 1 · 32000～62000');
 await road();await check(id,'R08 未丢换距、拟启或准备',await entry(),expRoute);
 await has('R08 按 G2 50 秒加准备 6001 毫秒复算',route,'最迟 25:03.999','初始已迟 8001 毫秒','拟启 25:22 · 晚 18001 毫秒');
 await init('AC072','R08 改单弹并重置科技，保留同刻待核与路线选择');
 await hit();await sel('target','unit');await sel('hit','5000');await l('#w-unordered').check();await applyHit();
 await tech();await reset();await has('R08 科技恢复双槽',right,'42 秒','余 3000 毫秒');
 await hit();await has('R08 同刻未证不给单值',right,'同刻顺序未知','7 或 10 hp');
 await road();await check(id,'R08 重置科技也未丢路线',await entry(),expRoute);
 await init('AC070','R08 改乙文明后重置路线，三题草稿、取消、已应用分别回查');
 await tech();await sel('civ','b');await fill('gold',100);await apply();await fill('gold',99);
 await hit();await l('#w-noTime').check();
 await road();await reset();await check(id,'R08 路线恢复左侧 G1',await entry(),[['now','now','known','0','1512000'],['G1','outer','clear'],[false,false]]);
 await has('R08 回到 G1 时限',route,'42 秒','最迟 25:18','初始余量 ＋6000 毫秒');
 await tech();await check(id,'R08 草稿 99 仍在，旧值已隐',[await live('civ','gold'),await edited()],[['b','99'],[false,true]]);
 await click('取消编辑');await check(id,'R08 恢复乙已应用 100 金',await live('civ','gold'),['b','100']);
 await has('R08 恢复乙按时',right,'45 秒','恰好达标','D · 槽 1 · 0～45000');
 await hit();await check(id,'R08 单弹草稿未被他题取消或重置',[await flags('unordered','noTime'),await edited()],[[true,true],[false,true]]);
 await click('取消编辑');await has('R08 恢复单弹原歧义',right,'7 或 10 hp');
 await init('AC004','R08 路线草稿与已应用比较遇配对失效，重置不重授','W03');
 await road();await sel('routebuild','G2');await l('#w-borrow').check();await applyRoute();
 await sel('prep','6000');await hit();await reset();await road();
 await check(id,'R08 有效的路线草稿仍显示，计算与出站动作收起',[await identity(),await edited(),await l('#w-route-links').isVisible()],[['now','now','known','6000','1512000'],[false,true],false]);
 await hit();await click('构建变化');await l('#w-unpaired').check();await back('W03');await reset();await road();
 await check(id,'R08 撤证后旧草稿、旧借用均已清',[await flags('unpairedRoute','borrow'),await edited(),await live('routebuild','prep')],[[true,false],[true,false],['G2','0']]);
 await has('R08 告知变更并保留独立行程',main,'外路配对依据已变化','外路未配对','100 距离单位','50 秒');
 await lacks('R08 撤证不可沿用',route,'最迟','初始已迟','拟启');
 await reset();await sel('routebuild','G2');await applyRoute();
 await check(id,'R08 重置路线仍无配对',await l('#w-borrow').isDisabled(),true);
 await has('R08 再入 G2 仅独立资料',route,'外路未配对','50 秒');
 await click('查看构建差异');await l('#w-unpaired').uncheck();await prior('W03');await l('#w-borrow').check();await applyRoute();
 await has('R08 显式恢复后可重算',route,'最迟 25:10','初始已迟 2000 毫秒');
 await tech();await click('构建变化');await l('#w-unpaired').check();await l('#w-unpaired').uncheck();await prior('W03');await reset();await road();
 await check(id,'R08 同窗撤补后旧代次不能代替确认',await flags('unpairedRoute','borrow'),[false,false]);
 await lacks('R08 旧比较失效，需重核',route,'最迟','初始已迟');
 await init('AC036','R08 G2 从 W04 入站，未应用先换题，恢复原构建','W04');
 await click('查 G2 路线');await click('另试路线条件');await hit();await reset();await road();
 await check(id,'R08 未动过的 G2 入站也保留',await live('routebuild'),['G2']);
 await has('R08 独立 G2 距离',route,'100 距离单位','50 秒','仅查 G2 定义');
 await lacks('R08 无申请不出时限',route,'最迟','初始已迟');
 await init('AC038','R03 仅冻结 FG-03 后从图谱进入外路，换题、重置与重入 W04 经 B02 回核同批','M01');
 await l('input[name=q]').fill('FG-03');
 for(const t of ['查询','全选本次结果','预览研究样本','确认冻结并比较','03 改近路','按局','只看反例'])await click(t);
 const readBatch=async label=>{
  const selection=await l('[data-a=mStudyUnit][aria-pressed=true],[data-a=mStudyPath][aria-pressed=true],[data-a=mStudyFilter][aria-pressed=true]').allInnerTexts();
  await check(id,'R03 '+label,[await l('.st-rates strong').allInnerTexts(),selection.sort(),await l('.st-records .st-row button').allInnerTexts()],[['0/1','0/1','1/1'],['03 改近路','按局','只看反例'].sort(),['FG-03/A']]);
 };
 await readBatch('单局分母与当前筛选');
 await click('去图谱查分母');await l('#k-node-2').click();await click('查外路规则');await click('另试路线条件');
 await sel('routebuild','G2');await l('#w-borrow').check();await applyRoute();
 await has('R03 单立 G2 换距',route,'最迟 25:10','初始已迟 2000 毫秒');
 await lacks('R03 G2 无 G1 研究结论',main,'FG-03','03 改近路','1/1');
 await tech();await sel('slot','1');await apply();await hit();await reset();await road();
 await has('R03 R08 仍为单题换距',route,'最迟 25:10','初始已迟 2000 毫秒');
 await reset();await has('R03 R08 回原 G1 合法条件',route,'最迟 25:18','初始余量 ＋6000 毫秒');
 await click('查看构建差异');await click('查 G1 路线');await click('另试路线条件');
 await click('带此假设去推演');await click('查时限判断');
 await check(id,'R03 经 W04、W02、W03、B02 回原判断',[await l('.st-rates strong').allInnerTexts(),await read('.st-knowledge h3')],[['0/1','0/1','1/1'],'跨局对照 · 所选 FG-03 · 03 改近路']);
 await click('查看跨局研究');await readBatch('保留 03 改近路、按局、只看反例');
 await init('AC036','R08 外路配对变化不能废弃近路草稿','W03');
 await road();await sel('routebuild','G2');await sel('road','near');await sel('pass','closed');
 await tech();await click('构建变化');await l('#w-unpaired').check();await prior('W03');await reset();await road();
 await check(id,'R08 外路撤证，独立近路仍在编辑',[await live('routebuild','road','pass'),await edited()],[['G2','near','closed'],[false,true]]);
 await applyRoute();await has('R08 应用原近路封锁',route,'近路封锁','封闭 · 不适用');
 await sel('pass','clear');await applyRoute();await has('R08 再把近路改为通畅',route,'36 距离单位','18 秒','仅查 G2 定义');
 await sel('road','outer');await applyRoute();await has('R08 由近路转外路仍禁比较',route,'外路未配对','50 秒');
 await init('AC069','R08 延迟释放时选串行，重置另一题再看结果','W03');
 await l('#w-done').check();await fill('free',31500);await fill('deadline',49999);await apply();await hit();await reset();await tech();
 await has('R08 串行 50000 优于 51500，截止前差 1 毫秒',right,'50 秒','晚 1 毫秒','C · 槽 1 · 20000～50000');
 await init('AC070','R08 乙独立 D 无需食物，重置外路再看');
 await reset();await sel('civ','b');await fill('food',0);await fill('gold',100);await apply();await road();await reset();await tech();
 await has('R08 零食百金恰达',right,'45 秒','恰好达标','余 0 食 0 金','D · 槽 1 · 0～45000');

 // 13C8 · 原构建、原词、类型和允许别名必须与每次返回时真正有权的行相符。
 await init('AC065','R5 R6 只查 G2 单位，直接关闭与续读后关闭分别验证','W01');
 const original=l('#app [data-a=access]'),keep=l('#panel [data-a=svContinue][data-id=knowledge]');
 const settle=()=>p.evaluate(async()=>{await document.fonts.ready;await new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done())))});
 const scan=async()=>[new URL(p.url()).hash,...await live('ver','kind','q'),...await flags('noAlias'),
  await l('#w-computed .w-row small').allInnerTexts(),await l(right).isVisible()];
 const g2=['#W01','G2','UnitType','斥候',false,['UnitType/u2@1'],true];
 const empty=['#W01','G2','UnitType','斥候',false,[],true];
 const deskRows=()=>l('#panel details[id^=svAt-][open]').evaluateAll(nodes=>nodes.map(n=>n.id).sort());
 async function openDesk(tag){
  await access();await l('#pbody [data-a=desk]').click();
  await check(id,'R5 '+tag+' 初始全关且无私注',[await read('#ptitle'),await deskRows(),await l('#svNote').inputValue(),await keep.innerText()],['我的学院',[],'','继续读外路启动窗口']);
  await l('#svNote').fill('临时备注应清空');
 }
 async function closeDesk(tag,source,escape){
  if(escape)await p.keyboard.press('Escape');else await l('#panel [aria-label="关闭当前层"]').click();
  await settle();
  await check(id,'R5 '+tag+' 仅关一次，原触发点命中，资料与原条件相符',[await l('#panel[open]').count(),await l('#svNote').count(),await original.evaluate(e=>{
   const b=e.getBoundingClientRect();
   return e===document.activeElement&&b.left>=0&&b.right<=innerWidth&&b.top>=0&&b.bottom<=innerHeight&&e.contains(document.elementFromPoint(b.left+b.width/2,b.top+b.height/2))
  }),await scan()],[0,0,true,source]);
 }

 async function roundTrip(tag,source,escape){
  await openDesk(tag);
  await keep.click();await p.waitForURL('**#K01');
  await has('R5 '+tag+' G1 只读知识条件','main','外路启动窗口','25:18','G1');
  await lacks('R5 '+tag+' 未借 W01 检索','main','UnitType/u2@1','Technology/t1@1','临时备注应清空');
  await prior('W01');await l('#panel[open]').waitFor();await settle();
  const observed=await keep.evaluate(e=>{
   const row=e.closest('.sv-row'),detail=row.querySelector('details'),body=detail.querySelector('p');
   const dialog=e.closest('dialog'),header=dialog.querySelector('.panel-head').getBoundingClientRect(),d=dialog.getBoundingClientRect();
   const a=e.getBoundingClientRect(),r=row.getBoundingClientRect(),css=getComputedStyle(e),w=parseFloat(css.outlineWidth);
   const minX=Math.max(0,d.left+dialog.clientLeft),maxX=Math.min(innerWidth,d.left+dialog.clientLeft+dialog.clientWidth);
   const minY=Math.max(0,d.top+dialog.clientTop,header.bottom),maxY=Math.min(innerHeight,d.top+dialog.clientTop+dialog.clientHeight);
   const fits=(b,m=0)=>b.left-m>=minX&&b.right+m<=maxX&&b.top-m>=minY&&b.bottom+m<=maxY;
   return [row.querySelector('strong').innerText,detail.id,detail.open,body.checkVisibility({visibilityProperty:true,opacityProperty:true})&&body.innerText.includes('K3 · 外路启动窗口'),
    e===document.activeElement,e.contains(document.elementFromPoint(a.left+a.width/2,a.top+a.height/2)),
    w>0&&css.outlineStyle!=='none'&&css.outlineColor!=='rgba(0, 0, 0, 0)'&&fits(a,w+parseFloat(css.outlineOffset)),
    fits(r.height<=maxY-minY?r:row.querySelector('strong').getBoundingClientRect())]
  });
  await check(id,'R5 R6 '+tag+' 同次退回，详情、命中、焦点环、行、底页、私注同验',
   [await read('#ptitle'),await deskRows(),observed,await scan(),await l('#svNote').inputValue()],
   ['我的学院',['svAt-knowledge'],['外路启动窗口','svAt-knowledge',true,true,true,true,true,true],source,'']);
  await closeDesk(tag,source,escape);
 }
 await sel('ver','G2');await sel('kind','UnitType');await fill('q','斥候');await click('查询');
 await check(id,'R5 仅单位有旧称命中',await scan(),g2);
 await openDesk('没有续读');await closeDesk('没有续读',g2,true);
 await roundTrip('旧称可用',g2,false);
 await act('wOpen').click();await click('查更名与生命变化');await l('#w-noRename').check();
 await prior('W02');await has('R5 撤更名原入口失效',main,'原入口已失效');
 await prior('W01');await check(id,'R5 原分类下确为空集，不放宽为不限类型',await scan(),empty);
 await has('R5 缺旧称保留构建',right,'G2','当前条件没有命中');
 await roundTrip('撤旧称回空集',empty,true);
 await lacks('R5 退回不代选同名科技或旧称',right,'Technology/t1@1','UnitType/u2@1','UnitType/u1@1');

 await sel('ver','G1');await l('#w-noAlias').check();await click('查询');
 const g1=['#W01','G1','UnitType','斥候',true,['UnitType/u1@1'],true];
 await check(id,'R5 另选 G1 规范名仍独立可读',await scan(),g1);
 await openDesk('仅查规范名');await closeDesk('仅查规范名',g1,false);
 await sel('ver','G2');await click('查询');
 await check(id,'R5 只换构建再查，保留类型与规范名限定',await scan(),['#W01','G2','UnitType','斥候',true,[],true]);
 await fill('q','先遣');await click('查询');await act('wOpen').click();
 await has('R5 规范名重取 G2 仍可辨认',main,'先遣 · 单位','UnitType/u2@1');
 await lacks('R5 规范名重查不恢复旧称',main,'旧称「斥候」');
 await click('查更名与生命变化');await l('#w-noRename').uncheck();
 await prior('W02');await prior('W01');await fill('q','斥候');await click('查询');
 await check(id,'R5 补证仍尊重仅用规范名选项',await scan(),['#W01','G2','UnitType','斥候',true,[],true]);
 await l('#w-noAlias').uncheck();await click('查询');
 await check(id,'R5 补证且明确允许旧称后重取原单位',await scan(),g2);
};
