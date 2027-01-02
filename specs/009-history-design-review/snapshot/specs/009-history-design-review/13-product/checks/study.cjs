'use strict';
module.exports=async ({p,fresh,check,mark,button,act})=>{
 const click=async caption=>button(caption).click(),route=()=>new URL(p.url()).hash;
 const main=p.locator('main'),body=()=>main.innerText();
 const contains=async(id,label,terms,root=main)=>{
  const txt=await root.innerText();
  await check(id,label,terms.filter(t=>txt.includes(t)),terms);
 };
 const back=async page=>{
  await act('back').click();
  await p.waitForURL(url=>url.hash==='#'+page);
 };
 const active=async()=>p.locator(':focus').innerText();
 const rate=async(id,label,expected)=>check(id,label,await p.locator('.st-rates strong').allInnerTexts(),expected);
 const members=async()=>p.locator('.st-match strong').allInnerTexts().then(a=>a.map(t=>t.split(/\s+/)[0]));
 const windows=async()=>p.locator('.st-records .st-row button').allInnerTexts();
 const names=['FG-01/A','FG-02/A','FG-02/B','FG-03/A','FG-04/A','FG-05/A','FG-06/A'];
 const base=['4/6','3/5','3/6'],omit=['4/5','3/4','2/5'];
 const freeze=async(scope='全选本次结果')=>{
  if(scope)await click(scope);
  await click('预览研究样本');await click('确认冻结并比较');
 };
 const openRange=async()=>p.locator('#m-permission>summary').click();
 const revoke=async()=>{await click('撤去 FG-05 许可');await click('确认撤权');await p.locator('#late').waitFor({state:'visible'});};
 const original=async(id,key,terms)=>{
  await mark(id,'从当前研究行查独立原证 '+key);
  await click(key);await contains(id,'原窗、命令、时差与判断',[key.split(' · ')[0],...terms]);
  await back('M07');await check(id,'逐层退出后保留原行焦点和批次',[route(),await active()],['#M07',key]);
 };
 const rerun=async(id,label,values,terms)=>{
  await rate(id,'研究页 · '+label,values);
  await click('对照知识判断');
  await rate(id,'知识页 · '+label,values);
  if(terms.length)await contains(id,'知识页的该批证据及差值',terms,p.locator('.st-knowledge'));
  await back('M07');await rate(id,'退回研究 · '+label,values);
 };
 // P01 · 比赛库只查原件，批内的路径或耗时试算和知识另例分开核对。
 {
  const tabs=async(...steps)=>{for(const name of steps)await click(name)};
  const nav=async name=>p.locator('.m-nav').getByRole('button',{name,exact:true}).click();
  const library=async i=>p.locator('.st-match').filter({hasText:'FG-0'+i}).getByRole('button',{name:'核对原窗',exact:true}).click();
  const raw='独立查阅 · 比赛库原始记录',trial='本批核对',example='独立教学示例 · 原始记录';
  const evidence={
   '01/A':['a','命令根 m1','1540000 毫秒 · 外路','1582000 毫秒','+22000 毫秒','否','否'],
   '02/A':['b','命令根 m2','1513000 毫秒 · 外路','1555000 毫秒','−5000 毫秒','是','是'],
   '02/B':['c','命令根 m3','1758000 毫秒 · 外路','1803000 毫秒','+3000 毫秒','是','否'],
   '03/A':['d','命令根 m4','1518000 毫秒 · 外路','1560000 毫秒','0 毫秒','是','是'],
   '04/A':['e','命令根 m5','1510000 毫秒 · 外路','待补','缺到齐反馈','是','未知'],
   '05/A':['f','命令根 m6','1540000 毫秒 · 近路','1558000 毫秒','−2000 毫秒','否','是'],
   '06/A':['g','命令待补','待补 · 路线未知','1561000 毫秒','+1000 毫秒','未知','否']
  };
  const read=async(label,key,source=raw,alter='')=>{
   const title='FG-'+key+' · 交接原窗';
   await p.getByRole('heading',{name:title,exact:true}).waitFor();
   const [sign,root,start,end,delta,adopt,due]=evidence[key];
   const row='FG-'+key.slice(0,2)+' / U / 1 / '+sign+' / '+(key.endsWith('/B')?'2':'1');
   const short=alter==='03 改近路',lost=alter==='03 路径未知',gap=alter==='05 缺外路耗时';
   const data=await p.locator('.m-data dd').allInnerTexts();
   const stamp=await p.locator('.m-heading .eyebrow').innerText(),txt=await body();
   await check('AC049','P01 '+label+' · '+source+' '+key,
    [route(),stamp.includes(source),txt.includes(root),txt.includes(row),data[3],
     data[5].split(' · ').slice(-2).join(' · '),data[7].split(' · ').at(-1),data[8],data[10],data[11],
     await p.locator('.st-rates').count(),source===raw&&/03 改近路|03 路径未知|05 缺外路耗时|本批核对|所选 FG/.test(txt)],
    ['#M04',true,true,true,gap?'缺耗时 · 资格待核':'42000 毫秒',
     short?'1518000 毫秒 · 近路':lost?'1518000 毫秒 · 路线未知':start,
     end,delta,short?'否':lost?'未知':gap?'不计':adopt,due,0,false]);
  };
  const readDraft=async label=>{
   await button('确认冻结并比较').waitFor();
   const text=await body();
   await check('AC048','P01 '+label+' · 预览只列 03，未显示统计',
    [route(),text.includes('FG-03'),/FG-0[12456]/.test(text),await p.locator('.st-rates,.st-records').count()],['#M07',true,false,0]);
  };
  const readStudy=async(label,mode)=>{
   const near=mode==='03 改近路',lost=mode==='03 路径未知';
   await p.locator('.st-records').waitFor();
   await check('AC050','P01 '+label+' · 仍按本批单选 03 核对',
    [await windows(),await p.locator('.st-research [aria-pressed=true]').allInnerTexts().then(a=>a.sort()),
     await p.locator('.st-rates strong').allInnerTexts(),(await body()).includes('所选 FG-03 · '+mode)],
    [['FG-03/A'],['按局',mode,...(near?['只看反例']:[])].sort(),[lost?'不可算':near?'0/1':'1/1',lost?'不可算':near?'0/1':'1/1','1/1'],true]);
  };
  const draft03=async()=>{await fresh('M01');await tabs('勾选 FG-03','预览研究样本')};
  await fresh('M01');await mark('AC017','P01 未选样单独查 02 两窗，主动查研究才给整批');
  await library(2);await read('冷开','02/B');await click('另查 FG-02/A');await read('冷开切首窗','02/A');
  await click('对照获准研究');await rate('AC048','P01 冷开明确另查才给获准整批',base);
  for(const mode of ['预览','原始记录','03 改近路','03 路径未知']){
   const draft=mode==='预览',verify=label=>draft?readDraft(label):readStudy(label,mode);
   await draft03();await mark('AC049','P01 '+mode+' · 先单选 03，页内比赛库另查批外与批内局');
   if(!draft){
    await tabs('确认冻结并比较','按局',mode);
    if(mode==='03 改近路')await click('只看反例');
   }
   await verify(mode+' 起点');await nav('比赛库');await click('勾选 FG-01');
   await library(2);await read(mode+' 批外第二窗','02/B');
   await click('另查 FG-02/A');await read(mode+' 同局首窗','02/A');
   await p.goBack();await read(mode+' 后退只查 m3','02/B');
   await p.goForward();await read(mode+' 前进只查 m2','02/A');
   const backLabel=draft?'回到研究预览':'打开同批研究';
   await click(backLabel);await verify(mode+' 从首窗回原批');
   await back('M04');await read(mode+' 研究退回原件','02/A');await p.goBack();await read(mode+' 退回第二窗','02/B');
   await back('M01');
   await check('AC017','P01 '+mode+' · 保留列表新勾选，焦点归列表原按钮',
    [await active(),await button('勾选 FG-01').getAttribute('aria-pressed')],['核对原窗','true']);
   await library(3);await read(mode+' 研究中的 03 不覆盖比赛库','03/A');
   await p.goBack();await p.waitForURL('**#M01');await p.goForward();await read(mode+' 历史重验实际路线','03/A');
   await back('M01');await library(4);await read(mode+' 批外缺到齐','04/A');
   await back('M01');await click('下一页');await library(6);await read(mode+' 末页缺实启','06/A');
   await back('M01');await library(5);await read(mode+' 第二页 05 仍早两秒','05/A');
   await back('M01');await contains('AC017','P01 '+mode+' · 第二页回位，新勾选不跨页',['第 2 / 3 页','已选 0 局']);
   await p.locator('input[name=q]').fill('FG-05');await click('查询');
   await library(5);await read(mode+' 另筛单局仍是实际时点','05/A');
   await nav('时刻工作台');await click('核对条件');
   if(draft){
    await check('AC048','P01 从批外原件经实启核判断，待确认时不给三率',
     [await button('回到研究预览').count(),await p.locator('.st-rates').count()],[1,0]);
    await click('看反例 FG-02/B');await click('看反例片段');await read('未确认仍可查独立图谱示例','02/B',example);
    await click('回到研究预览');
   }else await click('展开跨局研究');
   await verify(mode+' 从原件跨页主动回程');
   if(!draft){
    await click('FG-03/A');await read(mode+' 批内仍按研究条件求值','03/A',trial,mode);
    await click('另查比赛库原件');await read(mode+' 同一时间重查原始记录','03/A');
    await click('打开同批研究');await verify(mode+' 从同窗原件回批');
    await check('AC049','P01 '+mode+' · 回到可见的研究行',await active(),'FG-03/A');
   }
  }
  await draft03();await tabs('确认冻结并比较','按局','03 改近路','只看反例');await nav('比赛库');
  await p.locator('input[name=q]').fill('FG-05');await tabs('查询','全选本次结果','预览研究样本');
  await check('AC017','P01 新筛选 05 另起预览，不能读取上一批三率',
   [(await body()).includes('FG-05'),(await body()).includes('FG-03'),await p.locator('.st-rates').count()],[true,false,0]);
  await back('M01');await click('取消选择');await library(5);await read('取消另批预览不修改 f','05/A');
  await click('打开同批研究');await readStudy('取消 05 预览回到原确认批','03 改近路');
  await fresh('M07');await mark('AC051','P01 缺耗时只改变研究分支，撤权限停原件');
  await click('FG-01/A');await read('原局研究','01/A',trial);await click('另查比赛库原件');await read('原局原始记录','01/A');
  await tabs('回查原局实启','核对条件','展开跨局研究','05 缺外路耗时');
  await click('05/A · 独立原证');await read('缺耗时仍可查近路','05/A',trial,'05 缺外路耗时');
  await click('另查比赛库原件');await read('比赛库有独立 42 秒','05/A');
  await click('打开同批研究');await rate('AC051','P01 查原始 05 不给研究自动补耗时',omit);
  await check('AC051','P01 研究仍按缺耗时定位独立原证',await active(),'05/A · 独立原证');
  await tabs('对照知识判断','FG-05/A · 仅查原证');await read('判断页亦按研究分支','05/A',trial,'05 缺外路耗时');
  await nav('比赛库');await click('下一页');await library(5);await read('同一操作再查列表','05/A');
  await tabs('资料范围与设置','缩小比赛范围 · 撤一局并重查');
  await p.locator('#match-list').waitFor();
  for(const side of ['后退','前进']){
   if(side==='后退')await p.goBack();else await p.goForward();
   await p.waitForURL('**#M01');
   await check('AC051','P01 真撤权后，'+side+'均不能重见旧原证',
    [route(),/FG-05|m6|1558000 毫秒/.test(await body()),await p.locator('.st-rates').count()],['#M01',false,0]);
  }
  await click('下一页');await check('AC051','P01 当前列表不能取 05',await members(),['FG-06','FG-07','FG-08','FG-09']);
  await library(6);await read('同页仍独立可读 06','06/A');
 }
 // J01 · 同题暂离、明确另开和未确认样本分查。只比可见标题、成员、按钮和分母。
 {
  const readRates=()=>p.locator('.st-rates strong').allInnerTexts();
  const taps=async(...items)=>{for(const item of items)await click(item)};
  const viaRule=()=>taps('对照知识判断','比较两版规则','查看构建差异');
  const viaG1=()=>taps('查 G1 路线','另试路线条件','核时限与反例');
  const wSet=(key,val)=>p.locator('#w-'+key).selectOption(val);
  const values=(ids,path,rates,unit='按局',counter=true,shown=[])=>({
   header:'所选 '+ids.map(n=>'FG-0'+n).join('、')+' · '+path,
   rates,toggles:[path,unit,...(counter?['只看反例']:[])].sort(),shown
  });
  const expectBatch=async(label,b)=>{
   await p.locator('.st-records').waitFor();
   const toggles=await p.locator('.st-research button[aria-pressed=true]').allInnerTexts();
   await check('AC050','J01 '+label+' · 研究的成员、路径、选项、可见原窗和三率',
    [route(),(await body()).includes(b.header),toggles.sort(),await windows(),await readRates()],
    ['#M07',true,b.toggles,b.shown,b.rates]);
  };
  const expectK=async(label,b)=>{
   await p.locator('.st-knowledge').waitFor();
   await check('AC048','J01 '+label+' · 判断页核对原批及三率',
    [route(),await p.locator('.st-knowledge h3').innerText(),await readRates()],
    ['#K02','跨局对照 · '+b.header,b.rates]);
  };
  const backToStudy=async(label,b)=>{
   await expectK(label,b);await click('展开跨局研究');await expectBatch(label,b);
  };
  const hidden=async label=>{
   await check('AC048','J01 '+label+' · 旁题无研究成员或分母',
    [await readRates(),/所选 FG|03 改近路|03 路径未知|FG-03\/A|跨局对照/.test(await body())],[[],false]);
  };
  const start=async ids=>{
   await fresh('M01');for(const i of ids)await click('勾选 FG-0'+i);
   await freeze(null);
  };
  const pressed=async(text)=>button(text).getAttribute('aria-pressed');
  const closeStudy=async action=>taps('资料范围与设置',action);
  const cut=values([3],'03 改近路',['0/1','0/1','1/1'],'按局',true,['FG-03/A']);
  const lost=values([3],'03 路径未知',['不可算','不可算','1/1']);
  for(const [path,b] of [['03 改近路',cut],['03 路径未知',lost]]){
   await start([3]);await taps(path,'按局','只看反例');await expectBatch('单选 03，'+path,b);
   for(const tab of ['更名与增删','单位谱系','补丁生效范围']){
    const label=path+' · '+tab;
    await mark('AC050','J01 '+label+' 主动切回，不依赖浏览器后退');
    await viaRule();await click(tab);await hidden(label);
    await check('AC050','J01 '+label+' · 确实切到旁题',[route(),await pressed(tab)],['#W04','true']);
    await click('外路条件');await viaG1();await backToStudy(label,b);
    if(b===lost)await contains('AC050','J01 '+label+' · 缺路线不可当反例',['只展开 0 / 1 窗','缺实启路线','这批没有这两类反例']);
   }
  }
  await start([1,3,4]);await mark('AC050','J01 同时核对照条件、谱系和构建变化，前进后退分别用各自的批');
  const mixed=values([1,3,4],'03 改近路',['1/3','1/3','1/2'],'按局',true,['FG-03/A']);
  const edited=values([1,3,4],'03 路径未知',['1/2','1/2','1/2'],'按窗',false,['FG-01/A','FG-03/A','FG-04/A']);
  await taps('03 改近路','按局','只看反例');await viaRule();
  await click('更名与增删');await p.locator('#w-noRename').check();
  await click('补丁生效范围');await p.locator('#w-omitPatch').check();
  await taps('单位谱系','查 a · 40 hp','构建变化','单位谱系');await wSet('line','deny');
  await contains('AC048','J01 独立谱系撤证只给无权页',['当前内容不可用']);await hidden('谱系无权');
  await back('W02');await hidden('上一步回到无权的旧成员');
  await p.goForward();await p.waitForURL('**#W04');await hidden('前进也不恢复旧册');
  await taps('返回资料索引','斥候 · G2','规则比较','文明与科技');
  await wSet('slot','1');await taps('应用条件','单位与建筑','应用攻击','重置为左列','路线与交接');
  await wSet('routebuild','G2');await p.locator('#w-borrow').check();await taps('应用路线','查 G2 时限条件');
  await hidden('G2 独立时限');await click('查原局时限');await backToStudy('更名和补丁撤证、独立目录失权后主动经 G2 回原批',mixed);
  await taps('清空筛选','按窗','03 路径未知');await expectBatch('新查三局，改按窗不折叠',edited);
  await p.goBack();await expectK('浏览器退回旧判断仍为近路',mixed);
  await p.goForward();await expectBatch('前进复原较新路径和展开范围',edited);
  await viaRule();await taps('核 G1 单弹旧显示','路线与交接','带此假设去推演','多线预算','渡口推演','查时限判断');
  await backToStudy('单弹旧显示暂离，换预算后再查渡口',edited);
  await taps('比赛库','勾选 FG-02','跨局研究');await expectBatch('只点列表勾选不替换已确认的三局',edited);
  await taps('对照知识判断','开局与付款','判断与案例');
  await check('AC048','J01 另开付款题再查渡口，明确为独立全批',
   [await readRates(),(await body()).includes('独立查阅，按当前获准的全部样本统计。'),(await body()).includes(edited.header)],[base,true,false]);
  await fresh('M01');await mark('AC048','J01 预览和已确认的研究不能互用');
  await taps('勾选 FG-03','预览研究样本','时刻工作台','核对条件');
  await check('AC048','J01 暂离预览不借用整批或偷读单选结果',
   [await readRates(),await button('回到研究预览').count(),(await body()).includes('研究样本待确认')],[[],1,true]);
  await click('回到研究预览');await contains('AC048','J01 主动返回仍须确认同一局',['FG-03','1 局 1 个合格窗','确认冻结并比较']);
  await taps('确认冻结并比较','03 改近路','按局','只看反例');await expectBatch('确认后才读 03 一局',cut);
  await viaRule();await click('单位谱系');await closeStudy('缩小比赛范围 · 撤一局并重查');
  await check('AC018','J01 研究域缩小后重选，上一批不准返回',[route(),await act('back').count(),await readRates()],['#M01',0,[]]);
  await p.goBack();await contains('AC018','J01 失效页后退只留获准新首页',['重查批 B','已选 0 局','8 局 · 9 份素材']);
  await click('跨局研究');
  await check('AC051','J01 明确另开获准整批，只核尚可见六窗',[await windows(),await readRates(),(await body()).includes('独立查阅 · 全部获准')],[names.filter(x=>x!=='FG-05/A'),omit,true]);
  await start([3]);await mark('AC050','J01 独立题与当前查阅分开，浏览器历史只核原来那次判断');
  await taps('03 改近路','按局','只看反例','对照知识判断','应对是否错过');
  await hidden('独立应对题');await click('查看渡口时限');
  await check('AC048','J01 独立题另查时限明确新开',[await readRates(),(await body()).includes('独立查阅，按当前获准的全部样本统计。')],[base,true]);
  await p.goBack();await button('查看渡口时限').waitFor();await hidden('退回独立题');
  await p.goBack();await backToStudy('再退回去读取原研究的判断',cut);
  await click('时刻工作台');await p.locator('#m-pov').selectOption('u');await click('核对条件');
  await hidden('本人视角不读赛后研究');await act('observe').click();await p.locator('#m-pov').selectOption('post');
  await click('跨局研究');
  await check('AC050','J01 主动切回赛后另开新任务',[await windows(),await readRates(),(await body()).includes('独立查阅 · 全部获准')],[names,base,true]);
  await start([3]);await taps('03 改近路','按局','只看反例');await viaRule();await click('更名与增删');
  await closeStudy('模拟撤销访问');await hidden('全窗撤权清退');await p.goBack();
  await check('AC018','J01 撤权后历史只给中性拒绝和独立入口',
   [(await body()).trim().split(/\s+/),await readRates()],[['帝国学院','合成演示','当前内容不可用','重新进入公开示例'],[]]);
  await taps('重新进入公开示例','跨局研究');
  await check('AC018','J01 访客获准公开材料，不带旧身份选择',
   [await windows(),await readRates(),(await body()).includes('独立查阅 · 全部获准 · 公开教学')],[names,base,true]);
  await closeStudy('切回教甲');await click('跨局研究');
  await check('AC018','J01 重新核权仍不恢复旧批',[await windows(),await readRates(),await pressed('原始记录')],[names,base,'true']);
  await fresh('W04');await taps('更名与增删','外路条件');await viaG1();
  await check('AC048','J01 冷开资料无研究来处，首次主动查获准全批',
   [await readRates(),(await body()).includes('独立查阅，按当前获准的全部样本统计。')],[base,true]);
  await click('展开跨局研究');
  await check('AC050','J01 冷开研究为七窗基线',[await windows(),await pressed('按窗'),await pressed('原始记录')],[names,'true','true']);
 }
 await fresh('M01');
 await mark('AC017','冷开天梯材料，按原局去重');
 await check('AC017','十份对应九局',await p.locator('#match-list').innerText(),'9 局 · 10 份素材');
 await p.locator('select[name=build]').selectOption('G2');await click('查询');
 await check('AC017','G2 仅一局',await members(),['FG-07']);
 await p.locator('input[name=q]').fill('FG-01');await click('查询');
 await check('AC017','G2 叠加局号，无旧页或旧统计',[await members(),await p.locator('#match-list').innerText(),await button('全选本次结果').count()],[[],'0 局 · 0 份素材',0]);
 await click('去掉构建条件');
 await check('AC017','仅清一个条件，保留局号和两个视角',[await members(),await p.locator('#match-list').innerText()],[['FG-01'],'1 局 · 2 份素材']);
 await click('清空');
 let pg=[await members()];for(let i=0;i<2;i++){await click('下一页');pg.push(await members())}
 await check('AC017','稳定游标读取四、四、一，不重复',pg,[['FG-01','FG-02','FG-03','FG-04'],['FG-05','FG-06','FG-07','FG-08'],['FG-09']]);
 await click('入组依据');
 await contains('AC017','末局按剩余时长排除',['FG-09','V09','余 38 秒，需 42 秒','排除'],p.locator('dialog[open]'));
 await p.keyboard.press('Escape');
 await mark('AC048','只取最后一页，空分母');
 await freeze('勾选本页');await rate('AC048','无合格机会不发比例',['不可算','不可算','不可算']);
 await contains('AC048','只看第九局本页',['本页勾选','没有合格机会','余 38 秒，需 42 秒']);
 await back('M07');await button('确认冻结并比较').waitFor();
 await back('M01');await freeze();
 await contains('AC017','末页起点全选并确认仍得六局七窗',['10 份素材','9 局','6 局 7 个合格窗']);
 await check('AC017','七个机会逐一可查',await windows(),names);
 await fresh('M01');await mark('AC018','第三页已开，无权旧游标、旧全选与迟回');
 await click('下一页');await click('下一页');await click('全选本次结果');
 await contains('AC018','旧批为九局，位于末页',['第 3 / 3 页','已选 9 局']);
 await openRange();await revoke();
 await contains('AC018','许可变化新键返回首页，旧全选已清',['重查批 B','已选 0 局','第 1 / 2 页']);
 await check('AC018','观察迟回已被拒绝',await p.locator('#late').innerText(),'旧游标和全选已失效，迟到结果已丢弃。');
 await p.goBack();
 await contains('AC018','退回第三页的旧游标被拒，仍在新首页',['第 1 / 2 页','重查批 B','已选 0 局']);
 await check('AC018','首页四局',await members(),['FG-01','FG-02','FG-03','FG-04']);
 await click('下一页');await check('AC018','末页四局，无旧游标或撤权项',[await members(),await button('下一页').count(),(await body()).includes('FG-05')],[['FG-06','FG-07','FG-08','FG-09'],0,false]);
 await click('勾选本页');await contains('AC018','选本页只有四局',['仅本页 · 已选 4 局']);
 await click('全选本次结果');await contains('AC018','改全选得到八局',['全部结果 · 已选 8 局']);
 await click('勾选 FG-08');await click('上一页');
 await contains('AC018','跨页排除一局，其余全选保持',['跨页选择 · 已选 7 局']);
 await click('预览研究样本');await contains('AC018','排除项与当前可见域一起预览',['跨页选择','手动移出 FG-08','7 局']);
 await back('M01');await click('下一页');await click('勾选 FG-08');
 await contains('AC018','明确补回后恢复八局',['全部结果 · 已选 8 局']);
 await freeze(null);
 await check('AC018','只按剩余成员重算',await windows(),names.filter(t=>t!=='FG-05/A'));
 await rate('AC018','撤样后的三项',omit);
 await fresh('M07');
 await mark('AC048','从基线逐项看统计成员，切局与窗');
 await rate('AC048','合格窗采用、按局出现、按期到达',base);
 await contains('AC048','分母缺口各有证据，差值与范围可见',['FG-04/A 缺到齐反馈','FG-06/A 缺选择','+1/6','−1/10','+5/12']);
 for(const [kind,pos,known,unknown] of [
  ['use','FG-02/A、FG-02/B、FG-03/A、FG-04/A','FG-01/A、FG-02/A、FG-02/B、FG-03/A、FG-04/A、FG-05/A','FG-06/A'],
  ['game','FG-02、FG-03、FG-04','FG-01、FG-02、FG-03、FG-04、FG-05','FG-06'],
  ['due','FG-02/A、FG-03/A、FG-05/A','FG-01/A、FG-02/A、FG-02/B、FG-03/A、FG-05/A、FG-06/A','FG-04/A']]){
  await act('mMembers').filter({has:p.locator('strong')}).and(p.locator('[data-id="'+kind+'"]')).click();
  const cells=await p.locator('dialog[open] dd').allInnerTexts();
  await check('AC048',kind+' 分子、分母、未知与排除逐项', [cells[0],cells[1],cells[3],cells[4]],[pos,known,unknown,'FG-07、FG-08、FG-09']);
  await p.keyboard.press('Escape');
 }
 await click('按局');
 await check('AC048','六个独立原局，02 保留两窗',[await p.locator('.st-by-game').count(),await p.locator('.st-by-game').nth(1).locator('.st-row').count()],[6,2]);
 await rerun('AC048','按局保留三率',base,['+1/6']);
 await click('去图谱查分母');await click('核对分母');
 await contains('AC048','图谱核实际三率',base,p.locator('dialog[open]'));
 await p.keyboard.press('Escape');await back('M07');
 await click('只看反例');await check('AC048','折叠不改分母',await windows(),['FG-02/B','FG-05/A']);
 await rate('AC048','折叠后仍用七窗基线',base);
 const c=['FG-02 / U / 1 / c / 2','V02-c','命令根 m3','1758000 毫秒','1803000 毫秒','+3000 毫秒','仍晚到 3 秒'];
 const f=['FG-05 / U / 1 / f / 1','命令根 m6','1540000 毫秒','1558000 毫秒','−2000 毫秒','走近路仍早到 2 秒'];
 for(const unit of ['按局','按窗']){
  await click(unit);
  await original('AC049','FG-02/B',c);
  await original('AC049','FG-05/A',f);
  await check('AC049',unit+' 复位后仍为原视图',[await button(unit).getAttribute('aria-pressed'),await windows()],['true',['FG-02/B','FG-05/A']]);
 }
 await click('清空筛选');await check('AC048','清空筛选回原成员',await windows(),names);
 await rate('AC048','恢复原分母',base);
 await mark('AC049','知识判断逐一取两个不同窗口');
 await click('对照知识判断');
 for(const [k,expect] of [['FG-02/B',c],['FG-05/A',f]]){
  await click(k+' · 异局反例');await contains('AC049','知识页查原件 '+k,expect);
  await back('K02');await check('AC049','知识页退还同一行焦点',await active(),k+' · 异局反例');
 }
 await click('展开跨局研究');await rate('AC049','从知识页回本批研究',base);
 for(const [choice,rates,src] of [
  ['03 路径未知',['3/5','2/4','3/6'],'路线未知'],
  ['03 改近路',['3/6','2/5','3/6'],'近路']]){
  await fresh('M07');await mark('AC050','单独更改 '+choice);await rate('AC050','新开七窗',base);
  await click(choice);await rerun('AC050',choice,rates,[choice]);
  await original('AC050','FG-03/A',[src,'1518000 毫秒','1560000 毫秒','完整']);
  await click('恢复原版');await rerun('AC050','取回完整原路径',base,['原始记录']);
  await check('AC050','原局成员逐项还原',await windows(),names);
 }
 await fresh('M07');await mark('AC051','只缺外路耗时，另查近路，不算合格反例');
 await click('05 缺外路耗时');await rerun('AC051','缺耗时，原实绩可查',omit,['独立近路仍可核','+2/3']);
 await original('AC051','05/A · 独立原证',['FG-05/A','近路','早到 2 秒','资格待核']);
 await click('恢复原版');await rerun('AC051','补回外路耗时',base,[]);
 await fresh('M01');await mark('AC051','重新取同一原始批，先读原窗再撤整局');
 await freeze();await rate('AC051','原题三率',base);
 await click('对照知识判断');await click('FG-05/A · 异局反例');
 await back('K02');await back('M07');await revoke();
 await p.goBack();await p.locator('#match-list').waitFor();
 await check('AC051','尝试撤权前的后退帧，旧行和原证不再出现',[route(),(await body()).includes('FG-05'),await p.getByRole('button',{name:/FG-05/}).count()],['#M01',false,0]);
 await freeze();await rerun('AC051','新授权子集重查，三项同缺耗时，不能复用原证',omit,['+2/3']);
 await check('AC051','研究与知识均无旧标识',(await body()).includes('FG-05'),false);
 await click('对照知识判断');await check('AC051','知识页无旧原证', (await body()).includes('FG-05'),false);
 await back('M07');await click('重新授权并查库');await freeze();
 await contains('AC051','恢复用新键',['Ferry-1-recover']);await rerun('AC051','重新取整批',base,['Ferry-1-recover']);
 await original('AC051','FG-05/A',f);
 await fresh('M02');await mark('AC020','核对原赛务和同席可比范围，另取资格赛判断强制与主动');
 await contains('AC020','来访队、原席与有效池',['甲乙丙 对 来访队','SET@1','队长乙','0 比 1','6 个未消耗','竞技场 · 下一局']);
 await p.locator('#m-ban>summary').click();await contains('AC020','预排与禁选分开',['禁海岛','不列颠、法兰克、玛雅','预案不计实际出场']);
 await p.locator('#m-draft>summary').click();
 await contains('AC020','uR 换文明被迫，木支出仍有替代',['只剩开阔','只能用 B','60 → 140 木','不与 Q 组同名 U 合并']);
 await click('换人 · vR');await contains('AC020','vR 不能借原席池',['只有 A 可选','沿用 B 冲突']);
 await click('允许重复 · R 与 Q');await contains('AC020','换赛制和对阵后查反向对照',['允许重复','140 → 100 木','Q1 未转慢','减 40 木且首付晚 20000 毫秒']);
 await click('撤去 R2');await contains('AC020','缺中局不跨接',['不能跨过缺局比较','独立保留减 40 木']);
 await click('允许重复 · R 与 Q');await click('第 2 局');await click('按对阵查比赛库');
 await contains('AC020','带赛制与局位到赛事材料',['SER-3@1','SET@1','第 2 局 · 队长乙','阵容不同','位置不可比','首次接触画面缺失']);
 await click('按本次对阵研究');await click('确认本批样本');
 await contains('AC020','先核同域可比，再读结果',['第 2 局 · 队长乙','同侧合流 3/4','转向另一侧已有目标']);
 await click('带回赛前预案');await contains('AC020','备战只引确认批',['局位 2 进入','3/4 次同侧合流','样本版 1']);
 await click('逐项核样本');await click('撤去首局样本');await click('确认撤样');
 await check('AC020','撤样本先停原批，再核其余局',[(await body()).includes('3/4'),(await body()).includes('v1'),(await body()).includes('待确认 · 第 2 批')],[false,false,true]);
 await back('B01');await contains('AC020','返回旧计划先清旧引用',['只用己方条件案']);
 await check('AC020','旧计划无过期提示', (await body()).includes('3/4 次同侧合流'),false);
 await click('逐项核样本');await click('确认本批样本');await click('带回赛前预案');
 await contains('AC020','重核剩余集合交新版',['2/3 次同侧合流','样本版 2','局位 2 进入']);
 await click('回查比分和禁选');
 await contains('AC020','回原对阵、局位、池',['第 2 局 · 竞技场 · 队长乙','0 比 1','6 个未消耗','已确认第 2 批','同侧合流 2/3']);
 // C04 · 同一批 03 只查另局，不把另一局加回样本。
 const confirmSubset=async(label,values,selection,shown)=>{
  await rate('AC050',label+' · 按窗、按局及按期',values);
  await check('AC050',label+' · 单位、选择条件和显示行',
    [await button('按局').getAttribute('aria-pressed'),await button('只看反例').getAttribute('aria-pressed'),await windows()],
    ['true','true',shown]);
  await contains('AC050',label+' · 原批的路径、局号和筛选',selection);
 };
 const historyStep=async(page,direction='back')=>{
  if(direction==='back')await p.goBack();else await p.goForward();
  await p.waitForURL(url=>url.hash==='#'+page);await main.waitFor();
 };
 const singleRates=['0/1','0/1','1/1'];
 const only03=label=>confirmSubset(label,singleRates,['所选 FG-03','03 改近路','只展开 1 / 1 窗'],['FG-03/A']);
 await fresh('M01');await mark('AC050','单选 03 路线改近路，只显示按局反例。经图谱、另查两窗及判断页回原批');
 await click('勾选 FG-03');await freeze(null);
 await rate('AC050','只选 03 的原路径',['1/1','1/1','1/1']);
 await click('03 改近路');await click('按局');await click('只看反例');
 await only03('进入图谱前');
 await click('去图谱查分母');await click('看反例 · 压线出发却晚到');
 await contains('AC048','样本外的 02 标明单独查证',['FG-02 为独立教学示例','不计入本批分母']);
 await p.locator('#k-node-0').click();await click('核对分母');
 await check('AC048','图谱核分母保留两个零分子和唯一准时终点',
   (await p.locator('dialog[open]').innerText()).match(/\d+\/\d+/g),singleRates);
 await p.keyboard.press('Escape');
 await click('查看跨局研究');await only03('图谱同卡主动打开研究');
 await historyStep('K01');await check('AC048','历史退回原核对卡焦点',await active(),'查看跨局研究');
 await historyStep('M07','forward');await only03('前进仍得原批');
 await back('K01');
 for(const [node,entry,detail] of [[1,'看正例片段',['命令根 m2','FG-02 / U / 1 / b / 1','1555000 毫秒']],[2,'看反例片段',['命令根 m3','FG-02 / U / 1 / c / 2','1803000 毫秒']]]){
  await p.locator('#k-node-'+node).click();await click(entry);
  await contains('AC049',entry+' · 另查 02 两窗，保留 03 批次，不另计入分母',['独立教学示例','另查 FG-02','所选 FG-03','03 改近路',...detail]);
  await click('打开同批研究');await only03('从独立片段主动返回');
  await check('AC049','原批没有此示例行，落回样本标题',await p.locator(':focus').getAttribute('id'),'study-count');
  await back('M04');await contains('AC049','后退到该独立原窗',detail);
  await back('K01');await check('AC049','图谱恢复同一节点动作',await active(),entry);
 }
 await p.locator('#k-node-4').click();await click('试算补侦');
 await rate('AC048','图谱到判断同批三率',singleRates);
 await check('AC048','判断页不把另查示例作为本批反例',await p.locator('.st-knowledge').getByRole('button',{name:/FG-02/}).count(),0);
 await click('查看跨局研究');await only03('判断页主动打开原批');
 await back('K02');await click('展开跨局研究');await only03('判断页对照区返回原批');
 await click('FG-03/A');await contains('AC049','原批 03 此时仍为近路',['FG-03 / U / 1 / d / 1','1518000 毫秒 · 近路','1560000 毫秒']);
 await click('打开同批研究');await only03('本批 03 原件主动回查');
 await check('AC049','本批原件主动回到可见原行焦点',await active(),'FG-03/A');
 await click('恢复原版');await rate('AC050','恢复原路径仍只取单局',['1/1','1/1','1/1']);
 await check('AC050','原批恢复时不把示例并入',await windows(),['FG-03/A']);
 await fresh('M01');await mark('AC048','反向复验，单选 06 无选择凭据，另查正反例不能补入选择');
 await click('下一页');await click('勾选 FG-06');await freeze(null);
 await click('对照知识判断');await click('看反例 FG-02/B');await click('查看跨局研究');
 await rate('AC048','06 一局按窗与出现均不可算，独立实绩仍可读',['不可算','不可算','0/1']);
 await check('AC048','反例与选择未清的目标局不混组',await windows(),['FG-06/A']);
 // C03 · 保留来访样本撤回，切域需重核，恢复 FG-05 不作用于另一个题。
 const listNoV1=async label=>{
  const t=await body();
  await check('AC020',label+' · 活动样本与许可均未复生',
    [t.includes('v1 · 系列'),t.includes('3/4'),await button('撤去首局样本').count(),await button('确认本批样本').count()],
    [false,false,0,1]);
  await contains('AC020',label+' · 保留第二局乙席与撤样后的候选集',
    ['第 2 局 · 队长乙','候选 6 局','两系列 3 次机会','v2 · 系列 X','v3 · 系列 Y','v4 · 系列 Y','待确认 · 第 2 批']);
 };
 const visitSecond=async()=>{
  await click('查看系列赛');await click('第 2 局');await click('查看来访队样本');
 };
 const refreeze=async label=>{
  await listNoV1(label);await click('确认本批样本');
  await contains('AC020',label+' · 只核可比三次',['确认批 2 · 同侧合流 2/3','转向另一侧已有目标']);
  await click('带回赛前预案');
  await contains('AC020',label+' · 只带第二版进入备战',['局位 2 进入','2/3 次同侧合流','样本版 2']);
  await check('AC020',label+' · 无旧计划引用',(await body()).includes('3/4 次同侧合流'),false);
 };
 const changeSpace=async name=>{await click('资料范围与设置');await click(name)};
 await fresh('M01');await mark('AC020','第二局确认后撤来访样本，再仅撤比赛库中的 05，回原对阵');
 await visitSecond();await click('确认本批样本');
 await contains('AC020','原批有首局与三次同侧合流',['v1 · 系列 X','同侧合流 3/4']);
 await click('撤去首局样本');await click('确认撤样');await listNoV1('首次撤样');
 await click('确认本批样本');
 await contains('AC020','重查只剩两次同侧合流',['确认批 2 · 同侧合流 2/3']);
 await back('M02');await back('M01');await openRange();await revoke();
 await contains('AC018','缩域重查两页',['第 1 / 2 页','重查批 B']);
 await visitSecond();await refreeze('仅撤 FG-05 后');
 await historyStep('M07');await historyStep('M02');await historyStep('M01');
 await historyStep('M02','forward');await historyStep('M07','forward');
 await contains('AC020','前进重绘也没有首局',['确认批 2 · 同侧合流 2/3']);
 await check('AC020','旧帧不重新加入第一局',(await body()).includes('v1 · 系列 X'),false);
 await changeSpace('切换到访客乙');await click('打开比赛中心合成示例');
 await check('AC018','访客不能恢复或撤去教学域材料',
  [await act('reopenList').count(),await act('mAskRevoke').count(),await act('mVisitAsk').count()],[0,0,0]);
 await click('查看系列赛');await contains('AC020','访客只读公共规则',['三局两胜 · 公开规则']);
 const publicSeries=await body();
 await check('AC020','队内赛务和研究不在访客可见范围',
  ['队长乙','样本版','同侧合流','查看来访队样本','核对局间调整'].filter(x=>publicSeries.includes(x)),[]);
 await changeSpace('切回教甲');await contains('AC018','切回教学域仍保持缩域',['8 局 · 9 份素材','重查批 B']);
 await visitSecond();await refreeze('重登教学域后');
 await back('M07');await back('M02');await back('M01');
 await openRange();await click('重新授权并查库');
 await contains('AC018','只恢复比赛库，重查九局',['9 局 · 10 份素材','Ferry-1-recover']);
 await visitSecond();await refreeze('重新授权比赛库后');
 await changeSpace('重新进入公开示例');
 await p.locator('[data-a="home"][data-id="M"]:visible').first().click();
 await visitSecond();await refreeze('重新进入教学示例后');
 // C09 协作 · M02 直接查赛务已生效前缀。独立记为席位和对阵回查。
 const decide=(key,id)=>main.locator('[data-a="bSet"][data-key="'+key+'"][data-id="'+id+'"]').click();
 await fresh('M02');await mark('AC020','M02 第 2 局不替待复核的后继指定地图');
 await click('第 2 局');await click('核对局间调整');
 await decide('second','win');await decide('first','pending');await decide('first','win');
 await back('M02');
 await contains('AC020','首负改胜后重算余池，原第二局待复核',['第 2 局 · 待复核 · 队长乙','改判后待复核','1 比 0','6 个未消耗']);
 await check('AC020','未签后继没有下一图',/四湖 · 下一局|竞技场 · 下一局/.test(await body()),false);
 await fresh('M02');await click('核对局间调整');
 await decide('first','void');await click('换图重开');await decide('first','pending');await decide('first','void');await decide('first','win');
 await back('M02');
 await contains('AC020','错图重开经待裁也不能计分',['重开绑定冲突','0 比 0','9 个未消耗']);
 // R03 · 原批在同一查阅中的主动跳转、历史和独立入口。
 const allToggles=async()=>p.locator('.st-research button[aria-pressed="true"]').allInnerTexts().then(a=>a.sort());
 const nav=async name=>p.locator('.m-nav').getByRole('button',{name,exact:true}).click();
 const cleanBatch=async label=>check('AC048','R03 '+label,
  [await windows(),await allToggles(),await p.locator('.st-rates strong').allInnerTexts()],[names,['按窗','原始记录'].sort(),base]);
 for(const [ids,rates,filter] of [
  [[3],singleRates,true],
  [[1,3],['0/2','0/2','1/2'],false],
  [[1,3,4],['1/3','1/3','1/2'],false]
 ]){
  const group=ids.map(i=>'FG-0'+i),label='R03 '+group.join('＋')+' · ';
  const selection='所选 '+group.join('、')+' · 03 改近路';
  const verify=async step=>{
   await p.locator('.st-records').waitFor();
   await check('AC050',label+step,[route(),(await body()).includes(selection),await windows(),await allToggles(),await p.locator('.st-rates strong').allInnerTexts()],
    ['#M07',true,group.map(x=>x+'/A'),['按局','03 改近路',...(filter?['只看反例']:[])].sort(),rates]);
  };
  const knowledge=async step=>check('AC048',label+step,
   [route(),await p.locator('.st-knowledge h3').innerText(),await p.locator('.st-rates strong').allInnerTexts()],
   ['#K02','跨局对照 · '+selection,rates]);
  const event=async (key,spot)=>{
   await check('AC049',label+'定位 '+key,
    [route(),await p.locator('#m-event').inputValue(),await p.locator('.m-spots [aria-pressed=true]').getAttribute('data-id'),await p.locator('#m-event:focus').count()],
    ['#M04',key,spot,1]);
   await click('核对条件');await knowledge('由 '+key+' 核对条件');
  };
  await fresh('M01');await mark('AC050',label+'从列表冻结，改路后按局看');
  for(const name of group)await click('勾选 '+name);
  await freeze(null);await click('03 改近路');await click('按局');
  if(filter)await click('只看反例');
  await verify('改路后');
  if(ids.includes(1)){
   await click('FG-01/A');await click('回查原局实启');await event('E08.start','W');
   await click('查看跨局研究');await verify('由实启经判断页回研究');
   await historyStep('K02');await knowledge('浏览器退回原判断');
   await historyStep('M04');await historyStep('K02','forward');await historyStep('M07','forward');await verify('浏览器前进回本批');
  }
  await click('对照知识判断');await click('定位实启 25:40');await event('E08.start','W');
  await click('定位到齐 26:22');await event('E08.arrive','G');
  await click('查看跨局研究');await verify('连续实启、到齐与判断');
  await nav('双方概览');await click('查看分层依据');await nav('报告');await nav('跨局研究');
  await verify('经双方概览、分层分析和报告回查');
  await nav('时刻工作台');await click('试算出发');await click('查时限判断');await knowledge('经工作台推演查判断');
  await click('查看跨局研究');await verify('经推演回查');
  await click('去图谱查分母');await p.locator('#k-node-2').click();
  await click('查外路规则');await click('另试路线条件');await click('核时限与反例');
  await knowledge('图谱外路通行直查时限');await click('查看跨局研究');await verify('外路规则经判断回查');
  await click('去图谱查分母');await p.locator('#k-node-1').click();await click('定位收报 25:12');
  await event('E06.d','F');await click('查看跨局研究');await verify('定位收报经判断回查');
  await click('去图谱查分母');await click('查看依据');await act('kRead').nth(2).click();
  await click('查 G1 路线原件');await click('另试路线条件');await click('核时限与反例');
  await knowledge('图谱通路原件直查时限');await click('查看跨局研究');await verify('通路原件经判断回查');
  await click('去图谱查分母');await p.locator('#k-node-2').click();
  await click('查外路规则');await click('另试路线条件');await click('查看构建差异');
  await click('查 G1 路线');await click('另试路线条件');await click('核时限与反例');
  await knowledge('经通行规则、路线条件和构建差异回查');await click('查看跨局研究');await verify('经资料回查');
  await click('对照知识判断');await p.locator('#k-build').selectOption('G2');await click('确认沿用条件');
  await check('AC048',label+'G2 只读单独比较',[await p.locator('.st-rates strong').count(),(await body()).includes(selection)],[0,false]);
  await click('查原局时限');await knowledge('回原构建复核');
  await click('查看跨局研究');await verify('原构建可继续');
  if(filter){
   await click('搜索');await p.locator('#term').fill('渡口研究');await click('查找');await click('查看 U');
   await cleanBatch('同页经搜索另开，按原始记录看七窗');
   await p.goBack();await p.locator('#term').waitFor();await p.keyboard.press('Escape');
   await p.locator('#term').waitFor({state:'hidden'});await verify('退出搜索返回原批');
  }else if(ids.length===2){
   await changeSpace('切换到访客乙');await click('打开比赛中心合成示例');await nav('跨局研究');
   await cleanBatch('访客独立开公共研究');
   await changeSpace('切回教甲');await nav('跨局研究');await cleanBatch('切回也不携带旧批');
  }else{
   await click('对照知识判断');await changeSpace('空间与共享');
   await act('svRevoke').and(p.locator('[data-id="grant"]')).click();await act('svConfirm').click();
   await p.keyboard.press('Escape');await p.locator('#panel').waitFor({state:'hidden'});
   await click('查看跨局研究');await verify('撤销另一题共享授权，重读获准三局');
   await click('重新选局');await click('勾选 FG-04');await freeze(null);
   await check('AC050',label+'显式改为单选 04，按窗恢复原路且到齐缺证',
    [await windows(),await allToggles(),await p.locator('.st-rates strong').allInnerTexts()],
    [['FG-04/A'],['按窗','原始记录'].sort(),['1/1','1/1','不可算']]);
   await back('M07');await button('确认冻结并比较').waitFor();
   await contains('AC050',label+'退一步仍只预览 04',['本页勾选','FG-04','1 局 1 个合格窗']);
   await back('M01');await back('M07');await verify('退回原三局仍各自独立');
  }
 }
 await fresh('M07');await cleanBatch('冷开无来处');
 await fresh('M01');await mark('AC018','R03 撤独立分享不撤比赛库，重核列表后继续选择');
 await p.locator('select[name=build]').selectOption('G1');await p.locator('input[name=q]').fill('FG-0');await click('查询');
 await click('全选本次结果');await click('勾选 FG-03');await click('下一页');
 await changeSpace('空间与共享');await act('svRevoke').and(p.locator('[data-id="a"]')).click();await act('svConfirm').click();
 await p.keyboard.press('Escape');await p.locator('#panel').waitFor({state:'hidden'});
 await contains('AC018','R03 撤销分享入口保留 G1 的跨页排除',['第 2 / 2 页','跨页选择 · 已选 7 局']);
 await click('勾选 FG-05');await click('上一页');await click('勾选 FG-03');
 await contains('AC018','R03 新列表凭据可换页，补回 03 仅排除 05',['第 1 / 2 页','跨页选择 · 已选 7 局']);
 await freeze(null);await rate('AC048','R03 主动移出 05 之后只算余下六窗',omit);
 await click('03 改近路');await click('按局');await click('只看反例');
 await click('去图谱查分母');await click('回到时限判断');
 await p.locator('#k-node-1').click();await click('定位收报 25:12');await click('核对条件');
 await rate('AC048','R03 改路后四局可判出现，其中两局出现',['3/5','2/4','2/5']);
 await click('查看跨局研究');
 await check('AC050','R03 未选 05 不回填，收入未采用却按期的 03/A',await windows(),['FG-02/B','FG-03/A']);
 await p.locator('#m-members>summary').click();
 await contains('AC018','R03 原始筛选、手动移出与成员跨图谱和原局保留',
  ['跨页选择 · G1 · FG-0','手动移出 FG-05','FG-01、FG-02、FG-03、FG-04、FG-06、FG-08、FG-09'],p.locator('#m-members'));
 {
  const credential=async()=>{await act('access').filter({visible:true}).first().click();await click('核对凭据')};
  await fresh('M07');await mark('AC048','R4 撤有效送达，编辑另取研究许可');await rate('AC048','R4 原签七窗',base);
  await credential();await click('撤回本席收报');
  const revoked=async label=>check('AC051','R4 '+label,[await p.locator('.st-rates').count(),/4\/6|3\/5|Ferry-1-withdraw/.test(await body()),await button('另取研究许可').count()],[0,false,1]);
  await revoked('原收报撤回，不偷开替代批');
  await click('另取研究许可');await contains('AC048','R4 新观察版本',['Ferry-1-withdraw','第 5 代','7 个窗口，6 个合格','资格未定']);
  const next=async label=>check('AC048','R4 '+label,[route(),await p.locator('main .m-data dd:visible').allInnerTexts()],['#M07',['4/5','3/4','3/5','−1/3']]);
  await next('新签观察三率与差');await p.locator('#m-withdraw-members>summary').click();
  await check('AC048','R4 分母排除原 a，e 与 g 各缺一项',
    await p.locator('#m-withdraw-members dd').allInnerTexts(),['b、c、d、e、f','FG-02、FG-03、FG-04、FG-05','b、c、d、f、g','2/3','1/1']);
  await p.goBack();await button('另取研究许可').waitFor();await revoked('回查不能复活原签');
  await p.goForward();await p.locator('#m-withdraw-members').waitFor();await next('前进重验编辑许可');
  for(const fault of ['撤到场','原件误标渡口']){
   await fresh('M07');await mark('AC049','R4 '+fault+'后回查原件');await credential();
   await click('查到场与首报');await click(fault);await click('独查研究记录');
   const checkSource=async phase=>{
    const values=await p.locator('#pr-evidence .m-data dd').allInnerTexts();
    await check('AC049','R4 '+fault+' · '+phase,
     [values.length,values[0],values[1],/26:22|22 秒|12 秒|42 秒|4\/6|3\/5/.test(await p.locator('#pr-evidence').innerText())],
     [7,'命令根 m1 · 实启 25:40','命令根 m2 · 实启 25:13 · 到齐 25:55',false]);
   };
   await checkSource('停用该项并保留实启');
   if(fault==='撤到场')await click('恢复到场');
   else {
    await click('送交复核');await checkSource('已送核，仍无原值');
    await click('核准更正');await checkSource('核准未重签，仍无原值');await click('重签并重算');
   }
   await check('AC049','R4 '+fault+' · 只复开原件',
     [await p.locator('#pr-evidence .m-data dd').first().innerText(),await p.locator('.st-rates').count()],['命令根 m1 · 实启 25:40 · 到齐 26:22',0]);
  }
 }
 // 第八版，先走七窗中的 a。实到点、手选观察点与两次比较各自核权。
 {
  const press=async(...keys)=>{for(const key of keys)await click(key)};
  const byId=(key,id)=>p.locator('button[data-a="'+key+'"][data-id="'+id+'"]');
  const details=async id=>{const node=p.locator('#'+id);if(await node.getAttribute('open')===null)await node.locator('summary').click()};
  const readRates=()=>p.locator('.st-rates strong').allInnerTexts();
  const access=p.locator('#app [data-a=access]');
  const settled=async()=>p.evaluate(async()=>{await document.fonts.ready;await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))});
  await fresh('M07');await mark('AC049','R4 交接地点、破口比较与选择镜头');
  await click('FG-01/A');
  await contains('AC049','R4 另获地点与两种比较',['26:22 到齐东门内侧','比交接晚 22 秒','比破口晚 12 秒','相隔 42 秒','不能证明是否经过渡口']);
  await click('回查原局实启');
  await p.locator('#m-event').selectOption('E08.arrive');
  await byId('mSpot','F').click();
  await check('AC049','R4 选择 F 只换镜头',
   [await p.locator('.m-spots [aria-pressed=true]').getAttribute('data-id'),await p.locator('#m-event').inputValue(),(await body()).includes('四骑抵达东门内侧')],['F','E08.arrive',true]);
  await details('m-remove');await click('移除破口记录');await back('M04');await button('回查原局实启').waitFor();
  const held=await body();
  await check('AC049','R4 原批返回只保留独立交接差',
   [held.includes('26:22 到齐东门内侧'),held.includes('比交接晚 22 秒'),held.includes('比破口晚 12 秒')],[true,true,false]);
  await click('打开同批研究');await rate('AC048','R4 缺破口不改变七窗的交接判据',base);
  await click('FG-01/A');await click('回查原局实启');await details('m-remove');await click('恢复破口记录');
  await back('M04');await button('回查原局实启').waitFor();
  await contains('AC049','R4 重核后原例恢复两差',['26:22 到齐东门内侧','比交接晚 22 秒','比破口晚 12 秒']);
  // 由 M07 已过滤的原批查五条本人行。关闭须落在原工具键，空私注不带进底页。
  const originalBatch=async label=>{
   await p.locator('.st-records').waitFor();
   await check('AC050','R5 S02 '+label+' · 原批、行和筛选',[route(),await readRates(),await windows(),
    await p.locator('.st-research [aria-pressed=true]').allInnerTexts().then(t=>t.sort()),(await body()).includes('所选 FG-01、FG-03、FG-04 · 03 改近路')],
    ['#M07',['1/3','1/3','1/2'],['FG-03/A'],['按局','只看反例','03 改近路'].sort(),true]);
  };
  for(const [id,dest,was,target,tag] of [
   ['knowledge','K01',null,'外路启动窗口','K3 · 外路启动窗口'],
   ['report','M06','knowledge','F303','第 03 章 F303'],
   ['plan','B01','plan','计划 P@1','赛前计划 P@1'],
   ['branch','B01','report','25:22','独立预置版 1 · FG-01'],
   ['exercise','K04',null,'149 秒','题三']
  ]){
   const key='R5 S02 '+id;
   await fresh('M01');await press('勾选 FG-01','勾选 FG-03','勾选 FG-04');await freeze(null);
   await press('03 改近路','按局','只看反例');await originalBatch('打开前 '+id);
   await access.click();await act('desk').click();await p.locator('#svNote').fill('仅本次查看');
   if(was)await p.locator('#svAt-'+was+' summary').click();
   const opened=()=>p.locator('#panel [id^=svAt-][open]').evaluateAll(nodes=>nodes.map(node=>node.id.slice(5)).sort());
   await check('AC050',key+' 初始展开',await opened(),was?[was]:[]);
   const row=byId('svContinue',id);
   await row.click();await p.waitForURL('**#'+dest);
   await check('AC050',key+' 到原目标，不携带当前研究样本',[route(),(await body()).includes(target),(await body()).includes('所选 FG-01、FG-03、FG-04')],['#'+dest,true,false]);
   if(id==='branch'){
    await contains('AC050',key+' 预存支版与节点',['west@3','n1@1 · 拟启 1522000 毫秒','西坡 2 倍']);
    await click('重开渡口预存分支');
    await check('AC050',key+' 预存支实际时刻与镜头',
     [route(),await p.locator('#b-range').inputValue(),await p.locator('[data-key=bZoom][aria-pressed=true]').innerText()],['#B02','1522','西坡 2 倍']);
    await back('B01');
   }
   if(id==='exercise'){
    const f=p.locator('form[data-a=kSubmit]');
    for(const v of ['A140','B146','A','B'])await f.locator('input[value="'+v+'"]').check();
    await f.locator('[name=choice]').selectOption({index:1});
    for(const [field,value] of Object.entries({reason:'交接后核验另一条线',check:'核对完成回执',defer:'后移第二线',exit:'回执未明先停',confidence:'80'}))await f.locator('[name='+field+']').fill(value);
    await f.locator('[type=submit]').click();await act('kConfirm').click();await act('kReveal').click();
    await contains('AC050',key+' 合法提交并揭晓后再返回',['本人原答','162 秒确认']);
   }
   const restored=async label=>{
    await p.goBack();await p.waitForURL('**#M07');await p.locator('#panel[open]').waitFor();await settled();
    const state=await row.evaluate((e,tag)=>{
     const frame=e.closest('.sv-row'),detail=frame.querySelector('details'),text=detail.querySelector('p');
     const dialog=e.closest('dialog'),header=dialog.querySelector('.panel-head').getBoundingClientRect(),bounds=dialog.getBoundingClientRect();
     const rect=e.getBoundingClientRect(),css=getComputedStyle(e),outer=parseFloat(css.outlineWidth)+parseFloat(css.outlineOffset);
     const top=Math.max(header.bottom,bounds.top+dialog.clientTop,0),bottom=Math.min(innerHeight,bounds.top+dialog.clientTop+dialog.clientHeight);
     const left=Math.max(bounds.left+dialog.clientLeft,0),right=Math.min(innerWidth,bounds.left+dialog.clientLeft+dialog.clientWidth);
     const inside=(r,pad=0)=>r.left-pad>=left&&r.right+pad<=right&&r.top-pad>=top&&r.bottom+pad<=bottom;
     const slot=frame.getBoundingClientRect();
     return [detail.id,detail.open,text.checkVisibility({visibilityProperty:true,opacityProperty:true})&&text.innerText.includes(tag),
      e===document.activeElement,document.elementFromPoint(rect.x+rect.width/2,rect.y+rect.height/2)?.closest('button')===e,
      inside(rect),inside(rect,outer)&&parseFloat(css.outlineWidth)>0&&css.outlineStyle!=='none'&&!['rgba(0, 0, 0, 0)','transparent'].includes(css.outlineColor),
      inside(slot.height<=bottom-top?slot:frame.querySelector('strong').getBoundingClientRect())];
    },tag);
    await check('AC050',key+label+' 原行展开、焦点可见、清私注',
     [state,await opened(),await p.locator('#svNote').inputValue()],[['svAt-'+id,true,true,true,true,true,true,true],[...new Set([id,was].filter(Boolean))].sort(),'']);
    await originalBatch('弹层返回后 '+id);
   };
   await restored(' 后退');
   if(id==='knowledge'||id==='report'){
    await p.goForward();await p.waitForURL('**#'+dest);await restored(' 前进再退');
   }
   await p.keyboard.press('Escape');await p.locator('#panel').waitFor({state:'hidden'});await settled();
   await check('AC050',key+' 关闭回底页工具键',await access.evaluate(e=>document.activeElement===e),true);
   await originalBatch('关闭后 '+id);
  }
 }

};
