# 008 r1 · 怎样复现与判定

这份设计的交接单位是**可独立验证的行为**。例如供方能导出一秒一帧，只能证明两个端点有状态。若没有帧间记录，开发人员必须能判定「该秒是否曾生产」未知，不能补成没有生产。

## 先确认版本

从仓库根运行下列只读命令。第一条核定 Spec Kit 目录，不改变其他会话的默认功能。第二条只需要 Python 3 标准库。

```sh
SPECIFY_FEATURE_DIRECTORY=specs/008-browser-replay SPECIFY_FEATURE_NO_PERSIST=1 .specify/scripts/bash/check-prerequisites.sh --json --require-spec --require-tasks --include-tasks
python3 -B specs/008-browser-replay/proof/verify.py
```

接手前后各核一次。交接包包括 [清单](../flow-contract.json) 内的交付件，扣除 b5、b6、takeover、global 四份引用本摘要的回执，加入清单本身、规格和计划。共 50 件。按相对 008 根目录的路径升序，对原始字节取 SHA-256，以「小写摘要 + 两个 ASCII 空格 + 路径 + LF」逐行串联，再取 SHA-256。不同换行或原型脚本变化都会换版。任务勾选与 SpecFlow 进度为运行记录，另行核对。各批累计摘要只覆盖该批及之前列明的交付件，不能与接手包的摘要互换。

评审记录齐全后再运行下列命令，核对回执引用和任务。若摘要不符，先找出首个变化文件并按 [交接约定](../handoff.md) 重验。静态核对无法判断评审意见是否充分，也不能推断用户已经验收。

```sh
python3 -B specs/008-browser-replay/proof/verify.py --complete
```

## 复走演示

1. 打开 [原型](../prototype/index.html)，保留其余本地资源。按 [导览](../README.md) 的两条路径先独立给出答案，使用 [试题](../quickstart.md) 对照。核卷全图、普通玩家和单锚题各从新授权开始。切换布局与切换获准材料分开检查。
2. 本机浏览器自动复验命令为 `node specs/008-browser-replay/proof/walk.js`。需要 Node、Playwright Core 和兼容的本地 Chrome，版本、交互输入、失败和重试见 [浏览器记录](browser.md)。执行前后核对原型和走查脚本的文件摘要。临时截图只用于辨认遮挡、截断、可读性和正反差异。没有运行条件时，报告静态检查结果并单列未跑的浏览器项。
3. 用 [世界模型](../contracts/world.json)、[离散记录](../contracts/cases.json)、[会话](../contracts/session.json) 和 [扩展](../contracts/extensions.json) 从输入手算。以 [演算](state.md) 与 [交接测试](../tests.md) 核对。不能仅比较页面与从同一页面复制的文案。

## 从验收结论反查

|标准|独立判别方法|出现这些情况应退回|
|---|---|---|
|SC-001 完整性|从 [历史来源](../history.md) 正向逐条找 [追溯表](../trace.csv) 的设计、任务、测试、证据，再从一条网页输出和一条拒绝反向追到输入与版本|以原型没有某按钮为由删掉原设计义务，或把未来真机要求当成本次已测|
|SC-002 数据语义|固定对局、观察者和时基，按组恢复 2100 的三个状态。撤掉破口只影响一个差值。改变决策之后的事实，截止时可见答案应保持不变|同一毫秒只剩末组，跨缺窗补轨迹，用尚未收到的消息解释决策|
|SC-003 联动与隔离|失视同时查双镜、选择、读屏、媒体、统计和图层。改变一个许可后回送旧响应。分别比对原始输入、实际投影和允许显示的内容|组件先收到越权事实再隐藏，跳转补响旧声音，把已撤的提示留在另一视口|
|SC-004 操作性|宽窄屏分别完成定位、换视角、查对象、切增强和返回，逐项留实得。六布局保持合法时间，键盘单独闭环。五项有任何一项不可完成即未通过|只截首页、只核按钮存在，或用测试程序直接写入内部状态代替操作|
|SC-005 接手|按 [六岗任务](../handoff.md) 逐岗交独立推导。检查依赖、分工、失败与恢复、首差，再核同版独立全局裁决|任一岗位必须向作者追问关键字段、交互取舍或判错条件。不同版本的局部通过合并成整体验收|

## 结论的适用范围

- **已设计的行为**以各专题及其契约为准。例外、精度、时间和授权随材料变化。样例数字仅说明算法，不能推断整局胜负或真实玩家能力。
- **实际走过的界面**限浏览器记录列出的轴、样例和动作。公开教学文件允许读者在本机核卷，不能承担真实考试保密、用户身份校验、受控分享或撤销后清除本地副本的职责。
- **仍需工程验证的能力**逐入口对照真实引擎，按同版资料分别验证状态供给、跨端恢复、网络增量、可信投影、声音和美术资产、多人规模、设备性能及可访问性。未测项不折算成成功率。
- **复审与交付**分别核对作者自查、批内审查和非作者独审、[开发接手](../reviews/takeover.md)、[全局复审](../reviews/global.md)。最终由负责人统一验收。框架回执以本次工单实际状态为准。

## 对相同输入改变交付条件

在第一轮框架复核中，原来的逐步走查没有区分“中间经过一次刷新”和“中间没有刷新”，也漏查了受限详情页和撤证后的空白时刻。下列判据同时约束画面、文字入口、弹层和读屏状态。它们补充 SC-002、003、004 的观察办法。

1. **刷新节奏不能改变事实或跟随终点。** U 从 990 毫秒跟随 7#1，按 2 倍正放到 1500。一次跨过 255 毫秒墙钟，另一次让中间点多次刷新。两次都应停在最后获准的 (5.5, 3.5)，不能停在 990 时的旧位置，也不能到 1500 时不可见的新位置。此处比较的是游戏时刻和观察结果。中间图像张数和实际出声次数不能作为状态依据。
2. **仅对合法输入作解释。** 26:22 在 U 的六种布局逐一打开交接差。只准解释本条来源、时间和差值，禁止暗示还有另一项未授比较。不能只检查结果表里的数字，须继续打开详情和文字路径。全图明示的缺证演练单独验。
3. **无获准记录不等于没有发生。** 在全图撤去破口记录，再显式定位到 26:10。原有比较及依据均须失效，界面和播报不能宣称该时刻无事发生。恢复原记录后在有权限的 26:22 重新算差。只有范围穷尽、时钟对齐且许可足够时，才可对相应事件作否定判断。
4. **连续变速按总有效时长验算。** 以 U 的 833 毫秒为起点，跟随 7#1。连续用 0.5、1、0.5 倍播放，各档实耗分别取 (332,334,334) 和 (333,334,333) 毫秒。两组都应推进 667 游戏毫秒。后一组在第一段和第三段各有半毫秒，不能在换档时丢弃。最终须同时到 1500、停跟、撤小图点、报告失视。用 1433 起点和 (33,34,33) 缩短路径重验。另将中间变速改成明确暂停，按最后确认点重开，暂停时间不得累计。
5. **否定结论要限定问题。** 把 FG 的当前记录、可否排除一次特定行动与历史对照分开核。U 在 25:40 的第 0 组可以断言该次回援尚未下令，E08 只对约定任务和窗口充分。前进到第 1、2、3 组再原路退出，按顺序得到未下令、下令、受理、实启、受理、下令、未下令。不能由此推断没有别的行动。另一例 26:10 撤证仍须保留未知。单题只拿获准同组资料。
6. **核证据归属，不只核编号存在。** 从每一可读事件分别生成对照，核当前时刻、本域组、主体、内容和来源。26:22 的抵达是 E08，26:30 结束阻断记录是 E07，28:00 第 1 组 A 认输和第 2 组结算均来自 E11。相同编号不能替代事件顺序。单看认输不得把胜方写成已结算。历史比较在新时刻仍展示时须能独立回指自己的原锚。

<a id="缩短证明区间的复验"></a>

### 缩短证明区间的复验

当前点仍在窗内，不足以证明整个前段未发生指定行动。对回援下令，从已证可动与收报的 25:12 同组起核。对行军中断，从 25:40 实启组起核。分别把可用起点推迟到 25:36 与 25:50，不改终点。即使可见的原始事件仍在，覆盖没有包含应查的前段，也必须撤去对应的全段否定判断。

在 008 目录用 Node 执行。只在内存中取本版页面函数，核两个视角、两项判断、原值和四种单字段变更共 20 项。只验投影与表达逻辑，浏览器实走另核，原件不会被修改。

```sh
node <<'JS'
const assert = require('node:assert/strict');
const js = require('node:fs').readFileSync('prototype/app.js','utf8');
const code = js.slice(0, js.indexOf('function keepFocus('));
assert.ok(code.includes('function ferryCurrent('));
const run = require('node:vm').runInNewContext(code + `
 return (observer, i, at, patch) => {
   state = {sample:'FG',observer,q:false};
   const original = cases.coverage.exhaustive[i];
   cases.coverage.exhaustive[i] = {...original,...patch};
   groups = eventGroups();
   commitBoundary(...at);
   view = project();
   const result = caption() + ferryCurrent();
   cases.coverage.exhaustive[i] = original;
   return result;
 };
})()`,{window:{},document:{querySelector:()=>null},matchMedia:()=>({matches:false})});
let n=0;
for (const seat of ['all','U']) {
 for (const [i,at,badFrom,earlyEnd,pattern] of [
   [0,[1540000,0],[1536000,1],[1539999,0],/尚未下令/],
   [1,[1582000,1],[1550000,1],[1582000,0],/无行军中断/]
 ]) {
   assert.match(run(seat,i,at,{}),pattern); n++;
   for (const bad of [{from:badFrom},{through:earlyEnd},{root:'other'},{proof:'other'}]) {
     assert.doesNotMatch(run(seat,i,at,bad),pattern); n++;
   }
 }
}
console.log('PASS',n);
JS
```

<a id="连续区间与授权复验"></a>

### 连续区间与授权复验

两个时刻各有证据，不能据此认定这段时间一直保持同一状态。核卷席在 26:22 判渡口持续阻断，需要获准的 E07 连续区间。26:00 判持续压门同理，需要 E09。撤区间后可以保留已知起点与另行收到的消息。图上持续标记与文字都必须撤下，不能反推道路已通。

普通玩家 U 的出发余量要用计划截止。如果没获准查看计划，修改隐藏截止或移去原计划，都不能改变普通席的输出，更不能引起错误。Q1 的 26:00 是题目独立给定，仍应能计算。未授权的下令不得出现在快捷入口。

在 008 目录运行。沿用上面的内存方式，第一部分对两问各核 1 个正例和 6 种撤证，第二部分核普通席原值、撤权、删行、单题和未授权跳转。用原始契约走浏览器的次数另计。这里只更改进程内的合成材料，真实服务应先按授权裁剪。

```sh
node <<'JS'
const assert = require('node:assert/strict');
const js = require('node:fs').readFileSync('prototype/app.js','utf8');
const code = js.slice(0, js.indexOf('function keepFocus('));
assert.ok(code.includes('function ferryCurrent('));
const run = require('node:vm').runInNewContext(code + `
 return (observer, at, patch, q=false) => {
   state = {sample:'FG',observer,q,route:true};
   const copy=JSON.parse(JSON.stringify(cases));
   try {
     patch(cases,record);
     groups=eventGroups();commitBoundary(...at);view=project();
     return {route:view.blocked, note:view.routeNote,
       text:caption()+evidence()+(has('route')?routeCopy()+(at[0]===1512000?departureHint():''):'')};
   } finally { Object.assign(cases,copy); }
 };
})()`,{window:{},document:{querySelector:()=>null},matchMedia:()=>({matches:false})});
let n=0;
for(const [i,point,id] of [[0,[1582000,1],'release'],[1,[1560000,0],'breach']]) {
  const ongoing=r=>i?/至此仍在持续/.test(r.text):r.route==='blocked';
  assert.ok(ongoing(run('all',point,()=>{}))); n++;
  const changes=[
    c=>c.coverage.intervals.splice(i,1),
    c=>c.coverage.intervals[i].audience=[],
    c=>delete c.coverage.intervals[i].proof,
    c=>c.coverage.intervals[i].quality='unknown',
    c=>c.events=c.events.filter(e=>e.id!==id),
    (c,get)=>get(id).audience=[]
  ];
  for(const patch of changes){
    const r=run('all',point,patch);
    assert.ok(!ongoing(r));
    assert.doesNotMatch(r.text,i?/至此仍在持续/:/至此刻持续/); n++;
  }
}
const ready=[1512000,1];
const hidden=due=>(c,get)=>{
  if(due===null)c.events=c.events.filter(e=>e.id!=='plan');
  else Object.assign(get('plan'),{audience:['all'],due_ms:due});
};
const normal=run('U',ready,()=>{});
assert.match(normal.text,/25:18/); n++;
for(const at of [ready,[1540000,0],[1582000,1]]) {
  const a=run('U',at,hidden(1560000));
  for(const due of [1590000,null]){
    const b=run('U',at,hidden(due));
    assert.equal(a.text,b.text);
    assert.equal(a.note,b.note);
    assert.doesNotMatch(b.text,/25:18|25:48|26:00|最晚.*秒。|计划交接.*晚 22 秒/); n++;
  }
}
for(const due of [1590000,null]){
  const limited=run('U',ready,hidden(due),true);
  assert.match(limited.text,/25:18/); n++;
}
for(const at of [ready,[1540000,0]]){
  const r=run('U',at,(c,get)=>get('order').audience=['all']);
  assert.doesNotMatch(r.text,/25:40 下令|data-value="order"/); n++;
}
console.log('PASS',n);
JS
```

<a id="冲突与路线字段复验"></a>

### 同一事件出现两份记录时

1. 用 [FG-01 的 F11](../contracts/cases.json) 复算。把同一条下令各复制到表首和表尾。同文只收一次，异文不能靠读入顺序裁决。冲突下令及依赖它的受理、实启都不得提交，25:40 保留首组前。另把同号但未授的消息、路线、交接时间或命令放在前后两端，检查来源混读。
2. 在路线表中分开检查通行、准备时间和交接约束。外路移动 84 ÷ 2 = 42 秒，若另计准备 1 秒，总时间 43 秒。缺准备条件不能把移动时间当作总时间。可通性缺失不能按可通显示。普通席没有等时许可或报告无效时应撤去原先的最晚出发结论。独立题面的等时许可不受原计划变更影响。

以下 27 项只复核指定输入变体的视图和计算。原型没有提供任意材料导入、冲突裁决服务或真实鉴权。内存中的输入变体只用于验证消费边界。

```sh
node <<'JS'
const assert = require('node:assert/strict');
const js = require('node:fs').readFileSync('prototype/app.js','utf8');
const code = js.slice(0, js.indexOf('function keepFocus('));
assert.ok(code.includes('function ferryCurrent('));
const run = require('node:vm').runInNewContext(code + `
 return (observer, at, patch, q=false) => {
   state = {sample:'FG',observer,q,route:true};
   const copy=JSON.parse(JSON.stringify(cases));
   try {
     patch(cases,id=>cases.events.find(e=>e.id===id));
     groups=eventGroups();commitBoundary(at[0],Math.min(prefixAt(at[0]),at[1]));view=project();
     return {status:view.blocked,prefix:state.prefix,travel:view.travel,seen:groups.flatMap(g=>g.events.map(e=>e.id)),
       text:caption()+evidence()+(has('route')?routeCopy()+(at[0]===1512000?departureHint():''):'')};
   } finally { Object.assign(cases,copy); }
 };
})()`,{window:{},document:{querySelector:()=>null},matchMedia:()=>({matches:false})});

const ready=[1512000,1], order=[1540000,3];
let n=0;
for(const op of ['push','unshift']){
  const copy=(id,patch)=>(c,get)=>c.events[op]({...get(id),...patch});
  const dup=run('U',order,copy('order',{}));
  assert.equal(dup.prefix,3);
  assert.equal(dup.seen.filter(id=>id==='order').length,1); n++;
  const clash=run('U',order,copy('order',{route:'short'}));
  assert.equal(clash.prefix,0);
  assert.ok(!clash.seen.some(id=>['order','accept','start'].includes(id))); n++;
  for(const [id,change,q] of [
    ['receipt',{report:'未授权消息'},true],['route',{outer_u:96},true],
    ['plan',{due_ms:1590000},false],['order',{route:'short'},false]
  ]) {
    const at=id==='order'?[1540000,1]:ready;
    const r=run('U',at,copy(id,{...change,audience:['all']}),q);
    assert.doesNotMatch(r.text,/未授权消息|25:48|余 0 秒|经渡口回援/);
    assert.notEqual(r.travel?.outer,48); n++;
  }
}
for(const [seat,q] of [['all',false],['U',false],['U',true]]){
  const read=patch=>run(seat,ready,(c,get)=>patch(get('route')),q);
  const closed=read(e=>e.short_open_now=false);
  assert.equal(closed.status,'closedNow');
  assert.match(closed.text,/此刻受阻/);
  assert.doesNotMatch(closed.text,/通行待核|此刻可通|至此刻持续/);
  const unknown=read(e=>delete e.short_open_now);
  assert.equal(unknown.status,'unknown');
  assert.match(unknown.text,/通行待核/);
  assert.doesNotMatch(unknown.text,/此刻受阻|此刻可通/);
  n+=2;
  if(!q){
    const after=run(seat,[1513000,0],(c,get)=>get('route').short_open_now=false);
    assert.equal(after.status,'unknown');
    assert.doesNotMatch(after.text,/此刻受阻|至此刻持续/);
  }
  const gap=read(e=>delete e.prep_ms);
  assert.doesNotMatch(gap.text,/准备已含|最晚 25:18/);
  assert.notEqual(gap.travel?.outer,42); n++;
  const slow=read(e=>e.prep_ms=1000);
  assert.doesNotMatch(slow.text,/准备已含|最晚 25:18/);
  if(slow.travel) assert.equal(slow.travel.outer,43); n++;
}
for(const patch of [(c,get)=>get('plan').allow_equal=false,
                     (c,get)=>get('receipt').valid_on_receipt=false]){
  assert.doesNotMatch(run('U',ready,patch).text,/最晚 25:18/); n++;
}
assert.match(run('U',ready,(c,get)=>get('plan').allow_equal=false,true).text,/25:18/); n++;
console.log('PASS',n);
JS
```

<a id="缺前驱与补齐"></a>

### 下令、受理、实启有一条缺失怎么办

在 25:40 删去受理，保留下令与实启。核卷席和玩家 U 都只能连续回放到下令。实启仍是一条有来源的独立记录，不能重新编号为第 2 组。后续允许单独核对到场和孤立实启，不能由此证明行动链连续。恢复受理并按同一版本重新核准后，才可提交第 3 组。

用下列脚本从内存向相同的源材料逐次补入 [F10、F16](../contracts/cases.json) 的记录。每次重新取样，复算的是当前材料能支持的连续前缀。未验证网络补传和服务端重订阅。每席 8 项，共 16 项。

```sh
node <<'JS'
const assert = require('node:assert/strict');
const js = require('node:fs').readFileSync('prototype/app.js','utf8');
const code = js.slice(0, js.indexOf('function keepFocus('));
assert.ok(code.includes('function ferryCurrent('));
const run = require('node:vm').runInNewContext(code + `
 return (observer, at, patch, q=false) => {
   state = {sample:'FG',observer,q,route:true};
   const copy=JSON.parse(JSON.stringify(cases));
   try {
     patch(cases,id=>cases.events.find(e=>e.id===id));
     groups=eventGroups();commitBoundary(at[0],Math.min(prefixAt(at[0]),at[1]));view=project();
     return {status:view.blocked,prefix:state.prefix,travel:view.travel,seen:groups.flatMap(g=>g.events.map(e=>e.id)),
       text:caption()+evidence()+(has('route')?routeCopy()+(at[0]===1512000?departureHint():''):'')};
   } finally { Object.assign(cases,copy); }
 };
})()`,{window:{},document:{querySelector:()=>null},matchMedia:()=>({matches:false})});

const ready=[1512000,1], order=[1540000,3];

let n=0;
for (const seat of ['all','U']) {
  function subset(ids) {
    return (c,get)=>{
      const keys=['order','accept','start'];
      const changes=ids.map(key=>get(key));
      c.events=c.events.filter(e=>!keys.includes(e.id)).concat(changes);
    };
  }
  const incoming=['start','order','accept','order'];
  const prefixes=incoming.map((_,i)=>run(seat,order,subset(incoming.slice(0,i+1))).prefix);
  assert.deepEqual(prefixes,[0,1,3,3]); n++;
  for (const keys of [['order','start'],['start','order']]) {
    const hole=subset(keys);
    const prior=run(seat,ready,hole);
    assert.doesNotMatch(prior.text,/孤立记录|查看实际启动/); n++;
    const at=run(seat,order,hole);
    assert.equal(at.prefix,1);
    assert.ok(at.seen.includes('order') && !at.seen.includes('start'));
    assert.doesNotMatch(at.text,/第 2 组|无行军中断/); n++;
    const end=run(seat,[1582000,1],hole);
    assert.ok(end.seen.includes('arrive'));
    assert.match(end.text,/孤立/);
    assert.match(end.text,/实启/);
    assert.doesNotMatch(end.text,/无行军中断|实启至到场相隔/); n++;
  }
  const ok=run(seat,order,subset(incoming));
  assert.equal(ok.prefix,3); assert.match(ok.text,/实启/); n++;
}
console.log('PASS',n);
JS
```

<a id="同版证明"></a>

### 不同版本的两段证明不能拼成一段

FG-01 短键默认继承材料的上下文。有明确标识时，应与清单一致。对下令、行军中断、近路阻断、压门四类依据分别替换七个标识，检查原值与异值的差别。再用 25:36 接缝复测前后插入。仅当两段同属 F1 才能拼接。共 60 项。

```sh
node <<'JS'
const assert = require('node:assert/strict');
const js = require('node:fs').readFileSync('prototype/app.js','utf8');
const code = js.slice(0, js.indexOf('function keepFocus('));
assert.ok(code.includes('function ferryCurrent('));
const run = require('node:vm').runInNewContext(code + `
 return (observer, at, patch, q=false) => {
   state = {sample:'FG',observer,q,route:true};
   const copy=JSON.parse(JSON.stringify(cases));
   try {
     patch(cases,id=>cases.events.find(e=>e.id===id));
     groups=eventGroups();commitBoundary(at[0],Math.min(prefixAt(at[0]),at[1]));view=project();
     return {status:view.blocked,prefix:state.prefix,travel:view.travel,seen:groups.flatMap(g=>g.events.map(e=>e.id)),
       status:view.blocked,text:caption()+evidence()+(has('route')?routeCopy()+(at[0]===1512000?departureHint():''):'')};
   } finally { Object.assign(cases,copy); }
 };
})()`,{window:{},document:{querySelector:()=>null},matchMedia:()=>({matches:false})});

const ready=[1512000,1], order=[1540000,3];


const check=[
  ['exhaustive',0,'U',[1540000,0],v=>v.text.includes('尚未下令')],
  ['exhaustive',1,'U',[1582000,1],v=>v.text.includes('无行军中断')],
  ['intervals',0,'all',[1582000,1],v=>v.status==='blocked'],
  ['intervals',1,'all',[1560000,0],v=>v.text.includes('至此仍在持续')]
];
let n=0;
for(const [list,i,seat,point,holds] of check){
  for(const [field,other] of Object.entries({edition:'foreign',match:'other',facts:'F2',
    build:'G2',rules:'G2',source:'other',revision:2})){
    for(const same of [true,false]){
      const v=run(seat,point,c=>{c.coverage[list][i][field]=same?c[field]:other;});
      assert.equal(holds(v),same,list+i+' '+field); n++;
    }
  }
}
for(const first of [true,false]) for(const facts of ['F1','F2']){
  const v=run('U',[1540000,0], c=>{
    const spans=c.coverage.exhaustive, joint=[1536000,1];
    const early={...spans[0],facts,through:joint};
    spans[0].from=joint;
    spans[first?'unshift':'push'](early);
  });
  assert.equal(v.text.includes('尚未下令'),facts==='F1'); n++;
}
console.log('PASS',n);
JS
```

<a id="完整状态包缺行"></a>

### 标为完整的状态包缺少原始行

SG-02 声明完整且可核对。删掉受理会导致库存未扣而工坊已生产。删掉失视所在步会让已失视的观察者读到后续转向。合成原型遇到这种内部不一致，拒显这份状态包。按下面的矩阵分别移去 16 个变化和 6 个帧，每次仅动一行，另核两处首差与修复后的原输入。每席 28 项，共 56 项。原型的整体拒显限此份固定输入。正式供方按[状态设计](../state.md)重验可信前缀、断点、独立帧及恢复。媒体单项丢失另按[替代规则](../media.md)处理。

```sh
node <<'JS'
const assert = require('node:assert/strict');
const js = require('node:fs').readFileSync('prototype/app.js','utf8');
const code = js.slice(0, js.indexOf('function keepFocus('));
assert.ok(code.includes('function ferryCurrent('));
const run = require('node:vm').runInNewContext(code + `
 return (observer,ms,change) => {
   state={sample:'SG',observer,q:false};
   const orig=JSON.parse(JSON.stringify(world));
   try {
     change(world);
     groups=eventGroups();commitBoundary(ms,prefixAt(ms));view=project();
     return {closed:view.denied||view.gap, live:Object.keys(view.objects),
       players:Object.keys(view.players), groups:groups.length,
       wood:view.players.A?.resources.wood, active:view.objects['2#1']?.queue[0]?.state};
   } finally {Object.assign(world,orig);}
 };
})()`,{window:{},document:{querySelector:()=>null},matchMedia:()=>({matches:false})});
const sample=JSON.parse(require('node:fs').readFileSync('contracts/world.json','utf8'));
let n=0;
for(const seat of ['all','U']){
 const baseline=run(seat,2100,()=>{});
 assert.equal(baseline.wood,90);
 assert.equal(baseline.active,'active'); n++;
 const reject=r=>{
   assert.ok(r.closed);
   assert.equal(r.live.length+r.players.length+r.groups,0); n++;
 };
 for(const {id,at_ms} of sample.events){
   reject(run(seat,at_ms,c=>c.events=c.events.filter(e=>e.id!==id)));
 }
 for(const ms of [1500,1750]){
   reject(run(seat,ms,c=>c.events=c.events.filter(e=>e.id!=='step-3')));
 }
 for(const ms of [2100,2400]){
   reject(run(seat,ms,c=>c.events=c.events.filter(e=>e.id!=='queue-accept')));
 }
 for(const f of sample.frames){
   reject(run(seat,f.at_ms,c=>c.frames=c.frames.filter(g=>g.at_ms!==f.at_ms)));
 }
 const restored=run(seat,2400,()=>{});
 assert.equal(restored.wood,90);
 assert.ok(restored.groups>0 && !restored.closed); n++;
}
console.log('PASS',n);
JS
```

<a id="同格资源"></a>

### 同格资源的来源、可见性与冲突

按 [F28](../tests.md) 实际取地格视图与选中详情。U 的 [2,1] 为 30 束，V 的 [8,4] 为 0 束。换到另一席时两者都不能读取对方的余量。分别插入异局、异版、错修订或只授另一席的记录，合法读数应与插入顺序无关。仅有不适用的记录或同一有效键异文时不报数。重复同文只保留一份。每席 18 项，共 36 项。

```sh
node <<'JS'
const assert = require('node:assert/strict');
const js = require('node:fs').readFileSync('prototype/app.js','utf8');
const code = js.slice(0, js.indexOf('function keepFocus('));
assert.ok(code.includes('function ferryCurrent('));
const run = require('node:vm').runInNewContext(code + `
 return (observer,cell,patch) => {
   state={sample:'SG',observer,cell,q:false};
   const saved=world.map.nodes;
   try {
     world.map.nodes=patch(JSON.parse(JSON.stringify(saved)));
     groups=eventGroups();commitBoundary(1000,1);view=project();
     const value=(view.map?.nodes??[]).filter(r=>String(r.cell)===String(cell)).map(r=>r.remaining);
     return {label:view.denied?'':selection(), value:value.join(',')};
   } finally {world.map.nodes=saved;}
 };
})()`,{window:{},document:{querySelector:()=>null},matchMedia:()=>({matches:false})});
let n=0;
function test(seat,cell,edit,expected){
  const r=run(seat,cell,edit);
  assert.equal(r.value,expected);
  const listed=r.label.match(/(\d+) 束/);
  assert.equal(listed?listed[1]:'',expected); n++;
}
for(const [seat,cell,i,normal,other] of [['U',[2,1],0,'30','V'],['V',[8,4],1,'0','U']]){
  test(seat,cell,rows=>rows,normal);
  test(other,cell,rows=>rows,'');
  const invalid=[{facts:'S2'},{revision:2},{match:'other'},{audience:[other]}];
  for(const x of invalid){
    for(const op of ['push','unshift','replace']){
      test(seat,cell,rows=>{
        const copy={...rows[i],remaining:999,...x};
        if(op==='replace')rows[i]=copy;
        else rows[op](copy);
        return rows;
      },op==='replace'?'':normal);
    }
  }
  for(const op of ['push','unshift']){
    for(const clash of [true,false]){
      test(seat,cell,rows=>{
        rows[op]({...rows[i],remaining:clash?999:Number(normal)});
        return rows;
      },clash?'':normal);
    }
  }
}
console.log('PASS',n);
JS
```

<a id="次要入口与截止"></a>

### 来源弹层和教学截止

1. 玩家 U 没有踏水事件的查看资格时，来源弹层不得给出该事件名称或其预选时刻。即使原始包有这一行，也要按当前席位的获准组生成入口。以下检查直接调用来源、文字与证据函数，截取提交弹层前的正文。
2. Q1 只准 25:12 第 1 组。若全局时钟误差或收报本身的时界越过该点，撤去收报与依赖其计算的余量。沿用[单题条件](../access.md)，原独立题面可保留。重开同一份完整材料时再核准。下列 8 组含正常和负例，最后两次核对恢复，不另计数。

```sh
node <<'JS'
const assert=require('node:assert/strict');
const js=require('node:fs').readFileSync('prototype/app.js','utf8');
const code=js.slice(0,js.indexOf('function keepFocus('))+
  js.slice(js.indexOf('function source()'),js.indexOf('function more()'));
const run=require('node:vm').runInNewContext(code+`
 let capture='';
 function modal(name,body){ capture+=name+body; }
 return (q,patch)=>{
   state={sample:q?'FG':'SG',observer:'U',q,route:q,dual:false,mode:q?'teaching':'pro'};
   const file=q?cases:world, orig=JSON.parse(JSON.stringify(file));
   try{
     patch(file);
     groups=eventGroups();
     const t=q?1512000:1000;
     commitBoundary(t,prefixAt(t));view=project();
     capture='';source();
     const src=capture;capture='';textVersion();
     return {src,txt:capture+caption()+evidence()+(q?departureHint():''),
       rows:groups.flatMap(g=>g.events.map(e=>e.id))};
   }finally{
     for(const k of Object.keys(file)) if(!Object.hasOwn(orig,k)) delete file[k];
     Object.assign(file,orig);
   }
 };
})()`,{window:{},document:{querySelector:()=>null},matchMedia:()=>({matches:false})});
let n=0;
const clean=()=>{};
const sg=run(false,clean);
assert.ok(sg.rows.includes('step-2'));n++;
const removed=run(false,d=>d.events.find(e=>e.id==='step-2').audience=['all','V']);
assert.ok(!removed.rows.includes('step-2'));
assert.doesNotMatch(removed.src,/踏水|00:01\.000/);
assert.doesNotMatch(removed.txt,/踏水/); n++;
const normal=run(true,clean);
assert.ok(normal.rows.includes('receipt'));
assert.match(normal.txt,/25:18/);n++;
for(const patch of [
  d=>d.clock.error_ms=[-100,100],
  d=>d.clock.error_ms=[0,1],
  d=>d.error_override={receipt:[1511900,1512100]},
  d=>d.events.find(e=>e.id==='receipt').error_ms=[-100,100],
  d=>d.events.find(e=>e.id==='receipt').audience=['all']
]){
  const r=run(true,patch);
  assert.ok(!r.rows.includes('receipt'));
  assert.doesNotMatch(r.src+r.txt,/敌方三骑向渡口移动|25:10|25:18|余 6 秒|收到三骑动向/);n++;
}
assert.deepEqual(run(false,clean).rows,sg.rows);
assert.deepEqual(run(true,clean).rows,normal.rows);
console.log('PASS',n);
JS
```

<a id="末见与时差"></a>

### 末见组号、停止跟随和跨零时差

本组反例最初在同一份原型上重现。U 撤去 step-2 的许可后仍有独立的可见位置，末见快照必须使用 U 在 1000 毫秒的组号 0。失视信号没有授权时，只能从镜头实际解除跟随得知跟随已停止。破口时刻为 1570 ± 15 秒时，以到场 1582 秒减去 [1555,1585]，结果为 [−3,27] 秒。区间含零，不能断言迟到。证据栏和 M05 弹层须一致。第十四轮增加 AI 的当时边界。26:22 时区间尚未结束，不给出破口比较。26:26 已过最迟可能时刻，再验原区间。其他赛后视图按原有比较题直接复算。

六布局各跑 8 种 SG 授权和进入组合、2 种 FG 破口时界，共 60 组。使用原型的视角投影、时间跳转、场景跟随、读屏状态赋值和差值显示代码。只在内存中替换绘制、音频及无关页面控件，场景格设为现见，捕获提交前的镜头状态和弹层。实图、浏览器操作与实际读屏体验另计。

```sh
node <<'JS'
const assert=require('node:assert/strict'), fs=require('node:fs'), vm=require('node:vm');
const app=fs.readFileSync('prototype/app.js','utf8'), scene=fs.readFileSync('prototype/scene.js','utf8');
const cut=(code,a,b)=>{const i=code.indexOf(a),j=code.indexOf(b,i+1);assert.ok(i>=0&&j>i);return code.slice(i,j)};
const body={dataset:{}}, dom={'#live':{textContent:''}};
const lens=vm.runInNewContext(`(()=>{
 ${cut(scene,'let state={}, handlers','function changed(')}
 function init(){field={isConnected:true,replaceChildren(){},querySelector(){} };legend=field}
 function redraw(){}
 function project(s){return {at:()=>({live:true}),roster:Object.entries(s.objects).map(([id,o])=>({...o,id}))}}
 ${cut(scene,'function finalVisiblePosition','window.ReplayScene=')}
 return {render,following,set(){cameras.A.follow='7#1'},last:()=>state.lastSeen['7#1'],centerA:()=>cameras.A.at};
})()`);
const code=app.slice(0,app.indexOf('function keepFocus('))+
  cut(app,'function render(forward','function select(')+cut(app,'function routeProof(','function locate(');
const run=vm.runInNewContext(code+`
 function modal(name,html){out+=name+html}
 function pause(){} function stats(){} function controls(){} function supplemental(){} function inspector(){} function timeline(){}
 let out='';
 return (sample,mode,patch,jump)=>{
   const file=sample==='SG'?world:cases,copy=JSON.parse(JSON.stringify(file));
   try{
     patch(file);reset++;
     state={sample,mode,observer:sample==='SG'?'U':'all',q:false,dual:true,selected:null,route:false};
     groups=eventGroups();
     if(sample==='SG'){
       const start=jump?1500:990;
       commitBoundary(start,prefixAt(start));render();
       if(!jump){scene.set();notify('正在跟随斥候');seek(1500,prefixAt(1500),true);}
       return [scene.last()?.prefix,prefixAt(1000),scene.following(),$('#live').textContent,scene.centerA()];
     }
     const t=jump?1586000:1582000;commitBoundary(t,prefixAt(t));view=project();
     out='';explain('breach');return [arrivalPanel(),out];
   }finally{
     for(const k of Object.keys(file))if(!Object.hasOwn(copy,k))delete file[k];
     Object.assign(file,copy);
   }
 };
})()`,{window:{ReplayScene:lens},document:{body,querySelector:key=>dom[key]??={}},matchMedia:()=>({matches:false})});
let n=0;
for(const mode of ['immersive','pro','data','tactical','ai','teaching']){
 for(const allowed of [false,true])for(const signal of [true,false])for(const jump of [false,true]){
   const [seen,local,follow,live,center]=run('SG',mode,w=>{
     if(!allowed)w.events.find(r=>r.id==='step-2').audience=['all','V'];
     if(!signal)w.signals=[];
   },jump);
   assert.equal(local,Number(allowed));assert.equal(seen,local);assert.equal(follow,null);
   if(!jump){
     assert.equal(String(center),'5.5,3.5');assert.doesNotMatch(live,/正在跟随/);
     assert.equal(live,signal?'失去视野':'已停止跟随');
   }
   n++;
 }
 for(const spread of [15000,0]){
   const patch=c=>{if(spread)c.events.find(r=>r.id==='breach').error_ms=[-spread,spread]};
   let parts=run('FG',mode,patch);
   if(mode==='ai' && spread){
     for(const s of parts)assert.doesNotMatch(s,/东门破口|[-−]3 至 27 秒|晚 12 秒|26:25/);
     parts=run('FG',mode,patch,true);
   }
   for(const s of parts){
     if(spread){assert.match(s,/[-−]3 至 27 秒/);assert.doesNotMatch(s,/晚 12 秒/)}
     else assert.match(s,/晚 12 秒/);
   }
   n++;
 }
}
console.log('PASS',n);
JS
```

<a id="记录与时界"></a>

### 记录位置、事实时界和受限收报

FG 的导航锚用于回查。期限、侦察观测、收报和通行状态分别核对所属时间。第八轮独审复现过事件标题与详情的期限互相矛盾，以及收报早于观测却仍提供提示。独立测试时仅改变一个时间条件，逐处核对同一输出。

- Q1 的观测区间全部早于获准收报时，年龄可为 1 至 3 秒，若其余条件成立，仍有 6 秒余量。跨过收报或截止、上下界无效时撤该消息和余量，保留独立可动、路线。
- 交接期限从 26:00 改成 26:23 至 26:25 后，事件表和证据显示实际范围。到场 26:22，早 1 至 3 秒。
- 路线、阻断或收报记录加 1 至 2 毫秒偏移，或者误差跨越定位点时，不得在该点判定当前状态。

在六种布局分别核 20 组，共 120 组。保留原始记录，只在内存中替换输入。

```sh
node <<'JS'
const assert=require('node:assert/strict');
const app=require('node:fs').readFileSync('prototype/app.js','utf8');
const code=app.slice(0,app.indexOf('function keepFocus('))+
  app.slice(app.indexOf('function explain('),app.indexOf('function locate('))+
  app.slice(app.indexOf('function textVersion('),app.indexOf('function more('));
const run=require('node:vm').runInNewContext(code+`
 let out='';
 function modal(name,html){out=name+html}
 return (mode,observer,q,id,patch,ms)=>{
   const file=JSON.parse(JSON.stringify(cases));
   try{
     const e=record(id);Object.assign(e,patch);
     state={sample:'FG',observer,mode,q,route:true,dual:true,selected:null};
     groups=eventGroups();const t=ms??e.at_ms;commitBoundary(t,prefixAt(t));view=project();
     out='';textVersion();const text=out;
     out='';if(id==='plan'&&has('arrive'))explain('plan');
     const plain=s=>s.replace(/<[^>]+>/g,' ');
     return {events:groups.flatMap(g=>g.events.map(e=>e.id)),
       content:plain([caption(),evidence(),eventPanel(),routeCopy(),text,view.routeNote].join(' ')),
       signal:view.blocked,tip:departureHint(),detail:plain(out)};
   }finally{Object.assign(cases,file)}
 };
})()`,{window:{},document:{querySelector:()=>null},matchMedia:()=>({matches:false})});
let n=0;
for(const mode of ['immersive','pro','data','tactical','ai','teaching']){
 for(const patch of [{observed_error_ms:[3000,3000]},{observed_error_ms:[-1000,2001]},
   {observed_error_override:[1507000,1513000]},{observed_error_ms:[4000,-1]}]){
   const r=run(mode,'U',true,'receipt',patch);
   assert.ok(!r.events.includes('receipt') && r.events.includes('ready') && r.events.includes('route'));
   assert.doesNotMatch(r.content+r.tip,/敌方三骑向渡口移动|收到三骑动向|25:10|余 6 秒|25:18/);n++;
 }
 const safe=run(mode,'U',true,'receipt',{observed_error_ms:[-1000,1000]});
 assert.ok(safe.events.includes('receipt'));assert.match(safe.content,/1 至 3 秒/);
 assert.doesNotMatch(safe.content,/观测于 25:10/);assert.match(safe.tip,/余 6 秒/);n++;
 for(const seat of ['U','all']){
   const obs=run(mode,seat,false,'receipt',{observed_error_ms:[-1000,500]},1534000);
   assert.doesNotMatch(obs.content,/观测于 25:10/);n++;
   for(const t of [1488000,1582000]){
     const plan=run(mode,seat,false,'plan',{due_error_ms:[23000,25000]},t);
     assert.doesNotMatch(plan.content,/约定 26:00|四骑在 26:00/);
     assert.match(plan.content,/26:23|1583/);
     if(t===1582000)assert.match(plan.detail,/早 1 至 3 秒/);n++;
   }
 }
 for(const [seat,id] of [['U','route'],['all','route'],['all','block'],['U','confirm']]){
   for(const error_ms of [[1,2],[-10000,15000]]){
     const r=run(mode,seat,false,id,{error_ms});
     assert.ok(!['open','blocked','reported'].includes(r.signal));
     assert.doesNotMatch(r.content,/此刻可通|此刻渡口近路阻断|25:12 · 通行|25:36 收报 · 近路已阻断/);n++;
   }
 }
 const normal=run(mode,'U',true,'receipt',{});
 assert.match(normal.content,/25:10/);assert.match(normal.tip,/余 6 秒/);n++;
}
console.log('PASS',n);
JS
```

<a id="独立依据"></a>

### 消息送达和世界状态各自取证

25:36 的确认消息与 25:34 开始的渡口阻断是两个判断。改变消息的时界或撤掉区间证明，分别检查玩家与全图视角。拥有 E07 连续证明的全图仍能确认阻断，不能因收报证据不确定就在同屏宣称通行待核。玩家只凭消息无法确证持续阻断。另核签发时间失效而交接期限仍有记录的情形，赛后保留给定期限并说明无法完成比较。AI 当时视图无法证明已经签发时，必须撤下该计划的比较和详情。六种布局各两席，每席八组收报与区间、两组签发时界，共 120 组。

```sh
node <<'JS'
const assert=require('node:assert/strict');
const js=require('node:fs').readFileSync('prototype/app.js','utf8');
const code=js.slice(0,js.indexOf('function keepFocus('))+
  js.slice(js.indexOf('function explain('),js.indexOf('function locate('))+
  js.slice(js.indexOf('function textVersion('),js.indexOf('function more('));
const run=require('node:vm').runInNewContext(code+`
 let out;
 function modal(name,html){out=html}
 return (mode,observer,receipt,interval,plan)=>{
  const copy=JSON.parse(JSON.stringify(cases));
  try{
   if(receipt)record('confirm').error_ms=receipt;
   if(!interval)cases.coverage.intervals=cases.coverage.intervals.filter(r=>r.start!=='block');
   if(plan)record('plan').error_ms=plan;
   state={sample:'FG',observer,mode,q:false,route:true,dual:true};
   groups=eventGroups();commitBoundary(plan?1582000:1536000,1);view=project();
   out='';textVersion();const text=out;out='';if(plan)explain('plan');
   return {signal:view.blocked,note:view.routeNote,current:ferryFact('confirm'),
     body:(text+evidence()).replace(/<[^>]+>/g,' '),detail:out.replace(/<[^>]+>/g,' ')};
  }finally{Object.assign(cases,copy)}
 };
})()`,{window:{},document:{querySelector:()=>null},matchMedia:()=>({matches:false})});
let n=0;
for(const mode of ['immersive','pro','data','tactical','ai','teaching']){
 for(const seat of ['all','U']){
  for(const cert of [true,false]){
   for(const receipt of [[1,2],[-100,100],[2,1],null]){
    const r=run(mode,seat,receipt,cert,null);
    if(seat==='all'&&cert){
     assert.equal(r.signal,'blocked');assert.match(r.note,/阻断/);
     assert.match(r.body,/至此刻持续/);assert.doesNotMatch(r.body,/当前通行待核/);
    }else{
     assert.doesNotMatch(r.body+r.note,/至此刻持续/);
     if(receipt)assert.equal(r.signal,'unknown');
    }
    if(receipt)assert.doesNotMatch(r.current,/A 收到确认/);
    n++;
   }
  }
  for(const plan of [[2,1],[null,0]]){
   const r=run(mode,seat,null,true,plan);
   if(mode==='ai'){
    assert.equal(r.detail,'');assert.doesNotMatch(r.body,/晚 22 秒|计划交接/);
   }else{assert.match(r.detail,/26:00/);assert.match(r.detail,/未知|未核/)}
   assert.doesNotMatch(r.detail,/晚 22 秒/);n++;
  }
 }
}
console.log('PASS',n);
JS
```

<a id="编队与消息"></a>

### 编队、行动与独立报告

F1 是封闭的教学摘录。原题的骑兵称谓限于获准的原编队成员，不能依据编号的字母推断兵种，也不能将整队事件扩展为逐人到场证据。对每个席位先核同版编队表及许可，再核可读事件。名单缺失、未授权、异版或无效时只用记录别名，不显示人数、成员或兵种。将已知成员缩至两名时，人数相应改变。独立观测和收报本身含有的“三骑”仍可引用，不从对方编队表补证。

六布局分别核三种观看条件，每种八个缺证或无效变体、一次缩编及一次恢复。另核每种布局六处历史入口和两组分遣队变化。共 228 组。范围限于固定样例，不代表支持任意部队和真实授权。

```sh
node <<'JS'
const assert=require('node:assert/strict');
const js=require('node:fs').readFileSync('prototype/app.js','utf8');
const code=js.slice(0,js.indexOf('function keepFocus('))+
  js.slice(js.indexOf('function textVersion('),js.indexOf('function more('));
const run=require('node:vm').runInNewContext(code+`
 let out;
 function modal(name,html){out=html}
 return (mode,observer,q,point,patch)=>{
  const copy=JSON.parse(JSON.stringify(cases));
  try{
   patch(cases);
   state={sample:'FG',observer,mode,q,dual:false,selected:q?null:'reserve',route:false};
   groups=eventGroups();commitBoundary(point,prefixAt(point));view=project();
   out='';textVersion();
   const plain=s=>s.replace(/<[^>]+>/g,' ');
   return {text:plain([caption(),evidence(),selection(),eventPanel(),out].join(' ')),
      head:caption(),line:plain(ferryFact(point===1496000?'split':q?'ready':'arrive')),
      view:JSON.stringify(view)};
  }finally{Object.assign(cases,copy)}
 };
})()`,{window:{},document:{querySelector:()=>null},matchMedia:()=>({matches:false})});
let n=0;
const modes=['immersive','pro','data','tactical','ai','teaching'];
const keep=()=>{};
const changed=[
 c=>{delete c.groups.reserve},c=>{delete c.groups},c=>c.groups.reserve=[],
 c=>c.groups.reserve=['a9','a9','a10','a12'],c=>c.groups.reserve=['a9','b5'],
 c=>c.groups.facts='F2',c=>c.groups.audience=[]
];
for(const mode of modes){
 for(const [seat,q] of [['U',true],['U',false],['all',false]]){
  const t=q?1512000:1582000;
  for(const patch of [...changed,c=>c.groups.audience=[seat==='all'?'U':'all']]){
   const r=run(mode,seat,q,t,patch);
   assert.doesNotMatch(r.text,/四骑|两骑|二骑|一骑|a9|a10/);
   assert.match(r.line,q?/可动/:/到场|抵达/);
   assert.doesNotMatch(r.view,/a9|a10|a11|a12/);
   if(q)assert.match(r.text,/敌方三骑向渡口移动/);n++;
  }
  const two=run(mode,seat,q,t,c=>c.groups.reserve=['a12','a9']);
  assert.match(two.line,/两骑|二骑/);assert.doesNotMatch(two.text,/四骑/);n++;
  const full=run(mode,seat,q,t,keep);assert.match(full.line,/四骑/);n++;
 }
 for(const t of [1488000,1512000,1534000,1540000,1582000,1680000]){
   const r=run(mode,'all',false,t,c=>c.groups.audience=[]);
   assert.doesNotMatch(r.text,/四骑/);n++;
 }
 const one=run(mode,'all',false,1496000,c=>c.groups.detachment=['b6']);
 assert.match(one.line,/一骑/);assert.doesNotMatch(one.head,/三骑/);n++;
 const none=run(mode,'all',false,1496000,c=>{delete c.groups.detachment});
 assert.doesNotMatch(none.line+none.head,/三骑/);n++;
}
console.log('PASS',n);
JS
```

<a id="时钟来源"></a>

### 时钟与校正来源

F1 的导航锚、时钟和校正表各自携带不同的信息。用以下两条观测核查每一环的版本与读权限。各次替换仅在内存生效。

- 26:22 到场，对照原计划 26:00 晚 22 秒。若读者有权使用同版校正，期限变成 26:23 至 26:25，结论相应改为早 1 至 3 秒。错版或限权时撤去派生差值，不退回未经证明的名义期限。仍可用的导航锚独立保留。AI 当时依据要求事实本身的上界可证。主时钟不成立时不提供当时的比较详情。
- Q1 获准的观测校正为 25:09 至 25:11，全部早于 25:12。失去该项依据时撤观测推算和出发余量。若仅失去计划期限校正，题目独立提供的 26:00 不受影响。

六种布局分别核 U、全图和 U 的单题。每种条件下核一次获准、八个位置各两种拒绝、一次无关校正隔离和一次恢复，共 342 组。范围数组的附加属性仅用于内存边界测试，不作为 JSON 交换字段。

```sh
node <<'JS'
const assert=require('node:assert/strict');
const js=require('node:fs').readFileSync('prototype/app.js','utf8');
const code=js.slice(0,js.indexOf('function keepFocus('))+
  js.slice(js.indexOf('function explain('),js.indexOf('function locate('))+js.slice(js.indexOf('function textVersion('),js.indexOf('function more('));
const run=require('node:vm').runInNewContext(code+`
 let out;
 function modal(name,html){out=html}
 return (mode,observer,q,point,patch)=>{
  const copy=JSON.parse(JSON.stringify(cases));
  try{
   patch(cases);
   state={sample:'FG',observer,mode,q,dual:false,selected:q?null:'reserve',route:false};
   groups=eventGroups();commitBoundary(point,prefixAt(point));view=project();
   out='';textVersion();
   const transcript=out;out=''; if(!q)explain('plan'); const plain=s=>s.replace(/<[^>]+>/g,' ');
   return {text:plain([caption(),evidence(),selection(),eventPanel(),transcript,out,departureHint()].join(' ')),
      proof:plain(out),hint:departureHint(),head:caption(),line:plain(ferryFact(point===1496000?'split':q?'ready':'arrive')),
      view:JSON.stringify(view)};
  }finally{for(const k of Object.keys(cases))if(!Object.hasOwn(copy,k))delete cases[k];Object.assign(cases,copy)}
 };
})()`,{window:{},document:{querySelector:()=>null},matchMedia:()=>({matches:false})});
let n=0;
const adjust=c=>{
 c.clock.due_error_override={plan:[1583000,1585000]};
 c.clock.observed_error_override={receipt:[1509000,1511000]};
};
for(const mode of ['pro','immersive','data','tactical','ai','teaching']){
 for(const [seat,q] of [['U',false],['all',false],['U',true]]){
  const other=seat==='all'?'U':'all',point=q?1512000:1582000;
  const check=patch=>run(mode,seat,q,point,patch);
  const key=q?'observed_error_override':'due_error_override',id=q?'receipt':'plan';
  const good=check(c=>{adjust(c);c.clock.facts='F1';c.clock.audience=[seat]});
  if(q){
   assert.match(good.text,/25:09 至 25:11/);assert.match(good.hint,/余 6 秒/);
  }else assert.match(good.proof,/早 1 至 3 秒/);
  n++;
  for(const loc of ['clock','error','origin','table','range','outer','outerRange','rowRange']){
   for(const reject of [{facts:'F2'},{audience:[other]}]){
    const r=check(c=>{
     adjust(c);
     const clock=c.clock,table=clock[key],range=table[id];
     if(loc.startsWith('outer')){c[key]=table;delete clock[key]}
     if(loc==='rowRange'){
      c.events.find(e=>e.id===id)[key]=range;delete clock[key];
     }
     Object.assign(({clock,error:clock.error_ms,origin:clock.origin,table,range,
       outer:table,outerRange:range,rowRange:range})[loc],reject);
    });
    if(q){
     assert.doesNotMatch(r.text,/25:09|25:11|观测于 25:10|余 6 秒/);
     assert.equal(r.hint,'');
    }else{
     assert.doesNotMatch(r.text,/早 1 至 3 秒|26:23|26:25|晚 22 秒/);
     if(mode==='ai' && ['clock','error','origin'].includes(loc))assert.equal(r.proof,'');
     else assert.match(r.proof,/未知|无法相减/);
    }
    n++;
   }
  }
  const isolated=check(c=>{
   adjust(c);
   c.clock[q?'due_error_override':'observed_error_override'].audience=[other];
  });
  assert.match(q?isolated.hint:isolated.proof,q?/余 6 秒/:/早 1 至 3 秒/);n++;
  const base=check(()=>{});
  assert.match(q?base.text:base.proof,q?/观测于 25:10/:/晚 22 秒/);n++;
 }
}
console.log('PASS',n);
JS
```

<a id="独立失视提示"></a>

### 独立失视提示及媒体重传

失去视野由可读状态决定。能否明确播报失视还取决于同版独立信号。信号失效后，U 仍要在 1,500 毫秒看到工坊、库存及 1,000 毫秒的末见，不能看到斥候当前位置。2,100 毫秒仍应到达生产第三组。V 和全图不消费 U 的提示。

先排除异版、异钟、不同地图和无权记录。同版显式补上来源的同文重传只算一次。同键异文隔离相应提示。媒体按同样的规则核对可读载荷。此处不删改必需的状态变化或基帧。六布局各取十九种信号输入和四个落点，另核三席各五种媒体变化的两种到达顺序，共 486 组。

```sh
node <<'JS'
const assert=require('node:assert/strict');
const js=require('node:fs').readFileSync('prototype/app.js','utf8');
const code=js.slice(0,js.indexOf('function keepFocus('));
const run=require('node:vm').runInNewContext(code+`
 const signals=world.signals,media=world.media;
 return (mode,observer,point,patch,audio=m=>m)=>{
  try{
   world.signals=patch(JSON.parse(JSON.stringify(signals)));
   world.media=audio(JSON.parse(JSON.stringify(media)));
   state={sample:'SG',observer,mode,q:false,dual:true,selected:null,route:false};
   groups=eventGroups();commitBoundary(point,prefixAt(point));view=project();
   return {denied:view.denied,lost:!!groupFor('lost'),position:view.objects?.['2#1']?.xy,
    seen:view.lastSeen?.['7#1']?.prefix,visible:!!view.objects?.['7#1'],prefix:state.prefix,
    cues:submissions.get(groups).media.map(m=>m.id),wood:view.players?.A?.resources?.wood};
  }finally{world.signals=signals;world.media=media}
 };
})()`,{window:{},document:{querySelector:()=>null},matchMedia:()=>({matches:false})});
let n=0;
const variants=[
 [s=>s,true],[s=>[],false],[s=>undefined,false],
 [s=>[...s,...s],true],[s=>[...s,{...s[0],facts:'S1'}],true],
 [s=>[...s,{...s[0],subject:'2#1'}],false],
 [s=>[{...s[0],at_ms:1501}],false]
];
for(const foreign of [{facts:'S2'},{clock:{time_ms:5}},{audience:['all']},{map:'ferry'}]){
 variants.push([s=>[{...s[0],...foreign}],false],
   [s=>[...s,{...s[0],...foreign}],true],
   [s=>[{...s[0],...foreign},...s],true]);
}
for(const mode of ['pro','immersive','data','tactical','ai','teaching']){
 for(const [patch,lost] of variants){
  for(const t of [1500,2100]){
   const x=run(mode,'U',t,patch);
   assert.equal(x.denied,false);assert.equal(x.lost,lost);
   assert.equal(x.prefix,t===1500?Number(lost):3);
   assert.equal(x.position.join(','),'2.5,2.5');
   assert.equal(x.seen,1);assert.equal(x.visible,false);
   assert.equal(x.wood,t===1500?120:90);n++;
  }
  for(const seat of ['all','V']){
   const x=run(mode,seat,1500,patch);
   assert.equal(x.denied,false);assert.equal(x.lost,false);assert.equal(x.visible,true);n++;
  }
 }
}
for(const seat of ['U','V','all']){
 const total=seat==='all'?4:seat==='U'?2:3;
 for(const [extra,keep] of [[{facts:'S1'},true],[{facts:'S2'},true],[{caption:'冲突'},false],
   [{audience:[],caption:'未授权'},true],[{clock:{time_ms:5},caption:'异钟'},true]]){
  for(const first of [true,false]){
   const x=run('pro',seat,1500,s=>s,m=>{
    const copy={...m[0],...extra};
    return first?[copy,...m]:[...m,copy];
   });
   assert.equal(x.denied,false);assert.equal(x.cues.includes('m-step'),keep);
   assert.equal(x.cues.length,total-Number(!keep));n++;
  }
 }
}
console.log('PASS',n);
JS
```

<a id="来源继承"></a>

### 同一来源的短键与显式声明

依据 [状态与顺序](../state.md)，事件的来源可继承所在材料。若原文的来源隐含为 F1，重传时写明 F1 不改变事实。下令和两份到场比较应保留。状态帧和连续事件同理。只在核实有效来源后比较内容。不同来源的行不能参与同版去重，若失去唯一必需行仍拒显。内容变化时隔离冲突，不能把近路和外路、两个不同坐标当成同文。

FG 六个布局、两席各把 7 种来源及 1 个真实冲突分别插到前后两端，共 192 次。SG 三席各核事件与帧，每种 6 份来源和 1 个冲突分别置于前后，另核一次错版取代必需原行，共 90 次。每一组均从未修改的合成材料独立构造。

```sh
node <<'JS'
const assert=require('node:assert/strict');
const js=require('node:fs').readFileSync('prototype/app.js','utf8');
const code=js.slice(0,js.indexOf('function keepFocus('))+
  js.slice(js.indexOf('function explain('),js.indexOf('function locate('))+js.slice(js.indexOf('function textVersion('),js.indexOf('function more('));
const run=require('node:vm').runInNewContext(code+`
 let out;
 function modal(name,html){out=html}
 return (mode,observer,q,point,patch)=>{
  const copy=JSON.parse(JSON.stringify(cases));
  try{
   patch(cases);
   state={sample:'FG',observer,mode,q,dual:false,selected:q?null:'reserve',route:false};
   groups=eventGroups();commitBoundary(point,prefixAt(point));view=project();
   out='';textVersion();
   const transcript=out;out=''; if(!q)explain('plan'); const plain=s=>s.replace(/<[^>]+>/g,' ');
   return {text:plain([caption(),evidence(),selection(),eventPanel(),transcript,out,departureHint()].join(' ')),
      proof:plain(out),hint:departureHint(),idx:prefixAt(1540000),head:caption(),line:plain(ferryFact(point===1496000?'split':q?'ready':'arrive')),
      view:JSON.stringify(view)};
  }finally{Object.assign(cases,copy)}
 };
})()`,{window:{},document:{querySelector:()=>null},matchMedia:()=>({matches:false})});
const simulation=require('node:vm').runInNewContext(code+`
 return (observer,key,patch)=>{
  const source=world[key];
  try{
   const copy=JSON.parse(JSON.stringify(source));
   const at=key==='events'?copy.findIndex(x=>x.id==='step-2'):copy.findIndex(x=>x.at_ms===1000);
   patch(copy,at,fieldTime);
   world[key]=copy;state={sample:'SG',observer,mode:'pro',q:false,dual:true};
   groups=eventGroups();commitBoundary(2100,prefixAt(2100));view=project();
   return JSON.stringify([view,groups]);
  }finally{world[key]=source}
 };
})()`,{window:{},document:{querySelector:()=>null},matchMedia:()=>({matches:false})});
let n=0;
const noop=()=>{};
const mix=(rows,copy,front)=>front?rows.unshift(copy):rows.push(copy);
for(const seat of ['all','U']){
 for(const mode of ['pro','immersive','data','tactical','ai','teaching']){
  const read=patch=>run(mode,seat,false,1582000,patch);
  const ref=read(noop);assert.equal(ref.idx,3);assert.match(ref.proof,/晚 22 秒/);
  for(const front of [true,false]){
   for(const meta of [{facts:'F1'},{source:'ferry'},{map:'ferry-relations'},{edition:'008-r1/A'},
       {match:'FG-01',build:'G1',rules:'G1',revision:1},'clock',{facts:'F2',route:'short'}]){
    const got=read(c=>{
     const e=c.events.find(x=>x.id==='order');
     mix(c.events,{...e,...(meta==='clock'?{clock:{...c.clock}}:meta)},front);
    });
    assert.deepEqual(got,ref);n++;
   }
   const dispute=read(c=>{
    const e=c.events.find(x=>x.id==='order');
    mix(c.events,{...e,facts:'F1',route:'short'},front);
   });
   assert.equal(dispute.idx,0);assert.doesNotMatch(dispute.text,/晚 22 秒/);n++;
  }
 }
}
for(const seat of ['all','U','V'])for(const key of ['events','frames']){
 const ref=simulation(seat,key,noop);assert.equal(JSON.parse(ref)[0].denied,false);
 for(const front of [true,false]){
  for(const meta of [{facts:'S1'},{source:'studio'},{map:'marsh'},
    {match:'SG-02',rules:'D1',build:'demo-1',revision:1},'clock',{facts:'S2'}]){
   const got=simulation(seat,key,(a,i,t)=>mix(a,{...a[i],...(meta==='clock'?{clock:{...t}}:meta)},front));
   assert.equal(got===ref,true,key+' '+JSON.stringify(meta));n++;
  }
  const conflict=simulation(seat,key,(a,i)=>{
   const e=JSON.parse(JSON.stringify(a[i]));e.facts='S1';
   if(key==='events')e.set['objects.7#1.xy']=[4.5,3.5];
   else e.objects['7#1'].xy=[4.5,3.5];
   mix(a,e,front);
  });
  assert.equal(JSON.parse(conflict)[0].denied,true);n++;
 }
 const missing=simulation(seat,key,(a,i)=>{a[i].facts='S2'});
 assert.equal(JSON.parse(missing)[0].denied,true);n++;
}
console.log('PASS',n);
JS
```

<a id="帧内来源"></a>

### 帧内对象与视野的来源继承

上项覆盖帧本身。再核对帧内允许带来源的工坊、斥候、视野集合、U 视野与 V 视野。在 1 秒帧内明确写出同版来源，既可单独作为原帧，也可随重复帧在前后投递。2,100 毫秒的生产状态和本席事件组应与原包一致。对必需行和本席声明，错版、无权或异钟不能当作同文。只覆盖样例允许声明的位置，不忽略权限、业务字段及未知字段。

三个席位各验五处、六种来源和三种投递方式，共 270 次。同一必需内容只剩不可用声明时另验 33 次，共 303 次。

```sh
node <<'JS'
const assert=require('node:assert/strict');
const js=require('node:fs').readFileSync('prototype/app.js','utf8');
const code=js.slice(0,js.indexOf('function keepFocus('));
const simulation=require('node:vm').runInNewContext(code+`
 return (observer,key,patch)=>{
  const source=world[key];
  try{
   const copy=JSON.parse(JSON.stringify(source));
   const at=key==='events'?copy.findIndex(x=>x.id==='step-2'):copy.findIndex(x=>x.at_ms===1000);
   patch(copy,at,fieldTime);
   world[key]=copy;state={sample:'SG',observer,mode:'pro',q:false,dual:true};
   groups=eventGroups();commitBoundary(2100,prefixAt(2100));view=project();
   return JSON.stringify([view,groups]);
  }finally{world[key]=source}
 };
})()`,{window:{},document:{querySelector:()=>null},matchMedia:()=>({matches:false})});
const pick=[f=>f.objects['2#1'],f=>f.objects['7#1'],f=>f.views,f=>f.views.U,f=>f.views.V];
const sources=[{facts:'S1'},{match:'SG-02'},{map:'marsh'},{source:'studio'},{rules:'D1',revision:1,build:'demo-1'},'clock'];
let n=0;
for(const seat of ['U','V','all']){
 const project=patch=>simulation(seat,'frames',patch);
 const ref=project(()=>{});
 for(const part of pick)for(const meta of sources){
  for(const write of ['one','head','tail']){
   const got=project((a,i,t)=>{
    const f=JSON.parse(JSON.stringify(a[i]));
    Object.assign(part(f),meta==='clock'?{clock:{...t}}:meta);
    if(write==='one')a[i]=f;else if(write==='head')a.unshift(f);else a.push(f);
   });
   assert.equal(got===ref,true,seat+' '+write+' '+JSON.stringify(meta));n++;
  }
 }
 for(const part of [pick[0],pick[1],pick[2],...(seat==='all'?[]:[f=>f.views[seat]])]){
  for(const bad of [{facts:'S2'},{audience:[]},{clock:{time_ms:5}}]){
   const got=project((a,i)=>Object.assign(part(a[i]),bad));
   assert.equal(JSON.parse(got)[0].denied,true);n++;
  }
 }
}
console.log('PASS',n);
JS
```

<a id="时钟校正表继承"></a>

### 事件时钟与主时钟的校正来源

当行内声明了主时钟的副本，需检查校正表上的显式同源声明是否改变时钟等价性。两种错误都要测。误排除唯一可用的计划会丢掉已证的到场比较。误排除相反路线的有效下令则会掩盖真实冲突，产生本应撤回的到场比较。

六个布局、两席、主时钟或事件时钟单端声明、插入表首或表尾、五种来源及许可变化、同文或异文，共 480 组。另对唯一计划分别验证三种校正表的声明方向，共 72 组。来源不同或授权不同仍不得合并。另见[时界与权限](#时钟来源)。

```sh
node <<'JS'
const assert=require('node:assert/strict');
const js=require('node:fs').readFileSync('prototype/app.js','utf8');
const code=js.slice(0,js.indexOf('function keepFocus('))+
  js.slice(js.indexOf('function explain('),js.indexOf('function locate('))+js.slice(js.indexOf('function textVersion('),js.indexOf('function more('));
const run=require('node:vm').runInNewContext(code+`
 let out;
 function modal(name,html){out=html}
 return (mode,observer,q,point,patch)=>{
  const copy=JSON.parse(JSON.stringify(cases));
  try{
   patch(cases);
   state={sample:'FG',observer,mode,q,dual:false,selected:q?null:'reserve',route:false};
   groups=eventGroups();commitBoundary(point,prefixAt(point));view=project();
   out='';textVersion();
   const transcript=out;out=''; if(!q)explain('plan'); const plain=s=>s.replace(/<[^>]+>/g,' ');
   return {text:plain([caption(),evidence(),selection(),eventPanel(),transcript,out,departureHint()].join(' ')),
      proof:plain(out),hint:departureHint(),idx:prefixAt(1540000),head:caption(),line:plain(ferryFact(point===1496000?'split':q?'ready':'arrive')),
      view:JSON.stringify(view)};
  }finally{Object.assign(cases,copy)}
 };
})()`,{window:{},document:{querySelector:()=>null},matchMedia:()=>({matches:false})});
let n=0;
for(const mode of ['pro','immersive','data','tactical','ai','teaching']){
 for(const seat of ['U','all'])for(const side of ['parent','child'])for(const front of [false,true]){
  for(const [meta,used] of [[{facts:'F1'},true],[{source:'ferry'},true],[{map:'ferry-relations'},true],
    [{facts:'F2'},false],[{audience:[]},false]]){
   for(const conflict of [true,false]){
    const result=run(mode,seat,false,1582000,c=>{
     c.clock.due_error_override={plan:[1583000,1585000]};
     const order=c.events.find(e=>e.id==='order');
     const copy={...order,clock:JSON.parse(JSON.stringify(c.clock))};
     if(conflict)copy.route='short';
     Object.assign((side==='child'?copy:c).clock.due_error_override,meta);
     if(front)c.events.unshift(copy);else c.events.push(copy);
    });
    if(conflict && used){
     assert.equal(result.idx,0);
     assert.doesNotMatch(result.text,/早 1 至 3 秒|晚 22 秒/);
    }else{
     assert.equal(result.idx,3);
     if(side==='parent' && !used)assert.match(result.proof,/未知/);
     else assert.match(result.proof,/早 1 至 3 秒/);
    }
    n++;
   }
  }
 }
}
for(const mode of ['pro','immersive','data','tactical','ai','teaching']){
 for(const seat of ['U','all'])for(const side of ['parent','child']){
  for(const table of ['error_override','due_error_override','observed_error_override']){
   const got=run(mode,seat,false,1582000,c=>{
    c.clock.due_error_override={plan:[1583000,1585000]};
    c.clock.error_override={arrive:[1582000,1582000]};
    c.clock.observed_error_override={receipt:[1509000,1511000]};
    const plan=c.events.find(e=>e.id==='plan');
    plan.clock=JSON.parse(JSON.stringify(c.clock));
    (side==='parent'?c.clock:plan.clock)[table].facts='F1';
   });
   assert.match(got.proof,/早 1 至 3 秒/);n++;
  }
 }
}
console.log('PASS',n);
JS
```

<a id="换席重入"></a>

### 换席回程与主动定位分别验算

按[换视角约定](../engine.md)，每次换席以供方确认的原边界为上界，再依目标席的许可和重编号确定可见画面。供方内部保留定位凭据，不向目标席暴露原序号。相同材料、授权和入口凭据的重复映射必须一致。

- 有获准组时，组号 0 表示这些组之前。各正组号对应获准组的实际边界。例如 U 无受理提示，2,100 毫秒第 1 组只到下令，120 木、空队列。V 无实启提示，1,750 毫秒第 2 组只到受理，朝向 90°。
- 目标席该毫秒无组时，本席组号为 0。换席重建不能越过原边界。未移动时直接返回或经过第三席再返回，均恢复原组。另行主动按时间重新定位才可取该毫秒末已证的本席状态。独立的失视、末见和授权仍单独核实。第 17 轮旧测试把无组换席等同于主动按时间重新定位。若工坊恰好可见，这会在受理时提前显示生产。第 18 轮起同时检查承接边界与主动重入，另用下文交叉视野的实际行动验证。

六布局各验 U、V 两席。两个三组时刻各遍历八种提示撤回组合和四个来源前缀，另外十处单组时刻各验两种授权和两个前缀。共 1,248 组。每次比较直接重入、换席、经第三席返回的状态、字幕、证据、事件列表和选择信息，并核未移动回程。

```sh
node <<'JS'
const assert=require('node:assert/strict');
const js=require('node:fs').readFileSync('prototype/app.js','utf8');
const code=js.slice(0,js.indexOf('function keepFocus('));
const run=require('node:vm').runInNewContext(code+`
 const events=JSON.stringify(world.events);
 return (mode,observer,point,mask,source)=>{
  world.events=JSON.parse(events);
  for(const e of world.events)
   if(e.at_ms===point && mask&(1<<(e.prefix-1)))e.audience=e.audience.filter(a=>a!==observer);
  state={sample:'SG',observer:'all',mode,q:false,dual:true,selected:null,route:false};
  groups=eventGroups();commitBoundary(point,source);
  const snapshot=()=>{
   view=project();
   return JSON.stringify({view,caption:caption(),evidence:evidence(),events:eventPanel(),selection:selection()});
  };
  const change=seat=>{state.observer=seat;reprojectBoundary();return snapshot()};
  const all=snapshot(),first=change(observer),prefix=state.prefix;
  const local=groups.filter(g=>g.at_ms===point);
  const limited=state.readPrefix, expected=local.length?(local.filter(g=>g.source<=source).at(-1)?.source??0):source;
  const full=Math.max(...world.events.filter(e=>e.at_ms===point).map(e=>e.prefix));
  const returned=change('all');change(observer);
  const other=observer==='U'?'V':'U';change(other);
  const indirect=change(observer);
  commitBoundary(point+1,0);snapshot();
  commitBoundary(point,prefix);const again=snapshot();
  const direct=JSON.parse(again).view;
  return {all,first,returned,indirect,again,prefix,limited,expected,full,local:local.length,direct:state.readPrefix,wood:direct.players.A?.resources.wood,
   heading:direct.objects['7#1']?.heading_deg,shop:direct.objects['2#1']?.queue?.[0]?.state};
 };
})()`,{window:{},document:{querySelector:()=>null},matchMedia:()=>({matches:false})});
let n=0;
const check=(mode,seat,time,mask,source)=>{
 const r=run(mode,seat,time,mask,source);
 const tag=[mode,seat,time,mask,source,r.prefix].join('/');
 assert.equal(r.limited,r.expected,tag+' bounded');
 assert.equal(r.direct,r.local?r.expected:r.full,tag+' time');
 if(r.local || source===r.full)assert.ok(r.first===r.again,tag+' direct');
 assert.ok(r.first===r.indirect,tag+' via');
 assert.ok(r.all===r.returned,tag+' return');
 if(time===2100 && seat==='U' && mask===2 && source===2){
  assert.equal(r.prefix,1);assert.equal(r.wood,120);assert.equal(r.shop,undefined);
 }
 if(time===1750 && seat==='V' && mask===4 && source===3){
  assert.equal(r.prefix,2);assert.equal(r.heading,90);
 }
 n++;
};
for(const mode of ['pro','immersive','data','tactical','ai','teaching']){
 for(const seat of ['U','V']){
  for(const time of [1750,2100])for(let mask=0;mask<8;mask++)
   for(let source=0;source<=3;source++)check(mode,seat,time,mask,source);
  for(const time of [400,500,900,1000,1450,1500,2000,2400,2500,2650])
   for(const mask of [0,1])for(const source of [0,1])check(mode,seat,time,mask,source);
 }
}
console.log('PASS',n);
JS
```

<a id="因果与当时依据"></a>

### 行动的因果顺序、当时依据与媒体授权

第十三轮的三个首差均须在原处重验。即使到场和实启记录可各自定位，互相矛盾的下令、受理、实启时界不能用来证明行军耗时。保留独立到场与有效计划能证明的交接差。媒体缺失、冲突、异版或无权时，已获准移动仍可查，不能把原始声音提示当作事件标题。

根据[当时与赛后](../analysis.md)的分界，26:22 的 AI 当时依据排除实际落在 26:23 的破口，也排除可能跨过当前时刻的区间。未来的交接期限只要已签发、可知，仍能作为当时的计划。等到 26:26 及有权查看后窗的赛后核卷视角，须能查回有据的比较。跨零断言分开验证，禁止将未来资料并入当时依据。

六布局下的两席、三种校正位置、四个逆序和一次同序恢复共 180 次。媒体三席七种输入共 126 次。破口两种时界、三种校正位置、三个阅读条件共 18 次。合计 324 次。

```sh
node <<'JS'
const assert=require('node:assert/strict');
const js=require('node:fs').readFileSync('prototype/app.js','utf8');
const code=js.slice(0,js.indexOf('function keepFocus('))+
  js.slice(js.indexOf('function explain('),js.indexOf('function locate('))+js.slice(js.indexOf('function source()'),js.indexOf('function more('));
const run=require('node:vm').runInNewContext(code+`
 let out;
 function modal(name,html){out+=name+html}
 return (sample,mode,observer,point,patch)=>{
  const file=sample==='SG'?world:cases,copy=JSON.parse(JSON.stringify(file));
  try{
   patch(file);
   state={sample,observer,mode,q:false,dual:false,selected:null,route:false};
   groups=eventGroups();commitBoundary(point,prefixAt(point));view=project();
   const plain=s=>s.replace(/<[^>]+>/g,' ');
   out='';textVersion();source();
   const body=plain([caption(),evidence(),selection(),out].join(' '));
   out='';if(sample==='FG')explain('breach');
   return {body,detail:plain(out),events:plain(eventPanel()),prefix:state.prefix,
     line:sample==='SG'?label('step-2'):plain(ferryFact('arrive'))};
  }finally{for(const k of Object.keys(file))if(!Object.hasOwn(copy,k))delete file[k];Object.assign(file,copy)}
 };
})()`,{window:{},document:{querySelector:()=>null},matchMedia:()=>({matches:false})});
const modes=['pro','immersive','data','tactical','teaching','ai'];
const change=(id,t,form)=>c=>{
 const e=c.events.find(x=>x.id===id);
 const bounds=Array.isArray(t)?t:[t,t];
 if(form===0)e.error_ms=bounds.map(v=>v-e.at_ms);
 if(form===1)c.error_override={[id]:bounds};
 if(form===2)c.clock.error_override={[id]:bounds};
};
let n=0;
for(const mode of modes){
 for(const seat of ['U','all'])for(const form of [0,1,2]){
  for(const [id,t] of [['start',1539000],['order',1541000],['accept',1539000],['accept',1541000]]){
   const r=run('FG',mode,seat,1582000,change(id,t,form));
   assert.doesNotMatch(r.body+r.line,/实启至到场相隔|无行军中断/);
   assert.match(r.body,/晚 22 秒/);n++;
  }
  const r=run('FG',mode,seat,1582000,change('start',1540000,form));
  assert.match(r.line,/实启至到场相隔 42 秒/);n++;
 }
 for(const seat of ['U','V','all']){
  for(const action of ['none','track','row','version','permission','conflict','valid']){
   const r=run('SG',mode,seat,1000,c=>{
    const cue=c.media.find(e=>e.id==='m-step');
    if(action==='none')delete c.media;
    if(action==='track')c.coverage.tracks=c.coverage.tracks.filter(t=>t!=='media');
    if(action==='row')c.media=c.media.filter(m=>m!==cue);
    if(action==='version')cue.facts='S2';
    if(action==='permission')cue.audience=[];
    if(action==='conflict')c.media.push({...cue,caption:'冲突文案'});
   });
   const all=r.body+r.line+r.events;
   assert.equal(r.prefix,1);
   if(action==='valid')assert.match(r.line,/踏水/);
   else{assert.doesNotMatch(all,/踏水|冲突文案/);assert.match(r.line,/斥候|移|行/)}
   n++;
  }
 }
}
for(const form of [0,1,2]){
 for(const bounds of [1583000,[1581000,1585000]]){
  const patch=change('breach',bounds,form);
  const at=run('FG','ai','all',1582000,patch);
  assert.doesNotMatch(at.body+at.detail,/东门破口|早 1 秒|26:23|26:25|先后未知/);
  assert.match(at.body,/晚 22 秒/);n++;
  const future=run('FG','ai','all',1586000,patch);
  const review=run('FG','pro','all',1582000,patch);
  for(const r of [future,review]){
   assert.match(r.detail,Array.isArray(bounds)?/[-−]3 至 1 秒/:/早 1 秒/);n++;
  }
 }
}
console.log('PASS',n);
JS
```

<a id="校正的同刻边界"></a>

### 校正后恰落在当前毫秒的事件

在 AI 当时依据中，记录本身须已提交。原刻相同时仍按本席已提交组判定。若另一时刻的事实经校正后最迟可能时间等于当前毫秒，且缺乏可把它安放到中途某一组的明确次序，本例只在已到该毫秒可证末组后纳入。首组前、未到末组或本刻无组均不能以毫秒读数相同提前推知。进入更晚时刻后重新核实。此规则控制派生的当时依据，不改变直接读取 SG 状态时的末态规则。

分别查 25:40 的四个位置、26:22 的两个位置及下一毫秒没有事件组时的位置。三种校正输入各核上界早 1 毫秒、相等及晚 1 毫秒，共 63 次。另由上一段验证到期和赛后恢复。

```sh
node <<'JS'
const assert=require('node:assert/strict');
const js=require('node:fs').readFileSync('prototype/app.js','utf8');
const code=js.slice(0,js.indexOf('function keepFocus('))+
  js.slice(js.indexOf('function explain('),js.indexOf('function locate('))+js.slice(js.indexOf('function source()'),js.indexOf('function more('));
const run=require('node:vm').runInNewContext(code+`
 let out;
 function modal(name,html){out+=name+html}
 return (sample,mode,observer,point,patch,prefix)=>{
  const file=sample==='SG'?world:cases,copy=JSON.parse(JSON.stringify(file));
  try{
   patch(file);
   state={sample,observer,mode,q:false,dual:false,selected:null,route:false};
   groups=eventGroups();commitBoundary(point,prefix??prefixAt(point));view=project();
   const plain=s=>s.replace(/<[^>]+>/g,' ');
   out='';textVersion();source();
   const body=plain([caption(),evidence(),selection(),out].join(' '));
   out='';if(sample==='FG')explain('breach');
   return {body,detail:plain(out),events:plain(eventPanel()),prefix:state.prefix,
     line:sample==='SG'?label('step-2'):plain(ferryFact('arrive'))};
  }finally{for(const k of Object.keys(file))if(!Object.hasOwn(copy,k))delete file[k];Object.assign(file,copy)}
 };
})()`,{window:{},document:{querySelector:()=>null},matchMedia:()=>({matches:false})});
let n=0;
for(const form of [0,1,2]){
 for(const [time,last] of [[1540000,3],[1582000,1],[1582001,0]]){
  const event=time===1540000?'split':'breach';
  for(const hi of [time-1,time,time+1]){
   const patch=c=>{
    const e=c.events.find(x=>x.id===event);
    if(form===0)e.error_ms=[hi-e.at_ms,hi-e.at_ms];
    if(form===1)c.error_override={[event]:[hi,hi]};
    if(form===2)c.clock.error_override={[event]:[hi,hi]};
   };
   for(let i=0;i<=last;i++){
    const r=run('FG','ai','all',time,patch,i);
    const visible=hi<time || (hi===time && last>0 && i===last);
    assert.equal(r.events.includes(event==='split'?'分兵记录':'破口记录'),visible);
    if(!visible && event==='breach')assert.doesNotMatch(r.body+r.detail,/东门破口|早 0.001 秒/);
    n++;
   }
  }
 }
}
console.log('PASS',n);
JS
```

<a id="结算角度和路线精度"></a>

## 结算、角度和路线精度

以下从本目录运行。仅改内存中的合成材料，每例结束恢复。前版改 E11 来源组使胜方同时已知又未知，改工人和移动斥候为 45° 出现未定义文本。Q1 距离 85、速度 2 时，路线有 42.5 秒却给不出最晚出发点。先验来源，再核当前席位能读的组。错组不可借例内原顺序补齐，单独可读的有效结算仍可确认。工人遍历 0～359°，另在六种模式核四类对象，连同斥候末见一起改。路线检验正余量、等时、过时、开局即不足、缺条件与独立题面。用 85 ÷ 3 秒核毫秒取整，25:31.666 仍来得及，晚 1 毫秒就超时。格点结论必须说明取整，不能当成精确的路程耗时。此段不操作浏览器。

```sh
node <<'JS'
const assert=require('node:assert/strict');
const js=require('node:fs').readFileSync('prototype/app.js','utf8');
const code=js.slice(0,js.indexOf('function keepFocus('))+
  js.slice(js.indexOf('function explain('),js.indexOf('function locate('))+js.slice(js.indexOf('function source()'),js.indexOf('function more('));
const run=require('node:vm').runInNewContext(code+`
 let out;
 function modal(name,html){out+=name+html}
 return (mode,observer,kind,patch,i,selected)=>{
  const sample=kind==='obj'?'SG':'FG',file=sample==='SG'?world:cases;
  const copy=JSON.parse(JSON.stringify(file)),q=kind==='Q1';
  const time=sample==='SG'?0:kind==='end'?1680000:1512000;
  try{
   patch(file);
   state={sample,mode,observer,q,dual:false,selected,route:false};
   groups=eventGroups();commitBoundary(time,i??prefixAt(time));view=project();
   const plain=s=>s.replace(/<[^>]+>/g,' ').replace(/\s+/g,' ');
   out='';textVersion();
   const current=[caption(),selection(),evidence(),out].map(plain).join(' ');
   const info=kind==='Q1'||kind==='trip'?departureHint():'';
   return {current,info,events:plain(eventPanel()),end:sample==='FG'&&has('end')};
  }finally{Object.assign(file,copy)}
 };
})()`,{window:{ReplayScene:{following:()=>null}},document:{querySelector:()=>null},matchMedia:()=>({matches:false})});
let n=0;
const modes=['immersive','pro','data','tactical','ai','teaching'];
const tune=(id,patch)=>c=>Object.assign(c.events.find(e=>e.id===id),patch);
const turn=(key,a)=>w=>{
 for(const f of w.frames){
  if(f.objects[key]&&(key!=='7#1'||f.at_ms<1750))f.objects[key].heading_deg=a;
  const last=f.views.U.last_seen[key];if(last)last.heading_deg=a;
 }
 if(key==='7#1')w.events.find(e=>e.id==='step-3').set['views.U.last_seen'][key].heading_deg=a;
};
for(const mode of modes){
 for(const [patch,i,ok] of [
   [()=>{},0,false],[()=>{},1,false],[()=>{},2,true],
   [tune('end',{prefix:1}),1,false],[tune('end',{prefix:3}),null,false],
   [tune('end',{audience:[]}),null,false],[tune('resign',{audience:[]}),1,true],
   [tune('end',{facts:'F2'}),null,false],[c=>c.events.reverse(),null,true],
   [c=>c.events.push({...c.events.find(e=>e.id==='end'),winner:'A'}),null,false]
 ]){
  const r=run(mode,'all','end',patch,i);
  assert.doesNotMatch(r.current+r.events,/undefined|NaN/);
  if(ok){
    assert.match(r.current,/B 胜/);assert.match(r.current,/局长 1680 秒/);
    assert.doesNotMatch(r.current,/胜方未知|胜方和局长均未知/);
  }else assert.doesNotMatch(r.current+r.events,/[AB] 胜|局长 1680/);
  n++;
 }
 for(const id of ['1#1','2#1','7#1','9#1']){
   for(const a of [0,1,44,45,46,90,135,180,225,270,315,359]){
    const r=run(mode,'all','obj',turn(id,a),0,id);
    assert.doesNotMatch(r.current,/undefined|NaN/);
    assert.ok(r.current.includes(a+'°'),r.current.slice(0,125));n++;
   }
 }
 for(const [kind,seat] of [['Q1','U'],['trip','U'],['trip','all']]){
  for(const [length,rate,prep,stamp,left] of [
    [84,2,0,'25:18',6],[85,2,0,'25:17.500',5.5],[85,2,1,'25:17.499',5.499],
    [85,2,250,'25:17.250',5.25],[84,2,5999,'25:12.001',0.001],
    [84,2,6000,'25:12',0],[87,2.5,501,'25:24.699',12.699]
  ]){
   const r=run(mode,seat,kind,tune('route',{outer_u:length,speed_u_s:rate,prep_ms:prep}));
   assert.ok(r.info.includes(stamp),[length,rate,prep,r.info]);
   assert.ok(r.info.includes('余 '+left+' 秒'),r.info);
   if(length===85&&!prep)assert.match(r.info,/42\.5 秒/);n++;
  }
  for(const [length,rate,shown] of [
    [97,2,/25:11\.500.*已过 0\.5 秒/],
    [85,3,/整毫秒.*28\.334 秒.*25:31\.666.*余 19\.666 秒/],
    [99,0.04,/开局即出发也无法/]
  ]){
   const r=run(mode,seat,kind,tune('route',{outer_u:length,speed_u_s:rate}));
   assert.match(r.info,shown);n++;
  }
  for(const bad of [{speed_u_s:0},{outer_u:null},{prep_ms:-1},{outer_guaranteed_to_due:false},{audience:[]}]){
   assert.equal(run(mode,seat,kind,tune('route',bad)).info,'');n++;
  }
  const r=run(mode,seat,kind,tune('plan',{due_ms:1560250}));
  assert.ok(r.info.includes(kind==='Q1'?'余 6 秒':'余 6.25 秒'));n++;
 }
}
for(let a=0;a<360;a++){
 const r=run('pro','U','obj',turn('1#1',a),0,'1#1');
 assert.doesNotMatch(r.current,/undefined|NaN/);
 assert.ok(r.current.includes(a+'°'));n++;
}
console.log('PASS settlement, bearings, fractional seconds',n);
JS
```

<a id="地形与证明窗"></a>

## 地形变化与下令证明窗

在本目录运行。SG 用真实的相邻播放逻辑和模拟声源，把状态推进 1 毫秒，检查字幕、正文、文字版和合成提示长度。斥候移到 [5.5,3.5]，核落点所在 [5,3]，改变相邻的 [6,3] 不应误撤提示。FG 把获准的 E08 零命中窗限制到 25:36，核 25:34 的证据和文字版。25:40 的下令若最早在 25:34.001，不能改变 25:34 的判断。若最早可在 25:34.000，单靠原先在另一时刻的组号不能排除交叠。独立零命中证明与仅声明穷尽的事件表要区分。这里的模拟音频只验证触发，不代表听感。

```sh
node <<'JS'
const assert=require('node:assert/strict');
const js=require('node:fs').readFileSync('prototype/app.js','utf8');
const slice=(a,b)=>js.slice(js.indexOf('function '+a+'('),js.indexOf('function '+b+'('));
const code=js.slice(0,js.indexOf('function keepFocus('))+slice('source','more')+
  slice('cue','pause')+slice('advancePlayback','queueFrame');
const run=require('node:vm').runInNewContext(code+`
 let out='';
 function modal(name,html){out+=name+html}
 function seek(ms,i){commitBoundary(ms,i);view=project()}
 return (sample,mode,observer,time,patch)=>{
  const file=sample==='SG'?world:cases,copy=JSON.parse(JSON.stringify(file)),durations=[];
  try{
   patch(file);state={sample,observer,mode,q:false,dual:false,selected:null,route:false};
   groups=eventGroups();recent=null;voices.clear();muted=false;playing=false;
   if(sample==='SG'){
    seek(time-1,prefixAt(time-1));
    audio={state:'running',sampleRate:1000,
      createBuffer:(n,len)=>({getChannelData:()=>new Float32Array(len),len}),
      createBufferSource:()=>({connect(){},start(){durations.push(this.buffer.len)}})};
    playing=true;
    playback={wall:0,rate:2,limit:3999,game:(time-1)*gameUnitsPerMs};
    advancePlayback(playback);
   }else seek(time,prefixAt(time));
   out='';textVersion();const txt=out;out='';source();
   return {txt,src:out,cap:caption(),ev:evidence(),durations:durations.join(),
     at:view.ms,live:view.objects['7#1']?.xy?.join(),terrain:view.map?.rows?.[3]?.[5]};
  }finally{for(const k of Object.keys(file))if(!Object.hasOwn(copy,k))delete file[k];Object.assign(file,copy)}
 };
})()`,{window:{},document:{querySelector:()=>null},performance:{now:()=>1},matchMedia:()=>({matches:false})});
const terrain=(text,x=5)=>w=>{const map=w.map,r=map.rows[3];map.rows[3]=r.slice(0,x)+text+r.slice(x+1)};
const proof=(lo=-1,hi=0,through=1536000,hits=0)=>c=>{
 const row=c.events.find(e=>e.id==='order');row.error_ms=[lo,hi];
 Object.assign(c.coverage.exhaustive[0],{through:[through,1],hits});
};
let n=0;
for(const mode of ['immersive','pro','data','tactical','ai','teaching']){
 for(const observer of ['all','U','V']){
  for(const [glyph,x,ok] of [['=',5,true],['.',5,false],['r',5,false],['.',6,true]]){
   for(const t of [999,1000,1010,1110]){
    const r=run('SG',mode,observer,t,terrain(glyph,x));
    assert.equal(r.at,t);
    if(t===1000){
     assert.equal(r.terrain,x===5?glyph:'=');
     assert.equal(r.live,'5.5,3.5');assert.equal(/踏水/.test(r.cap),ok);
    }
    if(!ok)assert.doesNotMatch(r.ev+r.txt+r.cap+r.src,/踏水/);
    assert.equal(r.durations,t===1000&&ok?'110':'');n++;
   }
  }
 }
 for(const observer of ['all','U']){
  const t=1534000;
  for(const [lo,hi,until,hits,ok] of [
    [0,0,1536000,0,true],[-1,0,1536000,0,true],
    [-3999,0,1536000,0,true],[-5999,0,1536000,0,true],
    [-6000,0,1536000,0,false],[-6001,0,1536000,0,false],
    [-1,0,1533999,0,false],[-1,0,1536000,1,false]
  ]){
   const r=run('FG',mode,observer,t,proof(lo,hi,until,hits));
   for(const msg of [r.ev,r.txt])assert.equal(msg.includes('尚未下令'),ok,[observer,mode,lo,hi,until,hits].join('/'));
   n++;
  }
  for(const change of ['hide','remove','no-coverage','foreign','shorten','bad-source']){
   const patch=c=>{
    proof()(c);const command=c.events.find(e=>e.id==='order'),cert=c.coverage.exhaustive[0];
    if(change==='hide')command.audience=[];
    if(change==='remove')c.events=c.events.filter(e=>e.id!=='order');
    if(change==='no-coverage')c.coverage.exhaustive=[];
    if(change==='foreign')cert.facts='F2';
    if(change==='shorten')cert.from=[1512001,0];
    if(change==='bad-source')cert.audience=[];
   };
   const r=run('FG',mode,observer,t,patch);
   for(const msg of [r.ev,r.txt])assert.equal(msg.includes('尚未下令'),['hide','remove'].includes(change),[mode,observer,change].join('/'));n++;
  }
  for(const form of [0,1,2]){
   const patch=c=>{
    proof()(c);
    const e=c.events.find(x=>x.id==='order');
    if(form){
     delete e.error_ms;
     (form===1?c:c.clock).error_override={order:[1539999,1540000]};
    }
   };
   for(const [time,ok] of [[1512000,true],[1534000,true],[1536000,true],[1536001,false]]){
    const r=run('FG',mode,observer,time,patch);
    for(const msg of [r.ev,r.txt])assert.equal(msg.includes('尚未下令'),ok,[observer,mode,form,time].join('/'));
    n++;
   }
  }
 }
}
console.log('PASS media and zero command proof',n);
JS
```

<a id="换席与因果"></a>

## 交叉视野和行动时序

在本目录运行。将工坊、工人和烽台移至双方都能看见的位置，同步各帧视野及失视事件。V 能读工坊行动，但不能读取对方建造百分比、队列、库存或命令。U 也只能看到当前视野内的对手公开字段。核四类对象的各席数据与证据、文字版。跨席切换和真实图形表现另在浏览器验证。FG 把下令时界后移至同根受理、实启之后。在检查已获准后继记录时不能同时断言尚未下令，亦不能将矛盾时序作为无中断证明。恢复原时钟后逐组核对。

```sh
node <<'JS'
const assert=require('node:assert/strict');
const js=require('node:fs').readFileSync('prototype/app.js','utf8');
const code=js.slice(0,js.indexOf('function keepFocus('))+
  js.slice(js.indexOf('function explain('),js.indexOf('function locate('))+js.slice(js.indexOf('function source()'),js.indexOf('function more('));
const run=require('node:vm').runInNewContext(code+`
 let out;
 function modal(name,html){out+=name+html}
 return (mode,observer,kind,patch,i,selected)=>{
  const sample=kind==='obj'?'SG':'FG',file=sample==='SG'?world:cases;
  const copy=JSON.parse(JSON.stringify(file)),q=false;
  const time=kind==='obj'?patch.time:1540000;
  try{
   patch(file);
   state={sample,mode,observer,q,dual:false,selected,route:false};
   groups=eventGroups();commitBoundary(time,i??prefixAt(time));view=project();
   const plain=s=>s.replace(/<[^>]+>/g,' ').replace(/\\s+/g,' ');
   out='';textVersion();const txt=out;
   const obj=plain(selection()),ev=plain(evidence());
   return {obj,ev,txt:plain(txt),o:view.objects[selected],players:Object.keys(view.players).sort().join(),prefix:state.prefix};
  }finally{for(const k of Object.keys(file))if(!Object.hasOwn(copy,k))delete file[k];Object.assign(file,copy)}
 };
})()`,{window:{ReplayScene:{following:()=>null}},document:{querySelector:()=>null},matchMedia:()=>({matches:false})});
let n=0;
const modes=['immersive','pro','data','tactical','ai','teaching'];
const tune=(id,patch)=>c=>Object.assign(c.events.find(e=>e.id===id),patch);
const share=w=>{
 for(const f of w.frames){
  for(const [id,x,y] of [['2#1',4.5,2.5],['1#1',4.5,4.5],['9#1',5.5,1.5]])f.objects[id].xy=[x,y];
  for(const [seat,min,max] of [['U',0,6],['V',4,12]])f.views[seat].visible=Object.keys(f.objects).filter(k=>{
   const x=f.objects[k].xy[0];return x>=min&&x<max
  });
 }
 w.events.find(e=>e.id==='step-3').set['views.U.visible']=['1#1','2#1','9#1'];
};
for(const mode of modes){
 for(const seat of ['U','V','all']){
  for(const time of [0,400,1000,1450,2100,2400,2650,3000,5000]){
   share.time=time;
   for(const id of ['1#1','2#1','9#1',time===5000?'7#2':'7#1']){
    const r=run(mode,seat,'obj',share,null,id);
    const msg=r.ev+r.txt+r.obj;
    assert.equal(r.players,seat==='all'?'A,B':seat==='V'?'B':'A');
    assert.doesNotMatch(msg,/undefined|NaN|\bnull\b/);
    if(seat==='V')assert.doesNotMatch(msg,/A 库存|工坊队列|90 木|120 木|在产 ·|50%|100%|queue-progress/);
    if(r.o&&seat!=='all'&&r.o.owner!==(seat==='U'?'A':'B')){
     assert.equal(Object.keys(r.o).sort().join(),'action,heading_deg,hp,kind,owner,xy');
     assert.equal(Object.keys(r.o.action).join(),'kind');
    }
    if(id==='2#1'&&time===2400){
     assert.match(r.obj,/生产中/);
     if(seat!=='V'){assert.match(r.ev,/90 木/);assert.match(r.obj,/50%/)}
    }
    n++;
   }
  }
 }
 for(const seat of ['all','U']){
  for(const delay of [1,1000,5000]){
   for(const which of [0,1,2]){
    const patch=c=>{
     const e=c.events.find(e=>e.id==='order');
     if(!which)e.error_ms=[delay,delay];
     else{
      const at=e.at_ms+delay;
      (which===1?c:c.clock).error_override={order:[at,at]};
     }
    };
    for(const i of [2,3]){
     const r=run(mode,seat,'cmd',patch,i,null);
     for(const msg of [r.ev,r.txt]){
      assert.doesNotMatch(msg,/尚未下令|无行军中断|下令 → 受理/);
     }
     n++;
    }
   }
  }
  for(const i of [0,1,2,3]){
   const r=run(mode,seat,'cmd',()=>{},i,null);
   for(const msg of [r.ev,r.txt])assert.equal(msg.includes('尚未下令'),i===0);
   n++;
  }
 }
}
console.log('PASS shared field and causal order',n);
JS
```

<a id="来源上界和可见性"></a>

## 来源上界、实际位移与不可见事件

三项均在第 17 轮交接包复现。将工坊放进 V 的可见范围后，从受理组换到 V 就见生产。把斥候 2,000 毫秒的纵坐标从 3 改成 4 后仍称北行。固定 E08 的零命中证明至 25:34 第 0 组，只把 U 不可见的封锁向后移 1 毫秒，界面新增“尚未下令”。以下分开验证。

- 工坊 2.100 秒在第 0～2 组切到 V 不得先见生产。第 3 组才见。返回须复原，另行按纯时间定位则取本刻末的获准状态。
- 同步改事件和 2 秒的帧，按与前一位置的坐标差核方向。指令目标和朝向各自有来源，不用来代替实际位移。
- 只移动未授权的封锁记录，U 看到的当前结果、证据、事件、选区和文字版应保持不变。再分别收短、保持、延长 E08 证明，确认下令判断真正受证明区间控制。

```sh
node <<'JS'
const assert=require('node:assert/strict');
const js=require('node:fs').readFileSync('prototype/app.js','utf8');
const code=js.slice(0,js.indexOf('function keepFocus('))+
  js.slice(js.indexOf('function explain('),js.indexOf('function locate('))+js.slice(js.indexOf('function source()'),js.indexOf('function more('));
const run=require('node:vm').runInNewContext(code+`
 let out;function modal(name,html){out=html}
 return (mode,observer,sample,patch,ms,source,to)=>{
  const file=sample==='SG'?world:cases,copy=JSON.parse(JSON.stringify(file));
  try{
   patch(file);
   state={sample,observer,mode,q:false,dual:false,selected:null,route:false};
   groups=eventGroups();commitBoundary(ms,source??prefixAt(ms));view=project();
   const read=()=>{
    view=project();out='';textVersion();
    return {act:view.objects['2#1']?.action?.kind,xy:view.objects['7#1']?.xy?.join(),
     label:caption(),text:[phase(),caption(),evidence(),eventPanel(),selection(),out].join(' '),
     scope:state.prefix};
   };
   const base=read();if(!to)return base;
   const change=seat=>{state.observer=seat;reprojectBoundary();return read()};
   const first=change(to),back=change(observer);
   change(to);commitBoundary(ms,prefixAt(ms));const direct=read();
   return {first,back,base,direct};
  }finally{Object.assign(file,copy)}
 };
})()`,{window:{ReplayScene:{following:()=>null}},document:{querySelector:()=>null},matchMedia:()=>({matches:false})});
let n=0;
const modes=['immersive','pro','data','tactical','ai','teaching'];
const workshop=w=>{
 for(const f of w.frames){f.objects['2#1'].xy=[4.5,2.5];f.views.V.visible.push('2#1')}
};
const move=(x,y)=>w=>{
 w.events.find(e=>e.id==='step-4').set['objects.7#1.xy']=[x,y];
 w.frames.find(f=>f.at_ms===2000).objects['7#1'].xy=[x,y];
};
const zero=(delay,end=0)=>c=>{
 Object.assign(c.coverage.exhaustive[0],{through:[1534000+end,0],hits:0});
 c.events.find(e=>e.id==='block').at_ms+=delay;
};
for(const m of modes){
 for(const seat of ['all','U'])for(let i=0;i<=3;i++){
  const {first,base,back,direct}=run(m,seat,'SG',workshop,2100,i,'V');
  assert.equal(first.scope,0);assert.equal(first.act,i<3?'idle':'produce');
  assert.equal(direct.scope,0);assert.equal(direct.act,'produce');
  assert.doesNotMatch(first.text,/A 库存|工坊队列|90 木|在产 ·|50%|100%|queue-progress/);
  assert.deepEqual(back,base);n++;
 }
 for(const seat of ['V','all']){
  for(const [x,y,way] of [[6,4,'南'],[6,3,'北'],[6.5,3.5,'东'],[6,3.5,'原地'],[7,3,'东北'],[6.5,4,'东南']]){
   const r=run(m,seat,'SG',move(x,y),2000,1);
   assert.equal(r.xy,[x,y].join());
   if(way==='原地')assert.doesNotMatch(r.label,/[东西南北]行/);
   else assert.ok(r.label.includes(way),[way,r.label]);
   if(y>=3.5)assert.doesNotMatch(r.text,/斥候北行/);
   n++;
  }
 }
 for(const delta of [-1,0,1]){
  const b=run(m,'U','FG',zero(0,delta),1534000,0);
  assert.equal(b.text.includes('尚未下令'),delta>=0);
  for(const offset of [-1000,-1,1,1000]){
   const r=run(m,'U','FG',zero(offset,delta),1534000,0);
   assert.deepEqual(r,b);n++;
  }
 }
}
console.log('PASS source boundary, displacement and unseen row',n);
JS
```

<a id="失联与单选"></a>

## 失联重开与关系图点选

第十八轮在 390 与 1366 像素重现两项界面问题。单击东门会把主镜从西坡挪到东门。玩家 U 失联后，若供方将整份材料改为仅核卷席可读，重新进入仍显示题面截止。单独撤去所有 U 事件、改变事实版本时，普通回放会打开没有合法事件的零点。

以下在内存中复用真实入口、事件筛选、重开和点选函数。用观察器记录是否请求移镜，以轻量节点代替绘制，不用于证明实际界面清场。核普通入口和单题，依次变换授权、材料来源和锚点。撤去到场时，普通入口应回到第一条合法消息。单题不能以其他时间的事件代替题面。整包失效时必须关闭。第十九轮首次修订后，SG 的图层仍静态列出不可用的 FG。补验跨样例的选择、图层、来源与文字入口。第一次联审又查到隐藏时间轨仍存 Q1 的旧名称。复验按产品约定同时检查失联后和重开失败后的 `aria-label`，包括节点已被隐藏的情况。

浏览器另验两宽六布局。比较失权后可见文本、播报、内容区和迟到响应，核不出现局名、版本、题号与截止，也不保留旧镜头。恢复原权后按原席重新核验。在双镜和窄屏从节点、对象列表分别选五个地点，先核两镜与时刻不变，再主动居中，只有当前镜头移动。

```sh
node <<'JS'
const assert=require('node:assert/strict');
const js=require('node:fs').readFileSync('prototype/app.js','utf8');
const els=new Map();
const node=id=>{if(!els.has(id))els.set(id,{dataset:{},value:'',open:false,hidden:false,focus(){},setAttribute(k,v){this[k]=v},getAttribute(k){return this[k]},removeAttribute(k){delete this[k]},replaceChildren(){this.innerHTML='';this.textContent=''}});return els.get(id)};
const cameras=[];
const document={querySelector:node,querySelectorAll:()=>[],body:{dataset:{},classList:{remove(){}}}};
const window={ReplayScene:{render(){},center(id){cameras.push(id)}}};
const run=require('node:vm').runInNewContext(js.slice(0,js.indexOf('function candidateAt('))+`
 render=()=>{view=project()};announce=pause=showTab=()=>{};
 return (mode,q,key,patch)=>{
  const old=JSON.parse(JSON.stringify(cases));
  try{
   state=undefined;
   if(key==='chooser'){
    patch(cases);open('SG');chooseMode(mode);
    return [state.samples.includes('FG'),layerPanel()];
   }
   open('FG',q);
   if(!q)switchSeat('U');
   chooseMode(mode);
   if(key){
    const at=state.ms,group=state.prefix;
    select(key,true);
    return [at===state.ms&&group===state.prefix,state.selected];
   }
   const rail=$('#timeline');
   if(q)rail.setAttribute('aria-label','单题范围 · 仅 25:12 第 1 组');
   disconnect();
   if(/25:12/.test(rail.getAttribute('aria-label')))throw Error('stale question');
   patch(cases);
   activate({dataset:{action:'reopen'}});
   if(state.denied&&/25:12/.test(rail.getAttribute('aria-label')))throw Error('stale retry');
   return [!!state.denied,$('#app').hidden,$('#blocked').hidden,state.ms,groups.length];
  }finally{
   for(const k of Object.keys(cases))if(!Object.hasOwn(old,k))delete cases[k];Object.assign(cases,old);
  }
 };
})()`,{window,document,matchMedia:()=>({matches:false})});
const modes=['pro','immersive','data','teaching','ai','tactical'];
const changes=[c=>c.audience=['all'],c=>c.facts='F2',c=>c.events=c.events.filter(e=>!e.audience.includes('U')),c=>c.events=[],c=>c.revision=2,c=>c.match='FG-02',c=>c.build='G2',c=>c.source='other'];
let n=0;
for(const mode of modes){
 for(const [i,patch] of [()=>{},c=>c.audience=[],c=>c.facts='F2',c=>c.events=[],c=>c.tracks.audience=[]].entries()){
  const [enabled,body]=run(mode,false,'chooser',patch);
  assert.equal(enabled,!i);assert.equal(/FG-01|双汊渡口/.test(body),!i);n++;
 }
 for(const q of [false,true]){
  for(const patch of changes){
   const a=run(mode,q,null,patch);
   assert.deepEqual([...a],[true,true,false,undefined,0]);n++;
  }
  const valid=run(mode,q,null,()=>{});
  assert.equal(valid[0],false);assert.equal(valid[3],q?1512000:1582000);n++;
  const absent=run(mode,q,null,c=>c.events=c.events.filter(e=>e.id!=='arrive'));
  assert.equal(absent[0],false);assert.equal(absent[3],q?1512000:1488000);n++;
  const noQuestion=run(mode,q,null,c=>c.events=c.events.filter(e=>e.at_ms!==1512000));
  assert.equal(noQuestion[0],q);assert.equal(noQuestion[3],q?undefined:1582000);n++;
 }
 for(const key of ['F','G','W','S','I']){
  cameras.length=0;
  assert.deepEqual([...run(mode,false,key)],[true,key]);assert.deepEqual(cameras,[]);n++;
 }
}
console.log('PASS FG reopen and selection',n);
JS
```

<a id="使用时重核"></a>

## 使用期间变更与选择撤销

在上一轮应用中复现三个问题。打开 M05 后将 F1 改为 F2，返回仍有晚 22 秒的旧对照。单题打开以后撤回可动记录，再取提示仍给出余 6 秒。按下斥候后用方向键向右移镜，松开时选中 [6,3] 地格。变更只在内存发生，实际投产另需可信方的版本、授权与推送。

以下保留真实业务动作，模拟页面控件与绘制。对 M05 按钮和关闭两条路径分别变换版本、整包权限、事件集合和计划行。对 Q1 另核先提示后撤权、先撤权后提示。没有完整依据不得保留旧推导，材料版本、整域或全部记录失效则不能继续显示原页。

场景在断网浏览器另验。定位 1.000 秒，全图与 U 预选工坊，V 预选烽台，在斥候实面上按下。在同一位置松开时，应当选中斥候。若按住期间以四个方向之一移动镜头或用滚轮缩放，不能在旧点提交斥候或新地格，选区保持原对象。核 390 和 1366 两种宽度、六布局与三席。

```sh
node <<'JS'
const assert=require('node:assert/strict');
const js=require('node:fs').readFileSync('prototype/app.js','utf8');
const els=new Map();
const node=id=>{if(!els.has(id))els.set(id,{dataset:{},value:'',open:false,hidden:false,focus(){},showModal(){this.open=true},close(){this.open=false},setAttribute(k,v){this[k]=v},getAttribute(k){return this[k]},removeAttribute(k){delete this[k]},replaceChildren(){this.innerHTML='';this.textContent=''}});return els.get(id)};
const cameras=[];
const document={querySelector:node,querySelectorAll:()=>[],body:{dataset:{},classList:{remove(){}}}};
const window={ReplayScene:{render(){},center(id){cameras.push(id)}}};
const run=require('node:vm').runInNewContext(js.slice(0,js.indexOf('function candidateAt('))+`
 render=()=>{view=project()};announce=pause=showTab=refocus=supplemental=revealFocus=()=>{};
 return (mode,seat,q,id,early)=>{
  const old=JSON.parse(JSON.stringify(cases));
  try{
   state=undefined;open('FG',q);
   if(!q)switchSeat(seat);
   chooseMode(mode);
   const click=action=>activate({dataset:{action}});
   if(q){if(early)click('hint')}else explain('plan');
   const before=q?departureHint():$('#dialogBody').innerHTML;
   if(id==='facts')cases.facts='F2';
   else if(id==='scope')cases.audience=seat==='U'?['all']:['U'];
   else if(id==='empty')cases.events=[];
   else if(id!=='keep')cases.events.find(e=>e.id===id).audience=[];
   if(q)click('hint');else if(early)closeDialog();else click('back');
   return {before,invalid:!!state.denied,open:dialog.open,ms:state.ms,
    result:state.denied?'':q?departureHint():evidence(),rows:groups.flatMap(g=>g.events.map(e=>e.id))};
  }finally{
   if(dialog.open)closeDialog(false);
   for(const k of Object.keys(cases))if(!Object.hasOwn(old,k))delete cases[k];Object.assign(cases,old);
  }
 };
})()`,{window,document,matchMedia:()=>({matches:false})});
let n=0;
for(const m of ['pro','immersive','data','teaching','ai','tactical']){
 for(const [s,q] of [['all',false],['U',false],['U',true]]){
  for(const key of ['keep','facts','scope','empty',...(q?['receipt','ready','route']:['plan'])]){
   for(const early of [false,true]){
    const r=run(m,s,q,key,early);
    const yes=q?/余 6 秒/:/晚 22 秒/;
    assert.match(r.before,yes);assert.equal(r.open,false);
    if(key==='keep'){
     assert.equal(r.invalid,false);assert.equal(r.ms,q?1512000:1582000);assert.match(r.result,yes);
    }else{
     assert.doesNotMatch(r.result||'',yes);assert.ok(!r.rows.includes(key));
     if(['scope','empty','facts'].includes(key))assert.equal(r.invalid,true);
    }
    n++;
   }
  }
 }
}
console.log('PASS recheck before use',n);
JS
```
