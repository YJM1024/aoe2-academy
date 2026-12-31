// E author regression. Constants come from P01/02/05/06/07/09/12 and the hand table in simulate.md.
'use strict'
const assert = require('node:assert/strict')
const {deepStrictEqual:eq} = assert
const A = require('../kit/core'), B = require('../kit/event'), E = require('../kit/simulate')
const clone = structuredClone
const plan = patch => ({wood:100,costs:[80],capacity:60,load:60,depart:308000,deadline:330000,
  travel:[18000,18000],geometry:true,route:'main',ack:308000,third:false,retreat:false,...patch})
const check = patch => E.check(plan(patch))
const code = (x,c) => { eq(x.ok,false); assert(x.codes.includes(c),JSON.stringify(x)) }
const good = x => { assert(x.ok,JSON.stringify(x)); return x }
let count = 0
function test(name,fn) {
  fn()
  console.log('E'+ String(++count).padStart(2,'0'), name,'OK')
}
const row = (owner,kind,amount) => ({owner,kind,amount})
const stock = (owner,amount) => row(owner,'wood',amount)
const entry = (id,type,at,extra={},seq=0) => ({id,type,at,seq,...extra})
const debit = (id,at,owner,amount,seq=0) => entry(id,'spend',at,stock(owner,amount),seq)
const hold = (id,at,until,kind,amount=1) => entry(id,'hold',at,{...row('A2',kind,amount),until})
const ref = (id,type,at,key,seq) => entry(id,type,at,{ref:key},seq)
const book = (ops,accounts=[stock('A',100)],limits=[],transfers=[]) => ({accounts,limits,transfers,ops})
const balances = r => r.accounts.map(x => [x.amount,x.min])

test('P07 S1 topology and partial evidence', () => {
  const m = E.board(), before = clone(m)
  m.path = ['home','reserve','front']
  m.edges[1].crowd = [1,3]
  const r = E.route(m)
  eq(r.codes,['LATE']); eq(r.slack,-3)
  eq(r.segments.map(s => s.arrival),[[312001,312003],[330001,330003]])
  eq(r.segments.map(s => s.exposure),['covered','partial'])
  for (const k of ['source','travel','crowd','open']) {
    const bad=clone(m); delete bad.edges[2][k]
    const t = E.route(bad)
    code(t,'UNKNOWN'); eq(t.arrival,null); eq(t.latest,null); eq(t.segments[0].arrival,[312001,312003])
    eq(E.route(m),r)
  }
  const endOnly = {...m,path:['front','home'],edges:[]}
  eq(E.route(endOnly).segments[0].duration,null)
  code(E.route({...m,edges:[...m.edges,m.edges[0]]}),'DUPLICATE')
  code(E.route({...m,marks:[{seat:'A1',node:'missing',at:0}]}),'INVALID')
  eq(E.board(),before)
  eq(check({route:'detour'}).arrival,[330000,330000])
  code(check({route:'detour',third:true}),'BLOCKED')
  eq(check({third:true}).fallback,'home')
  eq(check({}).fallback,'reserve')
})
test('P07 one millisecond, missing geometry and load', () => {
  eq(E.sample(),plan())
  for (const [depart,slack] of [[308000,4000],[311999,1],[312000,0],[312001,-1],[313000,-1000]]) {
    const t=check({depart})
    eq([t.ok,t.latest,t.slack,t.arrival],[slack>=0,312000,slack,[330000-slack,330000-slack]])
    eq(t.codes,slack<0?['LATE']:[])
  }
  for (const load of [59,60,61]) eq(check({load}).overload,load===61?1:0)
  code(check({load:61}),'OVERLOAD')
  eq(check({costs:[80,80]}).shortage,60); eq(check({costs:[80,80]}).remaining,100)
  eq(good(check({wood:0,costs:[0],load:0})).remaining,0)
  const t=check({depart:312000,travel:[17000,19000]})
  code(t,'RISK'); eq(t.arrival,[329000,331000]); eq(t.latest,311000)
  for (const patch of [{geometry:false},{route:'unknown'},{route:'blocked'}]) {
    const x=check(patch); eq([x.ok,x.arrival,x.latest,x.slack],[false,null,null,null])
  }
  const original=check({})
  for (const k of Object.keys(plan())) {
    const bad=plan(); delete bad[k]
    code(E.check(bad),'INVALID')
    code(check({[k]:{}}),'INVALID')
    eq(check({}),original)
  }
  for (const patch of [{depart:'312000'},{ack:NaN},{costs:[]},{costs:[-1]},{costs:[,1]},{load:1.5},
    {travel:[3,2]},{capacity:Infinity},{route:'short'},{third:1}]) code(check(patch),'INVALID')
  code(check({costs:[Number.MAX_SAFE_INTEGER,1]}),'OVERFLOW')
})
test('P07 receipt barriers, loss and withdrawal',() => {
  const signal={sent:300000,delivered:306000,received:308000,seq:[0,1,2,3,4]}
  for (const [key,stage] of [['sent','none'],['delivered','sent'],['received','delivered']]) {
    const x=check({signal:{...signal,[key]:null}})
    code(x,'ACK'); eq([x.duty,x.stage,x.remaining],['retain',stage,100])
  }
  eq(check({ack:null}).stage,'received')
  code(check({ack:308001}),'ACK')
  code(check({signal:{sent:300000,delivered:306000,received:308000}}),'ACK')
  code(check({signal:{...signal,seq:[0,1,2,4,3]}}),'ACK')
  eq(good(check({signal})).stage,'confirmed')
  eq(good(check({depart:0,ack:'solo'})).stage,'solo')
  eq(check({retreat:true}).duty,'restore')
})
test('P06 shared money, replays, two owners, reserve and transition',() => {
  const x=debit('x',10,'A',80), y=debit('y',11,'A',80)
  const a=E.ledger(book([x,y]))
  eq([a.rows[1].shortage,balances(a)],[60,[[20,20]]])
  eq(E.ledger(book([x,y,x])),a)
  code(E.ledger(book([x,{...x,amount:1}])),'ID_CONFLICT')
  code(E.ledger(book([y,x])),'ORDER')
  for (const [amount,expected] of [[100,20],[79,79]]) {
    const result=E.ledger(book([x,{...y,owner:'B'}],[stock('A',100),stock('B',amount)]))
    eq(balances(result),[[20,20],[expected,expected]])
    if (amount===79) eq(result.rows[1].shortage,1)
  }
  const reserve=entry('r','reserve',5,{...stock('A',80),until:10})
  eq(balances(E.ledger(book([reserve,ref('s','consume',6,'r')]))),[[20,20]])
  eq(balances(E.ledger(book([reserve,ref('s','release',6,'r')]))),[[100,20]])
  code(E.ledger(book([reserve,ref('s','consume',10,'r')])),'CLOSED')
  const income=entry('i','income',20,{...stock('A',60),source:'drill'})
  const late=debit('l',21,'A',80)
  eq(balances(good(E.ledger(book([x,income,late])))),[[0,0]])
  for (const ops of [[x,late],[x,{...income,source:null},late],[x,y,income]]) {
    const t=E.ledger(book(ops)); code(t,'FUNDS'); eq(t.accounts[0].min,20)
  }
})
const grant={from:'A',to:'B',kind:'wood',cancel:true}
const send=entry('s','send',10,{...stock('A',80),to:'B',eta:20,loss:5})
const receive=ref('t','receive',20,'s')
const pay=debit('b',20,'B',75,1)
test('P06 transfer order, loss, rights, cancellation and late arrival', () => {
  const apply=(ops,rights=[grant])=>E.ledger(book(ops,[stock('A',100),stock('B',0)],[],rights))
  const flight=good(apply([send]))
  eq([flight.rows[0].debit,flight.active[0].amount,balances(flight)],[80,80,[[20,20],[0,0]]])
  const t=good(apply([send,receive,pay]))
  eq([t.rows[1].loss,t.rows[1].credit,t.rows[1].after,balances(t)],[5,75,75,[[20,20],[0,0]]])
  eq(apply([send,receive,pay,{...pay,amount:76}]).codes,['ID_CONFLICT'])
  eq(apply([send,receive,{...pay,amount:76}]).rows[2].shortage,1)
  code(apply([send,{...pay,at:19},receive]),'FUNDS')
  code(apply([send,{...pay,seq:0},{...receive,seq:1}]),'FUNDS')
  code(apply([send,{...receive,at:19}]),'EARLY')
  code(apply([send,receive,{...pay,kind:'gold'}]),'ACCOUNT')
  const denied=apply([send,receive,pay],[])
  eq(denied.codes,['NO_TRANSFER','CLOSED','FUNDS'])
  const cancel=ref('c','cancel',19,'s'), c=apply([send,cancel,receive])
  eq([c.active,balances(c),c.codes],[[],[[100,20],[0,0]],['CLOSED']])
  code(apply([send,cancel],[{...grant,cancel:false}]),'NO_REFUND')
  const after=apply([send,receive,{...cancel,at:21}])
  code(after,'CLOSED'); eq(balances(after),[[20,20],[75,0]])
  eq(apply([send,receive,pay]),t)
})
test('P06 interval capacity, expiration and release independence', () => {
  const kinds=['facility','population','movement','attention']
  const slots=kinds.map(k=>row('A2',k,1))
  for (const k of kinds) {
    const a=hold('a',10,20,k), b=hold('b',20,30,k)
    const run=ops=>E.ledger(book(ops,[],slots))
    good(run([a,b]))
    const t=run([a,{...b,at:19}])
    code(t,'CAPACITY')
    eq([t.rows[1].shortage,t.rows[1].occupiedBy],[1,['a']])
    good(run([a,ref('r','drop',18,'a'),{...b,at:19}]))
    const next=kinds.find(v=>v!==k)
    eq(run([a,hold('c',11,30,next),ref('r','drop',18,'a')]).active.map(x=>x.id),['c'])
  }
  const bad=book([debit('d',2,'A',80)])
  for (const key of ['at','seq','type','id','owner','amount','kind']) {
    const v=clone(bad); delete v.ops[0][key]
    code(E.ledger(v),'INVALID')
    code(E.ledger({...bad,ops:[{...bad.ops[0],[key]:false}]}),'INVALID')
    eq(balances(good(E.ledger(bad))),[[20,20]])
  }
})

function make(root=E.base(),id='left',patch={},ops=[]) {
  return good(E.fork(root,id,{plan:plan(patch),ops}))
}
function turn(b,choices=['support','hold','hold'],order=b.root.parties) {
  for (const p of order) b=good(E.seal(b,p,choices[b.root.parties.indexOf(p)],b.round))
  return good(E.advance(b))
}
const effect = (x,i=0) => x.history.at(-1).effects[i]
const balance = (x,p='A') => good(E.seatView(x,p)).available
test('P02/05/09 secret changes, simultaneous reveal, legal role permutations', () => {
  const root=E.base()
  for (const party of root.parties) for (const opponent of root.parties.filter(x=>x!==party)) {
    const r=E.focus(root,party,opponent), third=r.parties[2], empty=make(r)
    const secret=move=>good(E.seal(empty,third,move,1))
    const p=secret('claim'), q=secret('hold')
    for (const own of [party,opponent]) {
      eq(E.seatView(p,own),E.seatView(q,own)); eq(E.seatView(empty,own),E.seatView(q,own))
      eq(E.seatView(E.seal(p,own,'ai',1),own),E.seatView(E.seal(q,own,'ai',1),own))
    }
    assert.notDeepEqual(E.seatView(p,third),E.seatView(q,third))
    code(E.advance(p),'WAIT'); code(E.seal(p,third,'hold',1),'SEALED')
    code(E.seal(p,opponent,'support',1),'ACTION')
    code(E.seatView(p,'other'),'DENIED')
    eq(E.seal(p,third,'claim',1),p)
    code(E.compare(p,make(r,'right')),'SEALED')
    const votes=['support','feint','claim']
    const x=turn(empty,votes), y=turn(make(r,'right'),['support','feint','hold'])
    eq(x,turn(empty,votes,[third,opponent,party]))
    eq([effect(x).party,effect(x).duty,effect(x).fallback,effect(x,1).alternatives,effect(x,2).duty],
      [party,'handoff','home',['hold','switch'],'occupy'])
    eq([effect(y).fallback,effect(y,1).alternatives],['reserve',['hold','switch','claim']])
    eq([balance(x,party),balance(x,opponent),balance(x,third)],[20,100,100])
    eq(E.compare(x,y).first,1)
    const ai=turn(x,['ai','ai','ai'])
    eq([ai.round,ai.clock,effect(ai,1).move],[3,360000,'switch'])
    const restore=turn(y,['hold','ai','hold'])
    eq([effect(restore,1).move,effect(restore).duty,balance(restore,party)],['withdraw','restore',20])
    code(E.seal(restore,party,'hold',2),'STALE')
    const repeat=turn(y)
    eq(effect(repeat).check.codes,['WOOD','ACK']); eq(balance(repeat,party),20)
    const tie=turn(empty,['support','claim','claim'])
    eq([tie.history[0].reserve,effect(tie,1).duty,effect(tie,2).duty],['contested','hold','hold'])
    eq(empty.history,[]); eq(balance(empty,party),100)
  }
  const renamed=turn(make(E.base(['丙队','甲队','乙队'])),['support','withdraw','claim'])
  eq([effect(renamed).party,effect(renamed).duty,effect(renamed,2).duty],['丙队','restore','occupy'])
  eq(root,E.base())
})
test('P06 reuse, cold recheck and isolated undo',() => {
  const root=E.base(), orig=clone(root)
  const l=turn(make(root)), r=turn(make(root,'right',{route:'detour'}))
  const before=clone(r)
  eq([balance(l),balance(r),E.compare(l,r).first],[20,20,0])
  const undone=E.undo(l)
  eq(undone.status,'undone'); code(E.reopen(undone,root,'x'),'CLOSED')
  eq(root,orig); eq(r,before)
  const re=E.reopen(JSON.parse(JSON.stringify(r)),root,'right')
  eq(re,r)
  for (const [k,v] of [['origin','other'],['parent','other'],['revision',2],['epoch',2],['source','new']]) {
    code(E.compare(l,make({...root,[k]:v},'new')),'BASE')
  }
  for (const delta of [{epoch:2},{source:'new'}]) code(E.reopen(r,{...root,...delta},'x'),'REVOKED')
  for (const k of ['source','origin','parent','revision','parties','epoch','at','accounts','limits','operators']) {
    const bad=clone(root); delete bad[k]; eq(E.fork(bad,'x').ok,false)
  }
  const transfers={...root,accounts:[stock('A',100),stock('B',0),stock('C',100)],transfers:[grant]}
  const x=turn(make(transfers,'history',{},[send,receive,pay]),['hold','hold','hold'])
  eq([x.budget.ok,balance(x),balance(x,'B')],[true,20,0])
  const changed={...transfers,revision:2,transfers:[]}
  const y=good(E.reopen(x,changed,'recheck'))
  eq(y.budget.codes,['NO_TRANSFER','CLOSED','FUNDS'])
  eq([balance(y),balance(y,'B')],[100,0])
  code(E.compare(x,y),'BASE')
  code(E.reopen(x,{...transfers,transfers:[]},'x'),'BASE')
  eq(E.reopen(x,transfers,'history'),x)
})
test('P06 temporal collisions, loss of support, independent commitments', () => {
  const base=E.base()
  const reserve=entry('a','reserve',297000,{...stock('A',80),until:307999},2)
  const other=debit('b',300000,'B',80,2)
  const run=(ops,patch={},root=base)=>turn(make(root,'x',patch,ops))
  for (const until of [307999,308000,308001]) {
    const t=run([{...reserve,until}])
    eq([effect(t).duty,balance(t)],until>308000 ? ['retain',100]:['handoff',20])
  }
  eq(effect(run([reserve,other,reserve])),effect(run([reserve,other])))
  const x=run([other]), y=run([{...other,amount:101}])
  eq(E.seatView(x,'A'),E.seatView(y,'A')); eq(y.budget.codes,['FUNDS'])
  eq([balance(run([debit('z',1,'A',80)])),effect(run([debit('z',1,'A',80)])).check.shortage],[20,60])
  const twice=turn(run([other],{ack:'solo',depart:300000,costs:[40]}))
  eq(balance(twice),20)
  const limits=[row('A2','attention',60),row('A2','movement',1)]
  for (const kind of ['attention','movement']) {
    const occupied=until=>run([hold('h',1,until,kind)],{},{...base,limits})
    const t=occupied(308001)
    eq([effect(t).duty,effect(t).check.codes,balance(t)],['retain',[kind==='attention'?'OVERLOAD':'MOVEMENT'],100])
    if (kind==='attention') eq(effect(t).check.overload,1)
    eq([effect(occupied(308000)).duty,balance(occupied(308000))],['handoff',20])
  }
  const reduced=run([hold('h',1,330000,'attention')],{load:59},{...base,limits})
  eq([effect(reduced).duty,reduced.budget.limits[0].min],['handoff',0])
  eq(E.reopen(reduced,reduced.root,'x'),reduced)
})
test('P01/02 B start and D check agree with E; no official write',() => {
  const D=require('../kit/planning')
  for (const type of ['asym','tri']) {
    let room=good(A.open(B.sample(type)))
    for (const [id,kind,party,value,seat] of [
      ['p','protect','A','M1'],['b','ban','B','M3'],['m','map','A','M1'],
      ['aa','civ','A','C1','A1'],['ab','civ','A','C2','A2'],['bb','civ','B','C1','B1'],
      ...(type==='tri'?[['cc','civ','C','C1','C1']]:[])]) {
      room=good(B.apply(room,{id,type:kind,party,value,...(seat?{seat}:{})}))
    }
    const event=good(B.read(room)), old=clone(event)
    eq([event.game,event.node,event.map,event.used],[1,'play','M1',[]])
    const root=E.base(room.parties.map(p=>p.id))
    root.origin=JSON.stringify(['room',type,'series',event.game,event.starts.at(-1).id])
    root.parent='snapshot-'+room.revision
    root.revision=room.revision
    root.operators=[{party:'A',seat:'A2'}]
    for (const [patch,why] of [[{},[]],[{ack:null},['ACK']],[{costs:[80,80]},['WOOD']],
      [{load:61},['OVERLOAD']],[{route:'blocked'},['BLOCKED']],[{depart:312000},[]],[{depart:313000},['LATE']]]) {
      const direct=check(patch)
      const d=good(D.read(room,{party:'A',sim:plan(patch)}))
      const item=d.plans.find(x=>x.id==='relief') ?? d.search.excluded.find(x=>x.id==='relief')
      const branch=turn(make(root,'test',patch))
      eq(item.check.codes,why); eq(effect(branch).check.codes,why)
      eq([item.check.slack,effect(branch).check.slack],[direct.slack,direct.slack])
      eq(balance(branch),why.length?100:20)
      eq(E.undo(branch).status,'undone'); eq(B.read(room),old)
    }
  }
})
test('P12 CommonJS and browser global',() => {
  const context={}
  require('node:vm').runInNewContext(require('node:fs').readFileSync(require.resolve('../kit/simulate'),'utf8'),context)
  const api=context.WR.simulate
  eq(JSON.parse(JSON.stringify(api.check(api.sample()))),check({}))
  eq(JSON.parse(JSON.stringify(api.fork(api.base(),'left'))),make())
})
