'use strict';
// 009 13C1 · 只从可见界面进入，不读写业务内存。
module.exports=async ({p,fresh,check,mark,width,assert,button,act})=>{
 p.setDefaultTimeout(15000);
 const main=p.locator('#main'),dialog=p.locator('dialog[open]'),click=name=>button(name).click();
 const body=()=>main.innerText(),read=()=>dialog.innerText();
 const target=()=>new URL(p.url()).hash.slice(1);
 const chosen=async()=>p.locator(':focus').getAttribute('id');
 const selected=async()=>p.locator('#m-event').locator('option:checked').innerText();
 const back=async()=>p.keyboard.press('Escape');
 const at=async page=>p.waitForURL(url=>url.hash==='#'+page);
 const open=async()=>{await act('access').filter({visible:true}).first().click();await click('核对凭据')};
 const workspace=async key=>{
   await act('access').filter({visible:true}).first().click();
   await dialog.locator('[data-a="'+key+'"]').click();
 };
 const bookmark=async()=>{await workspace('desk');await click('核对渡口书签')};
 const focusIssue=async id=>{
   await fresh('K02');await bookmark();
   const change=p.locator('#pr-change');
   for(const [key,name,after] of [
     ['space','工作区','教学组乙'],['person','本人','教乙'],['slot','席位','B'],['purpose','用途','训练'],
     ['page','目标页','分层分析'],['kind','对象类型','任务'],['ref','事件','E09'],['revision','事件修订','2'],
     ['field','事件字段','started'],['match','教学局','FG-02'],['build','构建','G2'],
     ['facts','事实版','F2'],['analysis','分析版','T2'],['definition','定义版','V2'],['report','报告版','R2'],
     ['question','所问题目','FG-01/A/1/F'],['branch','分支','试算一'],['clock','时基','录像毫秒'],['at','游戏时刻','1582001'],
     ['order','同刻次序','到场登记前'],['item','同刻子项','到达回执'],['pov','视角','A 席当时'],['cutoff','可知截止','1680001'],
     ['coordinate','坐标系','渡口教学图@2'],['selection','对象代次','a9 第二代'],['track','轨道','双方'],['scene','观察位置','东门']
   ]){
     await change.selectOption(key);
     await mark(id,'前·仅改'+name,await change.inputValue());
     await click('尝试复位');
     const result=await read();
     await check(id,name+'错绑留原页并给出可核差异',[target(),result.includes('没有自动复位'),result.includes(name+' · '+after)],['K02',true,true]);
     await back();
   }
   await mark(id,'前·仅焦点控件失效');
   await change.selectOption('focus');await click('尝试复位');await at('M04');
   await check(id,'同事件标题承接焦点并告知',[await chosen(),(await selected()).includes('26:22'),(await p.locator('#toast').innerText()).includes('原控件已变更')],['m-title',true,true]);
   await fresh('W03');await bookmark();await mark(id,'前·从独立资料入口按全部匹配的服务书签恢复');
   await click('尝试复位');await at('M04');
   await check(id,'同局同席同刻到齐，焦点落原项',[await chosen(),(await selected()).includes('26:22'),(await body()).includes('东门')],['m-event',true,true]);
   for(const key of ['current','requested','source','target','generation','channel','expired','release']){
     await fresh('B02');await bookmark();await p.locator('#pr-guard').selectOption(key);
     await mark(id,'前·同一匹配目标改许可 '+key);
     await click('尝试复位');
     await check(id,'先核两端，再核 '+key,(await body()).trim().split(/\s+/),['当前内容不可用','重新核验身份']);
   }
 };
 const obsolete=async id=>{
   await fresh('K02');await bookmark();await mark(id,'前·书签仍有权，核实错版');
   await click('打开旧修订');
   const result=await read();
   await check(id,'有权才显示修订差异',[result.includes('事实版 · F1'),result.includes('事实版 · F2'),target()],[true,true,'K02']);
   await mark(id,'前·明确另取同版历史');
   await click('另取获准历史');await at('M04');
   await check(id,'重取历史到场记录',(await selected()).includes('26:22'),true);
   await bookmark();await click('打开旧修订');
   await mark(id,'前·有权错版，主动另开当前材料');
   await click('另开当前材料');await at('M01');
   await check(id,'由目录重新选取，不沿用旧事件',[target(),(await body()).includes('FG-01')],['M01',true]);
   await bookmark();await click('打开旧修订');
   await mark(id,'前·错版且旧讲解在途',(await read()).includes('仍在途中'));
   await click('撤去讲解和原值读权');
   const denied=async()=>[(await p.locator('#app').innerText()).trim().split(/\s+/),await dialog.count(),await p.locator('#pbody').innerText(),await p.title(),await act('share').count()];
   const expected=[['当前内容不可用','重新核验身份'],0,'','当前内容不可用 · 帝国学院',0];
   await check(id,'清场后中性拒绝，无旧正文、分享及读屏提示',await denied(),expected);
   await mark(id,'前·后退并等到原请求已回复');
   await p.goBack();await p.waitForTimeout(420);
   await check(id,'后退和迟到响应都不能还原原值',await denied(),expected);
   await mark(id,'前·新授权重取清单');
   await click('重新核验身份');await at('M01');
   await check(id,'恢复后从新清单另选，清空原答',[target(),(await body()).includes('FG-01'),await dialog.count()],['M01',true,0]);
 };
 const revoke=async(id,key)=>{
   const rule=key==='rule',start=rule?'W03':'K02';
   await fresh(start);
   if(rule){
     await open();await click('核对渡口书签');await click('尝试复位');await at('M04');
     await click('查路线');await click('另试路线条件');await at('W03');
   }
   if(!rule){
     await fresh('M06');
     const item=(action,key)=>main.locator('button[data-a="'+action+'"][data-id="'+key+'"]');
     await item('mrChapter',4).click();await item('mrSentence','F404').click();await item('mrClaim','F404.4').click();
     await check(id,'原书签读到明确引用',(await item('mrClaim','F404.4').innerText()).includes('6 秒'),true);
     await click('另开条件试算');await click('25:22');
     await check(id,'建立真实试算分支',(await p.locator('#b-result').innerText()).includes('超 4 秒'),true);
     await open();await click('核对渡口书签');await click('尝试复位');
     await click('核对条件');await at('K02');
   }
   await mark(id,'前·'+(rule?'已查看双版资料':'原题已核时限'),(await body()).slice(0,180));
   await open();await click(rule?'撤回 G1 外路规则':'撤回本席收报');
   const stopped=async(label,required)=>{
     const str=await body();
     await check(id,label,[target(),str.includes(required),/25:18|6 秒余量|余 6 秒|预计 25:54|提前 28 秒/.test(str),await dialog.count()],
       [label.slice(0,3),true,false,0]);
   };
   await stopped(start+' 本页立即停用旧值，不偷开新题',rule?'版本差已停用':'原时限讲解已停用');
   if(rule){
     await mark(id,'前·重开 G1 原卡');
     await click('路线资料');await stopped('W02 不能从实耗反填规则','G1 外路核验值停用');
     await mark(id,'前·另查获权 G2');
     await click('独查 G2 资料');
     await check(id,'仅独立 G2 的规则值，不作替代',[/100 个距离单位/.test(await body()),/50 秒/.test(await body()),/84 个距离单位|余量|版本差/.test(await body())],[true,true,false]);
     await mark(id,'前·独立查两版近路的静态定义');
     await main.getByText('另查两条近路',{exact:true}).click();
     await check(id,'撤 G1 外路时，两近路仍按各版原值查阅',(await body()).match(/G[12]\/short_u · 36 个距离单位 · 18000 毫秒/g),['G1/short_u · 36 个距离单位 · 18000 毫秒','G2/short_u · 36 个距离单位 · 18000 毫秒']);
     await mark(id,'前·独立查 E06.b');
     await click('原估时 · E06.b');
     await check(id,'仅按原估时重取',[target(),(await body()).includes('估为 42 秒'),(await body()).includes('不据此签发')],['M04',true,true]);
   }
   for(const [name,page,key] of [['报告引文','M06','旧引文已停用'],['私人分支','B02','分支估算和确认均已停用'],['时限讲解','K02',rule?'讲解暂停':'另提缺证题']]){
     await mark(id,'前·返回 '+name);
     await click(name);await stopped(page+' 清退 '+name,key);
   }
   await mark(id,'前·从停用引文核独立事实');
   await click('报告引文');await p.locator('[data-a=proofRoute][data-ref="F413.1"]').click();
   await check(id,'独立交接差仍有原句',(await body()).includes('晚到 22 秒'),true);
   await click('到齐 · E08.arrive');
   await check(id,'到场与两个独立参照仍可查',[target(),...(await body()).match(/26:22|22 秒|12 秒/g)],['M04','26:22','22 秒','12 秒']);
   await mark(id,'前·后退原句');
   await click('上一步');await at('M06');
   await check(id,'返回刚核过的句子',(await body()).includes('报告第 4 章 · F413.1'),true);
   if(!rule){
     await click('时限讲解');await mark(id,'前·明确提交缺证题');
     await click('另提缺证题');
     await check(id,'新题三证只给算术最迟，不判余量',[(await body()).includes('算术最迟 25:18 · 余量未定'),/25:54|6 秒余量|当时有机会/.test(await body())],[true,false]);
     await main.getByText('核对新题的依据',{exact:true}).click();
     await check(id,'新事实、缺证单和批准件',(await body()).match(/FG01-withdraw@1|missing-receipt@1|批准件同批有效/g),['FG01-withdraw@1','missing-receipt@1','批准件同批有效']);
     await click('交接计划 · E06.a');
     await check(id,'原交接压线有效',[target(),(await body()).includes('26:00 整队到达')],['M04',true]);
     await click('时限讲解');
     await mark(id,'前·撤缺证题许可后重核，必须明确重提');
     await click('撤去新题许可');
     await stopped('K02 缺新题许可也不能续读','当前内容不可用');
     await click('重核新题许可');
     await stopped('K02 许可已重新核发，尚未答题','另提缺证题');
     await click('另提缺证题');
     await check(id,'重问后独立重算',(await body()).includes('余量未定'),true);
     await mark(id,'前·再撤共同前缀');
     await click('再撤共同前缀');
     await stopped('K02 已停新问','时限讲解暂停');
     await click('原局事件');
     await check(id,'共用前缀撤销后单留合法后轨和破口差',(await body()).match(/26:22|22 秒|12 秒/g),['26:22','12 秒']);
     await click('时限讲解');
   }else{
     await click('独查研究记录');
     await check(id,'研究成员的独立观测仍可读取',[target(),(await body()).includes('FG-02')],['M07',true]);
     await click('时限讲解');
   }
   if(rule){
     await mark(id,'前·先取另一构建的批准，拒绝跨域替换');
     await click('核对另一构建的规则');
     await stopped('K02 错构建不复签','不能用来恢复 G1');
     await check(id,'不准错构建重算',await act('proofRebuild').count(),0);
     await click('先不使用');
   }
   await mark(id,'前·补证后按新批准重取');
   await click(rule?'取得同域规则和新批准':'取得新送达和新批准');
   await stopped('K02 重算前不开放','仍需核对读权');
   await click('重算并重开原位置');
   await check(id,'重取 G1 本人时限',[target(),(await body()).includes('25:18'),(await body()).includes('6 秒')],['K02',true,true]);
   if(!rule){
     await mark(id,'前·再遇同题撤回和送达冲突');
     await open();await click('撤回本席收报');await click('另提缺证题');await click('模拟送达记录冲突');
     await stopped('K02 两种回答都停','两种判断都暂停');
   }
 };
 const race=async id=>{
   await fresh('K02');await mark(id,'前·学习时限后，另设期限后仍通畅');
   await click('分步核对试算');await at('B02');
   const result=()=>p.locator('#pr-status').innerText();
   const confirmation=()=>button('确认本次试算').isEnabled();
   await check(id,'已受理出发点恰到',(await result()).match(/拟启 25:18|恰到|26:00|42 秒|已确认 25:18/g),['拟启 25:18','恰到','26:00','42 秒','已确认 25:18']);
   for(const failure of ['依据详情','时限']){
     const isProof=failure==='依据详情';
     await mark(id,'前·先提交 1 毫秒之差，随即修改条件，'+failure+'随后超时');
     await click('试 25:18.001');
     await check(id,'旧题在途，两项分别忙',[(await result()).includes('拟启 25:18.001'),await main.locator('[aria-busy=true]').count(),await confirmation()],[true,2,false]);
     await click('试 25:22');await click(failure+'超时');
     const outcome=async()=>{
       const str=await result();
       return [str.includes('拟启 25:22'),str.includes('已超时'),str.includes('超 4 秒'),str.includes('26:04'),str.includes('42 秒'),str.includes('超 1 毫秒'),await confirmation()];
     };
     const expected=[true,true,isProof,isProof,!isProof,false,false];
     await check(id,failure+'失败时保留另一项，不能确认',await outcome(),expected);
     await mark(id,'前·旧回答迟回');
     await click('接收上次迟回');await check(id,'不覆盖新问题及其失败状态',await outcome(),expected);
     await mark(id,'前·共享复核界面查看，并仅重试失败项');
     await workspace('verify');await click('查试算进度');
     await check(id,'共享界面同条件同失败，不泄漏旧答',[(await read()).includes('拟启 25:22'),(await read()).includes('已超时'),(await read()).includes('超 1 毫秒')],[true,true,false]);
     await dialog.getByRole('button',{name:'只重试'+failure,exact:true}).click();
     await check(id,'仅重试失败部分，已核 42 秒与超 4 秒',(await read()).match(/超 4 秒|26:04|42 秒|仅重取(?:依据详情|时限)/g),['超 4 秒','26:04','42 秒','仅重取'+failure]);
     await click('关闭当前层');
     await check(id,'现在才可确认',await confirmation(),true);
     await mark(id,'前·撤销试改回到已受理条件');await click('撤销试改');
     await check(id,'重验 25:18，旧编辑不生效',[(await result()).includes('拟启 25:18 ·'),(await result()).includes('恰到'),(await result()).includes('25:22'),await confirmation()],[true,true,false,false]);
   }
   await mark(id,'前·独立接收毫秒边界，确认后再试另一条件');
   await click('试 25:18.001');await click('两项都到');
   await check(id,'毫秒翻转可见',(await result()).match(/超 1 毫秒|26:00.001/g),['超 1 毫秒','26:00.001']);
   await click('确认本次试算');await click('试 25:22');await click('时限超时');await click('撤销试改');
   await check(id,'撤编辑不会撤销已受理业务',(await result()).match(/拟启 25:18.001|已确认 25:18.001/g),['拟启 25:18.001','已确认 25:18.001']);
 };
 const journey=async id=>{
   const exact=(key,value)=>main.locator('button[data-a="'+key+'"][data-id="'+value+'"]');
   const current=async(code,...items)=>{
     const screen=await body();
     await check(id,code+' 逐项核对', [target(),...items.map(x=>screen.includes(x)?x:'未见 '+x)],[code,...items]);
   };
   const prior=async code=>{await act('back').click();await at(code)};
   await fresh('M01');await mark(id,'前·选获准 FG-01 的 A 席前缀');
   await click('先看本人时限');await current('M03','FG-01','25:12');
   await click('进入时刻工作台');await current('M04','25:12','25:18');
   await click('查当时的选择');await current('M05','E06.a','E06.b','E06.c','E06.d','25:54','6 秒');
   await check(id,'前缀中不披露实启、到齐、破口与观察时刻',/25:40|26:22|26:10|25:10/.test(await body()),false);
   await mark(id,'前·申请赛后，独查同刻事件');
   await click('申请赛后核对');await at('M04');
   for(const [field,label] of [['order','issued'],['accept','accepted'],['start','started'],['arrive','东门内侧']]){
     await mark(id,'前·切换 E08.'+field);
     await p.locator('#m-event').selectOption('E08.'+field);
     await current('M04',field==='arrive'?'26:22':'25:40',label);
   }
   await exact('mSpot','F').click();
   await current('M04','晚 22 秒','晚 12 秒','渡口');
   await mark(id,'前·移除破口，交接差和到齐手选点应保留');
   await main.locator('#m-remove summary').click();await click('移除破口记录');
   await check(id,'去掉破口只撤对应差值',[(await body()).includes('晚 22 秒'),(await body()).includes('缺破口记录'),await p.locator('#m-event').inputValue()],[true,true,'E08.arrive']);
   await click('恢复破口记录');await current('M04','晚 22 秒','晚 12 秒');
   await click('报告');await at('M06');
   await exact('mrChapter','4').click();
   for(const [claim,atom,value] of [
     ['F409.2','E08.order','25:40'],['F409.3','E08.accept','25:40'],['F409.4','E08.start','25:40'],
     ['F412.2','E09.breach','12 秒'],['F413.1','E06.a','22 秒'],['F413.1','E08.arrive','22 秒']
   ]){
     await mark(id,'前·句段 '+claim+' 回查 '+atom);
     await exact('mrSentence',claim.split('.')[0]).click();await exact('mrClaim',claim).click();
     await exact('mrAtom',atom).click();await at('M04');
     const proof=await main.locator('#mr-field').innerText();
     await check(id,claim+' 原字段 '+atom,[proof.includes(claim),proof.includes(atom),proof.includes(value)],[true,true,true]);
     await prior('M06');
   }
   await prior('M04');
   await check(id,'回到原到场和手选渡口镜头',[await p.locator('#m-event').inputValue(),await exact('mSpot','F').getAttribute('aria-pressed')],['E08.arrive','true']);
   await mark(id,'前·正向先从到齐查知识，再从知识查规则');
   await click('核对条件');await current('K02','25:12','25:18','6 秒');
   await click('查外路');await current('W02','84 距离单位','42000 毫秒');
   await prior('K02');await prior('M04');
   await check(id,'两次回退仍在到齐焦点',[await p.locator('#m-event').inputValue(),await exact('mSpot','F').getAttribute('aria-pressed')],['E08.arrive','true']);
   await mark(id,'前·G1 条目回查母子依据，另立 G2 比较');
   await click('查路线');await current('W02','84 距离单位','42000 毫秒');
   await click('查看依据 · 路线条件值');
   await check(id,'外路距离与速度来源',[(await read()).includes('/layouts/G1/outer_u'),(await read()).includes('speed_u_per_s')],[true,true]);
   await click('关闭当前层');
   await click('另试路线条件');await current('W03','初始余量 ＋6000 毫秒','最迟 25:18');
   await p.locator('#w-routebuild').selectOption('G2');
   await click('应用路线');
   const side=()=>p.locator('#w-route-right').innerText();
   await check(id,'独查 G2 不能带原局时限',[(await side()).includes('50000 毫秒'),(await side()).includes('最迟')],[true,false]);
   await p.locator('#w-borrow').check();await click('应用路线');
   await check(id,'借用条件后差两秒',[(await side()).includes('最迟 25:10'),(await side()).includes('已迟 2000 毫秒')],[true,true]);
   await click('核原局时限');await click('核时限与反例');
   await current('K02','25:12','25:18','6 秒');
   await mark(id,'前·三处供给与四项原件');
   await click('查原时限');
   const original=await read();
   await check(id,'一窗取三处支持和四项凭据',original.match(/P03\.2|P04\.1|P02\.3|E06\.[abcd]/g),['P03.2','E06.a','P03.2','E06.d','P04.1','E06.b','P02.3','E06.c']);
   for(const [n,expected] of ['26:00','先于同刻判断','42 秒','全部释放'].entries()){
     await dialog.locator('[data-a=kRead][data-id="'+n+'"]').click();
     await check(id,'逐项原证 '+n,(await read()).includes(expected),true);await back();
   }
   await click('关闭当前层');
   await mark(id,'前·异局反例回原根');
   await click('看反例 FG-02/B');await click('查看跨局研究');
   await current('M07','4/6','3/5','3/6');
   await click('FG-02/B');await current('M04','1758000','1803000','+3000 毫秒');
   await prior('M07');await prior('K01');await prior('K02');
   await mark(id,'前·由本人题建私人分支，迟一毫秒翻转');
   await click('试算出发');await at('B02');
   const answer=()=>p.locator('#b-result').innerText();
   await click('25:18');
   await check(id,'压线到达',(await answer()).includes('压线到达'),true);
   await click('后移 1 毫秒');
   await check(id,'超 1 毫秒无续通，不报具体到达',[(await answer()).includes('1 毫秒'),(await answer()).includes('不能估计到达')],[true,true]);
   await click('假设期限后仍畅通');await click('25:22');
   await check(id,'改拟启，机会保持不变',[(await answer()).includes('初始余量 +6 秒'),(await answer()).includes('条件到达 26:04')],[true,true]);
   await mark(id,'前·回原事件');
   await act('origin').click();await at('M04');
   await check(id,'回到实际到齐，未带入推演',[await p.locator('#m-event').inputValue(),await exact('mSpot','F').getAttribute('aria-pressed'),(await body()).includes('晚 22 秒')],['E08.arrive','true',true]);
   await prior('B02');await mark(id,'前·原局实启');
   await act('actual').click();await at('M04');
   await check(id,'实启与同刻受理分开，镜头西坡',[await p.locator('#m-event').inputValue(),await exact('mSpot','W').getAttribute('aria-pressed')],['E08.start','true']);
   await prior('B02');await prior('K02');await current('K02','25:12','25:18','6 秒');
 };
 const combined=async id=>{
   await fresh('M04');await bookmark();await click('尝试复位');
   await mark(id,'前·原局破口另缺，再撤 G1');
   await main.locator('#m-remove summary').click();await click('移除破口记录');
   await open();await click('撤回 G1 外路规则');
   const record=async()=>[(await body()).includes('26:22'),(await body()).includes('22 秒'),(await body()).includes('12 秒')];
   await check(id,'组合后只保留可核的交接差',await record(),[true,true,false]);
   await click('取得同域规则和新批准');await click('重算并重开原位置');
   await check(id,'补规则不能重取缺失的破口',[await p.locator('#m-event').inputValue(),(await body()).includes('缺破口记录')],['E08.arrive',true]);
 };


 // 第二版 C01。真正切换事件、观察点、对象，撤回时只保留获权的位置。
 const liveAction=(key,id)=>main.locator('button[data-a="'+key+'"][data-id="'+id+'"]');
 const expand=async id=>{
   if(await p.locator(id).getAttribute('open')===null)await p.locator(id+' > summary').click();
 };
 async function selectMember(atom,spot,horse,after=false){
   if(after){
     await fresh('M01');await click('先看本人时限');await click('进入时刻工作台');
     await click('查当时的选择');await click('申请赛后核对');await at('M04');
   }else await fresh('M04');
   await p.locator('#m-event').selectOption(atom);
   await liveAction('mSpot',spot).click();
   await expand('#m-objects');await click('a'+horse);await click('试撤连通资料');
 }
 async function inspectMember(){
   await expand('#m-objects');
   return [
     await p.locator('#m-event').inputValue(),
     await main.locator('.m-spots button[aria-pressed=true]').getAttribute('data-id'),
     (await main.locator('.m-object-state').innerText()).split(' · ').slice(0,3),
     await main.locator('.m-scene .fa-figure').count(),(await body()).includes('缺少连通资料')
   ];
 }
 const restoreEntry=async rule=>{
   await click(rule?'取得同域规则和新批准':'取得新送达和新批准');
   await click('重算并重开原位置');
 };
 const disableEntry=async rule=>{
   await open();await click(rule?'撤回 G1 外路规则':'撤回本席收报');
 };
 const heldAnchor=async()=>{
   const values=await p.locator('#pr-origin dd').allInnerTexts();
   return [target(),...values];
 };
 const branchReturn=async()=>{
   const id='AC003';
   for(const [where,label,atom,t,spot,member] of [
     ['B02','试算出发','E08.arrive','26:22','F','10'],
     ['W02','查路线','E08.accept','25:40','W','12'],
     ['K02','核对条件','E08.order','25:40','G','11']
   ]){
     await mark(id,'前·'+where+' 主动返回、后退和前进，保持首代与文字事件');
     await selectMember(atom,spot,member);
     const expected=[atom,spot,['a'+member,'首代',t],0,true];
     await check(id,where+' 出站选择',await inspectMember(),expected);
     await click(label);await at(where);await act('origin').click();await at('M04');
     await check(id,where+' 主动回原事件',await inspectMember(),expected);
     await p.goBack();await at(where);await p.goBack();await at('M04');
     await check(id,where+' 两次历史后退',await inspectMember(),expected);
     await p.goForward();await at(where);await p.goForward();await at('M04');
     await check(id,where+' 两次历史前进',await inspectMember(),expected);
     await click('恢复路线示意');
     await check(id,where+' 仅在主动补图后重新显示',await inspectMember(),[...expected.slice(0,3),1,false]);
   }
 };
 async function repairLocation(){
   for(const [atom,time,spot,name,member,where,rule] of [
     ['E08.arrive','26:22','W','西坡','10','through',false],
     ['E06.a:due','26:00','G','东门','12','here',true],
     ['E08.start','25:40','W','西坡','11','here',true],
     ['E08.accept','25:40','F','渡口','9','here',false],
     ['E08.order','25:40','S','南外路','12','through',true],
     ['E06.a:due','26:00','W','西坡','11','via',false],
     ['E08.arrive','26:22','F','渡口','12','via',true]
   ]){
     const id=rule?'AC046':'AC045',phrase=atom+' · '+spot+' · a'+member+' · '+where;
     const before=[atom,spot,['a'+member,'首代',time],0,true];
     const during=['M04',time+' · '+atom,name,'a'+member+' · 首代','连通资料缺失，保留文字事件'];
     await mark(id,'前·补证定位 '+phrase);await selectMember(atom,spot,member,where==='through');
     await check(id,'出站前 '+phrase,await inspectMember(),before);
     if(where==='through'){await click('核对条件');await click('试算出发');await at('B02')}
     if(where==='via'){await click('查路线');await click('另试路线条件');await at('W03')}
     await disableEntry(rule);
     if(where==='through'){
       await click('时限讲解');if(!rule)await click('另提缺证题');
       await click('原局事件');
     }
     if(where==='via')await click('原局事件');
     await check(id,'撤回后独立核对 '+phrase,await heldAnchor(),during);
     await click('报告引文');await at('M06');await p.goBack();await at('M04');
     await check(id,'后退时原定位不漂移 '+phrase,await heldAnchor(),during);
     await p.goForward();await at('M06');await click('原局事件');
     await check(id,'主动回位保留原选择 '+phrase,await heldAnchor(),during);
     if(where==='via')await click('构建比较');
     await restoreEntry(rule);
     if(where==='via'){await at('W03');await act('origin').click()}
     await at('M04');
     await check(id,'补证后仍在原位置 '+phrase,await inspectMember(),before);
     await click('恢复路线示意');
     await check(id,'补图后仍在原位置 '+phrase,await inspectMember(),[...before.slice(0,3),1,false]);
   }
   await fresh('K02');await mark('AC045','前·冷开没有原事件，不能假设到齐');
   await disableEntry(false);await click('原局事件');
   await check('AC045','无返回点先提示重选',[(await body()).includes('没有精确的原局来处'),await main.locator('#pr-origin').count()],[true,0]);
   await restoreEntry(false);
   await check('AC045','重算后无精确定位，不代选事件',[(await body()).includes('请重新选择原事件'),await p.locator('#m-event').count()],[true,0]);
   await mark('AC046','前·对象已换代，不得借重取规则复归旧对象');
   await selectMember('E08.arrive','G','11');await expand('#m-objects');await click('试换同号下一代');
   await disableEntry(true);await restoreEntry(true);
   await check('AC046','对象代次不符，重算后停在重选入口',[(await body()).includes('请重新选择原事件'),await p.locator('#m-event').count()],[true,0]);
 }

 // 同窗联查。撤补一份受理不得使另一来源或个人终态恢复到预置值。
 async function joint(){
   const id='AC046';
   await fresh('M04');await mark(id,'前·另撤控制轨、整份结算，缩小研究范围后再撤补规则');
   await expand('#m-remove');await click('移除控制轨');await click('移除整份结算');
   await act('access').filter({visible:true}).first().click();await act('shrink').click();await at('M01');
   await click('先看本人时限');await click('进入时刻工作台');await click('查当时的选择');await click('申请赛后核对');
   await p.locator('#m-event').selectOption('E08.arrive');
   await disableEntry(true);await click('独查研究记录');
   await check(id,'保留其余观察，缩域样本不再进入独查',[(await body()).includes('FG-02'),(await body()).includes('FG-05')],[true,false]);
   await click('原局事件');await restoreEntry(true);await click('分层分析');
   const layer=async key=>{
     if(!await liveAction('mrLayer',key).count())await liveAction('mrTower',key[0]).click();
     await liveAction('mrLayer',key).click();return main.locator('.mr-conclusion').innerText();
   };
   await check(id,'控制轨和结算不能随 G1 规则补回',[await layer('L4'),await layer('M7')],['缺少控制轨，重合时长待核','胜负待核 · 时长待核']);

   await fresh('M04');await mark('AC045','前·先撤外路两版配对，再撤收报');
   await p.locator('#m-event').selectOption('E08.arrive');
   await click('查路线');await click('另试路线条件');
   await p.locator('#w-routebuild').selectOption('G2');await p.locator('#w-borrow').check();await click('应用路线');
   await check('AC045','配对时借用明确条件确实晚两秒',(await p.locator('#w-route-right').innerText()).includes('已迟 2000 毫秒'),true);
   await click('查看构建差异');await p.locator('#w-unpaired').check();await p.goBack();await at('W03');
   await disableEntry(false);
   await check('AC045','已撤的两侧配对不能被缺证模式重开',[(await body()).includes('版本差已停用'),(await body()).includes('多用')],[true,false]);
   await restoreEntry(false);await p.locator('#w-routebuild').selectOption('G2');await click('应用路线');
   const pair=await p.locator('#w-route-right').innerText();
   await check('AC045','重算后右侧仍只能读独立定义',[pair.includes('外路未配对'),pair.includes('50000 毫秒'),pair.includes('最迟')],[true,true,false]);

   await fresh('K04');await mark(id,'前·个人旧轮放弃，再重算规则');
   await click('放弃本次');await click('确认放弃');await click('回知识目录');
   await disableEntry(true);await restoreEntry(true);
   await workspace('desk');
   await check(id,'旧轮仍结束，同号无续答',[(await read()).includes('本轮已结束'),(await read()).includes('已交回执 0 份'),await dialog.locator('[data-a=svContinue][data-id=exercise]').count()],[true,true,0]);
 }

 async function oldAuthority(){
   const id='AC045';
   const pickSample=async()=>{
     await click('查看系列赛');await click('第 2 局');await click('查看来访队样本');
   };
   await fresh('M01');await mark(id,'前·旧样本已撤，补足收报不等于补回样本');
   await pickSample();await click('确认本批样本');await click('撤去首局样本');await click('确认撤样');
   await click('确认本批样本');await check(id,'先核撤样后原批',(await body()).includes('同侧合流 2/3'),true);
   await disableEntry(false);await click('另提缺证题');await restoreEntry(false);
   await p.locator('[data-a=home][data-id=M]:visible').last().click();await at('M01');await pickSample();
   await check(id,'新许可未使来访第一局重现',[(await body()).includes('v1 · 系列'),(await body()).includes('待确认 · 第 2 批')],[false,true]);
   await click('确认本批样本');
   await check(id,'再次核对后仍为两次同侧合流',(await body()).includes('同侧合流 2/3'),true);

   await fresh('K05');await mark(id,'前·教练放弃的轮次，在旧讲解失权与新授权后仍终结');
   await click('放弃本轮');await click('确认放弃');await click('回知识目录');
   await bookmark();await click('打开旧修订');await click('撤去讲解和原值读权');
   await p.keyboard.press('/');await p.goBack();
   await check(id,'仅中性拒绝且没有旧搜索窗口',[(await body()).trim().split(/\s+/),await dialog.count()],[['当前内容不可用','重新核验身份'],0]);
   await click('重新核验身份');await workspace('desk');
   await check(id,'重验后只能读取终态',(await read()).includes('课堂 L@3 · 第 1 轮 · 已结束 · 已交回执 0 份'),true);
   await click('查看课堂第 1 轮');
   await check(id,'旧轮禁止再交、揭晓或覆盖',[(await body()).includes('本轮已结束'),await act('kSubmit').count(),await act('kReveal').count()],[true,0,0]);
 }

 const ledger=async id=>{
   const tool=()=>act('access').filter({visible:true}).first().click();
   const close=async()=>{while(await dialog.count()){await back();await p.waitForTimeout(50)}};
   const exact=async(action,key)=>dialog.locator('[data-a="'+action+'"][data-id="'+key+'"]').click();
   const select=async key=>{await tool();await exact('svIdentity',key)};
   const receive=async label=>{await click('试 '+label);await click('两项都到');await click('确认本次试算')};
   const room=p.locator('#pr-status');
   const recovered=async(label,area=room,ms=true)=>{
     const str=await area.innerText();
     const start=ms?'25:18.001':'25:22',delta=ms?'超 1 毫秒':'超 4 秒',arrival=ms?'26:00.001':'26:04';
     const good=['拟启 '+start+' · G1',delta,'条件到达 '+arrival,'84 ÷ 2 = 42 秒','最近已确认 '+start+'。'];
     await check(id,'R06 '+label,[good.filter(x=>str.includes(x)),/正在核验|已超时|恰到|上次回复/.test(str),
       str.includes(ms?'25:22':'25:18.001'),await area.locator('[aria-busy=true], [data-a=proofRetry]').count()],
       [good,false,false,0]);
   };
   const stopped=async label=>{
     await check(id,'R06 '+label,[await room.count(),await p.locator('[data-a=proofRace],[data-a=proofReceipt],[data-a=proofProgress],[data-a=proofLate],[data-a=proofRetry]').count(),
       /25:18\.001|最近已确认|试改已撤销|超 1 毫秒|两项都到/.test(await p.locator('body').innerText())],[0,0,false]);
   };
   const fromSettings=async()=>{await open();await dialog.getByRole('button',{name:'分步核对试算',exact:true}).click();await room.waitFor()};
   const fromSource=async(label,ms=true)=>{await workspace('verify');await click('查试算进度');await recovered(label,dialog,ms);await close()};
   const waiting=async()=>{await click('试 25:18.001');await click('试 25:22');await click('时限超时')};
   await fresh('K02');await mark(id,'R06 前·从知识时限分步提交 1518001 毫秒，接收两项后确认');
   await click('分步核对试算');await receive('25:18.001');await recovered('首次受理');
   await click('查看已确认的分支');
   await check(id,'R06 独立 B02 采用同一个毫秒值及通行假设',[await p.locator('#b-time').inputValue(),(await p.locator('#b-result').innerText()).includes('超 1 毫秒')],['25:18.001',true]);
   await click('分步核对试算');await recovered('从 B02 重入分步核对');
   await p.goBack();await p.locator('#b-time').waitFor();await p.goForward();await recovered('浏览器后退再前进仍为已受理状态');
   await mark(id,'R06 前·只有 FG-05 撤权，按复审原入口重读 FG-01');
   await tool();await click('缩小比赛范围 · 撤一局并重查');await at('M01');
   await p.locator('#late').waitFor();await stopped('旧代关闭，未附带私有结果');
   await fromSettings();await click('查看受理记录');await recovered('撤 FG-05 后从凭据读回原回执',dialog);await close();
   await fromSource('缩域后 S04 复核，值与分支一致');
   await mark(id,'R06 前·提交两次未确认试改，时限槽超时，查受理不改变在查状态');
   await waiting();await click('查看受理记录');await recovered('受理记录只给已确认值，排除在查失败的 25:22',dialog);
   await close();
   await check(id,'R06 回到当前失败槽，旧回复仍待丢弃',[(await room.innerText()).match(/拟启 25:22|已超时|42 秒|已确认 25:18.001/g),await act('proofLate').count(),await button('确认本次试算').isEnabled()],
      [['拟启 25:22','已超时','42 秒','已确认 25:18.001'],1,false]);
   await workspace('share');await exact('svRevoke','a');await act('svConfirm').click();await close();
   await recovered('撤独立共享后重查，旧失败与未确认试改均清');
   await check(id,'R06 无旧迟回可收，不能重复确认',[await act('proofLate').count(),await button('确认本次试算').isEnabled()],[0,false]);
   for(const [account,label] of [['guest','更换主体'],['blank','更换工作区']]){
     await mark(id,'R06 前·'+label+'，原人在查有失败项、临时编辑和迟回');
     await waiting();await select(account);await stopped(label+'后空域不携带原题');
     await p.goBack();await stopped(label+'后退不复活旧返回');
     await main.locator('[data-a=svIdentity][data-id=demo]').click();await stopped(label+'后进入公开示例，无私人回执');
     await workspace('verify');await stopped(label+'后公开 S04 不出现原人记录');await close();
     await select('owner');await fromSource(label+'后重新获准，先从 S04 明确核验原回执');
     await fromSettings();await recovered(label+'后返回教甲教学 W，不恢复原人草稿');
   }
   for(const rule of [true,false]){
     const source=rule?'G1 外路规则':'本席收报';
     await mark(id,'R06 前·原题另提试改未确认，再撤'+source);
     await click('试 25:22');await click('依据详情超时');await open();await click('撤回'+(rule?' ':'')+source);
     await stopped('撤'+source+'时只保留停用提示');
     await p.goBack();await stopped('撤'+source+'时历史不能恢复');
     await click(rule?'取得同域规则和新批准':'取得新送达和新批准');await stopped('取得新件仍要重核'+source);
     await click('重算并重开原位置');await recovered('补'+source+'回到原分步窗口，按本次授权核原受理值');
     await fromSource('补'+source+'后 S04 同步重查，无上次超时');
   }
   await mark(id,'R06 前·仅重试超时的依据，确认新拟启 25:22，再退权重入');
   await click('试 25:22');await click('依据详情超时');await workspace('verify');await click('查试算进度');
   await dialog.locator('[data-a=proofRetry]').click();await close();await click('确认本次试算');await recovered('新受理覆盖最近值',room,false);
   await click('试 25:18.001');await tool();await click('模拟撤销访问');await stopped('整窗撤权即清退');
   await p.goBack();await stopped('整窗撤权后退不能恢复');
   await click('重新进入公开示例');await stopped('未核原人时禁止查账');
   await select('owner');await fromSource('重验教甲只查新受理，旧条件不复活',false);
   await fromSettings();await click('试 25:18.001');await click('撤销试改');await recovered('撤销编辑只恢复最新受理 25:22',room,false);
   await mark(id,'R06 前·独立冷开，不传上一窗口受理值');
   await fresh('K02');await click('分步核对试算');
   await check(id,'R06 独立新文档回到题设初始条件',(await room.innerText()).match(/拟启 25:18 ·|恰到|最近已确认 25:18。|25:22|25:18\.001/g),['拟启 25:18 ·','恰到','最近已确认 25:18。']);
 };
 const crossStudy=async id=>{
   const rates=()=>main.locator('.st-rates strong').allInnerTexts();
   for(const [numbers,values] of [[['03'],['0/1','0/1','1/1']],[['01','03'],['0/2','0/2','1/2']],[['01','03','04'],['1/3','1/3','1/2']]]){
     const subset='所选 '+numbers.map(x=>'FG-'+x).join('、');
     await fresh('M01');await mark(id,'R03 前·'+subset+'，近路按局只看反例，经分步核对和已确认分支回原研究');
     for(const n of numbers)await click('勾选 FG-'+n);
     await click('预览研究样本');await click('确认冻结并比较');
     await click('03 改近路');await click('按局');await click('只看反例');
     const actual=async label=>{
       const txt=await main.locator('.st-knowledge').innerText();
       await check(id,'R03 '+subset+' · '+label, [await rates(),txt.includes(subset+' · 03 改近路')],[values,true]);
     };
     const detail=async label=>{
       await check(id,'R03 '+subset+' · '+label, [await rates(),(await body()).includes(subset),
          await button('按局').getAttribute('aria-pressed'),await button('只看反例').getAttribute('aria-pressed'),
          await main.locator('.st-records .st-row button').allInnerTexts()],[values,true,'true','true',['FG-03/A']]);
     };
     await detail('核原批成员、条件和视图');
     await click('对照知识判断');await actual('进入 K02');
     await click('分步核对试算');await click('试 25:18.001');await click('两项都到');await click('确认本次试算');
     if(numbers.length===3){
       await click('试 25:22');await workspace('share');
       await dialog.locator('[data-a=svRevoke][data-id=a]').click();await act('svConfirm').click();
       await back();await dialog.waitFor({state:'hidden'});
       await check(id,'R03 R06 撤共享后原受理重取，在查编辑消失',(await main.locator('#pr-status').innerText()).match(/超 1 毫秒|最近已确认 25:18\.001|25:22/g),['超 1 毫秒','最近已确认 25:18.001']);
     }
     await click('查看已确认的分支');await click('查时限判断');await actual('从 B02 原题主动回查');
     await click('展开跨局研究');await detail('重开 M07');
     await p.goBack();await at('K02');await actual('历史返回 K02');
     await p.goForward();await at('M07');await detail('历史前进 M07');
   }
 };
 const jointLesson=async id=>{
   const tool=()=>act('access').filter({visible:true}).first().click();
   for(const page of ['K04','K05']){
     const home=page==='K04',name=home?'个人':'课堂';
     await fresh('K02');await mark(id,'R04 R06 前·已有独立受理和未确认试改，转入'+name+'待揭');
     await click('分步核对试算');await click('试 25:18.001');await click('两项都到');await click('确认本次试算');
     await click('试 25:22');await click('依据详情超时');
     await act('back').click();await at('K02');await liveAction('kNav',page).click();await at(page);
     if(!home)await liveAction('kRole','b').click();
     const form=main.locator('form[data-a=kSubmit]');
     for(const key of ['A140','B146','A','B'])await form.locator('input[value="'+key+'"]').check();
     await form.locator('[name=choice]').selectOption({index:2});
     for(const [field,value] of Object.entries({reason:'先据本房信号',check:'确认双线进度',defer:'暂缓无关操作',exit:'若超时则切回主队',confidence:'67'})){
       await form.locator('[name='+field+']').fill(value);
     }
     await form.locator('[type=submit]').click();await click('确认锁答');
     if(!home)await liveAction('kRole','host').click();
     const locked=async label=>{
       await tool();
       const str=await p.locator('body').innerText();
       await check(id,'R04 R06 '+name+label,[await p.locator('[data-a=share],[data-a=verify],[data-a=proofOpen],[data-a=proofRace],[data-a=proofProgress],[data-a=proofReceipt]').count(),
         /25:18\.001|超 1 毫秒|最近已确认|152 秒脱险|162 秒确认|先据本房信号/.test(str)],[0,false]);
     };
     await locked('未揭晓时没有普通查证入口');await click('模拟撤销访问');await click('重新进入公开示例');
     await locked('异域不能从凭据找回原答');await dialog.locator('[data-a=svIdentity][data-id=owner]').click();await at(page);
     await locked('重验教甲后仍停原课次');
     await click('我的学院');
     await check(id,'R04 '+name+'只显示该题获准进度',[(await read()).includes(home?'本人已锁答':'已交回执 1 份'),await act('svContinue').count(),await act('svOutcome').count()],[true,0,0]);
     await back();await dialog.waitFor({state:'hidden'});
     if(home)await act('kReveal').click();
     else {await act('kQuit').click();await act('kEnd').click()}
     await workspace('verify');await click('查试算进度');
     await check(id,'R04 R06 '+name+'合法结束再查独立受理，撤权前草稿不复生',(await read()).match(/拟启 25:18\.001|超 1 毫秒|最近已确认 25:18\.001|25:22|超时|先据本房信号/g),
       ['拟启 25:18.001','超 1 毫秒','最近已确认 25:18.001']);
   }
 };
 const reportRecheck=async id=>{
   await fresh('M04');await mark(id,'R02 前·撤控制、破口与收报，再查整句和原证');
   await p.locator('#m-event').selectOption('E08.arrive');
   await main.locator('#m-remove summary').click();await click('移除控制轨');await click('移除破口记录');
   await disableEntry(false);await click('报告引文');
   const route=key=>main.locator('button[data-a=proofRoute][data-ref="'+key+'"]');
   const visible=()=>main.locator('.pr-claims button').allInnerTexts();
   const names=await visible();
   await check(id,'R02 停用收报和破口整句，其他摘述都有完整落句',
     [names.filter(x=>!x.endsWith('。')),names.filter(x=>/F402|F406|F404\.[34]|F412|26:10|12 秒/.test(x)),names.map(x=>x.split(' ')[0])],
       [[],[],['F401.1','F401.2','F403.3','F403.4','F404.1','F404.2','F408.2','F409.2','F409.3','F409.4','F409.5','F411.1','F413.1','F414.1']]);
   for(const [ref,excerpt] of [['F411.1','四骑于 26:22 抵达东门内侧。'],['F413.1','四骑比计划交接时刻晚到 22 秒。'],['F409.3','四骑回防令于 25:40 受理。']]){
     await route(ref).click();
     await check(id,'R02 '+ref+' 独立可证且无破口差',[(await body()).includes('独立摘述 · '+excerpt),await route('E09.breach').count()],[true,0]);
   }
   await click('时限讲解');await click('再撤共同前缀');await click('报告引文');
   await check(id,'R02 再撤共同前缀后不从到齐反推截止或差值',[(await visible()).map(x=>x.split(' ')[0]),/26:00|晚到 22 秒|12 秒/.test(await body())],
     [['F409.2','F409.3','F409.4','F409.5','F411.1','F414.1'],false]);
 };
 // V01 · 原证、计算界和另一道缺证题不能共用一个读权。
 const boundary=async rule=>{
   const id=rule?'AC046':'AC045',kind=rule?'撤 G1 规则':'撤收报';
   const window=p.locator('body'),route=ref=>main.locator('[data-a=proofRoute][data-ref="'+ref+'"]');
   const checkHere=async(label,terms=[],extra=null)=>{
     const surface=await window.innerText(),tree=await window.ariaSnapshot(),names=await p.locator('[aria-label],[title],[alt],[aria-valuetext],[aria-description]').evaluateAll(
       els=>els.map(el=>['aria-label','title','alt','aria-valuetext','aria-description'].map(k=>el.getAttribute(k)).join(' ')).join(' '));
     const banned=/25:18|1518(?:000)?|25:54|6 秒余量|余 6 秒|原位置可重查|外路最晚启动|本次定位/;
     const sample=source=>[terms.filter(piece=>source.includes(piece)),banned.test(source),extra?extra.test(source):false];
     await check(id,'V01 '+kind+' · '+label,[target(),sample(surface),sample(tree),banned.test(names+' '+await p.title()),await p.locator('#pr-origin').count()],
       [label.slice(0,3),[terms,false,false],[terms,false,false],false,0]);
   };
   const estimate=['原估时 · E06.b','25:12','估为 42 秒','不据此签发路线规则'];
   const raw=async(label,wasBoundary=true)=>checkHere('M04 '+label,wasBoundary?[...estimate,'原时间轴定位已停用']:estimate);
   const readBack=async(page,forward=false)=>{if(forward)await p.goForward();else await p.goBack();await at(page)};
   await mark(id,'V01 前·从原局手选 E06.b 计算界、西坡与 a11，'+kind);
   await selectMember('E06.b','W','11');
   const pin=['E06.b','W',['a11','首代','25:18'],0,true];
   await check(id,'V01 '+kind+' · 原始有效计算界',await inspectMember(),pin);
   await disableEntry(rule);await raw('撤后立即核独立原话');
   await click('路线资料');await checkHere('W02 路线原卡',[rule?'G1 外路核验值停用':'84 个距离单位']);
   await click('原估时 · E06.b');await raw('从路线资料回原估时');
   await readBack('W02');await checkHere('W02 后退重查资料',['原估时 · E06.b']);
   await readBack('M04',true);await raw('历史前进不重用原时限');
   await click('报告引文');await checkHere('M06 旧解停，独立估时仍可查',['旧引文已停用','F404.2','这里只查原估时'],/F404\.[34]/);
   await route('F404.2').click();
   await checkHere('M06 逐句重核 F404.2',['按原路线表估计','含启动共需 42 秒','原估时 · E06.b'],/F404\.[34]/);
   await click('原估时 · E06.b');await raw('从独立摘述回原估时');
   await click('构建比较');await checkHere('W03 仅留合法项目',[rule?'版本差已停用':'另一版多用']);
   await click('独查 G2 资料');await checkHere('W02 独查 G2',['100 个距离单位','50 秒']);
   await click('原估时 · E06.b');await raw('G2 资料不能补 G1');
   await click('私人分支');await checkHere('B02 不显示试算结果',['分支估算和确认均已停用']);
   await click('核对依赖的时限');await checkHere('K02 未发新问',[rule?'时限讲解暂停':'另提缺证题']);
   if(rule){
     await click('独查研究记录');
     const history=await body();
     await check(id,'V01 独立 FG-03 的实启恰在 25:18，原始记录不能一并抹去',
       [history.match(/25:18/g),/FG-03[\s\S]*?命令根 m4 · 实启 25:18 · 到齐 26:00/.test(history),/外路最晚|本次定位|余量/.test(history)],
       [['25:18'],true,false]);
     await click('原局事件');await raw('从研究返回仍独立核原件');
     await click('核对另一构建的规则');await checkHere('M04 异构建批准无效',['不能用来恢复 G1','估为 42 秒']);
     await click('先不使用');await raw('放弃错版不恢复旧界');
   }else{
     await mark(id,'V01 前·单独提交缺证题，查原件，再撤新题许可及共同前缀');
     await click('另提缺证题');
     const answer=async label=>{
       const visible=await body(),tree=await main.ariaSnapshot();
       await check(id,'V01 '+label,[visible,tree].map(x=>x.match(/算术最迟 25:18 · 余量未定|6 秒余量|本次定位|原位置可重查/g)),
         [['算术最迟 25:18 · 余量未定'],['算术最迟 25:18 · 余量未定']]);
     };
     await answer('明确发问才给新题计算值');
     await main.getByText('核对新题的依据',{exact:true}).click();
     await click('原估时 · E06.b');await raw('新题凭据不复活原轨定位');
     await readBack('K02');await answer('返回仍是缺证题');
     await click('撤去新题许可');await checkHere('K02 新题被否决',['当前内容不可用']);
     await readBack('M04',true);await raw('撤许可后历史前进');
     await readBack('K02');await checkHere('K02 后退不能取旧新题',['当前内容不可用']);
     await click('再撤共同前缀');await checkHere('K02 继续撤共同前缀',['时限讲解暂停']);
     await click('原局事件');await checkHere('M04 原估时及计算界均停',['这项记录当前不可用'],/原估时|42 秒|25:12|26:00/);
     await click('报告引文');await checkHere('M06 原估时引用也停',['F411.1','F414.1'],/F404|原估时/);
     await click('原局事件');
   }
   await mark(id,'V01 前·'+kind+'后明确取同题批准，重算再恢复');
   await click(rule?'取得同域规则和新批准':'取得新送达和新批准');
   await checkHere('M04 取得新材料还不能跳回',['仍需核对读权']);
   await click('重算并重开原位置');await check(id,'V01 '+kind+' · 新批准重算后恢复同一成员与镜头',await inspectMember(),pin);
   await check(id,'V01 '+kind+' · 恢复的是计算界而非原件时刻',[await main.locator('#m-title').innerText(),(await body()).includes('恰好压线')],['外路最晚启动',true]);
   await p.goBack();
   await check(id,'V01 '+kind+' · 重算后浏览器不能回旧代',await inspectMember(),pin);
   const tool=()=>act('access').filter({visible:true}).first().click();
   await mark(id,'V01 前·已重算后切人并前后退，再从原身份公开入口重查');
   await tool();await click('切换到访客乙');await at('M01');
   await checkHere('M01 访客无旧题',['本空间暂无资料'],/教甲|FG-01|原估时/);
   await p.goBack();await checkHere('M01 访客后退仍无旧题',['本空间暂无资料'],/教甲|FG-01|原估时/);
   await p.goForward();await checkHere('M01 访客前进不复活原来处',['本空间暂无资料'],/教甲|FG-01|原估时/);
   await tool();await click('切回教甲');await at('M01');
   await check(id,'V01 '+kind+' · 返回教甲须新选，不带原键',[await main.locator('#m-event,#pr-origin').count(),await act('origin').count(),(await body()).includes('FG-01')],[0,0,true]);
   for(const [page,entry,control] of [['W02','查路线','M03'],['W03','查路线','list'],['K02','核对条件','clock'],['B02','试算出发','next']]){
     await mark(id,'V01 前·'+kind+'，自 '+control+' 选择计算界后经 '+page+' 开凭据');
     await fresh(control==='M03'?'M03':'M04');
     if(control==='M03')await click('25:18');
     if(control==='list'){await expand('#m-sequence');await main.locator('#m-sequence [data-id="E06.b"]').click()}
     if(control==='clock'){await expand('#m-time');await p.locator('#m-clock').fill('25:18');await click('查这个时刻')}
     if(control==='next')await click('下一事件');
     await check(id,'V01 '+control+' 选择为实际计算界',[await p.locator('#m-event').inputValue(),await main.locator('#m-title').innerText()],['E06.b','外路最晚启动']);
     await click(entry);if(page==='W03')await click('另试路线条件');
     await at(page);await disableEntry(rule);
     await checkHere(page+' 旧来处不可在原站读出',['返回原定位']);
     await click('原局事件');await raw('从'+page+'主动重查');
     await readBack(page);await checkHere(page+' 退回后仍仅独立查证',['返回原定位']);
     await restoreEntry(rule);await at(page);await act('origin').click();await at('M04');
     await check(id,'V01 '+page+' 重验后才恢复计算界',[await main.locator('.m-score time').innerText(),await p.locator('#m-event').inputValue()],['25:18','E06.b']);
   }
   await mark(id,'V01 前·独立字段来处与原局时间轨分开，'+kind);
   await fresh('M04');await p.locator('#m-event').selectOption('E06.b');
   await click('查原件字段');await disableEntry(rule);await raw('从原字段直接撤，不猜时间轴',false);
   await restoreEntry(rule);
   await check(id,'V01 '+kind+' · 原单补签仍停在独立字段',[await main.locator('#m-event').count(),(await main.locator('#mr-field').innerText()).includes('南外路含启动 42 秒')],[0,true]);
   await fresh('M06');await liveAction('mrChapter','4').click();await liveAction('mrSentence','F404').click();await liveAction('mrClaim','F404.2').click();
   await disableEntry(rule);await checkHere('M06 从独立原估时子句撤',['报告第 4 章 · F404.2','含启动共需 42 秒','这里只查原估时'],/F404\.[34]/);
   await click('原估时 · E06.b');await raw('独立原句返回原单',false);
   if(!rule){
     await click('时限讲解');await click('另提缺证题');await click('模拟送达记录冲突');
     await checkHere('K02 冲突后停止新旧判断',['两种判断都暂停']);
     await click('再撤共同前缀');await checkHere('K02 冲突也能撤去共同前缀',['时限讲解暂停']);
     await click('报告引文');await checkHere('M06 共同前缀撤回后原估时也不可读',['旧引文已停用'],/F404|原估时/);
   }
   for(const [atom,moment] of [['E06.seen','25:10'],['E06.d',rule?'25:12':null],['E07.receipt','25:36'],['E08.start','25:40'],['E06.a:due','26:00'],['E08.arrive','26:22']]){
     await fresh('M04');await p.locator('#m-event').selectOption(atom);
     await mark(id,'V01 前·独立事件 '+atom+'，'+kind);await disableEntry(rule);
     const visible=await body(),tree=await main.ariaSnapshot();
     await check(id,'V01 '+kind+' · '+atom+' 只查独立定位，收报、确认、实启和到齐分离',
       [await main.locator('#pr-origin dd').first().allInnerTexts(),/25:18|1518|6 秒余量/.test(visible+' '+tree),
         atom==='E08.arrive'?visible.match(/22 秒|12 秒/g):[],!moment&&visible.includes('这项记录当前不可用')],
       [moment?[moment+' · '+atom]:[],false,atom==='E08.arrive'?['22 秒','12 秒']:[],!moment]);
   }
 };
 await boundary(false);await boundary(true);
 await reportRecheck('AC045');await jointLesson('AC107');await crossStudy('AC003');await ledger('AC107');
 await oldAuthority(); await joint(); await repairLocation();await branchReturn(); await journey('AC003'); await obsolete('AC044');await focusIssue('AC106');await revoke('AC045','receipt'); await race('AC107');await revoke('AC046','rule');await combined('AC046');
 // 第八版。四骑地点、四时点、两项比较和首报审计按用途独立撤补。
 async function receiptScope(){
   const id='AC045',evidence=main.locator('#pr-evidence');
   const readEvidence=async(label,include,exclude=[])=>{
     const str=await evidence.innerText(),tree=await evidence.ariaSnapshot();
     const sample=x=>[include.filter(t=>x.includes(t)),exclude.filter(t=>x.includes(t))];
     await check(id,'R4 '+label,[sample(str),sample(tree)],[[include,[]],[include,[]]]);
   };
   const both=['26:22','东门内侧 G/inside','晚交接 22 秒','晚破口 12 秒','实隔 42 秒'];
   const hidden=['26:22','1582000','晚交接 22 秒','晚破口 12 秒','实隔 42 秒'];
   await fresh('M04');await mark(id,'R4 前·手选渡口，独查同局同任务东门内侧到齐');
   await p.locator('#m-event').selectOption('E08.arrive');await liveAction('mSpot','F').click();
   await open();await click('查到场与首报');await readEvidence('到齐与手选位置分开',[...both,'C3.arrival','FG-01/A/1','渡口 · 仅为手选场景']);
   await click('仅查四个时点');
   await readEvidence('时点回执不带地点、路段、两差',['E08.order','E08.accept','E08.start','E08.arrive','1540000','1582000'],['东门','南外路','渡口','实隔','未中断','晚破口','晚交接']);
   await click('原局事件');await click('撤到场地点');
   await readEvidence('地点另取，两差独立保留',['未取地点','晚交接 22 秒','晚破口 12 秒'],['G/inside','到齐东门']);
   await click('恢复到场地点');await click('撤交接比较');
   await readEvidence('撤交接比较只留破口差',['26:22','晚破口 12 秒','实隔 42 秒'],['晚交接 22 秒']);
   await click('报告引文');await readEvidence('独立报告引用仍可追破口差',['F411.1','F412.2','12 秒'],['F413.1','22 秒']);
   await click('恢复交接比较');await click('撤破口比较');
   await readEvidence('撤破口比较只留交接差',['F411.1','F413.1','22 秒'],['F412.2','12 秒']);
   await click('时限讲解');await readEvidence('比较撤权不撤时限',['最迟 25:18','余 6 秒'],['25:10','2000 毫秒','敌骑']);
   await click('撤交接计划');await readEvidence('撤原计划同时停时限',['原时限讲解暂停'],['25:18','余 6 秒']);
   await click('恢复交接计划');await click('恢复破口比较');
   await click('查首报时龄');await readEvidence('两轨已授才核时龄',['25:10','25:12','时龄 2000 毫秒']);
   await click('撤原观察');await readEvidence('撤观察后只有首报',['有效首报','25:12','时龄停用'],['25:10','2000 毫秒']);
   await click('时限讲解');await readEvidence('撤观察不影响独立时限',['最迟 25:18','余 6 秒'],['25:10','2000 毫秒','侦察']);
   await click('撤唯一送达');await readEvidence('撤首报后原题停止',['原时限讲解暂停'],['25:18','余 6 秒']);
   await click('恢复原观察');await click('查首报时龄');await readEvidence('单独观察不补送达',['25:10','时龄停用'],['25:12','2000 毫秒']);
   await click('恢复唯一送达');await click('原局事件');await click('撤到场');
   await readEvidence('撤到场只存独立计划与启动',['25:40','26:00'],hidden);
   await click('仅查四个时点');await readEvidence('四时点少一个，整份暂停',['四项登记缺件'],['25:40',...hidden]);
   await click('恢复到场');await click('原局事件');await readEvidence('恢复到场后重查两差',both);
   for(const error of ['原件误标渡口','原件误标门外','原件只写东门','原件换任务','原件少一骑','原件晚一毫秒','原件换席','原件换构建']){
     await mark(id,'R4 前·'+error+'，旧来处及返回不得补回');
     await click(error);await readEvidence(error+' 隔离原件',['25:40','26:00'],hidden);
     await p.goBack();await readEvidence(error+' 后退仍停用',['25:40'],hidden);
     if(error==='原件误标渡口'){
       await click('独查研究记录');await readEvidence('独立核命令根与实启',['命令根 m1','25:40'],hidden);
       await click('报告引文');await readEvidence('隔离到场和依赖引用',['F409.4'],[...hidden,'F411.1','F412.2','F413.1','F414.1']);
       await click('原局事件');await click('撤破口比较');
     }
     await click('送交复核');await check(id,'R4 '+error+' 仅受理',(await body()).includes('S04 · 已受理'),true);
     await click('核准更正');await readEvidence(error+' 核准后仍需重签',['25:40'],hidden);
     await click('重签并重算');
     if(error==='原件误标渡口'){
       await readEvidence('重签不复活已撤破口比较',['晚交接 22 秒','实隔 42 秒'],['晚破口 12 秒']);
       await click('恢复破口比较');
     }
     await readEvidence(error+' 重签后重算',both);
   }
   await mark(id,'R4 前·仅讲解出错，单独核验报告和原证');
   await click('讲解误写渡口');await readEvidence('错误讲解不撤正确原件',both);
   await click('报告引文');await readEvidence('停用错句，独立交接差保留',['旧引文已停用','F413.1'],['F411.1']);
   await click('送交复核');await click('核准更正');await click('重签并重算');
   await readEvidence('重签恢复同一原句',['F411.1','四骑于 26:22 抵达东门内侧。']);
   await click('重验并返回原位置');await at('M04');
   await check(id,'R4 合法重开仍在原实到和手选渡口',[await p.locator('#m-event').inputValue(),await liveAction('mSpot','F').getAttribute('aria-pressed')],['E08.arrive','true']);
   await disableEntry(false);await click('另取研究许可');await at('M07');
   await check(id,'R4 唯一送达撤回后另签换版研究',(await body()).match(/Ferry-1-withdraw|4\/5|3\/4|3\/5|−1\/3/g),['Ferry-1-withdraw','4/5','3/4','3/5','−1/3']);
   await click('时限讲解');await check(id,'R4 研究不能代签时限新问',[(await body()).includes('另提缺证题'),(await body()).includes('25:18')],[true,false]);
 }
 await receiptScope();
};
