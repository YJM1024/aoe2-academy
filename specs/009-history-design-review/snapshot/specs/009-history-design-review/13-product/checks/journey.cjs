'use strict';
// 009 13C1 AC108 · 跨入口走查，只经界面读写。逐组冷开，原件与推演分开核对。
module.exports=async({p,fresh,check,mark,width,assert,button,act})=>{
 const ac='AC108', failures=[];
 const local=p.url().split('#')[0];
 const route=(pg=p)=>new URL(pg.url()).hash.slice(1);
 const main=pg=>pg.locator('#main');
 const norm=s=>s.replace(/[\s，,]/g,'').replace(/[−–]/g,'-').replace(/：/g,':');
 const read=async(pg=p)=>norm(await main(pg).innerText());
 const click=async(...names)=>{for(const name of names){
   const control=button(name);
   await mark(ac,family+' · 操作前 · '+name,(await control.innerText()).trim());
   await control.click({timeout:10000});
 }};
 const panel=()=>by('#app [data-a=access]').click();
 const nav=id=>p.locator('nav [data-a=home][data-id='+id+']:visible').click();
 const by=selector=>p.locator(selector);
 const set=async(selector,v)=>{
   await mark(ac,family+' · 选择前 · '+selector+' → '+JSON.stringify(v),await by(selector).inputValue());
   await by(selector).selectOption(v);
 };
 const back=async id=>{await act('back').click();await p.waitForURL('**#'+id)};
 let family;
 const verify=(label,actual,expected)=>check(ac,family+' · '+label,actual,expected);
 const before=async label=>mark(ac,family+' · 前 · '+label,(await read()).slice(0,155));
 async function expectAt(label,id,...parts){
   const value=norm((await p.locator('.ctx:visible').allInnerTexts()).join(' '))+await read();
   // 同查落点和结果片段，记录真实读值。缺项时输出实得上下文，便于退回。
   const actual=[route(),...parts.map(v=>typeof v==='string'?(value.includes(v)?value.slice(value.indexOf(v),value.indexOf(v)+v.length):null):value.match(v)?.[0])];
   const wanted=[id,...parts.map(v=>typeof v==='string'?v:true)];
   await mark(ac,family+' · 实读 · '+label,actual);
   await verify(label,actual.map((v,i)=>i&&typeof parts[i-1]!=='string'?!!v:v),wanted);
 }
 async function run(title,hash,fn){
   family=title;
   try{
     await fresh(hash);
     await before('断网冷开 '+(hash||'默认页'));
     await verify('本地教学稿与独立入口',[p.url().startsWith('file:'),route(),/合成/.test(await p.locator('body').innerText())],[true,hash||'M04',true]);
     await fn();
   }catch(e){
     let detail=(await read().catch(()=>'' )).slice(0,440);
     failures.push(title+' '+route()+' '+e.message.slice(0,850)+'\n'+detail);
     console.error('待复核',failures.at(-1));
   }
 }

 await run('F1 双汊渡口｜实到、依据、反例、另案、回原件','',async()=>{
   await set('#m-event','E08.arrive');
   await by('.m-spots button[data-id=F]').click();
   async function original(label){
     await expectAt(label,'M04','四骑抵达东门内侧','26:22','G1','晚22秒','晚12秒','E08.arrive');
     await verify('事件与镜头独立',[await by('#m-event').inputValue(),await by('.m-spots [aria-pressed=true]').getAttribute('data-id')],['E08.arrive','F']);
   }
   await original('A 席东门到场，镜头留在渡口');
   await before('从到场追规则与时限');
   await click('查路线');
   await expectAt('G1 原路线','W02','84','42秒');
   await click('另试路线条件');
   await expectAt('84÷2=42，26:00 减 42 秒','W03','25:18',/6000毫秒|余6秒/);
   await click('核时限与反例');
   await expectAt('只核定原题时限','K02','25:12','25:18');
   await click('看反例 FG-02/B');
   await expectAt('异局虽压线仍逾期','K01','29:18','30:03','30:00');
   await back('K02');
   await expectAt('退回原时限','K02','25:18','G1');
   await click('试算出发');
   await expectAt('由规则页带入即时出发','B02','当前拟启25:12','拟启余6秒','预计到达25:54');
   await click('25:18');
   await expectAt('拟启压线','B02','当前拟启25:18','压线到达');
   await before('拟启后移四秒不改首次可动时刻');
   await click('25:22');
   await expectAt('晚 4 秒，仍曾余 6 秒','B02','拟启超4秒','初始余量+6秒');
   await click('假设期限后仍畅通');
   await expectAt('假设下才列预计','B02',/26:04|1564000/);
   await click('G2 · 100');
   await expectAt('未授权借用原时限','B02','尚未带入原题条件');
   await click('沿用前提，只换距离');
   await expectAt('另案替换距离，G2 首次已晚','B02','最迟启动25:10','初始余量-2秒');
   await act('origin').click();
   await original('回原事件仍为实际到场');
   await verify('原事件落焦',await by('#m-event:focus').count(),1);
   await p.goBack();
   await p.waitForURL('**#B02');
   await expectAt('浏览器后退重核私人分支','B02','G2','最迟启动25:10','初始余量-2秒');
   await act('actual').click();
   await expectAt('实启与同秒下令分开','M04','25:40','G1');
   await verify('实启确切子项',await by('#m-event').inputValue(),'E08.start');
 });

 // 双向追溯。独立入口不能拿上一条旅程的到场作来处。
 await run('F1 反查｜由本人条件返回规则','',async()=>{
   await set('#m-event','E08.arrive');
   await click('核对条件');
   await expectAt('先查本人时限','K02','25:12','25:18');
   await click('查外路');
   await expectAt('回读同版规则','W02','G1','42秒');
   await act('origin').click();
   await verify('来处为赛后到齐',[route(),await by('#m-event').inputValue()],['M04','E08.arrive']);
 });
 for(const source of ['W01','K01','B01']){
   await run('F1 独立入口｜'+source,source,async()=>{
     if(source==='W01'){
       await click('外圈 · G1');
       await by('[data-a=wOpen][data-id=outer1]').click();
       await expectAt('显式选外路','W02','独立查阅','42秒');
       await click('另试路线条件','核时限与反例');
     }
     if(source==='K01')await click('判断与案例');
     if(source!=='B01'){
       await expectAt('独立时限','K02','25:12','25:18');
       await click('试算出发');
     }else await click('渡口推演');
     await click('25:22');
     await expectAt('无来处亦可另试','B02','拟启超4秒','初始余量+6秒');
     await verify('独立冷开无继承事件或实启按钮',[await act('origin').count(),await act('actual').count()],[0,0]);
     await back(source==='B01'?'B01':'K02');
     await expectAt('按本次真实来处回退',source==='B01'?'B01':'K02',source==='B01'?'预置版1':'25:18');
   });
 }
 await run('F1 层与原件｜第二批下令与被毁','',async()=>{
   await click('分层分析');
   await by('[data-a=mrLayer][data-id=L2]').click();
   const layer=norm(await by('.mr-conclusion').innerText());
   await expectAt('第二批续投判断','M05','L2',/第二批|续投/);
   await act('mrReport').click();
   const title=norm(await by('.mr-claim-title').innerText());
   await expectAt('第 02 章原句','M06','第02章','02d','F218.1');
   for(const [atom,t] of [['E04.order','24:18'],['E05.destroy','24:24']]){
     await before('从同一报告查 '+atom);
     await by('[data-a=mrAtom][data-id="'+atom+'"]').click();
     await expectAt('原件 '+atom,'M04',t);
     await verify('字段时间 '+atom,(await by('.mr-value').innerText()).match(/\d{2}:\d{2}/)?.[0],t);
     if(atom==='E04.order'){
       await back('M06');
       await verify('回原句',norm(await by('.mr-claim-title').innerText()),title);
     }else{
       await act('mrReturnLayer').click();
       await expectAt('由被毁记录退回续投层','M05','L2');
       await verify('层结论保持',norm(await by('.mr-conclusion').innerText()),layer);
     }
   }
 });
 const answer=async(scope,confidence)=>{
   await before(scope+'独立交卷');
   for(const id of ['A140','B144','B146','B149'])await by('input[name=signal][value='+id+']').press('Space');
   for(const id of ['A','B'])await by('input[name=todo][value='+id+']').press('Space');
   await set('select[name=choice]',{index:1});
   for(const [key,value] of Object.entries({
     reason:scope+'先查 B，撤离下令未证脱险，A 仍待确认',
     check:'核 B 是否安全，留足切回并确认 A 的时间',defer:'推迟后续侦察',
     exit:'若无法及时切回，先远程续办 A，并立即复查 B',confidence
   }))await by('[name='+key+']').fill(String(value));
   await click('锁定本次答案','确认锁答');
   await expectAt(scope+'回执',scope==='自己'?'K04':'K05','本轮交卷回执','等待揭晓');
 };

 await run('F2 双线｜个人作答、后轨、课堂、弃答重开','K01',async()=>{
   await click('个人练习');
   await expectAt('前缀与双截止','K04','149秒','重叠11秒','距截止6秒','距截止11秒');
   await verify('交前不泄露后果',/162秒|152秒/.test(await read()),false);
   await answer('自己',71);
   await click('揭晓讲评');
   await expectAt('命令早于截止，反馈晚于截止','K04','159秒','162秒','152秒','晚2秒');
   await click('撤去 A 反馈');
   await expectAt('撤 A 不吞 B','K04','确认待核','152秒脱险','待核·无同根确认');
   await click('补回 A 反馈并重核','回看双线教材');
   await expectAt('回看该题实际片段','M04',/双线|X06-AB/,/162秒|2:42/);
   await click('回原题');
   await expectAt('回到个人讲评','K04','162秒');
   await click('教练课堂','甲房学员');
   await answer('甲房',62);
   await click('乙房学员');
   await verify('另一房与既往个人答案隔离',/甲房先查|自己先查|162秒/.test(await read()),false);
   await answer('乙房',54);
   await click('主持人','统一揭晓','确认统一揭晓','投屏');
   await expectAt('两房齐件后公开讲评','K05','统一讲评','162秒确认','152秒脱险','仅限本轮公共讲解');
   await verify('投屏隐去私人理由',/甲房先查|乙房先查/.test(await read()),false);
   await panel();
   await verify('C07 AC082 · 投屏设置不可进入本人列表或借席位回看',[
     await act('desk').count(),await act('svContinue').count(),await act('svIdentity').count(),
     /甲房先查|乙房先查|自己先查|a-1@1|我的学院/.test(await p.locator('body').ariaSnapshot())
   ],[0,0,0,false]);
   await p.keyboard.press('Escape');
   await click('退出投屏','另开一轮复习','甲房学员');
   await answer('甲房',65);
   await click('主持人','放弃本轮','确认放弃');
   await expectAt('单房交后放弃','K05',/已结束|已放弃/);
   await click('另开一轮复习','乙房学员');
   await expectAt('新一轮独立待答','K05','149秒');
   await verify('无前轮草稿',await by('[name=reason]').inputValue(),'');
 });
 await run('F3 转兵｜可支付、并行、回收','M01',async()=>{
   await click('经济转兵');
   await expectAt('未交存','M05','缺20木');
   await click('先交存');
   await expectAt('已交存','M05','余10木');
   await click('两座同时在做吗');
   await expectAt('原工作段','M05','并行10秒');
   await click('仅接边');
   await expectAt('接边无重叠','M05','并行0秒');
   await click('什么时候收回');
   await expectAt('首次和持续分开','M05','首次非负10秒','持续非负30秒');
   await click('截止 20 秒','查三项口径');
   await expectAt('缩短截止仍有首次回正','K02','首次非负10秒','持续非负期内无');
   await back('M05');
   await expectAt('退回同一题，不重开原账','M05','持续非负期内无');
   await click('选其他材料');
   await expectAt('回比赛库','M01','FG-01');
 });

 await run('F3 转兵｜支付点至交付与规则比较','M01',async()=>{
   await click('第二座靶场');
   await expectAt('原局支付点','M03','EC-01',/100000|1:40/);
   await click('收到转兵信号');
   await expectAt('确认支付时刻','M04','EC-01','1:40');
   await click('立即支付');
   await expectAt('划去预留后有 90，支付后余 10','M05','可用90木','余10木','99000已先入30木');
   await click('查工期');
   await expectAt('双槽并行的最早交付','W03',/140000|2:20/);
   await click('查条件');
   await expectAt('同一订单的判断','K02','EC-01',/140000|2:20/);
   await click('查两线','到账延后 1 毫秒');
   await expectAt('晚 1 毫秒不能抵账','B02','缺20');
   await click('只改单槽');
   await expectAt('串行超过期限','B02',/160000|2:40/);
   await click('回原事件');
   await expectAt('两种假设均未改写原事件','M04','EC-01','游戏时间100000','99000已先入30木');
   await click('看实际');
   await expectAt('赛后命令不是实启','M04','原字段order','100000');
   for(const [name,field,time] of [['扩建实启','start','101000'],['首件交付','delivered','140000']]){
     await click(name+' · '+time,'查当前原件');
     const note=norm(await by('dialog[open]').innerText());
     await mark(ac,'EC-01 · 赛后原件',note.slice(0,170));
     await verify('原件字段与时刻',[note.includes('EC-01'),note.includes(field+time)],[true,true]);
     await p.keyboard.press('Escape');
     await expectAt('回赛后所选字段','M04','原字段'+field,time);
   }
   await click('看六局');
   await expectAt('六局两种口径','M07','1/2','2/3');
   await click('比较规则','试换 ER2');
   await expectAt('只换第二项研究时间','W04','ER2','146000','采用—·按期—','六局时间均否决');
   await click('切回 ER1');
   await expectAt('原规则复位','W04','ER1','140000','合格01、05、06','采用1/2·按期2/3');
 });
 await run('F4 资料｜同名、谱系、文明、槽位、生效点','W01',async()=>{
   await click('斥候 · G2');
   await expectAt('先看类型和原码','W01','u2','t1');
   await act('wOpen').filter({hasText:/先遣|u2/}).click();
   await expectAt('明确选中单位','W02','u2','先遣');
   await click('查更名与生命变化');
   await expectAt('跨版对同代','W04','斥候','先遣','30hp','35hp');
   await click('单位谱系');
   await expectAt('另一条谱系独立','W04','a2',/42hp/);
   await click('规则比较');
   await expectAt('同一先修只算一次','W03','42秒');
   await set('#w-slot','1');
   await click('应用条件');
   await expectAt('共槽排队','W03','62秒');
   await set('#w-civ','b');
   await set('#w-slot','2');
   await click('应用条件');
   await expectAt('文明换线','W03',/缺40金|缺金40/);
   await by('#w-gold').fill('100');
   await click('应用条件');
   await expectAt('补足金币','W03','45秒');
   await click('单位与建筑');
   for(const [at,hp] of [['4999','13hp'],['5000','16hp']]){
     await set('#w-hit',at);
     await click('应用攻击');
     await expectAt('建筑 '+at+' 毫秒','W03','右·建筑·'+at+'毫秒'+hp);
   }
   await back('W04');
   await expectAt('返回谱系','W04','a2','42hp');
 });
 await run('F5 施压｜同笔时间与两账','M01',async()=>{
   await click('多轮施压','账 A');
   await expectAt('先手成立亦只候选','M05','+25','候选',/2(至|~|-|～)?13/);
   await before('只改成本再换恢复窗');
   await click('账 B');
   await expectAt('成本翻转净增','M05','账B净增-5','停此线');
   await click('账 A','恢复 20:18–20:25');
   await expectAt('净增不变，先手待核','M05','+25',/-8(至|~|-|～)?[+]?3/,'待核');
   await click('是否续压');
   await expectAt('带着原账和恢复窗去核先手','K02','+25','-8～3秒','先手待核');
   await back('M05');
   await click('缺成本');
   await expectAt('缺账不能给净增','M05','成本缺证净额待核');
   await back('M01');
   await expectAt('回资料库不改原局','M01','FG-01');
 });
 await run('F6 研究｜空筛、七窗、双向反例、成员变更','M01',async()=>{
   await set('select[name=build]','G2');
   await by('input[name=q]').fill('FG-01');
   await click('查询');
   await expectAt('G2 查 FG-01 为空','M01',/无匹配|未找到|没有|0局/);
   await click('清空','全选本次结果','预览研究样本','确认冻结并比较');
   const rates=async(label,expected)=>{
     await verify(label,[route(),...(await by('.st-rates strong').allInnerTexts()).map(norm)],['M07',...expected]);
   };
   await click('按窗');
   await rates('按窗、按局、按期',['4/6','3/5','3/6']);
   await click('按局');
   await expectAt('同局两窗仅一票','M07','FG-02','3/5');
   await click('按窗');
   for(const [name,claim] of [['FG-02/B','仍晚到3秒'],['FG-05/A','早到2秒']]){
     await before('点开'+name);
     await click(name);
     await expectAt('该局原件','M04',name.split('/')[0],claim);
     await back('M07');
     await rates('退回冻结样本',['4/6','3/5','3/6']);
   }
   await click('03 路径未知');
   await rates('缺路线不记否',['3/5','2/4','3/6']);
   await click('03 改近路');
   await rates('确认近路后重入分母',['3/6','2/5','3/6']);
   await click('恢复原版','对照知识判断');
   await expectAt('知识页对应同一批','K02','4/6','3/5','3/6');
   await click('展开跨局研究');
   await rates('从判断返回原研究',['4/6','3/5','3/6']);
 });
 await run('F7 预算｜同支与互斥、接力、撤案','B01',async()=>{
   await click('多线预算');
   await expectAt('同支同时冲突','B02',/缺10木|木.{0,8}缺10/,/重叠1秒|叠1秒/);
   await click('互斥两支');
   await expectAt('分支独立','B02','两支单选都可负担','前线余40后方余50');
   await click('团队接力','西线双派 · 队长甲');
   await expectAt('同一支四骑','B03','四骑不能同时去两地');
   await click('只派西线','独立转账练习');
   await expectAt('转账尚在途','B03',/缺9木/);
   await click('+23 收后再付');
   await expectAt('先收后付','B03',/余0木/);
   await click('+23 先后未明');
   await expectAt('同刻无凭据','B03','同刻顺序待核');
   await click('核接力和退路');
   for(const [at,expect] of [['26000','余0秒能撤改'],['26001',/晚1毫秒/],['26000','余0秒能撤改']]){
     await set('#bt-free',at);
     await expectAt('退路临界 '+at,'B03',expect);
   }
   await click('请求与签收','确认本人任务','请求接手','乙 · 接手人','接受接手任务','甲 · 队长','核实回执','联合确认');
   await expectAt('两端回执齐才承诺','B03','已核准待复述','西线已预留4骑','实收+19秒');
   await before('原团队撤案');
   await click('撤案','确认撤案','核对接力卡');
   await expectAt('跨页旧卡停用','B04','旧卡已停用');
 });
 await run('F8 系列赛｜局间修订、逐人复述、提前开赛、赛后复核','B01',async()=>{
   await click('系列备战','看局间变化');
   await expectAt('首负后图池变更','B04','竞技场');
   await click('增加接收方复述','保存修订草案','核对三人占用');
   await expectAt('跨页核同一队伍','B03','竞技场');
   await click('核准三人占用','返回局间复述');
   for(const seat of ['甲 · 左侧','乙 · 队长','丙 · 右侧']){
     await click(seat,seat[0]+'确认本人任务');
     if(seat[0]!=='丙')await expectAt('未齐仍用底案','B04','仅用保家底案');
   }
   await click('重核并冻结');
   await expectAt('三人齐件','B04','已冻结P@2');
   await before('提前开赛');
   await click('模拟提前开赛并关闭辅助');
   await verify('旧卡消失',[/停止局间辅助|已经开始/.test(await read()),/已冻结P@2|接收方复述/.test(await read())],[true,false]);
   await click('模拟赛后重新核权');
   await expectAt('第二笔偏差','B04','第二笔晚2秒','12:31');
   await click('查第二笔实付');
   await expectAt('定位乙席中区任务第二笔','M04','第二笔实付','732000毫秒','乙席','P2');
   await click('返回执行复核','缺首笔');
   await expectAt('撤首证不抹次差','B04','首差待核','12:31','12:12','晚2秒');
 });

 await run('本窗口草案｜跨页、独立窗口与刷新','B01',async()=>{
   async function empty(pg,where){
     const t=await read(pg);
     await mark(ac,where+' · '+pg.url().split('#').at(-1),t.slice(t.indexOf('预置版1'),t.indexOf('预置版1')+135));
     await verify(where,[route(pg),t.includes('当前窗口还没有另存草案'),t.includes('预置版1'),t.includes('25:18.001'),t.includes('重开我的草案')],['B01',true,true,false,false]);
   }
   await empty(p,'初次仅预置版');
   await click('重开预置现场');
   await verify('原预置值',await by('#b-time').inputValue(),'25:22');
   await by('#b-time').fill('25:18.001');
   await click('应用');
   await expectAt('超 1 毫秒，尚未保存','B02','拟启超1毫秒','当前窗口还没有另存草案');
   await click('确认采用拟启','保存本窗口草案');
   await nav('B');
   await expectAt('回本人列表读取本窗副本','B01','本窗口·草案1','25:18.001','西坡2倍');
   // 不另建浏览器上下文，确保同一浏览器中任意跨页存储泄漏可检出。
   const other=await p.context().newPage();
   try{
     await other.goto(local+'#B01');
     await main(other).waitFor();
     await empty(other,'同一浏览器第二窗口未继承');
     await other.getByRole('button',{name:'重开预置现场',exact:true}).click();
     await verify('新窗口预置版可用',[route(other),await other.locator('#b-time').inputValue()],['B02','25:22']);
   }finally{await other.close()}
   await click('重开我的草案');
   await verify('原窗重开私人版本',await by('#b-time').inputValue(),'25:18.001');
   await expectAt('个人版本重算','B02','拟启超1毫秒','42秒');
   await nav('B');
   await p.reload();
   await main(p).waitFor();
   await empty(p,'刷新清空临时草案，预置版保留');
 });

 // 第二版复查。先建立独立原件，再从使用者实际所在的页回查。
 const throughHistory=async(direction,id)=>{
   await before('浏览器'+(direction==='back'?'后退':'前进')+'至 '+id);
   if(direction==='back')await p.goBack();else await p.goForward();
   await p.waitForURL('**#'+id);
   await verify('浏览器到达页',route(),id);
 };

 const expandHorses=async()=>{
   const d=by('#m-objects');
   if(!await d.evaluate(node=>node.open))await d.locator('summary').click();
 };
 const atTime={'E08.arrive':'26:22','E08.accept':'25:40','E08.start':'25:40','E06.a:due':'26:00'};
 async function spotCheck(label,{atom,spot,horse},missing=true){
   const time=atTime[atom];
   const value=await read();
   const mapCount=await by('#main .fa-figure').count();
   await verify(label+' · 赛后事件、子项、观察点、图与替代',[
     route(),await by('#m-pov').inputValue(),await by('#m-event').inputValue(),
     await by('.m-score time').innerText(),await by('.m-spots [aria-pressed=true]').getAttribute('data-id'),
     mapCount,value.includes('缺少连通资料'),await by('#m-sequence[open]').count()
   ],['M04','post',atom,time,spot,missing?0:1,missing,missing?1:0]);
   await expandHorses();
   const actual=norm(await by('.m-object-state').innerText());
   await mark(ac,family+' · '+label+' · 可见成员和位置',actual);
   await verify(label+' · 同代原件与选择一致',[
     await by('#m-objects [data-key=horse][aria-pressed=true]').getAttribute('data-id'),
     actual.split('·').slice(0,3)
   ],[horse,['a'+horse,'首代',time]]);
 }
 async function chooseSpot(item){
   await set('#m-event',item.atom);
   await by('.m-spots button[data-id='+item.spot+']').click();
   await expandHorses();
   await by('#m-objects button[data-key=horse][data-id="'+item.horse+'"]').click();
   await verify('当前图已装入',await by('#main .fa-figure:visible').count(),1);
   await click('试撤连通资料');
   await spotCheck('出发前',item);
 }

 const visitFromEvent={
   W02:['查路线','42秒'],W03:['另试路线条件','25:18'],
   K02:['核对条件','25:18'],B02:['试算出发','压线到达']
 };
 const entryPath=async pages=>{
   for(const [ix,id] of pages.entries()){
     const [action,text]=visitFromEvent[id];
     await click(id==='K02'&&pages[ix-1]==='W03'?'核时限与反例':action);
     if(id==='B02'&&pages.includes('W03')){
       await expectAt('W03 的拟启已穿过知识页',id,'当前拟启25:12','拟启余6秒');
       await click('25:18');
     }
     await expectAt('由原事件转至 '+id,id,text);
   }
 };
 const arrive={atom:'E08.arrive',spot:'F',horse:'10'};
 for(const item of [
   {...arrive,path:['B02']},
   {atom:'E08.accept',spot:'F',horse:'10',path:['K02']},
   {atom:'E08.accept',spot:'W',horse:'12',path:['W02']},
   {atom:'E08.start',spot:'W',horse:'11',path:['W02','W03','K02','B02']}
 ]){
   const {atom,spot,horse,path}=item;
   await run('C01 AC024/039 '+atom+' '+spot+' a'+horse+' · '+path.join('→'),'M04',async()=>{
     await chooseSpot(item);
     await entryPath(path);
     const dest=path.at(-1);
     if(dest==='B02'){
       await click('25:22');
       await expectAt('私人分支晚 4 秒','B02','拟启超4秒');
     }
     await before('主动回原事件，缺图继续用文字');
     await act('origin').click();
     await spotCheck('主动返回',item);
     await throughHistory('back',dest);
     await expectAt('使用者正在查的最后一页',dest,dest==='B02'?'拟启超4秒':visitFromEvent[dest][1]);
     await throughHistory('forward','M04');
     await spotCheck('浏览器前进',item);
     await throughHistory('back',dest);
     for(const page of [...path.slice(0,-1).reverse(),'M04']){
       await back(page);
       if(page!=='M04')await expectAt('逐页退至 '+page,page,visitFromEvent[page][1]);
     }
     await spotCheck('逐层返回',item);
     await click('恢复路线示意');
     await spotCheck('明确恢复才有图',item,false);
   });
 }

 async function withdrawnOrigin(item){
   const info=norm(await by('#pr-origin').innerText());
   await mark(ac,family+' · 撤证期间仍可查的原件定位',info);
   await verify('撤证后也不改写本次定位',[route(),info],['M04',
     '本次定位'+atTime[item.atom]+'·'+item.atom+'观察点'+({W:'西坡',F:'渡口',S:'南外路'})[item.spot]+
     '所选成员a'+item.horse+'·首代路线示意连通资料缺失保留文字事件']);
   await verify('未复权前无图',await by('#main .fa-figure').count(),0);
 }
 for(const item of [
   {...arrive,spot:'W',rule:false},
   {atom:'E06.a:due',spot:'F',horse:'12',rule:true},
   {atom:'E08.start',spot:'W',horse:'10',rule:true},
   {atom:'E08.accept',spot:'S',horse:'11',rule:true,path:['W02','W03','K02']}
 ]){
   const {atom,spot,horse,rule}=item;
   await run('C01 '+(rule?'AC046':'AC003/045')+' '+atom+' '+spot+' a'+horse,rule?'M04':'M01',async()=>{
     if(!rule){
       await click('先看本人时限','进入时刻工作台','查当时的选择');
       await expectAt('只见此前判断','M05','25:18','25:54','6秒');
       await verify('尚无实际轨',/25:40|26:22/.test(await read()),false);
       await click('申请赛后核对');
     }
     await chooseSpot(item);
     if(!rule)await entryPath(['K02','B02']);
     if(item.path)await entryPath(item.path);
     await panel();
     await click('核对凭据',rule?'撤回 G1 外路规则':'撤回本席收报');
     if(!rule){
       await expectAt('撤收报先停用分支','B02','分支估算和确认均已停用');
       await click('时限讲解','另提缺证题');
       await expectAt('另问不判余量','K02','算术最迟25:18·余量未定');
       await click('原局事件');
     }else if(item.path)await click('原局事件');
     await withdrawnOrigin(item);
     if(item.path)await click('时限讲解');
     await click(rule?'取得同域规则和新批准':'取得新送达和新批准');
     await expectAt('取新证后仍待重算',item.path?'K02':'M04','仍需核对读权和证据');
     await click('重算并重开原位置');
     if(item.path){
       await expectAt('重开时限后主动追同一件','K02','25:18');
       await act('origin').click();
     }
     await spotCheck('重算后重开',item);
     await click('恢复路线示意');
     await spotCheck('补图后仍指同代成员',item,false);
   });
 }

 // 研究中先改规则，再跨两页依次改行。退一步还原各自所读，主动回原点恢复 01。
 await run('C04 AC060/061 · 01 付款→02 未到账→04 同刻→05 缺实启','M01',async()=>{
   const row=async(page,game,variant)=>{
     await expectAt('该页所选行与原口径',page,game+'·X席原件','采用1/2·按期2/3');
     await verify(page+' · 单选且仅比较时存在 ER2',[
       await by('.ec-row button[aria-pressed=true]').allInnerTexts(),
       (await read()).includes('采用—·按期—')
     ],[[game],variant]);
   };
   const payment=async()=>{
     await expectAt('仍回原 X 席 01 付款前','M04','EC-01','信号e·窗1','游戏时间100000','99000已先入30木','余10木');
     await verify('不带回其余三行或事后信息',/EC-0[245]|143000|ER2|缺20木|余额待核/.test(await read()),false);
   };
   await click('第二座靶场','收到转兵信号');
   await payment();
   await click('看六局','EC-02');
   await row('M07','EC-02',false);
   await click('比较规则','试换 ER2','EC-04');
   await row('W04','EC-04',true);
   await click('查付款资格');
   await expectAt('04 同刻无序不是未到账','M04','EC-04','同刻顺序待核','余额待核');
   await back('W04');
   await click('解释两率','EC-05');
   await row('K02','EC-05',true);
   await click('查实启轨');
   await expectAt('不从 05 的交付重建实启','M04','EC-05','原字段start','实启覆盖不全');
   await click('首件交付 · 143000');
   await expectAt('05 可独立读到交付','M04','EC-05','原字段delivered','143000','首件按期');
   await click('回原事件');
   await payment();
   await back('M04');
   await expectAt('上一步退回 05 实际交付','M04','EC-05','原字段delivered','143000');
   for(const [page,game] of [['K02','EC-05'],['W04','EC-04'],['M07','EC-02']]){
     await throughHistory('back',page);
     await row(page,game,page!=='M07');
   }
   await click('查付款资格');
   await expectAt('02 不借 04 的同刻或 01 的交存','M04','EC-02','截至支付点未入账','缺20木');
   await click('回原事件');
   await payment();
 });

 // 经个人题的后轨切人，从比赛库的本人记录回卷。再换空域，仍不允许重写原答。
 await run('C07 AC081/082/101 · 个人撤反馈，经教材离开再从本人列表返回','K01',async()=>{
   await click('个人练习');
   await answer('自己',37);
   await click('揭晓讲评','撤去 A 反馈');
   const pending=async caption=>{
     await expectAt(caption,'K04','个人/a-1@1','自己先查B','信心37%','A·159秒下令','确认待核','待核·无同根确认','152秒脱险·提前3秒');
     await verify('同号不能重答，未补证不得恢复确认',[await by('[name=reason]').count(),/162秒确认/.test(await read())],[0,false]);
   };
   await pending('原答已锁，撤 A 留 B');
   for(const [leave,come] of [['切换到访客乙','切回教甲'],['切到空工作区','重验教甲的教学许可']]){
     await click('回看双线教材');
     await expectAt('回个人教材后轨','M04',/双线|X06-AB/);
     await panel();
     await click(leave);
     await expectAt('清旧题后进入所选域','M01','空工作区');
     await verify('旧答未带入空域',/a-1@1|自己先查|信心37%|162秒/.test(await read()),false);
     await panel();
     await click(come);
     await panel();
     await click('我的学院','继续复习');
     await pending('本人列表继续仍见同一回执 · '+come);
   }
   await click('补回 A 反馈并重核');
   await expectAt('明确补证才见晚 2 秒','K04','个人/a-1@1','162秒确认·晚2秒','自己先查B');
 });

 // 先在事件撤控渡，再从报告撤整份结算。缩域后先补其中一项，另一项必须仍缺。
 await run('C03 AC023/029 · 双缺证、跨报告缩域与分步补回','M04',async()=>{
   await set('#m-event','E09.attack');
   await expectAt('原始压门交集','M04','重合20秒');
   await by('#m-remove summary').click();
   await click('移除控制轨');
   await expectAt('控渡撤回，接触差独立','M04','130秒','重合时长待核');
   await click('双方概览','结算','查看分层依据','读第 01 章原句');
   await expectAt('撤控制不影响胜负','M06','F103.5','玩家二获胜');
   await click('移除整份结算');
   const noEnd=async page=>{
     await expectAt('未恢复整份结算',page,'胜负待核','时长待核');
     await verify('结算不得由范围变更恢复',/玩家二获胜|B胜|28:00/.test(await read()),false);
   };
   await noEnd('M06');
   await panel();
   await click('缩小比赛范围 · 撤一局并重查');
   await expectAt('重查时重新选择 FG-01','M01','FG-01');
   await click('打开概览','结算');
   await noEnd('M03');
   await click('查看分层依据');
   await noEnd('M05');
   await back('M03');
   await click('时刻工作台');
   await set('#m-event','E09.attack');
   await expectAt('控制轨仍缺','M04','130秒','重合时长待核');
   await by('#m-remove summary').click();
   await click('恢复控制轨');
   await expectAt('仅补控渡','M04','重合20秒');
   await back('M03');
   await noEnd('M03');
   await click('恢复结算并重配','读复盘报告');
   await expectAt('另补结算后重取报告','M06','玩家二获胜','28:00');
 });


 // 13C8 R4。实际地点与地图手选点分开读。经不同模块主动回到同一次到场，再从原件查证。
 async function eastGate(caption,spot){
   await verify(caption+' · G 处到齐与保留镜头',[
     route(),await by('#m-event').inputValue(),await by('#m-title').innerText(),
     await by('.m-spots [aria-pressed=true]').getAttribute('data-id'),
     await by('#m-pov').inputValue()
   ],['M04','E08.arrive','四骑抵达东门内侧',spot,'post']);
   await expectAt(caption+' · 两条参照独立','M04','晚22秒','晚12秒','26:22');
   await click('查看依据');
   const proof=norm(await by('#pbody').innerText());
   await mark(ac,family+' · '+caption+' · 本时刻可读原件',proof);
   const parts=['FG-01/A/1','proof-arrival','G/inside','a9～a12首代','1582000毫秒','E06.a→C1.plan','C3.arrival','E08/arrival','42000毫秒','C2.move','E08.journey','无法判断是否经过渡口',
     '手选镜头'+({F:'渡口',S:'南外路',W:'西坡'})[spot]];
   await verify(caption+' · 任务、同代成员、时刻、地名与凭据',
     [parts.filter(x=>proof.includes(x)),/抵达渡口|到齐地点是渡口|抵达南外路/.test(proof)], [parts,false]);
   await p.keyboard.press('Escape');
 }
 for(const [id,spot] of [['W02','F'],['K02','S'],['B02','W']]){
   await run('R4 AC024/034/039 · '+spot+' 镜头经 '+id+' 返回','M04',async()=>{
     await set('#m-event','E08.arrive');
     await by('.m-spots button[data-id='+spot+']').click();
     await before('从东门到齐带不同镜头进入 '+id);
     await entryPath([id]);
     if(id==='B02'){
       await click('25:22');
       await expectAt('拟启不能替代到齐','B02','拟启超4秒');
     }
     await act('origin').click();
     await eastGate(id+' 返回',spot);
   });
 }

 await run('R4 AC034/035/045 · 交接与破口分别撤批，同窗错址及重签','M04',async()=>{
   await set('#m-event','E08.arrive');
   await by('.m-spots button[data-id=F]').click();
   await panel();
   await click('核对凭据','查到场与首报');
   const pair=async(label,a,b)=>{
     const copy=await read();
     await mark(ac,family+' · '+label,copy.slice(0,380));
     await verify(label,[route(),copy.includes('晚交接22秒'),copy.includes('晚破口12秒')],['M04',a,b]);
   };
   await expectAt('独立实到证与两端时差','M04','东门内侧','26:22','实隔42秒');
   await pair('两项比较均获准',true,true);
   await click('撤交接比较');
   await pair('只停 26:00 差值',false,true);
   await click('撤破口比较');
   await pair('两项均停',false,false);
   await expectAt('两差都停仍保留实际地点','M04','东门内侧','26:22','25:40');
   await click('恢复交接比较');
   await pair('只恢复交接，未恢复破口',true,false);
   await click('恢复破口比较');
   await pair('明确补齐两项',true,true);
   await click('撤原观察','时限讲解');
   await expectAt('首报仍有效，按 26:00 减 42 秒重算','K02','最迟25:18','余6秒');
   await verify('不借已撤观察给出时龄',/25:10|1510000|时龄2秒/.test(await read()),false);
   await click('原局事件','原件误标渡口');
   await expectAt('地点冲突隔离到场，保留实启','M04','到场原件已隔离','25:40');
   await pair('错址两差不得外推',false,false);
   await verify('不得由估时补实隔',(await read()).includes('实隔42秒'),false);
   await click('送交复核','核准更正');
   await pair('核准更正仍待重新签发',false,false);
   await click('重签并重算');
   await expectAt('新签地点仍是东门内侧','M04','26:22','东门内侧','实隔42秒');
   await pair('重签后重算两差',true,true);
   await click('查首报时龄');
   await expectAt('到场重签不补回原观察','M04','时龄停用','有效首报','25:12');
   await click('恢复原观察');
   await expectAt('单独补观察后核同一信号','M04','25:10','25:12','时龄2000毫秒');
   await click('重验并返回原位置');
   await eastGate('重核再回原记录','F');
 });

 // 与 W01 五行专项互补。底页是已选东门到齐、a12 与南外路镜头的 M04。
 await run('R5/R6 AC002/101 · 到场页直接续读第 03 章再关层','M04',async()=>{
   await set('#m-event','E08.arrive');
   await by('.m-spots button[data-id=S]').click();
   await expandHorses();
   await by('#m-objects button[data-key=horse][data-id="12"]').click();
   await before('从实到详情打开 S02');
   await panel();
   await click('我的学院');
   const action=by('#panel [data-a=svContinue][data-id=report]');
   const openRows=()=>by('#panel details[id^=svAt-][open]').evaluateAll(rows=>rows.map(r=>r.id));
   await verify('报告起初折叠且唯一可操作',[await openRows(),await action.count(),await action.isEnabled()],[[],1,true]);
   await by('#svNote').fill('仅本窗的东门私注');
   await action.click();
   await expectAt('直接续读本人报告，不借时刻页引文','M06','F303','续投令','6秒');
   await throughHistory('back','M04');
   await by('#svAt-report[open]').waitFor({state:'visible'});
   await action.and(by(':focus')).waitFor();
   const restored=norm(await by('#svAt-report p').innerText());
   await mark(ac,family+' · 原行正文',restored);
   await verify('重开正确报告详情并清私注',[
     await openRows(),restored.includes('F303'),restored.includes('续投令'),
     await by('#svNote').inputValue(),await action.count()
   ],[['svAt-report'],true,true,'',1]);
   const info=await action.evaluate(async node=>{
     await document.fonts.ready;
     await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
     const rect=node.getBoundingClientRect(),clip=document.querySelector('#pbody').getBoundingClientRect();
     const style=getComputedStyle(node);
     const edge=parseFloat(style.outlineOffset)+parseFloat(style.outlineWidth);
     return [document.activeElement===node,node.contains(document.elementFromPoint(rect.x+rect.width/2,rect.y+rect.height/2)),
       style.outlineStyle!=='none'&&parseFloat(style.outlineWidth)>0,
       rect.top-edge>=Math.max(0,clip.top)-0.5,rect.bottom+edge<=Math.min(innerHeight,clip.bottom)+0.5,
       rect.left-edge>=Math.max(0,clip.left)-0.5,rect.right+edge<=Math.min(innerWidth,clip.right)+0.5];
   });
   await verify('原动作聚焦、实际命中，焦点环四边可见',info,[true,true,true,true,true,true,true]);
   await p.keyboard.press('Escape');
   await by('#panel').waitFor({state:'hidden'});
   await verify('一次关闭即回 M04 工具与先前事件',[route(),await by('#app [data-a=access]:focus').count(),
     await by('#m-event').inputValue(),await by('.m-spots [aria-pressed=true]').getAttribute('data-id'),
     await by('#m-objects [data-key=horse][aria-pressed=true]').getAttribute('data-id')],['M04',1,'E08.arrive','S','12']);
   await eastGate('关闭后复查原件','S');
 });

 assert.equal(failures.length,0,'AC108 '+width+' 未完成 '+failures.map(f=>f.split(' ')[0]).join(' / '));
};
